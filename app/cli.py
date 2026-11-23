"""Terminal chatbot.

Usage:
    uv run python -m app.cli "Why is my screen offline?"     # one question
    uv run python -m app.cli                                 # interactive; empty line or Ctrl+C quits
    uv run python -m app.cli "What is SoV?" --show-context --json

Needs the Azure index (uv run python -m ingest.build_index --embedder azure) and .env.
"""

from __future__ import annotations

import argparse
import json
import sys

from rag.llm import ModelError
from rag.pipeline import Answer, Pipeline


def render(answer: Answer, show_context: bool = False) -> str:
    lines = [answer.answer, ""]
    if answer.cited_sources:
        lines.append("Sources:")
        lines += [f"  [{s.n}] {s.title} - {s.url}" for s in answer.cited_sources]
    details = [f"{answer.latency_s:.1f} s", f"best similarity {answer.best_similarity:.3f}"]
    if answer.refused_by:
        details.append(f"refused by {answer.refused_by}")
    if answer.usage:
        details.append(f"{answer.usage['prompt_tokens']} in / {answer.usage['completion_tokens']} out tokens")
    if answer.input_flags:
        details.append("input flagged: " + ", ".join(answer.input_flags))
    if answer.invalid_citations:
        details.append("removed invalid citations: " + ", ".join(map(str, answer.invalid_citations)))
    if answer.uncited:
        details.append("no citations")
    lines.append("(" + "; ".join(details) + ")")
    if show_context:
        for s in answer.sources:
            lines += ["", f"--- [{s.n}] {s.title} (sim {s.similarity:.3f}, {', '.join(s.chunk_ids)})", s.text]
    return "\n".join(lines)


def answer_one(pipeline: Pipeline, question: str, args: argparse.Namespace) -> None:
    try:
        answer = pipeline.ask(question)
    except ModelError as error:
        print(f"The model gave no usable answer ({error}). Please try again.")
        return
    print(json.dumps(answer.to_dict(), ensure_ascii=False, indent=2) if args.json else render(answer, args.show_context))


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask the DoohClick knowledge base chatbot.")
    parser.add_argument("question", nargs="?")
    parser.add_argument("--index", help="Chroma index (default: heading-ctx with Azure embeddings)")
    parser.add_argument("--show-context", action="store_true", help="print the sources sent to the model")
    parser.add_argument("--json", action="store_true", help="print the full result as JSON")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles default to cp1252

    pipeline = Pipeline.from_env(args.index)
    if args.question:
        answer_one(pipeline, args.question, args)
        return
    print("DoohClick knowledge base chatbot. Each question is answered on its own. Empty line quits.")
    try:
        while question := input("\n> ").strip():
            print()
            answer_one(pipeline, question, args)
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
