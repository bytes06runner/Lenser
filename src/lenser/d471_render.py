"""D-471 excluded check pairs only. The caller must verify registration before fixture().

Positions and scales are in arcseconds, orientations in radians, counts in electrons.
Keep the audit private. Only an individual anonymous crop may reach a scorer.
"""

import hashlib
import json
from math import cos, log, log1p, pi, sin, sqrt

import numpy as np

from .hashing import array_sha256

_SHARED = ("lens", "centroid", "magnitude")
_SINGLE = ("morphology", "injection", "shot-common", "shot-extra", "sky")
_RADII = (0.1, 1.0, 10.0)


def stream_keys(spec: dict, block: int) -> dict[str, str]:
    """Return the eight fixture SHA-256 keys without constructing any generators."""
    s = spec["sources"]
    if type(block) is not int or not 0 <= block < 8 or s["fixture_groups"] != 8:
        raise ValueError("expected a fixture block in 0..7")
    prefix = f"{s['namespace']}|{s['master']:d}|fixture|{block}|"
    keys = {}
    for name in _SHARED + _SINGLE:
        index = "shared" if name in _SHARED else "0"
        keys[name] = hashlib.sha256(f"{prefix}{index}|{name}".encode("utf-8")).hexdigest()
    return keys


def _position(rng, low, high):
    """Uniform area on a disk or annulus, angle counterclockwise from +x."""
    radius = sqrt(rng.uniform(low**2, high**2))
    angle = rng.uniform(0, 2*pi)
    return radius*cos(angle), radius*sin(angle)


def _draw(s, p, rng):
    lens = rng["lens"]
    macro = dict(theta_E=lens.uniform(*p["einstein_arcsec"]),
                 gamma=lens.uniform(*p["density_slope"]),
                 q=lens.uniform(*p["lens_axis_ratio"]), phi=lens.uniform(0, pi),
                 shear=lens.uniform(*p["shear_amplitude"]), psi=lens.uniform(0, pi))
    x, y = _position(rng["centroid"], 0, s["source_offset_max_arcsec"])
    morph = rng["morphology"]
    source = dict(x=x, y=y, ab=rng["magnitude"].uniform(*s["source_ab"]),
                  scale=morph.uniform(*s["scale_arcsec"]), rotation=morph.uniform(0, 2*pi),
                  phase=morph.uniform(0, 2*pi), **s["fixture"])
    inj = rng["injection"]
    x, y = _position(inj, *p["injection_radius_arcsec"])
    injection = dict(x=x, y=y, mass_msun=p["M200c_before_truncation_msun"],
                     concentration=inj.uniform(*p["concentration"]),
                     truncation_rs=inj.uniform(*p["truncation_rs"]))
    return macro, source, injection


def _integral(fn, a, b):
    from scipy.integrate import quad

    value, error = quad(fn, a, b, epsabs=1e-12, epsrel=1e-11)
    if not (np.isfinite(value) and error <= 1e-9):
        raise ArithmeticError("unresolved quadrature")
    return value


def _cylinder(x, tau):
    """TNFW mass inside projected x, in units of 4π rho_s Rs³. Radii in Rs."""
    def shell(u):
        return u / (1 + u)**2 * tau**2 / (tau**2 + u**2)

    def caps(u):
        # Only two polar caps of an outer shell lie inside the cylinder.
        z = (x/u)**2
        return shell(u) * z / (1 + sqrt(1 - z))

    return _integral(shell, 0, x) + _integral(caps, x, np.inf)


def _halo(cosmology, redshifts, injection):
    from lenstronomy.Cosmo.lens_cosmo import LensCosmo

    from .halo_scan import halo

    lens = LensCosmo(*redshifts, cosmo=cosmology)
    args = halo(lens, injection["mass_msun"], injection["concentration"],
                injection["truncation_rs"])
    return dict(center_x=injection["x"], center_y=injection["y"], **args)


def _relative(actual, reference):
    denominator = np.linalg.norm(reference)
    error = np.linalg.norm(actual - reference)
    if not 0 < denominator < np.inf:
        raise ArithmeticError("undefined reference norm")
    ratio = float(error) / float(denominator)
    if not np.isfinite(ratio):
        raise ArithmeticError("nonfinite relative discrepancy")
    return ratio


def _deflection_errors(cosmology, redshifts, injection, args):
    """Derive signed reduced bending from physical mass, independently of halo()."""
    from lenstronomy.LensModel.Profiles.tnfw import TNFW
    from lenstronomy.Util import constants as units

    zl, zs = redshifts
    dl = cosmology.angular_diameter_distance(zl).to_value("Mpc")
    ds = cosmology.angular_diameter_distance(zs).to_value("Mpc")
    dls = cosmology.angular_diameter_distance(zl, zs).to_value("Mpc")
    rho = cosmology.critical_density(zl).to_value("Msun / Mpc3")
    mass, c = injection["mass_msun"], injection["concentration"]
    rs = (3*mass / (4*pi*200*rho))**(1/3) / c
    # Parent M200c normalizes the untruncated profile. Only the integral is truncated.
    normalization = mass / (log1p(c) - c/(1+c))
    enclosed = normalization * np.array([_cylinder(x, injection["truncation_rs"]) for x in _RADII])
    radius = rs * np.array(_RADII)
    # Keep the pinned SI conversion for G Msun/c², independent of LensCosmo's sigma_crit.
    length = 4 * units.G * units.M_sun / units.c**2 / units.Mpc
    radians = pi / (180*3600)
    alpha = length * enclosed / radius * (dls/ds) / radians
    direction = np.array([[-3., 4.], [4., -3.], [-4., -3.]]) / 5
    dx, dy = (direction * (radius / dl / radians)[:, None]).T
    actual = TNFW().derivatives(injection["x"] + dx, injection["y"] + dy, **args)
    expected = direction * alpha[:, None]
    return [_relative(a, b) for a, b in zip(np.column_stack(actual), expected, strict=True)]


def _grid(obs, sampling):
    n = obs["pixels"] * sampling
    axis = (np.arange(n) - (n-1)/2) * (obs["scale_arcsec"] / sampling)
    return np.meshgrid(axis, axis, indexing="xy")


def _centred(x, y, obs, sampling):
    n = obs["pixels"]
    centres = (np.arange(n) + 0.5 - n/2) * obs["scale_arcsec"]
    shape = (n, sampling, n, sampling)
    return all(np.allclose(grid.reshape(shape).mean((1, 3)), expected, atol=1e-14, rtol=0)
               for grid, expected in ((x, centres[None, :]), (y, centres[:, None])))


def _brightness(x, y, scale):
    """Unit unlensed flux per square arcsec. At q=1, a=0 both source angles cancel."""
    return np.exp(-np.hypot(x, y) / scale) / (2*pi*scale**2)


def _electrons(obs, ab):
    return obs["seconds"] * 10**(0.4 * (obs["zp"] - ab))


def _detector(light, obs, sampling):
    """Blur before pixel integration. The Gaussian is truncated at 6 sigma per axis."""
    from scipy.ndimage import gaussian_filter

    step = obs["scale_arcsec"] / sampling
    sigma = obs["fwhm_arcsec"] / (sqrt(8*log(2)) * step)
    blurred = gaussian_filter(light, sigma, mode="constant", cval=0., truncate=6.)
    n, crop = obs["pixels"], obs["crop"]
    counts = blurred.reshape(n, sampling, n, sampling).sum((1, 3)) * step**2
    start = (n - crop) // 2
    return counts[start:start+crop, start:start+crop]


def _macro(x, y, lens):
    from lenstronomy.LensModel.Profiles.epl import EPL
    from lenstronomy.LensModel.Profiles.shear import Shear
    from lenstronomy.Util.param_util import phi_q2_ellipticity, shear_polar2cartesian

    e1, e2 = phi_q2_ellipticity(lens["phi"], lens["q"])
    g1, g2 = shear_polar2cartesian(lens["psi"], lens["shear"])
    ax, ay = EPL().derivatives(x, y, lens["theta_E"], lens["gamma"], e1, e2)
    sx, sy = Shear().derivatives(x, y, g1, g2)
    return x - ax - sx, y - ay - sy


def _render(obs, sampling, lens, source, args):
    from lenstronomy.LensModel.Profiles.tnfw import TNFW

    x, y = _grid(obs, sampling)
    bx, by = _macro(x, y, lens)
    electrons = _electrons(obs, source["ab"])

    def expose(dx, dy):
        intensity = _brightness(bx - dx - source["x"], by - dy - source["y"], source["scale"])
        return _detector(electrons * intensity, obs, sampling)

    profile = TNFW()
    clean = np.stack([expose(*profile.derivatives(x, y, **params))
                      for params in (dict(args, alpha_Rs=0.), args)])
    if not np.isfinite(clean).all() or np.any(clean < 0):
        raise ArithmeticError("invalid Poisson means")
    # The crop has more than six sigma of margin on every side. A uniform
    # input of one electron per square arcsec must give the pixel area there.
    flat = _detector(np.ones_like(x), obs, sampling)
    checks = {
        f"centred_{sampling}x": _centred(x, y, obs, sampling),
        f"pixel_area_{sampling}x": np.allclose(flat, obs["scale_arcsec"]**2, atol=0, rtol=1e-12),
        f"zero_mass_{sampling}x": np.array_equal(clean[0], expose(0., 0.)),
    }
    return clean, checks


def _noise_terms(clean, obs):
    common = np.minimum(*clean)
    extra = np.abs(clean[1] - clean[0])
    sky = _electrons(obs, obs["sky_mag_arcsec2"]) * obs["scale_arcsec"]**2
    return common, extra, clean > common, sqrt(sky + obs["read_e"]**2)


def _combine(common, extra, z, brighter, sigma):
    return common + brighter * extra + sigma * z


def _moments_ok(clean, obs, common, extra, brighter, sigma):
    """Propagate the three independent inputs through the actual mixing coefficients."""
    a, b, g = (_combine(*unit, brighter, sigma) for unit in np.eye(3))
    mean = a*common + b*extra
    variance = a**2*common + b**2*extra + g**2
    covariance = a[0]*a[1]*common + b[0]*b[1]*extra + g[0]*g[1]
    rate = 10**((obs["zp"] - obs["sky_mag_arcsec2"]) / 2.5)
    background = obs["seconds"] * obs["scale_arcsec"]**2 * rate + obs["read_e"]**2
    expected = (clean, clean + background, clean.min(axis=0) + background)
    return all(np.allclose(v, target, rtol=1e-12, atol=1e-12)
               for v, target in zip((mean, variance, covariance), expected, strict=True))


def _convergence(coarse, fine):
    clean = [_relative(a, b) for a, b in zip(coarse, fine, strict=True)]
    changes = [pair[1] - pair[0] for pair in (coarse, fine)]
    change = _relative(*changes)
    resolved = all(np.linalg.norm(delta) > np.finfo(float).eps * np.linalg.norm(pair)
                   for delta, pair in zip(changes, (coarse, fine), strict=True))
    return clean, change, dict(clean_4x=max(clean) <= 0.01, change_4x=change <= 0.10,
                               resolved=resolved)


def fixture(spec: dict, block: int) -> tuple[np.ndarray, dict]:
    """Return smooth then injected 4× noisy crops and a private audit after registration.

    Each key seeds its own PCG64DXSM via SeedSequence of the big-endian digest.
    The lens stream draws theta_E, slope, q, phi, shear, psi in order (angles
    modulo π). Centroid draws radius squared then azimuth. Magnitude draws AB.
    Morphology draws scale, rotation, phase. Injection draws radius squared,
    azimuth, concentration, truncation in Rs. All are uniform, with source
    angles and azimuths in [0, 2π). On the 4× central crops draw one C-order
    array each of shot-common Poisson, shot-extra Poisson, then sky standard
    normal. No redraws.

    Undefined ratios raise ArithmeticError. Finite threshold failures are
    recorded in violations. Either outcome stops the fixture check.
    """
    keys = stream_keys(spec, block)
    s, p = spec["sources"], spec["physics"]
    obs = p["observation"]
    if (spec["scope"] != "synthetic_independent_draws_only" or spec["input_data"] != []
            or spec["prior_access"] != "forbidden" or s["families"]["fixture"] != ["check"]
            or s["fixture"] != {"axis_ratio": 1, "modulation": 0}
            or (obs["pixels"], obs["crop"], obs["sampling"]) != (96, 56, 4)):
        raise ValueError("expected the D-471 check fixture specification")

    import lenstronomy
    from astropy.cosmology import FlatLambdaCDM

    if lenstronomy.__version__ != "1.14.3":
        raise RuntimeError("D-471 requires lenstronomy==1.14.3")
    cosmology = FlatLambdaCDM(**p["flat_lcdm"])
    rng = {name: np.random.Generator(np.random.PCG64DXSM(np.random.SeedSequence(int(key, 16))))
           for name, key in keys.items()}
    lens, source, injection = _draw(s, p, rng)
    args = _halo(cosmology, p["redshifts"], injection)
    errors = _deflection_errors(cosmology, p["redshifts"], injection, args)
    sampling = obs["sampling"]
    coarse, check4 = _render(obs, sampling, lens, source, args)
    fine, check8 = _render(obs, 2*sampling, lens, source, args)
    clean, change, checks = _convergence(coarse, fine)

    scale = source["scale"]
    flux = _integral(lambda r: 2*pi*r*_brightness(r, 0., scale), 0., np.inf)
    # Canonical morphology excludes displacement, flux, optics and lensing.
    raster = _brightness(*_grid(obs, sampling), scale)
    canonical = json.dumps(lens, sort_keys=True, separators=(",", ":"), allow_nan=False)
    common, extra, brighter, sigma = _noise_terms(coarse, obs)
    moments = _moments_ok(coarse, obs, common, extra, brighter, sigma)
    images = _combine(rng["shot-common"].poisson(common), rng["shot-extra"].poisson(extra),
                      rng["sky"].standard_normal(common.shape), brighter, sigma)
    checks |= check4 | check8
    checks.update(unit_flux=abs(flux - 1) <= 1e-10, deflection=max(errors) <= 1e-4,
                  noise_moments=moments, finite_images=np.isfinite(images).all())
    checks = {name: bool(ok) for name, ok in checks.items()}
    violations = [name for name, ok in checks.items() if not ok]
    audit = dict(role="fixture", block=block, streams=keys, source=source, lens=lens,
                 injection=injection, tnfw_arcsec={k: float(v) for k, v in args.items()},
                 source_sha256=array_sha256(raster),
                 lens_sha256=hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
                 clean_sha256=[array_sha256(a) for a in coarse],
                 image_sha256=[array_sha256(a) for a in images],
                 unit_flux=flux, unlensed_electrons=_electrons(obs, source["ab"]),
                 background_variance_e2=sigma**2, deflection_relative=errors,
                 clean_relative=clean, change_relative=change, checks=checks,
                 passed=not violations, violations=violations)
    return images, audit
