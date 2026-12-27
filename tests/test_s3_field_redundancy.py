import numpy as np
import pytest
from scripts import s3_field_redundancy as R


def example(split=False):
    frames,edge,t = {},{},{}
    for side in [0,1]:
        for band in "jh":
            for i in range(2):
                k = (side,band,i)
                frames[k] = ("x",side,band, i if split else 0)
                edge[k] = np.array([3., .4 if i else 4.])
                t[k] = 100.*(side+1)
    return frames,edge,t


def test_redundant_but_relies_on_neighbours():
    data = example(True)
    row = R.match(*data,["x"],"jh",1,2)
    assert (row["once"],row["both_bands"],row["within_visit"]) == (2,1,0)
    assert row["balance"]["x"]["ratios"]["j"] == [.5]*3
    assert R.match(*example(),["x"],"jh",1,2)["within_visit"] == 1


def test_missing_period_band_and_invalid_duration():
    frames,edge,t = example()
    del frames[1,"j",1]
    row = R.match(frames,edge,t,["x"],"jh",0,2)
    assert row["any_band"] == 2 and row["within_visit"] == row["both_bands"] == 0
    assert row["balance"]["x"]["ratios"]["h"] is None
    t[0,"j",0] = np.nan
    with pytest.raises(ValueError):
        R.match(frames,edge,t,["x"],"jh",0,2)
