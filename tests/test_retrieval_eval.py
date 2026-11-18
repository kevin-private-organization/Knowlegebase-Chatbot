from types import SimpleNamespace

from eval.retrieval import article_ranking, best_threshold, first_gold_rank, scores
from rag.retriever import bm25_tokens, rrf


def test_article_ranking_dedupes_in_order():
    hits = [SimpleNamespace(slug=s) for s in ["a", "b", "a", "c", "b"]]
    assert article_ranking(hits) == ["a", "b", "c"]


def test_first_gold_rank_takes_any_gold_article():
    assert first_gold_rank(["x", "b", "a"], ["a", "b"]) == 2
    assert first_gold_rank(["x", "y"], ["a"]) is None


def test_scores_count_hits_and_zero_mrr_on_miss():
    rows = [{"rank": 1}, {"rank": 4}, {"rank": None}, {"rank": 12}]
    s = scores(rows)
    assert (s["hit@3"], s["hit@5"], s["hit@8"]) == (1, 2, 2)
    assert s["mrr"] == (1 + 1 / 4) / 4  # rank 12 is past the MRR@10 cutoff


def test_rrf_rewards_agreement_between_lists():
    fused = dict(rrf([["a", "b", "c"], ["b", "c"]]))
    assert max(fused, key=fused.get) == "b"
    assert fused["a"] == 1 / 61


def test_bm25_tokens_keep_numbers_and_drop_stopwords():
    assert bm25_tokens("What was fixed in the March 2026 release?") == ["was", "fixed", "march", "2026", "release"]


def test_best_threshold_separates_clean_scores():
    t = best_threshold(positives=[0.5, 0.6, 0.7], negatives=[0.1, 0.2])
    assert 0.2 < t < 0.5
