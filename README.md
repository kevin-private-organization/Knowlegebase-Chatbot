# DoohClick knowledge base chatbot

A retrieval-augmented generation (RAG) chatbot that answers questions about the DoohClick platform from
its public knowledge base, cites the articles it used, and refuses questions outside that scope.

Course assignment PAI26VTD (*Alternativ B: chattbot med RAG*). Design and evaluation plan:
[docs/design.md](docs/design.md).

## Setup

Requires [uv](https://docs.astral.sh/uv/). Python 3.12 is installed by uv if missing.

```
uv sync
cp .env.example .env   # fill in Azure endpoint, key and deployment names
```

## Convert the knowledge base export

```
uv run python -m ingest.convert_hubspot_csv data/raw/<hubspot-export>.csv --out data/kb
```

Writes one markdown file per published article to `data/kb/` plus `data/kb/manifest.csv`.

## Build an index and search it

No Azure key needed with the local embedding model (`BAAI/bge-small-en-v1.5`, downloaded on first run):

```
uv run python -m ingest.build_index                      # heading chunks, local embeddings
uv run python -m ingest.build_index --strategy all       # also article and fixed-window chunks
uv run python -m ingest.build_index --embedder azure     # text-embedding-3-small (needs .env)
uv run python -m rag.retriever "Why is my screen offline?" -k 5
```

## Tests

```
uv run pytest
```
