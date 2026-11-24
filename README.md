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

## Ask questions

Needs `.env` and the Azure index (`uv run python -m ingest.build_index --embedder azure`):

```
uv run python -m app.cli "Why is my screen offline?"     # one question; --show-context, --json
uv run python -m app.cli                                 # interactive
uv run streamlit run app/streamlit_app.py                # web app on http://localhost:8501
```

Each question is answered on its own from the top 5 knowledge base articles, with citations. The
guardrails are described in [docs/design.md](docs/design.md), section 8.

## Evaluate

```
uv run python -m eval.retrieval                          # retrieval: Hit@k and MRR, no chat model
uv run python -m eval.answers answer --run B0 --split dev
uv run python -m eval.answers judge --run B0             # gpt-5.4 as judge, cached
uv run python -m eval.answers report                     # eval/results/answers/summary.md
```

Results are committed in `eval/results/`; the design doc (section 9.4) discusses them.

## Tests

```
uv run pytest
```
