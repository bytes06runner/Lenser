"""Deterministic algebra and sentinel unit controls, no experimental data."""
from fractions import Fraction
from unittest.mock import patch

import numpy as np
import pytest

from lenser import d471_numerics as n, d471_status as s


@pytest.mark.parametrize("rows,inner,cols", [(1, 3, 2), (4, 0, 3), (0, 4, 1), (2, 7, 0)])
def test_scalar_reference(rows, inner, cols):
    left = np.arange(rows*inner, dtype=float).reshape(rows, inner)
    right = np.arange(cols*inner, dtype=float).reshape(cols, inner).T
    result, bound = n.scalar_product(left, right)
    assert result.shape == (rows, cols)
    for i, j in np.ndindex(result.shape):
        assert result[i, j] == sum(Fraction(x)*Fraction(y) for x, y in zip(left[i], right[:, j]))
    assert np.array_equal(result, bound)


def test_scalar_cancellation_and_mutation():
    a, b = np.array([1.e16, 1., -1.e16]), np.ones(3)
    ref, bound = n.scalar_product(a, b)
    assert float(ref) == 1 and float(bound) > 1.e16
    with pytest.raises(ArithmeticError):
        n.compare(0., ref, bound, 3, True)
    with pytest.raises(ArithmeticError):
        n.compare(1.5, np.array(1.), np.array(2.), 3, False)


@pytest.mark.parametrize("x", [np.nan, np.inf, -np.inf])
def test_detect_invalid_input_and_output(x):
    panel = n.Panel()
    for side in (0, 1):
        operands = [np.ones(3), np.ones(3)]
        operands[side][0] = x
        with pytest.raises(FloatingPointError):
            panel.dot("trial", *operands)
    with pytest.raises(FloatingPointError):
        n.compare(x, np.array(0.), np.array(1.), 1, False)
    assert not panel.records


def test_operator_sentinel_does_not_mask_other_errors():
    old = s.arc_null.operators
    with patch.object(s.arc_null, "measure", side_effect=ValueError("wrong path")):
        with pytest.raises(ValueError, match="wrong path"):
            s.entered({}, {}, {})
    assert s.arc_null.operators is old


def test_accepted_nonattempt_vs_failed_attempt():
    good = {"status": 0}
    assert s.entered(dict(start_status=[2, 2, 2], source_fit=dict(status=[], params=[]),
                          detector_fit=dict(status=[])), good, good)
    assert not s.entered(s.joint_record(2, ("source", 1), 0), good, good)
    assert not s.entered(s.joint_record(2), good, {"status": 1})
    assert not s.entered(s.joint_record(2), {"status": 1}, good)
