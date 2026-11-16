"""Split converted KB articles (data/kb/*.md) into retrieval chunks.

Three strategies, compared in the evaluation (docs/design.md, section 5):

- ``heading`` (baseline): split at every heading, merge small sections, split large
  ones at block boundaries, and split tables by rows with the header row repeated.
- ``article``: one chunk per article.
- ``fixed``: fixed token windows with overlap, ignoring structure.

Each chunk keeps its display ``text`` (what the chat model sees) and a ``header``
(article title, category, section, keywords) that can be prefixed before embedding.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import tiktoken
import yaml

MIN_TOKENS = 80
MAX_TOKENS = 400
FIXED_WINDOW = 300
FIXED_OVERLAP = 50
STRATEGIES = ("heading", "article", "fixed")

HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


@lru_cache(maxsize=1)
def _encoding() -> tiktoken.Encoding:
    # cl100k_base is the tokenizer of the text-embedding-3 models.
    return tiktoken.get_encoding("cl100k_base")


def count_tokens(text: str) -> int:
    return len(_encoding().encode(text))


@dataclass(frozen=True)
class Article:
    slug: str
    title: str
    url: str
    category: str
    keywords: tuple[str, ...]
    body: str  # markdown without frontmatter and without the "# Title" line


@dataclass
class Chunk:
    id: str
    slug: str
    title: str
    url: str
    category: str
    sections: list[str]
    text: str
    header: str
    tokens: int

    def embed_text(self, with_context: bool) -> str:
        return f"{self.header}\n\n{self.text}" if with_context else self.text

    def metadata(self) -> dict:
        return {
            "slug": self.slug,
            "title": self.title,
            "url": self.url,
            "category": self.category,
            "sections": " / ".join(self.sections),
            "tokens": self.tokens,
        }


@dataclass
class _Section:
    level: int
    heading: str
    blocks: list[str] = field(default_factory=list)

    def heading_line(self) -> str:
        return f"{'#' * self.level} {self.heading}" if self.heading else ""


# ---------------------------------------------------------------------------
# Loading


def parse_article(text: str, slug: str) -> Article:
    if not text.startswith("---\n"):
        raise ValueError(f"{slug}: missing YAML frontmatter")
    _, frontmatter, body = text.split("---\n", 2)
    meta = yaml.safe_load(frontmatter)
    body = body.lstrip("\n")
    if body.startswith("# "):
        body = body.split("\n", 1)[1] if "\n" in body else ""
    return Article(
        slug=slug,
        title=meta["title"],
        url=meta["url"],
        category=meta.get("category", ""),
        keywords=tuple(meta.get("keywords", [])),
        body=body.strip("\n"),
    )


def load_articles(kb_dir: Path) -> list[Article]:
    return [
        parse_article(path.read_text(encoding="utf-8"), path.stem)
        for path in sorted(kb_dir.glob("*.md"))
    ]


# ---------------------------------------------------------------------------
# Markdown structure


def _is_table_line(line: str) -> bool:
    return line.lstrip().startswith("|")


def split_sections(body: str) -> list[_Section]:
    """Split markdown into sections at every heading, whatever its level.

    Heading levels in this KB are not reliably nested (an h4 can precede an h3),
    so no hierarchy is built: each heading simply starts a new section. Inside a
    section, text is split into blocks at blank lines; tables and fenced code are
    always kept as single blocks.
    """
    sections = [_Section(level=0, heading="")]
    block: list[str] = []
    in_fence = False

    def flush() -> None:
        if block:
            sections[-1].blocks.append("\n".join(block))
            block.clear()

    for line in body.splitlines():
        if line.startswith("```"):
            if not in_fence:
                flush()
            block.append(line)
            in_fence = not in_fence
            if not in_fence:
                flush()
            continue
        if in_fence:
            block.append(line)
            continue
        match = HEADING.match(line)
        if match:
            flush()
            sections.append(_Section(level=len(match.group(1)), heading=match.group(2)))
            continue
        if not line.strip():
            flush()
            continue
        if block and _is_table_line(line) != _is_table_line(block[-1]):
            flush()
        block.append(line)
    flush()
    return [s for s in sections if s.blocks or s.heading]


def _split_long_text(text: str, limit: int) -> list[str]:
    """Split a non-table block at line, then sentence, then token boundaries."""
    if count_tokens(text) <= limit:
        return [text]
    pieces = text.splitlines() if "\n" in text else SENTENCE_END.split(text)
    if len(pieces) == 1:
        tokens = _encoding().encode(text)
        return [_encoding().decode(tokens[i : i + limit]) for i in range(0, len(tokens), limit)]
    joiner = "\n" if "\n" in text else " "
    return _pack(pieces, limit, joiner, prefix=None)


def _split_table(table: str, limit: int) -> list[str]:
    lines = table.splitlines()
    if count_tokens(table) <= limit or len(lines) <= 3:
        return [table]
    header = "\n".join(lines[:2])  # header row + separator row
    return _pack(lines[2:], limit, "\n", prefix=header)


def _pack(pieces: list[str], limit: int, joiner: str, prefix: str | None) -> list[str]:
    """Greedily join pieces into groups under ``limit`` tokens (prefix repeated)."""
    groups: list[str] = []
    current: list[str] = []
    for piece in pieces:
        candidate = joiner.join(([prefix] if prefix else []) + current + [piece])
        if current and count_tokens(candidate) > limit:
            groups.append(joiner.join(([prefix] if prefix else []) + current))
            current = []
        if not current and count_tokens(piece) > limit and prefix is None:
            groups.extend(_split_long_text(piece, limit))
            continue
        current.append(piece)
    if current:
        groups.append(joiner.join(([prefix] if prefix else []) + current))
    return groups


# ---------------------------------------------------------------------------
# Strategies


@dataclass
class _Unit:
    headings: list[str]
    text: str
    has_body: bool

    @property
    def tokens(self) -> int:
        return count_tokens(self.text)


def _section_units(section: _Section, max_tokens: int) -> list[_Unit]:
    heading_line = section.heading_line()
    headings = [section.heading] if section.heading else []
    if not section.blocks:
        return [_Unit(headings, heading_line, has_body=False)]

    budget = max_tokens - count_tokens(heading_line) - 2
    parts: list[str] = []
    for block in section.blocks:
        splitter = _split_table if _is_table_line(block.splitlines()[0]) else _split_long_text
        parts.extend(splitter(block, budget))

    groups: list[list[str]] = []
    current: list[str] = []
    for part in parts:
        if current and count_tokens("\n\n".join(current + [part])) > budget:
            groups.append(current)
            current = []
        current.append(part)
    if current:
        groups.append(current)

    return [
        _Unit(headings, "\n\n".join(([heading_line] if heading_line else []) + group), has_body=True)
        for group in groups
    ]


def _merge_units(units: list[_Unit], min_tokens: int, max_tokens: int) -> list[_Unit]:
    merged: list[_Unit] = []
    for unit in units:
        if merged:
            last = merged[-1]
            joined = f"{last.text}\n\n{unit.text}"
            fits = count_tokens(joined) <= max_tokens
            if not last.has_body or (last.tokens < min_tokens and fits):
                merged[-1] = _Unit(last.headings + unit.headings, joined, has_body=True)
                continue
        merged.append(unit)
    # A small trailing unit joins the previous one when it fits.
    if len(merged) > 1 and merged[-1].tokens < min_tokens:
        joined = f"{merged[-2].text}\n\n{merged[-1].text}"
        if count_tokens(joined) <= max_tokens:
            last = merged.pop()
            merged[-1] = _Unit(merged[-1].headings + last.headings, joined, has_body=True)
    return merged


def _heading_chunks(article: Article, min_tokens: int, max_tokens: int) -> list[tuple[list[str], str]]:
    units: list[_Unit] = []
    for section in split_sections(article.body):
        units.extend(_section_units(section, max_tokens))
    return [(u.headings, u.text) for u in _merge_units(units, min_tokens, max_tokens)]


def _fixed_chunks(article: Article, window: int, overlap: int) -> list[tuple[list[str], str]]:
    tokens = _encoding().encode(article.body)
    step = window - overlap
    starts = range(0, max(len(tokens) - overlap, 1), step)
    return [([], _encoding().decode(tokens[s : s + window])) for s in starts]


def context_header(article: Article, sections: list[str]) -> str:
    lines = [f"Article: {article.title}"]
    if article.category:
        lines.append(f"Category: {article.category}")
    if sections:
        lines.append(f"Section: {' / '.join(sections)}")
    if article.keywords:
        lines.append(f"Keywords: {', '.join(article.keywords)}")
    return "\n".join(lines)


def chunk_article(
    article: Article,
    strategy: str = "heading",
    min_tokens: int = MIN_TOKENS,
    max_tokens: int = MAX_TOKENS,
    window: int = FIXED_WINDOW,
    overlap: int = FIXED_OVERLAP,
) -> list[Chunk]:
    if strategy == "heading":
        pieces = _heading_chunks(article, min_tokens, max_tokens)
    elif strategy == "article":
        pieces = [([], article.body)]
    elif strategy == "fixed":
        pieces = _fixed_chunks(article, window, overlap)
    else:
        raise ValueError(f"unknown strategy {strategy!r}, expected one of {STRATEGIES}")

    return [
        Chunk(
            id=f"{article.slug}::{i:03d}",
            slug=article.slug,
            title=article.title,
            url=article.url,
            category=article.category,
            sections=sections,
            text=text.strip(),
            header=context_header(article, sections),
            tokens=count_tokens(text.strip()),
        )
        for i, (sections, text) in enumerate(pieces)
        if text.strip()
    ]


def chunk_corpus(kb_dir: Path, strategy: str = "heading") -> list[Chunk]:
    return [chunk for article in load_articles(kb_dir) for chunk in chunk_article(article, strategy)]
