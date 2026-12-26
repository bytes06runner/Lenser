import numpy as np
import pytest

from scripts import s3_arc_lens_freeze_report as F


def test_prediction_and_filter_ownership():
    z = np.arange(12.).reshape(3,2,2)
    c,x = F.maps(z)
    np.testing.assert_array_equal(c,[0,1])
    for name,expected in dict(CC=[8,10],CI=[12,14],IC=[12,14],II=[16,18]).items():
        np.testing.assert_array_equal(x[name],expected)
    z[2,0] += 7
    _,y = F.maps(z)
    for k in F.NAMES:
        np.testing.assert_array_equal(y[k]-x[k],7 if k.endswith('C') else 0)
    with pytest.raises(ValueError):
        F.maps(z[:2])


@pytest.mark.parametrize('d,x,contrast,cost',[
    ([3,2,1],[4,1,4],2,3),
    ([3,2,2],[3,1,3],0,1),
    ([2,-2,-1],[-1,1,0],-3,1),
    ([1,0,-1],[1,-2,-1],1,1)])
def test_rival_switch(d,x,contrast,cost):
    np.testing.assert_allclose(F.contrast(d,x,0),[contrast,cost])


def test_repeated_and_control_checks():
    def score(win):
        return dict(near=win,region=True,above=False)
    def arm(win):
        return dict(CC=score(win),II=score(False),HC=score(True))
    pairs = [[arm(True),arm(False)],[arm(True),arm(True)]]
    assert F.compare(pairs,'CC')==['3/4','1/2','4/4','0/4','3/4','0/4','0/4','1/4']
    assert F.compare(pairs,'HC')[3]=='N/A'


def test_all_maps_before_coordinate_loader(monkeypatch):
    called = []
    def prepared():
        called.append('maps')
        return {}
    def labels():
        assert called==['maps']
        raise RuntimeError('label boundary')
    monkeypatch.setattr(F,'build',prepared)
    monkeypatch.setattr(F.C,'read',labels)
    with pytest.raises(RuntimeError,match='label boundary'):
        F.report()
