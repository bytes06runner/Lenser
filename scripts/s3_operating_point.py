"""Development-only pooled operating point. Split by source for COSMOS, otherwise by lens."""
import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np
import torch
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_lens_eval as E
from lenser import metrics, provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

SEED = 617305
N_BOOT = 2000
OLD = 'results/kaggle/p6_s3_m7_teacher_compare/v1/s3train/student_n15000_s0_teacher_off/results.json'


def clusters(ids, family, galaxy):
    """Distinct key spaces for validation source rows and synthetic-source lens rows."""
    return np.where(family == 0, -1 - galaxy.astype(np.int64), ids.astype(np.int64))


def split(keys):
    return np.array([bool(hashlib.sha256(f'D169-pooled-{i}'.encode()).digest()[0] & 1) for i in keys])


def rates(p, cal, score, plain):
    # Fit one pooled threshold per model. Never use the simulator group to decide.
    any_score = 1 - p[:, :, 0]
    cut = E.threshold(any_score[cal, 1:])
    hit = any_score >= cut
    out = {'threshold': cut}
    for label, mask in [('pooled', score), ('plain', score[plain[score]]), ('varied', score[~plain[score]])]:
        out[label + '_false_alarm'] = hit[mask, 0].mean()
        out[label + '_recovery'] = hit[mask, 1:].mean()
        out[label + '_cdm_recovery'] = hit[mask, 1].mean()
        out[label + '_axion_recovery'] = hit[mask, 2].mean()
    return out


def compare(predictions, keys, plain, n_boot=N_BOOT):
    unique, inverse = np.unique(keys, return_inverse=True)
    cal = split(unique)
    rng = np.random.default_rng(SEED)
    groups = np.argsort(inverse, kind='stable')
    where = np.cumsum(np.bincount(inverse))
    members = np.split(groups, where[:-1])
    sides = [np.flatnonzero(cal), np.flatnonzero(~cal)]
    def sample(resample):
        return [np.concatenate([members[i] for i in (rng.choice(u, len(u)) if resample else u)])
                for u in sides]
    a, b = sample(False)
    scores = {name: rates(p, a, b, plain) for name, p in predictions.items()}
    columns = list(next(iter(scores.values())))
    draws = {name: np.empty((n_boot, len(columns))) for name in scores}
    for i in range(n_boot):
        train, test = sample(True)
        for name, p in predictions.items():
            draws[name][i] = list(rates(p, train, test, plain).values())
    if set(scores) == set(E.ARMS):
        base, new = E.ARMS
        delta = 'intervention_minus_control'
        scores[delta] = {k: scores[new][k] - scores[base][k] for k in columns}
        draws[delta] = draws[new] - draws[base]
    cis = {name: dict(zip(columns, np.quantile(x, [.025, .975], axis=0).T.tolist()))
           for name, x in draws.items()}
    return dict(calibration_lenses=len(a), scoring_lenses=len(b), scoring_plain=int(plain[b].sum()),
                scores=scores, ci95=cis)


def run(runs, folder, historical):
    view = read_results(E.VIEWS)
    cfg = yaml.safe_load((ROOT / E.CFG).read_text())
    if view['provenance']['git_dirty'] or view['provenance']['config']['cfg'] != cfg:
        raise ValueError('unexpected view record')
    models, refs = {}, {}
    for arm in E.ARMS[:1] if historical else E.ARMS:
        path = runs / f'student_n15000_s0_{arm}'
        doc = read_results(path / 'results.json')
        if historical:
            if file_sha256(path / 'results.json') != file_sha256(ROOT / OLD):
                raise ValueError('unexpected historical reference')
        else:
            E.verify(doc, arm, cfg, view['results']['manifests'])
        model = E.T.FiLMResNet18(pretrained=False)
        model.load_state_dict(torch.load(path / 'student.pt', map_location='cpu', weights_only=True)['state'])
        if E.train.sha_state(model) != doc['results']['model_sha256']:
            raise ValueError('wrong weights')
        models[arm] = model.eval()
        refs[arm] = file_sha256(path / 'results.json')
    ids, keys, plain = [], [], []
    predictions = {k: [] for k in models}
    for name in E.STRATA[1:]:
        path = folder / (name + '.npz')
        if file_sha256(path) != view['results']['views'][name]['sha256']:
            raise ValueError('invalid views')
        with np.load(path) as d:
            keys.append(clusters(d['ids'], d['family'], d['galaxy']))
            ids.append(d['ids'])
            plain.append(np.full(len(d['ids']), name == 'shifted_plain'))
            x = torch.from_numpy(d['x']).flatten(0, 1).unsqueeze(1)
            c = torch.from_numpy(np.repeat(d['cond'], 3, axis=0))
        for arm, model in models.items():
            logits = E.T.predict(model, x, c, batch_size=64, amp=False)
            if not np.isfinite(logits).all():
                raise ValueError('invalid prediction')
            predictions[arm].append(metrics.softmax(logits).reshape(-1, 3, 3))
    ids, keys = np.concatenate(ids), np.concatenate(keys)
    if not np.array_equal(np.sort(ids), np.arange(2000)):
        raise ValueError('expected one shifted triplet per lens')
    result = compare({k: np.concatenate(v) for k, v in predictions.items()}, keys, np.concatenate(plain))
    print(result['scores'], flush=True)
    return dict(result, calibration_ids=ids[split(keys)].tolist(), view_sha256=file_sha256(E.VIEWS),
                training_records=refs)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for arg in ('runs', 'folder', 'out'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('--historical', action='store_true')
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    prov = provenance.collect(seed=SEED, config=dict(historical=args.historical, n_boot=N_BOOT),
                              dataset_version='D-169 shifted validation', entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires a clean checkout and fresh output')
    write_results(args.out, results=run(args.runs, args.folder, args.historical), provenance=prov)
