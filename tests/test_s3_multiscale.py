import numpy as np
import pytest
import torch

from scripts import s3_multiscale as M


def test_hooks_capture_conditioned_features_and_leave_model_alone():
    torch.manual_seed(55)
    model = M.P.E.T.FiLMResNet18(pretrained=False).eval()
    x, c = torch.randn(3, 1, 64, 64), torch.randn(3, 6)
    with torch.no_grad():
        features = model.features(x, c)
        original = model.net.fc(features)
        blocks = M.extract(model, x, c)
        np.testing.assert_allclose(blocks[-1], original.numpy())
        np.testing.assert_allclose(blocks[-4], features.numpy(), atol=1e-5)
        assert len(blocks) == 13
        assert not model.net.avgpool._forward_pre_hooks
        torch.testing.assert_close(original, model(x, c))


def test_anchors_follow_twin_and_shared_source():
    tags = np.array(['clean', 'shifted_plain', 'shifted_varied', 'shifted_varied'])
    ids = np.array([8, 8, 9, 10])
    keys = np.array([8, -7, -7, 10])
    groups, fit = M.grouped(ids, keys, tags)
    assert groups.tolist() == [-7, -7, -7, 10]
    assert fit[0] == fit[1] == fit[2]
    with pytest.raises(ValueError):
        M.grouped(ids, np.array([-3, -7, -7, 10]), tags)


def test_block_scaling_uses_only_fit_lenses():
    rng = np.random.default_rng(25)
    x = rng.normal(size=(10, 3, 8))
    y = 500*rng.normal(size=(10, 3, 4))
    fit = np.arange(10) < 6
    a = M.balance([x, y], fit)
    y[~fit] += 1000
    b = M.balance([x, y], fit)
    np.testing.assert_array_equal(a[fit], b[fit])
    for t in (a[fit, :, :8], a[fit, :, 8:]):
        assert (t*t).sum(-1).mean() == pytest.approx(1.)
        np.testing.assert_allclose(t.mean((0, 1)), 0., atol=1e-10)


def test_paired_contrasts_and_disjointness():
    x = np.random.default_rng(39).normal(size=(128, 3, 5))
    ids = np.r_[np.arange(32), np.arange(96)]
    tags = np.repeat(['clean', 'shifted_plain', 'shifted_varied'], [32, 32, 64])
    res = M.compare([x]*12, x[..., :3], ids, ids.copy(), tags, n_boot=4)
    assert not set(res['fit_ids']) & set(res['held_ids'])
    arms = res['groups']['shifted_varied']['paired']
    for name in ('multi_minus_last', 'multi_minus_last_rich', 'last_rich_minus_last'):
        assert arms[name]['any_auc']['delta'] == pytest.approx(0.)
