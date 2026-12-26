import numpy as np
import pytest

from scripts import s3_arc_lens_factors as M


def test_template_and_covariance_have_independent_owners():
    base,h = np.array([5.,7.]),np.array([2.,-1.])
    fits = [(np.array([1.,0.]),np.eye(2),np.diag([1.,2.])),
            (np.array([0.,2.]),np.array([[1.,2.],[3.,0.]]),np.array([[4.,1.],[1.,1.]]))]
    out = M.project(fits,base,h)
    assert set(out)=={'II','CI','IC','CC'}
    for (t,w),v in out.items():
        template = fits['CI'.index(t)][1]
        inv = np.linalg.inv(fits['CI'.index(w)][2])
        parts = np.array([[4.,7.],[5.,5.],[2.,-1.]])
        np.testing.assert_allclose(v['q'],parts@inv@template,atol=1e-12)
        np.testing.assert_allclose(v['energy'],np.diag(template.T@inv@template))


def test_reject_bad_filters():
    for cov in (np.array([[1.,1.],[0.,2.]]),np.diag([1.,-1.])):
        with pytest.raises((ValueError,np.linalg.LinAlgError)):
            M.project([(np.zeros(2),np.eye(2),cov)]*2,np.zeros(2),np.ones(2))
    with pytest.raises(ValueError):
        M.path(-1)


def test_normalize_each_cross_after_pooling_draws():
    from scripts import s3_arc_lens_factors_report as R
    draws = [{'cells':{k:dict(q=np.full((3,2),val),energy=[val*val,4.])
                       for k in M.CELLS}} for val in (1.,3.)]
    z = R.average(draws)
    np.testing.assert_allclose(z[:,:,0],2/np.sqrt(5))
    np.testing.assert_allclose(z[:,:,1],1.)
    np.testing.assert_array_equal(z,R.average(draws[::-1]))
    draws[0]['cells']['CI']['energy'][1] = 0
    with pytest.raises(ValueError):
        R.average(draws)


def test_all_pattern_weight_crosses_share_one_control():
    from scripts import s3_arc_lens_factors_report as R
    z = np.arange(36.).reshape(4,3,3)
    x,parts = R.maps(z)
    for i,k in enumerate(('II','CI','IC','CC')):
        np.testing.assert_array_equal(x['H'+k],z[i,2])
        for j,p in enumerate('CI'):
            np.testing.assert_array_equal(x[p+k],z[i,j]+z[i,2])
            np.testing.assert_array_equal(parts[p+k][2],z[3,0])


def test_effects_include_zero_rival_switch_and_ties():
    from scripts import s3_arc_lens_factors_report as R
    x = np.array([[-1.,-2.,-3.],[4.,4.,1.],[1.,0.,3.],[6.,0.,1.]])
    signed,mag,squares = R.metrics(x,0)
    # Reopened gaps -1, 0, -2, 5.
    np.testing.assert_allclose(signed,[1,7,-1,5,6,4,2])
    np.testing.assert_allclose(mag,abs(signed))
    np.testing.assert_allclose(squares[5],2*np.var((x[1]-x[0]+x[3]-x[2])/2,ddof=1))
    assert R.winners(mag)=='WTT'
    assert R.winners(np.ones(7))=='???'
    with pytest.raises(ValueError):
        R.metrics(x,-1)


def test_galaxies_have_equal_weight_despite_unequal_site_counts():
    from scripts import s3_arc_lens_factors_report as R
    def row(g,t):
        return dict(galaxy=g,j=0,scores={n:{'I'+cell:np.array([v,0.])
                    for cell,v in zip(M.CELLS,[0.,t,0.,t])} for n in R.PAIRS})
    signed,mag,grid = R.aggregate([row(1,1.),row(1,-1.),row(2,3.)],'I')
    np.testing.assert_allclose([signed[5],mag[5],grid[5]],[1.5,2.,np.sqrt(5)])


def test_grid_contrasts_ignore_trial_independent_map_offsets():
    from scripts import s3_arc_lens_factors_report as R
    maps = np.array([[1.,3.,2.],[3.,2.,1.],[4.,7.,2.],[2.,1.,0.]])
    shifted = maps+np.array([11.,1.,-3.,7.])[:,None]
    rms2 = R.metrics(maps,0)[2]
    np.testing.assert_allclose(rms2,R.metrics(shifted,0)[2])
    effect = ((maps[2]-maps[0])+(maps[3]-maps[1]))/2
    contrasts = [x-y for i,x in enumerate(effect) for y in effect[i+1:]]
    np.testing.assert_allclose(rms2[6],np.mean(np.square(contrasts)))
