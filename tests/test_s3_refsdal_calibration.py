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
