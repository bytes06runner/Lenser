import pytest
from scripts.s3_arc_common_bound import winners,safe_control


def test_intermediate_winner_and_point_tie():
    assert list(winners([2,0,1.5],[0,2,1.5]))==[0,1,2]
    assert list(winners([2,0,1],[0,2,1]))==[0,1]
    assert list(winners([2,2],[1,1]))==[]
    assert list(winners([2,1],[2,2]))==[0]
    with pytest.raises(ValueError):
        list(winners([2,1],[1]))


def test_narrow_open_interval_and_tied_control():
    assert list(winners([2,0,1+2**-52],[0,2,1+2**-52]))==[0,1,2]
    assert safe_control([1,0],[1,100])
    assert not safe_control([1,1],[0,2])
    assert safe_control([1,1],[0,1])
