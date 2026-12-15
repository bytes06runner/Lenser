"""D-179 offline integrity and matched development evaluation of the spatial pilot."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
import torch
import yaml
from scipy.special import softmax
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_spatial_job as J
from scripts import s3_multiscale as M
from scripts import s3_noise_probe as P
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

PIN = '42783e6556a72d4ad7c45ea081fecfbc4f97a01a'
NAMES = ['original'] + [f'{k}_{s}' for s in J.SETTINGS['seeds'] for k in J.ARMS]


def verify(folder, doc):
    r = doc['results']
    meta = doc['provenance']
    parent = read_results(J.PARENT)
    cfg = yaml.safe_load((ROOT / J.CFG).read_text())
    if (meta['git_dirty'] or meta['git_commit'] != PIN or meta['seed'] != J.SEED or
            meta['config'] != dict(cfg=cfg, settings=J.SETTINGS, arms=list(J.ARMS))):
        raise ValueError('unexpected job provenance')
    if (r['parent'] != file_sha256(J.PARENT) or parent['provenance']['git_dirty']
            or r['state'] != parent['results']['models']['teacher_off']['state']
            or r['manifests'] != json.loads((ROOT/J.job.INPUT_MANIFEST).read_text())['merged']):
        raise ValueError('wrong parent, encoder or bank')
    train = r['training']
    ids = np.asarray(train['lens_ids'])
    flag = np.asarray(train['clean'])
    if (ids.shape != (J.SETTINGS['clean'] + J.SETTINGS['shifted'],)
            or flag.shape != ids.shape or flag.dtype != bool or flag.sum() != J.SETTINGS['clean']
            or len(np.unique(ids)) != len(ids) or ids.min() < 15000 or ids.max() >= 30000):
        raise ValueError('invalid training sample')
    seen = set()
    for seed in J.SETTINGS['seeds']:
        run = train['runs'][str(seed)]
        path = folder/f'heads_{seed}.pt'
        if file_sha256(path) != run['sha256']:
            raise ValueError('head file mismatch')
        weights = torch.load(path, weights_only=True, map_location='cpu')
        for arm in J.ARMS:
            history = np.asarray(run['history'][arm])
            if history.shape != (J.SETTINGS['epochs'], 2) or not np.isfinite(history).all():
                raise ValueError('incomplete training history')
            model = J.L.SpatialHead()
            model.load_state_dict(weights[arm])
            digest = J.train.sha_state(model)
            if digest in seen or digest != run['states'][arm] or not all(torch.isfinite(t).all() for t in model.parameters()):
                raise ValueError('duplicate or invalid state')
            seen.add(digest)


def inputs(folder):
    path = folder / 'spatial.json'
    doc = read_results(path)
    verify(folder, doc)
    arrays = []
    for tag in P.E.STRATA:
        record = doc['results']['views'][tag]
        view = folder / (tag + '.npz')
        if file_sha256(view) != record['sha256']:
            raise ValueError('prediction digest mismatch')
        with np.load(view) as f:
            z, ids, keys = f['logits'], f['ids'], f['keys']
            if (f['names'].tolist() != NAMES or z.shape != (len(NAMES), record['n'], 3, 3)
                    or ids.shape != keys.shape or ids.shape != (record['n'],)
                    or not np.isfinite(z).all() or not np.all((keys < 0) | (keys == ids))):
                raise ValueError('unexpected prediction format')
            arrays.append((z.transpose(1, 0, 2, 3), ids, keys, np.full(len(ids), tag)))
    z, ids, keys, tags = [np.concatenate(a) for a in zip(*arrays)]
    if not np.array_equal(np.sort(ids[tags != 'clean']), np.arange(2000)):
        raise ValueError('incomplete validation bank')
    return z, ids, keys, tags


def measures(p, cut):
    row = P.measures(p, cut)
    neg, pos = P.E.pairs(p)['any']
    reference = roc_auc_score(np.r_[np.zeros(neg.size), np.ones(pos.size)], np.r_[neg, pos.ravel()])
    if not np.isclose(row['any_auc'], reference, atol=1.e-12, rtol=0):
        raise ValueError('AUC disagreement')
    return row


def evaluate(z, ids, keys, tags, n_boot=P.N_BOOT):
    groups, fit = M.grouped(ids, keys, tags)
    cal = fit & (tags != 'clean')
    scores = softmax(z.astype(float), axis=-1)
    members = {name: scores[:, i] for i, name in enumerate(NAMES)}
    # The last arm in each bootstrap call is aligned. Keep these contrasts explicit.
    probs = {'original': members['original']}
    for k in J.ARMS:
        probs[k] = np.mean([members[f'{k}_{s}'] for s in J.SETTINGS['seeds']], axis=0)
    cuts = {k: P.E.threshold(1-p[cal, 1:, 0]) for k, p in {**members, **probs}.items()}
    report = {}
    for tag in P.E.STRATA:
        mask = ~fit & (tags == tag)
        pred = {k: p[mask] for k, p in probs.items()}
        summary = {k: measures(p, cuts[k]) for k, p in pred.items()}
        by_seed = {k: measures(p[mask], cuts[k]) for k, p in members.items() if k != 'original'}
        row = dict(n=int(mask.sum()), groups=len(np.unique(groups[mask])), scores=summary, members=by_seed)
        if tag != 'shifted_plain':
            paired = {}
            for middle in [('unassisted', 'relocated'), ('relocated', 'unassisted')]:
                order = ('original', *middle, 'aligned')
                delta = P.bootstrap({k: pred[k] for k in order}, groups[mask], cuts, n_boot)
                paired.update({k: v for k, v in delta.items() if k.startswith('aligned_minus_')})
            if set(paired) != {'aligned_minus_' + k for k in ('original', 'unassisted', 'relocated')}:
                raise ValueError('missing contrast')
            row['paired'] = paired
        report[tag] = row
        print(tag, {k: [float(d[m]) for m in ('accuracy','any_auc','any_fpr_at_half')] for k,d in summary.items()})
    return dict(cuts=cuts, fit_ids=np.unique(ids[fit]).tolist(), held_ids=np.unique(ids[~fit]).tolist(),
                groups=report)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    prov = provenance.collect(seed=P.SEED, config=dict(job_pin=PIN, n_boot=P.N_BOOT, settings=J.SETTINGS,
                              primary='shifted_varied any_auc', split='D169-pooled'),
                              dataset_version='Stage 3 spatial development comparison',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh output')
    result = evaluate(*inputs(args.folder))
    result['record'] = file_sha256(args.folder/'spatial.json')
    write_results(args.out, results=result, provenance=prov)
