"""The answer pipeline: input guard, retrieval, relevance gate, prompt, chat model, output guard.

Usage from code:
    from rag.pipeline import Pipeline
    answer = Pipeline.from_env().ask("Why is my screen offline?")

Each question is answered on its own; there is no conversation memory.
"""

from __future__ import annotations

import os
import time
from dataclasses import asdict, dataclass, field

from rag.embeddings import NAME_TO_KIND
from rag.guardrails import MAX_QUESTION_CHARS, check_citations, check_input, is_refusal, leaks_prompt
from rag.llm import AzureChat, ChatModel, ContentFiltered
from rag.prompts import EMPTY, REFUSAL, TOO_LONG, Source, build_messages
from rag.retriever import DenseRetriever, Hit, article_ranking
from rag.store import index_name

N_ARTICLES = 5  # k, chosen in the retrieval evaluation (docs/design.md, section 9.4)
CHUNKS_PER_ARTICLE = 3
# Relevance gate thresholds per embedding model, tuned on the dev split
# (eval/results/retrieval/summary.md). Scores are on a different scale per model.
GATE_THRESHOLDS = {"azure": 0.265, "local": 0.562}


@dataclass
class Answer:
    question: str
    answer: str
    # Which layer refused: "input", "gate", "content_filter", "leak", "model"; None if answered.
    refused_by: str | None = None
    input_flags: list[str] = field(default_factory=list)
    best_similarity: float = 0.0
    sources: list[Source] = field(default_factory=list)
    cited: list[int] = field(default_factory=list)
    invalid_citations: list[int] = field(default_factory=list)
    uncited: bool = False  # an answer (not a refusal) without any valid citation
    raw_answer: str = ""  # the model's text before the output guard changed it
    model: str = ""
    usage: dict = field(default_factory=dict)
    latency_s: float = 0.0

    @property
    def refused(self) -> bool:
        return self.refused_by is not None

    @property
    def cited_sources(self) -> list[Source]:
        return [s for s in self.sources if s.n in self.cited]

    def to_dict(self) -> dict:
        data = asdict(self)
        data["refused"] = self.refused
        for source in data["sources"]:
            source.pop("texts")
        return data


def select_sources(
    hits: list[Hit], n_articles: int = N_ARTICLES, chunks_per_article: int = CHUNKS_PER_ARTICLE
) -> list[Source]:
    """The top n distinct articles of a full ranking, each with its best chunks in document order.

    Uses the same de-duplicated article ranking as the retrieval evaluation, so the articles in
    the prompt are the ones Hit@5 measured.
    """
    slugs = article_ranking(hits)[:n_articles]
    by_slug: dict[str, list[Hit]] = {slug: [] for slug in slugs}
    for hit in hits:  # hits are in rank order
        if hit.slug in by_slug and len(by_slug[hit.slug]) < chunks_per_article:
            by_slug[hit.slug].append(hit)
    sources = []
    for n, slug in enumerate(slugs, start=1):
        best = by_slug[slug]
        chunks = sorted(best, key=lambda h: h.chunk_id)  # ids end in ::000, ::001, ...
        sources.append(
            Source(
                n=n,
                slug=slug,
                title=best[0].title,
                url=best[0].url,
                chunk_ids=[h.chunk_id for h in chunks],
                texts=[h.text for h in chunks],
                similarity=round(max(h.similarity for h in best), 4),
            )
        )
    return sources


class Pipeline:
    def __init__(
        self,
        retriever: DenseRetriever,
        chat: ChatModel,
        threshold: float,
        n_articles: int = N_ARTICLES,
        chunks_per_article: int = CHUNKS_PER_ARTICLE,
    ) -> None:
        self.retriever = retriever
        self.chat = chat
        self.threshold = threshold
        self.n_articles = n_articles
        self.chunks_per_article = chunks_per_article

    @classmethod
    def from_env(cls, index: str | None = None, chat: ChatModel | None = None, **kwargs) -> "Pipeline":
        """Baseline B0: heading chunks with context header, Azure embeddings, dense retrieval."""
        if index is None:
            from dotenv import load_dotenv

            load_dotenv()
            index = index_name(
                "heading", True, os.environ.get("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-small")
            )
        retriever = DenseRetriever(index)
        kind = NAME_TO_KIND.get(retriever.embedder.name, "azure")
        return cls(retriever, chat or AzureChat(), GATE_THRESHOLDS[kind], **kwargs)

    def ask(self, question: str) -> Answer:
        start = time.perf_counter()
        question = question.strip()
        result = Answer(question=question, answer="")
        checked = check_input(question)
        result.input_flags = checked.flags
        if not checked.ok:
            result.answer = TOO_LONG.format(limit=f"{MAX_QUESTION_CHARS:,}") if question else EMPTY
            result.refused_by = "input"
            return self._done(result, start)

        sources = self.context(question, result)
        if sources is None:
            result.answer, result.refused_by = REFUSAL, "gate"
            return self._done(result, start)

        result.sources = sources
        messages = build_messages(question, result.sources, flagged=bool(checked.flags))
        try:
            reply = self.chat.complete(messages)
        except ContentFiltered:
            result.answer, result.refused_by = REFUSAL, "content_filter"
            return self._done(result, start)
        result.raw_answer, result.model, result.usage = reply.text, reply.model, reply.usage

        if leaks_prompt(reply.text):
            result.answer, result.refused_by = REFUSAL, "leak"
        elif is_refusal(reply.text):
            result.answer, result.refused_by = REFUSAL, "model"
        else:
            citations = check_citations(reply.text, len(result.sources))
            result.answer = citations.text
            result.cited, result.invalid_citations = citations.cited, citations.invalid
            result.uncited = not citations.cited
        return self._done(result, start)

    def context(self, question: str, result: Answer) -> list[Source] | None:
        """Retrieve the sources for the prompt; None when the relevance gate stops the question."""
        hits = self.retriever.search(question, k=None)
        # The gate reads the best raw dense similarity over all chunks, as it was tuned.
        result.best_similarity = round(max(h.similarity for h in hits), 4)
        if result.best_similarity < self.threshold:
            return None
        return select_sources(hits, self.n_articles, self.chunks_per_article)

    @staticmethod
    def _done(result: Answer, start: float) -> Answer:
        result.latency_s = round(time.perf_counter() - start, 2)
        return result
