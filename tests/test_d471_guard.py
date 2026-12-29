"""Static proposal checks and hand-set algebra only. Never invoke a fit."""
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import yaml

from lenser import d471_guard as guard


@pytest.fixture
def spec():
    path = Path(__file__).resolve().parents[1] / 'configs/p6_s3_d471_proposal_v1.yaml'
    return yaml.safe_load(path.read_text(encoding='utf-8'))


def test_proposal(spec):
    guard._validate(spec)
    assert spec['baseline']['commit'] == '58ca0b74697175cff9cfa9be11a67e76a2bf31fb'
    assert guard._scan(spec['baseline']) == dict(
        radii=[.7, 1., 1.3, 1.6], angles=20, mass=10**9, concentration=15,
        truncation=3, knot_scales=[.02, .05], peaks=6)


@pytest.mark.parametrize('key, value', [
    ('null_vector', 'continued'), ('angles', 20.), ('banks', ('both_fine', 'small_fine')),
])
def test_reject_changed_proposal(spec, key, value):
    spec['baseline'][key] = value
    with pytest.raises(ValueError, match='proposal'):
        guard.grid(spec)
    report = guard.check_guard(spec, None)
    assert not report['passed'] and 'proposal' in report['violations'][0]


@pytest.mark.parametrize('bad', [None, [[0.]], np.array([[0.]]), np.array([np.nan])])
def test_fail_before_importing_kernel(spec, bad):
    report = guard.check_guard(spec, bad)
    assert report['passed'] is False and report['violations'][0].startswith('input')
    assert report['checks'] == {}
    json.dumps(report, allow_nan=False)


def test_grid_prefix_and_angular_wrap():
    scale = pytest.importorskip('lenser.arc_scale')
    print('NumPy', np.__version__)
    b = dict(radii_arcsec=[.7, 1.], angles=4, subdivision=2)
    sites = guard._replay_grid(b)
    pinned, count = scale.nested(dict(radii=b['radii_arcsec'], angles=4), 2)
    assert count == 8 and sites.shape == (24, 2)
    assert np.array_equal(sites, pinned)
    np.testing.assert_allclose(sites[:4], [[.7, 0], [0, .7], [-.7, 0], [0, -.7]], atol=1e-15)
    np.testing.assert_allclose(np.linalg.norm(sites[12:20], axis=1), .85)
    np.testing.assert_allclose(sites[[11, 19, 23]], np.outer([.7, .85, 1.], [1, -1])/np.sqrt(2))


def test_detector_axes_and_mass_order():
    b = dict(fit_sampling=2, parent_msun=2, mass_fraction=.5, concentration=7, truncation_rs=3)
    obs = dict(crop=1, scale_arcsec=2.)
    sites = np.array([[0., 0.], [1., 2.]])
    xy = np.array([[-.5, .5, -.5, .5], [-.5, -.5, .5, .5]])
    shift = sites[1, :, None]
    fields = np.array([2*xy, 2*xy+shift, xy, xy+shift])

    def derivatives(x, y, rs, alpha, trunc, cx, cy):
        assert alpha == 7 and trunc == 3*rs
        return x*rs+cx, y*rs+cy

    cosmo = SimpleNamespace(nfw_physical2angle=lambda m, c: (m, c))
    profile = SimpleNamespace(derivatives=derivatives)
    guard._check_fields(b, obs, cosmo, profile, sites, fields)
    with pytest.raises(ValueError, match='mass order'):
        guard._check_fields(b, obs, cosmo, profile, sites, fields[[0, 2, 1, 3]])


def test_guarded_reduction():
    scale = pytest.importorskip('lenser.arc_scale')
    kernel = pytest.importorskip('lenser.arc_null')
    terms = dict(center=[-6., 0., 4., 1., -2., 3.], robust=[9., 1., 4., 4., 1., 9.],
                 variance=[1.]*6, energy=[2.]*6, bias=[3.]*6)
    raw, banks = guard._replay_maps(terms, 3, 2)
    np.testing.assert_array_equal(raw, [[-2., 0., 2.], [.5, -2., 1.]])
    np.testing.assert_array_equal(banks['both_fine'], [.5, 0., 2.])
    np.testing.assert_array_equal(banks['small_fine'], [.5, -2., 1.])
    np.testing.assert_array_equal(banks['reference_coarse'], [-2., 0.])
    original = kernel.scores(terms, 2.)['guarded'].reshape(2, -1)
    pinned = guard._maps(original, scale.searches(original, 2), 3, 2)
    parity = guard._compare(pinned, guard._maps(raw, banks, 3, 2))
    assert parity == dict(within_tolerance=True, identical_winners=True, max_abs_error=0.)


@pytest.mark.parametrize('values, expected', [
    ([-2., 1.], (True, True, 1, (1,))),
    ([2., 2.], (True, True, None, (0, 1))),
    ([-1., 0.], (True, False, None, (1,))),
    ([0., -0.], (True, False, None, (0, 1))),
    ([-1., -2.], (True, False, None, (0,))),
    ([], (False, True, None, ())),
    ([1., np.nan], (False, True, None, ())),
    ([np.inf, 0.], (False, True, None, ())),
])
def test_alarm_placement_and_invalid_accounting(values, expected):
    for decide in (guard._decision, guard._replay_decision):
        assert decide(np.array(values)) == expected


def test_parity_tolerates_roundoff_but_never_changes_winner_or_validity():
    a = np.array([1., 1.+1e-9])
    same = guard._compare([a], [a+1e-10])
    assert same['within_tolerance'] and same['identical_winners'] and same['max_abs_error'] > 0
    flipped = guard._compare([a], [a[::-1]])
    assert flipped['within_tolerance'] and not flipped['identical_winners']
    assert not guard._compare([a], [a+1e-4])['within_tolerance']
    invalid = [np.array([np.nan])]
    with pytest.raises(ValueError, match='invalid'):
        guard._compare(invalid, invalid)


def test_reverse_config(spec):
    b = spec["baseline"]
    assert guard._replay_config(b) == dict(**b["source_fit"], **b["solver"],
                                          max_nfev=b["max_nfev"], scan=guard._scan(b))
