import numpy as np
import pytest

from scripts import s3_arc_lens_null as N


def test_inverse_metric_constrained_minimum():
    k = np.array([[3.,.2,.5],[.2,2.,.1],[.5,.1,1.]])
    t = np.eye(3)
    d = np.array([1.,-2.,1.])
    u = N.project(t,k,d)
    w = np.linalg.solve(k,u)
    for i in range(t.shape[1]):
        a = np.stack([t[:,i],d])
        system = np.block([[k,a.T],[a,np.zeros((2,2))]])
        optimum = np.linalg.solve(system,[0.,0.,0.,1.,0.])[:3]
        np.testing.assert_allclose(optimum,w[:,i]/w[i,i])
    np.testing.assert_allclose(N.project(t,k,-d*1e-260),u)
    np.testing.assert_array_equal(N.project(t,k,d*0),t)


def test_degenerate_direction_or_bad_inputs():
    with pytest.raises(ValueError,match='degenerate'):
        N.project(np.eye(2),np.eye(2),np.array([0.,1.]))
    with pytest.raises(ValueError):
        N.project(np.eye(2),np.eye(2),np.array([np.nan,1.]))
    with pytest.raises(ValueError):
        N.project(np.eye(2),np.array([[1.,.3],[.1,1.]]),np.ones(2))


def test_projection_ignores_truth_split_and_disagreement_amplitude():
    e = np.array([True,False,False])
    op = np.array([[1.],[2.]])
    bank = np.array([[1.,0.],[2.,0.],[2.,1.]])
    fit = dict(models={'Cubic':(op,np.eye(2))},mu=np.array([2.,3.]),bank=bank)
    def measure(y,s):
        held = np.column_stack([y,y-s,s])
        return N.compare(y,held,fit,np.array([1.]),e,~e)
    x = np.array([5.,2.])
    a,b,c = measure(x,x),measure(x,x/2),measure(x+3,x)
    for key in ('observed','energy'):
        np.testing.assert_allclose(a['Null'][key],b['Null'][key])
        np.testing.assert_allclose(a['Null'][key],c['Null'][key])
    assert a['Native']['observed']!=c['Native']['observed']
    assert a['Null']['q']!=b['Null']['q']


def test_information_sums_not_mean_of_ratios():
    from scripts.s3_arc_lens_null_report import information
    pair = [dict(Native=dict(energy=[1.,b]),Null=dict(energy=[.5,1.])) for b in (1.,4.)]
    low,frac = information(pair)
    assert low==.25
    np.testing.assert_allclose(frac,[.5,.4])
    pair[0]['Null']['energy'][0]=2.
    with pytest.raises(ValueError):
        information(pair)


def test_gate_slot_reuses_null_and_never_the_prior_pool():
    from scripts.s3_arc_lens_null_report import for_screen
    row = dict(Native={'gap':-2},Pool={'gap':3},Null={'gap':-1},delta=[1])
    item = for_screen({'a':row})['a']
    assert item['Pool'] is row['Null'] and item['Native'] is row['Native']
    assert row['Pool']['gap']==3
