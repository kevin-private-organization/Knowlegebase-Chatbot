import re

import pytest

from ingest.chunker import (
    MAX_TOKENS,
    Article,
    chunk_article,
    chunk_corpus,
    parse_article,
    split_sections,
)
from rag import KB_DIR


def make_article(body: str, **kw) -> Article:
    defaults = dict(slug="test", title="Test article", url="https://example.com/test",
                    category="FAQs", keywords=("Alpha", "Beta"))
    return Article(body=body, **{**defaults, **kw})


def test_parse_article_strips_frontmatter_and_title():
    text = "---\ntitle: 'Why: a test?'\nurl: https://x/y\ncategory: FAQs\n---\n\n# Why: a test?\n\nIntro.\n"
    article = parse_article(text, "y")
    assert article.title == "Why: a test?"
    assert article.body == "Intro."
    assert article.keywords == ()


def test_every_heading_level_starts_a_section():
    body = "Intro.\n\n#### Causes\n\nA.\n\n### 1. First\n\nB.\n\n## Fix\n\nC."
    headings = [s.heading for s in split_sections(body)]
    assert headings == ["", "Causes", "1. First", "Fix"]


def test_code_fence_with_blank_lines_is_one_block():
    body = "Run this:\n\n```\nline one\n\nline two\n```\n\nDone."
    blocks = split_sections(body)[0].blocks
    assert blocks == ["Run this:", "```\nline one\n\nline two\n```", "Done."]


def test_small_sections_are_merged():
    body = "### A\n\nShort.\n\n### B\n\nAlso short."
    chunks = chunk_article(make_article(body))
    assert len(chunks) == 1
    assert chunks[0].sections == ["A", "B"]


def test_heading_only_section_merges_forward():
    body = "#### Possible causes\n\n### 1. No tenant\n\n" + "Select your tenant. " * 60
    chunks = chunk_article(make_article(body))
    assert chunks[0].text.startswith("#### Possible causes")
    assert chunks[0].sections[:2] == ["Possible causes", "1. No tenant"]


def test_large_table_is_split_with_header_repeated():
    header = "| Term | Meaning |\n| --- | --- |"
    rows = "\n".join(f"| T{i} | " + "word " * 30 + "|" for i in range(40))
    chunks = chunk_article(make_article(f"### Glossary\n\n{header}\n{rows}"))
    assert len(chunks) > 1
    for chunk in chunks:
        assert header in chunk.text
        assert chunk.tokens <= MAX_TOKENS
    found = [row for c in chunks for row in re.findall(r"\| T\d+ \|", c.text)]
    assert len(found) == 40  # every row kept exactly once


def test_context_header_and_embed_text():
    chunk = chunk_article(make_article("### Setup\n\nDo the thing."))[0]
    assert chunk.header.splitlines() == [
        "Article: Test article", "Category: FAQs", "Section: Setup", "Keywords: Alpha, Beta",
    ]
    assert chunk.embed_text(with_context=True).startswith("Article: Test article")
    assert chunk.embed_text(with_context=False) == chunk.text


def test_fixed_windows_overlap():
    body = " ".join(f"word{i}" for i in range(1000))
    chunks = chunk_article(make_article(body), strategy="fixed", window=100, overlap=20)
    assert len(chunks) > 1
    assert all(c.tokens <= 101 for c in chunks)


def test_unknown_strategy_rejected():
    with pytest.raises(ValueError):
        chunk_article(make_article("x"), strategy="semantic")


# --- Properties of the real corpus --------------------------------------------------

@pytest.fixture(scope="module")
def heading_chunks():
    return chunk_corpus(KB_DIR, "heading")


def test_corpus_chunks_respect_max_tokens(heading_chunks):
    assert all(c.tokens <= MAX_TOKENS for c in heading_chunks)


def test_corpus_chunk_ids_unique_and_stable(heading_chunks):
    ids = [c.id for c in heading_chunks]
    assert len(ids) == len(set(ids))
    assert [c.id for c in chunk_corpus(KB_DIR, "heading")] == ids


def test_corpus_every_body_line_is_kept(heading_chunks):
    """No text is lost: every non-empty body line appears in some chunk of its article."""
    from ingest.chunker import load_articles

    by_slug: dict[str, str] = {}
    for c in heading_chunks:
        by_slug[c.slug] = by_slug.get(c.slug, "") + "\n" + c.text
    for article in load_articles(KB_DIR):
        text = " ".join(by_slug[article.slug].split())
        for line in article.body.splitlines():
            line = " ".join(line.split())
            if line and len(line) < 300:  # very long lines may be split mid-line
                assert line in text, f"{article.slug}: lost line {line[:60]!r}"
