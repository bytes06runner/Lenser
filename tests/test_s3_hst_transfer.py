import numpy as np
import pytest

from scripts import s3_hst_transfer as T


def test_exact_review_even_on_ties_and_group_duplicates():
    tie = np.array([[.5,.4,.3],[.2,.1,.6]])
    batch = tie[[[0,1],[1,1]]]
    keep = T.select(np.ones_like(batch),batch,.5)
    np.testing.assert_array_equal(keep[0],tie<=.3)
    np.testing.assert_array_equal(keep.sum((1,2)),[3,3])


def test_transfer_and_score_independence(capsys):
    T.report()
    output = capsys.readouterr().out
    assert all(name in output for name in T.VIEWS)
    _,base,test = T.load()
    z,f = [np.array(test[k])[1,0] for k in ('logits','features')]
    scores = T.scores(z,f,base['fitted'])
    # No family, labels, position or dependence on other exposures.
    for key,other in T.scores(z[-1,::-1],f[-1,::-1],base['fitted']).items():
        np.testing.assert_allclose(scores[key][-1,::-1],other)
    z[0,0,0] = np.nan
    with pytest.raises(ValueError):
        T.scores(z,f,base['fitted'])


def test_overlapping_templates_forbidden(monkeypatch):
    read = T.read_results
    def fake(path):
        doc = read(path)
        if path==T.TRANSFER:
            groups = doc['results']['hashes']
            for view in groups[1]:
                view[0]['macro'] = groups[0][0][0]['macro']
        return doc
    monkeypatch.setattr(T,'read_results',fake)
    from lenser.hashing import LeakageError
    with pytest.raises(LeakageError):
        T.load()


def test_mix_and_within_sum_to_paired_difference():
    raw = dict(classes=np.array([2,2,2]),by_class=np.array([2,0,1]),accepted=6,errors=3)
    other = dict(classes=np.array([1,3,2]),accepted=6,errors=1)
    assert T.decompose(raw,other)==(-1.,-1.)
    raw['classes'][0]=0
    with pytest.raises(ValueError):
        T.decompose(raw,other)


def test_strict_increment_requires_more_than_a_tie():
    cfg,base,_ = T.load()
    z = np.array(base['logits'])[1,:,1,:3]
    f = np.array(base['features'])[1,:,1]
    _,rows = T.compare(z,f,base,cfg,cfg['seed']+1)
    rows['confidence']=rows['combined']
    assert not T.safeguards(rows,cfg,len(z))[0]['incremental']
    with pytest.raises(ValueError):
        T.scores(z,f,dict(base['fitted'],temperature=0.))
