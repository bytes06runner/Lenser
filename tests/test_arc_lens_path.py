from fractions import Fraction as Q

import pytest

from scripts import s3_arc_lens_path_report as M


def path(q,e,v,f):
    return ((Q(q),Q(e)),(Q(v),Q(f)))


def test_exact_interior_minimum_and_independent_enclosure():
    p = path(1,1,3,9)
    assert M.bounds(p)==(Q(3,4),1)
    M.verify(p,Q(3,4),True)
    with pytest.raises(ValueError):
        M.verify(p,Q(4,5),True)
    mixed = path(-5,1,1,4)
    assert M.bounds(mixed)==(0,Q(1,4))
    M.verify(mixed,Q(1,4),False)
    with pytest.raises(ValueError):
        M.verify(mixed,Q(1,5),False)


def test_blocker_switch_requires_subdivision():
    paths = [path(1,1,1,1),path(3,1,0,1),path(0,1,3,1)]
    status,pieces,gap,close = M.result(paths,0)
    assert status=='Excluded' and len(pieces)==2
    assert {p[2] for p in pieces}=={1,2}
    assert gap==pytest.approx(.5) and not close


def test_endpoint_interior_null_and_tied_cases():
    target = path(1,1,1,1)
    assert M.result([target,path(0,1,2,1)],0)[0]=='Possible'
    assert M.result([target,path(2,1,-1,1),path(-1,1,2,1)],0)[0]=='Possible'
    assert M.result([target,target],0)[0]=='Unresolved'
    z = M.result([path(-3,1,0,1),path(-1,4,-1,4)],0)
    assert z[0]=='Excluded' and z[1][0][0]=='Zero'
    with pytest.raises(ValueError):
        M.result([target,path(1,0,1,1)],0)


def test_close_and_mixed_partitions(monkeypatch):
    target = path(1,1,1,1)
    near = (Q(1)+Q(1,10**9),Q(1))
    status,_,_,close = M.result([target,(near,near)],0)
    assert status=='Excluded' and close
    paths = [path(-1,1,1,1),path(-1,1,5,1)]
    status,parts,_,_ = M.result(paths,0)
    assert status=='Excluded' and {p[0] for p in parts}=={'Rival','Zero'}
    monkeypatch.setattr(M,'MAX_DEPTH',0)
    assert M.result(paths,0)[0]=='Unresolved'
