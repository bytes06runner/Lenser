"""D-469 geometric tests use toy vectors, never observation pixels."""
import numpy as np
import pytest

pytest.importorskip("astropy")
from scripts import s3_refsdal_registration as S


def test_mu_alpha_star_and_annual_parallax_sign():
    # At high declination mu_alpha* already represents on-sky east motion.
    v = S.shift(0, 60, 10, 0, 6, -1, np.array([0, 1, 0]))
    assert np.rad2deg(v[1])*3_600_000 == pytest.approx(-16)
    assert np.linalg.norm(v) == pytest.approx(1)


def test_tan_convention_motionless_rows_stay_in_denominator_only():
    h = {"RADECSYS": "FK5", "EQUINOX": 2000, "CTYPE1": "RA---TAN", "CTYPE2": "DEC--TAN",
         "NAXIS1": 10, "NAXIS2": 20, "CRVAL1": 20, "CRVAL2": 0, "CRPIX1": 5, "CRPIX2": 10,
         "CD1_1": -1/3600, "CD1_2": 0, "CD2_1": 0, "CD2_2": 1/3600,
         "DATE-OBS": "2015-06-15T00:00:00", "EXPTIME": 5}
    r = dict(ra=20+2/3600, dec=3/3600, pmra="", pmdec="", parallax="", astrometric_params_solved=3)
    with S.iers.conf.set_temp("auto_download", False):
        t, p = S.project({1: r}, S.config(), h)
        assert t.endswith("02.500")
        assert not p["1"][0]
        assert p["1"][1:] == pytest.approx([3, 13, 2.5], abs=.04)
        with pytest.raises(ValueError, match="missing motion"):
            S.project({1: dict(r, astrometric_params_solved=31)}, S.config(), h)
        assert S.extent(h, S.SkyCoord(20, 0, unit="deg"), 0) == pytest.approx(
            np.hypot(5.5, 10.5), abs=.04)


def test_disjoint_triangles_and_boundary():
    triangle = [(1, 1), (-1, 1), (0, -1)]
    pts = {str(i): (True, x*size, y*size, 1)
           for i, (size, (x, y)) in enumerate(S.product((1, 2), triangle))}
    frames = dict(A=pts, B=pts.copy())
    slit = dict(A=[0, 0], B=[0, 0])
    assert S.geometry(frames, slit, 0)["partition"] == [["0", "1", "2"], ["3", "4", "5"]]
    # Check-star touching the padded boundary counts, a repeated fit star never suffices.
    frames["B"]["3"] = (True, 2, 2, -10)
    assert S.geometry(frames, slit, 0)["partition"] is None
    assert S.geometry(frames, slit, 10)["partition"]
    frames["B"]["3"] = (False, 2, 2, 1)
    result = S.geometry(frames, slit, 0)
    assert result["common_all"] == 6 and len(result["common_motion"]) == 5
    assert result["partition"] is None
    assert not S.enclosing([(0, 1), (0, -1), (1, 0)], [0, 1, 2])
    assert not S.enclosing([(0, 1), (0, -1), (0, 0)], [0, 1, 2])


def test_no_enclosure_in_second_view():
    frames = {k: {str(i): (True, i, i*i, 1) for i in range(6)} for k in "AB"}
    result = S.geometry(frames, dict(A=[1, 2], B=[-1, -1]), 0)
    assert result["shift_count_only"] and result["enclosing_triples"] == 0


def test_frozen_screen_and_single_input_tamper():
    from scripts import s3_refsdal_registration_report as R
    c, data, m = R.verify()
    assert m["screens"][-1]["partition"] is None
    # The common motion candidates cannot enclose the slit in either image.
    heads, _ = S.headers()
    for key, positions in m["pixels"].items():
        assert all(positions[i][1] > float(heads[key]["SEQ AG XCEN"])
                   for i in m["screens"][-1]["common_motion"])
    data["tables"]["async9_stars"]["csv"] += "\n"
    with pytest.raises(ValueError, match="receipt"):
        S.catalogue(data, c, heads[max(heads)])


def test_different_query_and_wrong_denominator_rejected():
    from scripts import s3_refsdal_registration_report as R
    c, r = R.R.verified(S.OUT, R.PIN)
    data = r["inputs"]
    heads, _ = S.headers()
    h = heads[max(heads)]
    item = data["tables"]["gavo_count"]
    item["csv"] = "nrows\r\n0\r\n"
    item["sha256"] = S.sha256(item["csv"].encode("ascii")).hexdigest()
    with pytest.raises(ValueError, match="reconcile"):
        S.catalogue(data, c, h)
    item["spec"]["params"]["QUERY"] += " "
    with pytest.raises(ValueError, match="unexpected Gaia request"):
        S.catalogue(data, c, h)
