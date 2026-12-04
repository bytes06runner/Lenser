"""Ray maps: where each image pixel looks in the source plane (stage-3 data engine, D-159).

Gravitational lensing maps every image-plane position theta to a source-plane position beta(theta) (the lens
equation; with line-of-sight haloes it is the multi-plane version). For a given lens, the noise-free image of ANY
source is that source's surface brightness evaluated at beta(theta), times the pixel area, then blurred by the PSF.
So the expensive part of a realistic image (pyHalo subhaloes and line-of-sight haloes: 1-7 s per image on one CPU
core, results/p4/ladder_cost_v1.json) depends only on the lens, not on the source, the PSF or the noise.

This module computes beta(theta) once per lens on the simulator's own pixel grid. A ray map can then be "painted"
with many sources, PSFs and noise draws (lenser.gpu_render does this on the GPU). At the simulator's
supersampling factor of 1 (every preset so far) the painted image equals the simulator's own rendering exactly,
because the simulator evaluates the source at the same ray-shot pixel centres (tested in tests/test_raymap.py).

`smooth=True` gives the ray map of the same lens WITHOUT the class's substructure (macro lens plus any
line-of-sight haloes, Parts.smooth_lens): the "counterfactual" partner used to pair images that differ only in
substructure.
"""

from __future__ import annotations

import numpy as np


def pixel_grid(sim) -> tuple[np.ndarray, np.ndarray]:
    """(x, y) sky coordinates in arcsec of every pixel centre of `sim`'s image, as 2-D arrays (lenstronomy order)."""
    x, y = sim._data.pixel_coordinates
    return np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)


def ray_map(sim, parts, smooth: bool = False) -> np.ndarray:
    """beta(theta) for the lens in `parts` on `sim`'s pixel grid: array (2, H, W) = (beta_x, beta_y) in arcsec."""
    if sim.s.supersampling != 1:
        raise NotImplementedError("ray maps are defined on the pixel centres (supersampling 1 only)")
    if smooth:
        lens_list, lens_kw, z = parts.smooth_lens()
    else:
        lens_list, lens_kw, z = parts.lens_list, parts.lens_kw, parts.lens_redshifts
    x, y = pixel_grid(sim)
    lm = sim._lens_model(lens_list, z)
    bx, by = lm.ray_shooting(x.ravel(), y.ravel(), lens_kw)
    return np.stack([np.asarray(bx).reshape(x.shape), np.asarray(by).reshape(x.shape)]).astype(np.float64)


def paint_cpu(sim, beta: np.ndarray, src_list: list, src_kw: list) -> np.ndarray:
    """Reference painter (lenstronomy light profiles, no PSF, no noise): flux per pixel per unit exposure time."""
    from lenstronomy.LightModel.light_model import LightModel

    sb = LightModel(src_list).surface_brightness(beta[0].ravel(), beta[1].ravel(), src_kw)
    return np.asarray(sb, dtype=np.float64).reshape(beta.shape[1:]) * sim.s.pix_scale ** 2
