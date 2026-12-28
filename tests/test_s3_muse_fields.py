"""D-463 fixtures. No archives, pixels, or network calls."""
from copy import deepcopy

import pytest

from scripts import s3_muse_fields as m


def product(kind, key="j1234567q"):
    return dict(observationID=key, proposal_id="12345", instrument_name="ACS/WFC",
                algorithm_name="exposure", productID=key+"-"+kind,
                energy_bandpassName="F814W", time_exposure="100",
                position_bounds="polygon 2 1 3 1 3 2 2 2")


def test_double_product_is_single_exposure():
    rows = [product(k) for k in ("CALIBRATED", "RAW_STANDARD")]
    assert m.exposures(rows, 2) == {"j1234567q": "12345"}
    for broken in (rows[:-1], rows + rows, [rows[0], dict(rows[1], proposal_id="7")],
                   [rows[0], dict(rows[1], energy_bandpassName="F140W")]):
        with pytest.raises(ValueError):
            m.exposures(broken, len(broken))
    with pytest.raises(ValueError):
        m.exposures(rows, 3)


def test_membership_requires_transitive_closure():
    x = {"A": {"a": "1"}, "B": {"a": "1", "b": "2"}, "C": {"b": "2"},
         "D": {"c": "1"}, "E": {}}
    # Sharing a program alone is insufficient. Missing hits cannot be credited.
    assert m.components(x) == [["A", "B", "C"], ["D"]]
    bad = deepcopy(x)
    bad["C"]["b"] = "3"
    with pytest.raises(ValueError):
        m.components(bad)


def test_vetoes_and_sensitivity():
    rows = {"A": {"clear": True}, "B": {"clear": True}, "C": {"clear": False}}
    info = {"parent_galaxies": 12, "published_fields": 3}
    hits = {"A": {"a": "1"}, "B": {"a": "1"}}
    s = m.bound(info, rows, hits, 8)
    assert s["robust_cap"] == 2 and s["minimum_gap"] == 6
    assert s["stack_cap"] == 1 and s["distinct_exposures"] == 1
    assert m.bound(info, rows, dict(hits, B={}), 8)["robust_cap"] == 2
    with pytest.raises(ValueError):
        m.bound(info, rows, {"A": hits["A"]}, 8)
    with pytest.raises(ValueError):
        m.bound(info, rows, dict(hits, C={}), 8)


def test_duplicate_and_axis_check():
    info = dict(published_fields=2, fields=[["A","12:00:00","-30:00:00"],
                                           ["B","12:00:01","-30:00:00"]],
                cone_arcsec=60, side_arcmin=1, max_shift_arcsec=5)
    assert m.roster(info)["A"] == pytest.approx([180, -30])
    with pytest.raises(ValueError):
        m.roster(dict(info, cone_arcsec=42))
    with pytest.raises(ValueError):
        m.roster(dict(info, fields=info["fields"][:1]*2))


def test_tap_schema():
    assert m.read_csv(b"nrows\n0\n", True) == 0
    for raw in (b"nrows\n3", b"nrows\n0\n0\n", b"error\nfailed\n"):
        with pytest.raises(ValueError):
            m.read_csv(raw, True)


def test_stale_or_misfiled_result():
    m.check_pointing([2.1, 1.1], 60, product("CALIBRATED"))
    with pytest.raises(ValueError):
        m.check_pointing([180, 1.1], 60, product("CALIBRATED"))


def test_cache_binds_queries_even_with_no_rows(monkeypatch, tmp_path):
    field = {"center": [10, -30], "clear": True}
    info = {"cone_arcsec": 60}
    archive = {}
    for count, filename in ((False, "00_rows.csv"), (True, "00_count.csv")):
        header = ",".join(c.split(".")[-1] for c in m.COLS.split(","))
        blob = b"nrows\n0\n" if count else (header+"\n").encode()
        (tmp_path/filename).write_bytes(blob)
        archive[filename] = dict(field="A", query=m.query(field["center"], 60, count),
                                 bytes=len(blob), sha256=m.hashlib.sha256(blob).hexdigest())
    monkeypatch.setattr(m, "RAW", tmp_path)
    monkeypatch.setattr(m, "receipts", lambda: archive)
    assert m.snapshot({"A": field}, info)[0] == {"A": {}}
    with pytest.raises(ValueError, match="query"):
        m.snapshot({"A": dict(field, center=[10.07, -30])}, info)
    with pytest.raises(ValueError, match="query"):
        m.snapshot({"A": field}, dict(info, cone_arcsec=61))
    with pytest.raises(ValueError, match="field"):
        m.snapshot({"B": field}, info)
    (tmp_path/"00_count.csv").write_bytes(b"nrows\n1\n")
    with pytest.raises(ValueError, match="payload"):
        m.snapshot({"A": field}, info)
