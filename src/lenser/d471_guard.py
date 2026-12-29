"""D-471 fixture parity for one anonymous crop. No file or cohort inputs."""
import hashlib
import json
import math
import re

import numpy as np

# Canonical JSON of the safe-loaded p6_s3_d471_proposal_v1.yaml.
_PROPOSAL = '2b21de0c2de6e1ebc6d700d44e1fa85884ccd206554e115e3a18cd921f43e7cd'
_BANKS = ('both_fine', 'small_fine', 'reference_coarse')


class _Violation(ValueError):
    """Only fixed messages can leave the adapter."""


def _digest(data):
    encoded = json.dumps(data, sort_keys=True, allow_nan=False, separators=(',', ':'))
    return hashlib.sha256(encoded.encode()).hexdigest()


def _plain(value):
    if type(value) is dict:
        return all(type(k) is str and _plain(v) for k, v in value.items())
    if type(value) is list:
        return all(map(_plain, value))
    return type(value) in (str, int, float, bool)


def _validate(spec):
    if type(spec) is not dict or not _plain(spec) or _digest(spec) != _PROPOSAL:
        raise _Violation('changed proposal')


def _scan(b):
    return dict(**b['scan_extras'], radii=b['radii_arcsec'], angles=b['angles'],
                mass=b['parent_msun'], concentration=b['concentration'],
                truncation=b['truncation_rs'])


def _replay_grid(b):
    """Enumerate old and interleaved sites separately, wrapping each ring."""
    radii = np.asarray(b['radii_arcsec'])
    n, k = b['angles'], b['subdivision']
    # Retain refinement.nested_grid's interpolation and vector arithmetic exactly.
    rr = np.interp(np.arange((len(radii)-1)*k+1)/k, np.arange(len(radii)), radii)
    old = [(i*k, j*k) for i in range(len(radii)) for j in range(n)]
    new = [(i, j) for i in range(len(rr)) for j in range(n*k) if i % k or j % k]
    i, j = np.asarray(old + new, dtype=np.intp).T
    phi = (j/k)*2*np.pi/n
    return rr[i, None]*np.column_stack([np.cos(phi), np.sin(phi)])


def _grids(b):
    from lenser import arc_scale

    sites, count = arc_scale.nested(_scan(b), b['subdivision'])
    replay = _replay_grid(b)
    if (count != 80 or sites.shape != (280, 2) or sites.dtype != np.float64
            or not np.array_equal(sites, replay)):
        raise _Violation('grid order or geometry differs')
    return sites, replay, count


def grid(spec):
    """Return the unchanged fine grid in arcseconds with the coarse prefix."""
    _validate(spec)
    return _grids(spec['baseline'])[0]


def _model(b, physics):
    from astropy.cosmology import FlatLambdaCDM
    from lenstronomy.Cosmo.lens_cosmo import LensCosmo
    from lenser.halo_scan import HaloScan
    from lenser.inference_gate import AngularFit
    from lenser.joint_light import JointLight
    from lenser.positive_refit import PositiveRefit

    cosmo = LensCosmo(*physics['redshifts'], cosmo=FlatLambdaCDM(**physics['flat_lcdm']))
    obs = physics['observation']
    scale = obs['scale_arcsec']
    sky = obs['seconds']*scale**2 * 10**(0.4*(obs['zp']-obs['sky_mag_arcsec2']))
    # Use the final evaluation limit on both AngularFit and JointLight.
    fit = AngularFit(scale, obs['fwhm_arcsec'], np.sqrt(sky + obs['read_e']**2),
                     obs['crop']//2, b['max_nfev'], sampling=b['fit_sampling'])
    cfg = dict(**b['source_fit'], **b['solver'], max_nfev=b['max_nfev'], scan=_scan(b))
    return PositiveRefit(JointLight(HaloScan(fit, cosmo, cfg), cfg), cfg), cosmo


def _check_fields(b, obs, cosmo, profile, sites, fields, *, build=False):
    """Check both mass planes one site at a time on an independent detector grid."""
    k = b['fit_sampling']
    side = obs['crop']*k
    axis = (np.arange(side) - side/2 + .5)*obs['scale_arcsec']/k
    x, y = np.tile(axis, side), np.repeat(axis, side)
    parent = float(b['parent_msun'])
    params = [cosmo.nfw_physical2angle(m, b['concentration'])
              for m in (parent, parent*b['mass_fraction'])]
    for j, (cx, cy) in enumerate(sites):
        for plane, (rs, alpha) in enumerate(params):
            expected = profile.derivatives(x, y, rs, alpha, b['truncation_rs']*rs, cx, cy)
            if build:
                fields[plane*len(sites)+j] = expected
            elif not np.array_equal(fields[plane*len(sites)+j], expected):
                raise _Violation('field values or mass order differ')


def _replay_maps(terms, n, count):
    """Read the two contiguous mass blocks and reduce at each site independently."""
    c, u = terms['center'], terms['robust']
    parent, small = np.empty(n), np.empty(n)
    for i in range(n):
        parent[i] = c[i]/math.sqrt(u[i])
        small[i] = c[n+i]/math.sqrt(u[n+i])
    return np.stack((parent, small)), dict(
        both_fine=np.maximum(parent, small), small_fine=small, reference_coarse=parent[:count])


def _maps(raw, banks, n, count):
    maps = (raw[0], raw[1], *(banks[key] for key in _BANKS))
    for values, size in zip(maps, (n, n, n, n, count), strict=True):
        if (values.shape != (size,) or values.dtype != np.float64
                or not np.isfinite(values).all()):
            raise _Violation('incomplete maps')
    return maps


def _measure(b, physics, image, sites, count, checks):
    from lenser import arc_null, arc_scale

    model, cosmo = _model(b, physics)
    if not np.array_equal(sites[:count], model.joint.scan.grid):
        raise _Violation('coarse prefix differs')
    fields = arc_scale.fields(model, cosmo, model.cfg['scan'], sites, b['mass_fraction'])
    n = len(sites)
    if (fields.shape != (2*n, 2, model.f.x.size) or fields.dtype != np.float64
            or not np.isfinite(fields).all()):
        raise _Violation('invalid deflection fields')
    checks['fields_sha256'] = hashlib.sha256(fields).hexdigest()
    # The pinned kernel uses the initial vector and requires both null solves to succeed.
    result = arc_null.measure(model, image, fields=fields)
    terms = result['terms']
    if any(not re.fullmatch('[0-9a-f]{64}', result[key]) for key in ('digest', 'continued')):
        raise _Violation('invalid null digest')
    moments = np.asarray([terms[k] for k in ('center', 'energy', 'bias', 'variance', 'robust')])
    if (moments.shape != (5, 2*n) or not np.isfinite(moments).all()
            or not math.isfinite(result['rms']) or result['rms'] < 1
            or np.any(moments[1] <= 0) or np.any(moments[3] <= 0)
            or np.any(moments[4] < moments[3]*(1-1e-10))):
        raise _Violation('incomplete kernel output')
    checks['output_sha256'] = _digest(result)
    raw = arc_null.scores(terms, result['rms'])['guarded'].reshape(2, -1)
    maps = _maps(raw, arc_scale.searches(raw, count), n, count)
    checks['map_sha256'] = hashlib.sha256(np.concatenate(maps)).hexdigest()
    return maps, terms


def _decision(values):
    """Validity, smooth alarm at zero, placement and all leaders, kept private."""
    if values.ndim != 1 or not values.size or not np.isfinite(values).all():
        return False, True, None, ()
    peak = values.max()
    leaders = tuple(np.flatnonzero(values == peak))
    alarm = bool(peak > 0)
    return True, alarm, leaders[0] if alarm and len(leaders) == 1 else None, leaders


def _replay_decision(values):
    if values.ndim != 1 or not len(values) or not all(map(math.isfinite, values)):
        return False, True, None, ()
    peak = max(values)
    leaders = tuple(i for i, value in enumerate(values) if value == peak)
    placement = None if peak <= 0 or len(leaders) > 1 else leaders[0]
    return True, peak > 0, placement, leaders


def _compare(pinned, replay):
    error, close, same = 0., True, True
    for a, b in zip(pinned, replay, strict=True):
        left, right = _decision(a), _replay_decision(b)
        if not left[0] or not right[0] or a.shape != b.shape:
            raise _Violation('invalid comparison')
        same &= left == right
        error = max(error, float(np.abs(a-b).max()))
        close &= np.allclose(a, b, atol=1e-8, rtol=1e-6)
    if not math.isfinite(error):
        raise _Violation('nonfinite discrepancy')
    return dict(max_abs_error=error, within_tolerance=bool(close), identical_winners=bool(same))


def _replay_config(b):
    return {**b["solver"], **b["source_fit"], "max_nfev": b["max_nfev"],
              "scan": {**b["scan_extras"], "mass": b["parent_msun"], "radii": b["radii_arcsec"],
                       "truncation": b["truncation_rs"],
                       **{k: b[k] for k in ("angles", "concentration")}}}


def _independent(b, physics, image, sites, count, checks):
    """Reconstruct the published parameter path separately for a reversed pass."""
    from astropy.cosmology import FlatLambdaCDM
    from lenstronomy.Cosmo.lens_cosmo import LensCosmo
    from lenstronomy.LensModel.Profiles.tnfw import TNFW
    from lenser import arc_null
    from lenser.halo_scan import HaloScan
    from lenser.inference_gate import AngularFit
    from lenser.joint_light import JointLight
    from lenser.positive_refit import PositiveRefit

    obs = physics["observation"]
    variance = obs["seconds"] * obs["scale_arcsec"]**2 * 10**(
        .4 * (obs["zp"]-obs["sky_mag_arcsec2"])) + obs["read_e"]**2
    f = AngularFit(pixel_scale=obs["scale_arcsec"], fwhm=obs["fwhm_arcsec"],
                   background_counts=math.sqrt(variance), half_width=obs["crop"]//2,
                   max_nfev=b["max_nfev"], sampling=b["fit_sampling"])
    cosmo = LensCosmo(*physics["redshifts"], cosmo=FlatLambdaCDM(**physics["flat_lcdm"]))
    config = _replay_config(b)
    scan = HaloScan(f, cosmo, config)
    model = PositiveRefit(JointLight(scan, config), config)
    fields = np.empty((2*len(sites), 2, f.x.size), dtype=np.float64)
    _check_fields(b, obs, cosmo, TNFW(), sites, fields, build=True)
    if not np.array_equal(fields[:count], model.fields):
        raise _Violation("wrong coarse fields")
    checks["fields_sha256"] = hashlib.sha256(fields).hexdigest()
    result = arc_null.measure(model, image, fields=fields)
    checks["output_sha256"] = _digest(result)
    # Use the same reduction for byte identity and an independent one for tolerance.
    raw = arc_null.scores(result["terms"], result["rms"])["guarded"].reshape(2, -1)
    banks = dict(both_fine=raw.max(0), small_fine=raw[1], reference_coarse=raw[0, :count])
    maps = _maps(raw, banks, len(sites), count)
    checks["map_sha256"] = hashlib.sha256(np.concatenate(maps)).hexdigest()
    return maps, result["terms"]


def check_guard(spec, image, *, replay=False):
    """Return one blind pass with only fingerprints and parity decisions."""
    checks, violations = {}, []
    stage = "proposal"
    try:
        _validate(spec)
        stage = "input"
        if (type(image) is not np.ndarray or image.shape != (56, 56)
                or image.dtype != np.float64 or image.dtype.metadata is not None
                or not np.isfinite(image).all()):
            raise _Violation("expected one finite 56x56 float64 array")
        crop = image.copy(order="C")
        crop.setflags(write=False)
        stage = "grid"
        sites, independent, count = _grids(spec["baseline"])
        stage = "replay" if replay else "pinned"
        measure = _independent if replay else _measure
        raw, terms = measure(spec["baseline"], spec["physics"], crop,
                             independent if replay else sites, count, checks)
        n = len(independent)
        scores, banks = _replay_maps(terms, n, count)
        checks.update(_compare(raw, _maps(scores, banks, n, count)))
        if not checks["within_tolerance"] or not checks["identical_winners"]:
            violations.append("reduction mismatch")
    except _Violation as exc:
        violations.append(f"{stage} - {exc}")
    except Exception as exc:
        violations.append(f"{stage} - {type(exc).__name__}")
    return dict(passed=not violations, violations=violations, checks=checks)
