from itertools import product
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


def test_signed_change_effect_precedes_squaring():
    from scripts.s3_arc_covariance_report import analyze
    cells = np.zeros((8,2,2,len(X.C.S.ARMS),3))
    m = X.SIGNS[:,1,None,None,None]
    cells[:,:,:,X.C.S.ARMS.index('padded')] = 3*m
    cells[:,:,:,X.C.S.ARMS.index('rays')] = -m
    ref = dict(anchors=[dict(cells=[cells[j,p,a] for p in range(2) for j in (0,-1)]) for a in range(2)])
    values,energy = analyze(cells,ref)
    np.testing.assert_allclose(energy[:,:,1]-energy[:,:,0],-8)
    np.testing.assert_allclose(values[:,:,4,1],16)
    np.testing.assert_allclose(values[:,:,4,2:],0)


def test_reversal_exhaustive_intermediates_and_tolerance():
    from scripts.s3_arc_covariance_report import reversal
    base = np.ones(8)
    # A single component explains every path iff the sign is its binary split.
    for middle in product([-1,0,1],repeat=6):
        signs = np.array([-1,*middle,1])
        expected = 'mixed'
        for i,k in enumerate('MSL'):
            if np.array_equal(signs, -X.SIGNS[:,i+1]):
                expected = k
        assert reversal(base,base+signs)==expected
        assert reversal(base,base-signs)==expected
    assert reversal(base,base*2)=='same'
    assert reversal(base,base+np.finfo(float).eps)=='tie'


def test_omission_after_equal_disk_energy_average():
    from scripts.s3_arc_covariance_report import group, leader, ROWS
    sites = {}
    for p,a in product('AB',repeat=2):
        for d,s in enumerate([1.,1.,3.]):
            values = np.zeros((len(ROWS),8))
            values[:,0] = 100
            values[:,1] = s
            values[:,3] = 1.5
            sites[1,d,p,a] = values,np.ones((4,8))
    groups,omitted = group(sites)
    for key,(values,_) in groups.items():
        assert leader(values[0])=='M'
        assert [leader(v[0]) for v,_ in omitted[key]] == ['M','M','L']
    assert leader(np.ones(8))=='tie'
    sites.pop((1,1,'A','B'))
    with pytest.raises(ValueError):
        group(sites)
