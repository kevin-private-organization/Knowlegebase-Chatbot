"""Chroma vector store: one collection per index configuration."""

from __future__ import annotations

import re

import chromadb

from ingest.chunker import Chunk
from rag import CHROMA_DIR
from rag.embeddings import Embedder


def index_name(strategy: str, with_context: bool, embedder_name: str) -> str:
    raw = f"{strategy}-{'ctx' if with_context else 'plain'}-{embedder_name}"
    return re.sub(r"[^a-zA-Z0-9._-]", "-", raw)


def client() -> chromadb.ClientAPI:
    return chromadb.PersistentClient(path=str(CHROMA_DIR))


def build_index(
    chunks: list[Chunk], embedder: Embedder, strategy: str, with_context: bool
) -> chromadb.Collection:
    name = index_name(strategy, with_context, embedder.name)
    db = client()
    if name in {c.name for c in db.list_collections()}:
        db.delete_collection(name)
    collection = db.create_collection(
        name,
        configuration={"hnsw": {"space": "cosine"}},
        metadata={"strategy": strategy, "with_context": with_context, "embedder": embedder.name},
        embedding_function=None,
    )
    vectors = embedder.embed_documents([c.embed_text(with_context) for c in chunks])
    collection.add(
        ids=[c.id for c in chunks],
        embeddings=vectors,
        documents=[c.text for c in chunks],
        metadatas=[c.metadata() for c in chunks],
    )
    return collection


def open_index(name: str) -> chromadb.Collection:
    return client().get_collection(name, embedding_function=None)


def list_indexes() -> list[str]:
    return sorted(c.name for c in client().list_collections())
