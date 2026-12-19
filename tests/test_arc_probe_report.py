import numpy as np
import pytest

from scripts.s3_arc_probe_report import margin_bounds


def test_fit_uncertainty_can_change_winner_and_margin():
    rows = [dict(profiled=2.,gap=.1),dict(profiled=1.,gap=2.),dict(profiled=2.5,gap=.2)]
    lo,hi,stable = margin_bounds(rows,[True,True,False])
    assert (lo,hi)==pytest.approx((-.7,.5))
    assert not stable
    rows[1]['gap']=0.
    assert margin_bounds(rows,np.array([1,1,0]))[-1]
    with pytest.raises(ValueError):
        margin_bounds(rows,[False]*3)
