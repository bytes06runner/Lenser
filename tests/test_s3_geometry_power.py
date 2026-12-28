"""Check the design arithmetic independently using direct binomial survival."""
import pytest
from scipy.stats import binom

from scripts import s3_geometry_power as power


def test_boundaries_and_inverse_power():
    cfg, n, retained, exact, below = power.rows()
    alpha = cfg["alpha"]
    assert below[0] + 1 == exact[0] < retained[0]
    assert below[1] > alpha >= exact[1]
    for k, tail, p in (retained, exact, below):
        assert binom.sf(k - 1, n, 0.5) == pytest.approx(tail, abs=1e-12)
        assert binom.sf(k - 1, n, p) == pytest.approx(1 - alpha, abs=1e-12)
    k = retained[0]
    from math import exp
    assert 2 * exp(-2 * n * (k/n - 0.5)**2) < alpha
    assert 2 * exp(-2 * n * ((k-1)/n - 0.5)**2) >= alpha


def test_changed_targets_refused(monkeypatch):
    monkeypatch.setattr(power.field.F, "design", lambda cfg: {})
    with pytest.raises(ValueError, match="targets"):
        power.rows()
