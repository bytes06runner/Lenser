"""Resample an image from one pixel grid to another (U5/F7: instrument images onto the R0 model input grid).

The trained models take R0 images (150 x 150 pixels of 0.05 arcsec). An instrument rung renders the same lens with
the instrument's pixel scale over (about) the same field of view, then this function maps it onto the R0 grid:

- both grids are centred on the same sky position (the lens centre, pixel-centre convention as in lenstronomy);
- values are treated as SURFACE BRIGHTNESS samples and interpolated (bilinear by default; `order` = spline order);
  multiplying by the pixel-area ratio converts to counts per output pixel, so the total flux in a region is kept;
- output pixels outside the input field of view get `fill` (0 by default).

This is what an analyst does to feed survey images to a model trained at another resolution; the interpolation
itself is part of the realism shift being tested, and is reported as such.
"""

from __future__ import annotations

import numpy as np


def fov_num_pix(target_num_pix: int, target_scale: float, source_scale: float) -> int:
    """Number of source pixels (same parity as the target) whose pixel CENTRES span all target pixel centres.

    Interpolation needs a source centre on both sides of every target centre:
    (n - 1) / 2 * source_scale >= (target_num_pix - 1) / 2 * target_scale (re-check N2: covering only the pixel
    EDGES left a one-pixel border of fill values for the HST preset).
    """
    if not (source_scale > 0 and target_scale > 0):
        raise ValueError("pixel scales must be positive")
    n = int(np.ceil((target_num_pix - 1) * target_scale / source_scale - 1e-9)) + 1
    if n % 2 != target_num_pix % 2:
        n += 1
    return n


def resample_to_grid(img: np.ndarray, source_scale: float, target_num_pix: int, target_scale: float,
                     order: int = 1, fill: float = 0.0, conserve_flux: bool = True) -> np.ndarray:
    from scipy import ndimage

    img = np.asarray(img, dtype=np.float64)
    if img.ndim != 2 or img.shape[0] != img.shape[1]:
        raise ValueError("expected a square 2-D image")
    n_in = img.shape[0]
    # sky coordinate (arcsec) of each output pixel centre, relative to the common centre
    c_out = (np.arange(target_num_pix) - (target_num_pix - 1) / 2.0) * target_scale
    # corresponding fractional input pixel index
    idx = c_out / source_scale + (n_in - 1) / 2.0
    # floating-point round-off can put an edge index a hair outside [0, n_in - 1]; snap those back (QA F12)
    tol = 1e-6
    idx = np.where((idx < 0) & (idx > -tol), 0.0, idx)
    idx = np.where((idx > n_in - 1) & (idx < n_in - 1 + tol), float(n_in - 1), idx)
    yy, xx = np.meshgrid(idx, idx, indexing="ij")
    out = ndimage.map_coordinates(img, [yy, xx], order=order, mode="constant", cval=np.nan)
    out = np.where(np.isnan(out), fill, out)
    if conserve_flux:
        out = out * (target_scale / source_scale) ** 2
    return out
