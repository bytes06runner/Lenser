import numpy as np
import pytest
from scripts import s3_field_epochs as D


def test_within_block_and_filter_only():
    full = np.ones(2,bool)
    x = {("a",0,"j"):full, ("b",1,"j"):full, ("a",1,"h"):full}
    assert not D.pairs(x, "ab", "jh", 2)[1].any()
    x["a",1,"j"] = full
    x["a",0,"h"] = np.array([True,False])
    x["b",0,"j"] = full
    _, hit, both = D.pairs(x, "ab", "jh", 2)
    assert hit.tolist() == [True,True] and both.tolist() == [True,False]


def test_clearance():
    p = D.A.unit_vectors([[0,0],[0.9999,0],[2,0]])
    for poly in ["359 -1 1 -1 1 1 359 1","359 1 1 1 1 -1 359 -1"]:
        m = D.clearance("polygon "+poly,p)
        assert m[0] == pytest.approx(3600)
        assert m[1] == pytest.approx(.36)
        assert m[2] < 0


def test_visit_failure_replacement_and_loss(monkeypatch):
    cfg = dict(fields={"x":dict(program=1, failed=["aa"], replacements={"aa":"bb"},
                                 blocks={"p":[10,30]})}, sets={"p":["cc dd","bb"]},
               window_fraction=.25, bands=["j","h"], margins_arcsec=[0,1], absent_in_extract={"x":[]})
    rows = {"ixxx"+v+"00q":dict(proposal_id="1",energy_bandpassName="j",time_bounds_upper=t+1,
                                position_bounds="polygon 359 -1 1 -1 1 1 359 1")
            for v,t in (("aa",30),("bb",30),("cc",10),("dd",10))}
    monkeypatch.setattr(D.E, "instrument_check", lambda r:r["time_bounds_upper"]-1)
    out = D.audit(rows,"x",cfg,[[0,0],[.9999,0]])
    assert out["excluded"] == ["ixxxaa00q"]
    assert out["margins"]["0"]["loss_by_visit"] == {"bb":2,"cc":0,"dd":0}
    assert out["margins"]["1"]["any_band"] == 1
    rows["ixxxbb00q"]["time_bounds_upper"] = 12
    with pytest.raises(ValueError,match="window"):
        D.schedule(rows,"x",cfg)
    rows.pop("ixxxbb00q")
    with pytest.raises(ValueError,match="incomplete"):
        D.schedule(rows,"x",cfg)
