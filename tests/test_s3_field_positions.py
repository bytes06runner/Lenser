import pytest
from scripts import s3_field_positions as P


def test_alignment_and_precision():
    d = {1:["10.045","12.444","0.002","2.1","1"],2:["20","14","359.99999","0.0","0"]}
    p = {2:["20","14","0.00004","0.0","1"],1:["10.0","12.4","0.002","2.1","1"]}
    t = P.compare(d,p)
    assert t["identical_sky"] == t["identical_xy"] == 1
    assert t["outside_xy"] == 0 and t["outside_sky"] == t["flag_differences"] == 1
    assert t["sky_arcsec"][-1] == pytest.approx(.18)
    with pytest.raises(ValueError,match="ID sets"):
        P.compare(d,{1:p[1]})


def test_shape_columns_do_not_count_as_errors():
    lines = ["# id x y", "# 1 NUMBER","# 2 X_IMAGE","# 3 Y_IMAGE","# 4 CXX_IMAGE",
             "# 5 X_WORLD","# 6 Y_WORLD","# 7 FLUXERR_APER","# 10 FLAGS","# 11 CLASS_STAR"]
    names, keys = P.detection_schema(lines)
    assert not any(n.startswith("ERR") for n in names)
    assert P.parse(["1 2 3 4 5 6 7 8 9 0 1"], names, keys)[1][-1] == "0"
    with pytest.raises(ValueError,match="ambiguous"):
        P.detection_schema(lines+["# 6 ERRX2_IMAGE"])


def test_duplicate_and_invalid_data():
    with pytest.raises(ValueError,match="duplicate"):
        P.parse(["1 0","1 2"],["id","x"],["id","x"])
    for bad in ("nan","91"):
        with pytest.raises(ValueError,match="invalid"):
            P.values({3:["2","1","2",bad,"0"]},[3])


def test_format_comparison_separates_binary_conversion():
    d = {1:["1.0","0.0","215.2223857","53.0041862","1"]}
    p = {1:["1.0","0.0","215.22238159","53.00418472","1"]}
    assert P.formatting_mismatches(d,p,True) == [0,0,0,0]
    assert P.formatting_mismatches(d,p,False) == [0,0,1,1]
