"""Convert a HubSpot knowledge base CSV export into one markdown file per article.

Usage:
    uv run python -m ingest.convert_hubspot_csv data/raw/<export>.csv --out data/kb

Only published, non-archived articles are written. Each of those gets a row in
<out>/manifest.csv (with the reason when it is still skipped, e.g. a stub).
Drafts and archived articles are only counted, never listed, so their titles
stay out of the repository.
The output is deterministic: the same CSV always produces byte-identical files.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse

import yaml
from bs4 import BeautifulSoup, NavigableString
from markdownify import MarkdownConverter

# Articles shorter than this (body words) carry no answer worth retrieving.
STUB_WORD_LIMIT = 15

# Characters normalised to plain equivalents so retrieval and keyword search
# do not treat "non-breaking" variants as different tokens.
CHAR_MAP = str.maketrans({
    " ": " ",   # no-break space
    "‑": "-",   # non-breaking hyphen
    "​": "",    # zero-width space
})

HEADING_TAGS = ["h1", "h2", "h3", "h4", "h5", "h6"]


@dataclass
class Article:
    slug: str
    title: str
    subtitle: str
    url: str
    category: str
    subcategory: str
    keywords: list[str]
    last_modified: str
    language: str
    status: str
    archived: bool
    body_html: str
    notes: list[str] = field(default_factory=list)


def slug_from_url(url: str) -> str:
    path = urlparse(url).path.rstrip("/")
    return path.rsplit("/", 1)[-1].lower()


def epoch_ms_to_iso(value: str) -> str:
    return datetime.fromtimestamp(int(value) / 1000, UTC).date().isoformat()


def read_articles(csv_path: Path) -> list[Article]:
    csv.field_size_limit(sys.maxsize if sys.maxsize < 2**31 else 2**31 - 1)
    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return [
        Article(
            slug=slug_from_url(r["Article URL"]),
            title=" ".join(r["Article title"].translate(CHAR_MAP).split()),
            subtitle=" ".join(r["Article subtitle"].translate(CHAR_MAP).split()),
            url=r["Article URL"].strip(),
            category=r["Category"].strip(),
            subcategory=r["Subcategory"].strip(),
            keywords=[k.strip() for k in r["Keywords"].split(",") if k.strip()],
            last_modified=epoch_ms_to_iso(r["Last modified date"]),
            language=r["Article language"].strip(),
            status=r["Status"].strip(),
            archived=r["Archived"].strip().lower() == "true",
            body_html=r["Article body"],
        )
        for r in rows
    ]


def clean_html(html: str) -> BeautifulSoup:
    """Remove HubSpot editor noise before markdown conversion."""
    soup = BeautifulSoup(html.translate(CHAR_MAP), "html.parser")

    # Wrapper tags that add nothing to the text.
    for tag in soup.find_all(["span", "div", "font"]):
        tag.unwrap()

    # Bold inside a heading would render as "### **Title**".
    for heading in soup.find_all(HEADING_TAGS):
        for inner in heading.find_all(["strong", "b", "em", "i"]):
            inner.unwrap()

    # <li><p>text</p></li> renders as loose lists with blank lines.
    for li in soup.find_all("li"):
        for p in li.find_all("p", recursive=False):
            p.unwrap()

    # Table cells must stay on one line in a markdown table.
    for cell in soup.find_all(["td", "th"]):
        for br in cell.find_all("br"):
            br.replace_with(" ")
        for block in cell.find_all(["p", "ul", "ol", "li"]):
            block.insert_after(NavigableString(" "))
            block.unwrap()

    # Spacer paragraphs (<p>&nbsp;</p>) and empty headings.
    for tag in soup.find_all(["p", *HEADING_TAGS]):
        if not tag.get_text(strip=True) and not tag.find("img"):
            tag.decompose()

    # Editor attributes (dir="ltr", style=..., class=...).
    for tag in soup.find_all(True):
        tag.attrs = {k: v for k, v in tag.attrs.items() if k in ("href", "alt", "src")}

    return soup


# Alt text HubSpot generates automatically; it describes nothing specific.
GENERIC_ALT = re.compile(r"AI-generated content may be incorrect|^an? (screenshot|image|picture) of", re.I)


class KbConverter(MarkdownConverter):
    """Images become a visible placeholder: the bot cannot see screenshots."""

    def convert_img(self, el, text, parent_tags):
        alt = " ".join((el.get("alt") or "").split())
        if not alt or GENERIC_ALT.search(alt):
            return "[Screenshot]"
        return f"[Screenshot: {alt}]"


def to_markdown(soup: BeautifulSoup) -> str:
    md = KbConverter(
        heading_style="ATX",
        bullets="-",
        strong_em_symbol="*",
        table_infer_header=True,
        escape_underscores=False,
        escape_asterisks=False,
    ).convert_soup(soup)
    md = md.translate(CHAR_MAP)
    md = "\n".join(line.rstrip() for line in md.splitlines())
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"


def heading_levels(soup: BeautifulSoup) -> list[int]:
    return [int(h.name[1]) for h in soup.find_all(HEADING_TAGS)]


def word_count(md: str) -> int:
    return len(re.findall(r"\w+", md))


def frontmatter(a: Article, stats: dict) -> str:
    meta = {
        "title": a.title,
        "subtitle": a.subtitle or None,
        "url": a.url,
        "category": a.category or None,
        "subcategory": a.subcategory or None,
        "keywords": a.keywords,
        "last_modified": a.last_modified,
        "language": a.language,
        "images": stats["images"],
        "tables": stats["tables"],
        "words": stats["words"],
    }
    meta = {k: v for k, v in meta.items() if v not in (None, [])}
    dumped = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=10_000)
    return f"---\n{dumped}---\n"


def convert(csv_path: Path, out_dir: Path) -> int:
    articles = read_articles(csv_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.md"):
        old.unlink()

    seen: dict[str, str] = {}
    manifest = []
    written = 0
    unpublished = 0

    for a in sorted(articles, key=lambda x: (x.slug, x.title)):
        if a.status != "PUBLISHED" or a.archived:
            unpublished += 1
            continue

        soup = clean_html(a.body_html)
        body_md = to_markdown(soup)
        levels = heading_levels(soup)
        stats = {
            "images": len(soup.find_all("img")),
            "tables": len(soup.find_all("table")),
            "words": word_count(body_md),
        }

        skip = None
        if not a.body_html.strip():
            skip = "empty body"
        elif stats["words"] < STUB_WORD_LIMIT:
            skip = f"stub ({stats['words']} words)"
        elif a.slug in seen:
            skip = f"duplicate slug of '{seen[a.slug]}'"

        if levels and levels[0] > min(levels):
            a.notes.append(f"heading levels not nested (first h{levels[0]}, later h{min(levels)})")
        if stats["images"]:
            a.notes.append(f"{stats['images']} screenshot(s) replaced by placeholders")

        if skip is None:
            seen[a.slug] = a.title
            lead = f"{a.subtitle}\n\n" if a.subtitle else ""
            doc = f"{frontmatter(a, stats)}\n# {a.title}\n\n{lead}{body_md}"
            (out_dir / f"{a.slug}.md").write_text(doc, encoding="utf-8", newline="\n")
            written += 1

        manifest.append({
            "slug": a.slug,
            "title": a.title,
            "category": a.category,
            "written":"yes" if skip is None else "no",
            "skip_reason": skip or "",
            "words": stats["words"],
            "images": stats["images"],
            "tables": stats["tables"],
            "last_modified": a.last_modified,
            "notes": "; ".join(a.notes),
        })

    with (out_dir / "manifest.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(manifest[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(manifest)

    published = len(articles) - unpublished
    print(
        f"{len(articles)} articles in export: {unpublished} draft/archived ignored, "
        f"{published} published, {written} written, {published - written} skipped -> {out_dir}"
    )
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv", type=Path, help="HubSpot knowledge base CSV export")
    parser.add_argument("--out", type=Path, default=Path("data/kb"), help="output folder")
    args = parser.parse_args()
    convert(args.csv, args.out)


if __name__ == "__main__":
    main()
