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
- gives, for the same galaxy, its smooth Sersic "twin" (lenstronomy SERSIC_ELLIPSE parameters from SERSICFIT), so
  a source-complexity rung can compare a real galaxy with its own smooth version.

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
                  pad: int = 2, keep_central: bool = True) -> np.ndarray:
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
    return out / out.sum()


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
        self._cache: dict[int, np.ndarray] = {}

    def __len__(self) -> int:
        return len(self.index)

    def stamp(self, k: int) -> np.ndarray:
        """Prepared stamp (unit total flux) of the k-th galaxy of the pool."""
        if k not in self._cache:
            from astropy.io import fits

            i = self.index[k]
            row = self._cat[i]
            data = fits.getdata(self.root / str(row["GAL_FILENAME"]).strip(), int(row["GAL_HDU"]))
            self._cache[k] = prepare_stamp(data, row["NOISE_MEAN"], row["NOISE_VARIANCE"], self.denoise_nsigma)
        return self._cache[k]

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
