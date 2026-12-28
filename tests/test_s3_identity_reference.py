"""Synthetic observation keys only. No host catalogues or science data."""
import pytest

from scripts import s3_identity_magnus as extract
from scripts import s3_identity_reference as d


def test_observation_namespaces_and_transitive_links():
    edges = {"d": ["z"], "b": ["x"], "a": ["x"], "c": ["y"]}
    links = {"d": ["x"], "b": ["3", "2"], "a": ["1"], "c": ["2"]}
    assert d.groups(edges, links) == {"d": "d", "a": "a", "b": "a", "c": "a"}
    with pytest.raises(ValueError, match="incomplete"):
        d.groups(edges, {**links, "b": []})


def test_unique_reach_and_direct_edges_only():
    edges = {"A": ["1"], "B": ["2"], "C": ["3"], "D": ["4"], "E": ["5"]}
    links = {"A": ["6"], "B": ["6"], "C": ["7"], "D": ["8"], "E": ["9"]}
    tables = dict(hst={"1": ["10"], "2": ["11"], "3": ["11"], "4": ["22"], "5": ["20"]},
                  muse={"A": ["11"], "B": ["12"], "C": ["20(A)", "20(B)"],
                        "D": ["20(B)"], "E": ["21"]})
    mag = dict(cubes={"A": "X", "C": "Y", "missing": "Z"},
               acs_f814w={"X": ["11"], "Y": ["11"]})
    leads = {"one": dict(instrument="hst", proposals=["11"]),
             "two": dict(instrument="muse", proposals=["20", "99"])}
    refs = dict(magnus=mag, programmes=leads)
    out = d.measure(edges, links, 4, tables, refs)
    assert out["matches"]["A"]["exposures"] == []  # right block, wrong edge
    assert out["matches"]["C"]["exposures"] == ["3"]
    assert out["exact"] == ["A", "C"]
    assert out["paired"] == ["C"]
    assert out["reach"]["one"]["blocks"] == ["A", "C"]
    assert out["reach"]["two"]["keys"] == {"20": ["C", "D"], "99": []}
    assert out["hst_counts"]["11"] == 2
    assert out["programme_union"] == out["stricter_union"]
    assert out["union"] == ["A", "C", "D"]
    assert out["outside"] == ["E"]
    with pytest.raises(ValueError, match="component"):
        d.measure(edges, links, 5, tables, refs)
    refs["programmes"] = {}
    direct = d.measure(edges, links, 4, tables, refs)
    assert direct["union"] == ["A", "C"]
    assert direct["stricter_union"] == ["C"]
    del tables["hst"]["5"]
    with pytest.raises(ValueError, match="endpoint"):
        d.measure(edges, links, 4, tables, refs)


def test_multiple_proposals_duplicates_and_bad_rows():
    row = {"dp_id": "cube", "proposal_id": "2(B), 1, 2(B)"}
    assert d.proposals([row, row], "dp_id", {"cube"}) == {"cube": ["1", "2(B)"]}
    for bad in ("1", "1,"):
        with pytest.raises(ValueError, match="ambiguous"):
            d.proposals([row, dict(row, proposal_id=bad)], "dp_id", {"cube"})
    with pytest.raises(ValueError, match="missing"):
        d.proposals([row], "dp_id", {"other"})


def test_publication_layout_and_bandpass():
    def figure(anchor, rows):
        return ('<figure id="' + anchor + '"><table>' + "".join(
            "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>"
            for row in rows) + "</table></figure>")

    cubes = figure("S2.T1", [["Field", "ADP.a"], ["", "", "other", "", "", "citation"], ["", "ADP.b"]])
    hubble = figure("S3.T2", [["FIELD", "", "", camera, band, key, ""]
                               for camera, band, key in [("ACS/WFC", "F814W", "1"),
                                                         ("ACS/WFC", "F606W", "2"),
                                                         ("WFC3/UVIS", "F814W", "3")]])
    manifest = extract.keys((cubes + hubble).encode())
    assert manifest["cubes"] == {"ADP.a": "FIELD", "ADP.b": "FIELD"}
    assert manifest["acs_f814w"] == {"FIELD": ["1"]}
    with pytest.raises(ValueError, match="duplicate"):
        extract.keys((cubes + cubes + hubble).encode())
    with pytest.raises(ValueError, match="ambiguous"):
        extract.keys((cubes.replace("ADP.b", "ADP.a") + hubble).encode())
    bad = figure("S2.T1", [["Field", "ADP.a"], ["Other", "", "programme"]])
    with pytest.raises(ValueError, match="continuation"):
        extract.keys((bad + hubble).encode())
