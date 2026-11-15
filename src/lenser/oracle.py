"""Oracle detectability of substructure in a simulated lensing image (decision D-034).

Question answered per image: if an observer knew the lens, the source and the exposure exactly, how
strongly would the substructure change the image compared with the noise? We render the SAME seed
twice with the noise switched off, once with the image's class (cdm or axion) and once as no_sub.
The lens, source and exposure are identical because each has its own random stream
(lenser.sim.deeplense_like.component_rng). Then

    oracle S/N = sqrt( sum over pixels of (mu_sub - mu_smooth)^2 / variance ),

where mu is the noise-free image in counts and `variance` is the simulator's noise variance for the
smooth image (see `noise_variance`). For Gaussian noise, S/N^2 is twice the expected log-likelihood
ratio between the two renderings, so S/N is "how many sigma" separate them.

It is an UPPER BOUND on what any classifier can use: a real observer does not know the lens and the
source and must separate the substructure from them. A low oracle S/N means the information is not
in the image; a high one does not mean the task is easy.
"""

from __future__ import annotations

import dataclasses

import numpy as np

SUBSTRUCTURE_CLASSES = ("cdm", "axion")


def noise_variance(mu_counts: np.ndarray, exp_time: float, background_rms: float, double_poisson: bool) -> np.ndarray:
    """Per-pixel variance (counts^2) of the simulator's noise around a noise-free image `mu_counts`.

    The simulator computes counts = T * (flux + photon + background) with
      photon     ~ Normal(0, |flux| / T)      -> variance T * |flux| = |mu|  in counts^2
      background ~ Normal(0, background_rms^2) -> variance (T * background_rms)^2
    and, if `double_poisson`, replaces counts by a Poisson draw with that mean, which adds a variance
    equal to the mean (law of total variance; the clipping of negative means at 0 is ignored).
    """
    mu = np.asarray(mu_counts, dtype=np.float64)
    var = np.abs(mu) + (exp_time * background_rms) ** 2
    if double_poisson:
        var = var + np.clip(mu, 0.0, None)
    return var


def oracle_snr(clean_sim, label: str, seed) -> dict:
    """Oracle S/N of one image. `clean_sim` must be a simulator built with noise=False."""
    if clean_sim.s.noise:
        raise ValueError("oracle_snr needs a simulator with noise switched off")
    if label not in SUBSTRUCTURE_CLASSES:
        raise ValueError(f"label must be one of {SUBSTRUCTURE_CLASSES}")
    mu0, p0 = clean_sim.simulate("no_sub", seed)
    mu1, p1 = clean_sim.simulate(label, seed)
    for k in ("exp_time", "theta_E", "source_x", "source_y"):
        if p0[k] != p1[k]:
            raise RuntimeError(f"paired renderings differ in {k}; the random streams are not independent")
    var = noise_variance(mu0, p0["exp_time"], clean_sim.s.background_rms, clean_sim.s.double_poisson)
    diff = mu1.astype(np.float64) - mu0.astype(np.float64)
    return {"snr": float(np.sqrt(np.sum(diff ** 2 / var))),
            "peak_pixel_sigma": float(np.max(np.abs(diff) / np.sqrt(var))),
            "exp_time": float(p0["exp_time"])}


def clean_simulator(settings):
    """A copy of the simulator for `settings` with the noise switched off."""
    from lenser.sim.deeplense_like import DeepLenseLikeSimulator

    return DeepLenseLikeSimulator(dataclasses.replace(settings, noise=False))


def quantiles(values, qs=(0.05, 0.25, 0.5, 0.75, 0.95)) -> dict:
    v = np.asarray(values, dtype=np.float64)
    return {f"q{int(round(q * 100)):02d}": float(np.quantile(v, q)) for q in qs}
