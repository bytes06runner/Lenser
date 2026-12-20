import numpy as np
import pytest

from scripts import s3_arc_repeat_terms as M


def test_agreement_checks_direction_scale_and_undefined_maps():
    a = np.array([1., -1.])
    assert M.agreement([a, a]) == (1, 1)
    assert M.agreement([a, -a]) == (1, -1)
    assert M.agreement([a, 2*a])[1] == pytest.approx(.8)
    assert M.agreement([a, a*0])[1] == 0
    assert M.agreement([a*0, a*0]) == (0, None)
    with pytest.raises(ValueError):
        M.agreement([[np.nan], [1]])


def test_center_subtraction_and_opposite_stream():
    def entry(scores):
        zero = np.zeros_like(scores)
        return dict(grid=[[0], [1], [2]], arms={"x": dict(scores=scores)},
                    diagnostics={"x": dict(terms=[scores, zero, zero], energy=zero)})
    d, peaks, held = M.profiles([entry([4, 9, 7]), entry([-5, -6, 0])], "x")
    np.testing.assert_array_equal(peaks, [1, 2])
    np.testing.assert_array_equal(held, [-1, 3])
    h = M.at_proposals(d, peaks)
    np.testing.assert_array_equal(h[:, 0], held)
    lines = list(M.describe([(d, h)]))
    assert lines[0].endswith("1/2 | 1/1")
    assert "N/A | 0/1" in lines[1]
    assert lines[-1].endswith("1/2 | N/A")
