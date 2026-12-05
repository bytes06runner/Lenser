"""Stage-3 training stream: fresh sources and observing conditions painted through bank lenses on the GPU (D-159).

Every batch pairs bank lenses (lenser.sim.bank: class, ray map) with paint-side draws made here:

- source family, independent of the class: a real COSMOS galaxy (packed pool, lenser.sim.sources.pack_stamps),
  a clumpy source (an elliptical Sersic plus 1-5 compact Sersic clumps) or a smooth elliptical Sersic;
- total source flux, as a factor times the recipe source's flux;
- PSF: Gaussian or Moffat, FWHM drawn log-uniform;
- pixel grid: the base 0.05" grid or another instrument pixel scale, painted at that grid's own sub-pixels
  (supersampling 4, D-160), noise on the instrument pixels, then the ladder's bilinear resampling to the base grid;
- a sub-pixel shift of the lens and one of the 8 rotations/flips of the square (exact on a square grid);
- background noise level, exposure time, and the recipe's "double Poisson" step on or off.

A `clean_share` of each batch is drawn as the plain R0 recipe (recipe source, PSF, grid and noise) on bank lenses
that were themselves drawn with the plain recipe (bank `r0_lens`), so those images follow R0's distribution exactly.

Draws use numpy Generators seeded from (base_seed, epoch, batch): every batch is re-makeable (rule 7). The prior is a
mapping from a committed config; this module has no hidden defaults for it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import torch

from lenser import gpu_render as G

SOURCE_FAMILIES = ("real", "clumpy", "sersic")
PSF_FAMILIES = ("gaussian", "moffat")
MAX_CLUMPS = 5
PM_WINDOW = 0.25         # arcsec: point masses are exact within this half-width (D-161)
PIXEL_QUANTUM = 0.005    # instrument pixel scales are drawn on this grid (arcsec) so a batch has few distinct grids


def sersic_total_flux(amp, R, n):
    """lenstronomy SERSIC_ELLIPSE total flux (product-average radius convention)."""
    from scipy.special import gamma

    amp, R, n = (np.asarray(v, dtype=np.float64) for v in (amp, R, n))
    bn = 1.9992 * n - 0.3271
    return amp * R ** 2 * 2 * np.pi * n * np.exp(bn) / bn ** (2 * n) * gamma(2 * n)


def _logu(rng, lo, hi, n):
    return np.exp(rng.uniform(math.log(lo), math.log(hi), n))


@dataclass(frozen=True)
class Recipe:
    """The R0 recipe's paint-side values (from SimSettings)."""

    source_amp: float
    source_r_sersic: float
    source_n_sersic: float
    source_e1: float
    source_e2: float
    source_offset_max: float
    psf_fwhm: float
    psf_truncation: float
    pix_scale: float
    background_rms: float
    log10_exp_time_range: tuple[float, float]
    double_poisson: bool

    @classmethod
    def from_settings(cls, s) -> "Recipe":
        return cls(s.source_amp, s.source_r_sersic, s.source_n_sersic, s.source_e1, s.source_e2,
                   s.source_offset_max, float(s.psf_fwhm), s.psf_truncation, s.pix_scale, s.background_rms,
                   tuple(s.log10_exp_time_range), bool(s.double_poisson))

    @property
    def flux(self) -> float:
        return float(sersic_total_flux(self.source_amp, self.source_r_sersic, self.source_n_sersic))


def draw_paint(rng: np.random.Generator, clean: np.ndarray, prior: dict, recipe: Recipe, n_pool: int) -> dict:
    """Paint-side draws for one batch. `clean` (B,) bool marks images that use the plain recipe. Returns arrays."""
    B = len(clean)
    shares = np.array([prior["source_shares"][f] for f in SOURCE_FAMILIES], dtype=float)
    fam = rng.choice(len(SOURCE_FAMILIES), size=B, p=shares / shares.sum())
    flux = recipe.flux * _logu(rng, *prior["flux_factor_log_uniform"], B)
    R = _logu(rng, *prior["sersic_r_log_uniform"], B)
    n = rng.uniform(*prior["sersic_n_uniform"], B)
    e = rng.uniform(0.0, prior["sersic_e_max"], B)
    ang = rng.uniform(0.0, np.pi, B)
    e1, e2 = e * np.cos(2 * ang), e * np.sin(2 * ang)
    off = rng.uniform(-recipe.source_offset_max, recipe.source_offset_max, (B, 2))
    galaxy = rng.integers(0, max(n_pool, 1), B)
    rot = rng.uniform(0.0, 2 * np.pi, B)
    k = rng.integers(prior["clumps_count"][0], prior["clumps_count"][1] + 1, B)
    c_share = rng.uniform(*prior["clumps_flux_share"], B)
    c_R = _logu(rng, *prior["clumps_r_log_uniform"], (B, MAX_CLUMPS))
    c_pos = rng.normal(0.0, 1.0, (B, MAX_CLUMPS, 2)) * (R * rng.uniform(*prior["clumps_spread"], B))[:, None, None]
    c_w = rng.uniform(0.5, 1.5, (B, MAX_CLUMPS)) * (np.arange(MAX_CLUMPS)[None, :] < k[:, None])
    psf_shares = np.array([prior["psf_shares"][f] for f in PSF_FAMILIES], dtype=float)
    psf_fam = rng.choice(len(PSF_FAMILIES), size=B, p=psf_shares / psf_shares.sum())
    fwhm = _logu(rng, *prior["psf_fwhm_log_uniform"], B)
    beta_m = rng.uniform(*prior["moffat_beta_uniform"], B)
    keep_pix = rng.random(B) < prior["pixel_scale"]["keep_probability"]
    pix = rng.uniform(*prior["pixel_scale"]["uniform"], B)
    pix = np.where(keep_pix, recipe.pix_scale, np.round(pix / PIXEL_QUANTUM) * PIXEL_QUANTUM)
    bkg = _logu(rng, *prior["background_rms_log_uniform"], B)
    t = 10 ** rng.uniform(*prior["log10_exp_time_uniform"], B)
    dpois = rng.random(B) < prior["double_poisson_probability"]
    t_r0 = 10 ** rng.uniform(*recipe.log10_exp_time_range, B)
    shift = rng.uniform(-0.5, 0.5, (B, 2)) * recipe.pix_scale
    k4 = rng.integers(0, 8, B)

    # the plain recipe for clean images (drawn above in full, so the stream does not depend on `clean`)
    fam = np.where(clean, 2, fam)
    flux = np.where(clean, recipe.flux, flux)
    R = np.where(clean, recipe.source_r_sersic, R)
    n = np.where(clean, recipe.source_n_sersic, n)
    e1 = np.where(clean, recipe.source_e1, e1)
    e2 = np.where(clean, recipe.source_e2, e2)
    psf_fam = np.where(clean, 0, psf_fam)
    fwhm = np.where(clean, recipe.psf_fwhm, fwhm)
    pix = np.where(clean, recipe.pix_scale, pix)
    bkg = np.where(clean, recipe.background_rms, bkg)
    t = np.where(clean, t_r0, t)
    dpois = np.where(clean, recipe.double_poisson, dpois)
    shift = np.where(clean[:, None], 0.0, shift)
    k4 = np.where(clean, 0, k4)     # clean images keep the recipe's orientation (R0 is not rotated)
    c_w = np.where(fam[:, None] == 1, c_w, 0.0)
    return {"clean": clean.astype(bool), "family": fam, "flux": flux, "R": R, "n": n, "e1": e1, "e2": e2,
            "offset": off, "galaxy": galaxy, "rotation": rot, "clump_share": np.where(fam == 1, c_share, 0.0),
            "clump_R": c_R, "clump_pos": c_pos, "clump_w": c_w, "psf_family": psf_fam, "psf_fwhm": fwhm,
            "moffat_beta": beta_m, "pixel_scale": pix, "background_rms": bkg, "exp_time": t,
            "double_poisson": dpois.astype(bool), "shift": shift, "d4": k4}


def moffat_kernels(fwhm, beta, pixel_size: float, truncation_fwhm: float = 3.0, dtype=torch.float32,
                   device=None) -> torch.Tensor:
    """Moffat PSF kernels (1 + r^2 / alpha^2)^(-beta), alpha = FWHM / (2 sqrt(2^(1/beta) - 1)), sampled at pixel
    centres out to truncation_fwhm x FWHM, normalised; zero-padded to the largest: (B, K, K)."""
    fwhm = [float(f) for f in np.asarray(fwhm, dtype=np.float64).ravel()]
    beta = [float(b) for b in np.asarray(beta, dtype=np.float64).ravel()]
    radii = [max(int(truncation_fwhm * f / pixel_size + 0.5), 1) for f in fwhm]
    R = max(radii)
    c = torch.arange(-R, R + 1, dtype=dtype, device=device) * pixel_size
    yy, xx = torch.meshgrid(c, c, indexing="ij")
    ks = []
    for f, b, r in zip(fwhm, beta, radii):
        alpha = f / (2 * math.sqrt(2 ** (1 / b) - 1))
        k = (1 + (xx ** 2 + yy ** 2) / alpha ** 2) ** (-b)
        k = k * ((xx.abs() <= r * pixel_size * (1 + 1e-9)) & (yy.abs() <= r * pixel_size * (1 + 1e-9)))
        ks.append(k / k.sum())
    return torch.stack(ks)


def _pad_to(k: torch.Tensor, K: int) -> torch.Tensor:
    p = (K - k.shape[-1]) // 2
    return torch.nn.functional.pad(k, (p, p, p, p)) if p else k


def subpixel_positions(n_pix: int, pix: float, ss: int, device=None, dtype=torch.float64):
    """Sky positions (x, y), each (n*ss, n*ss), of the ss x ss sub-pixel centres of an n x n grid of pixel size `pix`
    centred on the lens (lenstronomy orientation: x along columns, y along rows)."""
    k = (torch.arange(n_pix * ss, device=device, dtype=dtype) + 0.5) / ss - 0.5        # in pixel units
    c = (k - (n_pix - 1) / 2.0) * pix
    y, x = torch.meshgrid(c, c, indexing="ij")
    return x, y


def interp_deflection(beta: torch.Tensor, base_pix: float, x: torch.Tensor, y: torch.Tensor,
                      shift: torch.Tensor | None = None, analytic: dict | None = None) -> tuple[torch.Tensor, torch.Tensor]:
    """beta at sky positions (x, y) (each (H', W'), shared by the batch) from ray maps on the base grid (B, 2, N, N):
    the deflection alpha = theta - beta is interpolated bicubically (it is smooth on pixel scales, unlike beta's
    images) and beta = theta - alpha(theta - shift). `shift` (B, 2) moves the lens by a sub-pixel amount. Positions
    beyond the outermost base pixel centres use the edge value (only the outer half pixel is affected).

    `analytic` = {"macro": (B, 9), "pm": (B, K, 3)} (lenser.sim.bank.analytic_table): the main lens, shear and
    multipoles are then evaluated exactly at (x, y) (lenser.lens_alpha) and only the rest of the deflection (pyHalo
    subhaloes, line of sight, multi-plane coupling) is interpolated (D-161). Point masses are made exact within
    analytic["pm_window"] arcsec of each one (default PM_WINDOW; lens_alpha.point_mass_window_correction), which
    costs B x K x window instead of B x K x image; pm_window = 0 evaluates them exactly everywhere instead. Without
    `analytic`, the deflection near the singular lens centre and near point masses is interpolated across a kink.
    analytic["fg"] (B, 2, N, N), when given, is the foreground displacement theta - theta_L on the base grid
    (lenser.sim.bank fg maps): with line-of-sight haloes in front of the main lens, a ray reaches the main-lens plane
    at theta_L, not theta, and the exact components are evaluated there (D-161 amendment 2)."""
    B, _, N, _ = beta.shape
    gx0, gy0 = raymap_theta(N, base_pix, beta.device, beta.dtype)
    alpha = torch.stack([gx0 - beta[:, 0], gy0 - beta[:, 1]], 1)
    xx = x.unsqueeze(0).expand(B, -1, -1)
    yy = y.unsqueeze(0).expand(B, -1, -1)
    if shift is not None:
        xs, ys = xx - shift[:, 0, None, None], yy - shift[:, 1, None, None]
    else:
        xs, ys = xx, yy
    window = analytic is not None and analytic.get("pm_window", PM_WINDOW) > 0
    fg = None if analytic is None else analytic.get("fg")
    if fg is not None:
        fg = fg.to(beta.dtype)
    if analytic is not None:
        from lenser import lens_alpha as LA

        gx, gy = gx0.unsqueeze(0).expand(B, -1, -1), gy0.unsqueeze(0).expand(B, -1, -1)
        if fg is not None:
            gx, gy = gx - fg[:, 0], gy - fg[:, 1]
        ex, ey = _exact(LA, gx, gy, analytic, point_masses=not window)
        alpha = alpha - torch.stack([ex, ey], 1)
    half = base_pix * (N - 1) / 2.0
    grid = torch.stack([xs / half, ys / half], -1).to(beta.dtype)
    a = torch.nn.functional.grid_sample(alpha, grid, mode="bicubic", padding_mode="border", align_corners=True)
    ax, ay = a[:, 0], a[:, 1]
    if analytic is not None:
        xl, yl = xs, ys
        if fg is not None:
            dfg = torch.nn.functional.grid_sample(fg, grid, mode="bicubic", padding_mode="border", align_corners=True)
            xl, yl = xs - dfg[:, 0], ys - dfg[:, 1]
        ex, ey = _exact(LA, xl, yl, analytic, point_masses=not window)
        ax, ay = ax + ex, ay + ey
        if window and analytic.get("pm") is not None and analytic["pm"].shape[1]:
            cx, cy = LA.point_mass_window_correction(x[0], y[:, 0], shift, analytic["pm"], base_pix, N,
                                                     radius=analytic.get("pm_window", PM_WINDOW), fg=fg)
            ax, ay = ax + cx, ay + cy
    return xx - ax, yy - ay


def _exact(LA, x, y, analytic: dict, point_masses: bool = True):
    ax, ay = LA.alpha_macro(x, y, analytic["macro"])
    if point_masses and analytic.get("pm") is not None and analytic["pm"].shape[1]:
        px, py = LA.alpha_point_masses(x, y, analytic["pm"])
        ax, ay = ax + px, ay + py
    return ax, ay


def raymap_theta(N: int, pix: float, device=None, dtype=torch.float64):
    c = (torch.arange(N, device=device, dtype=dtype) - (N - 1) / 2.0) * pix
    y, x = torch.meshgrid(c, c, indexing="ij")
    return x, y


def source_sb(bx: torch.Tensor, by: torch.Tensor, d: dict, idx: np.ndarray, pool: dict | None) -> torch.Tensor:
    """Surface brightness of the drawn sources of images `idx` at source-plane positions (len(idx), H', W')."""
    dev, dt = bx.device, bx.dtype
    T = lambda a: torch.as_tensor(np.asarray(a, dtype=np.float64), dtype=dt, device=dev)   # noqa: E731
    fam = d["family"][idx]
    cx, cy = d["offset"][idx, 0], d["offset"][idx, 1]
    sb = torch.zeros_like(bx)
    body = np.flatnonzero(fam != 0)
    if len(body):
        ii = idx[body]
        amp = d["flux"][ii] * (1.0 - d["clump_share"][ii]) / sersic_total_flux(1.0, d["R"][ii], d["n"][ii])
        sb[body] = G.sersic_sb(bx[body], by[body], T(amp), T(d["R"][ii]), T(d["n"][ii]), T(d["e1"][ii]),
                               T(d["e2"][ii]), T(cx[body]), T(cy[body]))
        for j in range(MAX_CLUMPS):
            on = body[d["clump_w"][ii, j] > 0]
            if not len(on):
                continue
            jj = idx[on]
            cflux = d["flux"][jj] * d["clump_share"][jj] * d["clump_w"][jj, j] / d["clump_w"][jj].sum(axis=1)
            camp = cflux / sersic_total_flux(1.0, d["clump_R"][jj, j], 1.0)
            z = np.zeros(len(jj))
            sb[on] = sb[on] + G.sersic_sb(bx[on], by[on], T(camp), T(d["clump_R"][jj, j]), T(z + 1.0), T(z), T(z),
                                          T(cx[on] + d["clump_pos"][jj, j, 0]), T(cy[on] + d["clump_pos"][jj, j, 1]))
    real = np.flatnonzero(fam == 0)
    if len(real):
        if pool is None:
            raise ValueError("real-galaxy sources drawn but no galaxy pool given")
        ii = idx[real]
        g = d["galaxy"][ii]
        gi = torch.as_tensor(g, device=dev)
        amp = d["flux"][ii] / pool["flux_per_amp"][gi].double().cpu().numpy()
        sb[real] = G.interpol_sb(bx[real], by[real], pool["stamps"], pool["shape"], gi, pool["scale"][gi].to(dt),
                                 T(cx[real]), T(cy[real]), T(d["rotation"][ii]), T(amp))
    return sb


def _psf(d: dict, ii: np.ndarray, pix: float, truncation: float, dt, dev) -> torch.Tensor:
    ks = []
    for i in ii:
        if d["psf_family"][i] == 0:
            ks.append(G.gaussian_kernels([d["psf_fwhm"][i]], pix, truncation, dtype=dt, device=dev)[0])
        else:
            ks.append(moffat_kernels([d["psf_fwhm"][i]], [d["moffat_beta"][i]], pix, dtype=dt, device=dev)[0])
    K = max(k.shape[-1] for k in ks)
    return torch.stack([_pad_to(k, K) for k in ks])


def paint(beta: torch.Tensor, d: dict, pool: dict | None, recipe: Recipe, base_num_pix: int,
          generator: torch.Generator | None = None, supersampling: int = 4, noise: bool = True,
          analytic: dict | None = None) -> torch.Tensor:
    """Counts on the base grid for a batch (D-160).

    - Clean images (d["clean"]): the exact recipe: the source at the stored ray maps (pixel centres, supersampling 1),
      the recipe's Gaussian blur on the base grid, recipe noise. These follow R0's distribution.
    - All others: each instrument pixel grid (pixel scale d["pixel_scale"], field covering the base pixel centres as
      the ladder's instrument rungs do) is painted at `supersampling` x `supersampling` sub-pixels from bicubically
      interpolated deflections, with the lens shifted by d["shift"]; sub-pixel fluxes are summed per pixel, blurred
      with the drawn PSF at that pixel scale, given noise on those pixels, then resampled to the base grid with the
      ladder's bilinear rule. Finally the D4 transform d["d4"] is applied.
    With noise=False the expected counts (exposure time x flux) are returned instead (used by tests).
    `analytic` ({"macro": (B, 9), "pm": (B, K, 3)} tensors for this batch and class) switches on exact deflections of
    the main lens and point masses at the sub-pixels (interp_deflection, D-161); training passes it always.
    """
    if not noise:
        generator = "expected"
    from lenser.sim.resample import fov_num_pix

    dev, dt = beta.device, beta.dtype
    B = beta.shape[0]
    out = torch.empty((B, base_num_pix, base_num_pix), device=dev, dtype=dt)
    clean = np.flatnonzero(d["clean"])
    if len(clean):
        ci = torch.as_tensor(clean, device=dev)
        sb = source_sb(beta[ci, 0], beta[ci, 1], d, clean, pool)
        f = G.convolve(sb * recipe.pix_scale ** 2, _psf(d, clean, recipe.pix_scale, recipe.psf_truncation, dt, dev))
        out[ci] = _noise(f, d, clean, generator)
    other = np.flatnonzero(~d["clean"])
    for p in np.unique(d["pixel_scale"][other]):
        ii = other[d["pixel_scale"][other] == p]
        ti = torch.as_tensor(ii, device=dev)
        n = fov_num_pix(base_num_pix, recipe.pix_scale, float(p))
        x, y = subpixel_positions(n, float(p), supersampling, dev, dt)
        shift = torch.as_tensor(d["shift"][ii], device=dev, dtype=dt)
        an = None if analytic is None else {k: (v[ti] if torch.is_tensor(v) else v) for k, v in analytic.items()}
        bx, by = interp_deflection(beta[ti], recipe.pix_scale, x, y, shift, an)
        sb = source_sb(bx, by, d, ii, pool) * (float(p) / supersampling) ** 2
        f = torch.nn.functional.avg_pool2d(sb.unsqueeze(1), supersampling)[:, 0] * supersampling ** 2
        f = G.convolve(f, _psf(d, ii, float(p), recipe.psf_truncation, dt, dev))
        counts = _noise(f, d, ii, generator)
        if n == base_num_pix and abs(p - recipe.pix_scale) < 1e-12:
            out[ti] = counts
        else:
            R = torch.as_tensor(G.bilinear_matrix(n, float(p), base_num_pix, recipe.pix_scale), device=dev)
            out[ti] = G.separable(counts, R) * (recipe.pix_scale / float(p)) ** 2
    return d4(out, d["d4"])


def d4(img: torch.Tensor, k: np.ndarray) -> torch.Tensor:
    """Apply one of the 8 rotations/flips of the square to each image: k in 0..7 (k % 4 quarter turns, k >= 4 then
    transposed). Exact on a square pixel grid."""
    out = img.clone()
    for j in range(8):
        sel = np.flatnonzero(np.asarray(k) == j)
        if not len(sel):
            continue
        t = torch.as_tensor(sel, device=img.device)
        v = torch.rot90(img[t], j % 4, dims=(-2, -1))
        out[t] = v.transpose(-2, -1) if j >= 4 else v
    return out


def _noise(f: torch.Tensor, d: dict, ii: np.ndarray, generator) -> torch.Tensor:
    if isinstance(generator, str):       # noise=False in paint: expected counts
        return f * torch.as_tensor(d["exp_time"][ii], dtype=f.dtype, device=f.device).reshape(-1, 1, 1)
    t, bkg, dp = d["exp_time"][ii], d["background_rms"][ii], d["double_poisson"][ii]
    out = torch.empty_like(f)
    for flag in (False, True):
        sel = np.flatnonzero(dp == flag)
        if len(sel):
            out[sel] = G.add_noise(f[sel], t[sel], bkg[sel], double_poisson=flag, generator=_child(generator))
    return out


def _child(generator):
    """A fresh generator seeded from one draw of `generator`. Poisson sampling uses a rate-dependent number of
    random numbers on some devices, so drawing noise from the parent directly would leave it in a state that depends
    on the image. Triplets (D-160) restore the parent's state before each class and need every later noise draw to
    match across the three classes, whose rates differ; with a child per draw the parent always advances by exactly
    one number."""
    if generator is None:
        return None
    seed = int(torch.randint(0, 2 ** 62, (1,), generator=generator, device=generator.device).item())
    return torch.Generator(device=generator.device).manual_seed(seed)


def condition_vector(d: dict, recipe: Recipe) -> np.ndarray:
    """Known observing conditions per image, as the network sees them (D-160): log PSF FWHM / base pixel,
    log instrument pixel / base pixel, log background noise per instrument pixel in counts, log exposure time, PSF
    family (0 Gaussian, 1 Moffat), log Moffat beta (0 for Gaussian)."""
    return np.stack([np.log(d["psf_fwhm"] / recipe.pix_scale), np.log(d["pixel_scale"] / recipe.pix_scale),
                     np.log(d["background_rms"] * d["exp_time"]), np.log(d["exp_time"]),
                     d["psf_family"].astype(float), np.where(d["psf_family"] == 1, np.log(d["moffat_beta"]), 0.0)],
                    axis=1).astype(np.float32)
