import numpy as np
import pytest

from scripts import s3_field_exposures as E


def test_wrap_order_and_bounds():
    p = E.A.unit_vectors([[0, 0], [0, 1], [359, -1], [3, 0], [180, 0]])
    for poly in ["359 -1 1 -1 1 1 359 1", "359 1 1 1 1 -1 359 -1"]:
        assert E.inside("polygon "+poly, p).tolist() == [True, True, True, False, False]
    for poly in ("polygon 0 1", "polygon 0 1 1 1 0 2 1 2", "polygon 1 1 1 1 1 2 0 2"):
        with pytest.raises(ValueError):
            E.inside(poly, p)


def pair(root, program, band="F125W", start=57023):
    kw = f"OBSTYPE=IMAGING|DETECTOR=IR|FILTER={band}|EXPSTART={start}|EXPEND={start+.01}|EXPTIME=800"
    row = dict(observationID=root, instrument_name="WFC3/IR", algorithm_name="exposure",
               energy_bandpassName=band, proposal_id=str(program), quality_flag="", requirements_flag="",
               instrument_keywords=kw, time_bounds_lower=str(start), time_bounds_upper=str(start+.01),
               time_exposure="800", position_bounds="polygon 0 0 1 0 1 1 0 1")
    return [dict(row, productID=root+"-"+k) for k in ("CALIBRATED", "RAW_STANDARD")]


def test_failed_metadata_checks():
    x, y = pair("iabcdexyq", 12)
    for rows in ([x], [x,y,y], [x,dict(y,proposal_id="9")], [x,dict(y,energy_bandpassName="F160W")]):
        with pytest.raises(ValueError):
            E.exposures(rows, "WFC3/IR")
    for row in (dict(x, time_bounds_upper="nan"), dict(x, time_exposure="100"), dict(x, quality_flag="junk")):
        with pytest.raises(ValueError):
            E.instrument_check(row)


def test_no_repeat_from_products_or_filters_and_union_veto():
    cfg = dict(instrument="WFC3/IR", publication_year=2014,
               parents={"a":{"F125W":[1]}, "b":{"F160W":[2]}})
    points = E.A.unit_vectors([[.5,.5], [3,3]])
    rows = (pair("iaaa01xyq", 1, "F160W") + pair("ibbb01xyq", 2)
            + pair("iccc01abq", 3, start=57022) + pair("iddd01abq", 4)
            + pair("iddd01cdq", 4, "F160W") + pair("iddd01efq", 4))
    d = E.audit(rows, points, cfg)
    assert d["parent_veto"] == 2
    assert d["primary"] == dict(exposures=3, sets=1, covered=1, repeated=0, same_band=0)
    assert d["all_dates"]["same_band"] == 1
    rows += pair("iddd02abq", 4, "F160W")
    assert E.audit(rows, points, cfg)["primary"]["same_band"] == 1


def test_different_bands_in_two_sets():
    entries = [(dict(program=1, root="iaaa0"+k+"abq",band=k),np.array([True, False])) for k in ("1","2")]
    r = E.coverage(entries, 2)
    assert r["repeated"] == 1 and r["same_band"] == 0
    assert not any(E.coverage([], 2).values())


def test_visit_windows_reject_same_time_and_missing_parent():
    from scripts.s3_field_visit_check import check_pairs, windows
    html = """Visit Status Report for HST 4
    <tr><td>01</td><td><a>Archived</a></td><td>target</td><td>WFC3/IR<br></td>
    <td>1</td><td>Jan 1, 2015 00:00:00</td><td>Jan 1, 2015 00:20:00</td></tr>"""
    times = windows(html,4)
    times[4,"02"] = times[4,"01"]
    pts = E.A.unit_vectors([[.5,.5]])
    data = E.exposures(pair("iddd01abq",4)+pair("iddd02abq",4),"WFC3/IR")
    ledger = [dict(root=k,program=4,band="F125W",centres=1,start_mjd=57023) for k in data]
    assert check_pairs(ledger,data,pts,times)["verified"] == 0
    del times[4,"02"]
    assert check_pairs(ledger,data,pts,times)["outside_check"] == ["iddd02abq"]
    times.update(windows(html.replace(">01<",">02<").replace("Jan 1,", "Jan 2,"),4))
    data["iddd02abq"] = pair("iddd02abq",4,start=57024)[0]
    ledger[1]["start_mjd"] += 1
    assert check_pairs(ledger,data,pts,times)["verified"] == 1
