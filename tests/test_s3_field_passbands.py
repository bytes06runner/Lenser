"""D-449 published table arithmetic and conditional light bounds."""
from fractions import Fraction as F
from itertools import product

import pytest
import yaml

from lenser.spectral_transfer import certified_light
from scripts import s3_field_passbands as P


def test_specification_units_and_line_roundtrip():
    cfg = yaml.safe_load(P.CONFIG.read_text())
    rows = P.windows(cfg)
    assert [row["edges_nm"] for row in rows] == [["1282", "1331"], ["1668", "1755"]]
    for row in rows:
        x, y = map(F, row["edges_nm"])
        assert y - x == F(row["width_nm"])
        for line, interval in row["redshift"].items():
            wavelength_nm = F(cfg["vacuum_angstrom"][line]) / 10
            assert [wavelength_nm * (1 + F(z)) for z in interval] == [x, y]


def test_passband_union_handles_nested_and_overlapping_ranges():
    cfg = dict(detector_average_half_power_um={"d": ["5", "6"], "b": ["2", "3"],
                                               "a": ["1", "4"], "c": ["3", "5"]},
               vacuum_angstrom={"line": "1"})
    assert P.windows(cfg) == []
    cfg["detector_average_half_power_um"]["c"] = ["2", "2"]
    with pytest.raises(ValueError):
        P.windows(cfg)


def test_signed_witnesses_enclose_all_response_corners():
    # A measures a mixture and a contaminant. Subtraction needs opposite
    # extremes of the contaminant's response in the two inequalities.
    matrix = [[(1, 2), (1, 3)], [(0, 0), (1, 1)]]
    target = [(1, 1), (0, 0)]
    y = [(5, 7), (1, 2)]
    kw = dict(response=matrix, target=target, measurements=y,
              lower=[F(1, 2), F(-3, 2)], upper=[1, -1])
    lo, hi = certified_light(**kw)
    assert (lo, hi) == (F(-1, 2), 6)
    for a, b, signal, other in product((1, 2), (1, 3), *y):
        x = F(signal - b * other, a)
        if x >= 0:
            assert lo <= x <= hi
    for bad in [dict(upper=[1, -2]), dict(lower=[F(1, 2), -1])]:
        with pytest.raises(ValueError, match="witness"):
            certified_light(**(kw | bad))


def test_wavelength_unconstrained_in_one_band_can_be_constrained_by_another():
    kw = dict(response=[[(0, 1)]], target=[(1, 2)], measurements=[(0, 1)],
              lower=[0], upper=[10**20])
    with pytest.raises(ValueError, match="upper witness"):
        certified_light(**kw)
    kw.update(response=[[(0, 1)], [(1, 1)]], measurements=[(0, 1), (1, 2)],
              lower=[0, 1], upper=[0, 2])
    assert certified_light(**kw) == (1, 4)


@pytest.mark.parametrize("bad", [
    dict(response=[]), dict(response=[[(-1, 1), (0, 0)]]), dict(lower=[1, 2]),
    dict(measurements=[]), dict(upper=[1.0]), dict(lower=[True]),
    dict(target=[(2, 1)]), dict(target=[(0, 2)]), dict(measurements=[(4, 3)]),
    dict(target=[(None, 1)]), dict(response=[[(1, 0)]]),
])
def test_reject_invalid_or_unsupported_inputs(bad):
    kw = dict(response=[[(1, 1)]], target=[(1, 1)], measurements=[(1, 1)],
              lower=[1], upper=[1])
    with pytest.raises((ValueError, TypeError)):
        certified_light(**(kw | bad))
