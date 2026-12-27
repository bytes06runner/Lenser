import pytest

from scripts import s3_fields as M


def test_hours_negative_minutes_and_overlap():
    assert M.degrees("12:30:00", True) == pytest.approx(187.5)
    assert M.degrees("-00:12:00", False) == pytest.approx(-.2)
    with pytest.raises(ValueError):
        M.degrees("05:60:00", False)
    assert M.separation({"a":[359.9, 0], "b":[.1, 0]}, .2)["a / b"] < 0


def test_cannot_pass_mutual_overlap_or_changed_parent(monkeypatch):
    settings = {"centres": {x:["02:00:00", "-00:12:00"] for x in ("AEGIS", "GOODS-N", "UDS")}}
    prior = dict(clear=False, metadata_sha256={}, parent="p", design={}, candidate_radius_deg=.1,
                 packed=12, outside_k1=0)
    data = dict(prior, clear=True, fields={})
    monkeypatch.setattr(M.F, "ledger", lambda cfg: data)
    assert not M.screen(settings, {}, prior)["passing_caps"]
    data["metadata_sha256"] = {"file":"changed"}
    with pytest.raises(ValueError, match="changed parent"):
        M.screen(settings, {}, prior)
