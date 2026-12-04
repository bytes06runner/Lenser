"""Real-galaxy sources from the GalSim COSMOS sample (U6; licence and DOI in results/p3b/source_licences_v1.json).

The COSMOS F814W<23.5 training sample (Zenodo 10.5281/zenodo.3242143, CC-BY-4.0) holds HST ACS postage stamps
(0.03 arcsec pixels) and, for every galaxy, a single-Sersic fit (`real_galaxy_catalog_23.5_fits.fits`,
field SERSICFIT; see the sample's readme). This module:

- selects galaxies by configurable cuts (magnitude, fitted half-light radius, Sersic index range, valid fit);
- assigns every galaxy to a POOL by a hash of its COSMOS identifier (buckets 0-9), so train, validation and
  test sources are disjoint by construction (rule 4; P2 finding H4: DeepLense Model IV shared galaxies);
- prepares a stamp: subtract the catalogued background mean, zero pixels below `denoise_nsigma` x the
  catalogued noise sigma (removes most HST sky noise, which lensing magnification would otherwise turn into fake
  structure), keep only the connected patch containing the central galaxy (stamps can include neighbours),
  crop to the galaxy, normalise to unit total flux;
- gives, for the same galaxy, its smooth "twin": a Sersic with the half-light radius and ellipticity MEASURED on the
  prepared stamp and the catalogue's Sersic index, rendered on the same grid and cut at the same level as the real
  stamp (D-044 M2, D-046 N3), so a source-complexity rung compares a real galaxy with its own smooth version and
  the two differ in internal structure only.

Sizes are kept in arcsec as observed (no redshift rescaling): a stated simplification.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

COSMOS_PIXEL = 0.03  # arcsec, every stamp of the sample (readme)
CATALOG = "real_galaxy_catalog_23.5.fits"
FITS_CATALOG = "real_galaxy_catalog_23.5_fits.fits"


def pool_bucket(ident: int | str, n_buckets: int = 10) -> int:
    """Deterministic bucket 0..n_buckets-1 from a galaxy identifier (SHA-256 of its decimal string)."""
    h = hashlib.sha256(str(int(ident)).encode()).hexdigest()
    return int(h, 16) % n_buckets


@dataclass(frozen=True)
class Selection:
    mag_max: float = 22.5
    hlr_min_arcsec: float = 0.15       # circularised half-light radius of the Sersic fit
    hlr_max_arcsec: float = 0.6
    n_min: float = 0.5
    n_max: float = 6.0


def sersic_twin(sersicfit: np.ndarray) -> dict:
    """lenstronomy SERSIC_ELLIPSE shape parameters (no amplitude, centred) from a COSMOS SERSICFIT row.

    hlr = 0.03 * sqrt(q) * R_1/2 (readme); e1, e2 from axis ratio q and angle phi: e = (1-q)/(1+q).
    """
    _, r_half_pix, n, q, _, _, _, phi = (float(v) for v in sersicfit)
    q = min(max(q, 1e-3), 1.0)
    e = (1.0 - q) / (1.0 + q)
    return {"R_sersic": COSMOS_PIXEL * math.sqrt(q) * r_half_pix, "n_sersic": n,
            "e1": e * math.cos(2.0 * phi), "e2": e * math.sin(2.0 * phi)}


def central_component(img: np.ndarray) -> np.ndarray:
    """Keep only the connected patch of positive pixels that contains the stamp's centre region peak.

    COSMOS stamps can contain neighbouring galaxies; without this they would be lensed as part of the source.
    The target galaxy is the one at the stamp centre: the brightest pixel within the central quarter.
    """
    from scipy import ndimage

    labels, n = ndimage.label(img > 0)
    if n <= 1:
        return img
    h, w = img.shape
    cy0, cy1, cx0, cx1 = h // 4, h - h // 4, w // 4, w - w // 4
    centre = img[cy0:cy1, cx0:cx1]
    if centre.max() <= 0:
        return img
    py, px = np.unravel_index(np.argmax(centre), centre.shape)
    keep = labels == labels[cy0 + py, cx0 + px]
    return np.where(keep, img, 0.0)


def stamp_shape(img: np.ndarray, pixel: float) -> dict:
    """Size and shape of a prepared stamp, measured from its light (audit P3 M2).

    Flux-weighted second moments give the axis ratio q and position angle phi (radians, image x = column,
    y = row, the convention of the catalogue's SERSICFIT). The half-light radius is the flux-weighted median of
    the ELLIPTICAL radius sqrt(q x'^2 + y'^2 / q) (x', y' along the major and minor axes), which is how
    lenstronomy's SERSIC_ELLIPSE defines R_sersic. Returns R_sersic (arcsec), e1, e2 (lenstronomy convention).
    """
    img = np.asarray(img, dtype=np.float64)
    tot = img.sum()
    if tot <= 0:
        raise ValueError("stamp has no flux")
    yy, xx = np.indices(img.shape, dtype=np.float64)
    xc, yc = (img * xx).sum() / tot, (img * yy).sum() / tot
    dx, dy = xx - xc, yy - yc
    mxx, myy, mxy = (img * dx * dx).sum() / tot, (img * dy * dy).sum() / tot, (img * dx * dy).sum() / tot
    if mxx + myy <= 0:   # a single bright pixel: round, half-light radius ~ half a pixel
        return {"R_sersic": 0.5 * pixel, "e1": 0.0, "e2": 0.0, "q": 1.0, "phi": 0.0}
    chi_r, chi_i = (mxx - myy) / (mxx + myy), 2.0 * mxy / (mxx + myy)
    chi = min(math.hypot(chi_r, chi_i), 1.0 - 1e-9)
    q = math.sqrt((1.0 - chi) / (1.0 + chi))
    phi = 0.5 * math.atan2(chi_i, chi_r)
    xp = dx * math.cos(phi) + dy * math.sin(phi)
    yp = -dx * math.sin(phi) + dy * math.cos(phi)
    r = np.sqrt(q * xp ** 2 + yp ** 2 / q).ravel()
    order = np.argsort(r)
    cum = np.cumsum(img.ravel()[order]) / tot
    r_half = float(r[order][np.searchsorted(cum, 0.5)])
    e = (1.0 - q) / (1.0 + q)
    return {"R_sersic": pixel * r_half, "e1": e * math.cos(2.0 * phi), "e2": e * math.sin(2.0 * phi), "q": q, "phi": phi}


def prepare_stamp(stamp: np.ndarray, noise_mean: float, noise_variance: float, denoise_nsigma: float,
                  pad: int = 2, keep_central: bool = True, return_level: bool = False):
    """Background-subtract, threshold, keep the central galaxy only, crop to it (square, centred on its peak),
    normalise to sum 1."""
    img = np.asarray(stamp, dtype=np.float64) - float(noise_mean)
    sigma = math.sqrt(max(float(noise_variance), 0.0))
    if denoise_nsigma > 0 and sigma > 0:
        img = np.where(img > denoise_nsigma * sigma, img, 0.0)
    img = np.clip(img, 0.0, None)
    if keep_central:
        img = central_component(img)
    if img.sum() <= 0:
        raise ValueError("stamp has no flux above the threshold")
    ys, xs = np.nonzero(img)
    cy, cx = np.unravel_index(np.argmax(img), img.shape)
    half = max(cy - ys.min(), ys.max() - cy, cx - xs.min(), xs.max() - cx) + pad
    y0, y1, x0, x1 = cy - half, cy + half + 1, cx - half, cx + half + 1
    out = np.zeros((2 * half + 1, 2 * half + 1))
    sy0, sx0 = max(y0, 0), max(x0, 0)
    sy1, sx1 = min(y1, img.shape[0]), min(x1, img.shape[1])
    out[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = img[sy0:sy1, sx0:sx1]
    total = out.sum()
    if return_level:  # the cut level in the same (unit-total-flux) units as the returned stamp
        return out / total, (denoise_nsigma * sigma / total if denoise_nsigma > 0 and sigma > 0 else 0.0)
    return out / total


def truncated_twin_stamp(shape: tuple[int, int], pixel: float, twin: dict, level: float) -> np.ndarray:
    """The smooth twin as an image on the real stamp's grid, cut at the real stamp's level (re-check N3).

    A Sersic with the twin's parameters is rendered (centred) on a grid of the stamp's shape and pixel scale,
    normalised to unit total flux, pixels below `level` set to zero (the same rule that removed the sky noise
    from the real stamp), and renormalised. Real and twin then differ in internal structure only, not in
    truncation, and both are image (INTERPOL) sources.
    """
    import lenstronomy.Util.util as util
    from lenstronomy.LightModel.light_model import LightModel

    n = shape[0]
    x, y = util.make_grid(n, pixel)
    kw = {"amp": 1.0, "R_sersic": twin["R_sersic"], "n_sersic": twin["n_sersic"], "e1": twin["e1"],
          "e2": twin["e2"], "center_x": 0.0, "center_y": 0.0}
    img = np.asarray(LightModel(["SERSIC_ELLIPSE"]).surface_brightness(x, y, [kw]), dtype=np.float64).reshape(n, n)
    img = img / img.sum()
    # `level` is in units of the FINAL (after-cut, unit-total) stamp, as for the real galaxy. Find the scale a with
    # sum(a * img where a * img >= level) = 1 (fixed point; converges in a few steps because the kept flux changes
    # little), then cut and renormalise.
    a = 1.0
    for _ in range(50):
        kept = img[a * img >= level].sum()
        if kept <= 0:
            raise ValueError("twin has no flux above the cut level")
        a_new = 1.0 / kept
        if abs(a_new - a) < 1e-12 * a:
            break
        a = a_new
    out = np.where(a * img >= level, img, 0.0)
    return out / out.sum()


def matched_twin_stamp(real: np.ndarray, pixel: float, n_sersic: float, level: float, iters: int = 40,
                       n_step: float = 0.5, n_min: float = 0.5, return_params: bool = False):
    """Truncated smooth twin of a prepared stamp, matched in TRUNCATED half-light radius and ellipticity.

    Measuring a half-light radius on truncated light underestimates the profile's radius, so the Sersic radius is
    found by bisection such that the twin, after the same cut, has the real stamp's measured half-light radius
    (re-check N3). Ellipticity comes from the real stamp's light moments. The catalogue Sersic index is used when
    possible; if no radius can match (e.g. a poorly fitted, very concentrated n near the fit's upper limit), the
    index is lowered in steps of `n_step` until one can, and the index used is reported.
    """
    target = stamp_shape(real, pixel)

    def size(r: float, n: float) -> float:
        tw = {"R_sersic": r, "n_sersic": n, "e1": target["e1"], "e2": target["e2"]}
        try:
            return stamp_shape(truncated_twin_stamp(real.shape, pixel, tw, level), pixel)["R_sersic"]
        except ValueError:          # nothing left above the cut: counts as size zero
            return 0.0

    lo0, hi0 = 0.2 * target["R_sersic"], 5.0 * target["R_sersic"]
    n = float(n_sersic)
    while n >= n_min - 1e-9:
        if size(lo0, n) <= target["R_sersic"] <= size(hi0, n):
            lo, hi = lo0, hi0
            for _ in range(iters):
                mid = 0.5 * (lo + hi)
                if size(mid, n) < target["R_sersic"]:
                    lo = mid
                else:
                    hi = mid
            params = {"R_sersic": 0.5 * (lo + hi), "n_sersic": n, "e1": target["e1"], "e2": target["e2"],
                      "n_catalogue": float(n_sersic)}
            img = truncated_twin_stamp(real.shape, pixel, params, level)
            return (img, params) if return_params else img
        n -= n_step
    raise ValueError("no Sersic index between the catalogue value and n_min can match the stamp's size")


class CosmosPool:
    """Galaxies of one pool (a set of hash buckets) after selection, with lazily loaded, prepared stamps."""

    def __init__(self, root: str | Path, buckets: list[int], selection: Selection = Selection(),
                 denoise_nsigma: float = 2.0, n_buckets: int = 10):
        from astropy.io import fits

        self.root = Path(root)
        self.denoise_nsigma = float(denoise_nsigma)
        cat = fits.getdata(self.root / CATALOG, 1)
        fit = fits.getdata(self.root / FITS_CATALOG, 1)
        if len(cat) != len(fit) or not np.array_equal(np.asarray(cat["IDENT"]), np.asarray(fit["IDENT"])):
            raise ValueError("catalog and fits catalog are not aligned")
        keep = []
        names = [n.upper() for n in fit.columns.names]
        status = np.asarray(fit["FIT_STATUS"]) if "FIT_STATUS" in names else None
        for i in range(len(cat)):
            sf = np.asarray(fit["SERSICFIT"][i], dtype=np.float64)
            if not np.all(np.isfinite(sf)) or sf[1] <= 0 or not (0 < sf[3] <= 1):
                continue
            # readme: the LAST of the 5 FIT_STATUS numbers is SERSICFIT's; 0 or 5 means the fit failed (audit L11)
            if status is not None and int(np.ravel(status[i])[-1]) in (0, 5):
                continue
            twin = sersic_twin(sf)
            hlr = twin["R_sersic"]
            if (float(cat["MAG"][i]) <= selection.mag_max and selection.hlr_min_arcsec <= hlr <= selection.hlr_max_arcsec
                    and selection.n_min <= twin["n_sersic"] <= selection.n_max
                    and pool_bucket(cat["IDENT"][i], n_buckets) in set(buckets)):
                keep.append(i)
        self.index = np.asarray(keep, dtype=int)
        self.ident = np.asarray(cat["IDENT"])[self.index].astype(np.int64)
        self._cat, self._fit = cat, fit
        self._cache: dict[int, tuple[np.ndarray, float]] = {}
        self._twin_cache: dict[int, np.ndarray | None] = {}

    def __len__(self) -> int:
        return len(self.index)

    def stamp(self, k: int) -> np.ndarray:
        """Prepared stamp (unit total flux) of the k-th galaxy of the pool."""
        if k not in self._cache:
            from astropy.io import fits

            i = self.index[k]
            row = self._cat[i]
            data = fits.getdata(self.root / str(row["GAL_FILENAME"]).strip(), int(row["GAL_HDU"]))
            self._cache[k] = prepare_stamp(data, row["NOISE_MEAN"], row["NOISE_VARIANCE"], self.denoise_nsigma,
                                           return_level=True)
        return self._cache[k][0]

    def cut_level(self, k: int) -> float:
        """Noise cut applied to galaxy k's stamp, in unit-total-flux units."""
        self.stamp(k)
        return self._cache[k][1]

    def twin_stamp(self, k: int) -> np.ndarray:
        """Galaxy k's smooth twin as a truncated image on the same grid (what `cosmos_twin` sources use), with its
        Sersic radius chosen so that its TRUNCATED half-light radius equals the real stamp's. Raises ValueError if no
        twin can be matched (the simulator then draws another galaxy in BOTH source modes, keeping them paired)."""
        if k not in self._twin_cache:
            st = self.stamp(k)
            try:
                self._twin_cache[k] = matched_twin_stamp(st, self.pixel_scale(k), self.twin(k)["n_sersic"],
                                                         self.cut_level(k))
            except ValueError:
                self._twin_cache[k] = None
        if self._twin_cache[k] is None:
            raise ValueError(f"galaxy {k} has no matchable smooth twin")
        return self._twin_cache[k]

    def twin(self, k: int) -> dict:
        """The smooth twin of galaxy k: size and ellipticity MEASURED on the prepared stamp (so they match the
        real source by construction; audit P3 M2), Sersic index from the catalogue's single-Sersic fit."""
        shape = stamp_shape(self.stamp(k), self.pixel_scale(k))
        fit = sersic_twin(np.asarray(self._fit["SERSICFIT"][self.index[k]], dtype=np.float64))
        return {"R_sersic": shape["R_sersic"], "n_sersic": fit["n_sersic"], "e1": shape["e1"], "e2": shape["e2"]}

    def twin_from_fit(self, k: int) -> dict:
        """The catalogue's single-Sersic fit as given (fitted to the PSF-convolved, untrimmed galaxy)."""
        return sersic_twin(np.asarray(self._fit["SERSICFIT"][self.index[k]], dtype=np.float64))

    def pixel_scale(self, k: int) -> float:
        """Pixel scale of galaxy k's stamp, read from the catalogue (audit P3 L11)."""
        cols = self._cat.columns.names
        return float(self._cat["PIXEL_SCALE"][self.index[k]]) if "PIXEL_SCALE" in cols else COSMOS_PIXEL


def pack_stamps(pool: "CosmosPool", twins: bool = False, limit: int | None = None) -> dict:
    """Every usable galaxy of `pool` as arrays for the GPU painter (lenser.gpu_render.interpol_sb, D-159).

    Returns {"stamps": (N, P, P) float32 zero-padded at the bottom/right, "shape": (N, 2) true (rows, cols),
    "scale": (N,) arcsec per stamp pixel, "flux_per_amp": (N,) lenstronomy INTERPOL total flux at amp = 1,
    "ident": (N,) COSMOS IDENT}. Galaxies without a matchable smooth twin are skipped in BOTH modes, exactly as
    the simulator does, so the real and twin packs list the same galaxies in the same order."""
    keep, imgs = [], []
    for k in range(len(pool) if limit is None else min(limit, len(pool))):
        try:
            tw = pool.twin_stamp(k)
        except ValueError:
            continue
        keep.append(k)
        imgs.append(np.asarray(tw if twins else pool.stamp(k), dtype=np.float64))
    if not imgs:
        raise ValueError("no usable galaxy in the pool")
    P = max(max(i.shape) for i in imgs)
    stamps = np.zeros((len(imgs), P, P), dtype=np.float32)
    for j, im in enumerate(imgs):
        stamps[j, :im.shape[0], :im.shape[1]] = im
    scale = np.array([pool.pixel_scale(k) for k in keep], dtype=np.float64)
    return {"stamps": stamps, "shape": np.array([im.shape for im in imgs], dtype=np.int64), "scale": scale,
            "flux_per_amp": np.array([float(im.sum()) for im in imgs]) * scale ** 2,
            "ident": pool.ident[np.asarray(keep, dtype=int)].astype(np.int64)}
