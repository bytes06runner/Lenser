"""D-468. Synthetic edge cases without access to any observatory data."""
from math import atan, degrees, pi

import pytest

from scripts import s3_refsdal_ob2 as S


def test_eso_header_key_and_completion():
    body = "ARCFILE = &#x27;test.fits&#x27; / id\nHIERARCH ESO SEQ AG XCEN = 31.5 / position\n"
    assert S.header(body + "END\n", "test")["SEQ AG XCEN"] == "31.5"
    with pytest.raises(ValueError, match="incomplete"):
        S.header(body, "test")
    with pytest.raises(ValueError, match="wrong header"):
        S.header(body + "END\n", "other")


def test_tangent_signs_and_slit_angle():
    assert S.sky_offset(1 / 3600, 0, (0, 0), 0) == [0, 1]
    assert S.sky_offset(0, 1 / 3600, (0, 0), 90) == [0, -1]
    assert S.sky_offset(0, 1 / 3600, (0, 0), 45) == pytest.approx(
        [2**-0.5, -2**-0.5], abs=1e-5)
    assert S.centre({"ra_hms": "12:30:00", "dec_dms": "-00:30:00"}) == (187.5, -0.5)
    with pytest.raises(ValueError, match="outside"):
        S.sky_offset(180, 0, (0, 0), 0)


def test_slit_pixel_is_not_the_crpix():
    h = {"CTYPE1": "RA---TAN", "CTYPE2": "DEC--TAN", "CRVAL1": 10, "CRVAL2": 0,
         "CD1_1": 0, "CD1_2": -1, "CD2_1": 1, "CD2_2": 0, "CRPIX1": 2, "CRPIX2": 2,
         "SEQ AG XCEN": 2, "SEQ AG YCEN": 3}
    assert S.acq_radec(h) == pytest.approx((10 - degrees(atan(pi / 180)), 0))
    assert S.acq_radec(h, index_shift=1)[1] > 0
    with pytest.raises(ValueError, match="WCS"):
        S.acq_radec({**h, "CTYPE2": "LINEAR"})


XML = """<association category="SCI_SLIT_NOD_VIS" type="main"
                      mode="Raw2Raw" complete="true" certified="true">
 <mainFiles><file name="A"/><file name="B"/></mainFiles>
 <associatedFiles>
  <association category="ACQ_IMAGE" type="auxiliary" complete="true" certified="false">
   <mainFiles><file name="image"/></mainFiles>
   <associatedFiles>
    <association category="OTHER" type="main" complete="true" certified="true">
     <mainFiles><file name="nested"/></mainFiles>
    </association>
   </associatedFiles>
  </association>
 </associatedFiles>
</association>"""


def test_ancestors_are_not_direct_and_auxiliary_is_not_certified():
    a = S.association(XML, "A", "Raw2Raw")
    assert a["direct"] == {"ACQ_IMAGE": ["image"]}
    assert a["dependencies"] == ["image", "nested"]
    assert ["ACQ_IMAGE", "auxiliary", "true", "false", ""] in a["flags"]


@pytest.mark.parametrize("xml,key,mode", [
    (XML, "other", "Raw2Raw"), (XML, "A", "Raw2Master"),
    (XML.replace('name="B"', 'name="A"'), "A", "Raw2Raw"),
    (XML.replace('complete="true"', 'complete="false"'), "A", "Raw2Raw"),
    (XML.replace('category="OTHER"', 'category="OTHER" match="extended"'), "B", "Raw2Raw"),
    (XML.replace('certified="true"', 'certified="false"'), "B", "Raw2Raw"),
])
def test_reject_wrong_or_unresolved_associations(xml, key, mode):
    with pytest.raises(ValueError):
        S.association(xml, key, mode)


def archived_inputs():
    doc = S.F.read_results(S.OUT)
    return doc["provenance"]["config"], doc["results"]["metadata"], doc["results"]["measurements"]


def test_archived_projection_replays_and_preserves_node_types():
    cfg, w, expected = archived_inputs()
    assert S.measure(cfg, w) == expected
    for pair in expected["pairs"]:
        for k in pair:
            for mode in S.MODES:
                assert set(w["trees"][k][mode]["main"]) == set(pair)
                assert set(w["trees"][k][mode]["direct"]["ACQ_IMAGE"]) == set(expected["acquisition"])


@pytest.mark.parametrize("change", ["drop", "cross", "position", "standard", "nod", "day"])
def test_decisive_parent_or_geometry_mismatch_stops_replay(change):
    cfg, w, m = archived_inputs()
    key, other = (p[0] for p in m["pairs"])
    if change == "drop":
        del w["frames"][key]
    if change == "cross":
        w["trees"][key]["Raw2Raw"] = w["trees"][other]["Raw2Raw"]
    if change == "position":
        w["frames"][key]["ra_pnt"] = "0"
    if change == "standard":
        w["response_raw"].pop()
    if change == "nod":
        w["frames"][key]["header"]["SEQ CUMOFF Y"] = "0"
    if change == "day":
        w["frames"][other]["header"]["OBS START"] = w["frames"][other]["date_obs"]
    with pytest.raises(ValueError):
        S.measure(cfg, w)
