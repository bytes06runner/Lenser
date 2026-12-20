from fractions import Fraction as Q
from scripts.s3_arc_margin import inspect, feasible, interval, margins


def test_unique_wins_exclude_point_and_line_of_ties():
    assert not feasible([(0,1,0),(0,-1,0)])
    assert not feasible([(0,0,0)])
    assert not feasible([(-1,1,0)])
    assert not feasible([(1,-1,-1),(-1,1,1)])


def test_interior_without_any_corner_or_diagonal():
    flags,r = inspect([(-1,4,0),(1,-2,0),(-2,0,3),(4,0,-5)])
    assert flags == [False]*7+[True] and r is None
    assert interval([(-1,4,0),(1,-2,0)],(0,0),(1,1))==(Q(1,4),Q(1,2))


def test_energy_sign_and_signal_margin():
    lines = margins(dict(terms=[[4,1],[1,5],[0,-1]],energy=[1,5]),1)
    assert lines==[(2,-3,-1)]
    flags,r = inspect(lines)
    assert flags==[True,True,False,False,True,False,True,True] and r==Q(1,2)
