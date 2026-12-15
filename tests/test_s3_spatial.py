import numpy as np
import pytest
import torch

from scripts import s3_spatial_job as J

L = J.L


def test_control_and_alignment():
    counts = torch.ones(2, 3, 20, 20)
    counts[0, 1, :5, :5] = 3
    target = L.change_target(counts, torch.ones(2), (4, 4)).flatten(0, 1)
    assert torch.count_nonzero(target) == 1
    assert target[1, 0].item() == pytest.approx(2/3)
    shifted = L.relocate(target, 4, 42)
    assert shifted[1, 0] == 0
    torch.testing.assert_close(target.sort(1).values, shifted.sort(1).values)
    y = torch.arange(6) % 3
    maps = torch.zeros(6, 2, 16, requires_grad=True)
    L.auxiliary(maps, y, target).backward()
    assert maps.grad[1, 0, 0] < 0 and maps.grad[1, 0, 1] > 0
    assert not maps.grad[1, 1].any() and not maps.grad[y != 1].any()


def test_matched_fit_and_null_control():
    torch.manual_seed(12)
    features = torch.randn(12, 5, 4, 4)
    z = torch.randn(12, 3)
    p0, _ = L.SpatialHead(5)(features, z)
    torch.testing.assert_close(p0, z)
    heads, _ = L.fit(features, z, torch.zeros(12, 16), 10, epochs=2, batch_size=6)
    assert len({J.train.sha_state(h) for h in heads.values()}) == 1
    target = torch.zeros(12, 16)
    target[1::3, 7] = 1
    arms, losses = L.fit(features, z, target, 10, epochs=1)
    assert list(arms) == list(J.ARMS)
    assert len({J.train.sha_state(h) for h in arms.values()}) == 3
    assert losses['aligned'][0][1] > 0


def test_selection_and_encoder():
    flags = np.arange(30000) % 3 == 0
    ids, clean = J.selection(flags, J.SETTINGS, J.SEED)
    assert flags[ids[clean]].all() and ids.min() >= 15000
    assert len(np.unique(ids)) == len(ids) and clean.sum() == J.SETTINGS['clean']
    model = J.T.FiLMResNet18(pretrained=False).eval()
    x, c = torch.randn(2, 1, 150, 150), torch.randn(2, 6)
    h, z = L.encode(model, x, c)
    assert h.shape == (2, 192, 19, 19)
    torch.testing.assert_close(z, model(x, c))
    assert not model.net.layer2._forward_pre_hooks
    with pytest.raises(ValueError):
        L.encode(model.train(), x, c)
