"""Dense and hybrid retrieval over a Chroma index, with release notes ranked lower.

Usage:
    uv run python -m rag.retriever "Why is my screen offline?" --index heading-ctx-bge-small-en-v1.5
    uv run python -m rag.retriever "What is a CPM?" --hybrid
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, replace

from rank_bm25 import BM25Okapi

from ingest.chunker import chunk_corpus
from rag import KB_DIR
from rag.embeddings import embedder_for_index
from rag.store import list_indexes, open_index

RELEASE_NOTES = "Release Notes"
# Release notes are dated change logs: useful for "what changed" questions, but they
# should not outrank the how-to article that describes the feature. Their similarity
# is multiplied by this weight before ranking (docs/design.md, section 7), unless the
# question is itself about releases: a blanket penalty pushed every release note out
# of the top 5 for "What changed in the October release?".
RELEASE_NOTE_WEIGHT = 0.9
RELEASE_INTENT = re.compile(
    r"\b(release|released|version|v\d+(\.\d+)*|changelog|what'?s new|new features?|"
    r"(what|which) .*(changed|change|fixed|added))\b",
    re.I,
)
# Candidates fetched before re-weighting, so a down-weighted chunk can be replaced.
OVERFETCH = 4
# Reciprocal rank fusion constant from Cormack et al. (2009); it damps the top ranks.
RRF_K = 60
TOKEN = re.compile(r"[a-z0-9]+")
# Only the most frequent function words; digits stay, so "2026" can match a release note.
STOPWORDS = frozenset(
    "a an and are as at be by can do does for from how i if in is it of on or the to we what "
    "when where which why with you".split()
)


def bm25_tokens(text: str) -> list[str]:
    return [t for t in TOKEN.findall(text.lower()) if t not in STOPWORDS]


@dataclass
class Hit:
    chunk_id: str
    slug: str
    title: str
    url: str
    category: str
    sections: str
    text: str
    similarity: float  # raw cosine similarity, used by the relevance gate
    score: float  # what the ranking sorts on: weighted similarity, or the RRF score


class DenseRetriever:
    def __init__(self, index: str, release_note_weight: float = RELEASE_NOTE_WEIGHT) -> None:
        self.collection = open_index(index)
        meta = self.collection.metadata or {}
        self.embedder = embedder_for_index(meta["embedder"])
        self.release_note_weight = release_note_weight

    def release_weight(self, query: str) -> float:
        return 1.0 if RELEASE_INTENT.search(query) else self.release_note_weight

    def search(self, query: str, k: int | None = 5) -> list[Hit]:
        """Top k chunks by weighted similarity; k=None ranks every chunk in the index."""
        count = self.collection.count()
        n = count if k is None else min(count, k * OVERFETCH)
        result = self.collection.query(
            query_embeddings=[self.embedder.embed_query(query)],
            n_results=n,
            include=["documents", "metadatas", "distances"],
        )
        release_weight = self.release_weight(query)
        hits = []
        for chunk_id, text, meta, distance in zip(
            result["ids"][0], result["documents"][0], result["metadatas"][0], result["distances"][0]
        ):
            similarity = 1.0 - distance
            weight = release_weight if meta["category"] == RELEASE_NOTES else 1.0
            hits.append(
                Hit(
                    chunk_id=chunk_id,
                    slug=meta["slug"],
                    title=meta["title"],
                    url=meta["url"],
                    category=meta["category"],
                    sections=meta["sections"],
                    text=text,
                    similarity=similarity,
                    score=similarity * weight,
                )
            )
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:k]


class HybridRetriever:
    """BM25 keyword search and dense search, fused with reciprocal rank fusion (RRF).

    BM25 runs over the same text that was embedded (with the context header when the
    index has one). The release-note weight is applied to both lists before fusing, so
    hybrid search changes one factor, not two. ``similarity`` on each hit stays the raw
    dense cosine score that the relevance gate reads; ``score`` is the RRF score.
    """

    def __init__(self, index: str, release_note_weight: float = RELEASE_NOTE_WEIGHT) -> None:
        self.dense = DenseRetriever(index, release_note_weight)
        meta = self.dense.collection.metadata or {}
        chunks = chunk_corpus(KB_DIR, meta["strategy"])
        self.ids = [c.id for c in chunks]
        self.categories = [c.category for c in chunks]
        self.bm25 = BM25Okapi([bm25_tokens(c.embed_text(meta["with_context"])) for c in chunks])

    def keyword_ranking(self, query: str) -> list[str]:
        """Chunk ids by weighted BM25 score; chunks sharing no query term are left out."""
        weight = self.dense.release_weight(query)
        scored = [
            (score * (weight if category == RELEASE_NOTES else 1.0), chunk_id)
            for score, chunk_id, category in zip(
                self.bm25.get_scores(bm25_tokens(query)), self.ids, self.categories
            )
            if score > 0
        ]
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [chunk_id for _, chunk_id in scored]

    def search(self, query: str, k: int | None = 5) -> list[Hit]:
        dense_hits = self.dense.search(query, k=None)
        fused = rrf([[h.chunk_id for h in dense_hits], self.keyword_ranking(query)])
        by_id = {h.chunk_id: h for h in dense_hits}
        hits = [replace(by_id[chunk_id], score=score) for chunk_id, score in fused]
        return hits[:k]


def article_ranking(hits) -> list[str]:
    """Article slugs in rank order, each once: "top k" means k distinct articles."""
    seen: dict[str, None] = {}
    for hit in hits:
        seen.setdefault(hit.slug, None)
    return list(seen)


def rrf(rankings: list[list[str]], k: int = RRF_K) -> list[tuple[str, float]]:
    """Reciprocal rank fusion: each list adds 1 / (k + rank) for every id it ranks."""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            scores[item] = scores.get(item, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda pair: pair[1], reverse=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Query an index and print the top chunks.")
    parser.add_argument("query")
    parser.add_argument("--index", default="heading-ctx-bge-small-en-v1.5", choices=list_indexes())
    parser.add_argument("-k", type=int, default=5)
    parser.add_argument("--hybrid", action="store_true", help="BM25 + dense with reciprocal rank fusion")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles default to cp1252

    retriever = HybridRetriever(args.index) if args.hybrid else DenseRetriever(args.index)
    for rank, hit in enumerate(retriever.search(args.query, args.k), start=1):
        section = f" > {hit.sections}" if hit.sections else ""
        print(f"{rank}. [{hit.score:.3f} | sim {hit.similarity:.3f}] {hit.title}{section}")
        print(f"   {hit.url}")
        preview = " ".join(hit.text.split())[:160]
        print(f"   {preview}\n")


if __name__ == "__main__":
    main()
