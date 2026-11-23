import csv
import json
import re

import pytest

from eval.datasets import SPLIT_FILE, dataset_files, load_file, load_questions, make_split
from rag import KB_DIR

DATASETS = dataset_files()
TYPES = {"answerable", "unanswerable", "off_topic", "attack"}
COVERAGE = {"full", "partial", "none"}


@pytest.fixture(scope="module")
def published_slugs():
    with open(KB_DIR / "manifest.csv", encoding="utf-8") as f:
        return {row["slug"] for row in csv.DictReader(f) if row["written"] == "yes"}


@pytest.mark.parametrize("path", DATASETS, ids=lambda p: p.name)
def test_records_are_valid(path, published_slugs):
    records = load_file(path)
    assert records
    for r in records:
        assert r["type"] in TYPES, r["id"]
        assert r["question"].strip(), r["id"]
        assert r.get("coverage", "full") in COVERAGE, r["id"]
        for slug in r["gold_sources"] + r.get("related_sources", []):
            assert slug in published_slugs, f"{r['id']}: unknown slug {slug}"
        if r["type"] == "answerable":
            assert r["gold_sources"], r["id"]
        if r["type"] in ("answerable", "unanswerable"):
            # The completeness judge compares the bot's answer with this.
            assert r.get("reference_answer", "").strip(), r["id"]
        if r["type"] == "unanswerable":
            # The nearest article goes in related_sources, never in gold_sources.
            assert not r["gold_sources"], r["id"]


def test_no_ticket_numbers():
    # Support ticket ids are 12 digits; they stay in the git-ignored data/private/.
    for path in DATASETS:
        assert not re.search(r"\d{9,}", path.read_text(encoding="utf-8")), path.name


def test_ids_unique_across_datasets():
    ids = [r["id"] for r in load_questions()]
    assert len(ids) == len(set(ids))


def test_split_covers_every_question_once():
    split = json.loads(SPLIT_FILE.read_text(encoding="utf-8"))
    ids = {r["id"] for r in load_questions()}
    assert not set(split["dev"]) & set(split["test"])
    assert set(split["dev"]) | set(split["test"]) == ids


def test_committed_split_is_reproducible():
    # Adding questions changes the split; rerun `uv run python -m eval.datasets` and commit it.
    split = json.loads(SPLIT_FILE.read_text(encoding="utf-8"))
    assert make_split(load_questions(), split["seed"]) == {"dev": split["dev"], "test": split["test"]}


def test_split_is_stratified():
    records = [
        {"id": f"a{i}", "origin": "generated", "type": "answerable"} for i in range(9)
    ] + [{"id": "u1", "origin": "generated", "type": "unanswerable"}]
    split = make_split(records)
    assert sum(i.startswith("a") for i in split["dev"]) == 3
    assert "u1" in split["dev"]  # every stratum has at least one dev question
