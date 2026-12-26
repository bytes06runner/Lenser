from fractions import Fraction as Q

import numpy as np
import pytest

from scripts import s3_arc_lens_bound_report as R


@pytest.mark.parametrize('pairs,lo,hi,verdict',[
    ([(1,0)],0,1,'yes'),
    ([(0,1),(1,-1)],0,1,'yes'),
    ([(-1,2),(3,-4)],Q(1,2),Q(3,4),'yes'),
    ([(-1,2),(1,-2)],Q(1,2),Q(1,2),'unresolved'),
    ([(0,0)],0,1,'unresolved'),
    ([(-1,0)],0,1,'no'),
    ([(-2,1)],2,1,'no'),
    ([(1,-3),(-1,2)],Q(1,2),Q(1,3),'no'),
])
def test_exact_intersection_and_dual(pairs,lo,hi,verdict):
    planes = [(Q(a),Q(b),str(i)) for i,(a,b) in enumerate(pairs)]
    iv = R.intersect(planes)
    assert iv[:2]==(lo,hi)
    assert R.verify(planes,iv)[0]==verdict
    if pairs[0]==(0,1):
        assert R.bound_row(planes)[0]=='(0, 1)'


def test_all_control_trials_and_tied_bounds():
    h = np.array([2.,1.,1.])
    m = np.array([0.,2.,2.])
    c = np.array([8.,1.,1.])
    def check(clear):
        return R.intersect(list(R.constraints(h,m,c,0,clear,'A')))
    assert check(False)[1:4]==(Q(1,2),[],['A rival 1','A rival 2'])
    assert check(True)[1:4]==(Q(1,4),[],['A control 0'])
    with pytest.raises(ValueError):
        list(R.constraints(h,m,c[:1],0,False,'A'))
