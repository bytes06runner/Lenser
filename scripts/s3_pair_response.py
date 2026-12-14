"""Post hoc development test of within-scene logit response versus across-scene ranking."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_final_step as F
from scripts import s3_lens_eval as E
from scripts.s3_operating_point import clusters
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

SEED = 617306
FINAL = ROOT / 'results/p6/s3_lens_final_step_v1.json'


def response(z, k, keys):
    margin = z[:, :, k] - z[:, :, 0]
    a, b = margin[:, 0], margin[:, k]
    diff = b - a
    wins = (diff > 0).astype(float) + .5 * (diff == 0)
    _, inv = np.unique(keys, return_inverse=True)
    counts = np.bincount(inv)
    totals = np.bincount(inv, weights=wins)
    rng = np.random.default_rng(SEED)
    draws = rng.integers(len(counts), size=(2000, len(counts)))
    boot = totals[draws].sum(1) / counts[draws].sum(1)
    return dict(n_lenses=len(a), n_clusters=len(counts), paired_win=float(wins.mean()),
                paired_ci=np.quantile(boot, [.025, .975]).tolist(), unpaired_auc=E.auc(a, b),
                mean_change=float(diff.mean()), median_change=float(np.median(diff)),
                smooth_sd=float(a.std()), change_sd=float(diff.std()))


def run(runs, checkpoints, views, bank):
    primary = read_results(F.PRIMARY)['results']
    final = read_results(FINAL)['results']
    if primary['view_record'] != file_sha256(E.VIEWS) or final['primary_sha256'] != file_sha256(F.PRIMARY):
        raise ValueError('comparison mismatch')
    record = read_results(E.VIEWS)['results']
    if file_sha256(bank / 'BANK.json') != record['manifests']['bank_val']:
        raise ValueError('wrong bank')
    meta = {}
    for name, digest in json.loads((bank / 'BANK.json').read_text())['files'].items():
        if name.endswith('.json'):
            if file_sha256(bank / name) != digest:
                raise ValueError('bad shard')
            for item in json.loads((bank / name).read_text()):
                meta[item['index']] = item
    models = {}
    for arm in E.ARMS:
        folder = f'student_n15000_s0_{arm}'
        path = runs / folder
        info = primary['models'][arm]
        if file_sha256(path / 'results.json') != info['record']:
            raise ValueError('wrong training record')
        model = E.T.FiLMResNet18(pretrained=False)
        model.load_state_dict(torch.load(path / 'student.pt', map_location='cpu', weights_only=True)['state'])
        if E.train.sha_state(model) != info['state']:
            raise ValueError('invalid weights')
        models[arm] = model.eval()
        if info['best_step'] != info['last']['step']:
            model, ref = F.checkpoint(checkpoints / folder / 'checkpoint.pt', read_results(path / 'results.json'))
            if ref != final['models'][arm]:
                raise ValueError('wrong terminal checkpoint')
            models[arm + '_final'] = model
    scores = {}
    for group in E.STRATA[1:]:
        path = views / (group + '.npz')
        if file_sha256(path) != record['views'][group]['sha256']:
            raise ValueError('wrong render')
        with np.load(path) as f:
            x = torch.from_numpy(f['x']).flatten(0, 1).unsqueeze(1)
            c = torch.from_numpy(np.repeat(f['cond'], 3, axis=0))
            keys = clusters(f['ids'], f['family'], f['galaxy'])
            kinds = np.array([meta[i]['world'].get('substructure_model', 'plain') for i in f['ids']])
        masks = {group: np.ones(len(keys), bool)}
        if group == 'shifted_varied':
            masks.update({str(kind): kinds == kind for kind in np.unique(kinds)})
        for arm, model in models.items():
            z = E.T.predict(model, x, c, batch_size=64, amp=False).reshape(-1, 3, 3).astype(float)
            if not np.isfinite(z).all():
                raise ValueError('invalid prediction')
            for name, mask in masks.items():
                scores.setdefault(name, {})[arm] = {k: response(z[mask], label, keys[mask])
                                                     for label, k in [(1, 'cdm'), (2, 'axion')]}
            print(group, arm, flush=True)
    return dict(scores=scores, final_sha256=file_sha256(FINAL), views_sha256=file_sha256(E.VIEWS))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for arg in ('runs', 'checkpoints', 'views', 'bank', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    prov = provenance.collect(seed=SEED, config={'bootstrap': 2000, 'contrast': 'injection logit minus smooth logit'},
                              dataset_version='D-169 shifted validation', entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh destination')
    result = run(args.runs, args.checkpoints, args.views, args.bank)
    write_results(args.out, results=result, provenance=prov)
