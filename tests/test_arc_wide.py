import numpy as np
from scripts import s3_arc_wide_report as W


def test_ranking_omits_all_replicas_of_each_galaxy():
    scores = np.array([[0.,1.],[2.,2.],[1.,1.],[3.,2.]])
    draws = [[0,0,2,3],[0,1,2,3],[1,3,1,3]]
    counts = np.array([np.bincount(x,minlength=4) for x in draws])
    actual = W.paired_ranks(scores,counts)
    expected = [np.mean([float(scores[i,1]>scores[j,0])+.5*(scores[i,1]==scores[j,0])
                         for i in x for j in x if i!=j]) for x in draws]
    np.testing.assert_allclose(actual,expected)


def test_width_is_the_only_change_and_every_group_is_retained():
    parent = W.D.B.plan()['config']
    child = W.D.plan(0)['config']
    assert child==dict(parent,nodes=2*parent['nodes']-1)
    run = dict(rows=list(range(child['cal_groups']+child['groups'])))
    cal = W.D.subset(run,child,0)
    assert cal==run['rows'][:child['cal_groups']]
    groups = [i for j in range(1,W.D.PARTS+1) for i in W.D.subset(run,child,j)]
    assert sorted(groups)==run['rows'][child['cal_groups']:]
