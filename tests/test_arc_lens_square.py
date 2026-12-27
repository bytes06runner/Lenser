from fractions import Fraction as Q

import pytest

from scripts import s3_arc_lens_square_report as S


def trial(a,b,e=((1,1),(1,1))):
    return tuple(tuple(tuple(map(Q,x)) for x in v) for v in ((a,b),e))


def status(pair,**kw):
    return S.summarize(S.search(pair,0,**kw))[0]


def test_mixed_corner_can_win_when_shared_strength_cannot():
    x = trial((0,2),(2,0))
    y = trial((1,2),(1,2))
    assert status([x,y])=='Possible'
    for a in (Q(0),Q(1,2),Q(1)):
        p,q = S.projections([x,y],(a,a))
        assert S.C.clipped_square(p)<=S.C.clipped_square(q)


def test_zero_rival_and_inconclusive():
    negative = trial((-1,0),(-1,0))
    t = trial((1,2),(1,2))
    assert status([negative,t])=='Excluded'
    assert status([t,trial((5,6),(5,6))])=='Excluded'
    assert status([t,t],limit=1)=='Unresolved'
    with pytest.raises(ValueError):
        S.summarize([('Zero',2,None,None)])


def test_variable_energy_needs_bisection():
    x = trial((2,8),(2,2),((2,8),(2,2)))
    y = trial((3,9),(3,3),((3,9),(3,3)))
    assert status([x,y],limit=0)=='Unresolved'
    assert status([x,y])=='Excluded'
    with pytest.raises(ValueError):
        S.triple_check([(2,1)]*4,[(1,1)]*4)
    with pytest.raises(ValueError):
        S.triple_check([(2,1)]*4,[(-3,1)]*4)
    with pytest.raises(ValueError):
        status([x,trial((1,1),(1,1),((0,1),(0,1)))])


def test_witness_inside_square_with_losing_corners():
    center = trial((2,2),(2,2))
    left = trial((5,-3),(0,0))
    right = trial((-3,5),(0,0))
    assert status([center,left,right],limit=0)=='Possible'


def test_singular_limit_matches_exact_projection():
    # d=(1,0), t=(1,2), unit baseline covariance and y=(3,4).
    # Adding variance 3 or 1 along d gives strengths 3/4 and 1/2.
    q,e = S.projections([trial((11,8),(11,8),((5,4),(5,4)))],(Q(3,4),Q(1,2)))[0]
    assert q==8+Q(3,2)*(Q(1,4)+Q(1,2))
    assert e==4+Q(1,2)*(Q(1,4)+Q(1,2))


def test_concave_check_handles_shared_motion_without_subdivision():
    x = trial((1,6),(1,6))
    y = trial((2,7),(2,7))
    assert status([x,y],limit=0)=='Unresolved'
    assert S.corner_certificate([x,y],0)==('Rival',1)
    assert S.corner_certificate([y,x],0)==('Unknown',None)
    assert S.corner_certificate([trial((-1,0),(0,0)),y],0)==('Zero',None)
