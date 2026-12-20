import numpy as np
import pytest
from scripts import s3_arc_sector_split as S


def test_signed_increments_and_closure():
    c = dict(held=[1,3],residual=[[0,2,4],[1,2,3]])
    i = dict(held=[1,3],residual=[[2,3,3],[4,7,8]],direct=[2,-1])
    np.testing.assert_array_equal(S.split(c,i),[5,1,-4,-4,-7])
    assert S.ratio(np.zeros(5)) is None
    with pytest.raises(ValueError):
        S.split(c,dict(i,held=[3,1]))
