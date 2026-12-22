import numpy as np
import pytest

from scripts import s3_arc_refit_blend_report as B


@pytest.mark.parametrize('x,margin,verdict', [
    ([[2, 3, 0], [2, 0, 3]], .5, 'possible'),
    ([[1, 3, 0], [1, 0, 3]], -.5, 'blocked'),
    ([[1, 2, 0], [1, 0, 2]], 0., 'boundary'),
    ([[-1, -2], [-3, -5]], -1., 'blocked'),
    ([[0, -1], [0, -1]], 0., 'boundary'),
    ([[2, -1]], 2., 'possible'),
])
def test_simplex(x, margin, verdict):
    lo, hi, label, w, p = B.bound(x, 0)
    assert label == verdict
    np.testing.assert_allclose([lo, hi], margin, atol=1e-10)
    np.testing.assert_allclose([w.sum(), p.sum()], 1.)
    assert min(w) >= 0 and min(p) >= 0
    np.testing.assert_allclose(B.bound(np.array(x)[::-1, ::-1], len(x[0])-1)[:2],
                               margin, atol=1e-10)


@pytest.mark.parametrize('x,j', [([[0]], 0), ([[1,np.nan]], 0), ([[2,1]], 2), ([],0)])
def test_bad_map(x, j):
    with pytest.raises(ValueError):
        B.bound(x,j)


def test_swap_is_not_a_symmetry_of_truth_assisted_optimum_weights():
    def point(a, b):
        return np.array([[a, b], [0., 0.], [0., 0.]])
    ref = {'AA': point(-1, 2), 'BB': point(-1, 2),
           'AB': point(3, 0), 'BA': point(-5, 2)}
    row = dict(j=0, refits={'injected': {e: ref for e in B.P.ENDS},
                            'control': {e: {k:point(0,0) for k in ref} for e in B.P.ENDS}})
    out = B.bounds(row, 'full')
    assert out['all'][1][2] == 'possible'
    assert out['symmetric all'][1][2] == 'blocked'
    assert out['matched'][1][2] == 'blocked'


def test_binding_includes_all_ties_and_zero():
    assert B.binding([[0, 0, 0, -1]], 1, np.array([1.])) == '0, zero, 2'
