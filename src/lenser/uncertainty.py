"""Calibration estimators, selective prediction (abstention) and temperature scaling (pure numpy).

Status: a tested library of CANDIDATE estimators. Which of them are confirmatory, with which bins
and thresholds, is fixed in the P4 pre-registration; until then every number from here is descriptive.

Why more than the plain 15-bin ECE of lenser.metrics:
- the plain ("plug-in") binned ECE is biased upward for finite samples and depends on the binning
  (Nixon et al. 2019; Kumar et al. 2019), so equal-mass bins and a debiased estimator are provided;
- top-label ECE ignores the non-predicted classes, so a class-wise version is provided;
- abstention is scored by the risk-coverage curve and its areas (AURC, E-AURC: Geifman et al. 2019;
  AUGRC: Traub et al. 2024), which do not depend on any one confidence threshold.

Conventions: `probs` is (n, K) with rows summing to 1; `labels` is (n,) int; confidence = max probability
unless a `confidence` array is given. All functions are deterministic.
"""

from __future__ import annotations

import numpy as np

from lenser.metrics import _check, softmax

# ------------------------------------------------------------------ binning helpers


def _bins_equal_width(conf: np.ndarray, n_bins: int) -> np.ndarray:
    return np.minimum((conf * n_bins).astype(int), n_bins - 1)


def _bins_equal_mass(conf: np.ndarray, n_bins: int) -> np.ndarray:
    """Bin index per item from its rank, so bins hold (almost) equal numbers of items.

    Tied confidences get the same (average) rank and therefore the same bin, so the result does not
    depend on the order of the data. With many ties the bins are then not exactly equal in size."""
    n = len(conf)
    order = np.argsort(conf, kind="mergesort")
    sorted_conf = conf[order]
    ranks = np.empty(n, dtype=np.float64)
    start = np.flatnonzero(np.r_[True, sorted_conf[1:] != sorted_conf[:-1]])  # first index of each tie group
    stop = np.r_[start[1:], n]
    # average 1-based rank of each tie group, assigned without a Python loop (D-118: bootstrap resamples have
    # thousands of tie groups); the same arithmetic as the former loop, so the values are identical
    group = np.cumsum(np.r_[True, sorted_conf[1:] != sorted_conf[:-1]]) - 1
    ranks[order] = ((start + stop - 1) / 2.0 + 1.0)[group]
    return np.minimum(((ranks - 0.5) / n * n_bins).astype(int), n_bins - 1)


def _binned(conf: np.ndarray, hit: np.ndarray, bins: np.ndarray, n_bins: int):
    """Per non-empty bin: (count, mean confidence, mean outcome)."""
    out = []
    for b in range(n_bins):
        m = bins == b
        if m.any():
            out.append((int(m.sum()), float(conf[m].mean()), float(hit[m].mean())))
    return out


def _top_label(probs, labels):
    p, y = _check(probs, labels)
    return p.max(axis=1), (p.argmax(axis=1) == y).astype(float)


# ------------------------------------------------------------------ calibration error


def ece(probs, labels, n_bins: int = 15, binning: str = "equal_width") -> float:
    """Top-label expected calibration error: sum over bins of (bin share) * |accuracy - mean confidence|.

    binning = "equal_width" reproduces lenser.metrics.ece; "equal_mass" puts the same number of
    images in every bin (bins are narrow where predictions are dense), which is less sensitive to
    almost-empty bins.
    """
    conf, hit = _top_label(probs, labels)
    if binning == "equal_width":
        bins = _bins_equal_width(conf, n_bins)
    elif binning == "equal_mass":
        bins = _bins_equal_mass(conf, n_bins)
    else:
        raise ValueError(f"unknown binning {binning!r}")
    n = len(conf)
    return float(sum(c / n * abs(acc - mc) for c, mc, acc in _binned(conf, hit, bins, n_bins)))


def squared_ce(probs, labels, n_bins: int = 15, debiased: bool = True) -> float:
    """Squared (L2) top-label calibration error with equal-mass bins.

    plug-in:  sum_b p_b (c_b - a_b)^2,
    debiased: sum_b p_b [ (c_b - a_b)^2 - a_b (1 - a_b) / (n_b - 1) ]     (Kumar et al. 2019, Def. 5.2)
    with p_b the share of images in bin b, n_b their number, c_b the mean confidence, a_b the accuracy.
    The subtracted term is the sampling variance of a_b, which inflates the plug-in estimate even for a
    perfectly calibrated model. The debiased value can be slightly negative; report it as is, or use
    `debiased_ce` for the signed square root. Bins with one image contribute their plug-in term.
    """
    conf, hit = _top_label(probs, labels)
    bins = _bins_equal_mass(conf, n_bins)
    n = len(conf)
    total = 0.0
    for c, mc, acc in _binned(conf, hit, bins, n_bins):
        term = (mc - acc) ** 2
        if debiased and c > 1:
            term -= acc * (1.0 - acc) / (c - 1)
        total += c / n * term
    return float(total)


def debiased_ce(probs, labels, n_bins: int = 15) -> float:
    """sign(x) * sqrt(|x|) of the debiased squared calibration error, in the same units as ECE."""
    x = squared_ce(probs, labels, n_bins, debiased=True)
    return float(np.sign(x) * np.sqrt(abs(x)))


def classwise_ece(probs, labels, n_bins: int = 15) -> float:
    """Class-wise ECE (Kull et al. 2019): for each class k, bin the predicted probability of k
    (equal width) and compare it with the frequency of k; average the K per-class errors."""
    p, y = _check(probs, labels)
    n, k = p.shape
    total = 0.0
    for c in range(k):
        conf, hit = p[:, c], (y == c).astype(float)
        bins = _bins_equal_width(conf, n_bins)
        total += sum(cnt / n * abs(freq - mc) for cnt, mc, freq in _binned(conf, hit, bins, n_bins))
    return float(total / k)


def reliability_table(probs, labels, n_bins: int = 15, binning: str = "equal_mass") -> list[dict]:
    """Rows of a reliability diagram: count, mean confidence and accuracy per non-empty bin."""
    conf, hit = _top_label(probs, labels)
    bins = _bins_equal_mass(conf, n_bins) if binning == "equal_mass" else _bins_equal_width(conf, n_bins)
    return [{"n": c, "confidence": mc, "accuracy": acc} for c, mc, acc in _binned(conf, hit, bins, n_bins)]


# ------------------------------------------------------------------ selective prediction


def risk_coverage(probs, labels, confidence=None) -> tuple[np.ndarray, np.ndarray]:
    """Risk-coverage curve. Images are sorted by decreasing confidence; for i = 1..n the model answers
    the i most confident images: coverage_i = i/n, risk_i = (errors among them) / i.
    Ties keep their original order (stable sort)."""
    p, y = _check(probs, labels)
    conf = p.max(axis=1) if confidence is None else np.asarray(confidence, dtype=np.float64)
    if conf.shape != (len(y),):
        raise ValueError("confidence must have shape (n,)")
    wrong = (p.argmax(axis=1) != y).astype(np.float64)
    order = np.argsort(-conf, kind="mergesort")
    cum_err = np.cumsum(wrong[order])
    i = np.arange(1, len(y) + 1)
    return i / len(y), cum_err / i


def aurc(probs, labels, confidence=None) -> float:
    """Area under the risk-coverage curve = mean of risk_i over i = 1..n (Geifman et al. 2019). Lower is better."""
    return float(risk_coverage(probs, labels, confidence)[1].mean())


def optimal_aurc(n: int, n_errors: int) -> float:
    """AURC of the best possible ranking (all errors ranked last), computed exactly."""
    i = np.arange(1, n + 1)
    return float((np.maximum(0, i - (n - n_errors)) / i).mean())


def e_aurc(probs, labels, confidence=None) -> float:
    """Excess AURC = AURC minus the AURC of a perfect ranking at the same accuracy (Geifman et al. 2019).
    It isolates how well confidence ranks errors from how many errors there are."""
    p, y = _check(probs, labels)
    n_err = int((p.argmax(axis=1) != y).sum())
    return aurc(p, y, confidence) - optimal_aurc(len(y), n_err)


def augrc(probs, labels, confidence=None) -> float:
    """Area under the generalized risk-coverage curve (Traub et al. 2024): mean over i of
    (errors among the i most confident images) / n, i.e. the rate of *undetected* errors averaged over
    all coverages. Unlike AURC it weights every error by how many thresholds fail to catch it."""
    cov, risk = risk_coverage(probs, labels, confidence)
    return float((risk * cov).mean())


def selective_accuracy(probs, labels, coverage: float, confidence=None) -> float:
    """Accuracy on the ceil(coverage * n) most confident images."""
    if not 0.0 < coverage <= 1.0:
        raise ValueError("coverage must be in (0, 1]")
    cov, risk = risk_coverage(probs, labels, confidence)
    i = int(np.ceil(coverage * len(cov)))
    return float(1.0 - risk[i - 1])


def coverage_at_risk(probs, labels, max_risk: float, confidence=None) -> float:
    """Largest coverage whose selective risk is <= max_risk (0 if none)."""
    cov, risk = risk_coverage(probs, labels, confidence)
    ok = np.flatnonzero(risk <= max_risk)
    return float(cov[ok[-1]]) if len(ok) else 0.0


def failure_auroc(probs, labels, confidence=None) -> float:
    """Failure-detection AUROC (pre-registration §4, D-083): the probability that a randomly chosen CORRECT prediction
    has a higher confidence than a randomly chosen WRONG one (ties count one half). 0.5 = confidence does not rank the
    model's own errors at all; 1 = every error is less confident than every success. Unlike AUGRC it does not change
    when accuracy alone changes. NaN if there are no errors or no successes."""
    from lenser.confirmatory import auc

    p, y = _check(probs, labels)
    conf = p.max(axis=1) if confidence is None else np.asarray(confidence, dtype=np.float64)
    return auc(conf, p.argmax(axis=1) == y)


def _reflected_gaussian(t: np.ndarray, f: np.ndarray, sigma: float) -> np.ndarray:
    """K(t, f) for a Gaussian of width sigma reflected at 0 and 1: the mirror images of f are 2k + f and 2k - f.
    Rows t, columns f. Each column integrates to 1 over [0, 1]."""
    d = t[:, None] - f[None, :]
    s = t[:, None] + f[None, :]
    k_max = int(np.ceil(6 * sigma / 2)) + 1
    out = np.zeros_like(d)
    for k in range(-k_max, k_max + 1):
        # an image whose distance to every grid point exceeds 10 sigma adds less than 1e-21 of its peak: skipped
        if 2 * abs(k) - 1 <= 10 * sigma:                      # t - f lies in [-1, 1]; image at 2k
            out += np.exp(-0.5 * ((d - 2 * k) / sigma) ** 2)
        if max(0.0, abs(2 * k - 1) - 1) <= 10 * sigma:        # t + f lies in [0, 2]; image at 2k
            out += np.exp(-0.5 * ((s - 2 * k) / sigma) ** 2)
    return out / (np.sqrt(2 * np.pi) * sigma)


def smooth_ece_at(conf, hit, sigma: float, n_grid: int | None = None, chunk: int | None = None) -> float:
    """Smooth ECE at a fixed bandwidth (Blasiok and Nakkiran 2023, arXiv:2309.12236): the residuals conf - hit are
    smoothed with a reflected Gaussian kernel of width sigma on [0, 1]; smECE_sigma = integral of |smoothed residual
    density| / integral of the smoothed density of conf. Integrals on a uniform grid of n_grid points (default:
    enough that the grid step is at most sigma / 20)."""
    f = np.asarray(conf, dtype=np.float64)
    r = f - np.asarray(hit, dtype=np.float64)
    if f.ndim != 1 or r.shape != f.shape or not np.all((f >= 0) & (f <= 1)):
        raise ValueError("conf must be a 1-D array in [0, 1] with one hit per entry")
    if sigma <= 0:
        raise ValueError("sigma must be positive")
    n_grid = n_grid or max(2001, int(np.ceil(20 / sigma)) + 1)
    t = np.linspace(0.0, 1.0, n_grid)
    chunk = chunk or max(50, int(4_000_000 // n_grid))      # keeps each kernel block near 32 MB (QA L-7)
    num, dens = np.zeros(n_grid), np.zeros(n_grid)
    for a in range(0, len(f), chunk):
        K = _reflected_gaussian(t, f[a:a + chunk], sigma)
        num += K @ r[a:a + chunk]
        dens += K.sum(axis=1)
    return float(np.trapezoid(np.abs(num), t) / np.trapezoid(dens, t))


def smooth_ece(probs, labels, tol: float = 1e-5, sigma_min: float = 1e-3) -> dict:
    """Top-label smooth ECE with the paper's automatic bandwidth: the fixed point sigma* = smECE_{sigma*}, found by
    bisection on (0, 1] (smECE_sigma decreases as sigma grows, so the fixed point is unique). Returns the value at
    sigma* and sigma* itself. A fixed point below sigma_min (an almost perfectly calibrated, very large sample) is
    reported at sigma_min, as in the authors' reference code. Pre-registration §4 (D-083): reported beside the binned
    top-label ECE."""
    conf, hit = _top_label(probs, labels)
    if smooth_ece_at(conf, hit, sigma_min) <= sigma_min:
        return {"smooth_ece": smooth_ece_at(conf, hit, sigma_min), "sigma": sigma_min}
    lo, hi = sigma_min, 1.0
    if smooth_ece_at(conf, hit, hi) >= hi:
        return {"smooth_ece": smooth_ece_at(conf, hit, hi), "sigma": hi}
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if smooth_ece_at(conf, hit, mid) > mid:
            lo = mid
        else:
            hi = mid
    return {"smooth_ece": smooth_ece_at(conf, hit, hi), "sigma": hi}


# ------------------------------------------------------------------ temperature scaling


def _nll_slope(logits: np.ndarray, labels: np.ndarray, beta: float) -> float:
    """d/d(beta) of the mean NLL of softmax(beta * logits): mean( E_p[z] - z_true )."""
    p = softmax(beta * logits)
    return float(np.mean((p * logits).sum(axis=1) - logits[np.arange(len(labels)), labels]))


def fit_temperature(logits, labels, lo: float = 1e-2, hi: float = 1e2, iters: int = 80) -> float:
    """Temperature T > 0 minimising the NLL of softmax(logits / T) (Guo et al. 2017).

    The NLL is convex in beta = 1/T, so its slope has one sign change; we bisect on log(beta).
    Returns T clipped to [1/hi, 1/lo]. Fit on in-distribution VALIDATION logits only.
    """
    z = np.asarray(logits, dtype=np.float64)
    y = np.asarray(labels).astype(int)
    if z.ndim != 2 or y.shape != (z.shape[0],):
        raise ValueError("logits must be (n, K) and labels (n,)")
    if not np.all(np.isfinite(z)):      # a NaN would silently drive the bisection to a bound (QA 2026-11-21 H-2)
        raise ValueError("logits must be finite")
    a, b = np.log(lo), np.log(hi)
    if _nll_slope(z, y, np.exp(a)) >= 0:
        return float(1.0 / lo)
    if _nll_slope(z, y, np.exp(b)) <= 0:
        return float(1.0 / hi)
    for _ in range(iters):
        mid = 0.5 * (a + b)
        if _nll_slope(z, y, np.exp(mid)) < 0:
            a = mid
        else:
            b = mid
    return float(1.0 / np.exp(0.5 * (a + b)))


def apply_temperature(logits, temperature: float) -> np.ndarray:
    if temperature <= 0:
        raise ValueError("temperature must be positive")
    return softmax(np.asarray(logits, dtype=np.float64) / temperature)


def ensemble_probs(logits_list) -> np.ndarray:
    """Deep-ensemble prediction: the mean of the members' probabilities (Lakshminarayanan et al. 2017)."""
    return np.mean([softmax(z) for z in logits_list], axis=0)


def summary(probs, labels, n_bins: int = 15) -> dict:
    """Descriptive bundle of the candidate estimators."""
    return {
        "ece_equal_mass": ece(probs, labels, n_bins, "equal_mass"),
        "debiased_ce": debiased_ce(probs, labels, n_bins),
        "squared_ce_debiased": squared_ce(probs, labels, n_bins, debiased=True),
        "classwise_ece": classwise_ece(probs, labels, n_bins),
        "aurc": aurc(probs, labels),
        "e_aurc": e_aurc(probs, labels),
        "augrc": augrc(probs, labels),
        "selective_accuracy_at_80": selective_accuracy(probs, labels, 0.8),
        "selective_accuracy_at_50": selective_accuracy(probs, labels, 0.5),
    }


def calibration_noise_floor(probs, estimator, n_resamples: int = 2000, seed: int = 0, observed_labels=None) -> dict:
    """Sampling noise floor of a calibration-error estimator by consistency resampling (re-check N5; D-049).

    Labels are redrawn from the model's OWN predicted probabilities (so the model is perfectly calibrated by
    construction) `n_resamples` times; `estimator(probs, labels)` is recomputed each time with the production code and
    binning. Returns the floor's mean and 95th percentile, and, if `observed_labels` are given, the observed value and
    the Monte Carlo p-value P(floor >= observed). A miscalibration is claimed only when the observed value exceeds the
    floor's 95th percentile (after any multiplicity correction); a value below it means "not detected", not "calibrated".
    Use a different `seed` per model and rung (e.g. derived from their names) so their floors are not correlated, and
    enough `n_resamples` that 1 / (n_resamples + 1) is below the smallest Holm level used (QA F8).
    """
    p = np.asarray(probs, dtype=np.float64)
    if p.ndim != 2 or not np.allclose(p.sum(axis=1), 1.0, atol=1e-6) or np.any(p < 0):
        raise ValueError("probs must be an (n, K) array of non-negative probability rows")
    if int(n_resamples) < 1:
        raise ValueError("n_resamples must be at least 1 (the smallest possible p-value is 1 / (n_resamples + 1))")
    if observed_labels is not None and np.asarray(observed_labels).shape != (len(p),):
        raise ValueError("observed_labels must have one label per row of probs")
    rng = np.random.default_rng(seed)
    cum = np.cumsum(p, axis=1)
    cum[:, -1] = 1.0
    vals = np.empty(n_resamples)
    for b in range(n_resamples):
        u = rng.random(len(p))[:, None]
        labels = (u >= cum).sum(axis=1)         # inverse-CDF draw; u >= cum never selects a zero-probability class (QA F7)
        vals[b] = estimator(p, labels)
    out = {"floor_mean": float(vals.mean()), "floor_q95": float(np.quantile(vals, 0.95)), "n_resamples": n_resamples}
    if observed_labels is not None:
        obs = float(estimator(p, np.asarray(observed_labels)))
        out.update({"observed": obs, "excess_over_floor_mean": obs - out["floor_mean"],
                    "p_value": float((1 + np.sum(vals >= obs)) / (1 + n_resamples))})
    return out
