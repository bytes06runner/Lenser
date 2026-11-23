"""Known-answer tests for the P5 post-hoc decompositions (scripts/p5_posthoc.py, D-115)."""

import numpy as np
import pytest

from conftest import load_module

ph = load_module("scripts/p5_posthoc.py", "p5_posthoc")


def _probs(pred, conf):
    p = np.full((len(pred), 3), 0.0)
    for i, (k, c) in enumerate(zip(pred, conf)):
        p[i] = (1 - c) / 2
        p[i, k] = c
    return p


def test_class_only_score_explains_a_between_class_effect():
    # class 1: always right, high information; class 2: always wrong, low information. Within each class correctness
    # is constant (within-class AUC undefined), and the class-only score separates right from wrong perfectly.
    y = np.array([1, 1, 1, 2, 2, 2])
    p = _probs([1, 1, 1, 0, 0, 0], [0.9, 0.8, 0.95, 0.9, 0.85, 0.99])
    v = np.array([5.0, 6.0, 7.0, 1.0, 2.0, 3.0])
    r = ph.p6_decomposition(p, y, v, [1, 2])
    assert r["pooled"]["auc_information"] == 1.0 and r["pooled"]["auc_class_only"] == 1.0
    assert r["per_class"][1]["auc_information"] is None and r["per_class"][2]["accuracy"] == 0.0
    assert r["n_rows"] == 6


def test_within_class_ranking_and_missing_information():
    y = np.array([1, 1, 1, 1, 0])
    p = _probs([1, 0, 1, 0, 0], [0.9, 0.6, 0.8, 0.7, 0.9])        # right, wrong, right, wrong (class 1)
    v = np.array([4.0, 1.0, 3.0, np.nan, 2.0])                     # the wrong one without information is dropped
    r = ph.p6_decomposition(p, y, v, [1])
    assert r["n_rows"] == 3 and r["per_class"][1]["auc_information"] == 1.0
    assert r["per_class"][1]["auc_confidence"] == 1.0


def test_composition_of_predicted_and_true_classes():
    y = np.array([0, 0, 1, 1, 2, 2])
    p = _probs([0, 0, 0, 0, 2, 1], [0.99, 0.97, 0.98, 0.96, 0.9, 0.8])
    r = ph.composition(p, y)
    assert r["predicted"][0]["true_class_counts"] == [2, 2, 0]
    assert r["predicted"][0]["accuracy"] == 0.5
    assert r["predicted"][0]["gap"] == pytest.approx(np.mean([0.99, 0.97, 0.98, 0.96]) - 0.5)
    assert r["true"][1]["predicted_shares"] == [1.0, 0.0, 0.0]
    assert r["predicted"][1]["true_class_counts"] == [0, 0, 1] and r["predicted"][1]["accuracy"] == 0.0


def test_p3_groups_and_group_accuracy_score():
    y = np.array([1, 1, 2, 2])
    probs = {"R0": _probs([1, 1, 2, 2], [0.9] * 4), "F3": _probs([1, 0, 0, 0], [0.9] * 4)}
    better = {"R0": np.array([3.0, 4.0, 5.0, 6.0]), "F3": np.array([2.0, 1.0, 0.5, 0.4])}
    worse = {"R0": np.array([1.0, 1.0, 1.0, 1.0]), "F3": np.array([1.0, 2.0, 1.0, 1.0])}
    r = ph.p3_decomposition(probs, y, better, worse, [1, 2])
    assert set(r["groups"]) == {"R0/1", "R0/2", "F3/1", "F3/2"}
    assert r["groups"]["F3/1"]["accuracy"] == 0.5 and r["groups"]["F3/1"]["difference"] == 1.0
    assert r["groups"]["R0/1"]["auc_better"] is None                  # all right: undefined within the group
    assert r["pooled"]["n_rows"] == 8 and r["pooled"]["auc_group_accuracy"] > 0.5


def test_information_summary():
    y = np.array([1, 1, 1, 0])
    r = ph.information_summary({"snr_refit": np.array([1.0, 2.0, 5.0, 9.0]), "snr_prior": np.array([np.nan, 4.0, 6.0, 1.0])},
                               y, 1, 3.0)
    assert r["snr_refit"]["share_below"] == pytest.approx(2 / 3) and r["snr_refit"]["median"] == 2.0
    assert r["snr_prior"]["n_non_finite"] == 1 and r["snr_prior"]["share_below"] == 0.0


def test_run_end_to_end_on_a_toy_prepared_store():
    """run() on a store shaped like p5_evaluate.prepare's output: Rows with lens ids, every unit and rung."""
    from lenser import evaluate as E

    rng = np.random.default_rng(4)
    n = 30
    y = np.repeat(np.arange(3), n // 3)
    lens = E.lens_ids(n // 3)
    rungs = ["R0", "F2_noise_x2", "F2_noise_x4", "F2_noise_x8", "F3_lens_small", "F3_lens_medium", "F3_lens_large",
             "F5_pyhalo_0.025"]
    d = {"rung_index": {r: {"labels": y, "lens": lens} for r in rungs},
         "store": {"probs": {(u, r): E.Rows(rng.dirichlet(np.ones(3), n), lens) for u in ph.UNITS for r in rungs}},
         "info": {(r, m): E.Rows(rng.uniform(0, 10, n), lens) for r in rungs
                  for m in ("snr_refit", "snr_prior", "snr_oracle")}}
    r = ph.run(d, E)
    assert set(r["p6"]) == set(ph.UNITS) and r["p6"]["vit_tiny"]["n_rows"] == 20
    assert set(r["composition"]["resnet18_pt"]) == {"R0", "F5_pyhalo_0.025"}
    assert r["p3"]["resnet18_scratch"]["pooled"]["n_rows"] == 7 * 20
    assert r["c2_context"]["snr_refit"]["n"] == 10
    d["rung_index"]["F3_lens_large"] = {"labels": y, "lens": lens[::-1]}
    with pytest.raises(SystemExit, match="canonical order"):
        ph.run(d, E)
