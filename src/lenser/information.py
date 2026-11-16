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
    if A.shape[1] == 0 or not np.any(A):
        return Projection(float(np.sqrt(oracle2)), float(np.sqrt(oracle2)), 0.0, 0, float("nan"))
    U, sv, _ = np.linalg.svd(A, full_matrices=False)
    keep = sv > rcond * sv[0]
    Uk = U[:, keep]
    resid = b - Uk @ (Uk.T @ b)
    marg2 = float(resid @ resid)
    frac = 0.0 if oracle2 == 0 else max(0.0, 1.0 - marg2 / oracle2)
    cond = float(sv[0] / sv[keep][-1])
    return Projection(float(np.sqrt(oracle2)), float(np.sqrt(marg2)), frac, int(keep.sum()), cond)


def _param_step(value: float, step: float, kind: str) -> float:
    if kind == "rel":
        return max(abs(value) * step, ABS_FLOOR)
    if kind == "abs":
        return step
    raise ValueError(f"unknown step kind {kind!r}")


def smooth_jacobian(sim, parts, nuisance=DEFAULT_NUISANCE, step_scale: float = 1.0) -> tuple[np.ndarray, list[str]]:
    """Central finite-difference Jacobian (counts per unit parameter) of the SMOOTH image (macro lens only:
    the first two lens components, SIE + shear, and the source) with respect to the nuisance parameters.

    `parts` comes from DeepLenseLikeSimulator.draw(); any substructure in it is ignored here.
    """
    n_macro = 2
    lens_list, src_list = parts.lens_list[:n_macro], parts.src_list
    for block, idx, name, _, _ in nuisance:
        target = parts.lens_kw if block == "lens" else parts.src_kw
        if idx >= len(target) or name not in target[idx]:
            raise ValueError(f"nuisance parameter {block}{idx}.{name} does not exist for this image's models "
                             f"({src_list if block == 'source' else lens_list}); choose a nuisance set that matches "
                             f"the source model (e.g. a real-galaxy INTERPOL source has no R_sersic)")
    base_lens = [dict(k) for k in parts.lens_kw[:n_macro]]
    base_src = [dict(k) for k in parts.src_kw]
    cols, names = [], []
    for block, idx, name, step, kind in nuisance:
        target = base_lens if block == "lens" else base_src
        h = _param_step(float(target[idx][name]), step * step_scale, kind)
        plus_l, plus_s = [dict(k) for k in base_lens], [dict(k) for k in base_src]
        minus_l, minus_s = [dict(k) for k in base_lens], [dict(k) for k in base_src]
        (plus_l if block == "lens" else plus_s)[idx][name] += h
        (minus_l if block == "lens" else minus_s)[idx][name] -= h
        up = sim.render(lens_list, plus_l, src_list, plus_s, parts.exp_time)
        down = sim.render(lens_list, minus_l, src_list, minus_s, parts.exp_time)
        cols.append(((up - down) / (2.0 * h)).ravel())
        names.append(f"{block}{idx}.{name}")
    return np.stack(cols, axis=1), names


def image_information(sim, label: str, seed, nuisance=DEFAULT_NUISANCE, rcond: float = 1e-8,
                      step_check: bool = False) -> dict:
    """Oracle and marginalised S/N of one image. `sim` must have noise switched off."""
    from lenser.oracle import SUBSTRUCTURE_CLASSES, noise_variance

    if sim.s.noise:
        raise ValueError("image_information needs a simulator with noise switched off")
    if label not in SUBSTRUCTURE_CLASSES:
        raise ValueError(f"label must be one of {SUBSTRUCTURE_CLASSES}")
    parts = sim.draw(label, seed)
    smooth = sim.render(parts.lens_list[:2], parts.lens_kw[:2], parts.src_list, parts.src_kw, parts.exp_time)
    full = sim.render(parts.lens_list, parts.lens_kw, parts.src_list, parts.src_kw, parts.exp_time,
                      parts.lens_redshifts)
    var = noise_variance(smooth, parts.exp_time, sim.s.background_rms, sim.s.double_poisson)
    J, names = smooth_jacobian(sim, parts, nuisance)
    proj = project_out(full - smooth, var, J, rcond=rcond)
    out = {**proj.to_dict(), "parameters": names}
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
    lens_list, src_list = parts.lens_list[:2], parts.src_list
    base_lens = [dict(k) for k in parts.lens_kw[:2]]
    base_src = [dict(k) for k in parts.src_kw]
    smooth = sim.render(lens_list, base_lens, src_list, base_src, parts.exp_time)
    full = sim.render(parts.lens_list, parts.lens_kw, src_list, base_src, parts.exp_time, parts.lens_redshifts)
    w = 1.0 / np.sqrt(noise_variance(smooth, parts.exp_time, sim.s.background_rms, sim.s.double_poisson))
    x0 = np.array([(base_lens if b == "lens" else base_src)[i][n] for b, i, n, _, _ in nuisance], dtype=np.float64)
    scale = np.array([_param_step(v, st, k) for v, (_, _, _, st, k) in zip(x0, nuisance)]) * 1e3

    def residual(z):
        lens_kw, src_kw = [dict(k) for k in base_lens], [dict(k) for k in base_src]
        for (b, i, n, _, _), val in zip(nuisance, x0 + z * scale):
            (lens_kw if b == "lens" else src_kw)[i][n] = float(val)
        return ((full - sim.render(lens_list, lens_kw, src_list, src_kw, parts.exp_time)) * w).ravel()

    r0 = residual(np.zeros_like(x0))
    fit = least_squares(residual, np.zeros_like(x0), method="trf", max_nfev=max_nfev, x_scale=1.0)
    return {"snr_oracle": float(np.sqrt(r0 @ r0)), "snr_refit": float(np.sqrt(fit.fun @ fit.fun)),
            "nfev": int(fit.nfev), "status": int(fit.status),
            "parameter_shift_in_steps": float(np.max(np.abs(fit.x)) * 1e3)}


# ---------------------------------------------------------------- batch helpers (importable by worker processes)

_BATCH: dict = {}


def batch_init(settings_dict: dict, base_seed: int, split_id: int, nuisance, rcond: float, refit_max_nfev: int) -> None:
    """Per-worker set-up: a noise-free simulator for `settings_dict` and the run parameters."""
    from lenser.oracle import clean_simulator
    from lenser.sim.deeplense_like import SimSettings

    _BATCH.update(sim=clean_simulator(SimSettings.from_dict(settings_dict)), base_seed=int(base_seed),
                  split_id=int(split_id), nuisance=tuple(tuple(n) for n in nuisance), rcond=float(rcond),
                  refit_max_nfev=int(refit_max_nfev))


def batch_one(args: tuple[str, int]) -> dict:
    """Oracle, linearised and refit S/N for image `index` of class `label` of the configured split."""
    from lenser.sim.deeplense_like import CLASSES, image_seed

    label, index = args
    b = _BATCH
    seed = image_seed(b["base_seed"], b["split_id"], CLASSES.index(label), int(index))
    lin = image_information(b["sim"], label, seed, nuisance=b["nuisance"], rcond=b["rcond"])
    ref = refit_snr(b["sim"], label, seed, nuisance=b["nuisance"], max_nfev=b["refit_max_nfev"])
    return {"snr_oracle": lin["snr_oracle"], "snr_linear": lin["snr_marginalised"],
            "fraction_absorbed_linear": lin["fraction_absorbed"], "condition_number": lin["condition_number"],
            "effective_rank": lin["effective_rank"], "snr_refit": ref["snr_refit"], "refit_status": ref["status"],
            "refit_nfev": ref["nfev"], "refit_shift_steps": ref["parameter_shift_in_steps"]}
