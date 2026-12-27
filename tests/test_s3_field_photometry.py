import hashlib

import pytest

from scripts import s3_field_photometry as T

CFG = T.yaml.safe_load(T.CONFIG.read_text())
HEADER = "# id ra dec use_phot star_flag near_star f_F814W e_F814W w_F814W"
GOOD = "1 0.1 1 1 0 0 10 1 1"


def test_cumulative_screen_and_ab_boundary():
    lines = [HEADER, GOOD, "2 50 0 1 0 0 12 1 1", "3 0 1 0 0 0 12 1 1",
             "4 0 1 1 1 0 12 1 1", "5 0 1 1 0 1 12 1 1", "6 0 1 1 0 0 -99 1 1",
             "7 0 1 1 0 0 12 nan 1", "8 0 1 1 0 0 12 1 0", "9 0 1 1 0 0 9.99 1 1"]
    assert T.count(lines, 9, [359.95, 1], .2, 10, CFG["flags"]) == dict(total=9, inside=8, galaxy=5,
                                                           valid_band=2, bright=1)


@pytest.mark.parametrize("lines,expected,reason", [
    ([HEADER, GOOD], 2, "incomplete table"),
    ([HEADER, GOOD, GOOD], 2, "duplicate object"),
    ([HEADER.replace("814", "775"), GOOD], 1, "missing columns"),
    ([GOOD], 1, "missing header"),
    ([HEADER, GOOD+" 1"], 1, "incomplete record"),
    ([HEADER, GOOD.replace("0.1", "nan")], 1, "sky metadata"),
    ([HEADER, GOOD, "2 0 1.5"], 2, "incomplete record"),
    ([HEADER, GOOD, HEADER], 1, "ambiguous"),
    ([HEADER, GOOD.replace("1 ", "0 ", 1)], 1, "invalid or duplicate"),
    ([HEADER, GOOD.replace("0 0 10", "3 0 10")], 1, "classification flag"),
])
def test_reject_bad_or_incomplete_catalogues(lines, expected, reason):
    with pytest.raises(ValueError, match=reason):
        T.count(lines, expected, [0, 1], 1, 10, CFG["flags"])


def test_manifest_scope_and_requirement():
    files = {k: dict(name=v["name"], url=T.source_url(k,v["name"]), size=1,
                     sha256="0"*64, rows=v["rows"], header_sha256="1"*64) for k,v in CFG["tables"].items()}
    meta = dict(release=CFG["release"], files=files)
    T.check_manifest(meta, CFG)
    files.pop("UDS")
    with pytest.raises(ValueError, match="scope"):
        T.check_manifest(meta, CFG)
    with pytest.raises(ValueError, match="scope"):
        T.validate_scope(dict(CFG, tables={}), {}, {})
    for n in (2, 3, 4):
        out = T.summarize({"one": dict(bright=n)}, dict(required=3))
        assert out["insufficient"] == (n < 3)
        assert out["qualified_ids"] == []


def test_table_bytes_and_redirect(tmp_path):
    p = tmp_path/"table"
    p.write_text(HEADER)
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    assert T.read_table(p, sha, len(HEADER)) == [HEADER]
    link = tmp_path/"alias"
    link.symlink_to(p)
    with pytest.raises(ValueError):
        T.read_table(link, sha, len(HEADER))
    p.write_text(GOOD)
    with pytest.raises(ValueError):
        T.read_table(p, sha, len(HEADER))


def test_full_layout_and_version_check():
    table = dict(name="example.cat", columns=11, flux_index=9)
    lines = ["# id x y ra dec use_phot star_flag near_star f_F814W e_F814W w_F814W",
             "# example.cat:", "1 4 5 0 1 1 0 0 10 1 1", "2 4 5 0 1 1 0 0 -99 1 1"]
    result = T.count(lines, 2, [0, 1], .2, 10, CFG["flags"], table)
    assert result["bright"] == result["missing_band"] == 1
    for bad in (dict(table, name="older.cat"), dict(table, flux_index=8), dict(table, columns=10)):
        with pytest.raises(ValueError, match="version|layout"):
            T.count(lines, 2, [0, 1], .2, 10, CFG["flags"], bad)
