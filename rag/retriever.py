"""Dense retrieval over a Chroma index, with release notes ranked lower.

Usage:
    uv run python -m rag.retriever "Why is my screen offline?" --index heading-ctx-bge-small-en-v1.5
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass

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
    score: float  # similarity after weighting, used for ranking


class DenseRetriever:
    def __init__(self, index: str, release_note_weight: float = RELEASE_NOTE_WEIGHT) -> None:
        self.collection = open_index(index)
        meta = self.collection.metadata or {}
        self.embedder = embedder_for_index(meta["embedder"])
        self.release_note_weight = release_note_weight

    def search(self, query: str, k: int = 5) -> list[Hit]:
        n = min(self.collection.count(), k * OVERFETCH)
        result = self.collection.query(
            query_embeddings=[self.embedder.embed_query(query)],
            n_results=n,
            include=["documents", "metadatas", "distances"],
        )
        release_weight = 1.0 if RELEASE_INTENT.search(query) else self.release_note_weight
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


def main() -> None:
    parser = argparse.ArgumentParser(description="Query an index and print the top chunks.")
    parser.add_argument("query")
    parser.add_argument("--index", default="heading-ctx-bge-small-en-v1.5", choices=list_indexes())
    parser.add_argument("-k", type=int, default=5)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles default to cp1252

    for rank, hit in enumerate(DenseRetriever(args.index).search(args.query, args.k), start=1):
        section = f" > {hit.sections}" if hit.sections else ""
        print(f"{rank}. [{hit.score:.3f} | sim {hit.similarity:.3f}] {hit.title}{section}")
        print(f"   {hit.url}")
        preview = " ".join(hit.text.split())[:160]
        print(f"   {preview}\n")


if __name__ == "__main__":
    main()
