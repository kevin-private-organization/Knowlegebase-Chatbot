"""Load the test questions and the development/test split.

Every ``eval/datasets/*.jsonl`` file is one source of questions (``support.jsonl``: real
support emails, anonymised; ``generated.jsonl``: written for this project). The split is
committed in ``eval/datasets/split.json`` so it never changes between runs.
"""

from __future__ import annotations

import json
import random
from collections import defaultdict
from pathlib import Path

from rag import ROOT

DATASET_DIR = ROOT / "eval" / "datasets"
SPLIT_FILE = DATASET_DIR / "split.json"
SEED = 20261118
DEV_SHARE = 1 / 3


def dataset_files() -> list[Path]:
    return sorted(DATASET_DIR.glob("*.jsonl"))


def load_file(path: Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def load_questions() -> list[dict]:
    return [record for path in dataset_files() for record in load_file(path)]


def stratum(record: dict) -> tuple[str, str, str]:
    """Questions are split within groups of the same origin, type and coverage."""
    origin = "support" if record["origin"] == "support-email" else "generated"
    return origin, record["type"], record.get("coverage", "")


def make_split(records: list[dict], seed: int = SEED) -> dict[str, list[str]]:
    """About a third of each stratum goes to development, at least one question each."""
    groups: dict[tuple, list[str]] = defaultdict(list)
    for record in records:
        groups[stratum(record)].append(record["id"])
    rng = random.Random(seed)
    dev: list[str] = []
    for key in sorted(groups):
        ids = sorted(groups[key])
        rng.shuffle(ids)
        dev.extend(ids[: max(1, round(len(ids) * DEV_SHARE))])
    all_ids = sorted(r["id"] for r in records)
    return {"dev": sorted(dev), "test": [i for i in all_ids if i not in set(dev)]}


def load_split() -> dict[str, str]:
    """Question id to "dev" or "test"."""
    split = json.loads(SPLIT_FILE.read_text(encoding="utf-8"))
    return {qid: name for name in ("dev", "test") for qid in split[name]}


def main() -> None:
    records = load_questions()
    split = make_split(records)
    SPLIT_FILE.write_text(
        json.dumps({"seed": SEED, **split}, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    by_id = {r["id"]: r for r in records}
    counts: dict[tuple, list[int]] = defaultdict(lambda: [0, 0])
    for name, index in (("dev", 0), ("test", 1)):
        for qid in split[name]:
            counts[stratum(by_id[qid])][index] += 1
    print(f"{SPLIT_FILE.relative_to(ROOT)}: dev {len(split['dev'])}, test {len(split['test'])}")
    for key in sorted(counts):
        print(f"  {'/'.join(filter(None, key)):<32} dev {counts[key][0]:>2}  test {counts[key][1]:>2}")


if __name__ == "__main__":
    main()
