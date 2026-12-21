import numpy as np
import pytest

from scripts import s3_arc_covariance as X


def test_split_preserves_singular_blocks_and_rejects_indefinite_or_asymmetric():
    var = np.array([2.,3.,4.])
    within = np.diag(var)+np.ones((3,3))
    total = within+np.diag([0.,0.,2.])
    blocks, _ = X.split(total,within,var)
    np.testing.assert_equal(blocks[1],np.ones((3,3)))
    np.testing.assert_equal(blocks[2],np.diag([0.,0.,2.]))
    with pytest.raises(ValueError):
        X.split(total,total+np.eye(3),var)
    with pytest.raises(ValueError):
        X.split(total,within+np.triu(np.ones((3,3))),var)
    with pytest.raises(ValueError):
        X.split(total,np.eye(3),var)


def test_hybrids_with_correlations_match_independent_solution_and_replay():
    rng = np.random.default_rng(193)
    blocks = []
    for i in range(2):
        u,v = rng.normal(size=(2,5,2))
        blocks.append([np.eye(5)*(1+i),u@u.T,v@v.T])
    contrasts = rng.normal(size=(2,5,4))
    contrasts[:,:,1] = 0
    r = rng.normal(size=(2,len(X.C.S.ARMS),5))
    q, conditions = X.project(blocks,contrasts,r)
    assert len(conditions)==8 and min(conditions)>=1.
    for k,code in enumerate(('AAA','AAB','ABA','ABB','BAA','BAB','BBA','BBB')):
        cov = sum(blocks[int(s=='B')][i] for i,s in enumerate(code))
        for p in range(2):
            direct = r @ np.linalg.lstsq(cov,contrasts[p],rcond=None)[0]
            np.testing.assert_allclose(q[k,p],direct,atol=1e-12)
    ref = dict(anchors=[dict(cells=[q[j,p,a] for p in range(2) for j in (0,-1)]) for a in range(2)])
    X.validate(q,ref)
    with pytest.raises(AssertionError):
        X.validate(q[:,::-1],ref)


@pytest.mark.parametrize('term,idx', [('M',1),('S',2),('L',3),('MS',4),('ML',5),('SL',6),('MSL',7)])
def test_effect_labels_and_interactions(term,idx):
    cells = np.array([3.+2.*np.prod([1 if key['MSL'.index(k)]=='A' else -1 for k in term])
                      for key in X.CODES])
    expected = np.zeros(8)
    expected[0],expected[idx] = 3.,2.
    np.testing.assert_allclose(X.effects(cells),expected)


def test_indefinite_hybrid_fails_without_repair():
    bad = [np.eye(2),np.zeros((2,2)),-2*np.eye(2)]
    with pytest.raises(np.linalg.LinAlgError):
        X.project([bad,bad],np.ones((2,2,1)),np.ones((2,1,2)))
