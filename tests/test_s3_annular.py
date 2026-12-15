from contextlib import nullcontext
from pathlib import Path

import numpy as np
import pytest
import torch
from scipy.special import softmax

from scripts import s3_annular as A


@pytest.mark.parametrize('side', [8, 19])
def test_rings_partition_grid_and_scramble_only_membership(side):
    rings, shuffled = A.masks(side)
    assert rings[0, side//2, side//2] and rings[2, 0, 0]
    assert (rings.sum(0) == 1).all() and (shuffled.sum(0) == 1).all()
    assert (rings.sum((1, 2)) > 0).all()
    assert torch.equal(rings.sum((1, 2)), shuffled.sum((1, 2)))
    assert not torch.equal(rings, shuffled)
    assert torch.equal(shuffled, A.masks(side)[1])
    assert torch.equal(rings, rings.rot90(1, (-2, -1)))
    assert torch.equal(rings, rings.flip(-1))


def test_weights_and_pooling_match_direct_means_for_both_masks():
    x = torch.zeros(2, 1, 64, 64)
    x[1, :, 20:23, 28:36] = 8
    w = A.arc_weights(x, 8)
    assert (w[0] == A.FLOOR).all() and w[1].max() > A.FLOOR
    torch.testing.assert_close(w[1:], A.arc_weights(x[1:], 8))
    h = torch.arange(2*3*8*8, dtype=torch.float64).reshape(2, 3, 8, 8)
    h[:, 0] = 7
    for mask in A.masks(8):
        actual = A.pool(h, w.double(), mask)
        for i in range(2):
            for k, region in enumerate(mask):
                expected = np.average(h[i, :, region].numpy(), axis=1,
                                      weights=w[i, 0, region].double().numpy())
                np.testing.assert_allclose(actual[i, k].numpy(), expected)
        torch.testing.assert_close(actual[..., 0], torch.full_like(actual[..., 0], 7))
    with pytest.raises(ValueError, match='ring weight'):
        A.pool(h, w*0, mask)
    with pytest.raises(ValueError, match='nonfinite'):
        A.arc_weights(x * float('nan'), 8)


def test_joint_rotation_and_reflection_preserve_annular_means():
    rng = torch.Generator().manual_seed(84)
    x = torch.randn(2, 1, 150, 150, generator=rng)
    h = torch.randn(2, 5, 19, 19, generator=rng)
    rings, _ = A.masks(19)
    expected = A.pool(h, A.arc_weights(x, 19), rings)
    for transform in (lambda t: t.rot90(1, (-2, -1)), lambda t: t.flip(-1)):
        actual = A.pool(transform(h), A.arc_weights(transform(x), 19), rings)
        torch.testing.assert_close(actual, expected)


@torch.no_grad()
def test_frozen_post_film_features_and_logit_identity():
    torch.manual_seed(17)
    model = A.P.E.T.FiLMResNet18(pretrained=False)
    x, c = torch.randn(3, 1, 64, 64), torch.randn(3, 6)
    with pytest.raises(ValueError, match='eval'):
        A.extract(model, x, c)
    model.eval()
    # The default FiLM is identity. Add a visible shift at stage two only.
    model.film[1][-1].bias[128:] = 2.
    n = model.net
    h = n.layer2(n.layer1(n.maxpool(n.relu(n.bn1(n.conv1(x)))))) + 2.
    expected = model(x, c)
    data = A.extract(model, x, c)
    np.testing.assert_allclose(data['logits'], expected.numpy())
    np.testing.assert_allclose(data['last'], model.features(x, c).numpy(), atol=1.e-5)
    np.testing.assert_allclose(data['global_stats'], torch.stack(A.M.pooled(h), 1).numpy())
    for name, mask in zip(('annular', 'scrambled'), A.masks(8)):
        assert data[name].shape == (3, 3, 128)
        torch.testing.assert_close(torch.from_numpy(data[name]), A.pool(h, A.arc_weights(x, 8), mask))
    assert not n.layer3._forward_pre_hooks and not n.avgpool._forward_pre_hooks
    torch.testing.assert_close(model(x, c), expected)


def test_verified_inputs_preserve_triplets_across_batches(monkeypatch):
    control, views = Path('control'), Path('views')
    state = dict(record='results.json', state='expected')
    records = {
        A.P.N.PRIMARY: dict(models={'teacher_off': state}, view_record=A.P.E.VIEWS.name),
        A.P.E.VIEWS: dict(views={t: dict(sha256=t+'.npz') for t in A.P.E.STRATA}),
        control / 'results.json': {},
    }
    monkeypatch.setattr(A, 'read_results', lambda p: dict(provenance={'git_dirty': False}, results=records[p]))
    monkeypatch.setattr(A, 'file_sha256', lambda p: p.name)
    monkeypatch.setattr(A.P.E.T, 'FiLMResNet18', lambda pretrained: torch.nn.Identity())
    monkeypatch.setattr(torch, 'load', lambda *a, **kw: {'state': {}})
    monkeypatch.setattr(A.P.E.train, 'sha_state', lambda model: 'expected')
    rows = np.arange(17)
    values = np.arange(51, dtype=float).reshape(17, 3)
    scene = dict(ids=rows, family=np.ones(17), galaxy=rows, x=values[..., None, None], cond=rows[:, None])
    monkeypatch.setattr(np, 'load', lambda path: nullcontext(scene))

    def extract(model, x, cond):
        assert not model.training
        np.testing.assert_array_equal(x[:, 0, 0, 0].numpy() // 3, cond[:, 0].numpy())
        return dict(last=cond.numpy(), logits=x.flatten(1).expand(-1, 3).numpy())

    monkeypatch.setattr(A, 'extract', extract)
    blocks, z, ids, keys, tags = A.inputs(control, views)
    np.testing.assert_array_equal(z[..., 0], np.tile(values, (3, 1)))
    np.testing.assert_array_equal(blocks['last'][:, :, 0], np.repeat(ids[:, None], 3, axis=1))
    np.testing.assert_array_equal(keys, ids)
    np.testing.assert_array_equal(tags, np.repeat(A.P.E.STRATA, 17))
    state['state'] = 'other'
    with pytest.raises(ValueError, match='wrong weights'):
        A.inputs(control, views)
    state['state'] = 'expected'
    records[A.P.E.VIEWS]['views']['clean']['sha256'] = 'changed'
    with pytest.raises(ValueError, match='wrong validation scenes'):
        A.inputs(control, views)


def test_source_split_fit_only_calibration_and_matched_contrasts():
    rng = np.random.default_rng(36)
    ids = np.r_[np.arange(32), np.arange(96)]
    tags = np.repeat(A.P.E.STRATA, [32, 32, 64])
    keys = ids.copy()
    # A real galaxy occurs in both shifted strata and has a clean synthetic twin.
    keys[[32, 64, 65]] = -7
    groups, fit = A.M.grouped(ids, keys, tags)
    assert (groups[[0, 32, 64, 65]] == -7).all()
    z = rng.normal(size=(len(ids), 3, 3))
    blocks = {'last': rng.normal(size=(len(ids), 3, 5))}
    for k in ('global_stats', 'scrambled', 'annular'):
        blocks[k] = rng.normal(size=(len(ids), 3, 3, 2))
    result = A.compare(blocks, z, ids, keys, tags, n_boot=5)
    assert not set(result['fit_ids']) & set(result['held_ids'])
    assert result['fits']['last']['dimension'] == 5
    for name in ('global_stats', 'scrambled', 'annular'):
        assert result['fits'][name]['dimension'] == 11
    pos = 1 - softmax(z[fit & (tags != 'clean')], axis=-1)[:, 1:, 0]
    assert result['cuts']['original'] == np.sort(pos.ravel())[pos.size//2]
    for tag in ('shifted_varied', 'clean'):
        row = result['groups'][tag]
        held = ~fit & (tags == tag)
        assert row['n_groups'] == len(np.unique(groups[held]))
        for base in ('original', 'last', 'global_stats', 'scrambled'):
            contrast = row['paired']['annular_minus_' + base]
            for metric in ('any_auc', 'accuracy', 'any_fpr_at_half', 'worst_class_brier',
                           'fit_cut_false_alarm', 'fit_cut_recovery', 'fit_cut_cdm', 'fit_cut_axion'):
                delta = row['scores']['annular'][metric] - row['scores'][base][metric]
                assert contrast[metric]['delta'] == pytest.approx(delta)
        assert 'last_minus_calibrated' in row['paired']
    for value in [z, *blocks.values()]:
        value[~fit] *= -10
    changed = A.compare(blocks, z, ids, keys, tags, n_boot=5)
    assert changed['fits'] == result['fits']
    assert changed['cuts'] == result['cuts']


def test_cluster_bootstrap_keeps_repeated_galaxies_together():
    # Opposite accuracy differences cancel within every source, hence every draw.
    p = np.tile(np.eye(3), (6, 1, 1))
    p[::2] = np.roll(p[::2], 1, axis=-1)
    names = ('original', 'calibrated', 'last', 'global_stats', 'scrambled', 'annular')
    probs = dict.fromkeys(names, p)
    probs['annular'] = p[::-1]
    groups = np.array([-1, -2, -3, -1, -2, -3])
    paired = A.paired(probs, groups, dict.fromkeys(names, .5), n_boot=25)
    for base in ('last', 'global_stats', 'scrambled'):
        assert paired['annular_minus_' + base]['accuracy'] == dict(delta=0., ci95=[0., 0.])
