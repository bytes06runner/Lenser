import numpy as np
from scripts.s3_arc_modes_report import events,eligible


def test_events_recalibrate_and_require_strict_exceedance():
    cal = np.array([1.,2.,3.,4.])
    ev = np.array([[[1.,4.],[2.,3.]],[[2.,0.],[6.,4.]]])
    near = np.array([[False,True],[False,True]])
    train = np.array([[0,1,2,3],[0,0,0,0]])
    test = np.array([[0,1],[1,0]])
    cuts,data = events(cal,ev,near,1,train,test)
    np.testing.assert_array_equal(cuts,[3.,1.])
    np.testing.assert_array_equal(data['hits'],[[0,0],[0,1]])
    np.testing.assert_array_equal(data['false'],[[1,0],[1,1]])
    assert not data['quiet'].any()
    assert not eligible([.1,0.,0.],0,0,.1)
    assert not eligible([.1,.1,.1],0,.01,.1)
    assert not eligible([.1,.1,.1],.2,.2,.1)
    assert eligible([.1,.1,.1],.1,.1,.1)


def test_disjoint_location_and_cut_failures():
    from scripts.s3_arc_modes_diagnose import breakdown
    maps = np.array([[4.,3.],[4.,5.],[3.,2.],[3.,4.]])
    near = np.tile([True,False],(4,1))
    np.testing.assert_array_equal(breakdown(maps,near,3.),np.eye(4,dtype=bool))


def test_margin_decomposes_changed_template_and_cut():
    from scripts.s3_arc_modes_margin import details
    d = details([3.,1.,2.],[2.,5.,4.],np.array([True,False,True]),np.array([4.,3.]))
    assert d['change']==-1. and d['reselect']==3. and d['threshold']==1.
    np.testing.assert_array_equal(d['excess'],[-1.,2.])
    assert not d['hit'].any()
