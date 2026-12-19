import numpy as np
import pytest
from scipy import sparse

from lenser.arc_donor import split, fit, compare


def test_disjoint_and_corresponding():
    blur = sparse.csr_matrix([[1,0,0,0],[0,1,0,0],[0,0,.5,.5],[.5,.5,0,0]])
    orient = np.array([True,False,True,False])
    h = sparse.csr_matrix([[1,0],[1,0],[0,1],[1,0]])
    kept, a, b = split(blur, h, orient)
    # Fourth pixel mixes parities and uses both optical footprints.
    np.testing.assert_array_equal(kept, [False,False,True,False])
    np.testing.assert_array_equal(a, [True,False,False,False])
    np.testing.assert_array_equal(b, [False,True,False,False])
    with pytest.raises(ValueError):
        split(blur, sparse.eye(4, format='csr'), orient)


def test_predictive_density_and_change_against_dense_marginal():
    rng = np.random.default_rng(3)
    h = sparse.csr_matrix(rng.uniform(size=(14,6)))
    y, delta = rng.normal(size=(2,14))
    prior = sparse.eye(6, format='csc')*2
    c, t, d = np.arange(14)<6, np.arange(14)>=10, (np.arange(14)>=6)&(np.arange(14)<10)
    sky = 2.
    result = compare(h, y, delta, (c,t,d), sky, prior)
    scale = max(sky, y[c].max())
    # Integrate a proper Gaussian source in detector space instead.
    gram = (h@h.T).toarray()*scale**2/2
    for label, m in [('context', c), ('with_donor', c|d)]:
        a = gram[m][:,m]+np.diag(sky**2+abs(y[m]))
        weights = np.linalg.solve(a, gram[m][:,t]).T
        mu = weights@y[m]
        if label=='context':
            var = sky**2+abs(mu)
        cov = np.diag(var)+gram[t][:,t]-weights@gram[m][:,t]
        r, z = y[t]-mu, delta[t]-weights@delta[m]
        truth = (r@np.linalg.solve(cov,r)+np.linalg.slogdet(cov)[1])/(2*len(r))
        assert result[label]['loss'] == pytest.approx(truth)
        assert result[label]['energy'] == pytest.approx(z@np.linalg.solve(cov,z))
        modified = y.copy()
        modified[~m] = np.nan
        model = fit(h, modified, m, t, sky, scale, prior)
        np.testing.assert_allclose(model[3], mu)
        np.testing.assert_allclose(model[4], cov-np.diag(var))
    with pytest.raises(ValueError):
        fit(h, y, c|t, t, sky, scale, prior)


def test_donor_can_remove_predictable_source_mode():
    h = sparse.csr_matrix([[0,1],[1,0],[1,0]])
    c, t, d = np.eye(3, dtype=bool)
    def score(shift):
        return compare(h, np.ones(3), np.array(shift), (c,t,d), 1., sparse.eye(2))
    assert score([0,1,1])['energy_change'] < 0
    assert score([0,1,0])['energy_change'] > 0


def test_recheck_correspondence_after_selection():
    # The inner pixel has support across many outer pixels but the latter
    # match too weakly to survive the first cut.
    blur = sparse.eye(7, format='csr')
    orient = np.array([True,True,False,False,False,False,False])
    h = sparse.csr_matrix([[1,0,0],[0,1,0],[1,0,0],[0,1,0],[0,1,0],[0,1,0],[0,0,1]])
    c, a, b = split(blur, h, orient)
    assert a.sum() == b.sum() == 1 and a[0] and b[2] and c[1]


def test_replay_comparison():
    from scripts.s3_arc_donor import check
    check({'images':['a','b'], 'scores':[1.01]}, {'images':['a','b'], 'scores':[1.01+1.e-10]})
    with pytest.raises(ValueError):
        check(['a','b'], ['b','a'])
    with pytest.raises(ValueError):
        check([1,2], [1])


def test_scramble_changes_only_donor_correspondence():
    from scripts.s3_arc_donor_control import scramble
    a = sparse.eye(7, format='csr')
    donor = np.array([False,True,False,True,True,False,False])
    b = scramble(a, donor)
    np.testing.assert_array_equal(a[~donor].toarray(), b[~donor].toarray())
    np.testing.assert_array_equal(a[donor].sum(0), b[donor].sum(0))
    assert not b.diagonal()[donor].any()


def test_archive_checks_historical_tree_and_entry():
    from scripts import s3_arc_donor as d
    doc = d.read_results(d.PATH)
    seed = doc['provenance']['seed']
    d.archive(doc, d.__file__, seed)
    with pytest.raises(ValueError, match='producer'):
        d.archive(doc, d.__file__, seed+1)
    doc['provenance']['config']['fingerprint'] = '0'*64
    with pytest.raises(ValueError, match='tree'):
        d.archive(doc, d.__file__, seed)
