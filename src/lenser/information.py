"""Marginalised information limit (U3 in docs/master_plan.md; design in
docs/research/P3_information_limit_prior_work.md; decisions D-034, D-035, D-037).

Question per image: how much of the substructure signal can NOT be imitated by small changes of the lens
and source parameters? With

    s  = noise-free signal (image with substructure minus the same image without), in counts
    C  = noise covariance, diagonal, from lenser.oracle.noise_variance
    J  = Jacobian of the smooth (no-substructure) image with respect to the nuisance parameters

the whitened quantities are b = s / sqrt(var) and A = J / sqrt(var)[:, None], and

    S/N_oracle       = || b ||
    S/N_marginalised = || b - P_A b ||     (P_A = orthogonal projection onto the column space of A)

S/N_marginalised^2 is the improvement in chi^2 from adding the substructure after the smooth model has been
re-fitted to first order (a linearised refit). It is never larger than S/N_oracle. The projection uses an
SVD with a relative singular-value cutoff `rcond`: directions the data cannot distinguish (degenerate
parameter combinations) are dropped, and the condition number and effective rank are reported.

Prior work: Fisher analyses of substructure with lens and source nuisances exist (hezaveh2012, adam2026 in
paper/refs.bib). This module applies the idea per image as a yardstick for classifiers (D-037); it is not a
new method.

Linearisation limit: valid for small signals. For large signals the linear projection can misjudge a true
non-linear refit; check on a subsample before relying on it.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass

import numpy as np

# (block, component index, parameter, step, step kind). "rel" = step x |value| (with an absolute floor).
DEFAULT_NUISANCE: tuple[tuple[str, int, str, float, str], ...] = (
    ("lens", 0, "theta_E", 1e-3, "rel"),
    ("lens", 0, "e1", 1e-3, "abs"),
    ("lens", 0, "e2", 1e-3, "abs"),
    ("lens", 0, "center_x", 1e-3, "abs"),
    ("lens", 0, "center_y", 1e-3, "abs"),
    ("lens", 1, "gamma1", 1e-3, "abs"),
    ("lens", 1, "gamma2", 1e-3, "abs"),
    ("source", 0, "amp", 1e-3, "rel"),
    ("source", 0, "R_sersic", 1e-3, "rel"),
    ("source", 0, "n_sersic", 1e-3, "rel"),
    ("source", 0, "e1", 1e-3, "abs"),
    ("source", 0, "e2", 1e-3, "abs"),
    ("source", 0, "center_x", 1e-3, "abs"),
    ("source", 0, "center_y", 1e-3, "abs"),
)
# For image (INTERPOL) sources: real COSMOS galaxies and their truncated twins (D-046). A MINIMAL set: the source's
# internal structure is held fixed (only brightness, position, rotation and size via the pixel scale may change),
# so the resulting limit is optimistic (an upper bound); more flexible source models absorb more (adam2026, D-037).
IMAGE_SOURCE_NUISANCE: tuple[tuple[str, int, str, float, str], ...] = DEFAULT_NUISANCE[:7] + (
    ("source", 0, "amp", 1e-3, "rel"),
    ("source", 0, "center_x", 1e-3, "abs"),
    ("source", 0, "center_y", 1e-3, "abs"),
    ("source", 0, "phi_G", 1e-3, "abs"),
    ("source", 0, "scale", 1e-3, "rel"),
)
ABS_FLOOR = 1e-6


@dataclass(frozen=True)
class Projection:
    snr_oracle: float
    snr_marginalised: float
    fraction_absorbed: float      # 1 - (S/N_marg / S/N_oracle)^2: share of chi^2 the nuisances can imitate
    effective_rank: int
    condition_number: float

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)


def project_out(signal: np.ndarray, variance: np.ndarray, jacobian: np.ndarray, rcond: float = 1e-8) -> Projection:
    """Split the whitened signal into the part a linear nuisance change can imitate and the rest.

    signal: (n,) or image; variance: same shape, > 0; jacobian: (n, k) (columns = d image / d parameter).
    """
    s = np.asarray(signal, dtype=np.float64).ravel()
    v = np.asarray(variance, dtype=np.float64).ravel()
    J = np.asarray(jacobian, dtype=np.float64).reshape(s.size, -1)
    if np.any(v <= 0) or not np.all(np.isfinite(v)):
        raise ValueError("variance must be positive and finite")
    w = 1.0 / np.sqrt(v)
    b = s * w
    A = J * w[:, None]
    oracle2 = float(b @ b)
    marg2, rank, cond = _augmented_residual2(b, A, rcond)
    frac = 0.0 if oracle2 == 0 else max(0.0, 1.0 - marg2 / oracle2)
    return Projection(float(np.sqrt(oracle2)), float(np.sqrt(marg2)), frac, rank, cond)


def _augmented_residual2(b: np.ndarray, A: np.ndarray, rcond: float,
                         normalise_columns: bool = False) -> tuple[float, int, float]:
    """min over x of ||b - A x||^2 for a whitened signal b and design A, by SVD with a relative cutoff `rcond`.
    Returns (squared residual, effective rank, condition number). Shared by the flat and prior-aware limits.

    normalise_columns: scale every column to unit length first. The residual does not depend on column scaling
    (same span), but the cutoff does: without it, one very large column (e.g. a prior row with a tiny variance)
    raises the largest singular value and can silently drop real data directions (QA of WP1). Used by the
    prior-aware limit; the flat projection keeps its original behaviour so committed results stay reproducible."""
    if A.shape[1] == 0 or not np.any(A):
        return float(b @ b), 0, float("nan")
    if normalise_columns:
        norms = np.linalg.norm(A, axis=0)
        A = A[:, norms > 0] / norms[norms > 0]
        if A.shape[1] == 0:
            return float(b @ b), 0, float("nan")
    U, sv, _ = np.linalg.svd(A, full_matrices=False)
    keep = sv > rcond * sv[0]
    Uk = U[:, keep]
    resid = b - Uk @ (Uk.T @ b)
    return float(resid @ resid), int(keep.sum()), float(sv[0] / sv[keep][-1])


def prior_aware_snr(signal: np.ndarray, variance: np.ndarray, jacobian: np.ndarray, prior_variance,
                    rcond: float = 1e-8) -> dict:
    """S/N of the substructure for an observer who knows the POPULATION the nuisance parameters come from, but not
    this image's values (pre-registration draft v2 §4, decision D-052).

    With whitened signal b, whitened Jacobian A and nuisance covariance Sigma = diag(prior_variance):

        S/N^2 = b^T (I + A Sigma A^T)^-1 b = min_x ||b - A x||^2 + x^T Sigma^-1 x       (Woodbury)

    i.e. the signal's distance from the smooth-model family, measured with the noise PLUS the spread that the
    population of lenses and sources adds. It is computed as an augmented least-squares problem
    [b; 0] ~ [A; Sigma^-1/2] x, so no large matrix is formed. Per parameter, `prior_variance` is
      0      : the parameter is the same in every image (known; its column is dropped),
      > 0    : Gaussian spread with this variance (in the parameter's own units, as the Jacobian),
      None or inf : no usable population information (flat prior; zero precision).
    Limits: all 0 gives the oracle S/N; all flat gives the flat-prior projection of `project_out`.
    Assumes a linear model and a Gaussian population; for a non-Gaussian population (e.g. uniform) only its
    variance is used, which is the stated approximation. How linear the image really is over one population
    standard deviation is measured by `prior_linearity` and must be reported next to this limit.
    """
    s = np.asarray(signal, dtype=np.float64).ravel()
    v = np.asarray(variance, dtype=np.float64).ravel()
    J = np.asarray(jacobian, dtype=np.float64).reshape(s.size, -1)
    pv = list(prior_variance)
    if len(pv) != J.shape[1]:
        raise ValueError(f"prior_variance has {len(pv)} entries for {J.shape[1]} nuisance parameters")
    if np.any(v <= 0) or not np.all(np.isfinite(v)):
        raise ValueError("variance must be positive and finite")
    precision = []
    for p in pv:
        if p is None or (isinstance(p, float) and np.isinf(p)):
            precision.append(0.0)
        elif not np.isfinite(p) or p < 0:
            raise ValueError("prior variances must be >= 0, inf or None")
        else:
            precision.append(np.inf if p == 0 else 1.0 / float(p))
    precision = np.asarray(precision, dtype=np.float64)
    w = 1.0 / np.sqrt(v)
    b = s * w
    free = ~np.isinf(precision)                        # known parameters (variance 0) cannot absorb anything
    A = (J * w[:, None])[:, free]
    root_prec = np.sqrt(precision[free])
    A_aug = np.vstack([A, np.diag(root_prec)]) if A.shape[1] else A
    b_aug = np.concatenate([b, np.zeros(A.shape[1])])
    oracle2 = float(b @ b)
    r2, rank, cond = _augmented_residual2(b_aug, A_aug, rcond, normalise_columns=True)
    return {"snr_oracle": float(np.sqrt(oracle2)), "snr_prior": float(np.sqrt(r2)),
            "fraction_absorbed_prior": 0.0 if oracle2 == 0 else max(0.0, 1.0 - r2 / oracle2),
            "n_known": int((~free).sum()), "n_flat": int(np.sum(precision == 0)),
            "effective_rank_prior": rank, "condition_number_prior": cond}


def nuisance_prior_from_settings(sim, nuisance=DEFAULT_NUISANCE) -> list:
    """Population variance of each nuisance parameter, READ from the simulator settings that generate it
    (lenser.sim.deeplense_like: _macro, _source, _real_source). Nothing is typed here; a parameter whose
    generating rule is not mapped raises an error rather than getting a silent default.

    Rules (each follows the simulator's own draw):
      lens theta_E    theta_E = theta_e(M0) * 10^(sigma_m z / 2), z ~ N(0,1): lognormal variance
                      theta0^2 exp(a^2) (exp(a^2) - 1), a = ln(10) sigma_m / 2
      lens e1, e2     N(mean, lens_e_sigma^2)
      lens centres    fixed at 0 in every image: variance 0
      shear g1, g2    N(mean, shear_sigma^2)
      source centres  uniform on [-source_offset_max, +source_offset_max]: variance max^2 / 3
      Sersic source amp, R_sersic, n_sersic, e1, e2: fixed by the settings: variance 0
      real-galaxy source (INTERPOL) amp, phi_G, scale: set per galaxy (flux matching, uniform rotation over the
                      circle, catalogue pixel scale): no usable Gaussian population, flat (None). This makes the
                      limit for real galaxies conservative in these three parameters.
    """
    s = sim.s
    if s.source_model == "sersic" and s.source_knots > 0:
        raise ValueError("source knots are drawn at random but are not nuisance parameters; the prior-aware limit "
                         "is not defined for settings with source_knots > 0")
    theta0 = float(sim.theta_e(s.main_halo_mass))
    a = np.log(10.0) * s.main_halo_log10_mass_sigma / 2.0
    real_source = s.source_model != "sersic"
    out = []
    for block, idx, name, _, _ in nuisance:
        key = (block, idx, name)
        if key == ("lens", 0, "theta_E"):
            out.append(float(theta0 ** 2 * np.exp(a ** 2) * np.expm1(a ** 2)))
        elif key in (("lens", 0, "e1"), ("lens", 0, "e2")):
            out.append(float(s.lens_e_sigma) ** 2)
        elif key in (("lens", 0, "center_x"), ("lens", 0, "center_y")):
            out.append(0.0)
        elif key in (("lens", 1, "gamma1"), ("lens", 1, "gamma2")):
            out.append(float(s.shear_sigma) ** 2)
        elif key in (("source", 0, "center_x"), ("source", 0, "center_y")):
            out.append(float(s.source_offset_max) ** 2 / 3.0)
        elif not real_source and block == "source" and idx == 0 and name in ("amp", "R_sersic", "n_sersic", "e1", "e2"):
            out.append(0.0)
        elif real_source and block == "source" and idx == 0 and name in ("amp", "phi_G", "scale"):
            out.append(None)
        else:
            raise ValueError(f"no population rule for nuisance parameter {block}{idx}.{name} with source model "
                             f"{s.source_model!r}; add one to nuisance_prior_from_settings")
    return out


def ideal_observer_accuracy(snr) -> np.ndarray:
    """Best possible accuracy for telling apart two equally likely, exactly known signal patterns in Gaussian noise
    whose separation (Mahalanobis distance) is `snr`: Phi(snr / 2). A ceiling for the two-class question under the
    linear, Gaussian approximation of the information limit; descriptive only (pre-registration §4)."""
    from scipy.stats import norm

    d = np.asarray(snr, dtype=np.float64)
    if np.any(d < 0):
        raise ValueError("snr must be >= 0")
    return norm.cdf(d / 2.0)


def _param_step(value: float, step: float, kind: str) -> float:
    if kind == "rel":
        return max(abs(value) * step, ABS_FLOOR)
    if kind == "abs":
        return step
    raise ValueError(f"unknown step kind {kind!r}")


def smooth_jacobian(sim, parts, nuisance=DEFAULT_NUISANCE, step_scale: float = 1.0) -> tuple[np.ndarray, list[str]]:
    """Central finite-difference Jacobian (counts per unit parameter) of the SMOOTH image with respect to the
    nuisance parameters. Smooth = everything except the class's substructure (`Parts.smooth_lens`): the macro lens
    (SIE + shear, the first two lens components), any line-of-sight haloes (held fixed, D-055), and the source.

    `parts` comes from DeepLenseLikeSimulator.draw(); any substructure in it is ignored here.
    """
    lens_list, base_lens, zs = parts.smooth_lens()
    src_list = parts.src_list
    for block, idx, name, _, _ in nuisance:
        target = parts.lens_kw if block == "lens" else parts.src_kw
        if (block == "lens" and idx >= parts.n_macro) or idx >= len(target) or name not in target[idx]:
            raise ValueError(f"nuisance parameter {block}{idx}.{name} does not exist for this image's models "
                             f"({src_list if block == 'source' else lens_list[:2]}); nuisance lens parameters belong "
                             f"to the macro lens (components 0, 1); choose a nuisance set that matches the source "
                             f"model (e.g. a real-galaxy INTERPOL source has no R_sersic)")
    base_src = [dict(k) for k in parts.src_kw]
    cols, names = [], []
    for block, idx, name, step, kind in nuisance:
        target = base_lens if block == "lens" else base_src
        h = _param_step(float(target[idx][name]), step * step_scale, kind)
        plus_l, plus_s = [dict(k) for k in base_lens], [dict(k) for k in base_src]
        minus_l, minus_s = [dict(k) for k in base_lens], [dict(k) for k in base_src]
        (plus_l if block == "lens" else plus_s)[idx][name] += h
        (minus_l if block == "lens" else minus_s)[idx][name] -= h
        up = sim.render(lens_list, plus_l, src_list, plus_s, parts.exp_time, zs)
        down = sim.render(lens_list, minus_l, src_list, minus_s, parts.exp_time, zs)
        cols.append(((up - down) / (2.0 * h)).ravel())
        names.append(f"{block}{idx}.{name}")
    return np.stack(cols, axis=1), names


def prior_linearity(sim, parts, nuisance, prior_variance, variance: np.ndarray, jacobian: np.ndarray) -> dict:
    """How linear is the smooth image over ONE population standard deviation of each Gaussian-spread nuisance
    parameter? For parameter k with spread sigma_k: render the smooth image shifted by +sigma_k and by -sigma_k,
    and compare with the linear prediction +-J_k sigma_k (all whitened by the noise):

        nonlinearity_k = max over the two signs of ||(shifted - smooth) - (+-J_k sigma_k)|| / ||J_k sigma_k||

    0 = perfectly linear; values near or above 1 mean the Gaussian-linear prior-aware limit is only a rough
    approximation for that parameter (QA of WP1). Known (0) and flat (None/inf) parameters are skipped."""
    w = 1.0 / np.sqrt(np.asarray(variance, dtype=np.float64).ravel())
    lens_list, base_lens, zs = parts.smooth_lens()
    src_list = parts.src_list
    base_src = [dict(k) for k in parts.src_kw]
    smooth = sim.render(lens_list, base_lens, src_list, base_src, parts.exp_time, zs).ravel()
    out = {}
    for col, ((block, idx, name, _, _), pv) in enumerate(zip(nuisance, prior_variance)):
        if pv is None or not np.isfinite(pv) or pv <= 0:
            continue
        sd = float(np.sqrt(pv))
        lin = jacobian[:, col] * sd * w
        worst = 0.0
        for sign in (1.0, -1.0):
            lk, sk = [dict(k) for k in base_lens], [dict(k) for k in base_src]
            (lk if block == "lens" else sk)[idx][name] += sign * sd
            shifted = sim.render(lens_list, lk, src_list, sk, parts.exp_time, zs).ravel()
            worst = max(worst, float(np.linalg.norm((shifted - smooth) * w - sign * lin) / np.linalg.norm(lin)))
        out[f"{block}{idx}.{name}"] = worst
    return {"per_parameter": out, "max": max(out.values()) if out else 0.0}


def line_of_sight_renders(sim, parts, seed, n_samples: int) -> np.ndarray:
    """Smooth images (macro lens + source, counts; one column each) under `n_samples` OTHER line-of-sight
    realizations of the same lens, samples 1..n (sample m is always the same draw, so smaller sets are nested)."""
    if n_samples < 2:
        raise ValueError("n_samples must be at least 2")
    if parts.n_line_of_sight == 0:
        raise ValueError("this image has no line of sight")
    macro_l, macro_k = list(parts.lens_list[:parts.n_macro]), [dict(k) for k in parts.lens_kw[:parts.n_macro]]
    z_l = sim.s.z_lens
    renders = []
    for m in range(1, n_samples + 1):
        names, kws, zs = sim.line_of_sight_sample(seed, m, parts.params["theta_E"])
        renders.append(sim.render(macro_l + list(names), macro_k + [dict(k) for k in kws], parts.src_list,
                                  parts.src_kw, parts.exp_time, [z_l, z_l] + list(zs)).ravel())
    return np.stack(renders, axis=1)


def line_of_sight_columns(sim, parts, seed, n_samples: int) -> np.ndarray:
    """Centred image changes from `n_samples` OTHER line-of-sight realizations of the same lens (counts; one column
    each). With prior variance 1 / (n_samples - 1) per column in prior_aware_snr they add the Monte Carlo estimate of
    the interlopers' image covariance C_LOS = D D^T / (M - 1), so the prior-aware limit becomes
    s^T (N + A Sigma A^T + C_LOS)^-1 s: the line of sight is treated as unknown clutter, as it is for a real observer
    (D-055). The reference keeps the image's OWN line of sight (the signal is the difference of class means at fixed
    line of sight; QA of WP2). A finite sample has rank M - 1 and a noisy inverse, so the limit is optimistic for
    small M; image_information reports nested M to check convergence (D-056)."""
    R = line_of_sight_renders(sim, parts, seed, n_samples)
    return R - R.mean(axis=1, keepdims=True)


def _los_prior(signal, var, J, pv, R: np.ndarray, m: int, rcond: float) -> float:
    """Prior-aware S/N with the first m line-of-sight renders as the covariance sample (re-centred on themselves)."""
    D = R[:, :m] - R[:, :m].mean(axis=1, keepdims=True)
    return prior_aware_snr(signal, var, np.column_stack([J, D]), list(pv) + [1.0 / (m - 1)] * m,
                           rcond=rcond)["snr_prior"]


def _inflation_factor(lam: np.ndarray, n: int) -> float:
    """t* solving t (1 - theta(t)) = 1 with theta(t) = (1/n) sum_k t lam_k / (1 + t lam_k) (D-057).

    lam: eigenvalues of the whitened sample covariance Y^T Y / n (n = number of samples - 1). Random-matrix theory
    gives E[(I + t C_hat)^-1] ~ (I + t (1 - theta(t)) C)^-1 for a sample covariance C_hat of Gaussian samples, so
    choosing t (1 - theta) = 1 makes the inflated sample covariance t* C_hat behave, inside the inverse, like the true C.
    h(t) = t (1 - theta(t)) increases from 0; if it never reaches 1 the samples are too few: returns inf."""
    lam = np.asarray(lam, dtype=np.float64)
    lam = lam[lam > 1e-12 * max(float(lam.max(initial=0.0)), 1e-300)]

    def h(t):
        return t * (1.0 - np.sum(t * lam / (1.0 + t * lam)) / n) - 1.0

    hi = 1.0
    while h(hi) < 0:
        hi *= 2.0
        if hi > 1e12:
            return float("inf")
    lo = 0.0
    for _ in range(80):                                    # bisection: h is increasing in t
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if h(mid) < 0 else (lo, mid)
    return 0.5 * (lo + hi)


def los_estimates(signal, variance, jacobian, prior_variance, R: np.ndarray, m: int, folds: int = 4,
                  rcond: float = 1e-8, min_heldout: int = 8) -> dict:
    """Three estimates of the prior-aware S/N with the line of sight UNKNOWN, from the first m line-of-sight renders
    R[:, :m] (D-057). With b, A the noise-whitened signal and Jacobian, K = I + A Sigma A^T (flat parameters projected
    out, known ones dropped) and C_hat the sample covariance of the centred whitened renders:

      plug-in   b^T (K + C_hat)^-1 b            biased UP (Jensen: the quadratic form is convex in C); = snr_prior_los
      inflated  b^T (K + t* C_hat)^-1 b         t* from _inflation_factor; about unbiased for Gaussian clutter,
                                                NaN (flagged) when t* is infinite, i.e. too few samples
      cross-fit mean over folds of (w^T b) / sqrt(w^T K w + w^T C_held-out w), w = (K + C_hat_rest)^-1 b: what a
                                                detector built from the other samples achieves; at most the truth
                                                (a conservative estimate)

    For Gaussian clutter: cross-fit <= truth ~ inflated <= plug-in. Returns the three S/N values and t*."""
    s = np.asarray(signal, dtype=np.float64).ravel()
    w = 1.0 / np.sqrt(np.asarray(variance, dtype=np.float64).ravel())
    A = np.asarray(jacobian, dtype=np.float64).reshape(s.size, -1) * w[:, None]
    b = s * w
    if m < 2 or m > R.shape[1]:
        raise ValueError("need 2 <= m <= number of renders")
    D = (R[:, :m] - R[:, :m].mean(axis=1, keepdims=True)) * w[:, None]
    pv = list(prior_variance)
    if len(pv) != A.shape[1]:
        raise ValueError("prior_variance must have one entry per Jacobian column")
    for p in pv:   # same rule as prior_aware_snr (QA of D-057)
        if p is not None and not (isinstance(p, float) and np.isinf(p)) and (not np.isfinite(p) or p < 0):
            raise ValueError("prior variances must be >= 0, inf or None")
    flat = np.array([p is None or (isinstance(p, float) and np.isinf(p)) for p in pv])
    gauss = np.array([(not f) and float(p) > 0 for p, f in zip(pv, flat)])
    # flat parameters: project their span out of everything (marginalising a flat parameter exactly)
    if flat.any():
        F = A[:, flat]
        norms = np.linalg.norm(F, axis=0)
        F = F[:, norms > 0] / norms[norms > 0]      # unit columns before the cutoff, as in prior_aware_snr
        U, sv, _ = np.linalg.svd(F, full_matrices=False)
        Q = U[:, sv > rcond * sv[0]] if sv.size and sv[0] > 0 else U[:, :0]
        proj = lambda X: X - Q @ (Q.T @ X)                                    # noqa: E731
    else:
        proj = lambda X: X                                                    # noqa: E731
    b, D = proj(b), proj(D)
    G = proj(A[:, gauss] * np.sqrt(np.array([float(p) for p, g in zip(pv, gauss) if g]))) if gauss.any() \
        else np.zeros((s.size, 0))

    def solve(H, x):                       # (I + H H^T)^-1 x by Woodbury
        if H.shape[1] == 0:
            return x
        return x - H @ np.linalg.solve(np.eye(H.shape[1]) + H.T @ H, H.T @ x)

    def snr(t, Dm, n):
        H = np.column_stack([G, np.sqrt(t / n) * Dm])
        return float(np.sqrt(max(b @ solve(H, b), 0.0)))

    n = m - 1
    plug = snr(1.0, D, n)
    # whiten the samples by K: K^-1/2 x = x + U ((1 + S^2)^-1/2 - 1) U^T x, with G = U S V^T
    if G.shape[1]:
        Ug, Sg, _ = np.linalg.svd(G, full_matrices=False)
        Y = D + Ug @ (((1.0 + Sg ** 2) ** -0.5 - 1.0)[:, None] * (Ug.T @ D))
    else:
        Y = D
    tstar = _inflation_factor(np.linalg.eigvalsh(Y.T @ Y / n), n)
    infl = snr(tstar, D, n) if np.isfinite(tstar) else float("nan")
    # cross-fit: filter from the other folds, its variance from the held-out fold; pooled over folds as
    # mean(f^T b) / sqrt(mean variance), because a per-fold ratio with a few held-out samples is biased upwards
    # (E[1/sqrt(X)] > 1/sqrt(E[X]); QA of D-057). Needs at least min_heldout samples per fold.
    idx = np.array_split(np.arange(m), folds)
    num, den = [], []
    for k in range(folds):
        te, tr = idx[k], np.concatenate([idx[j] for j in range(folds) if j != k])
        if len(te) < min_heldout or len(tr) < 2:
            continue
        Dtr = proj((R[:, tr] - R[:, tr].mean(axis=1, keepdims=True)) * w[:, None])
        Dte = proj((R[:, te] - R[:, te].mean(axis=1, keepdims=True)) * w[:, None])
        Htr = np.column_stack([G, Dtr / np.sqrt(len(tr) - 1)])
        f = solve(Htr, b)
        num.append(float(f @ b))
        den.append(f @ f + float(np.sum((G.T @ f) ** 2)) + float(np.sum((Dte.T @ f) ** 2)) / (len(te) - 1))
    cf = float(np.mean(num) / np.sqrt(np.mean(den))) if num else float("nan")
    return {"snr_plugin": plug, "snr_inflated": infl, "t_star": float(tstar), "snr_crossfit": cf}


def los_projection_kurtosis(signal, variance, R: np.ndarray) -> float:
    """Excess kurtosis of the line-of-sight image changes projected on the whitened signal direction: 0 for Gaussian
    clutter. Large values mean the Gaussian treatment of the line of sight is a rough approximation (QA of WP2)."""
    w = 1.0 / np.sqrt(np.asarray(variance, dtype=np.float64).ravel())
    b = np.asarray(signal, dtype=np.float64).ravel() * w
    nb = np.linalg.norm(b)
    if nb == 0:
        return float("nan")
    t = ((R - R.mean(axis=1, keepdims=True)) * w[:, None]).T @ (b / nb)
    sd = t.std()
    return float(np.mean(((t - t.mean()) / sd) ** 4) - 3.0) if sd > 0 else float("nan")


def image_information(sim, label: str, seed, nuisance=DEFAULT_NUISANCE, rcond: float = 1e-8,
                      step_check: bool = False, prior_variance=None, los_samples: int = 0) -> dict:
    """Oracle and marginalised S/N of one image. `sim` must have noise switched off. With `prior_variance` (one entry
    per nuisance parameter, e.g. from nuisance_prior_from_settings) the prior-aware S/N is added (same Jacobian)."""
    from lenser.oracle import SUBSTRUCTURE_CLASSES, noise_variance

    if sim.s.noise:
        raise ValueError("image_information needs a simulator with noise switched off")
    if label not in SUBSTRUCTURE_CLASSES:
        raise ValueError(f"label must be one of {SUBSTRUCTURE_CLASSES}")
    parts = sim.draw(label, seed)
    sl, sk, sz = parts.smooth_lens()
    smooth = sim.render(sl, sk, parts.src_list, parts.src_kw, parts.exp_time, sz)
    full = sim.render(parts.lens_list, parts.lens_kw, parts.src_list, parts.src_kw, parts.exp_time,
                      parts.lens_redshifts)
    var = noise_variance(smooth, parts.exp_time, sim.s.background_rms, sim.s.double_poisson)
    J, names = smooth_jacobian(sim, parts, nuisance)
    proj = project_out(full - smooth, var, J, rcond=rcond)
    out = {**proj.to_dict(), "parameters": names}
    if prior_variance is not None:
        # snr_prior: line of sight (if any) KNOWN, like the oracle; snr_prior_los: line of sight UNKNOWN (D-056)
        pri = prior_aware_snr(full - smooth, var, J, prior_variance, rcond=rcond)
        out.update({k: pri[k] for k in ("snr_prior", "fraction_absorbed_prior", "n_known", "n_flat")})
        if los_samples and parts.n_line_of_sight:
            R = line_of_sight_renders(sim, parts, seed, los_samples)
            nested = sorted({m for m in (los_samples // 4, los_samples // 2, los_samples) if m >= 2})
            by_m = {m: _los_prior(full - smooth, var, J, prior_variance, R, m, rcond) for m in nested}
            out["snr_prior_los"] = by_m[los_samples]
            out["snr_prior_los_nested"] = {str(m): v for m, v in by_m.items()}
            out["los_samples"] = int(los_samples)
            out["los_projection_kurtosis"] = los_projection_kurtosis(full - smooth, var, R)
            # D-057: inflated (headline) and cross-fit (conservative) estimates, at M and at M/2 for convergence
            for mm, tag in ((los_samples, ""), (los_samples // 2, f"_m{los_samples // 2}")):
                if mm >= 4:
                    e = los_estimates(full - smooth, var, J, prior_variance, R, mm, rcond=rcond)
                    out[f"snr_prior_los_infl{tag}"] = e["snr_inflated"]
                    out[f"los_t_star{tag}"] = e["t_star"]
                    out[f"snr_prior_los_cf{tag}"] = e["snr_crossfit"]
        out["prior_nonlinearity_max"] = prior_linearity(sim, parts, nuisance, prior_variance, var, J)["max"]
    if step_check:  # finite-difference convergence: halve the steps and compare
        J2, _ = smooth_jacobian(sim, parts, nuisance, step_scale=0.5)
        rel = np.linalg.norm(J2 - J, axis=0) / np.maximum(np.linalg.norm(J, axis=0), 1e-300)
        out["jacobian_step_change_max"] = float(rel.max())
        out["snr_marginalised_half_step"] = project_out(full - smooth, var, J2, rcond=rcond).snr_marginalised
    return out


def refit_snr(sim, label: str, seed, nuisance=DEFAULT_NUISANCE, max_nfev: int = 60) -> dict:
    """Non-linear check of the linearised projection.

    Interpretation (audit P3 M3): the fit starts at the TRUE nuisance values and finds a local optimum, without
    parameter bounds. A global search could absorb more of the signal, so snr_refit is an UPPER bound on the fully
    marginalised S/N within this smooth model family (and the family itself is limited: a more flexible source would
    absorb more, see D-037). The number of evaluations and the largest parameter shift are recorded.

    Fits the smooth model (macro lens + source, the nuisance parameters free, starting at their true values)
    to the noise-free image WITH substructure by weighted least squares (scipy.optimize.least_squares,
    trust-region reflective). The remaining sqrt(chi^2) is the part of the signal no smooth model in this
    family can imitate: the non-linear marginalised S/N. Parameters are rescaled by their finite-difference
    steps so that all are of order one for the optimiser.
    """
    from scipy.optimize import least_squares

    from lenser.oracle import SUBSTRUCTURE_CLASSES, noise_variance

    if sim.s.noise:
        raise ValueError("refit_snr needs a simulator with noise switched off")
    if label not in SUBSTRUCTURE_CLASSES:
        raise ValueError(f"label must be one of {SUBSTRUCTURE_CLASSES}")
    parts = sim.draw(label, seed)
    lens_list, base_lens, zs = parts.smooth_lens()     # macro lens + any line-of-sight haloes (held fixed)
    src_list = parts.src_list
    base_src = [dict(k) for k in parts.src_kw]
    smooth = sim.render(lens_list, base_lens, src_list, base_src, parts.exp_time, zs)
    full = sim.render(parts.lens_list, parts.lens_kw, src_list, base_src, parts.exp_time, parts.lens_redshifts)
    w = 1.0 / np.sqrt(noise_variance(smooth, parts.exp_time, sim.s.background_rms, sim.s.double_poisson))
    x0 = np.array([(base_lens if b == "lens" else base_src)[i][n] for b, i, n, _, _ in nuisance], dtype=np.float64)
    scale = np.array([_param_step(v, st, k) for v, (_, _, _, st, k) in zip(x0, nuisance)]) * 1e3

    def residual(z):
        lens_kw, src_kw = [dict(k) for k in base_lens], [dict(k) for k in base_src]
        for (b, i, n, _, _), val in zip(nuisance, x0 + z * scale):
            (lens_kw if b == "lens" else src_kw)[i][n] = float(val)
        return ((full - sim.render(lens_list, lens_kw, src_list, src_kw, parts.exp_time, zs)) * w).ravel()

    r0 = residual(np.zeros_like(x0))
    fit = least_squares(residual, np.zeros_like(x0), method="trf", max_nfev=max_nfev, x_scale=1.0)
    return {"snr_oracle": float(np.sqrt(r0 @ r0)), "snr_refit": float(np.sqrt(fit.fun @ fit.fun)),
            "nfev": int(fit.nfev), "status": int(fit.status),
            "parameter_shift_in_steps": float(np.max(np.abs(fit.x)) * 1e3)}


# ---------------------------------------------------------------- batch helpers (importable by worker processes)

_BATCH: dict = {}


def batch_init(settings_dict: dict, base_seed: int, split_id: int, nuisance, rcond: float, refit_max_nfev: int,
               prior_aware: bool = False, los_samples: int = 0) -> None:
    """Per-worker set-up: a noise-free simulator for `settings_dict` and the run parameters. With `prior_aware`, the
    nuisance population variances are read once from the settings (nuisance_prior_from_settings); with
    `los_samples` > 0 the prior-aware limit also treats the line of sight as unknown (line_of_sight_columns)."""
    from lenser.oracle import clean_simulator
    from lenser.sim.deeplense_like import SimSettings

    _BATCH.update(sim=clean_simulator(SimSettings.from_dict(settings_dict)), base_seed=int(base_seed),
                  split_id=int(split_id), nuisance=tuple(tuple(n) for n in nuisance), rcond=float(rcond),
                  refit_max_nfev=int(refit_max_nfev))
    _BATCH["prior"] = nuisance_prior_from_settings(_BATCH["sim"], _BATCH["nuisance"]) if prior_aware else None
    _BATCH["los_samples"] = int(los_samples)


def batch_one(args: tuple[str, int]) -> dict:
    """Oracle, linearised and refit S/N for image `index` of class `label` of the configured split."""
    from lenser.sim.deeplense_like import CLASSES, image_seed

    label, index = args
    b = _BATCH
    seed = image_seed(b["base_seed"], b["split_id"], CLASSES.index(label), int(index))
    lin = image_information(b["sim"], label, seed, nuisance=b["nuisance"], rcond=b["rcond"],
                            prior_variance=b.get("prior"), los_samples=b.get("los_samples", 0))
    ref = refit_snr(b["sim"], label, seed, nuisance=b["nuisance"], max_nfev=b["refit_max_nfev"])
    return {"snr_oracle": lin["snr_oracle"], "snr_linear": lin["snr_marginalised"],
            "fraction_absorbed_linear": lin["fraction_absorbed"], "condition_number": lin["condition_number"],
            "effective_rank": lin["effective_rank"], "snr_refit": ref["snr_refit"], "refit_status": ref["status"],
            "refit_nfev": ref["nfev"], "refit_shift_steps": ref["parameter_shift_in_steps"],
            **({"snr_prior": lin["snr_prior"], "prior_nonlinearity_max": lin["prior_nonlinearity_max"]}
               if "snr_prior" in lin else {}),
            **({"snr_prior_los": lin["snr_prior_los"], "los_projection_kurtosis": lin["los_projection_kurtosis"],
                **{f"snr_prior_los_m{m}": v for m, v in lin["snr_prior_los_nested"].items()},
                **{k: v for k, v in lin.items() if k.startswith(("snr_prior_los_infl", "snr_prior_los_cf",
                                                                  "los_t_star"))}}
               if "snr_prior_los" in lin else {})}
