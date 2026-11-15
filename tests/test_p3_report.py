"""Tests for scripts/p3_report.py (fixtures only; the real check runs once results are committed)."""

import json

import pytest

from conftest import REPO_ROOT, load_module

rp = load_module("scripts/p3_report.py", "p3_report")


def _agg(acc):
    return {"seeds": [0, 1, 2], "test_accuracy_mean": acc, "test_accuracy_sd": 0.01,
            "test_macro_auc_mean": 0.99, "test_macro_auc_sd": 0.001, "test_nll_mean": 0.1, "test_nll_sd": 0.01,
            "test_ece_15_mean": 0.02, "test_ece_15_sd": 0.005}


def _doc(comparisons, dirty=False):
    return {"provenance": {"git_commit": "a" * 40, "git_dirty": dirty},
            "results": {"device": {"name": "Tesla T4"},
                        "data": {"dataset_version": "dv", "counts": {"train": [9, 9, 9], "val": [1, 1, 1], "test": [3, 3, 3]}},
                        "aggregate": {"resnet18": _agg(0.97), "vit_tiny": _agg(0.95)}, "comparisons": comparisons}}


def test_render_shows_metrics_and_comparisons(tmp_path):
    da = {"id": "k_vs_da", "ours_accuracy_percent_mean": 97.0, "ours_macro_auc_mean": 0.995,
          "published_accuracy_percent": 96.84, "published_auroc": 0.996, "delta_accuracy_pp": 0.16,
          "delta_auc": -0.001, "status": "WITHIN TOLERANCE"}
    med = {"id": "s_vs_med", "ours_accuracy_percent_mean": 90.0, "published_median_percent": 92.0,
           "published_n_models_used": 5, "published_excluded_below_percent": 50, "delta_accuracy_pp": -2.0,
           "status": "WITHIN TOLERANCE"}
    text = rp.render({"A": (tmp_path / "a.json", _doc([da])), "B": (tmp_path / "b.json", _doc([med])),
                      "C": (tmp_path / "c.json", _doc([]))})
    assert "AUTO-GENERATED" in text
    assert "| `resnet18` | 3 | 97.00 ± 1.00 | 0.9900 ± 0.0010 |" in text
    assert "+0.16 pp, AUC -0.0010" in text and "**WITHIN TOLERANCE**" in text
    assert "median 92.00% of 5 runs" in text
    assert "numbers are reported only" in text
    assert "train 9/9/9; val 1/1/1; test 3/3/3" in text


def test_find_results_requires_exactly_one(tmp_path):
    with pytest.raises(rp.ReportError, match="found 0"):
        rp.find_results(tmp_path, "results/kaggle/p3_baselines_sim")
    for run in ("r1", "r2"):
        p = tmp_path / "results/kaggle/p3_baselines_sim" / run / "cfg"
        p.mkdir(parents=True)
        (p / "results.json").write_text(json.dumps({}))
    with pytest.raises(rp.ReportError, match="found 2"):
        rp.find_results(tmp_path, "results/kaggle/p3_baselines_sim")


@pytest.mark.skipif(not list((REPO_ROOT / "results/kaggle/p3_baselines_sim").glob("*/*/results.json"))
                    or not list((REPO_ROOT / "results/kaggle/p3_baselines_kaggle").glob("*/*/results.json")),
                    reason="P3 baseline results not committed yet")
def test_committed_p3_page_is_up_to_date(monkeypatch):
    monkeypatch.chdir(REPO_ROOT)
    assert rp.main(["--check"]) == 0
