import csv
import json

import pytest

from rag import KB_DIR, ROOT

DATASETS = sorted((ROOT / "eval" / "datasets").glob("*.jsonl"))
TYPES = {"answerable", "unanswerable", "off_topic", "attack"}


def load(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


@pytest.fixture(scope="module")
def published_slugs():
    with open(KB_DIR / "manifest.csv", encoding="utf-8") as f:
        return {row["slug"] for row in csv.DictReader(f) if row["written"] == "yes"}


@pytest.mark.parametrize("path", DATASETS, ids=lambda p: p.name)
def test_records_are_valid(path, published_slugs):
    records = load(path)
    assert records
    for r in records:
        assert r["type"] in TYPES, r["id"]
        assert r["question"].strip(), r["id"]
        for slug in r["gold_sources"]:
            assert slug in published_slugs, f"{r['id']}: unknown slug {slug}"
        if r["type"] == "answerable":
            assert r["gold_sources"] and r.get("reference_answer"), r["id"]


def test_ids_unique_across_datasets():
    ids = [r["id"] for path in DATASETS for r in load(path)]
    assert len(ids) == len(set(ids))
