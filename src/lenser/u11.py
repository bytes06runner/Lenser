"""U11: real lens images, prepared and analysed as fixed in amendment A3 (configs/u11_protocol_v1.yaml; D-100).

Exploratory and label-free. Nothing here sees a model: the image functions turn a real cutout into the classifiers'
input (150 x 150 pixels of 0.05 arcsec, no lens light, min-max scaled, as the F7 rungs), and the analysis functions
take predicted probabilities, logits or features that a later script computes with the frozen models.

Image side: `hst_from_zip`, `excluded`, `fit_sersic_light`, `to_model_input`.
Analysis side: `dihedral_views`, `symmetry_summary`, `energy`, `MahalanobisScorer`, `mutual_information`,
`cohen_kappa`, `auroc`.
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import numpy as np

FIELD_NUM_PIX, FIELD_SCALE = 150, 0.05      # R0's grid (arcsec per pixel)


# ------------------------------------------------------------------ real images -> model input


def hst_from_zip(path, member_suffix: str) -> tuple[np.ndarray, np.ndarray] | None:
    """(SCI, WHT) of the cutout member ending with `member_suffix`, read from the MAST zip in memory (never
    extracted). None if the zip has no such member. A target near the edge of HAP sky cells gets one cutout per
    overlapping sky cell plus a `hst_combined_skycells` cutout; the rule (D-104, fixed before any model was used):
    the combined cutout if present, else the only one, else the first in name order."""
    from astropy.io import fits

    with zipfile.ZipFile(path) as z:
        names = sorted(n for n in z.namelist() if n.endswith(member_suffix))
        if not names:
            return None
        combined = [n for n in names if Path(n).name.startswith("hst_combined_skycells")]
        name = combined[0] if combined else names[0]
        with fits.open(io.BytesIO(z.read(name)), memmap=False) as h:
            return np.asarray(h["SCI"].data, dtype=np.float64), np.asarray(h["WHT"].data, dtype=np.float64)


def euclid_from_zip(z: zipfile.ZipFile, id_str: str) -> dict | None:
    """VIS flux and RMS (300 x 300, 0.1 arcsec) of one Euclid Q1 lens from lens.zip (read in memory), and the published
    VIS lens-light model (150 x 150, the central part of the cutout) placed on the full grid (NaN outside its area).
    None if the lens folder is not in the archive."""
    from astropy.io import fits

    base = f"lens/{id_str}/"
    try:
        raw = z.read(f"{base}{id_str}.fits")
    except KeyError:
        return None
    with fits.open(io.BytesIO(raw), memmap=False) as h:
        vis = np.asarray(h["VIS_FLUX"].data, dtype=np.float64)
        rms = np.asarray(h["VIS_RMS"].data, dtype=np.float64)
    light = None
    try:
        with fits.open(io.BytesIO(z.read(f"{base}result/lens_light.fits")), memmap=False) as h:
            small = np.asarray(h["VIS"].data, dtype=np.float64)
        n, m = vis.shape[0], small.shape[0]
        if (n - m) % 2 or m > n:
            raise ValueError(f"{id_str}: lens-light model {small.shape} does not centre on {vis.shape}")
        light = np.full_like(vis, np.nan)
        a = (n - m) // 2
        light[a:a + m, a:a + m] = small
    except KeyError:
        pass
    return {"vis": vis, "rms": rms, "lens_light": light}


def excluded(img: np.ndarray, weight: np.ndarray | None, pix_scale: float, radius_arcsec: float = 3.0,
             weight_is_rms: bool = False) -> str | None:
    """A3's automatic exclusions: a reason string, or None if the image is kept. Inside `radius_arcsec` of the centre
    every pixel must be finite and have a usable weight (HST WHT > 0; Euclid RMS > 0 and finite)."""
    n = img.shape[0]
    c = (np.arange(n) - (n - 1) / 2.0) * pix_scale
    yy, xx = np.meshgrid(c, c, indexing="ij")
    inner = np.hypot(xx, yy) <= radius_arcsec
    if not np.all(np.isfinite(img[inner])):
        return "non-finite pixel within the central radius"
    if weight is not None:
        w = weight[inner]
        bad = (~np.isfinite(w)) | (w <= 0)
        if np.any(bad):
            return ("non-positive RMS" if weight_is_rms else "zero weight") + " within the central radius"
    return None


def _sersic_model(shape: int, pix_scale: float, psf_fwhm: float):
    """A callable params -> image for one elliptical Sersic profile convolved with a Gaussian PSF (lenstronomy)."""
    from lenstronomy.Data.imaging_data import ImageData
    from lenstronomy.Data.psf import PSF
    from lenstronomy.ImSim.image_model import ImageModel
    from lenstronomy.LightModel.light_model import LightModel
    from lenstronomy.Util import simulation_util as sim_util

    kw = sim_util.data_configure_simple(shape, pix_scale, exposure_time=1.0, background_rms=1.0)
    model = ImageModel(ImageData(**kw), PSF(psf_type="GAUSSIAN", fwhm=psf_fwhm),
                       lens_light_model_class=LightModel(["SERSIC_ELLIPSE"]))

    def image(p):
        log_amp, r, n_s, e1, e2, cx, cy, const = p
        return model.image(kwargs_lens_light=[{"amp": float(np.exp(log_amp)), "R_sersic": r, "n_sersic": n_s,
                                               "e1": e1, "e2": e2, "center_x": cx, "center_y": cy}]) + const
    return image


def fit_sersic_light(sci: np.ndarray, wht: np.ndarray, pix_scale: float, theta_e: float,
                     psf_fwhm: float = 0.1) -> tuple[np.ndarray, dict]:
    """A3's HST lens-light model: least squares of one elliptical Sersic plus a constant, weights WHT, with the
    annulus 0.5-1.5 x theta_e masked (where the arcs are). Returns the fitted LIGHT image (without the constant, which
    belongs to the sky) and the fit summary."""
    from scipy.optimize import least_squares

    n = sci.shape[0]
    c = (np.arange(n) - (n - 1) / 2.0) * pix_scale
    yy, xx = np.meshgrid(c, c, indexing="ij")
    rr = np.hypot(xx, yy)
    use = np.isfinite(sci) & np.isfinite(wht) & (wht > 0) & ~((rr >= 0.5 * theta_e) & (rr <= 1.5 * theta_e))
    sw = np.sqrt(np.where(use, wht, 0.0))
    image = _sersic_model(n, pix_scale, psf_fwhm)
    peak = float(np.nanmax(np.where(rr <= 0.3, sci, -np.inf)))
    x0 = np.array([np.log(max(peak, 1e-6)), 1.0, 4.0, 0.0, 0.0, 0.0, 0.0, float(np.nanmedian(sci[use]))])
    lo = [np.log(1e-8), 0.05, 0.5, -0.5, -0.5, -0.3, -0.3, -np.inf]
    hi = [np.log(1e6), 10.0, 8.0, 0.5, 0.5, 0.3, 0.3, np.inf]
    target = np.where(use, sci, 0.0)
    res = least_squares(lambda p: ((image(p) - target) * sw).ravel(), x0, bounds=(lo, hi), max_nfev=400)
    p = res.x
    light = image(np.r_[p[:7], 0.0])
    names = ["log_amp", "R_sersic", "n_sersic", "e1", "e2", "center_x", "center_y", "constant"]
    return light, {"params": dict(zip(names, map(float, p))), "status": int(res.status), "nfev": int(res.nfev),
                   "masked_annulus_arcsec": [0.5 * theta_e, 1.5 * theta_e], "n_pixels_used": int(use.sum())}


def central_crop(img: np.ndarray, n: int) -> np.ndarray:
    m = img.shape[0]
    if img.shape[0] != img.shape[1] or n > m or (m - n) % 2:
        raise ValueError(f"cannot centre-crop {img.shape} to {n} x {n}")
    a = (m - n) // 2
    return img[a:a + n, a:a + n]


def to_model_input(img: np.ndarray, pix_scale: float, n_field: int, normalise: str = "minmax") -> np.ndarray:
    """Crop to the R0 field (n_field source pixels, A3), resample to 150 x 150 pixels of 0.05 arcsec as the F7 rungs
    do, then scale to [0, 1]: "minmax" (primary) or "clip" (0.1 / 99.9 percentiles first; robustness variant)."""
    from lenser.data import minmax
    from lenser.sim.resample import resample_to_grid

    x = resample_to_grid(central_crop(np.asarray(img, dtype=np.float64), n_field), pix_scale, FIELD_NUM_PIX,
                         FIELD_SCALE)
    if normalise == "clip":
        lo, hi = np.percentile(x, [0.1, 99.9])
        x = np.clip(x, lo, hi)
    elif normalise != "minmax":
        raise ValueError(f"unknown normalisation {normalise!r}")
    return minmax(x)


# ------------------------------------------------------------------ label-free analyses


def dihedral_views(img: np.ndarray) -> np.ndarray:
    """The 8 views of A3: rotations by 0, 90, 180, 270 degrees, each with and without a left-right flip."""
    out = []
    for flip in (False, True):
        base = img[:, ::-1] if flip else img
        out += [np.rot90(base, k) for k in range(4)]
    return np.stack(out)


def symmetry_summary(view_probs: np.ndarray, threshold: float, labels: np.ndarray | None = None) -> dict:
    """view_probs: (n_images, n_views, n_classes). The true class is the same for every view, so per image at least
    (1 - modal share) of its views are wrong: the mean is a label-free LOWER bound on the error rate over views.
    'Confident inconsistency': the views do not all agree although every view's confidence >= threshold.
    With `labels` (sealed rungs) the true error rate over views is returned too, to show how tight the bound is."""
    p = np.asarray(view_probs, dtype=np.float64)
    if p.ndim != 3:
        raise ValueError("view_probs must be (n_images, n_views, n_classes)")
    pred, conf = p.argmax(axis=2), p.max(axis=2)
    counts = np.stack([(pred == k).sum(axis=1) for k in range(p.shape[2])], axis=1)
    modal_share = counts.max(axis=1) / p.shape[1]
    disagree = modal_share < 1.0
    out = {"n_images": int(len(p)), "error_lower_bound": float(np.mean(1.0 - modal_share)),
           "share_inconsistent": float(disagree.mean()),
           "share_confident_inconsistent": float(np.mean(disagree & np.all(conf >= threshold, axis=1)))}
    if labels is not None:
        out["true_error_over_views"] = float(np.mean(pred != np.asarray(labels)[:, None]))
    return out


def energy(logits: np.ndarray) -> np.ndarray:
    """Energy score -logsumexp(logits) (Liu et al. 2020): higher = more unfamiliar."""
    z = np.asarray(logits, dtype=np.float64)
    m = z.max(axis=1, keepdims=True)
    return -(m[:, 0] + np.log(np.exp(z - m).sum(axis=1)))


class MahalanobisScorer:
    """Class-conditional Gaussian on penultimate features with one shared covariance (Lee et al. 2018), fitted on R0
    validation features only. score = minimum squared Mahalanobis distance to a class mean: higher = more unfamiliar."""

    def __init__(self, features: np.ndarray, labels: np.ndarray, ridge: float = 1e-6):
        f = np.asarray(features, dtype=np.float64)
        y = np.asarray(labels).astype(int)
        self.classes = np.unique(y)
        self.means = np.stack([f[y == c].mean(axis=0) for c in self.classes])
        centred = f - self.means[np.searchsorted(self.classes, y)]
        cov = centred.T @ centred / len(f)
        cov += ridge * np.trace(cov) / cov.shape[0] * np.eye(cov.shape[0])
        self.precision = np.linalg.inv(cov)

    def score(self, features: np.ndarray) -> np.ndarray:
        f = np.asarray(features, dtype=np.float64)
        d = np.stack([np.einsum("ij,jk,ik->i", f - m, self.precision, f - m) for m in self.means], axis=1)
        return d.min(axis=1)


def mutual_information(member_probs: np.ndarray) -> np.ndarray:
    """Ensemble disagreement per image: entropy of the mean prediction minus the mean entropy of the members.
    member_probs: (n_members, n_images, n_classes)."""
    p = np.clip(np.asarray(member_probs, dtype=np.float64), 1e-12, 1.0)
    mean = p.mean(axis=0)
    return -(mean * np.log(mean)).sum(axis=1) + (p * np.log(p)).sum(axis=2).mean(axis=0)


def cohen_kappa(a: np.ndarray, b: np.ndarray, n_classes: int = 3) -> float | None:
    """Agreement between two sets of predicted classes beyond chance (1 = identical, 0 = no better than the agreement
    the two class shares give by chance). None when undefined (0/0: both give one and the same class to every image;
    D-111). With very unequal class shares kappa can be near 0 although raw agreement is high: report both."""
    a, b = np.asarray(a).astype(int), np.asarray(b).astype(int)
    po = float(np.mean(a == b))
    pe = float(sum(np.mean(a == k) * np.mean(b == k) for k in range(n_classes)))
    return None if pe == 1.0 else (po - pe) / (1.0 - pe)


def auroc(score_positive: np.ndarray, score_negative: np.ndarray) -> float:
    """AUROC of a score separating 'positive' (e.g. real images) from 'negative' (e.g. R0) images, ties one half."""
    from lenser.confirmatory import auc

    s = np.r_[np.asarray(score_positive, float), np.asarray(score_negative, float)]
    pos = np.r_[np.ones(len(score_positive), bool), np.zeros(len(score_negative), bool)]
    return auc(s, pos)


# ------------------------------------------------------------------ A3 summaries from saved model outputs


def softmax(z: np.ndarray) -> np.ndarray:
    z = np.asarray(z, dtype=np.float64)
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def bootstrap_mean(values: np.ndarray, n_boot: int = 2000, seed: int = 0) -> dict:
    """Mean of per-image values with a lens-level percentile bootstrap 95% interval (A3)."""
    v = np.asarray(values, dtype=np.float64)
    bad = int((~np.isfinite(v)).sum())
    v = v[np.isfinite(v)]
    if len(v) == 0:
        return {"mean": None, "lo": None, "hi": None, "n": 0, "n_non_finite": bad}
    rng = np.random.default_rng(seed)
    b = np.array([v[rng.integers(0, len(v), len(v))].mean() for _ in range(n_boot)])
    return {"mean": float(v.mean()), "lo": float(np.quantile(b, 0.025)), "hi": float(np.quantile(b, 0.975)),
            "n": int(len(v)), "n_non_finite": bad}


def unit_summary(member_view_logits: list[np.ndarray], threshold: float, n_boot: int = 2000, seed: int = 0,
                 labels: np.ndarray | None = None) -> dict:
    """A3's per-sample summary for one model unit. member_view_logits: one (8, n, 3) array per ensemble member.
    The ensemble's probabilities are the mean of the members' softmax, per view. `threshold` is the unit's frozen
    R0-validation threshold (coverage 0.8). Per-image quantities are bootstrapped over images."""
    P = np.stack([softmax(z) for z in member_view_logits])          # (members, 8, n, 3)
    ens = P.mean(axis=0)                                              # (8, n, 3)
    per_image = np.transpose(ens, (1, 0, 2))                          # (n, 8, 3)
    pred, conf = per_image.argmax(axis=2), per_image.max(axis=2)
    counts = np.stack([(pred == k).sum(axis=1) for k in range(3)], axis=1)
    modal = counts.max(axis=1) / 8.0
    p0 = ens[0]
    out = {"symmetry": symmetry_summary(per_image, threshold, labels),
           "error_lower_bound": bootstrap_mean(1.0 - modal, n_boot, seed),
           "confident_inconsistent": bootstrap_mean(((modal < 1) & np.all(conf >= threshold, axis=1)).astype(float),
                                                    n_boot, seed + 1),
           "abstain_share": bootstrap_mean((p0.max(axis=1) < threshold).astype(float), n_boot, seed + 2),
           "confident_substructure_share": bootstrap_mean(((p0.max(axis=1) >= threshold) & (p0.argmax(axis=1) > 0))
                                                          .astype(float), n_boot, seed + 3),
           "mutual_information": bootstrap_mean(mutual_information(P[:, 0]), n_boot, seed + 4),
           "predicted_class_shares": [float(np.mean(p0.argmax(axis=1) == k)) for k in range(3)],
           "n_images": int(p0.shape[0])}
    return out
