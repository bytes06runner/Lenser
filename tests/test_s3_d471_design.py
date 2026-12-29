"""Offline D-471 proposal checks only. No draws or detector invocation."""
import math
from fractions import Fraction

import pytest
import yaml
from scipy.stats import beta, binom

from scripts import s3_d471_design as plan


@pytest.fixture
def spec():
    return yaml.safe_load(plan.PLAN.read_text())


def test_annulus_and_disk(spec):
    b, s = spec['baseline'], spec['physics']
    radii = b['radii_arcsec']
    start, end = s['injection_radius_arcsec']
    radial = max(abs(start-radii[0]), abs(end-radii[-1]),
                 max(y-x for x, y in zip(radii, radii[1:]))/(2*b['subdivision']))
    angular = math.pi/(b['angles']*b['subdivision'])
    bound = math.hypot(radial, 2*math.sqrt(end*radii[-1])*math.sin(angular/2))
    disk = spec['learning']['disk_radius_pixels']*s['observation']['scale_arcsec']
    assert bound < disk < spec['decision']['tolerance_arcsec']
    assert radii[-1] < (s['observation']['crop']-1)*s['observation']['scale_arcsec']/2


def test_count_boundaries_and_family(spec):
    v, d = plan.design(spec), spec['decision']
    n, c = v['n'], v['c']
    eps, p = float(d['tail']), float(d['armwise_false_alarm_cap'])
    assert binom.cdf(v['strict']-1, c, p) <= eps < binom.cdf(v['strict'], c, p)
    assert binom.sf(v['loose']-1, c, p) <= eps < binom.sf(v['loose']-2, c, p)
    k = v['alarm']
    assert beta.ppf(1-eps, k+1, n-k) <= p < beta.ppf(1-eps, k+2, n-k-1)
    for key, threshold in [('floor', 'absolute_recovery_floor'), ('lift', 'lift_probability_floor')]:
        k = v[key]
        assert beta.ppf(eps, k-1, n-k+2) <= float(d[threshold]) < beta.ppf(eps, k, n-k+1)
    assert v['gain']-1 < n*Fraction(d['min_observed_gain']) <= v['gain']
    assert v['tails'] == 12 + 6 + 2 + 20 + 6
    assert v['spend'] <= float(d['family_error'])


def test_roles_and_limits(spec):
    s = spec['sources']
    f = s['families']
    assert f['screen'] == f['calibration']
    assert set(f['learn'] + f['fixture']).isdisjoint(f['screen'])
    assert len({s[k] for k in ('master', 'training_seed', 'order_seed')}) == 3
    assert spec['limits']['cpu_workers'] <= 4
    assert spec['status'] == 'PROPOSED_ONLY'
    assert spec['prior_access'] == 'forbidden'
    assert not spec['input_data']


@pytest.mark.parametrize('section,key,value', [
    ('limits', 'authorized', True),
    ('decision', 'tail', '0.002'),
    ('decision', 'max_failures', 1),
    ('sources', 'calibration_groups', 10),
    ('baseline', 'score', 'joint'),
    ('baseline', 'null_vector', 'continued'),
    ('baseline', 'fit_sampling', 4),
    ('baseline', 'banks', ['small_fine']),
    ('learning', 'candidate', 'rival'),
])
def test_design_cannot_authorize_or_drop_controls(spec, section, key, value):
    spec[section][key] = value
    with pytest.raises(ValueError):
        plan.design(spec)


def test_committed_arithmetic_is_reproducible():
    table = plan.PLAN.parents[1]/'docs/generated/P6_D471_design.md'
    assert table.read_text() == plan.report()
