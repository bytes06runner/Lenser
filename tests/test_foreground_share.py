"""Algebraic fixtures only. These are not observations of Refsdal."""

from fractions import Fraction as Q
from itertools import product

import pytest

from lenser.centroid_reference import Interval as I
from lenser.foreground_share import band_share, continuum_share


def test_increasing_and_decreasing_contrast():
    args = dict(observed=I(1, 2), foreground=I(3, 4), host=I(-2, 0))
    # Upper envelope 4x must reach 1 and lower envelope -2 + 5x cannot exceed 2.
    assert continuum_share(**args) == I(Q(1, 4), Q(4, 5))
    assert continuum_share(observed=args["observed"], foreground=args["host"],
                           host=args["foreground"]) == I(Q(1, 5), Q(3, 4))


def test_degenerate_and_partial_overlap():
    a = I(-1, 0)
    assert continuum_share(observed=a, foreground=a, host=a) == I(0, 1)
    assert continuum_share(observed=I(0, 0), foreground=I(0, 2), host=a) == I(0, 1)
    assert continuum_share(observed=I(1, 1), foreground=I(1, 1), host=a) == I(1, 1)
    assert continuum_share(observed=I(-1, -1), foreground=I(1, 1), host=a) == I(0, 0)


@pytest.mark.parametrize("obs", [I(-3, -2), I(2, 3)])
@pytest.mark.parametrize("fg", [I(-1, 0), I(0, 1)])
def test_inconsistent(obs, fg):
    with pytest.raises(ValueError, match="inconsistent"):
        continuum_share(observed=obs, foreground=fg, host=I(-1, 0))


def test_band_transfer_outer_bounds_and_endpoint_mixtures():
    s, f, h = I(Q(1, 3), Q(1, 2)), I(2, 4), I(1, 2)
    bounds = band_share(share=s, foreground_rate=f, host_rate=h)
    assert bounds == I(Q(1, 3), Q(4, 5))
    for x, a, b in product(s, f, h):
        ratio = (1 - x) * b / (x * a)
        assert bounds.lower <= 1 / (1 + ratio) <= bounds.upper
    assert band_share(share=I(0, 1), foreground_rate=f, host_rate=h) == I(0, 1)


@pytest.mark.parametrize("bad", [I(-1, 0), I(0, 2), I(1, 0)])
def test_invalid_fraction_or_conversion(bad):
    with pytest.raises(ValueError):
        band_share(share=bad, foreground_rate=I(1, 1), host_rate=I(1, 1))
    for f, h in [(bad, I(1, 1)), (I(1, 1), bad)]:
        with pytest.raises(ValueError):
            band_share(share=I(0, 1), foreground_rate=f, host_rate=h)


def test_no_silent_rounding_or_inverted_inputs():
    for value in [0.1, True]:
        with pytest.raises(TypeError):
            continuum_share(observed=I(value, 1), foreground=I(1, 1), host=I(0, 0))
    with pytest.raises(ValueError, match="reversed"):
        continuum_share(observed=I(0, 1), foreground=I(2, 1), host=I(0, 1))
