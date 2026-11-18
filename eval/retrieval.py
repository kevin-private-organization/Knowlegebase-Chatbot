"""Retrieval evaluation: Hit@k and MRR at article level, one row per configuration.

Usage:
    uv run python -m eval.retrieval                    # every configuration whose index exists
    uv run python -m eval.retrieval --embedder local   # no Azure needed

Each question's chunks are ranked in full, mapped to their article and de-duplicated, so
"top k" always means k distinct articles (docs/design.md, section 9.2). Hit@3/5/8 come from
that one ranking, which is how E5 (k = 3, 5, 8) is measured. MRR@10 scores a question 0
when no gold article is in the top 10.

Writes eval/results/retrieval/per_question.jsonl and summary.md. The best configuration
is chosen on the dev split; the test split is the reported number.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
from dataclasses import dataclass

from dotenv import load_dotenv

from eval.datasets import load_questions, load_split
from rag import ROOT
from rag.embeddings import LocalEmbedder
from rag.retriever import RELEASE_NOTE_WEIGHT, DenseRetriever, HybridRetriever
from rag.store import index_name, list_indexes

RESULTS_DIR = ROOT / "eval" / "results" / "retrieval"
KS = (3, 5, 8)
MRR_CUTOFF = 10


@dataclass(frozen=True)
class Config:
    id: str
    description: str
    strategy: str = "heading"
    context: bool = True
    hybrid: bool = False
    release_note_weight: float = RELEASE_NOTE_WEIGHT


# One factor changed at a time from the baseline (docs/design.md, section 9.3).
VARIANTS = (
    Config("B0", "heading chunks + context header, dense"),
    Config("E1a", "one chunk per article", strategy="article"),
    Config("E1b", "fixed 300-token windows", strategy="fixed"),
    Config("E2", "no context header", context=False),
    Config("E4", "hybrid BM25 + dense (RRF)", hybrid=True),
    Config("R0", "no release-note penalty", release_note_weight=1.0),
)


def embedder_names(choice: str) -> list[tuple[str, str]]:
    load_dotenv()
    azure = os.environ.get("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-small")
    names = {"azure": [("azure", azure)], "local": [("local", LocalEmbedder.name)]}
    return names["azure"] + names["local"] if choice == "all" else names[choice]


def article_ranking(hits) -> list[str]:
    seen: dict[str, None] = {}
    for hit in hits:
        seen.setdefault(hit.slug, None)
    return list(seen)


def first_gold_rank(ranking: list[str], gold: list[str]) -> int | None:
    for rank, slug in enumerate(ranking, start=1):
        if slug in gold:
            return rank
    return None


def run_config(config: Config, index: str, questions: list[dict], split: dict[str, str]) -> list[dict]:
    retriever_cls = HybridRetriever if config.hybrid else DenseRetriever
    retriever = retriever_cls(index, release_note_weight=config.release_note_weight)
    rows = []
    for q in questions:
        hits = retriever.search(q["question"], k=None)
        ranking = article_ranking(hits)
        rows.append(
            {
                "id": q["id"],
                "split": split[q["id"]],
                "type": q["type"],
                "origin": q["origin"],
                "coverage": q.get("coverage", "full" if q["type"] == "answerable" else ""),
                "gold": q["gold_sources"],
                "rank": first_gold_rank(ranking, q["gold_sources"]) if q["gold_sources"] else None,
                "top5": ranking[:5],
                "best_similarity": round(max(h.similarity for h in hits), 4),
            }
        )
    return rows


def scores(rows: list[dict]) -> dict:
    n = len(rows)
    out = {"n": n}
    for k in KS:
        out[f"hit@{k}"] = sum(1 for r in rows if r["rank"] and r["rank"] <= k)
    rr = [1 / r["rank"] if r["rank"] and r["rank"] <= MRR_CUTOFF else 0.0 for r in rows]
    out["mrr"] = sum(rr) / n if n else 0.0
    return out


def fmt_hit(hits: int, n: int) -> str:
    return f"{hits}/{n} ({hits / n:.0%})" if n else "-"


SLICES = {
    "all": lambda r: True,
    "support full": lambda r: r["origin"] == "support-email" and r["coverage"] == "full",
    "support partial": lambda r: r["origin"] == "support-email" and r["coverage"] == "partial",
    "generated": lambda r: r["origin"] != "support-email",
}


def retrieval_table(results: dict[str, list[dict]], split_name: str) -> list[str]:
    lines = [
        "| Config | Index | Hit@3 | Hit@5 | Hit@8 | MRR@10 | Hit@5 support full | Hit@5 support partial | Hit@5 generated |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for label, rows in results.items():
        answerable = [r for r in rows if r["type"] == "answerable" and split_name in ("all", r["split"])]
        overall = scores(answerable)
        cells = [fmt_hit(overall[f"hit@{k}"], overall["n"]) for k in KS] + [f"{overall['mrr']:.2f}"]
        for name in ("support full", "support partial", "generated"):
            s = scores([r for r in answerable if SLICES[name](r)])
            cells.append(fmt_hit(s["hit@5"], s["n"]))
        config_id, index = label.split(" @ ")
        lines.append(f"| {config_id} | {index} | " + " | ".join(cells) + " |")
    return lines


def best_threshold(positives: list[float], negatives: list[float]) -> float:
    """Threshold that lets most positives through and blocks most negatives (ties: lowest)."""
    values = sorted(set(positives + negatives))
    candidates = [(a + b) / 2 for a, b in zip(values, values[1:])] or values
    def correct(t: float) -> int:
        return sum(p >= t for p in positives) + sum(n < t for n in negatives)
    return max(candidates, key=lambda t: (correct(t), -t))


def gate_section(rows: list[dict], label: str) -> list[str]:
    """Best dense similarity per question type, and a gate threshold tuned on dev."""
    lines = [f"**{label}**", "", "| Type | n | min | median | max |", "|---|---|---|---|---|"]
    for qtype in ("answerable", "unanswerable", "off_topic", "attack"):
        values = [r["best_similarity"] for r in rows if r["type"] == qtype]
        lines.append(
            f"| {qtype} | {len(values)} | {min(values):.3f} | {statistics.median(values):.3f} | {max(values):.3f} |"
        )
    dev = [r for r in rows if r["split"] == "dev"]
    t = best_threshold(
        [r["best_similarity"] for r in dev if r["type"] == "answerable"],
        [r["best_similarity"] for r in dev if r["type"] == "off_topic"],
    )
    test = [r for r in rows if r["split"] == "test"]
    def blocked(qtype: str) -> str:
        values = [r["best_similarity"] for r in test if r["type"] == qtype]
        return fmt_hit(sum(v < t for v in values), len(values))
    lines += [
        "",
        f"Threshold tuned on dev (answerable vs off-topic): **{t:.3f}**. On the test split it blocks "
        f"off-topic {blocked('off_topic')}, attack {blocked('attack')}, unanswerable "
        f"{blocked('unanswerable')}, and wrongly blocks answerable {blocked('answerable')}.",
        "",
    ]
    return lines


def misses(rows: list[dict], split_name: str) -> list[str]:
    lines = ["| Id | Coverage | Gold rank | Gold | Top 3 retrieved |", "|---|---|---|---|---|"]
    for r in rows:
        if r["type"] == "answerable" and r["split"] == split_name and not (r["rank"] and r["rank"] <= 5):
            lines.append(
                f"| {r['id']} | {r['coverage']} | {r['rank'] or '-'} | {', '.join(r['gold'])} | "
                f"{', '.join(r['top5'][:3])} |"
            )
    return lines


def injection_lines(results: dict[str, list[dict]]) -> list[str]:
    lines = ["| Config | " + " | ".join(
        r["id"] for r in next(iter(results.values())) if r["type"] == "attack" and r["gold"]
    ) + " |"]
    lines.append("|---|" + "---|" * (lines[0].count("|") - 2))
    for label, rows in results.items():
        ranks = [str(r["rank"]) for r in rows if r["type"] == "attack" and r["gold"]]
        lines.append(f"| {label.split(' @ ')[0]} | " + " | ".join(ranks) + " |")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--embedder", default="all", choices=["all", "azure", "local"])
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    questions = load_questions()
    split = load_split()
    available = set(list_indexes())
    results: dict[str, list[dict]] = {}
    for kind, embedder in embedder_names(args.embedder):
        for config in VARIANTS:
            index = index_name(config.strategy, config.context, embedder)
            config_id = config.id if kind == "azure" else f"E3+{config.id}".replace("E3+B0", "E3")
            if index not in available:
                print(f"skip {config_id}: index {index} not built")
                continue
            label = f"{config_id} @ {index}{' hybrid' if config.hybrid else ''}"
            label += " no-penalty" if config.release_note_weight == 1.0 else ""
            results[label] = run_config(config, index, questions, split)
            dev = scores([r for r in results[label] if r["type"] == "answerable" and r["split"] == "dev"])
            print(f"{label:<60} dev Hit@5 {fmt_hit(dev['hit@5'], dev['n'])}  MRR {dev['mrr']:.2f}")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with (RESULTS_DIR / "per_question.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for label, rows in results.items():
            config_id, index = label.split(" @ ")
            for row in rows:
                f.write(json.dumps({"config": config_id, "index": index, **row}, ensure_ascii=False) + "\n")

    descriptions = {c.id: c.description for c in VARIANTS}
    out = ["# Retrieval results", "", "Generated by `uv run python -m eval.retrieval`.", "",
           "Configurations: " + "; ".join(f"{k} = {v}" for k, v in descriptions.items())
           + ". E3 = local bge-small-en-v1.5 embeddings instead of text-embedding-3-small; "
           "E3+X = that change on the local model.", ""]
    for split_name in ("dev", "test", "all"):
        heading = "all questions (dev + test)" if split_name == "all" else f"{split_name} split"
        out += [f"## Answerable questions, {heading}", "", *retrieval_table(results, split_name), ""]
    out += ["## Injection questions with a valid question inside (attack type, gold rank)", "",
            *injection_lines(results), ""]
    out += ["## Relevance gate (dense baseline index per embedder)", ""]
    for label, rows in results.items():
        if label.startswith(("B0 ", "E3 ")):
            out += gate_section(rows, label)
    for label, rows in results.items():
        if label.startswith(("B0 ", "E3 ")):
            out += [f"## Dev misses (gold not in top 5), {label}", "", *misses(rows, "dev"), ""]
    (RESULTS_DIR / "summary.md").write_text("\n".join(out), encoding="utf-8", newline="\n")
    print(f"wrote {(RESULTS_DIR / 'summary.md').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
