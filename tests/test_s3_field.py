import math

import pytest

from scripts import s3_field as F


def test_sky_wrap_and_pole():
    assert F.minimum_separation([359.9, 0], [[.1, 0], [5, 0]]) == pytest.approx(.2)
    assert F.minimum_separation([0, 89], [[180, 89]]) == pytest.approx(2)
    assert F.minimum_separation([0, 0], [[180, 0]]) == pytest.approx(180)
    for bad in ([], [[math.nan, 0]], [[0, 91]], [[360, 0]]):
        with pytest.raises(ValueError):
            F.minimum_separation([0, 0], bad)


def test_planned_groups_are_sufficient_and_minimal():
    a, w = .05, .1
    d = F.design(dict(alpha=a, half_width=w, pre_assignment_attrition=.2))
    for span, name in enumerate(("geometry", "evaluation"), 1):
        n = d[name]
        assert 2*math.exp(-2*n*(w/span)**2) <= a < 2*math.exp(-2*(n-1)*(w/span)**2)
    assert (d["planning_pool"]-1)*.8 < d["required"] <= d["planning_pool"]*.8
    with pytest.raises(ValueError):
        F.design(dict(alpha=a, half_width=w, pre_assignment_attrition=1))
