import numpy as np
import pytest

from scripts import s3_arc_lens_response_report as M


def test_fixed_filter_uses_common_denominator_and_preserves_sign():
    q = np.array([[[2.,-1.],[1.,-3.]],[[4.,1.],[-2.,1.]]])
    y = q.copy()
    y[:,1] = [[1.,1.],[3.,-1.]]
    e = np.array([[1.,3.],[7.,5.]])
    maps = M.fixed_filter((q,e),(y,e))
    np.testing.assert_allclose(maps['H'],[1.5,0.])
    np.testing.assert_allclose(maps['HM'],[2.5,0.])
    np.testing.assert_allclose(maps['HP'],[.25,-.5])
    np.testing.assert_allclose(maps['F'],[1.25,-.5])
    with pytest.raises(AssertionError):
        M.fixed_filter((q,e),(y,e*2))
    y[0,0,0] += 1.
    with pytest.raises(AssertionError):
        M.fixed_filter((q,e),(y,e))
    with pytest.raises(ValueError):
        M.fixed_filter((q,e*0),(q,e*0))


def test_reopening_can_create_an_interaction():
    h = np.array([2.,1.,0.])
    m = np.array([0.,0.,3.])
    p = np.array([1.,0.,-2.])
    def gap(z):
        return z[0]-max(0.,*z[1:])
    scores = [h,h+m,h+p,h+m+p]
    paths = M.split(*map(gap,scores))
    np.testing.assert_allclose(paths,[[-1.,2.],[-2.,3.],[0.,1.]])
    effects = M.split(*(z[0] for z in scores))
    np.testing.assert_allclose(effects,[[0.,1.]]*3)


def test_parent_context_join(monkeypatch):
    rows = [dict(site='fixture')]
    raw,expected = {},{}
    for n in M.T.PAIRS:
        cells = raw['fixture',n] = {}
        for i,c in enumerate(M.T.CTX):
            predictions = {}
            parts = {}
            for l,k in enumerate(M.T.SUFFIX):
                signal = np.array([1.+i%4,2.+l])
                residual = np.array([float(i),float(l)])
                cells[c,k] = np.tile([signal,residual],(2,1,1)),np.ones((2,2))
                parts[k] = np.stack([signal,residual])
                predictions[k] = dict(full=signal+residual)
            expected['fixture',n,c] = dict(parts=parts,modes=predictions,
                                             control=np.array([7.,3.]))
    monkeypatch.setattr(M.U,'archive',lambda:raw)
    monkeypatch.setattr(M.T,'inputs',lambda:(rows,expected,{}))
    monkeypatch.setattr(M,'evaluate',lambda v,r,d,k:v)
    seen,out,filters = M.inputs()
    assert seen==rows and len(out)==len(filters)*len(M.T.PAIRS)
    for v in out.values():
        np.testing.assert_allclose(v['HP']-v['H'],[-4.,0.])



@pytest.mark.parametrize('peak,clear',[(1.,True),(2.,False),(3.,False)])
def test_ties_and_control_cut(peak,clear):
    r = dict(j=0,d=np.arange(3.),inside=np.array([True,False,False]))
    maps = dict(H=np.array([1.,1.,0.]),HM=np.array([1.,.5,0.]),
                HP=np.array([2.,1.,0.]),F=np.array([2.,.5,0.]))
    ref = dict(gap=1.5,direct=dict(gap=0.),clear=clear)
    d = dict(modes={'B':ref},control=np.array([peak,0.,0.]))
    z = M.evaluate(maps,r,d,'B')
    assert not z['pos']['H']['near'] and z['pos']['F']['near']
    assert z['clear']==clear
    ref['clear'] = not clear
    with pytest.raises(ValueError,match='control comparison'):
        M.evaluate(maps,r,d,'B')


def test_disk_pooling_and_mixed_leads():
    assert M.R.pooled([(1,[1.,3.]),(1,[4.,6.]),(2,[0.,0.])])==pytest.approx(1.75)
    assert M.W.stable({'M','P'})=='mixed'
    assert M.W.stable({'M','?'})=='mixed'
    assert M.W.stable({'P'})=='P'
