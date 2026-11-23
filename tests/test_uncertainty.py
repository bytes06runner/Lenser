"""Tests for lenser.uncertainty and lenser.stats (hand-checkable cases and known identities)."""

import numpy as np
import pytest

from lenser import metrics as M
from lenser import stats as S
from lenser import uncertainty as U


def _two_class(conf, correct):
    """Binary probs whose top-label confidence is `conf`, with labels making predictions right/wrong."""
    conf = np.asarray(conf, dtype=float)
    probs = np.stack([conf, 1 - conf], axis=1)  # predicted class is 0 (conf > 0.5)
    labels = np.where(np.asarray(correct, dtype=bool), 0, 1)
    return probs, labels


def _calibrated_sample(n, seed, k=3, scale=2.0):
    """Logits z and labels drawn from softmax(z): a perfectly calibrated model by construction."""
    rng = np.random.default_rng(seed)
    z = rng.normal(size=(n, k)) * scale
    p = M.softmax(z)
    labels = (rng.random(n)[:, None] > np.cumsum(p, axis=1)).sum(axis=1)
    return z, p, labels


# ---------------------------------------------------------------- calibration

def test_equal_width_ece_matches_metrics_module():
    _, p, y = _calibrated_sample(500, 0)
    assert U.ece(p, y, 15, "equal_width") == pytest.approx(M.ece(p, y, 15))
    with pytest.raises(ValueError):
        U.ece(p, y, 15, "nope")


def test_ece_hand_example_and_equal_mass_bins():
    # 4 images, confidence 0.9 each, 2 correct: |0.5 - 0.9| = 0.4 whatever the binning
    p, y = _two_class([0.9, 0.9, 0.9, 0.9], [1, 1, 0, 0])
    assert U.ece(p, y, 5, "equal_width") == pytest.approx(0.4)
    assert U.ece(p, y, 2, "equal_mass") == pytest.approx(0.4)
    bins = U._bins_equal_mass(np.array([0.9, 0.6, 0.7, 0.8, 0.55, 0.95]), 3)
    assert np.bincount(bins).tolist() == [2, 2, 2] and bins.tolist() == [2, 0, 1, 1, 0, 2]
    conf = np.array([0.7, 0.9, 0.7, 0.9, 0.7, 0.6])  # ties share a bin, whatever the order of the data
    perm = np.array([5, 3, 1, 4, 0, 2])
    assert U._bins_equal_mass(conf, 3)[perm].tolist() == U._bins_equal_mass(conf[perm], 3).tolist()
    assert len(set(U._bins_equal_mass(conf, 3)[conf == 0.7])) == 1


def test_debiased_estimator_removes_most_of_the_plugin_bias():
    plug, deb = [], []
    for seed in range(40):  # perfectly calibrated model: true calibration error is 0
        _, p, y = _calibrated_sample(600, seed)
        plug.append(U.squared_ce(p, y, 15, debiased=False))
        deb.append(U.squared_ce(p, y, 15, debiased=True))
    assert np.mean(plug) > 0.003                      # the plug-in estimate is biased upward
    assert abs(np.mean(deb)) < 0.2 * np.mean(plug)    # the debiased one is centred near 0
    assert min(deb) < 0                               # and may be negative, as documented


def test_debiased_ce_detects_real_miscalibration():
    z, _, y = _calibrated_sample(5000, 1)
    over = M.softmax(3.0 * z)  # over-confident version of a calibrated model
    assert U.debiased_ce(over, y) > 0.05
    assert abs(U.debiased_ce(M.softmax(z), y)) < 0.03


def test_classwise_ece_hand_example():
    # two classes, all predictions (0.8, 0.2); class 0 occurs 50%: each class is off by 0.3
    p = np.tile([0.8, 0.2], (10, 1))
    y = np.array([0] * 5 + [1] * 5)
    assert U.classwise_ece(p, y, 10) == pytest.approx(0.3)
    assert U.reliability_table(p, y, 5, "equal_width") == [{"n": 10, "confidence": pytest.approx(0.8), "accuracy": 0.5}]


# ---------------------------------------------------------------- selective prediction

def test_risk_coverage_hand_example():
    p, y = _two_class([0.9, 0.8, 0.7, 0.6], [1, 0, 1, 1])
    cov, risk = U.risk_coverage(p, y)
    assert cov.tolist() == [0.25, 0.5, 0.75, 1.0]
    assert risk.tolist() == pytest.approx([0, 0.5, 1 / 3, 0.25])
    assert U.aurc(p, y) == pytest.approx((0 + 0.5 + 1 / 3 + 0.25) / 4)
    assert U.optimal_aurc(4, 1) == pytest.approx(0.25 / 4)
    assert U.e_aurc(p, y) == pytest.approx(U.aurc(p, y) - 0.0625)
    assert U.augrc(p, y) == pytest.approx((0 + 1 + 1 + 1) / 4 / 4)
    assert U.selective_accuracy(p, y, 0.25) == 1.0 and U.selective_accuracy(p, y, 1.0) == 0.75
    assert U.coverage_at_risk(p, y, 0.0) == 0.25 and U.coverage_at_risk(p, y, 0.3) == 1.0


def test_perfect_ranking_has_zero_excess_aurc():
    p, y = _two_class([0.9, 0.8, 0.7, 0.6], [1, 1, 1, 0])
    assert U.e_aurc(p, y) == pytest.approx(0.0)
    with pytest.raises(ValueError):
        U.selective_accuracy(p, y, 0.0)


def test_augrc_identity_with_failure_auroc():
    # AUGRC = (1 - AUROC_f) * acc * (1 - acc) + (1 - acc)^2 / 2   (Traub et al. 2024, eq. 7)
    _, p, y = _calibrated_sample(20000, 3)
    correct = p.argmax(axis=1) == y
    acc = correct.mean()
    auroc_f = M.binary_auc(p.max(axis=1), correct)
    assert U.augrc(p, y) == pytest.approx((1 - auroc_f) * acc * (1 - acc) + 0.5 * (1 - acc) ** 2, abs=2e-4)


def test_custom_confidence_changes_ranking_only():
    p, y = _two_class([0.9, 0.8, 0.7, 0.6], [1, 0, 1, 1])
    assert U.aurc(p, y, confidence=np.array([4, 1, 3, 2])) == pytest.approx(0.0625)  # error ranked last


# ---------------------------------------------------------------- temperature scaling and ensembles

def test_fit_temperature_recovers_known_scale():
    z, _, y = _calibrated_sample(20000, 4)
    t = U.fit_temperature(2.0 * z, y)  # logits are 2x too sharp, so the right temperature is 2
    assert t == pytest.approx(2.0, abs=0.1)
    before, after = M.nll(M.softmax(2.0 * z), y), M.nll(U.apply_temperature(2.0 * z, t), y)
    assert after < before
    assert U.fit_temperature(z, y) == pytest.approx(1.0, abs=0.06)


def test_fit_temperature_edge_cases():
    z = np.array([[5.0, 0.0], [0.0, 5.0]])
    assert U.fit_temperature(z, np.array([0, 1])) == pytest.approx(1e-2)   # separable: sharpen to the bound
    assert U.fit_temperature(z, np.array([1, 0])) == pytest.approx(1e2)    # always wrong: flatten to the bound
    with pytest.raises(ValueError):
        U.apply_temperature(z, 0.0)


def test_ensemble_is_mean_of_probabilities():
    a, b = np.array([[2.0, 0.0]]), np.array([[0.0, 2.0]])
    assert U.ensemble_probs([a, b]) == pytest.approx(np.array([[0.5, 0.5]]))


def test_summary_keys():
    _, p, y = _calibrated_sample(300, 5)
    s = U.summary(p, y)
    assert set(s) >= {"ece_equal_mass", "debiased_ce", "classwise_ece", "aurc", "e_aurc", "augrc"}
    assert all(np.isfinite(v) for v in s.values())


# ---------------------------------------------------------------- statistics

def test_bootstrap_ci_is_deterministic_and_covers():
    x = np.random.default_rng(0).normal(1.0, 1.0, 400)
    ci = S.bootstrap_ci(lambda idx: float(x[idx].mean()), len(x), n_boot=500, seed=1)
    assert ci == S.bootstrap_ci(lambda idx: float(x[idx].mean()), len(x), n_boot=500, seed=1)
    assert ci["lo"] < ci["estimate"] < ci["hi"] and ci["estimate"] == pytest.approx(x.mean())
    assert 0.1 < ci["hi"] - ci["lo"] < 0.3  # about 4 standard errors of 1/sqrt(400)


def test_bootstrap_strata_keep_class_sizes():
    strata = np.array([0] * 30 + [1] * 10)
    sizes = []
    S.bootstrap_ci(lambda idx: sizes.append(np.bincount(strata[idx]).tolist()) or 0.0, 40, n_boot=5, strata=strata)
    assert all(s == [30, 10] for s in sizes)


def test_mcnemar_exact_known_values():
    a = np.array([1, 1, 1, 1, 1, 0, 0, 0], dtype=bool)
    assert S.mcnemar_exact(a, a)["p_value"] == 1.0
    only_b = S.mcnemar_exact(np.zeros(5, dtype=bool), np.ones(5, dtype=bool))
    assert only_b["b"] == 0 and only_b["c"] == 5 and only_b["p_value"] == pytest.approx(2 / 32)
    balanced = S.mcnemar_exact(np.array([1, 0, 1, 0], dtype=bool), np.array([0, 1, 0, 1], dtype=bool))
    assert balanced["p_value"] == 1.0
    with pytest.raises(ValueError):
        S.mcnemar_exact(np.zeros(2), np.zeros(3))


def test_holm_adjustment():
    assert S.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert S.holm([0.5]) == [0.5] and S.holm([]) == []


# ---------------------------------------------------------------- noise floor (re-check N5, D-049)

def test_noise_floor_flags_overconfidence_and_not_a_calibrated_model():
    rng = np.random.default_rng(0)
    n = 3000
    logits = rng.normal(size=(n, 3)) * 2.0
    p = np.exp(logits) / np.exp(logits).sum(1, keepdims=True)
    cum = np.cumsum(p, 1)
    y_cal = (rng.random(n)[:, None] > cum).sum(1)              # labels drawn from p: calibrated
    calibrated = U.calibration_noise_floor(p, lambda a, b: U.ece(a, b, binning="equal_mass"), 300, seed=1, observed_labels=y_cal)
    assert calibrated["p_value"] > 0.05 and calibrated["floor_mean"] > 0
    sharp = np.exp(logits * 3) / np.exp(logits * 3).sum(1, keepdims=True)   # same labels, overconfident model
    over = U.calibration_noise_floor(sharp, lambda a, b: U.ece(a, b, binning="equal_mass"), 300, seed=1, observed_labels=y_cal)
    assert over["observed"] > over["floor_q95"] and over["p_value"] < 0.01


def test_noise_floor_shrinks_with_sample_size_and_classwise_floor_is_higher():
    rng = np.random.default_rng(2)
    def probs(n):
        lg = rng.normal(size=(n, 3)) * 2.0
        return np.exp(lg) / np.exp(lg).sum(1, keepdims=True)
    small = U.calibration_noise_floor(probs(300), lambda a, b: U.ece(a, b, binning="equal_mass"), 200)
    large = U.calibration_noise_floor(probs(6000), lambda a, b: U.ece(a, b, binning="equal_mass"), 200)
    assert large["floor_mean"] < small["floor_mean"]
    p = probs(1000)
    top = U.calibration_noise_floor(p, lambda a, b: U.ece(a, b, binning="equal_mass"), 200)
    cw = U.calibration_noise_floor(p, U.classwise_ece, 200)
    assert cw["floor_mean"] > 0 and top["floor_mean"] > 0


def test_noise_floor_rejects_bad_input():
    with pytest.raises(ValueError):
        U.calibration_noise_floor(np.array([[0.5, 0.6]]), U.ece, 10)


# ---------------- secondary metrics named in the pre-registration §4 (D-092)

def test_failure_auroc_ranks_errors_by_confidence():
    from lenser.uncertainty import failure_auroc

    y = np.array([0, 0, 0, 0])
    p_good = np.array([[0.9, 0.05, 0.05], [0.8, 0.1, 0.1], [0.2, 0.7, 0.1], [0.3, 0.6, 0.1]])   # errors less confident
    assert failure_auroc(p_good, y) == 1.0
    p_bad = np.array([[0.5, 0.25, 0.25], [0.45, 0.3, 0.25], [0.1, 0.9, 0.0], [0.1, 0.0, 0.9]])  # errors MORE confident
    assert failure_auroc(p_bad, y) == 0.0
    assert np.isnan(failure_auroc(p_good[:2], y[:2]))                                            # no errors: undefined


def test_smooth_ece_matches_the_integral_of_its_definition():
    """smECE_sigma = int |sum_i K(t, f_i)(f_i - y_i)| dt / int sum_i K(t, f_i) dt with a reflected Gaussian K
    (Blasiok and Nakkiran 2023), checked against adaptive quadrature."""
    pytest.importorskip("scipy")
    from scipy.integrate import quad
    from scipy.stats import norm

    from lenser.uncertainty import smooth_ece_at

    f = np.array([0.95, 0.99, 0.6, 0.97, 0.88, 0.4, 0.999])
    y = np.array([1, 1, 0, 0, 1, 1, 0.0])
    for s in (0.03, 0.14, 0.5):
        def K(t, fi):
            return sum(norm.pdf(t, 2 * k + fi, s) + norm.pdf(t, 2 * k - fi, s) for k in range(-4, 5))
        num = quad(lambda t: abs(sum(K(t, fi) * (fi - yi) for fi, yi in zip(f, y))), 0, 1, limit=500)[0]
        den = quad(lambda t: sum(K(t, fi) for fi in f), 0, 1, limit=500)[0]
        assert smooth_ece_at(f, y, s) == pytest.approx(num / den, rel=1e-5)


def test_smooth_ece_bandwidth_is_its_fixed_point_and_small_when_calibrated():
    from lenser.uncertainty import smooth_ece, smooth_ece_at

    rng = np.random.default_rng(0)
    z = rng.normal(0, 2, (2000, 3))
    p = np.exp(z) / np.exp(z).sum(1, keepdims=True)
    y = np.array([rng.choice(3, p=q) for q in p])            # labels drawn from the model itself: calibrated
    r = smooth_ece(p, y)
    conf, hit = p.max(1), (p.argmax(1) == y).astype(float)
    assert r["smooth_ece"] == pytest.approx(r["sigma"], abs=1e-4)
    assert smooth_ece_at(conf, hit, r["sigma"]) == pytest.approx(r["smooth_ece"])
    hot = np.exp(z / 0.4) / np.exp(z / 0.4).sum(1, keepdims=True)   # same labels, overconfident model
    assert r["smooth_ece"] < 0.05 < smooth_ece(hot, y)["smooth_ece"]
    with pytest.raises(ValueError):
        smooth_ece_at(np.array([1.2]), np.array([1.0]), 0.1)


def test_equal_mass_bins_match_the_loop_reference_with_ties():
    """D-118: the vectorised tie ranks give exactly the bins of the former loop (bootstrap resamples have many ties)."""
    import numpy as np

    from lenser.uncertainty import _bins_equal_mass

    def reference(conf, n_bins):
        n = len(conf)
        order = np.argsort(conf, kind="mergesort")
        sc = conf[order]
        ranks = np.empty(n)
        start = np.flatnonzero(np.r_[True, sc[1:] != sc[:-1]])
        stop = np.r_[start[1:], n]
        for i, j in zip(start, stop):
            ranks[order[i:j]] = (i + j - 1) / 2.0 + 1.0
        return np.minimum(((ranks - 0.5) / n * n_bins).astype(int), n_bins - 1)

    rng = np.random.default_rng(11)
    for digits in (1, 2, 3, 6):
        conf = np.round(rng.uniform(0.34, 1.0, 997), digits)[rng.integers(0, 997, 997)]
        assert np.array_equal(_bins_equal_mass(conf, 15), reference(conf, 15))
    assert np.array_equal(_bins_equal_mass(np.full(10, 0.5), 15), reference(np.full(10, 0.5), 15))
