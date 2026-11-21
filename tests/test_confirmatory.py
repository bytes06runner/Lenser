"""Tests for lenser.confirmatory (WP4 of docs/P4_build_plan.md): every statistic on synthetic predictions where
the answer is known."""

import itertools

import numpy as np
import pytest

from lenser import confirmatory as C

scipy = pytest.importorskip("scipy")
from scipy import stats as sps  # noqa: E402


def _softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def _calibrated(n, seed, k=3, scale=1.5, offsets=None):
    """Probabilities and labels DRAWN from them: perfectly calibrated by construction. `offsets` make the classes
    unequal (some easier and more frequent than others), as in the real task."""
    rng = np.random.default_rng(seed)
    z = rng.normal(size=(n, k)) * scale
    p = _softmax(z if offsets is None else z + np.asarray(offsets))
    y = (rng.random(n)[:, None] >= np.cumsum(p, axis=1)).sum(axis=1)
    return p, y, rng


def test_derive_seed_is_deterministic_and_separates_names():
    assert C.derive_seed("resnet18_pt", "F3_large", "P-1") == C.derive_seed("resnet18_pt", "F3_large", "P-1")
    assert C.derive_seed("resnet18_pt", "F3_large", "P-1") != C.derive_seed("resnet18_pt", "F3_large", "P-2")
    assert C.derive_seed("a", "bc") != C.derive_seed("ab", "c")       # the separator matters
    assert 0 <= C.derive_seed("x") < 2 ** 63


def test_confidence_gap_hand_example():
    p = np.array([[0.9, 0.05, 0.05], [0.6, 0.3, 0.1], [0.2, 0.7, 0.1], [0.1, 0.1, 0.8]])
    y = np.array([0, 1, 0, 2])
    # predicted as class 0: rows 0 and 1 (confidences 0.9, 0.6), right on row 0 only -> 0.75 - 0.5
    assert C.confidence_gap(p, y, 0) == pytest.approx(0.75 - 0.5)
    assert C.confidence_gap(p, y, 1) == pytest.approx(0.7 - 0.0)            # row 2 predicted 1, truly 0
    assert np.isnan(C.confidence_gap(p[:2], y[:2], 2))                       # nothing predicted as 2


def test_true_class_conditioning_would_be_biased_for_a_calibrated_model():
    """Why the gap conditions on the PREDICTED class (D-053): with probabilities and labels drawn from them, the gap
    over images of a TRUE class is clearly non-zero, while the gap over images PREDICTED as that class is not."""
    n = 200000
    p, y, _ = _calibrated(n, seed=11, offsets=[1.0, 0.0, -1.0])
    true_cls = [p[y == c].max(axis=1).mean() - np.mean(p[y == c].argmax(axis=1) == c) for c in range(3)]
    pred_cls = [C.confidence_gap(p, y, c) for c in range(3)]
    se = 0.5 / np.sqrt(np.bincount(p.argmax(axis=1)).min())                 # bound on the SE of an accuracy
    assert max(abs(g) for g in true_cls) > 10 * se
    assert max(abs(g) for g in pred_cls) < 5 * se


def test_gap_is_zero_for_a_calibrated_model_and_detects_planted_overconfidence():
    p, y, rng = _calibrated(6000, seed=1, offsets=[1.0, 0.0, -1.0])
    B = 999
    for c in range(3):
        cal = C.gap_positive_test(p, y, c, B, C.derive_seed("cal", c))
        boot_se = (cal["hi"] - cal["lo"]) / (2 * 1.96)
        assert abs(cal["estimate"]) < 4 * boot_se                           # zero within its own error
    logits = np.log(p)
    sharp = _softmax(3.0 * logits)                                          # same labels, overconfident
    ch = C.gap_change_test(p, sharp, y, 0, B, C.derive_seed("planted"))
    assert ch["estimate"] > 0 and ch["p_value"] == pytest.approx(1 / (B + 1))   # smallest possible p-value
    back = C.gap_change_test(sharp, p, y, 0, B, C.derive_seed("planted"))
    assert back["p_value"] > 0.5


def test_gap_change_difference_picks_the_class_that_changed():
    p, y, _ = _calibrated(6000, seed=2)
    shifted = p.copy()
    m = y == 2
    shifted[m] = _softmax(3.0 * np.log(p[m]))                               # only class 2 becomes overconfident
    B = 999
    r = C.gap_change_difference_test(p, shifted, y, 2, 1, B, C.derive_seed("p2"))
    assert r["estimate"] > 0 and r["p_value"] < 0.01
    r2 = C.gap_change_difference_test(p, shifted, y, 1, 2, B, C.derive_seed("p2"))
    assert r2["p_value"] > 0.5


def test_binomial_tail_matches_scipy_and_accuracy_drop_test():
    for n, k, q in [(10, 7, 0.5), (500, 270, 0.5), (3000, 1400, 0.45), (5, 0, 0.5), (5, 6, 0.5)]:
        assert C.binomial_upper_tail(k, n, q) == pytest.approx(sps.binom.sf(k - 1, n, q), rel=1e-9, abs=1e-300)
    y = np.zeros(20, dtype=int)
    ref = np.tile([0.9, 0.05, 0.05], (20, 1))
    shift = ref.copy()
    shift[:10] = [0.1, 0.8, 0.1]                                            # 10 images become wrong, none right
    r = C.accuracy_drop_test(ref, shift, y, 0)
    assert (r["b"], r["c"]) == (10, 0) and r["p_value"] == pytest.approx(0.5 ** 10)
    assert C.accuracy_drop_test(shift, ref, y, 0)["p_value"] == pytest.approx(1.0)


def test_intersection_union_and_share_below():
    assert C.intersection_union(0.01, 0.2, 0.03) == 0.2
    with pytest.raises(ValueError):
        C.intersection_union()
    v = np.r_[np.full(60, 0.5), np.full(40, 5.0)]
    r = C.share_below_test(v, 3.0)
    assert r["n_below"] == 60 and r["p_value"] == pytest.approx(sps.binom.sf(59, 100, 0.5))


def test_auc_matches_brute_force_with_ties():
    rng = np.random.default_rng(3)
    s = rng.integers(0, 5, 60).astype(float)                               # many ties
    pos = rng.random(60) < 0.4
    pairs = [(a, b) for a, b in itertools.product(s[pos], s[~pos])]
    brute = np.mean([1.0 if a > b else 0.5 if a == b else 0.0 for a, b in pairs])
    assert C.auc(s, pos) == pytest.approx(brute)
    assert np.isnan(C.auc(s, np.ones(60, bool)))


def test_auc_difference_detects_the_informative_score():
    rng = np.random.default_rng(4)
    n = 3000
    strength = rng.gamma(2.0, 2.0, n)                                       # the "true" per-image signal
    correct = rng.random(n) < 1 / (1 + np.exp(-(strength - 3)))
    informative = strength + rng.normal(0, 0.5, n)
    noisy = strength + rng.normal(0, 5.0, n)
    strata = rng.integers(0, 4, n)
    lens = np.arange(n)                                                     # one row per lens
    B = 499
    r = C.auc_difference_test(informative, noisy, correct, strata, lens, B, C.derive_seed("p3"))
    assert r["estimate"] > 0 and r["p_value"] < 0.01
    assert C.auc_difference_test(noisy, informative, correct, strata, lens, B, C.derive_seed("p3"))["p_value"] > 0.5


def test_auc_difference_resamples_whole_lenses_across_rungs():
    """QA of WP4: the same lens on K rungs is one unit. Copying one data set onto K rungs must NOT narrow the
    interval (row-wise resampling would narrow it by about sqrt(K))."""
    rng = np.random.default_rng(12)
    n, K, B = 400, 4, 999
    strength = rng.gamma(2.0, 2.0, n)
    correct = rng.random(n) < 1 / (1 + np.exp(-(strength - 3)))
    a, b = strength + rng.normal(0, 1.0, n), strength + rng.normal(0, 2.0, n)
    cls = rng.integers(0, 2, n)
    one = C.auc_difference_test(a, b, correct, cls, np.arange(n), B, C.derive_seed("k1"))
    rep = C.auc_difference_test(np.tile(a, K), np.tile(b, K), np.tile(correct, K), np.tile(cls, K),
                                np.tile(np.arange(n), K), B, C.derive_seed("k1"))
    w1, wk = one["hi"] - one["lo"], rep["hi"] - rep["lo"]
    assert wk > 0.8 * w1                                                    # sqrt(1/4) = 0.5 would be the bug
    with pytest.raises(ValueError):                                         # a lens cannot change class
        C.auc_difference_test(a[:4], b[:4], correct[:4], np.array([0, 1, 0, 0]), np.array([0, 0, 1, 2]), 9, 1)


def test_undefined_resamples_count_as_no_effect():
    """A statistic that is undefined in about half of the resamples must not get a smaller p-value for it."""
    groups = [np.arange(50)]
    stat = lambda i: float("nan") if i.sum() % 2 else 1.0                    # noqa: E731  defined: always positive
    r = C._bootstrap(stat, groups, 999, 3)
    assert r["n_undefined"] > 300
    assert r["p_value"] >= r["n_undefined"] / (999 + 1)


def test_coverage_threshold_and_selective_accuracy():
    p, y, _ = _calibrated(1000, seed=5)
    t = C.coverage_threshold(p.max(axis=1), 0.8)
    r = C.selective_at_threshold(p, y, t)
    assert r["coverage"] >= 0.8 and r["coverage"] - 0.8 < 0.01               # no ties in continuous confidences
    assert r["selective_accuracy"] >= np.mean(p.argmax(axis=1) == y)        # answering the confident ones helps
    with pytest.raises(ValueError):
        C.coverage_threshold(p.max(axis=1), 0.0)
    assert C.coverage_threshold(np.arange(100.0), 0.07) == 93.0              # 7 kept, despite 0.07*100 round-off
    with pytest.raises(ValueError):
        C.coverage_threshold(np.array([0.9, np.nan, 0.5]), 0.5)


def test_input_checks_and_ties():
    with pytest.raises(ValueError):
        C.auc(np.array([0.1, np.nan, 0.3]), np.array([True, False, True]))
    with pytest.raises(ValueError):
        C.quantile_groups(np.array([1.0, np.nan, 2.0]), 2)
    g = C.quantile_groups(np.array([1.0, 1.0, 1.0, 2.0, 3.0, 4.0]), 3)
    assert len(set(g[:3])) == 1                                             # equal values share a group


def test_two_class_accuracy_hand_example():
    p = np.array([[0.5, 0.3, 0.2], [0.2, 0.3, 0.5], [0.1, 0.6, 0.3], [0.3, 0.3, 0.4]])
    y = np.array([0, 1, 1, 2])
    # images of class 0 or 1: rows 0-2; renormalised over {0, 1}: picks 0, 1, 1 -> all right
    assert C.two_class_accuracy(p, y, 0, 1) == 1.0
    # images of class 1 or 2: rows 1-3; picks 2, 1, 2 -> row 1 wrong
    assert C.two_class_accuracy(p, y, 1, 2) == pytest.approx(2 / 3)


def test_quantile_groups_group_table_and_flips():
    v = np.random.default_rng(6).normal(size=900)
    g = C.quantile_groups(v, 3)
    assert sorted(np.bincount(g).tolist()) == [300, 300, 300]
    p, y, _ = _calibrated(900, seed=7)
    rows = C.group_table(p, y, g)
    assert sum(r["n"] for r in rows) == 900
    for r in rows:
        m = g == r["group"]
        assert r["gap"] == pytest.approx(C.confidence_gap(p[m], y[m], r["class"]), nan_ok=True)
        assert r["accuracy"] == pytest.approx(np.mean(p[m & (y == r["class"])].argmax(axis=1) == r["class"]))
    assert C.paired_flip_share(p, p) == 0.0
    assert C.paired_flip_share(p, p[:, ::-1]) > 0


def test_image_statistics_known_shapes():
    n = 61
    yy, xx = np.mgrid[0:n, 0:n] - (n - 1) / 2.0
    ring = np.exp(-0.5 * ((np.hypot(xx, yy) - 15.0) / 1.0) ** 2)
    round_blob = np.exp(-0.5 * (xx ** 2 + yy ** 2) / 16.0)
    long_blob = np.exp(-0.5 * (xx ** 2 / 64.0 + yy ** 2 / 4.0))
    spec = {"total_flux": {}, "peak_flux": {}, "ring_radius": {}, "light_ellipticity": {},
            "pixel_quantiles": {"levels": [0.5, 0.9]}, "radial_profile": {"bins": 6}}
    F = C.image_statistics(np.stack([ring, round_blob, long_blob]), spec)
    assert F.shape == (3, 4 + 2 + 6)
    assert F[0, 2] == pytest.approx(15.0, rel=0.02)                        # ring radius of a thin ring
    assert F[1, 3] == pytest.approx(0.0, abs=1e-9)                         # round: no ellipticity
    # (64 - 4) / (64 + 4) for an axis-aligned Gaussian with variances 64 and 4
    assert F[2, 3] == pytest.approx(60 / 68, rel=1e-3)
    with pytest.raises(ValueError):
        C.image_statistics(np.stack([ring]), {"saliency": {}})


def test_logistic_floor_learns_signal_and_stays_at_chance_without_it():
    from scipy.optimize import check_grad

    rng = np.random.default_rng(8)
    n, d, k = 1500, 4, 3
    y = rng.integers(0, k, n)
    X_sig = rng.normal(size=(n, d)) + 2.0 * np.eye(k, d)[y]
    m = C.fit_logistic(X_sig[:1000], y[:1000], l2=1e-3)
    acc = np.mean(C.predict_logistic(m, X_sig[1000:]).argmax(axis=1) == y[1000:])
    assert m["converged"] and acc > 0.8
    X_noise = rng.normal(size=(n, d))
    m0 = C.fit_logistic(X_noise[:1000], y[:1000], l2=1e-3)
    acc0 = np.mean(C.predict_logistic(m0, X_noise[1000:]).argmax(axis=1) == y[1000:])
    assert abs(acc0 - 1 / k) < 5 * np.sqrt((1 / k) * (1 - 1 / k) / 500)
    P = C.predict_logistic(m, X_sig)
    assert np.allclose(P.sum(axis=1), 1.0)
    # gradient of the loss, checked numerically (would catch e.g. a missing penalty term)
    Z = (X_sig[:200] - X_sig[:200].mean(0)) / X_sig[:200].std(0)
    Y = np.eye(k)[y[:200]]
    theta = rng.normal(size=d * k + k)
    err = check_grad(lambda t: C.logistic_loss(t, Z, Y, 0.3)[0], lambda t: C.logistic_loss(t, Z, Y, 0.3)[1], theta)
    assert err < 1e-5 * max(1.0, np.linalg.norm(C.logistic_loss(theta, Z, Y, 0.3)[1]))


def test_bootstrap_rejects_bad_settings():
    p, y, _ = _calibrated(50, seed=9)
    with pytest.raises(ValueError):
        C.gap_positive_test(p, y, 0, -1, 1)


def test_zero_resamples_gives_the_point_estimate_only():
    p, y, _ = _calibrated(50, seed=9)
    r = C.gap_positive_test(p, y, 0, 0, 1)
    assert r["n_boot"] == 0 and np.isnan(r["p_value"]) and r["estimate"] == pytest.approx(C.confidence_gap(p, y, 0))


def test_accuracy_drop_on_an_absent_class_is_undefined():
    p, y, _ = _calibrated(30, seed=3)
    with pytest.raises(C.UndefinedStatistic):
        C.accuracy_drop_test(p, p, np.zeros_like(y), 2)


def test_auc_without_the_loop_equals_the_former_loop():
    """QA 2026-11-21 (D092-D096) M-5: the vectorised tie ranks give exactly the former values."""
    def auc_loop(s, pos):
        order = np.argsort(s, kind="mergesort")
        ranks = np.empty(len(s))
        ss = s[order]
        start = np.flatnonzero(np.r_[True, ss[1:] != ss[:-1]])
        stop = np.r_[start[1:], len(s)]
        for i, j in zip(start, stop):
            ranks[order[i:j]] = (i + j - 1) / 2.0 + 1.0
        n1, n0 = int(pos.sum()), int((~pos).sum())
        return float((ranks[pos].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))

    rng = np.random.default_rng(4)
    for n, levels in ((50, 3), (500, 20), (2000, 10**6)):
        s = rng.integers(0, levels, n).astype(float)
        pos = rng.random(n) < 0.3
        assert C.auc(s, pos) == auc_loop(s, pos)
