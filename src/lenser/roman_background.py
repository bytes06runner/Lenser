"""Compare one calibrated Roman L2 sky patch with an aligned simulation in memory."""

from dataclasses import dataclass
from numbers import Real

import numpy as np


@dataclass(frozen=True)
class BackgroundPatch:
    """A single band on the detector grid. True in sky_mask selects usable blank sky."""

    data: np.ndarray
    sky_mask: np.ndarray
    unit: str
    pixel_scale_arcsec: float
    band: str


def _plane(values, name, shape, kinds):
    if np.ma.isMaskedArray(values):
        raise ValueError(f"{name} requires an explicit sky_mask instead of a masked array")
    a = np.asarray(values)
    if a.shape != shape or a.dtype.kind not in kinds:
        raise ValueError(f"invalid {name} shape or dtype")
    return a


def _validate(patch, shape):
    for label in (patch.unit, patch.band):
        if not isinstance(label, str) or not label.strip():
            raise ValueError("unit and band must be nonempty strings")
    scale = patch.pixel_scale_arcsec
    if isinstance(scale, bool) or not isinstance(scale, Real) or not 0 < scale < np.inf:
        raise ValueError("pixel scale must be finite and positive")
    data = _plane(patch.data, "data", shape, "iuf")
    mask = _plane(patch.sky_mask, "boolean sky_mask", shape, "b")
    return data.astype(np.float64, copy=False), mask


def _sigma(values):
    mad = np.median(np.abs(values - np.median(values)))
    sigma = float(mad / 0.6744897501960817)  # Standard normal 75th percentile.
    if not np.isfinite(sigma) or sigma <= 0:
        raise ValueError("zero or nonfinite MAD noise scale")
    return sigma


def _covariance(a, b):
    return float(np.mean((a - a.mean()) * (b - b.mean())))


def compare_l2_background(observation: BackgroundPatch, simulation: BackgroundPatch, *,
                          dq: np.ndarray, uncertainty: np.ndarray,
                          min_pixels: int = 64, min_pairs: int = 32) -> dict:
    """Compare matched patches without resampling, unit conversion or noise weighting.

    The caller supplies L2 data and its per-pixel 1-sigma uncertainty in the same
    units. Both sky masks must select each retained pixel and its DQ must be zero.
    Invalid retained values are errors. Covariances use the two endpoint means
    and divisor N for each non-wrapping (dy, dx) lag, in squared input units.
    """
    for n in (min_pixels, min_pairs):
        if isinstance(n, bool) or not isinstance(n, (int, np.integer)) or n < 2:
            raise ValueError("minimum counts must be integers >= 2")
    shape = np.shape(observation.data)
    if len(shape) != 2:
        raise ValueError("expected 2D patches")
    obs, obs_mask = _validate(observation, shape)
    sim, sim_mask = _validate(simulation, shape)
    for field in ("unit", "pixel_scale_arcsec", "band"):
        if getattr(observation, field) != getattr(simulation, field):
            raise ValueError(f"mismatched {field}")

    dq = _plane(dq, "DQ", shape, "iu")
    if np.any(dq < 0):
        raise ValueError("DQ flags must be nonnegative")
    keep = obs_mask & sim_mask & (dq == 0)
    err = _plane(uncertainty, "uncertainty", shape, "iuf")[keep]
    if err.size < min_pixels:
        raise ValueError("insufficient matched sky pixels")
    if not np.all(np.isfinite(err) & (err > 0)):
        raise ValueError("retained uncertainty must be finite and positive")
    x, y = obs[keep], sim[keep]
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("nonfinite retained sky data")

    obs_sigma, sim_sigma = _sigma(x), _sigma(y)
    ratio = sim_sigma / obs_sigma
    if not np.isfinite(ratio):
        raise ValueError("nonfinite noise ratio")
    lags = []
    for dy, dx, left, right in (
        (0, 1, np.s_[:, :-1], np.s_[:, 1:]),
        (1, 0, np.s_[:-1, :], np.s_[1:, :]),
        (1, 1, np.s_[:-1, :-1], np.s_[1:, 1:]),
        (1, -1, np.s_[:-1, 1:], np.s_[1:, :-1]),
    ):
        pairs = keep[left] & keep[right]
        count = int(pairs.sum())
        if count < min_pairs:
            raise ValueError(f"insufficient matched pairs at lag {(dy, dx)}")
        obs_cov = _covariance(obs[left][pairs], obs[right][pairs])
        sim_cov = _covariance(sim[left][pairs], sim[right][pairs])
        if not np.isfinite([obs_cov, sim_cov]).all():
            raise ValueError("nonfinite lag covariance")
        lags.append(dict(dy=dy, dx=dx, n_pairs=count, observation=obs_cov, simulation=sim_cov))

    return dict(n_pixels=x.size, observation_sigma=obs_sigma, simulation_sigma=sim_sigma,
                simulation_over_observation=ratio, lag_covariances=lags)
