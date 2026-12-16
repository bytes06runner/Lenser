import numpy as np
import pytest
import yaml

for package in ('torch', 'scipy', 'sklearn', 'astropy', 'lenstronomy'):
    pytest.importorskip(package)

from lenser import bending as B
from scripts import s3_bending as S


def test_segment_integral_and_rotation():
    x, y = np.array([.3, -.1, 0., .7]), np.array([.2, -.3, 0., -.3])
    angle, length, soft = .76, .65, .04
    t = (np.arange(40000)+.5)*(2*length/40000) - length
    dx = x[:, None] - t*np.cos(angle)
    dy = y[:, None] - t*np.sin(angle)
    denom = dx*dx + dy*dy + soft*soft
    got = B.line(x, y, length, angle, soft)
    np.testing.assert_allclose(got, [(dx/denom).mean(1), (dy/denom).mean(1)], atol=1.e-8)
    np.testing.assert_allclose(got, B.line(x, y, length, angle+np.pi, soft), atol=1.e-10)


def test_response_and_projection():
    cfg = yaml.safe_load(S.CONFIG.read_text())
    fit = S.G.AngularFit(.08, .15, 30., 9, 10)
    probe = B.Bending(fit, cfg)
    p = np.array([9., 7., -.1, 6., .05, .1, 1., .01, -.02, .05, .01, .003, .001, -.01, .005])
    columns = probe.derivatives(p)
    for idx in (0, 1, 6):
        dx, dy = probe.fields[:, :, idx]
        def render(e):
            u = fit.x-fit.dx@p[4:]-e*dx
            v = fit.y-fit.dy@p[4:]-e*dy
            rho = np.sqrt((p[1]*u+p[2]*v)**2+(p[3]*v)**2+1.e-12)
            return fit.project(np.exp(p[0]-rho)).ravel()
        np.testing.assert_allclose(columns[:, idx], (render(1.e-7)-render(-1.e-7))/2.e-7,
                                   rtol=1.e-5, atol=2.e-4)
    j = fit.forward(p)[1]
    residual = columns[:, 1] + 8*j[:, 0]
    assert B.project_scores(residual, j, columns)[1] == pytest.approx(1.)
    np.testing.assert_allclose(B.project_scores(residual, j, columns),
                               B.project_scores(residual+3*j[:, 1], j, columns), atol=1.e-9)


def test_split_isolation():
    cfg = dict(yaml.safe_load(S.CONFIG.read_text()), groups=10, bootstrap=200)
    x = np.random.default_rng(13).normal(size=(2, 2, 10, 3, 30))
    summary = S.assess(x, cfg)
    x[1] += 100.
    assert S.assess(x, cfg)['fitted'] == summary['fitted']
    assert S.designs(x)['bending'].shape == S.designs(x)['rotated'].shape
