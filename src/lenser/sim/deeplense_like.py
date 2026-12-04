"""DeepLense-style lensing images with explicit seeds and switches (P2, decision D-024).

What this reproduces
--------------------
DeepLenseSim (github.com/mwt5345/DeepLenseSim @ a0c0191, MIT licence) Model I: a 150x150 image,
0.05 arcsec pixels, Gaussian PSF (FWHM 0.087"), one smooth Sersic source, a main lens (SIE + external
shear) and one of three substructure classes:

  no_sub : no substructure
  cdm    : point-mass subhalos with masses from a power law (DeepLenseSim's "old CDM")
  axion  : a "vortex": a straight line of point masses whose length is set by the axion mass

Every number DeepLenseSim hard-codes is a field of `SimSettings`, with DeepLenseSim's value as the
default. The differences between its code and its READMEs (docs/research/P2_findings.md section 2)
are switches, so they can be reproduced (for comparability) or removed (for the shift ladder):

  einstein_radius_convention  "deeplensesim" (luminosity distances, D_LS = D_S - D_L) or
                              "angular_diameter" (textbook)
  double_poisson              Model I Poisson-samples an already noisy image a second time
  sub_slope                   -0.9 in DeepLenseSim's code; -1.9 is the usual CDM slope
  n_sub_poisson               DeepLenseSim draws a Poisson count but then uses a fixed count
  *_sigma fields              DeepLenseSim fixes lens mass, ellipticity and shear; a sigma > 0
                              lets them vary (macro-model diversity, a candidate ladder rung)

What is different on purpose
----------------------------
- Randomness: every image has its own seed,
  SeedSequence(entropy=base_seed, spawn_key=(split_id, class_id, index)). Different split_ids can
  never share a random stream, so train/val/test are disjoint by construction (rule 4), and any image
  can be re-made exactly from its four numbers (rule 7). DeepLenseSim sets no seed at all.
  Inside one image, each ingredient (source, exposure, lens, substructure, knots, noise) draws from
  its own child stream (spawn_key + (component id,)). Turning one switch on or off therefore never
  changes the other ingredients: the same seed under two settings gives a *paired* image, identical
  except for the factor that was switched. This is what lets a shift-ladder rung isolate one factor.
- Noise: lenstronomy's add_poisson/add_background draw from numpy's *global* random state; here the
  same formulas (Gaussian approximation of photon noise, Gaussian background) use the image's own
  Generator.
- Package versions: DeepLenseSim pins lenstronomy 1.9.2; we use the version pinned in the `sim`
  extra. Pixel values can therefore differ slightly even with identical settings.

Units: angles in arcsec, masses in solar masses, images in counts (flux x exposure time).
"""

from __future__ import annotations

import contextlib
import dataclasses
import math
from dataclasses import dataclass, field
from typing import Any, Mapping

import numpy as np

CLASSES: tuple[str, ...] = ("no_sub", "cdm", "axion")
SUBSTRUCTURE_MODELS: tuple[str, ...] = ("deeplensesim_point_masses", "pyhalo_cdm")
SOURCE_MODELS: tuple[str, ...] = ("sersic", "cosmos", "cosmos_twin")
ARCSEC_PER_RAD = 180.0 / math.pi * 3600.0


# ----------------------------------------------------------------------------- settings

@dataclass(frozen=True)
class SimSettings:
    # image and instrument (DeepLenseSim lens.py simple_sim)
    num_pix: int = 150
    pix_scale: float = 0.05
    psf_fwhm: float | None = 0.087           # None = no blur
    psf_truncation: float = 3.0
    supersampling: int = 1
    # noise
    noise: bool = True
    background_rms: float = 0.01
    log10_exp_time_range: tuple[float, float] = (3.0, 3.5)
    double_poisson: bool = True              # DeepLenseSim Model I quirk
    # cosmology and distances
    H0: float = 70.0
    Om0: float = 0.3
    Ob0: float = 0.05
    z_lens: float = 0.5
    z_source: float = 1.0
    einstein_radius_convention: str = "deeplensesim"   # or "angular_diameter"
    # main lens (SIE + external shear)
    main_halo_mass: float = 1.0e12
    main_halo_log10_mass_sigma: float = 0.0  # 0 = fixed mass, as in DeepLenseSim
    lens_e1: float = 0.1
    lens_e2: float = 0.0
    lens_e_sigma: float = 0.0
    shear_gamma1: float = 0.05
    shear_gamma2: float = 0.0
    shear_sigma: float = 0.0
    # main-lens angular structure (stage 3, D-159): multipoles m = 3 and m = 4 added to the macro lens when either
    # sigma > 0; amplitudes a_m = theta_E * sigma * N(0, 1), orientations uniform. 0 = none (every earlier preset)
    multipole_a3_sigma: float = 0.0
    multipole_a4_sigma: float = 0.0
    # source (SERSIC_ELLIPSE, DeepLenseSim make_source_light)
    source_amp: float = 20.0
    source_r_sersic: float = 0.25
    source_n_sersic: float = 1.0
    source_e1: float = -0.1
    source_e2: float = 0.1
    source_offset_max: float = 0.35          # centre drawn uniformly in [-max, max]^2
    source_knots: int = 0                    # extra compact Sersic knots (toy "lumpy" source)
    source_knot_amp: float = 40.0
    source_knot_r_sersic: float = 0.03
    source_knot_spread: float = 0.15
    # real-galaxy sources (U6, lenser.sim.sources); "sersic" keeps the recipe
    source_model: str = "sersic"            # "sersic" | "cosmos" (real HST galaxy) | "cosmos_twin" (its truncated smooth twin)
    cosmos_root: str = "data/raw/cosmos_real_galaxy/COSMOS_23.5_training_sample"
    cosmos_buckets: tuple[float, ...] = (0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0)   # galaxy pool (hash buckets)
    cosmos_mag_max: float = 22.5
    cosmos_hlr_min: float = 0.15
    cosmos_hlr_max: float = 0.6
    cosmos_denoise_nsigma: float = 2.0
    # CDM subhalos (DeepLenseSim make_old_cdm / draw_old_cdm_sub_masses)
    n_sub: int = 25
    n_sub_poisson: bool = False              # DeepLenseSim computes a Poisson count but does not use it
    sub_m_min: float = 1.0e6
    sub_m_max: float = 1.0e10
    sub_slope: float = -0.9                  # code value; its docstring says -1.9
    sub_r_min: float = 0.25
    sub_r_max: float = 2.0
    # physically normalised CDM population (U4, docs/research/P3b_physical_populations.md)
    substructure_model: str = "deeplensesim_point_masses"   # or "pyhalo_cdm"
    pyhalo_sigma_sub: float = 0.025          # pyHalo's subhalo normalisation (its default)
    pyhalo_log_mlow: float = 7.0             # log10 lowest halo mass rendered
    pyhalo_log_mhigh: float = 10.0
    pyhalo_shmf_log_slope: float = -1.9      # subhalo mass function slope (CDM)
    pyhalo_los_normalization: float = 0.0    # line-of-sight haloes; 0 = subhaloes only
    pyhalo_cone_arcsec: float | None = None  # None = 1.2 x the image diagonal
    pyhalo_log_m_host: float | None = None   # None = SIS M200 implied by THIS image's Einstein radius (D-046)
    pyhalo_c_host: float | None = None       # None = pyHalo derives the host concentration from the host mass
    # axion vortex (DeepLenseSim make_vortex)
    vortex_mass: float = 3.0e10
    vortex_n: int = 100
    log10_axion_mass_range: tuple[float, float] = (-24.0, -22.0)

    def __post_init__(self) -> None:
        if self.einstein_radius_convention not in ("deeplensesim", "angular_diameter"):
            raise ValueError(f"unknown einstein_radius_convention {self.einstein_radius_convention!r}")
        if self.source_model not in SOURCE_MODELS:
            raise ValueError(f"unknown source_model {self.source_model!r}; choose from {SOURCE_MODELS}")
        if self.substructure_model not in SUBSTRUCTURE_MODELS:
            raise ValueError(f"unknown substructure_model {self.substructure_model!r}; choose from {SUBSTRUCTURE_MODELS}")
        if not self.pyhalo_los_normalization >= 0:
            raise ValueError("pyhalo_los_normalization must be >= 0")
        if self.sub_slope == -1.0:
            raise ValueError("sub_slope = -1 needs a logarithmic sampler; not supported")
        if self.num_pix <= 0 or self.pix_scale <= 0:
            raise ValueError("num_pix and pix_scale must be positive")
        lo, hi = self.log10_exp_time_range
        if lo > hi:
            raise ValueError("log10_exp_time_range must be (low, high)")

    @classmethod
    def from_dict(cls, d: Mapping[str, Any], base: "SimSettings | None" = None) -> "SimSettings":
        """Settings from a config mapping; unknown keys are an error (no silent typos)."""
        names = {f.name for f in dataclasses.fields(cls)}
        unknown = set(d) - names
        if unknown:
            raise ValueError(f"unknown simulation settings: {sorted(unknown)}")
        clean = {}
        for k, v in d.items():
            ftype = {f.name: f.type for f in dataclasses.fields(cls)}[k]
            if isinstance(v, list):
                v = tuple(float(x) for x in v)
            elif isinstance(v, str) and "float" in str(ftype):
                v = float(v)  # YAML 1.1 reads "1.0e12" as a string
            clean[k] = v
        return dataclasses.replace(base or cls(), **clean)

    def to_dict(self) -> dict[str, Any]:
        return {k: (list(v) if isinstance(v, tuple) else v) for k, v in dataclasses.asdict(self).items()}


PRESETS: dict[str, SimSettings] = {
    # DeepLenseSim Model I as coded at a0c0191 (quirks included)
    "deeplensesim_model_I": SimSettings(),
    # Same recipe with the code issues corrected: textbook Einstein radius, single noise draw,
    # Poisson subhalo count. Mass-function slope left at the code value (a separate switch).
    "model_I_corrected": SimSettings(einstein_radius_convention="angular_diameter",
                                     double_poisson=False, n_sub_poisson=True),
}


# ----------------------------------------------------------------------------- seeding and sampling

def image_seed(base_seed: int, split_id: int, class_id: int, index: int) -> np.random.SeedSequence:
    """The random stream of one image. Distinct (split_id, class_id, index) never share a stream."""
    for name, v in (("base_seed", base_seed), ("split_id", split_id), ("class_id", class_id), ("index", index)):
        if not isinstance(v, (int, np.integer)) or isinstance(v, bool) or v < 0:
            raise ValueError(f"{name} must be a non-negative int, got {v!r}")
    return np.random.SeedSequence(entropy=int(base_seed), spawn_key=(int(split_id), int(class_id), int(index)))


def sample_power_law(rng: np.random.Generator, n: int, m_min: float, m_max: float, slope: float) -> np.ndarray:
    """Inverse-CDF draw of n masses with dN/dm ~ m**slope on [m_min, m_max] (primer section 3.1)."""
    u = rng.uniform(0.0, 1.0, size=n)
    k = slope + 1.0
    lo, hi = m_min**k, m_max**k
    return (lo + (hi - lo) * u) ** (1.0 / k)


def deeplensesim_vortex_half_length(axion_mass_ev: float) -> float:
    """DeepLenseSim's de Broglie length (arcsec) for the vortex: 0.06 / (2 m) x 1e-22.

    DeepLenseSim notes it is valid only for a halo at z = 0.5 (its own TODO); kept as is.
    """
    return 0.06 / (2.0 * axion_mass_ev) * 1e-22


def angular_diameter_distance_between(cosmo, z1: float, z2: float):
    """Angular-diameter distance from redshift z1 to z2, across astropy versions (D-047).

    astropy 8 accepts cosmo.angular_diameter_distance(z1, z2) (and deprecates the old name); astropy 7 (the version
    on Kaggle) only has cosmo.angular_diameter_distance_z1z2(z1, z2). Both give the same quantity.
    """
    import inspect

    try:
        two_args = len(inspect.signature(cosmo.angular_diameter_distance).parameters) >= 2
    except (TypeError, ValueError):     # signature not available: assume the modern interface
        two_args = True
    # Decide by the interface, not by catching TypeError, so errors from bad inputs propagate (QA F11).
    if two_args or not hasattr(cosmo, "angular_diameter_distance_z1z2"):
        return cosmo.angular_diameter_distance(z1, z2)
    return cosmo.angular_diameter_distance_z1z2(z1, z2)


def sis_host_log_m200(theta_e_arcsec: float, z_lens: float, z_source: float, H0: float, Om0: float, Ob0: float) -> dict:
    """Host halo mass implied by a lens's Einstein radius, for a singular isothermal sphere (re-check N1, D-046).

    theta_E = 4 pi (sigma / c)^2 D_LS / D_S (angular-diameter distances) gives the velocity dispersion sigma.
    The SIS mass profile M(<r) = 2 sigma^2 r / G reaches a mean density of 200 rho_crit(z_lens) at
    r200 = sigma * sqrt(3 / (400 pi G rho_crit)), so M200 = 2 sigma^2 r200 / G. This is an approximation
    (real lens haloes are not isothermal out to r200; the stellar mass dominates the Einstein radius), stated
    wherever the host mass is used. It replaces D-044's choice, which wrongly took the recipe's 'main halo mass'
    (the mass inside the Einstein radius in a point-mass formula) as the total halo mass.
    """
    from astropy import constants as const
    from astropy import units as u
    from astropy.cosmology import FlatLambdaCDM

    if not theta_e_arcsec > 0:
        raise ValueError("theta_e_arcsec must be positive")
    cosmo = FlatLambdaCDM(H0=H0, Om0=Om0, Ob0=Ob0)
    d_s = cosmo.angular_diameter_distance(z_source)
    d_ls = angular_diameter_distance_between(cosmo, z_lens, z_source)
    theta = (theta_e_arcsec * u.arcsec).to(u.rad).value
    sigma = (const.c * np.sqrt(theta * d_s / (4.0 * np.pi * d_ls))).to(u.m / u.s)
    rho_c = cosmo.critical_density(z_lens).to(u.kg / u.m ** 3)
    r200 = sigma * np.sqrt(3.0 / (400.0 * np.pi * const.G * rho_c))
    m200 = (2.0 * sigma ** 2 * r200 / const.G).to(u.M_sun)
    return {"sigma_v_km_s": float(sigma.to(u.km / u.s).value), "log_m200": float(np.log10(m200.value)),
            "r200_kpc": float(r200.to(u.kpc).value)}


@contextlib.contextmanager
def seeded_global_numpy(seed_int: int):
    """Seed numpy's GLOBAL random state for code that offers no seed argument (pyHalo), then restore it."""
    state = np.random.get_state()
    np.random.seed(int(seed_int) % (2**32))
    try:
        yield
    finally:
        np.random.set_state(state)


def pyhalo_cone_arcsec(s: SimSettings) -> float:
    """Opening angle of pyHalo's rendering cone: the setting if given, else 1.2 x the image diagonal."""
    return s.pyhalo_cone_arcsec or 1.2 * math.sqrt(2.0) * s.num_pix * s.pix_scale


COMPONENTS: dict[str, int] = {"source": 0, "exposure": 1, "macro": 2, "substructure": 3, "knots": 4, "noise": 5,
                              "line_of_sight": 6, "augment": 7, "control_noise": 8, "multipole": 9,
                              "world": 10, "lens_r0": 11}   # only ever appended


def component_rng(seed: np.random.SeedSequence, component: str) -> np.random.Generator:
    """Child stream of one ingredient of one image (see module docstring, Randomness)."""
    key = tuple(seed.spawn_key) + (COMPONENTS[component],)
    return np.random.default_rng(np.random.SeedSequence(entropy=seed.entropy, spawn_key=key))


# ----------------------------------------------------------------------------- simulator

# Per-image conditions (realism augmentation, fix 3 of the pre-registration, D-078; stage 2's domain randomisation,
# D-134). Only these: they change the PSF object, the noise step or the source amplitude, all read when an image is
# drawn, nothing the simulator pre-computes from its settings. New keys are only ever appended: a key absent from a
# rule draws no random numbers, so the draws of an existing rule (fix 3) are unchanged (tested).
CONDITION_KEYS = ("psf_fwhm", "background_rms", "source_amp")


def draw_conditions(seed: np.random.SeedSequence, rule: dict, base: "SimSettings") -> dict:
    """Per-image observing conditions from the image's own `augment` stream (D-078). For each key of
    CONDITION_KEYS present in `rule` ({"keep_probability": p, "log_uniform": [lo, hi]}): keep the base value with
    probability p, else draw log-uniform on [lo, hi]. Two numbers are always drawn per key, in CONDITION_KEYS order,
    so the stream does not depend on the outcome; the other components of the image are untouched."""
    unknown = set(rule) - set(CONDITION_KEYS)
    if unknown:
        raise ValueError(f"unknown condition keys {sorted(unknown)}; allowed {CONDITION_KEYS}")
    rng = component_rng(seed, "augment")
    out = {}
    for key in CONDITION_KEYS:
        if key not in rule:
            continue
        p = float(rule[key]["keep_probability"])
        lo, hi = (float(v) for v in rule[key]["log_uniform"])
        if not (0.0 <= p <= 1.0 and 0.0 < lo <= hi):
            raise ValueError(f"bad rule for {key}: {rule[key]}")
        u, v = rng.random(2)
        out[key] = float(getattr(base, key)) if u < p else float(math.exp(math.log(lo) + v * (math.log(hi) - math.log(lo))))
    return out


def with_conditions(sim: "DeepLenseLikeSimulator", **conditions) -> "DeepLenseLikeSimulator":
    """A copy of `sim` rendering with other observing conditions (keys of CONDITION_KEYS only); identical to a
    simulator built from the changed settings (tested), without recomputing distances or galaxy pools."""
    import copy
    import dataclasses

    bad = set(conditions) - set(CONDITION_KEYS)
    if bad:
        raise ValueError(f"only {CONDITION_KEYS} can change per image, not {sorted(bad)}")
    new = copy.copy(sim)
    new.s = dataclasses.replace(sim.s, **conditions)
    new._build_instrument()
    return new


# Per-lens "world" settings (stage 3, D-159): lens-side physics drawn per image from a registered prior, so one
# training set covers many lens, substructure and line-of-sight settings. Only settings read when an image is DRAWN
# (nothing the simulator pre-computes) are allowed. Each key draws exactly three numbers from the image's own `world`
# stream, in WORLD_KEYS order, whatever the outcome; keys absent from a rule draw nothing.
WORLD_KEYS = ("main_halo_mass", "main_halo_log10_mass_sigma", "lens_e_sigma", "shear_sigma",
              "multipole_a3_sigma", "multipole_a4_sigma", "substructure_model", "n_sub", "sub_m_min", "sub_m_max",
              "sub_slope", "sub_r_max", "pyhalo_sigma_sub", "pyhalo_log_mlow", "pyhalo_shmf_log_slope",
              "pyhalo_los_normalization", "vortex_mass", "vortex_n")
_INT_WORLD_KEYS = ("n_sub", "vortex_n")


def draw_world(seed: np.random.SeedSequence, rule: dict, base: "SimSettings") -> dict:
    """Lens-side settings for one image from its own `world` stream. Each entry of `rule` is one of
    {"choice": [values], "p": [probabilities]} (p optional, default equal), {"uniform": [lo, hi]} or
    {"log_uniform": [lo, hi]}, optionally with "keep_probability" (keep the base value with that probability).
    Integer settings are rounded. Returns {setting: value} for the keys in `rule`."""
    unknown = set(rule) - set(WORLD_KEYS)
    if unknown:
        raise ValueError(f"unknown world keys {sorted(unknown)}; allowed {WORLD_KEYS}")
    rng = component_rng(seed, "world")
    out = {}
    for key in WORLD_KEYS:
        if key not in rule:
            continue
        r = dict(rule[key])
        u_keep, u, _spare = rng.random(3)
        kinds = [k for k in ("choice", "uniform", "log_uniform") if k in r]
        if len(kinds) != 1:
            raise ValueError(f"rule for {key} needs exactly one of choice / uniform / log_uniform: {r}")
        p_keep = float(r.get("keep_probability", 0.0))
        if not 0.0 <= p_keep <= 1.0:
            raise ValueError(f"bad keep_probability for {key}")
        if u_keep < p_keep:
            out[key] = getattr(base, key)
            continue
        kind = kinds[0]
        if kind == "choice":
            vals = list(r["choice"])
            p = np.asarray(r.get("p", [1.0] * len(vals)), dtype=float)
            if len(p) != len(vals) or (p < 0).any() or p.sum() <= 0:
                raise ValueError(f"bad choice probabilities for {key}")
            v = vals[int(np.searchsorted(np.cumsum(p / p.sum()), u, side="right"))]
        else:
            lo, hi = (float(x) for x in r[kind])
            if not lo <= hi or (kind == "log_uniform" and lo <= 0):
                raise ValueError(f"bad range for {key}: {r[kind]}")
            v = lo + u * (hi - lo) if kind == "uniform" else math.exp(math.log(lo) + u * (math.log(hi) - math.log(lo)))
        out[key] = int(round(v)) if key in _INT_WORLD_KEYS else v
    return out


def with_world(sim: "DeepLenseLikeSimulator", **world) -> "DeepLenseLikeSimulator":
    """A copy of `sim` drawing with other lens-side settings (keys of WORLD_KEYS only); nothing pre-computed changes
    (distances, instrument, galaxy pool are shared)."""
    import copy

    bad = set(world) - set(WORLD_KEYS)
    if bad:
        raise ValueError(f"only {WORLD_KEYS} can change per lens, not {sorted(bad)}")
    new = copy.copy(sim)
    new.s = dataclasses.replace(sim.s, **world)
    return new


class DeepLenseLikeSimulator:
    """Draws one image at a time. Construct once per settings object (it pre-computes distances)."""

    def __init__(self, settings: SimSettings):
        from astropy import constants as const
        from astropy import units as u
        from astropy.cosmology import FlatLambdaCDM

        self.s = settings
        cosmo = FlatLambdaCDM(H0=settings.H0, Om0=settings.Om0, Ob0=settings.Ob0)
        zl, zs = settings.z_lens, settings.z_source
        if settings.einstein_radius_convention == "deeplensesim":
            d_l = cosmo.luminosity_distance(zl).to(u.m).value
            d_s = cosmo.luminosity_distance(zs).to(u.m).value
            d_ls = d_s - d_l
        else:
            d_l = cosmo.angular_diameter_distance(zl).to(u.m).value
            d_s = cosmo.angular_diameter_distance(zs).to(u.m).value
            d_ls = angular_diameter_distance_between(cosmo, zl, zs).to(u.m).value
        g_over_c2 = (const.G / const.c**2).to(u.m / u.kg).value
        msun = const.M_sun.to(u.kg).value
        # theta_E(M) = sqrt(4 G M / c^2 * D_LS / (D_L D_S)) = _theta_coeff * sqrt(M / M_sun)
        self._theta_coeff = math.sqrt(4.0 * g_over_c2 * msun * d_ls / (d_l * d_s)) * ARCSEC_PER_RAD
        self._build_instrument()

    def theta_e(self, mass_msun):
        """Einstein radius (arcsec) of a point mass, in the configured distance convention."""
        return self._theta_coeff * np.sqrt(np.asarray(mass_msun, dtype=float))

    def _build_instrument(self) -> None:
        import lenstronomy.Util.util as util
        from lenstronomy.Data.imaging_data import ImageData
        from lenstronomy.Data.psf import PSF

        s = self.s
        _, _, ra0, dec0, _, _, pix2coord, _ = util.make_grid_with_coordtransform(
            num_pix=s.num_pix, delta_pix=s.pix_scale, center_ra=0, center_dec=0, subgrid_res=1, inverse=False)
        self._data = ImageData(image_data=np.zeros((s.num_pix, s.num_pix)), ra_at_xy_0=ra0, dec_at_xy_0=dec0,
                               transform_pix2angle=pix2coord)
        if s.psf_fwhm:
            self._psf = PSF(psf_type="GAUSSIAN", fwhm=s.psf_fwhm, pixel_size=s.pix_scale, truncation=s.psf_truncation)
        else:
            self._psf = PSF(psf_type="NONE")

    # --- the physical ingredients -------------------------------------------------------

    def _macro(self, rng: np.random.Generator) -> tuple[list[str], list[dict], dict]:
        s = self.s
        z = rng.standard_normal(5)  # always drawn, so a sigma of 0 or not leaves the stream unchanged
        mass = s.main_halo_mass * 10 ** (s.main_halo_log10_mass_sigma * z[0])
        e1 = s.lens_e1 + s.lens_e_sigma * z[1]
        e2 = s.lens_e2 + s.lens_e_sigma * z[2]
        g1 = s.shear_gamma1 + s.shear_sigma * z[3]
        g2 = s.shear_gamma2 + s.shear_sigma * z[4]
        theta = float(self.theta_e(mass))
        kw = [{"theta_E": theta, "e1": e1, "e2": e2, "center_x": 0.0, "center_y": 0.0},
              {"gamma1": g1, "gamma2": g2}]
        return ["SIE", "SHEAR"], kw, {"main_halo_mass": mass, "theta_E": theta, "lens_e1": e1, "lens_e2": e2,
                                      "shear_gamma1": g1, "shear_gamma2": g2}

    def _multipoles(self, rng: np.random.Generator, theta_e: float) -> tuple[list[str], list[dict], dict]:
        """Multipoles m = 3, 4 of the main lens (stage 3, D-159), from the image's own `multipole` stream, so other
        ingredients are unchanged when they are switched on. a_m in arcsec (lenstronomy MULTIPOLE convention)."""
        s = self.s
        if s.multipole_a3_sigma <= 0 and s.multipole_a4_sigma <= 0:
            return [], [], {}
        z = rng.standard_normal(2)
        phi = rng.uniform(0.0, 2.0 * np.pi, 2)
        a3, a4 = theta_e * s.multipole_a3_sigma * z[0], theta_e * s.multipole_a4_sigma * z[1]
        kw = [{"m": 3, "a_m": float(a3), "phi_m": float(phi[0] / 3.0), "center_x": 0.0, "center_y": 0.0},
              {"m": 4, "a_m": float(a4), "phi_m": float(phi[1] / 4.0), "center_x": 0.0, "center_y": 0.0}]
        return ["MULTIPOLE", "MULTIPOLE"], kw, {"multipole_a3": float(a3), "multipole_a4": float(a4),
                                                 "multipole_phi3": float(phi[0] / 3.0),
                                                 "multipole_phi4": float(phi[1] / 4.0)}

    def _cdm(self, rng: np.random.Generator) -> tuple[list[str], list[dict], dict]:
        s = self.s
        n_poisson = int(rng.poisson(s.n_sub))  # always drawn (DeepLenseSim draws it too, then ignores it)
        n = n_poisson if s.n_sub_poisson else s.n_sub
        masses = sample_power_law(rng, n, s.sub_m_min, s.sub_m_max, s.sub_slope)
        r = rng.uniform(s.sub_r_min, s.sub_r_max, n)
        th = rng.uniform(0.0, 2.0 * np.pi, n)
        x, y = r * np.sin(th), r * np.cos(th)  # DeepLenseSim's (sin, cos) order
        te = self.theta_e(masses)
        kw = [{"theta_E": float(t), "center_x": float(a), "center_y": float(b)} for t, a, b in zip(te, x, y)]
        return ["POINT_MASS"] * n, kw, {"n_sub": n, "sub_masses": masses.tolist(),
                                        "sub_total_mass": float(masses.sum())}

    def _cdm_pyhalo(self, rng: np.random.Generator, theta_e: float) -> tuple[list[str], list[dict], dict, list[float]]:
        """A pyHalo CDM SUBHALO realization (truncated NFW subhaloes and the negative convergence sheet pyHalo adds
        so the mean density is unchanged), seeded from this image's substructure stream. Line-of-sight haloes are
        NOT drawn here: they come from their own stream in `_line_of_sight`, so switching them on leaves the
        subhaloes of every image unchanged (paired rungs F5 -> F6; D-055)."""
        return self._pyhalo_realization(rng, theta_e, sigma_sub=self.s.pyhalo_sigma_sub, los_normalization=0.0)

    def _line_of_sight(self, rng: np.random.Generator, theta_e: float) -> tuple[list[str], list[dict], dict, list[float]]:
        """pyHalo line-of-sight haloes (field haloes between observer and source, with negative convergence sheets on
        their planes, plus pyHalo's two-halo term near the lens, which gets no sheet), WITHOUT subhaloes, from this
        image's line_of_sight stream.
        Added to every class when pyhalo_los_normalization > 0: interlopers do not depend on what the lens contains."""
        names, kws, params, zs = self._pyhalo_realization(rng, theta_e, sigma_sub=0.0,
                                                          los_normalization=self.s.pyhalo_los_normalization)
        return names, kws, {"n_los_halos": params["n_halos"], "los_halo_total_mass": params["halo_total_mass"],
                            "n_los_planes": len(set(zs))}, zs

    def line_of_sight_sample(self, seed: np.random.SeedSequence, m: int, theta_e: float):
        """Another possible line of sight for the SAME lens: realization number m >= 1 from a stream that differs
        from the image's own (spawn key + (line_of_sight, m)). Used by lenser.information to estimate how much the
        unknown interlopers can make an image vary (D-055). Returns (names, kwargs, redshifts)."""
        if m < 1:
            raise ValueError("sample numbers start at 1 (0 is the image's own line of sight)")
        key = tuple(seed.spawn_key) + (COMPONENTS["line_of_sight"], int(m))
        rng = np.random.default_rng(np.random.SeedSequence(entropy=seed.entropy, spawn_key=key))
        names, kws, _, zs = self._line_of_sight(rng, theta_e)
        return names, kws, zs

    def _pyhalo_realization(self, rng: np.random.Generator, theta_e: float, sigma_sub: float,
                            los_normalization: float) -> tuple[list[str], list[dict], dict, list[float]]:
        """One pyHalo CDM realization seeded from `rng` through numpy's global state (pyHalo has no seed argument)."""
        from pyHalo.PresetModels.cdm import CDM

        s = self.s
        cone = pyhalo_cone_arcsec(s)
        # The host halo IS the lens: its total (M200) mass sets pyHalo's subhalo infall, tidal truncation and
        # spatial distribution. It is derived from this image's Einstein radius (SIS approximation, D-046).
        host = sis_host_log_m200(theta_e, s.z_lens, s.z_source, s.H0, s.Om0, s.Ob0)
        log_m_host = s.pyhalo_log_m_host if s.pyhalo_log_m_host is not None else host["log_m200"]
        with seeded_global_numpy(int(rng.integers(0, 2**32 - 1))):
            real = CDM(s.z_lens, s.z_source, sigma_sub=sigma_sub, log_mlow=s.pyhalo_log_mlow,
                       log_mhigh=s.pyhalo_log_mhigh, shmf_log_slope=s.pyhalo_shmf_log_slope,
                       cone_opening_angle_arcsec=cone, LOS_normalization=los_normalization,
                       log_m_host=log_m_host, c_host=s.pyhalo_c_host,
                       kwargs_cosmo={"H0": s.H0, "Om0": s.Om0, "Ob0": s.Ob0})
            # negative convergence sheets for the SAME mass range as the rendered haloes (pyHalo's default sheet range
            # is 10^7-10^10 whatever log_mlow/log_mhigh are; identical for the 7/10 used so far; QA of WP2, D-056)
            names, redshifts, kwargs, numerical = real.lensing_quantities(
                kwargs_mass_sheet={"log_mlow_sheets": s.pyhalo_log_mlow, "log_mhigh_sheets": s.pyhalo_log_mhigh})
        if numerical is not None:
            raise NotImplementedError("pyHalo returned a numerical deflection class; not supported")
        masses = np.array([h.mass for h in real.halos], dtype=np.float64)
        subs = np.array([h.is_subhalo for h in real.halos], dtype=bool) if real.halos else np.zeros(0, bool)
        params = {"n_halos": int(len(real.halos)), "n_subhalos": int(subs.sum()),
                  "halo_total_mass": float(masses.sum()),
                  "subhalo_total_mass": float(masses[subs].sum()) if subs.any() else 0.0,
                  "pyhalo_cone_arcsec": float(cone), "pyhalo_log_m_host": float(log_m_host),
                  "host_sigma_v_km_s": host["sigma_v_km_s"]}
        return list(names), [dict(k) for k in kwargs], params, [float(z) for z in redshifts]

    def _axion(self, rng: np.random.Generator) -> tuple[list[str], list[dict], dict]:
        s = self.s
        lo, hi = s.log10_axion_mass_range
        m_a = 10 ** rng.uniform(lo, hi)
        half = deeplensesim_vortex_half_length(m_a)
        ang = 2.0 * np.pi * rng.random()
        coords = np.linspace(-half, half, s.vortex_n)
        te = float(self.theta_e(s.vortex_mass / s.vortex_n))
        kw = [{"theta_E": te, "center_x": float(c * np.cos(ang)), "center_y": float(c * np.sin(ang))} for c in coords]
        return ["POINT_MASS"] * s.vortex_n, kw, {"axion_mass_ev": m_a, "vortex_half_length": half,
                                                "vortex_angle": ang}

    def _cosmos_pool(self):
        if getattr(self, "_pool", None) is None:
            from lenser.sim.sources import CosmosPool, Selection

            s = self.s
            self._pool = CosmosPool(s.cosmos_root, buckets=[int(b) for b in s.cosmos_buckets],
                                    selection=Selection(mag_max=s.cosmos_mag_max, hlr_min_arcsec=s.cosmos_hlr_min,
                                                        hlr_max_arcsec=s.cosmos_hlr_max),
                                    denoise_nsigma=s.cosmos_denoise_nsigma)
            if len(self._pool) == 0:
                raise ValueError("the COSMOS pool is empty after selection")
        return self._pool

    def _recipe_source_flux(self) -> float:
        """Total flux of the recipe's Sersic source: real-galaxy sources are scaled to the same total flux."""
        from lenstronomy.LightModel.light_model import LightModel

        s = self.s
        kw = {"amp": s.source_amp, "R_sersic": s.source_r_sersic, "n_sersic": s.source_n_sersic,
              "e1": s.source_e1, "e2": s.source_e2, "center_x": 0.0, "center_y": 0.0}
        return float(LightModel(["SERSIC_ELLIPSE"]).total_flux([kw])[0])

    def _real_source(self, rng: np.random.Generator, cx: float, cy: float) -> tuple[list[str], list[dict], dict]:
        from lenstronomy.LightModel.light_model import LightModel

        s = self.s
        pool = self._cosmos_pool()
        # Galaxies without a matchable smooth twin are skipped in BOTH modes (same stream, same choice), so a
        # `cosmos` image and its `cosmos_twin` partner always use the same galaxy (D-046).
        for _ in range(100):
            k = int(rng.integers(0, len(pool)))
            try:
                pool.twin_stamp(k)
                break
            except ValueError:
                continue
        else:
            raise RuntimeError("no galaxy with a matchable twin found in 100 draws")
        angle = float(rng.uniform(0.0, 2.0 * np.pi))       # random rotation (drawn in both modes: pairing)
        target = self._recipe_source_flux()
        if s.source_model == "cosmos":
            kw = {"image": pool.stamp(k), "amp": 1.0, "center_x": float(cx), "center_y": float(cy),
                  "phi_G": angle, "scale": pool.pixel_scale(k)}
            name = "INTERPOL"
        else:  # cosmos_twin: the same galaxy's truncated smooth twin, on the same grid, rotated by the same angle
            kw = {"image": pool.twin_stamp(k), "amp": 1.0, "center_x": float(cx), "center_y": float(cy),
                  "phi_G": angle, "scale": pool.pixel_scale(k)}
            name = "INTERPOL"
        kw["amp"] = target / float(LightModel([name]).total_flux([kw])[0])
        return [name], [kw], {"source_x": float(cx), "source_y": float(cy), "source_galaxy": int(pool.ident[k]),
                              "source_rotation": angle}

    def _source(self, rng: np.random.Generator, knot_rng: np.random.Generator) -> tuple[list[str], list[dict], dict]:
        s = self.s
        cx, cy = rng.uniform(-s.source_offset_max, s.source_offset_max, 2)
        if s.source_model != "sersic":
            return self._real_source(rng, cx, cy)
        kw = [{"amp": s.source_amp, "R_sersic": s.source_r_sersic, "n_sersic": s.source_n_sersic,
               "e1": s.source_e1, "e2": s.source_e2, "center_x": float(cx), "center_y": float(cy)}]
        knots = knot_rng.uniform(-s.source_knot_spread, s.source_knot_spread, (s.source_knots, 2))
        for dx, dy in knots:
            kw.append({"amp": s.source_knot_amp, "R_sersic": s.source_knot_r_sersic, "n_sersic": 1.0,
                       "e1": 0.0, "e2": 0.0, "center_x": float(cx + dx), "center_y": float(cy + dy)})
        return ["SERSIC_ELLIPSE"] * len(kw), kw, {"source_x": float(cx), "source_y": float(cy),
                                                   "source_knots": int(s.source_knots)}

    # --- one image ---------------------------------------------------------------------

    @dataclass(frozen=True)
    class Parts:
        """Everything that defines one noise-free image (used by simulate, and by lenser.information
        to differentiate the image with respect to explicit lens and source parameters)."""

        lens_list: list
        lens_kw: list
        src_list: list
        src_kw: list
        exp_time: float
        params: dict
        lens_redshifts: list | None = None   # None = every deflector at the lens redshift (single plane)
        n_line_of_sight: int = 0             # the LAST n entries of lens_list are line-of-sight haloes (and sheets)
        n_macro: int = 2                     # the FIRST n entries are the macro lens (SIE, shear, any multipoles)

        def smooth_lens(self) -> tuple[list, list, list | None]:
            """(lens_list, lens_kw, lens_redshifts) of everything EXCEPT the class's substructure: the macro lens
            (SIE + shear and any multipoles: the first n_macro entries) plus any line-of-sight haloes. Line-of-sight
            haloes are in every class, so they belong to the reference image the substructure is compared with
            (D-055)."""
            n, k = self.n_line_of_sight, self.n_macro
            if n == 0:
                return list(self.lens_list[:k]), [dict(x) for x in self.lens_kw[:k]], None
            return (list(self.lens_list[:k]) + list(self.lens_list[-n:]),
                    [dict(x) for x in self.lens_kw[:k]] + [dict(x) for x in self.lens_kw[-n:]],
                    list(self.lens_redshifts[:k]) + list(self.lens_redshifts[-n:]))

    def draw(self, label: str, seed: np.random.SeedSequence) -> "DeepLenseLikeSimulator.Parts":
        """Draw all ingredients of one image from its seed (no rendering, no noise)."""
        if label not in CLASSES:
            raise ValueError(f"label must be one of {CLASSES}, got {label!r}")
        s = self.s
        src_list, src_kw, src_par = self._source(component_rng(seed, "source"), component_rng(seed, "knots"))
        exp_time = 10 ** component_rng(seed, "exposure").uniform(*s.log10_exp_time_range)
        lens_list, lens_kw, params = self._macro(component_rng(seed, "macro"))
        if s.multipole_a3_sigma > 0 or s.multipole_a4_sigma > 0:
            mp_names, mp_kw, mp_par = self._multipoles(component_rng(seed, "multipole"), params["theta_E"])
            lens_list, lens_kw = lens_list + mp_names, lens_kw + mp_kw
            params.update(mp_par)
        n_macro = len(lens_list)
        sub_rng = component_rng(seed, "substructure")
        redshifts = None
        if label == "cdm" and s.substructure_model == "pyhalo_cdm":
            names, kws, extra_par, zs = self._cdm_pyhalo(sub_rng, params["theta_E"])
            extra = (names, kws, extra_par)
            redshifts = [s.z_lens] * len(lens_list) + zs
        elif label == "cdm":
            extra = self._cdm(sub_rng)
        elif label == "axion":
            extra = self._axion(sub_rng)
        else:
            extra = ([], [], {})
        params.update(extra[2])
        lens_list, lens_kw = lens_list + extra[0], lens_kw + extra[1]
        n_los = 0
        if s.pyhalo_los_normalization > 0:
            # line-of-sight haloes for EVERY class, from their own stream (D-055)
            los_names, los_kw, los_par, los_z = self._line_of_sight(component_rng(seed, "line_of_sight"),
                                                                    params["theta_E"])
            if redshifts is None:
                redshifts = [s.z_lens] * len(lens_list)
            redshifts = redshifts + los_z
            lens_list, lens_kw = lens_list + los_names, lens_kw + [dict(k) for k in los_kw]
            n_los = len(los_names)
            params.update(los_par)
        params.update(src_par)
        params.update({"label": label, "exp_time": exp_time,
                       "seed_entropy": int(seed.entropy), "seed_spawn_key": list(seed.spawn_key)})
        return self.Parts(lens_list, lens_kw, src_list, src_kw, float(exp_time), params, redshifts, n_los, n_macro)

    def _lens_model(self, lens_list: list, lens_redshifts: list | None):
        from lenstronomy.LensModel.lens_model import LensModel

        if lens_redshifts is None or all(z == self.s.z_lens for z in lens_redshifts):
            return LensModel(lens_list)
        from astropy.cosmology import FlatLambdaCDM

        cosmo = FlatLambdaCDM(H0=self.s.H0, Om0=self.s.Om0, Ob0=self.s.Ob0)
        return LensModel(lens_list, z_source=self.s.z_source, lens_redshift_list=list(lens_redshifts),
                         multi_plane=True, cosmo=cosmo)

    def render_flux(self, lens_list: list, lens_kw: list, src_list: list, src_kw: list,
                    lens_redshifts: list | None = None) -> np.ndarray:
        """Noise-free image in flux units (per unit exposure time) for explicit lens and source parameters."""
        from lenstronomy.ImSim.image_model import ImageModel
        from lenstronomy.LightModel.light_model import LightModel

        model = ImageModel(self._data, self._psf, lens_model_class=self._lens_model(lens_list, lens_redshifts),
                           source_model_class=LightModel(src_list),
                           kwargs_numerics={"supersampling_factor": self.s.supersampling,
                                            "supersampling_convolution": False})
        return model.image(lens_kw, src_kw)

    def render(self, lens_list: list, lens_kw: list, src_list: list, src_kw: list, exp_time: float,
               lens_redshifts: list | None = None) -> np.ndarray:
        """Noise-free image in counts (float64) for explicit lens and source parameters."""
        return exp_time * np.asarray(self.render_flux(lens_list, lens_kw, src_list, src_kw, lens_redshifts),
                                     dtype=np.float64)

    def simulate(self, label: str, seed: np.random.SeedSequence) -> tuple[np.ndarray, dict]:
        """Return (image as float32 counts, the drawn parameters)."""
        s = self.s
        parts = self.draw(label, seed)
        exp_time = parts.exp_time
        flux = self.render_flux(parts.lens_list, parts.lens_kw, parts.src_list, parts.src_kw, parts.lens_redshifts)
        if s.noise:
            rng = component_rng(seed, "noise")
            shape = flux.shape
            photon = rng.standard_normal(shape) * np.sqrt(np.abs(flux) / exp_time)  # = lenstronomy add_poisson
            background = rng.standard_normal(shape) * s.background_rms               # = lenstronomy add_background
            counts = exp_time * (flux + photon + background)
            if s.double_poisson:
                counts = rng.poisson(np.clip(counts, 0.0, None)).astype(np.float64)
        else:
            counts = exp_time * flux
        return counts.astype(np.float32), dict(parts.params)


# ----------------------------------------------------------------------------- instrument-derived settings (U5)

INSTRUMENTS: dict[str, dict] = {
    # lenstronomy ObservationConfig classes and their arguments. Every number in the resulting settings is
    # computed by lenstronomy from its published instrument description at run time; none is typed here.
    "euclid_vis": {"module": "lenstronomy.SimulationAPI.ObservationConfig.Euclid", "cls": "Euclid",
                   "kwargs": {"band": "VIS", "psf_type": "GAUSSIAN", "coadd_years": 6}},
    "hst_wfc3_f160w": {"module": "lenstronomy.SimulationAPI.ObservationConfig.HST", "cls": "HST",
                       "kwargs": {"band": "WFC3_F160W", "psf_type": "GAUSSIAN"}},
}


def instrument_settings(instrument: str, base: SimSettings | None = None, num_pix: int = 64,
                        source_magnitude: float = 20.0, **instrument_overrides) -> tuple[SimSettings, dict]:
    """Settings for an image observed with a real instrument's published characteristics (U5).

    From lenstronomy's ObservationConfig for `instrument` (e.g. Euclid VIS with 6 years of co-added exposure,
    the configuration DeepLenseSim's Model II script asks for) this sets: pixel scale; Gaussian PSF with the
    instrument's seeing as FWHM; background noise per pixel and exposure time as lenstronomy's SimAPI derives
    them from sky brightness, read noise, gain, zero point and number of exposures; and the source amplitude
    corresponding to `source_magnitude` for the base source profile (DeepLenseSim's Model II script uses
    magnitude 20). Noise is ADDED (unlike DeepLenseSim's Model II/III as coded) and drawn once
    (double_poisson=False). The exposure time is fixed (no random range).

    Returns (settings, record) where `record` lists every derived value and the lenstronomy inputs, for
    provenance. Requires the `sim` extra.
    """
    import importlib

    from lenstronomy.SimulationAPI.sim_api import SimAPI

    if instrument not in INSTRUMENTS:
        raise ValueError(f"unknown instrument {instrument!r}; choose from {sorted(INSTRUMENTS)}")
    spec = INSTRUMENTS[instrument]
    kwargs = {**spec["kwargs"], **instrument_overrides}
    obs = getattr(importlib.import_module(spec["module"]), spec["cls"])(**kwargs)
    band = obs.kwargs_single_band()
    base = base or PRESETS["model_I_corrected"]
    sim = SimAPI(num_pix, band, {"source_light_model_list": ["SERSIC_ELLIPSE"]})
    data = sim.kwargs_data
    src = [{"magnitude": float(source_magnitude), "R_sersic": base.source_r_sersic, "n_sersic": base.source_n_sersic,
            "e1": base.source_e1, "e2": base.source_e2, "center_x": 0.0, "center_y": 0.0}]
    _, src_amp, _ = sim.magnitude2amplitude(None, src)
    log_t = float(np.log10(data["exposure_time"]))
    settings = dataclasses.replace(
        base, num_pix=int(num_pix), pix_scale=float(band["pixel_scale"]), psf_fwhm=float(band["seeing"]),
        noise=True, background_rms=float(data["background_rms"]), log10_exp_time_range=(log_t, log_t),
        double_poisson=False, source_amp=float(src_amp[0]["amp"]))
    record = {"instrument": instrument, "observation_config": {"class": spec["cls"], **kwargs},
              "kwargs_single_band": {k: (float(v) if isinstance(v, (int, float)) else v) for k, v in band.items()},
              "derived": {"background_rms": float(data["background_rms"]), "exposure_time": float(data["exposure_time"]),
                          "pixel_scale": float(band["pixel_scale"]), "psf_fwhm": float(band["seeing"]),
                          "source_magnitude": float(source_magnitude), "source_amp": float(src_amp[0]["amp"])}}
    return settings, record


def instrument_rung_settings(instrument: str, base: SimSettings, **kwargs) -> tuple[SimSettings, dict]:
    """Settings for a ladder rung observed with `instrument` (F7, R4a, R4b; pre-registration §3, D-055).

    The image is rendered on the instrument's pixel grid over (at least) the field of view of `base` (the R0 grid):
    `fov_num_pix` instrument pixels, later resampled to the R0 grid by lenser.sim.resample. pyHalo's rendering cone
    is fixed to the one `base` would use, so a lens drawn from the same seed gets the same subhaloes and line of
    sight as on the R0-grid rungs (pairing). Every other observing quantity comes from instrument_settings."""
    from lenser.sim.resample import fov_num_pix

    probe, _ = instrument_settings(instrument, base=base, **kwargs)
    n = fov_num_pix(base.num_pix, base.pix_scale, probe.pix_scale)
    paired = dataclasses.replace(base, pyhalo_cone_arcsec=pyhalo_cone_arcsec(base))
    settings, record = instrument_settings(instrument, base=paired, num_pix=n, **kwargs)
    record["resample_to"] = {"num_pix": int(base.num_pix), "pix_scale": float(base.pix_scale)}
    record["render_num_pix"] = int(n)
    return settings, record
