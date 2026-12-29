"""Hand-set D-471 algebra only. No scene inputs or role streams."""

import json
from math import cos, exp, log1p, pi, sin
from pathlib import Path

import numpy as np
import pytest
import yaml

torch = pytest.importorskip('torch')
from lenser import d471_spatial as spatial


@pytest.fixture
def spec():
    path = Path(__file__).resolve().parents[1] / 'configs/p6_s3_d471_proposal_v1.yaml'
    return yaml.safe_load(path.read_text())


@pytest.fixture
def grid():
    # Fixed angular lattice, coarse sites first. No simulation dependencies.
    radii = (.7, .85, 1., 1.15, 1.3, 1.45, 1.6)
    sites = [(i, j) for i in range(7) for j in range(40)]
    sites.sort(key=lambda ij: any(k % 2 for k in ij))
    return np.array([(radii[i]*cos(j*pi/20), radii[i]*sin(j*pi/20)) for i, j in sites])


def test_check_spatial_is_isolated_and_json_ready(spec, grid):
    rng = torch.get_rng_state()
    deterministic = torch.are_deterministic_algorithms_enabled()
    with torch.no_grad():
        report = spatial.check_spatial(spec, grid, 'cpu')
    assert report['passed'] is True and report['violations'] == [], report
    assert report['fixture_seed'] == 471293
    assert {'disk_cpu_fp64', 'pixel_disks', 'outside_masks', 'nearest_tie', 'angular_wrap',
            'resampling_fp64', 'paired_gradient_fp64', 'swapped_gradient_fp64',
            'distinct_gradients', 'repeat_single', 'permuted'} <= report['checks'].keys()
    assert all(report['checks'].values())
    assert json.loads(json.dumps(report, allow_nan=False)) == report
    assert torch.equal(torch.get_rng_state(), rng)
    assert torch.are_deterministic_algorithms_enabled() == deterministic


def test_full_resolution_balanced_disk_and_gradients(spec, grid):
    # Off-centre truths give unequal positive counts. Independently enumerate
    # the physical pixel centres and pool both planes before balancing.
    truth = np.array([[.705, -.013], [-.84, .123]])
    row, col = np.indices((56, 56))
    positive = np.array([np.hypot((col-27.5)*.08-x, (row-27.5)*.08-y) <= .16
                         for x, y in truth])
    assert positive[0].sum() != positive[1].sum()
    raw = np.zeros((2, 2, 56, 56))
    raw[0, 0, 27, 36], raw[0, 1, 29, 17] = 2, -4
    raw[1, 0, 27, 36], raw[1, 1, 0, 0] = 7, -3
    labels = np.stack([positive, np.zeros_like(positive)])
    pos, neg = raw[labels], raw[~labels]
    expected = (np.logaddexp(0, -pos).mean() + np.logaddexp(0, neg).mean()) / 2
    derivative = (1 / (1 + np.exp(-raw)) - labels) / (2 * np.where(labels, len(pos), len(neg)))

    logits = torch.tensor(raw, requires_grad=True)
    sites, centres = torch.tensor(grid), torch.tensor(truth)
    losses = spatial.spatial_losses(*logits, sites, centres, spec)
    assert losses.total('disk').item() == pytest.approx(expected, abs=1e-12)
    grad, = torch.autograd.grad(losses.disk, logits)
    np.testing.assert_allclose(grad.numpy(), derivative, atol=1e-14, rtol=1e-12)

    # This corner contributes to B0 even though no interpolant touches it.
    before = spatial.sample_logits(logits[0], sites, .08)
    raw[0, 1, 55, 55] = 12
    changed = torch.tensor(raw)
    assert torch.equal(before, spatial.sample_logits(changed[0], sites, .08))
    other = spatial.spatial_losses(*changed, sites, centres, spec)
    delta = (log1p(exp(12)) - log1p(1)) / (2 * len(neg))
    assert (other.disk - losses.disk).item() == pytest.approx(delta, abs=1e-12)
    for arm in ('rival', 'paired', 'swapped'):
        assert torch.equal(other.auxiliary[arm], losses.auxiliary[arm])
    with pytest.raises(ValueError, match='raw crop'):
        spatial.spatial_losses(before, before, sites, centres, spec)


def test_closed_pixel_disk_and_bilinear_orientation():
    centre = torch.tensor([[.125, -.125]], dtype=torch.float64)
    disk = spatial.pixel_disk(centre, 4, .25, .25)
    assert disk[0].nonzero().tolist() == [[0, 2], [1, 1], [1, 2], [1, 3], [2, 2]]
    pixels = torch.tensor([[[1., 3.], [-7., 9.]]], dtype=torch.float64)
    grid = torch.tensor([[-.5, .5], [.5, -.5], [-.25, .25], [0, 0]], dtype=torch.float64)
    # At (-.25, .25) the four weights in row-major order are 3, 1, 9, 3 / 16.
    assert spatial.sample_logits(pixels, grid, 1.).tolist() == [[-7., 3., -30/16, 1.5]]
    with pytest.raises(ValueError, match='outside pixel'):
        spatial.sample_logits(pixels, grid * 2, 1.)


def test_auxiliary_terms_recipient_swap_and_derivatives(spec):
    # Two blocks, four exact pixel centres. Ties choose the first site.
    cols = [10, 20, 35, 45]
    grid = torch.tensor([[(j-27.5)*.08, -.04] for j in cols], dtype=torch.float64)
    target = [0, 3, 0, 3]
    z = np.array([[9, 4, -2, 4], [1, -1, 2, 9], [3, -1, 2, 0], [1, 7, 2, 1]])
    s = np.array([[9, 0, 7, 1], [0, 7, 7, 9], [0, 4, 8, 1], [7, 1, 0, 4]])
    raw = np.zeros((2, 4, 56, 56))
    raw[:, :, 27, cols] = np.stack([z, s])
    logits = torch.tensor(raw, requires_grad=True)
    losses = spatial.spatial_losses(*logits, grid, grid[target], spec)
    rivals = [1, 2, 2, 1]
    nominations = {'rival': rivals, 'paired': [2, 1, 2, 0], 'swapped': [3, 0, 3, 2]}
    for arm, choices in nominations.items():
        assert losses.indices[arm].tolist() == choices
        expected, derivative = 0., np.zeros_like(raw)
        for i, t in enumerate(target):
            # Include the duplicate in row 2 of paired at full weight.
            for j in (rivals[i], choices[i]):
                a = 1 + z[i, j] - z[i, t]
                expected += log1p(exp(a)) / 32
                weight = 1 / (32 * (1 + exp(-a)))
                derivative[0, i, 27, cols[j]] += weight
                derivative[0, i, 27, cols[t]] -= weight
        assert losses.total(arm).item() == pytest.approx(losses.disk.item() + expected, abs=1e-12)
        grad, = torch.autograd.grad(losses.auxiliary[arm], logits, retain_graph=True)
        np.testing.assert_allclose(grad.numpy(), derivative, atol=1e-14, rtol=1e-12)


def test_invalid_inputs_and_failed_checks_are_reported(spec, grid, monkeypatch):
    monkeypatch.setattr(torch.cuda, 'is_available', lambda: False)
    assert not spatial.check_spatial(spec, grid, 'cuda')['passed']
    assert not spatial.check_spatial(spec, grid[:-1], 'cpu')['passed']
    monkeypatch.setattr(spatial, '_disk_loss', lambda *args: torch.tensor(0.))
    report = spatial.check_spatial(spec, grid, 'cpu')
    assert not report['passed'] and 'disk_cpu_fp64' in report['violations']
    spec['sources']['order_seed'] = 471293
    assert 'seed collision' in spatial.check_spatial(spec, grid, 'cpu')['violations'][0]


def test_invalid_geometry_and_nonfinite_pixels_stop(spec):
    raw = torch.zeros(2, 56, 56)
    truth = torch.zeros(2, 2)
    with pytest.raises(ValueError, match='outside disk'):
        spatial.spatial_losses(raw, raw, torch.eye(2), truth, spec)
    with pytest.raises(ValueError, match='empty outside'):
        spatial.spatial_losses(raw, raw, torch.zeros(2, 2), truth, spec)
    raw[0, 0, 0] = torch.nan
    with pytest.raises(ValueError, match='nonfinite'):
        spatial.spatial_losses(raw, raw, torch.eye(2), truth, spec)

@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf")])
def test_nonfinite_spatial_scores_cannot_win(value):
    with pytest.raises(ValueError, match="nonfinite"):
        spatial.peaks(torch.tensor([[value, 0.]]))
