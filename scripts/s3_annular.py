"""D-180. Exploratory frozen readout on the D-169 validation triplets.

Keep the final mean and ask whether stage-two features help when we retain
their distance from the image centre. The two matched controls retain either
global statistics or the same edge weights with scrambled ring membership.
Only the readout is held out by source. The bank informed checkpoint selection.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from scipy.special import softmax

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_multiscale as M, s3_noise_probe as P
from scripts.s3_operating_point import clusters
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

RADII = (1/6, 1/3)  # Fractions of the grid width. The outer band includes corners.
MASK_SEED = 180
LAPLACIAN = 1.
FLOOR = 1.e-6


def masks(side):
    """Partition cell centres once per geometry, independent of images and labels."""
    coord = (np.arange(side) + .5) / side - .5
    ring = np.digitize(np.hypot(coord[:, None], coord), RADII)
    if np.unique(ring).size != 3:
        raise ValueError('empty radial band')
    shuffled = np.random.default_rng(MASK_SEED).permutation(ring.ravel()).reshape(ring.shape)
    labels = np.arange(3)[:, None, None]
    return tuple(torch.from_numpy(labels == r) for r in (ring, shuffled))


def arc_weights(x, side):
    """Image-only edge strength. Average over the grid before weighting features."""
    if x.ndim != 4 or x.shape[1] != 1 or x.shape[-2] != x.shape[-1]:
        raise ValueError('expected square single-channel images')
    # Reflect boundaries so the edge of a constant image creates no signal.
    kernel = x.new_tensor([1., 2., 1.]) / 4
    blur = torch.outer(kernel, kernel)[None, None]
    j = F.conv2d(F.pad(x, (1,)*4, mode='reflect'), blur)
    p = F.pad(j, (1,)*4, mode='reflect')
    left, right = p[..., 1:-1, :-2], p[..., 1:-1, 2:]
    up, down = p[..., :-2, 1:-1], p[..., 2:, 1:-1]
    gradient = .5 * torch.hypot(right - left, down - up)
    laplace = (left + right + up + down - 4*j).abs()
    weights = F.adaptive_avg_pool2d(gradient + LAPLACIAN*laplace, side) + FLOOR
    if not torch.isfinite(weights).all():
        raise ValueError('nonfinite arc weights')
    return weights


def pool(h, weights, mask):
    """Three weighted channel means per image. Only the mask changes in the control."""
    w = (weights * mask).flatten(2)
    total = w.sum(-1, keepdim=True)
    if not torch.isfinite(total).all() or (total <= 0).any():
        raise ValueError('invalid ring weight')
    return (w / total) @ h.flatten(2).transpose(1, 2)


@torch.no_grad()
def extract(model, x, cond):
    if model.training:
        raise ValueError('frozen encoder must be in eval mode')
    maps = []

    def record(_, inputs):
        maps.append(inputs[0])

    # The next stage sees the previous stage after FiLM conditioning.
    net = model.net
    hooks = [layer.register_forward_pre_hook(record) for layer in (net.layer3, net.avgpool)]
    try:
        z = model(x, cond)
    finally:
        for hook in hooks:
            hook.remove()
    h, final = maps
    last = final.mean((-1, -2))
    if not torch.allclose(net.fc(last), z, atol=1.e-5, rtol=1.e-5):
        raise ValueError('final pooled vector mismatch')
    side = h.shape[-1]
    if h.shape[1:] != (128, side, side) or last.shape[1] != 512:
        raise ValueError('unexpected encoder geometry')
    weights = arc_weights(x, side)
    rings, shuffled = masks(side)
    return dict(last=last.numpy(), global_stats=torch.stack(M.pooled(h), dim=1).numpy(),
                scrambled=pool(h, weights, shuffled).numpy(),
                annular=pool(h, weights, rings).numpy(), logits=z.numpy())


def inputs(control, views):
    """Authenticate the D-169 checkpoint and each view before extracting triplets."""
    parent = read_results(P.N.PRIMARY)
    meta = read_results(P.E.VIEWS)
    state = parent['results']['models']['teacher_off']
    if (parent['provenance']['git_dirty'] or meta['provenance']['git_dirty']
            or parent['results']['view_record'] != file_sha256(P.E.VIEWS)
            or file_sha256(control / 'results.json') != state['record']
            or read_results(control / 'results.json')['provenance']['git_dirty']):
        raise ValueError('unverified control or views')
    model = P.E.T.FiLMResNet18(pretrained=False)
    model.load_state_dict(torch.load(control / 'student.pt', map_location='cpu', weights_only=True)['state'])
    if P.E.train.sha_state(model) != state['state']:
        raise ValueError('wrong weights')
    model.eval()
    chunks, ids, keys, tags = [], [], [], []
    for name in P.E.STRATA:
        path = views / (name + '.npz')
        if file_sha256(path) != meta['results']['views'][name]['sha256']:
            raise ValueError('wrong validation scenes')
        with np.load(path) as f:
            ids.append(f['ids'])
            keys.append(clusters(ids[-1], f['family'], f['galaxy']))
            tags.append(np.full(len(ids[-1]), name))
            x = torch.from_numpy(f['x'])
            c = torch.from_numpy(f['cond'])
        if x.ndim != 4 or x.shape[:2] != (len(ids[-1]), 3) or len(c) != len(x):
            raise ValueError('unmatched triplets')
        for a, b in zip(x.split(16), c.split(16)):
            chunks.append(extract(model, a.flatten(0, 1).unsqueeze(1), b.repeat_interleave(3, 0)))
        print('extracted', name, len(x), flush=True)
    blocks = {}
    for name in chunks[0]:
        values = np.concatenate([chunk[name] for chunk in chunks])
        if not np.isfinite(values).all():
            raise ValueError('nonfinite representation')
        blocks[name] = values.reshape(-1, 3, *values.shape[1:])
    z = blocks.pop('logits').astype(float)
    return blocks, z, np.concatenate(ids), np.concatenate(keys), np.concatenate(tags)


def paired(predictions, groups, cuts, n_boot):
    """Use D-177's paired cluster draws and metrics, conditional on fits and cuts."""
    # P.bootstrap compares arm 4 with arms 1 and 3, and arm 3 with arms 1 and 2.
    # It resets the same seed each time, so all contrasts share the same draws.
    result = {}
    for names in [('original', 'calibrated', 'last', 'annular'),
                  ('original', 'last', 'global_stats', 'annular'),
                  ('original', 'last', 'scrambled', 'annular')]:
        result.update(P.bootstrap({k: predictions[k] for k in names}, groups, cuts, n_boot))
    return result


def compare(blocks, z, ids, keys, tags, n_boot=P.N_BOOT):
    groups, fit = M.grouped(ids, keys, tags)
    shifted = fit & (tags != 'clean')
    if not shifted.any() or any(not ((tags == t) & ~fit).any() for t in P.E.STRATA):
        raise ValueError('empty fit or held stratum')
    adjust, cal = P.calibrate(z[fit])
    models = {'original': z, 'calibrated': adjust(z)}
    fits = {'calibrated': cal}
    for name in ('last', 'global_stats', 'scrambled', 'annular'):
        parts = [blocks['last']]
        if name != 'last':
            # Each ring or global statistic gets one block, as in D-177.
            if blocks[name].shape != (*z.shape[:2], 3, blocks['annular'].shape[-1]):
                raise ValueError('unmatched pooling blocks')
            parts.extend(np.moveaxis(blocks[name], 2, 0))
        x = M.balance(parts, fit)
        # P.fit averages two identical copies with zero consistency penalty.
        head, info = P.fit(np.repeat(x[fit, None], 2, axis=1), 0.)
        fits[name] = dict(info, dimension=x.shape[-1])
        models[name] = head(x)
    probs = {k: softmax(v, axis=-1) for k, v in models.items()}
    cuts = {k: P.E.threshold(1 - p[shifted, 1:, 0]) for k, p in probs.items()}
    report = {}
    for tag in P.E.STRATA:
        held = (tags == tag) & ~fit
        predictions = {k: p[held] for k, p in probs.items()}
        scores = {k: P.measures(p, cuts[k]) for k, p in predictions.items()}
        summary = dict(n_held=int(held.sum()), n_groups=len(np.unique(groups[held])), scores=scores)
        if tag != 'shifted_plain':
            summary['paired'] = paired(predictions, groups[held], cuts, n_boot)
        report[tag] = summary
        print(tag, {k: [float(row[m]) for m in ('accuracy', 'any_auc', 'any_fpr_at_half')]
                    for k, row in scores.items()}, flush=True)
    return dict(groups=report, cuts=cuts, fits=fits,
                fit_ids=np.unique(ids[fit]).tolist(), held_ids=np.unique(ids[~fit]).tolist())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('control', 'views', 'out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(3)
    torch.set_num_interop_threads(1)
    config = dict(n_boot=P.N_BOOT, ridge=P.RIDGE, split='D169-pooled', device='cpu',
                  stage=2, radii_fraction=list(RADII), mask_seed=MASK_SEED,
                  blur='binomial3-reflect', gradient='central', laplacian_weight=LAPLACIAN,
                  floor=FLOOR, pooling='adaptive_mean', cut='pooled shifted fit half recovery',
                  primary='shifted_varied any_auc annular minus global_stats and scrambled')
    prov = provenance.collect(seed=P.SEED, config=config, entry_point=__file__, repo_root=ROOT,
                              packages=(*provenance.DEFAULT_PACKAGES, 'torchvision', 'scipy'),
                              dataset_version='D-180 exploratory D-169 validation triplets')
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh output')
    results = compare(*inputs(args.control, args.views))
    results.update(control_record=file_sha256(P.N.PRIMARY), views_record=file_sha256(P.E.VIEWS))
    write_results(args.out, results=results, provenance=prov)
