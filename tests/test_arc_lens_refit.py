import numpy as np
import pytest

from scripts import s3_arc_lens_refit_report as M


def test_prediction_first_and_filter_first_reverse():
    ctrl = np.array([[1.,2.],[2.,3.],[3.,0.],[5.,-1.]])
    d = M.changes(ctrl)
    np.testing.assert_allclose(d,[[0.,0.],[-1.,-1.],[-2.,2.],[-4.,3.]])
    np.testing.assert_allclose(M.P.split(*d)[0],-M.P.split(*M.changes(ctrl[::-1]))[0])
    with pytest.raises(ValueError):
        M.changes(ctrl[:-1])


def test_nested_paths_and_wrong_outer_owner():
    g = np.array([[2.,3.,0.,4.],[1.,4.,6.,7.]])
    outer = M.P.split(1.,2.,7.,4.)
    result = M.nested(g,outer)
    np.testing.assert_allclose(result[1,0],[2.5,-.5])
    np.testing.assert_allclose(result[2,0],[2.,4.])
    np.testing.assert_allclose(result[0,0],[2.25,1.75])
    with pytest.raises(AssertionError):
        M.nested(g[::-1],outer)


def test_repeated_wins_and_reversals():
    def d(a,b):
        return {'cells':[[dict(near=a),dict(near=b)]]}
    pairs = [[d(True,False),d(False,True)],[d(True,True),d(True,True)]]
    assert M.transitions(pairs,0,1)==('3/4','1/2','1/4','1/4')


def test_geometry_join_before_comparison(monkeypatch):
    rows = [{'site':'example'}]
    monkeypatch.setattr(M.L,'prepare',lambda:({},()))
    monkeypatch.setattr(M.X,'records',lambda:rows)
    monkeypatch.setattr(M.G,'locations',lambda r:r[0].update(d=np.array([0.,1.])))
    def prior():
        np.testing.assert_array_equal(rows[0]['d'],[0.,1.])
        return [],{},()
    monkeypatch.setattr(M.L,'inputs',prior)
    with pytest.raises(ValueError,match='roster mismatch'):
        M.inputs()
