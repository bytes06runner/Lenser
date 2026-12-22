import numpy as np
import yaml

from scripts import s3_arc_exterior_repeat as X


def test_paired_draws_and_different_exposures():
    spec = yaml.safe_load(X.CONFIG.read_text())
    def draw(i, j, scale=1, uid=9):
        return X.observation(np.full((3, 3), scale), 2., (1, 0, uid), spec, i, j)
    records = [draw(i, j)[1] for i in range(2) for j in range(2)]
    assert len({r['normals'] for r in records}) == 4
    assert draw(0, 0, 3)[1]['normals'] == records[0]['normals']
    assert draw(0, 0, 3)[1]['image'] != records[0]['image']
    assert draw(0, 0, uid=10)[1]['normals'] != records[0]['normals']
    key = tuple(records[0]['key'])
    rng = np.random.default_rng(np.random.SeedSequence(spec['entropy'], spawn_key=key))
    noise = rng.standard_normal((3, 3))+2*rng.standard_normal((3, 3))
    np.testing.assert_allclose(draw(0, 0)[0], 1+noise)


def test_filter_and_prediction_are_separate():
    def fit(mu, scale):
        return dict(mu=np.array([mu]), bank=np.array([[0., 0.], [scale, -scale]]),
                    models={'N': (np.zeros((1, 1)), np.eye(1))})
    fits = {'O':[fit(1., 1.), fit(3., 2.)], 'A':[fit(4., 2.), fit(1., 1.)]}
    h = np.array([False, True])
    cells = X.products(fits, np.array([[5., 3., 2., 0.]]), ~h, h, 'N')
    vals = {k:X.T.components(v) for k,v in cells.items()}
    assert cells['AO'][1]['observed'][0] == 8.
    assert cells['OA'][0]['observed'][0] == 8.
    assert not np.allclose(vals['OO'][0], vals['AO'][0])
    np.testing.assert_array_equal(vals['OO'][1], vals['AO'][1])
