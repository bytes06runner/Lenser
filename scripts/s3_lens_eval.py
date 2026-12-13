"""D-169 matched development evaluation. Report all arms, with lens-paired uncertainty."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import torch
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.s3_lens_views import CFG, SEED, STRATA, train
from lenser import metrics, provenance, s3_train as T
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

PIN = 'e804816b6c05dde6af65bbeee0f333ff9ab1128e'
ARMS = ('teacher_off', 'lens_groups')
VIEWS = ROOT / 'results/p6/s3_lens_views_v1.json'
N_BOOT = 2000
BOOT_SEED = 617304


def verify(doc, arm, cfg, manifests):
    prov, r = doc['provenance'], doc['results']
    fp = r['fingerprint']
    expected = train.apply_ablation(cfg, arm)[0]
    args = prov['config']['args']
    digest = hashlib.sha256(json.dumps(expected, sort_keys=True).encode()).hexdigest()
    if (prov['git_dirty'] or prov['git_commit'] != PIN or fp['commit'] != PIN
            or prov['config']['cfg'] != expected or fp['config_sha256'] != digest
            or fp['bank_manifests'] != manifests or args['teacher'] is not None):
        raise ValueError('unexpected training provenance')
    for obj in (r, fp, args):
        if (obj['stage'], obj['ablation'], obj['seed'], obj['n_lenses']) != ('student', arm, 0, 15000):
            raise ValueError('wrong training arm')
    if r['train_spec'] != T.TrainSpec(**expected['train'], batch=T.BatchSpec(**expected['batch'])).to_dict():
        raise ValueError('unexpected schedule')
    steps, freq = cfg['train']['steps'], cfg['train']['eval_every']
    history = r['history']
    if (r['steps'] != steps or r['bad_steps'] or r['skipped_steps']
            or [h['step'] for h in history] != list(range(freq, steps + 1, freq))):
        raise ValueError('incomplete schedule or skipped losses')
    for h in history:
        w = np.asarray(h['dro_weights'])
        if (len(w) != (45 if arm == 'lens_groups' else 27) or not (w > 0).all()
                or not np.isclose(w.sum(), 1) or max(map(int, h['group_brier'])) >= 27):
            raise ValueError('wrong training or validation groups')
    best = min(history, key=lambda h: h['worst_group_brier'])
    if best['step'] != r['best_step'] or not np.isclose(best['worst_group_brier'],
                                                        r['val_final']['worst_group_brier'], atol=1e-5):
        raise ValueError('checkpoint mismatch')
    gap = r['memorisation']
    if gap['bar'] != .01 or gap['gap'] != gap['seen_accuracy'] - gap['unseen_accuracy']:
        raise ValueError('incorrect familiarity record')
    return dict(best_step=best['step'], gap=gap, passes_gap=gap['gap'] <= gap['bar'],
                selected=r['val_final'], last=history[-1], state=r['model_sha256'])


def threshold(positive):
    # First empirical ROC point reaching at least half the injections, ties included.
    cut = positive.size // 2
    return np.partition(positive.ravel(), cut)[cut]


def pairs(p):
    return {'any': (1 - p[:, 0, 0], 1 - p[:, 1:, 0]),
            'cdm': (p[:, 0, 1], p[:, 1, 1]),
            'axion': (p[:, 0, 2], p[:, 2, 2])}


def auc(negative, positive):
    """Rank by counting lower and tied smooth scores for each positive."""
    ordered = np.sort(negative)
    below = np.searchsorted(ordered, positive, side='left')
    at_most = np.searchsorted(ordered, positive, side='right')
    return float((below + at_most).mean() / (2 * len(negative)))


def measures(p):
    brier = ((p - np.eye(3))**2).sum(2).mean(0)
    recall = (p.argmax(2) == np.arange(3)).mean(0)
    d = dict(accuracy=recall.mean(), smooth_false_alarm=1-recall[0], cdm_recall=recall[1],
             axion_recall=recall[2], brier=brier.mean(), worst_class_brier=brier.max())
    for k, (negative, positive) in pairs(p).items():
        d[k + '_auc'] = auc(negative, positive)
        t = threshold(positive)
        d[k + '_fpr_at_half'] = (negative >= t).mean()
        d[k + '_recovery'] = (positive >= t).mean()
    return d


def compare(a, b, seed, n_boot=N_BOOT):
    if a.shape != b.shape or a.ndim != 3 or a.shape[1:] != (3, 3):
        raise ValueError('unmatched triplets')
    rng = np.random.default_rng(seed)
    scores = [measures(p) for p in (a, b)]
    names = list(scores[0])
    samples = np.empty((n_boot, len(names)))
    for i in range(n_boot):
        idx = rng.integers(len(a), size=len(a))
        samples[i] = np.subtract(list(measures(b[idx]).values()), list(measures(a[idx]).values()))
    ci = np.quantile(samples, [.025, .975], axis=0)
    delta = {k: dict(estimate=float(scores[1][k]-scores[0][k]), lo=float(ci[0, i]), hi=float(ci[1, i]))
             for i, k in enumerate(names)}
    from sklearn.metrics import roc_curve
    curves = {}
    for arm, p, score in zip(ARMS, (a, b), scores):
        curves[arm] = {}
        for k, (negative, positive) in pairs(p).items():
            labels = np.r_[np.zeros(len(negative)), np.ones(positive.size)]
            values = np.r_[negative, positive.ravel()]
            if not np.isclose(score[k + '_auc'], metrics.binary_auc(values, labels)):
                raise ValueError('AUC disagreement')
            fpr, tpr, _ = roc_curve(labels, values)
            curves[arm][k] = dict(fpr=fpr.tolist(), recovery=tpr.tolist())
    return dict(n_lenses=len(a), curves=curves, scores=dict(zip(ARMS, scores)), intervention_minus_control=delta)


def run(runs, folder):
    record = read_results(VIEWS)
    cfg = yaml.safe_load((ROOT / CFG).read_text())
    if record['provenance']['git_dirty'] or record['provenance']['config']['cfg'] != cfg:
        raise ValueError('wrong view record')
    inputs = record['results']
    models, records, groups = {}, {}, {}
    for arm in ARMS:
        path = runs / f'student_n15000_s0_{arm}'
        doc = read_results(path / 'results.json')
        info = verify(doc, arm, cfg, inputs['manifests'])
        model = T.FiLMResNet18(pretrained=False)
        state = torch.load(path / 'student.pt', map_location='cpu', weights_only=True)
        model.load_state_dict(state['state'])
        if train.sha_state(model) != info['state'] or state['sha256'] != info['state']:
            raise ValueError('wrong model digest')
        models[arm] = model.eval()
        records[arm] = dict(info, record=file_sha256(path / 'results.json'))
    ids = []
    for i, name in enumerate(STRATA):
        path = folder / (name + '.npz')
        view = inputs['views'][name]
        if file_sha256(path) != view['sha256']:
            raise ValueError('wrong views')
        with np.load(path) as f:
            ids.append(f['ids'])
            x = torch.from_numpy(f['x']).flatten(0, 1).unsqueeze(1)
            cond = torch.from_numpy(np.repeat(f['cond'], 3, axis=0))
        if len(x) != 3*view['n'] or len(x) != len(cond):
            raise ValueError('incomplete views')
        ps = []
        for model in models.values():
            z = T.predict(model, x, cond, batch_size=64, amp=False)
            if not np.isfinite(z).all():
                raise ValueError('invalid predictions')
            ps.append(metrics.softmax(z).reshape(-1, 3, 3))
        groups[name] = compare(*ps, BOOT_SEED + i)
        print(name, groups[name]['scores'], flush=True)
    if not np.array_equal(ids[0], ids[1]) or not np.array_equal(np.sort(np.r_[ids[1], ids[2]]), np.arange(2000)):
        raise ValueError('wrong lens assignments')
    return dict(models=records, view_record=file_sha256(VIEWS), groups=groups)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for arg in ('runs', 'folder', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    prov = provenance.collect(seed=BOOT_SEED, config=dict(render_seed=SEED, train_pin=PIN, arms=ARMS, n_boot=N_BOOT),
                              dataset_version='D-169 validation triplets', entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh output')
    write_results(args.out, results=run(args.runs, args.folder), provenance=prov)
