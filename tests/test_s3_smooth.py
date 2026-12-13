import numpy as np
import pytest

torch = pytest.importorskip('torch')
from scripts.s3_smooth import BLOCKS, single_plane, summarize, variations


def test_each_intervention_only_changes_named_components():
    base = torch.zeros(2, 9)
    base[:, 0] = 1
    actual = torch.ones_like(base)
    views = dict(variations(base, actual))
    assert torch.equal(views['plain'], base)
    assert torch.all(views['all'] == 1)
    for name, (lo, hi) in BLOCKS.items():
        assert torch.all(views[name][:, lo:hi] == 1)
        assert torch.equal(views[name][:, :lo], base[:, :lo])
        assert torch.equal(views[name][:, hi:], base[:, hi:])
        assert torch.equal(views['fixed_' + name][:, lo:hi], base[:, lo:hi])


def test_multipole_strength_relative_to_radius():
    actual = torch.tensor([[2., .2, 0., .05, 0., .04, .3, .02, .1]])
    base = torch.zeros_like(actual)
    base[:, 0] = 1.
    views = dict(variations(base, actual))
    for name in ['multipoles', 'fixed_radius']:
        torch.testing.assert_close(views[name][:, 5:], torch.tensor([[.02, .3, .01, .1]]))


def test_circular_lens_and_shear_on_axis():
    macro = torch.tensor([[1., 0., 0., .1, 0., 0., 0., 0., 0.]], dtype=torch.float64)
    beta, _ = single_plane(macro, 5, 1.)
    assert beta[0, 0, 2, 4].item() == pytest.approx(.8, abs=1e-4)
    assert beta[0, 1, 4, 2].item() == pytest.approx(1.2, abs=1e-4)


def test_los_control_is_paired():
    p = np.eye(3)[[0, 0, 0, 0]]
    q = np.eye(3)[[1, 0, 2, 0]]
    s = summarize({'plain': p, 'all': p, 'stored': q}, np.array([True, False, True, False]))
    assert s['with_los']['extra_false_alarms']['estimate'] == 1
    assert s['without_los_control']['extra_false_alarms']['estimate'] == 0


def test_restoration_contrast_uses_full_variation_as_reference():
    p = np.eye(3)[[0, 0, 0, 0]]
    q = np.eye(3)[[1, 0, 2, 0]]
    s = summarize({'plain': p, 'all': q, 'fixed_radius': p, 'stored': q}, np.array([True, False]*2))
    assert s['fixed_radius']['all_minus_fixed']['estimate'] == .5
