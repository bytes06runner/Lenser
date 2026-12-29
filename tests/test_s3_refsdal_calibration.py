"""Read only synthetic metadata or immutable public records for D-470."""

import math
import pytest

pytest.importorskip("astropy")
from scripts import s3_refsdal_calibration as S


@pytest.mark.parametrize("pa,q", [(0, 90), (123, -57), (10, 45), (42, 312)])
def test_project_by_cartesian_dot_product(pa, q):
    def direction(angle):
        a = math.radians(angle)
        return math.sin(a), math.cos(a)

    expected = sum(x * y for x, y in zip(direction(pa + 90), direction(q), strict=True))
    assert S.projection(pa, q) == pytest.approx(expected)


def test_no_data_requires_explicit_service_response():
    assert S.qc_rows("<b>INFO</b> <i>No Data Available</i>\n<br>") == []
    for s in ("", "No Data Available", "!arm\n!--\nNIR\n", "!arm!id\n!--\nVIS\n"):
        with pytest.raises(ValueError):
            S.qc_rows(s)


def test_variable_slots_and_duplicate_masters():
    h = {}
    for i, category in enumerate(sorted(S.CATEGORIES), 17):
        h[f"PRO REC2 CAL{i} CATG"] = category
        h[f"PRO REC2 CAL{i} NAME"] = category + ".fits"
        h[f"PRO REC2 CAL{i} DATAMD5"] = str(i)
    assert set(S.calrefs(h, "PRO REC2")) == S.CATEGORIES
    h["PRO REC2 CAL50 CATG"] = h["PRO REC2 CAL17 CATG"]
    with pytest.raises(ValueError, match="duplicate"):
        S.calrefs(h, "PRO REC2")


@pytest.fixture(scope="module")
def records():
    from scripts import s3_refsdal_calibration_report as R

    return R.verify()


def test_public_trace_and_signed_projections(records):
    _, a, d = records
    assert d["voltage_equal"] and not d["shift_equal"]
    assert d["unique_logs"] == 1
    assert d["used_lamps"] == [d["common_lamp"]]
    assert len({n["first"] for n in d["products"].values()}) == len(S.parent.verify()[2]["pairs"])
    for r in d["nods"].values():
        p = math.radians(r["pa_deg"])
        for angle, x in zip(r["q_deg"], r["cross"], strict=True):
            q = math.radians(angle)
            assert x == pytest.approx(math.sin(q) * math.cos(p) - math.cos(q) * math.sin(p))
    # The corresponding lamp voltage need not apply to the sky measurement.
    assert len({a["raw"][k]["INS TILT2 AFCX"] for k in d["nods"]}) > 1


@pytest.mark.parametrize(
    "case",
    [
        "filter",
        "missing_visit",
        "night_log",
        "tap",
        "lamp",
        "flats",
        "nod",
        "attachments",
        "checksum",
        "response",
        "qc",
        "extra",
        "manual",
        "axes",
    ],
)
def test_incomplete_or_misjoined_evidence_fails_closed(records, case):
    from copy import deepcopy

    c, original, d = records
    a = deepcopy(original)
    k = min(d["nods"])
    recipe = next(iter(a["products"][min(a["products"])]["recipes"].values()))
    if case == "filter":
        a["raw"][min(a["filters"])]["INS FILT1 ID"] = "different"
    elif case == "missing_visit":
        removed = [i for i, r in a["filters"].items() if r["ob_id"] != str(c["ob_id"])]
        assert removed
        for i in removed:
            del a["filters"][i], a["raw"][i]
    elif case == "night_log":
        a["logs"][k]["filters"].clear()
    elif case == "tap":
        a["receipts"]["filters.csv"]["request"]["params"]["QUERY"] += " AND 1=0"
    elif case == "lamp":
        a["raw"][d["common_lamp"]]["INS OPTI2 NAME"] = "PIN"
        a["instrument"][d["common_lamp"]]["ins_opti2_name"] = "PIN"
    elif case == "flats":
        h = next(r for r in a["masters"].values() if "FLAT_SLIT_VIS" in r["parents"].values())
        h["raw"] = [d["common_lamp"]]
        h["parents"] = {d["common_lamp"]: "AFC_ATT_VIS"}
    elif case == "nod":
        recipe["raw"][0] = max(d["nods"])
    elif case == "attachments":
        a["files"].clear()
        a["summaries"].clear()
        a["products"] = {i: r for i, r in a["products"].items() if "axes" not in r}
    elif case == "checksum":
        next(iter(recipe["masters"].values()))[1] = "changed"
    elif case == "response":
        next(iter(a["response"].values()))["DATAMD5"] = "changed"
    elif case == "qc":
        a["qc"]["public"]["rows"][0]["proc_scheme"] = "other"
    elif case == "extra":
        a["qc"]["sci"]["rows"].append({"arcfile": k + ".fits"})
    elif case == "manual":
        recipe["parameters"]["localize-slit-position"] = "different"
    elif case == "axes":
        next(h for h in a["products"].values() if "axes" in h)["axes"].reverse()
    with pytest.raises(ValueError):
        S.measure(a)


@pytest.mark.parametrize("case", ["drop_flats", "substitute", "empty", "mresponse", "flex"])
def test_reader_checks_complete_ancestry_against_parent(records, case):
    from copy import deepcopy
    from scripts import s3_refsdal_calibration_report as R

    _, original, data = records
    a, d = deepcopy((original, data))
    response = next(iter(a["response"].values()))
    if case == "drop_flats":
        order = next(h for h in a["masters"].values() if h["PRO CATG"] == "ORDER_TAB_AFC_SLIT_VIS")
        order.update(raw=[d["common_lamp"]], parents={d["common_lamp"]: "AFC_ATT_VIS"}, combined=1)
    elif case in ("empty", "substitute"):
        raw = [] if case == "empty" else [d["common_lamp"]]
        response.update(raw=raw, combined=len(raw), parents={k: "OBJECT_SLIT_NOD_VIS" for k in raw})
    elif case == "mresponse":
        r = next(
            r
            for h in a["products"].values()
            for r in h["recipes"].values()
            if r["response"][0].startswith("MRESPONSE_")
        )
        r["response"][1] = "unrelated.fits"
    elif case == "flex":
        d["common_lamp"] = max(d["lamps"])
    with pytest.raises(ValueError):
        R.verify_lineage(a, d)


@pytest.mark.parametrize("substitute", [False, True])
def test_flat_subset_must_be_exact_even_if_other_flats_are_in_the_pool(records, substitute):
    from copy import deepcopy
    from scripts import s3_refsdal_calibration_report as R

    _, a, d = deepcopy(records)
    _, w, m, _ = S.parent.verify()
    order = next(h for h in a["masters"].values() if h["PRO CATG"] == "ORDER_TAB_AFC_SLIT_VIS")
    pool = set(w["trees"][min(m["vis"])]["Raw2Raw"]["direct"]["FLAT_SLIT_VIS"])
    replacement = min(pool - set(order["parents"]))
    order["parents"].pop(min(pool & set(order["parents"])))
    if substitute:
        order["parents"][replacement] = "FLAT_SLIT_VIS"
    order["raw"] = sorted(order["parents"])
    order["combined"] = len(order["raw"])
    with pytest.raises(ValueError, match="changed historical parent list"):
        R.verify_lineage(a, d)


def test_adjacent_float_only_for_recomputed_sine():
    from copy import deepcopy
    from scripts import s3_refsdal_calibration_report as R

    saved = {"nods": {"x": {"cross": [0.75, -0.25], "pa_deg": 1.5}}, "filter": "z"}
    actual = deepcopy(saved)
    cross = actual["nods"]["x"]["cross"]
    cross[0] = math.nextafter(cross[0], math.inf)
    cross[1] = math.nextafter(cross[1], -math.inf)
    R.check_replay(actual, saved)
    assert actual != saved
    bad = deepcopy(actual)
    bad["nods"]["x"]["pa_deg"] = math.nextafter(1.5, 0)
    with pytest.raises(ValueError, match="calibration replay"):
        R.check_replay(bad, saved)
    for value in (math.nextafter(cross[0], math.inf), math.nan, math.inf, -0.75):
        cross[0] = value
        with pytest.raises(ValueError, match="projection replay"):
            R.check_replay(actual, saved)


def test_archived_sine_independent_decimal_expansion(records):
    # Verify both implementations against the same binary64 radian arguments.
    from decimal import Decimal, localcontext

    _, _, d = records
    with localcontext() as ctx:
        ctx.prec = 75
        for r in d["nods"].values():
            for q, old in zip(r["q_deg"], r["cross"], strict=True):
                t = Decimal.from_float(math.radians(q - r["pa_deg"]))
                assert abs(t) < 2
                expanded = sum(
                    (-1) ** j * t ** (2 * j + 1) / Decimal(math.factorial(2 * j + 1))
                    for j in range(34)
                )
                expected = float(expanded)
                for x in (old, S.projection(r["pa_deg"], q)):
                    assert x == expected or math.nextafter(x, expected) == expected
