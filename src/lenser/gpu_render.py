"""Batched GPU painter for stored ray maps (stage-3 data engine, D-159).

Given ray maps beta(theta) (lenser.sim.raymap), this renders a batch of images on the GPU, each with its own
source, PSF, exposure time and noise level, reproducing the CPU simulator's formulas:

- Sersic sources: lenstronomy SERSIC_ELLIPSE (b_n = 1.9992 n - 0.3271, radius sqrt(q x^2 + y^2 / q), smoothing
  floor 1e-4 arcsec), summed over components (main body plus optional clumps).
- Real-galaxy sources: lenstronomy INTERPOL (bilinear interpolation of a stamp in surface-brightness units, zero
  outside a one-pixel zero border, rotation phi_G, pixel scale `scale`). Stamps of different sizes are stored
  zero-padded in one tensor; each keeps its own centre, so the padding changes nothing.
- Gaussian PSF: what the simulator's ImageModel does for a GAUSSIAN PSF (lenstronomy MultiGaussianConvolution =
  scipy.ndimage.gaussian_filter with mode "nearest" and truncate = the PSF truncation): pixel-centred Gaussian
  samples out to radius int(truncation sigma_pix + 0.5), normalised, edges extended by repeating the border pixels.
- Noise: the simulator's own recipe (lenser.sim.deeplense_like.DeepLenseLikeSimulator.simulate): Gaussian photon
  noise with variance |flux| / t, Gaussian background, counts = t (flux + photon + background), and optionally the
  DeepLenseSim "double Poisson" step. The random numbers differ from numpy's; the distribution is the same.

Equality with lenstronomy is tested in tests/test_gpu_render.py (float64, CPU).
"""

from __future__ import annotations

import math

import torch
import torch.nn.functional as F

SERSIC_SMOOTHING = 1e-4   # lenstronomy SersicUtil default


def _q_phi(e1: torch.Tensor, e2: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    phi = 0.5 * torch.atan2(e2, e1)
    c = torch.sqrt(e1 ** 2 + e2 ** 2).clamp(max=0.9999)
    return (1 - c) / (1 + c), phi


def sersic_sb(bx: torch.Tensor, by: torch.Tensor, amp, R_sersic, n_sersic, e1, e2, center_x, center_y) -> torch.Tensor:
    """Surface brightness of elliptical Sersic profiles at (bx, by): maps (B, H, W), parameters (B,)."""
    v = lambda t: torch.as_tensor(t, dtype=bx.dtype, device=bx.device).reshape(-1, 1, 1)  # noqa: E731
    amp, R, n, e1, e2, cx, cy = map(v, (amp, R_sersic, n_sersic, e1, e2, center_x, center_y))
    q, phi = _q_phi(e1, e2)
    x, y = bx - cx, by - cy
    xr = torch.cos(phi) * x + torch.sin(phi) * y
    yr = -torch.sin(phi) * x + torch.cos(phi) * y
    r = torch.sqrt(q * xr ** 2 + yr ** 2 / q).clamp_min(SERSIC_SMOOTHING)
    bn = 1.9992 * n - 0.3271
    return amp * torch.exp(-bn * ((r / R) ** (1.0 / n) - 1.0))


def interpol_sb(bx: torch.Tensor, by: torch.Tensor, stamps: torch.Tensor, stamp_shape: torch.Tensor, index,
                scale, center_x, center_y, phi_G, amp) -> torch.Tensor:
    """lenstronomy INTERPOL for a batch. `stamps` (N, P, P) zero-padded at the bottom/right, `stamp_shape` (N, 2)
    the true (rows, cols) of each stamp, `index` (B,) which stamp each image uses; other parameters (B,)."""
    v = lambda t: torch.as_tensor(t, dtype=bx.dtype, device=bx.device).reshape(-1, 1, 1)  # noqa: E731
    scale, cx, cy, phi, amp = map(v, (scale, center_x, center_y, phi_G, amp))
    index = torch.as_tensor(index, device=bx.device, dtype=torch.long)
    x_, y_ = (bx - cx) / scale, (by - cy) / scale
    # lenstronomy util.rotate(x, y, phi): x' = cos x + sin y, y' = -sin x + cos y
    xs = torch.cos(phi) * x_ + torch.sin(phi) * y_
    ys = -torch.sin(phi) * x_ + torch.cos(phi) * y_
    rows = stamp_shape[index, 0].to(bx.dtype).reshape(-1, 1, 1)
    cols = stamp_shape[index, 1].to(bx.dtype).reshape(-1, 1, 1)
    P = stamps.shape[-1]
    # lenstronomy evaluates interp(y, x) on a grid centred on the stamp: column index = xs + (cols - 1) / 2,
    # row index = ys + (rows - 1) / 2; grid_sample wants (column, row) normalised to [-1, 1] over the padded stamp.
    gx = (xs + (cols - 1) / 2) / ((P - 1) / 2) - 1
    gy = (ys + (rows - 1) / 2) / ((P - 1) / 2) - 1
    # outside the true stamp, lenstronomy's bilinear interpolation falls to zero over one pixel: the zero padding
    # reproduces this on the bottom/right; points beyond the top/left edge fall outside [-1, 1] the same way.
    img = stamps[index].to(bx.dtype).unsqueeze(1)
    out = F.grid_sample(img, torch.stack([gx, gy], -1), mode="bilinear", padding_mode="zeros", align_corners=True)
    return amp * out[:, 0]


def gaussian_kernels(fwhm, pixel_size: float, truncation: float = 3.0, dtype=torch.float32, device=None) -> torch.Tensor:
    """Gaussian PSF kernels for a batch of FWHMs (arcsec), as scipy.ndimage.gaussian_filter builds them (radius
    int(truncation sigma / pixel + 0.5) pixels, normalised; the 2-D kernel is the product of the normalised 1-D
    ones), zero-padded to the largest: (B, K, K)."""
    if isinstance(fwhm, torch.Tensor):
        fwhm = fwhm.detach().double().reshape(-1).tolist()
    fwhm = [float(f) for f in fwhm]          # never via a float32 tensor: keep the full precision
    sig = [f / (2 * math.sqrt(2 * math.log(2))) for f in fwhm]
    radii = [int(truncation * s / pixel_size + 0.5) for s in sig]
    R = max(radii)
    c = torch.arange(-R, R + 1, dtype=dtype, device=device) * pixel_size
    yy, xx = torch.meshgrid(c, c, indexing="ij")
    ks = []
    for s, r in zip(sig, radii):
        k = torch.exp(-(xx ** 2 + yy ** 2) / (2 * s * s))
        mask = (xx.abs() <= r * pixel_size * (1 + 1e-9)) & (yy.abs() <= r * pixel_size * (1 + 1e-9))
        k = k * mask
        ks.append(k / k.sum())
    return torch.stack(ks)


FFT_MIN_KERNEL = 17      # kernels at least this wide are applied by FFT (same result; cost independent of K)


def convolve(img: torch.Tensor, kernels: torch.Tensor, method: str = "auto") -> torch.Tensor:
    """'Same'-size convolution of each image (B, H, W) with its own kernel (B, K, K), edges extended by repeating
    the border pixels (scipy mode "nearest", as the simulator). method "auto" uses the FFT for wide kernels
    (FFT_MIN_KERNEL), "direct" or "fft" force one; both give the same result up to rounding (tested)."""
    B, H, W = img.shape
    K = kernels.shape[-1]
    if method == "fft" or (method == "auto" and K >= FFT_MIN_KERNEL):
        return convolve_fft(img, kernels)
    p = K // 2
    x = F.pad(img.unsqueeze(0), (p, p, p, p), mode="replicate") if p else img.unsqueeze(0)
    w = kernels.flip(-2, -1).unsqueeze(1).to(img.dtype)
    return F.conv2d(x, w, groups=B)[0]


def convolve_fft(img: torch.Tensor, kernels: torch.Tensor) -> torch.Tensor:
    """convolve() by FFT: pad by repeating border pixels, take the full linear convolution (FFT size large enough
    that nothing wraps around), keep the part a direct 'valid' convolution of the padded image would give."""
    B, H, W = img.shape
    K = kernels.shape[-1]
    p = K // 2
    x = F.pad(img.unsqueeze(0), (p, p, p, p), mode="replicate")[0] if p else img
    sh, sw = x.shape[-2] + K - 1, x.shape[-1] + K - 1
    y = torch.fft.irfft2(torch.fft.rfft2(x, s=(sh, sw)) * torch.fft.rfft2(kernels.to(x.dtype), s=(sh, sw)), s=(sh, sw))
    return y[:, K - 1:K - 1 + H, K - 1:K - 1 + W]


def add_noise(flux: torch.Tensor, exp_time, background_rms, double_poisson: bool,
              generator: torch.Generator | None = None) -> torch.Tensor:
    """Counts with the simulator's noise recipe; flux (B, H, W) per unit time, exp_time and background_rms (B,)."""
    v = lambda t: torch.as_tensor(t, dtype=flux.dtype, device=flux.device).reshape(-1, 1, 1)  # noqa: E731
    t, bkg = v(exp_time), v(background_rms)
    photon = torch.randn(flux.shape, generator=generator, dtype=flux.dtype, device=flux.device) * torch.sqrt(flux.abs() / t)
    background = torch.randn(flux.shape, generator=generator, dtype=flux.dtype, device=flux.device) * bkg
    counts = t * (flux + photon + background)
    if double_poisson:
        counts = torch.poisson(counts.clamp_min(0.0), generator=generator)
    return counts


# ----------------------------------------------------------------------------- other pixel grids (instruments)

def _centres(n: int, scale: float) -> "np.ndarray":
    import numpy as np

    return (np.arange(n) - (n - 1) / 2.0) * scale


def instrument_num_pix(base_num_pix: int, base_scale: float, inst_scale: float) -> int:
    """Instrument pixels (same parity as the base grid) whose whole area lies inside the base field of view."""
    n = int((base_num_pix * base_scale) / inst_scale + 1e-9)
    if n % 2 != base_num_pix % 2:
        n -= 1
    if n < 2:
        raise ValueError("instrument pixels larger than the field of view")
    return n


def area_matrix(base_num_pix: int, base_scale: float, inst_num_pix: int, inst_scale: float):
    """1-D overlap weights A (inst x base): A[i, j] = share of base pixel j that falls inside instrument pixel i.
    Counts on the instrument grid are A @ counts @ A.T (pixel integration of a piecewise-constant image; total
    flux inside the instrument field is kept exactly). Both grids are centred on the same sky position."""
    import numpy as np

    b0 = _centres(base_num_pix, base_scale) - base_scale / 2
    i0 = _centres(inst_num_pix, inst_scale) - inst_scale / 2
    lo = np.maximum(i0[:, None], b0[None, :])
    hi = np.minimum(i0[:, None] + inst_scale, b0[None, :] + base_scale)
    return np.clip(hi - lo, 0.0, None) / base_scale


def bilinear_matrix(src_num_pix: int, src_scale: float, dst_num_pix: int, dst_scale: float, tol: float = 1e-6):
    """1-D linear-interpolation weights R (dst x src) reproducing lenser.sim.resample.resample_to_grid (order 1,
    fill 0 outside the source pixel centres, same edge snapping). Images resample as R @ img @ R.T, times the
    pixel-area ratio (dst/src)^2 to keep counts per area."""
    import numpy as np

    idx = _centres(dst_num_pix, dst_scale) / src_scale + (src_num_pix - 1) / 2.0
    idx = np.where((idx < 0) & (idx > -tol), 0.0, idx)
    idx = np.where((idx > src_num_pix - 1) & (idx < src_num_pix - 1 + tol), float(src_num_pix - 1), idx)
    R = np.zeros((dst_num_pix, src_num_pix))
    for r, x in enumerate(idx):
        if x < 0 or x > src_num_pix - 1:
            continue
        j = min(int(np.floor(x)), src_num_pix - 2)
        f = x - j
        R[r, j] += 1 - f
        R[r, j + 1] += f
    return R


def separable(img: torch.Tensor, rows: torch.Tensor, cols: torch.Tensor | None = None) -> torch.Tensor:
    """rows @ img @ cols.T for a batch (B, H, W); cols defaults to rows."""
    cols = rows if cols is None else cols
    return rows.to(img.dtype) @ img @ cols.to(img.dtype).T
