"""D-450. Exact small operators, no observational inputs."""
from fractions import Fraction as F
from itertools import product

import numpy as np
import pytest

from lenser.spatial_spectra import check_coordinate
from scripts import s3_field_spectroscopy as S


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def check(rows, total, moment):
    result = check_coordinate(response=rows, total=total, moment=moment)
    if result.constant is not None:
        assert [x * result.constant for x in total] == list(moment)
    elif result.collision is None:
        for target, coefficients in [(total, result.total_weights), (moment, result.moment_weights)]:
            assert [dot(coefficients, column) for column in zip(*rows)] == list(target)
    else:
        a, b = result.collision
        assert min(a + b) >= 0 and min(dot(total, a), dot(total, b)) > 0
        assert all(dot(row, a) == dot(row, b) for row in rows)
        assert dot(moment, a)*dot(total, b) != dot(moment, b)*dot(total, a)
    return result


def test_total_only_misses_asymmetry_but_symmetric_blur_can_preserve_it():
    t, m = [1, 1, 1], [-1, 0, 1]
    assert check([t], t, m).collision
    assert check([m], t, m).collision  # unknown denominator, baseline centroid zero
    # Coarse samples keep total and first moment without recovering all pixels.
    rows = [[1, F(1, 2), 0], [0, F(1, 2), 1]]
    assert check(rows, t, m).moment_weights == (-1, 1)
    assert check(rows[:1], t, m).collision


def test_integrated_pair_can_hide_component_positions():
    rows = [[1, 0, 1, 0], [0, 1, 0, 1]]
    assert check(rows, [1]*4, [0, 1, 0, 1]).collision is None
    assert check(rows, [1, 1, 0, 0], [0, 1, 0, 0]).collision
    assert check([[0, 0]], [0, 2], [0, -1]).constant == F(-1, 2)


def test_all_small_binary_designs_against_independent_rank():
    t, m = [1, 2, 1], [-2, 0, 1]
    for flat in product(range(2), repeat=9):
        rows = [flat[i:i+3] for i in range(0, 9, 3)]
        out = check(rows, t, m)
        assert (out.collision is None) == (
            np.linalg.matrix_rank(rows) == np.linalg.matrix_rank(rows + [t, m]))


def test_near_singular_is_exact_but_amplifies_errors():
    eps = F(1, 10**20)
    out = check([[1, 1], [1, 1 + eps]], [1, 1], [0, 1])
    assert out.moment_weights == (-1/eps, 1/eps)


@pytest.mark.parametrize("rows,t,m", [
    ([], [1], [1]), ([[1]], [0], [2]), ([[1]], [-1], [0]),
    ([[True]], [1], [1]), ([[1]], [1], [0.5]), ([[1], []], [1], [1]),
    ([[1]], [1], []),
])
def test_invalid_inputs(rows, t, m):
    with pytest.raises((TypeError, ValueError)):
        check_coordinate(response=rows, total=t, moment=m)


def test_margin_sign_and_print_precision():
    assert S.margins((2, 4), (1, 5)) == (1, 1)
    assert S.margins((2, 4), (3, 4)) == (-1, 0)
    assert S.example(F(100), "1.00") == (F("199.5"), 200, F("200.5"))
    assert S.example(F(100), "1.0") == (195, 200, 205)
    with pytest.raises(ValueError):
        S.margins((2, 4), (1, 1))


def test_missing_light_bound_against_pixel_extrema():
    from lenser.centroid_reference import Pixel, centroid_box
    from lenser.spatial_spectra import missing_light_shift_bound

    # Either direction can attain the bound. No sign or flux-ratio assumption.
    for low, high, reach in product([1, 4], [0, F(1, 3), 5], [F(1, 2), 3]):
        radius = missing_light_shift_bound(captured_floor=low, missing_ceiling=high,
                                           reach=reach)
        for offset in (-reach, reach):
            x, _ = centroid_box((Pixel(0, 0, low, low+1), Pixel(offset, 0, 0, high)))
            assert max(abs(x.lower), abs(x.upper)) == radius
    assert missing_light_shift_bound(captured_floor=1, missing_ceiling=5, reach=0) == 0
    for low, high, reach in [(0, 1, 1), (1, -1, 1), (1, 1, -1), (1, True, 1)]:
        with pytest.raises((ValueError, TypeError)):
            missing_light_shift_bound(captured_floor=low, missing_ceiling=high, reach=reach)
