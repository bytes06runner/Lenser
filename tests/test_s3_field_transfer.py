import numpy as np
import pytest
from scripts import s3_field_transfer as X


def test_repeated_filter_and_omitted_visit():
    strict = np.array([True, True, False])
    def visit(v,b):
        return (dict(root="iaaa"+v+"abq",program=2,band=b),np.ones(3,bool))
    rows = [visit("01","j"),visit("02","j"),visit("03","h"),visit("04","h")]
    pairs = [dict(a=[2,"01"],b=[2,"02"],band="j"),dict(a=[2,"03"],b=[2,"04"],band="h")]
    res = X.compare(strict,["j"],rows,pairs,set())
    assert res["compatible"] == dict(single=2,backup=0,paired=2)
    assert res["other_band_pairs"] == 2 and res["paired_before_internal"] == 3
    assert res["without_program"] == {"2":0}
    with pytest.raises(ValueError):
        X.compare(strict,["j"],rows,pairs,{"iaaa02abq"})
    wrong = X.compare(strict,["k"],rows,pairs,set())
    assert wrong["compatible"] == dict(single=0,backup=0,paired=0)


def test_no_pooling_visits_or_blocks():
    two = np.array([2,2])
    v = {("a",0,"x"):{"j":two}, ("a",0,"y"):{"h":two}, ("a",1,"z"):{"j":two,"h":two},
         ("b",0,"w"):{"j":two,"h":two}}
    assert not X.internal(v,["a","b"],["j","h"],2).any()
    v["a",0,"x"]["h"] = np.array([2,1])
    assert X.internal(v,["a","b"],["j","h"],2).tolist() == [True,False]
