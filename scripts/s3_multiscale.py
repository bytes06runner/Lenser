"""D-177. Exploratory multi-scale readout from the frozen D-169 validation control."""
import argparse
import sys
from pathlib import Path

import numpy as np
import torch
from scipy.special import softmax

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_noise_probe as P
from scripts.s3_operating_point import clusters, split
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results


def pooled(h):
    """Per-channel spatial moments and peak. No labels, spatial masks or matched views."""
    return (h.mean((-1, -2)), h.std((-1, -2), unbiased=False), h.amax((-1, -2)))


@torch.no_grad()
def extract(model, x, cond):
    # Read the input to the next stage to capture activations after conditioning.
    # Use hooks so this runs the original encoder rather than a copy of its forward pass.
    n = model.net
    blocks = []
    def record(_, inputs):
        blocks.extend(pooled(inputs[0]))
    handles = [layer.register_forward_pre_hook(record)
               for layer in (n.layer2, n.layer3, n.layer4, n.avgpool)]
    try:
        z = model(x, cond)
    finally:
        for hook in handles:
            hook.remove()
    if len(blocks) != 12 or not torch.allclose(n.fc(blocks[-3]), z, atol=1.e-5, rtol=1.e-5):
        raise ValueError('final pooled vector mismatch')
    return [v.numpy() for v in blocks] + [z.numpy()]


def inputs(control, views):
    parent = read_results(P.N.PRIMARY)
    meta = read_results(P.E.VIEWS)
    state = parent['results']['models']['teacher_off']
    if (parent['provenance']['git_dirty'] or meta['provenance']['git_dirty']
            or parent['results']['view_record'] != file_sha256(P.E.VIEWS)
            or file_sha256(control / 'results.json') != state['record']):
        raise ValueError('unverified control or views')
    model = P.E.T.FiLMResNet18(pretrained=False)
    model.load_state_dict(torch.load(control/'student.pt', map_location='cpu', weights_only=True)['state'])
    if P.E.train.sha_state(model) != state['state']:
        raise ValueError('wrong weights')
    model.eval()
    chunks, tags, ids, keys = [], [], [], []
    for name in P.E.STRATA:
        path = views / (name + '.npz')
        if file_sha256(path) != meta['results']['views'][name]['sha256']:
            raise ValueError('wrong validation scenes')
        with np.load(path) as f:
            x = torch.from_numpy(f['x']).flatten(0, 1).unsqueeze(1)
            c = torch.from_numpy(np.repeat(f['cond'], 3, axis=0))
            ids.append(f['ids'])
            keys.append(clusters(f['ids'], f['family'], f['galaxy']))
            tags.append(np.full(len(f['ids']), name))
        for a, b in zip(x.split(48), c.split(48)):
            chunks.append(extract(model, a, b))
        print('extracted', name, len(x), flush=True)
    blocks = [np.concatenate(t).reshape(-1, 3, t[0].shape[1]) for t in zip(*chunks)]
    if not all(np.isfinite(x).all() for x in blocks):
        raise ValueError('nonfinite representation')
    return blocks[:-1], blocks[-1].astype(float), np.concatenate(ids), np.concatenate(keys), np.concatenate(tags)


def grouped(ids, keys, tags):
    # A clean anchor is synthetic. Assign it to the group of its shifted twin.
    clean = tags == 'clean'
    by_id = dict(zip(ids[~clean], keys[~clean]))
    if (len(by_id) != (~clean).sum() or (keys[clean] < 0).any()
            or not np.array_equal(np.sort(ids[clean]), np.sort(ids[tags == 'shifted_plain']))):
        raise ValueError('unexpected lens assignments')
    groups = np.array([by_id[i] for i in ids])
    fit = split(groups)
    if set(ids[fit]) & set(ids[~fit]) or set(keys[fit & (keys < 0)]) & set(keys[~fit & (keys < 0)]):
        raise ValueError('split leaked a lens or galaxy')
    return groups, fit


def balance(blocks, fit):
    """Equal total feature energy per block based exclusively on refit scenes."""
    scaled = []
    for block in blocks:
        x = block.astype(float)
        x -= x[fit].mean((0, 1))
        norm = np.sqrt((x[fit]**2).sum(-1).mean())
        if not np.isfinite(norm) or norm <= 0:
            raise ValueError('degenerate block')
        scaled.append(x/norm)
    return np.concatenate(scaled, axis=-1)


def compare(blocks, z, ids, keys, tags, n_boot=P.N_BOOT):
    groups, fit = grouped(ids, keys, tags)
    adjust, cal = P.calibrate(z[fit])
    models = {'original': z, 'calibrated': adjust(z)}
    fits = {'calibrated': cal}
    for name, which in [('last', [blocks[-3]]), ('multi', blocks), ('last_rich', blocks[-3:])]:
        x = balance(which, fit)
        # Repeating the same image gives exactly the ordinary mean CE objective.
        head, info = P.fit(np.repeat(x[fit, None], 2, axis=1), 0.)
        fits[name] = dict(info, dimension=x.shape[-1])
        models[name] = head(x)
    probs = {name: softmax(v, axis=-1) for name, v in models.items()}
    shifted = fit & (tags != 'clean')
    cuts = {k: P.E.threshold(1 - p[shifted, 1:, 0]) for k, p in probs.items()}
    report = {}
    for tag in P.E.STRATA:
        held = (tags == tag) & ~fit
        predictions = {k: v[held] for k, v in probs.items()}
        scores = {k: P.measures(p, cuts[k]) for k, p in predictions.items()}
        summary = dict(n_held=int(held.sum()), n_groups=len(np.unique(groups[held])), scores=scores)
        if tag != 'shifted_plain':
            primary = {k: predictions[k] for k in ('original', 'calibrated', 'last', 'multi')}
            pooling = {k: predictions[k] for k in ('original', 'last', 'last_rich', 'multi')}
            summary['paired'] = P.bootstrap(primary, groups[held], cuts, n_boot)
            summary['paired'].update(P.bootstrap(pooling, groups[held], cuts, n_boot))
        report[tag] = summary
        print(tag, {k: [float(row[m]) for m in ('accuracy', 'any_auc', 'any_fpr_at_half')]
                    for k, row in scores.items()}, flush=True)
    return dict(groups=report, cuts=cuts, fits=fits,
                fit_ids=np.unique(ids[fit]).tolist(), held_ids=np.unique(ids[~fit]).tolist())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('control', 'views', 'out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(3)
    torch.set_num_interop_threads(1)
    prov = provenance.collect(seed=P.SEED, config=dict(n_boot=P.N_BOOT, ridge=P.RIDGE,
                              pooling=['mean', 'population_std', 'max'], split='D169-pooled', device='cpu'),
                              dataset_version='Stage 3 multiscale validation probe', entry_point=__file__,
                              repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh output')
    results = compare(*inputs(args.control, args.views))
    results.update(control_record=file_sha256(P.N.PRIMARY), views_record=file_sha256(P.E.VIEWS))
    write_results(args.out, results=results, provenance=prov)
