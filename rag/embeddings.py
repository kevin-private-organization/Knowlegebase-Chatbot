"""Embedding models behind one interface, with an on-disk cache.

- ``local``: BAAI/bge-small-en-v1.5 through fastembed (ONNX, no PyTorch, no API key).
- ``azure``: text-embedding-3-small deployed in Microsoft Foundry (needs .env).

Every vector is cached in SQLite keyed by model name and a hash of the exact text,
so rebuilding an index or rerunning the evaluation never embeds the same text twice.
"""

from __future__ import annotations

import hashlib
import os
import sqlite3
import threading
from array import array
from collections.abc import Sequence
from typing import Protocol

from rag import CACHE_DIR


class Embedder(Protocol):
    name: str

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]: ...

    def embed_query(self, text: str) -> list[float]: ...


class LocalEmbedder:
    name = "bge-small-en-v1.5"
    model_id = "BAAI/bge-small-en-v1.5"
    # BGE's recommended instruction for short queries against longer passages.
    query_instruction = "Represent this sentence for searching relevant passages: "

    def __init__(self) -> None:
        from fastembed import TextEmbedding

        self._model = TextEmbedding(model_name=self.model_id, cache_dir=str(CACHE_DIR / "fastembed"))

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        return [vector.tolist() for vector in self._model.embed(list(texts))]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([self.query_instruction + text])[0]


class AzureEmbedder:
    batch_size = 256

    def __init__(self) -> None:
        from dotenv import load_dotenv
        from openai import OpenAI

        load_dotenv()
        endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT", "").rstrip("/")
        key = os.environ.get("AZURE_OPENAI_API_KEY", "")
        self.deployment = os.environ.get("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-small")
        if not endpoint or not key:
            raise RuntimeError(
                "Azure embeddings need AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY in .env "
                "(see .env.example), or use the local embedder."
            )
        self.name = self.deployment
        self._client = OpenAI(base_url=f"{endpoint}/openai/v1/", api_key=key)

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for start in range(0, len(texts), self.batch_size):
            batch = list(texts[start : start + self.batch_size])
            response = self._client.embeddings.create(model=self.deployment, input=batch)
            vectors.extend(item.embedding for item in sorted(response.data, key=lambda d: d.index))
        return vectors

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]


class CachedEmbedder:
    """Wraps an embedder; looks up each text in the SQLite cache before calling it."""

    def __init__(self, inner: Embedder, path=None) -> None:
        self.inner = inner
        self.name = inner.name
        path = path or CACHE_DIR / "embeddings.sqlite"
        path.parent.mkdir(parents=True, exist_ok=True)
        # Streamlit reruns the app on a new thread, so the cached connection is shared across
        # threads; the lock keeps it to one user at a time.
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._lock = threading.Lock()
        self._db.execute(
            "CREATE TABLE IF NOT EXISTS vectors (model TEXT, kind TEXT, sha TEXT, vec BLOB, "
            "PRIMARY KEY (model, kind, sha))"
        )

    @staticmethod
    def _sha(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def _lookup(self, kind: str, texts: Sequence[str]) -> dict[str, list[float]]:
        found = {}
        with self._lock:
            for text in texts:
                row = self._db.execute(
                    "SELECT vec FROM vectors WHERE model=? AND kind=? AND sha=?",
                    (self.name, kind, self._sha(text)),
                ).fetchone()
                if row:
                    found[text] = array("f", row[0]).tolist()
        return found

    def _store(self, kind: str, texts: Sequence[str], vectors: Sequence[list[float]]) -> None:
        with self._lock:
            self._db.executemany(
                "INSERT OR REPLACE INTO vectors VALUES (?, ?, ?, ?)",
                [(self.name, kind, self._sha(t), array("f", v).tobytes()) for t, v in zip(texts, vectors)],
            )
            self._db.commit()

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        cached = self._lookup("doc", texts)
        missing = list(dict.fromkeys(t for t in texts if t not in cached))
        if missing:
            vectors = self.inner.embed_documents(missing)
            self._store("doc", missing, vectors)
            cached.update(zip(missing, vectors))
        return [cached[t] for t in texts]

    def embed_query(self, text: str) -> list[float]:
        cached = self._lookup("query", [text])
        if text in cached:
            return cached[text]
        vector = self.inner.embed_query(text)
        self._store("query", [text], [vector])
        return vector


EMBEDDERS = {"local": LocalEmbedder, "azure": AzureEmbedder}
NAME_TO_KIND = {LocalEmbedder.name: "local"}


def get_embedder(kind: str) -> CachedEmbedder:
    if kind not in EMBEDDERS:
        raise ValueError(f"unknown embedder {kind!r}, expected one of {sorted(EMBEDDERS)}")
    return CachedEmbedder(EMBEDDERS[kind]())


def embedder_for_index(name: str) -> CachedEmbedder:
    """The embedder that built an index, from the name stored in its metadata."""
    return get_embedder(NAME_TO_KIND.get(name, "azure"))
