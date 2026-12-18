import numpy as np
from scipy import sparse
from scripts import s3_arc_search as B


def test_profile_with_source_penalty_matches_direct_minimum():
    rng = np.random.default_rng(21)
    a, t = rng.normal(size=(52,9)), rng.normal(size=(52,17))
    r, x = rng.normal(size=52), rng.normal(size=9)
    d = rng.normal(size=(12,9))
    d[:,-2:] = 0.
    g, h = B.arc_search.profiled(r, t, sparse.csr_matrix(a), sparse.csc_matrix(d.T@d), x)
    design = np.vstack([a,d])
    def cost(y):
        rhs = np.r_[y,-d@x]
        fit = design@np.linalg.lstsq(design, rhs, rcond=None)[0]
        return np.sum((rhs-fit)**2)/2
    for amplitude in (-1., 0., .5, 1.):
        changes = [cost(r)-cost(r-amplitude*v) for v in t.T]
        np.testing.assert_allclose(changes, amplitude*g-amplitude**2*h/2, atol=1.e-10)


def test_new_cohort_excludes_previous_galaxies():
    cfg = B.plan()['config']
    assert B.P.F.replay()[1]['rows'] in B.S.previous(cfg)


def test_calibration_uses_distribution_of_maxima():
    cfg = dict(cal_groups=4, calibration_flags=1)
    rows = [dict(fits=[dict(maps={name:[-i,i] for name in B.METHODS})]) for i in range(4)]
    assert B.lock(rows,cfg,np.eye(2)) == dict.fromkeys(B.METHODS, 2.)
