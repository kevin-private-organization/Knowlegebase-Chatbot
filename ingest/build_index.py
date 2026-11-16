"""Chunk the KB and build a Chroma index.

Usage:
    uv run python -m ingest.build_index                         # baseline chunks, local embeddings
    uv run python -m ingest.build_index --strategy all --embedder azure
    uv run python -m ingest.build_index --strategy heading --no-context

Also writes data/chunks/<strategy>.jsonl so the chunking can be inspected without
running anything.
"""

from __future__ import annotations

import argparse
import json
import statistics

from ingest.chunker import STRATEGIES, Chunk, chunk_corpus
from rag import CHUNKS_DIR, KB_DIR
from rag.embeddings import get_embedder
from rag.store import build_index


def export_chunks(chunks: list[Chunk], strategy: str) -> None:
    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)
    path = CHUNKS_DIR / f"{strategy}.jsonl"
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for c in chunks:
            row = {"id": c.id, **c.metadata(), "header": c.header, "text": c.text}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def describe(chunks: list[Chunk]) -> str:
    tokens = [c.tokens for c in chunks]
    articles = len({c.slug for c in chunks})
    return (
        f"{len(chunks)} chunks from {articles} articles, tokens min {min(tokens)} / "
        f"median {statistics.median(tokens):.0f} / max {max(tokens)}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--strategy", default="heading", choices=[*STRATEGIES, "all"])
    parser.add_argument("--embedder", default="local", choices=["local", "azure"])
    parser.add_argument("--no-context", action="store_true", help="embed chunks without the context header")
    args = parser.parse_args()

    embedder = get_embedder(args.embedder)
    strategies = STRATEGIES if args.strategy == "all" else (args.strategy,)
    for strategy in strategies:
        chunks = chunk_corpus(KB_DIR, strategy)
        export_chunks(chunks, strategy)
        collection = build_index(chunks, embedder, strategy, with_context=not args.no_context)
        print(f"{collection.name}: {describe(chunks)}")


if __name__ == "__main__":
    main()
