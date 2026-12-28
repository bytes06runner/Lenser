"""D-454. Exhaust the possibilities of small integer rosters, without science data."""
from itertools import combinations, product

import pytest

from scripts.s3_field_capacity_report import bounds


def subsets(elements, count):
    return [set(items) for items in combinations(elements, count)]


def test_marginal_bounds_against_every_intersection_and_selection():
    # Distinct row names. By symmetry deblended rows may be the first in each field.
    a, b = set(range(3)), set(range(3, 5))
    for da, db, pa, pb in product(range(4), range(3), range(4), range(3)):
        fields = {"a": (len(a), da, pa), "b": (len(b), db, pb)}
        flagged = set(sorted(a)[:da] + sorted(b)[:db])
        pairs = [x | y for x in subsets(a, pa) for y in subsets(b, pb)]
        for k in range(1, len(a | b) + 1):
            picks = subsets(a | b, k)
            expected = dict(
                by_field={"a": min(len(p & a) for p in picks), "b": min(len(p & b) for p in picks)},
                without_bit=len((a | b) - flagged),
                need_bit=min(len(p & flagged) for p in picks),
                overlap_cap=max(len(r & flagged) for r in pairs),
                need_beyond=min(len((p & flagged) - r) for p in picks for r in pairs),
            )
            assert bounds(k, fields) == expected


@pytest.mark.parametrize("k, row", [
    (0, (3, 0, 0)), (True, (1, 0, 0)), (3, (2, 2, 2)), (2, (2, 3, 0)),
    (1, (3, 0, 4)), (1, (2, -1, 0)), (1, (2, 0, -1)), (1, (2, 0, 1.5)),
])
def test_invalid_capacity(k, row):
    with pytest.raises(ValueError):
        bounds(k, {"a": row})


@pytest.mark.parametrize("change", ["pin", "phot", "digest", "total", "warning", "margin", "assigned"])
def test_reject_mismatched_records(change):
    from scripts.s3_field_capacity_report import optical, validate

    empty = dict(qualified_ids=[])
    base = dict(**empty, design=dict(required=2))
    phot = dict(**base, counts={"A": {"bright": 3}}, upper_bound=3)
    cfg = dict(parent=optical.PIN, photometry_sha256="p")
    row = dict(histogram={"0": 1, "1": 1, "3": 1}, bright=3, warnings={"2": 1})
    flags = dict(**empty, bright=3, required=2, matching_radius_arcsec=None, fields={"A": row})
    ledger = dict(**empty, required=2, fields={"A": {"roster": 3}})
    visits = {"0": {"compatible": {"paired": 1}}}
    coverage = dict(**empty, fields={"A": visits})
    tc = dict(roster="f")
    args = (base, phot, cfg, flags, tc, ledger, coverage, "p", "f", [0])
    assert validate(*args) == (2, {"A": (3, 1, {"0": 1})}, ["0"])
    record, key, value = {
        "pin": (cfg, "parent", "changed"),
        "phot": (cfg, "photometry_sha256", "changed"),
        "digest": (tc, "roster", "changed"),
        "total": (row, "bright", 2),
        "warning": (row["warnings"], "2", 2),
        "margin": (coverage["fields"], "A", {}),
        "assigned": (flags, "qualified_ids", ["unexpected"]),
    }[change]
    record[key] = value
    with pytest.raises(ValueError):
        validate(*args)
