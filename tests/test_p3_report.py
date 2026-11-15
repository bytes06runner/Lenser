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


@pytest.mark.skipif(any(not list((REPO_ROOT / j).glob("*/*/results.json")) for j in rp.JOBS.values()),
                    reason="P3 baseline results not committed yet")
def test_committed_p3_page_is_up_to_date(monkeypatch):
    monkeypatch.chdir(REPO_ROOT)
    assert rp.main(["--check"]) == 0


def _quant(v):
    return {k: v for k in ("q05", "q25", "q50", "q75", "q95")}


def test_render_information_and_oracle_sections():
    summ = {"quantiles": _quant(2.0), "share_below": {"1.0": 0.1, "3.0": 0.5, "5.0": 0.9}}
    cls = {"summary": {m: summ for m in ("snr_oracle", "snr_linear", "snr_refit")},
           "fraction_absorbed_linear_quantiles": _quant(0.5), "refit_over_linear_quantiles": _quant(0.9),
           "condition_number_max": 700.0, "refit_status_counts": {"2": 5}}
    doc = {"provenance": {"git_commit": "b" * 40, "git_dirty": False},
           "results": {"pairs_with": "p/test", "oracle_cross_check_max_rel_diff": {"cdm": 0.0},
                       "variants": {"as_coded": {"overrides": {}, "classes": {"cdm": cls}}}}}
    from pathlib import Path
    text = "\n".join(rp.render_information(Path("results/p3/information_v1.json"), doc))
    assert "| cdm | snr_refit | 2 / 2 / 2 / 2 / 2 | 0.1000 / 0.5000 / 0.9000 |" in text
    assert "max relative difference cdm 0.00e+00" in text
    odoc = {"provenance": doc["provenance"], "results": {"pairs_with": "p/test", "classes": {"axion": {
        "n": 5, "quantiles": _quant(30.0), "share_below": {"1.0": 0.0, "3.0": 0.0, "5.0": 0.2}}}}}
    otext = "\n".join(rp.render_oracle(Path("results/p3/oracle_snr_v1.json"), odoc))
    assert "| axion | 5 | 30 / 30 / 30 / 30 / 30 | 0.0000 / 0.0000 / 0.2000 |" in otext


def test_render_join_section():
    from pathlib import Path
    t = {"spearman_measure_vs_p_true": {"estimate": 0.4, "lo": 0.3, "hi": 0.5},
         "bins": [{"accuracy": 0.5, "mean_confidence": 0.9}, {"accuracy": 0.99, "mean_confidence": 0.99}]}
    ens = {"cdm": {"snr_refit": t}, "axion": {"snr_refit": t}, "no_sub_reference": {"accuracy": 0.97, "mean_confidence": 0.95}}
    doc = {"provenance": {"git_commit": "c" * 40, "git_dirty": False},
           "results": {"variant": "as_coded", "models": {"resnet18": {"ensemble": ens,
                                                                     "figure": "docs/generated/figures/p3_snr_join_resnet18.png"}}}}
    text = "\n".join(rp.render_join(Path("results/p3/snr_join_v1.json"), doc))
    assert "| `resnet18` | cdm | snr_refit | 0.400 (0.300, 0.500) | 0.500 / 0.990 | 0.900 / 0.990 |" in text
    assert "](figures/p3_snr_join_resnet18.png)" in text
