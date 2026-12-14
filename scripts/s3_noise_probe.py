"""Exploratory refit of the final classifier with and without repeat-noise consistency.

All scenes come from the validation bank used for checkpoint selection. Scoring
holds out lens and COSMOS source groups from the refit only. No sealed evaluation.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import torch
from scipy.optimize import minimize
from scipy.special import log_softmax, softmax

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_lens_eval as E
from scripts import s3_noise_controls as N
from scripts.s3_operating_point import split
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

NOISE = ROOT / 'results/p6/s3_noise_controls_v1.json'
SEED = 2026121402
RIDGE = .001
N_BOOT = 2000
WEIGHTS = {'refit': 0., 'consistent': 1.}


def objective(w, x, strength):
    """x[scene, draw, class, feature]. Last column is the intercept.

    Average CE and L2 regularization plus half the mean squared change
    in centered logits across independent draws of the same scene.
    """
    w = w.reshape(-1, 3)
    flat = x.reshape(-1, x.shape[-1])
    logits = (flat @ w).reshape(*x.shape[:-1], 3)
    logp = log_softmax(logits, axis=-1)
    val = -np.diagonal(logp, axis1=-2, axis2=-1).mean()
    grad = (np.exp(logp) - np.eye(3)) / (logits.size // 3)
    diff = logits[:, 0] - logits[:, 1]
    diff -= diff.mean(axis=-1, keepdims=True)
    val += .5 * strength * np.mean(diff ** 2) + .5 * RIDGE * np.sum(w[:-1] ** 2)
    grad[:, 0] += strength * diff / diff.size
    grad[:, 1] -= strength * diff / diff.size
    g = flat.T @ grad.reshape(-1, 3)
    g[:-1] += RIDGE * w[:-1]
    return val, g.ravel()


def fit(x, strength):
    center = x.mean(axis=(0, 1, 2))
    scale = np.sqrt(np.mean(np.sum((x - center)**2, axis=-1)))
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError('invalid training features')
    def design(f):
        return np.concatenate([(f-center)/scale, np.ones((*f.shape[:-1], 1))], axis=-1)
    matrix = design(x)
    sol = minimize(objective, np.zeros(matrix.shape[-1]*3), args=(matrix, strength),
                   method='L-BFGS-B', jac=True, options=dict(gtol=1e-8, ftol=1e-13, maxiter=500))
    if not sol.success or not np.isfinite(sol.fun):
        raise ValueError(sol.message)
    return (lambda f: design(f) @ sol.x.reshape(-1, 3)), dict(objective=sol.fun, steps=sol.nit,
                                                             max_grad=np.abs(sol.jac).max())


@torch.no_grad()
def clean_features(control, views, ids, state):
    path = views / 'clean.npz'
    doc = read_results(E.VIEWS)
    if doc['provenance']['git_dirty'] or file_sha256(path) != doc['results']['views']['clean']['sha256']:
        raise ValueError('clean view mismatch')
    model = E.T.FiLMResNet18(pretrained=False)
    model.load_state_dict(torch.load(control / 'student.pt', map_location='cpu', weights_only=True)['state'])
    if E.train.sha_state(model) != state:
        raise ValueError('wrong encoder')
    model.eval()
    with np.load(path) as f:
        order = {i: r for r, i in enumerate(f['ids'])}
        ix = [order[i] for i in ids]
        if len(order) != len(f['ids']) or (f['family'][ix] == 0).any():
            raise ValueError('expected distinct clean synthetic-source lenses')
        x = torch.from_numpy(f['x'][ix]).flatten(0, 1).unsqueeze(1)
        c = torch.from_numpy(np.repeat(f['cond'][ix], 3, axis=0))
    h = torch.cat([model.features(a, b) for a, b in zip(x.split(48), c.split(48))])
    return h.reshape(len(ids), 3, -1).numpy(), model.net.fc(h).reshape(len(ids), 3, 3).numpy()


def inputs(cache, control, views):
    doc = read_results(NOISE)
    rec = doc['results']
    if doc['provenance']['git_dirty'] or file_sha256(N.PRIMARY) != rec['primary_sha256']:
        raise ValueError('unverified noise controls')
    pieces = []
    for name in N.KINDS:
        path = cache / (name + '.npz')
        ref = rec['groups'][name]
        if file_sha256(path) != ref['sha256']:
            raise ValueError('wrong feature cache')
        with np.load(path) as f:
            if f['ids'].tolist() != ref['ids']:
                raise ValueError('wrong lens order')
            if np.any(np.all(f['logits'][:, 0] == f['logits'][:, 1], axis=(1, 2))):
                raise ValueError('identical repeat logits')
            pieces.append((f['features'][:, :2], f['logits'][:, :2], f['ids'], f['keys'],
                           np.full(len(f['ids']), name)))
    h, z, ids, keys, kinds = [np.concatenate(cols) for cols in zip(*pieces)]
    if len(np.unique(ids)) != len(ids):
        raise ValueError('lens repeated across simulator groups')
    plain = kinds == 'plain'
    hc, zc = clean_features(control, views, ids[plain], rec['model_sha256'])
    # Each clean triplet has unit scene weight and zero repeat penalty.
    h = np.concatenate((h, np.repeat(hc[:, None], 2, axis=1))).astype(float)
    z = np.concatenate((z, np.repeat(zc[:, None], 2, axis=1))).astype(float)
    if not np.isfinite(h).all() or not np.isfinite(z).all():
        raise ValueError('non-finite input')
    return (h, z, np.r_[ids, ids[plain]], np.r_[keys, keys[plain]],
            np.concatenate((kinds, np.full(plain.sum(), 'clean'))))


def calibrate(z):
    """Positive slope plus class offsets, with smooth as the reference offset."""
    def apply(params, raw):
        return params[0]*raw + np.r_[0., params[1:]]
    def fun(params):
        lp = log_softmax(apply(params, z), axis=-1)
        g = (np.exp(lp) - np.eye(3)) / (lp.size // 3)
        return (-np.diagonal(lp, axis1=-2, axis2=-1).mean(),
                np.r_[np.sum(g*z), g.reshape(-1, 3).sum(0)[1:]])
    sol = minimize(fun, [1., 0., 0.], jac=True, method='L-BFGS-B',
                   bounds=[(1e-6, None), (None, None), (None, None)])
    if not sol.success or not np.isfinite(sol.fun):
        raise ValueError(sol.message)
    return lambda raw: apply(sol.x, raw), dict(objective=sol.fun, params=sol.x.tolist())


def measures(one, cut):
    hit = (1 - one[:, :, 0]) >= cut
    return dict(**E.measures(one), fit_cut_false_alarm=hit[:, 0].mean(),
                fit_cut_recovery=hit[:, 1:].mean(), fit_cut_cdm=hit[:, 1].mean(),
                fit_cut_axion=hit[:, 2].mean())


def bootstrap(probs, keys, cuts, n_boot):
    """Paired conditional intervals. No refitting in the bootstrap."""
    unique, rev = np.unique(keys, return_inverse=True)
    members = np.split(np.argsort(rev, kind='stable'), np.cumsum(np.bincount(rev))[:-1])
    rng = np.random.default_rng(SEED)
    metrics = ('accuracy', 'any_auc', 'any_fpr_at_half', 'cdm_auc', 'worst_class_brier',
               'fit_cut_false_alarm', 'fit_cut_recovery', 'fit_cut_cdm', 'fit_cut_axion')
    def values(idx):
        rows = [measures(p[idx], cuts[name]) for name, p in probs.items()]
        return np.array([[row[k] for k in metrics] for row in rows])
    point = values(slice(None))
    draws = np.empty((n_boot, len(probs), len(metrics)))
    for i in range(n_boot):
        idx = np.concatenate([members[j] for j in rng.integers(len(unique), size=len(unique))])
        draws[i] = values(idx)
    result = {}
    for a, b in ((1, 0), (2, 0), (2, 1), (3, 0), (3, 2)):
        lo, hi = np.quantile(draws[:, a] - draws[:, b], [.025, .975], axis=0)
        result[list(probs)[a] + '_minus_' + list(probs)[b]] = {
            k: dict(delta=d, ci95=[l, u]) for k, d, l, u in zip(metrics, point[a]-point[b], lo, hi)}
    return result


def compare(h, z, ids, keys, kinds, n_boot=N_BOOT):
    train = split(keys)
    if set(ids[train]) & set(ids[~train]) or set(keys[train]) & set(keys[~train]):
        raise ValueError('group leakage')
    predictions = {'original': z}
    fits = {}
    adjusted, fits['calibrated'] = calibrate(z[train])
    predictions['calibrated'] = adjusted(z)
    for name, weight in WEIGHTS.items():
        classifier, fits[name] = fit(h[train], weight)
        predictions[name] = classifier(h)
    p = {name: softmax(raw, axis=-1) for name, raw in predictions.items()}
    # One shifted training threshold for each model. Held scores use draw B only.
    shifted_fit = train & (kinds != 'clean')
    cuts = {name: E.threshold(1 - q[shifted_fit, :, 1:, 0]) for name, q in p.items()}
    masks = {kind: kinds == kind for kind in (*N.KINDS, 'clean')}
    masks['varied'] = (kinds != 'plain') & (kinds != 'clean')
    report = {}
    for kind, m in masks.items():
        hold = ~train & m
        held = {name: q[hold, 1] for name, q in p.items()}
        rows = {}
        for name, one in held.items():
            rows[name] = dict(**measures(one, cuts[name]),
                              repeat_disagreement=(one.argmax(-1) != p[name][hold, 0].argmax(-1)).mean())
        row = dict(fit_lenses=int((train & m).sum()), held_lenses=int(hold.sum()),
                   held_clusters=len(np.unique(keys[hold])), scores=rows)
        if kind == 'clean':
            for info in rows.values():
                del info['repeat_disagreement']
        if kind in ('varied', 'clean'):
            row['paired'] = bootstrap(held, keys[hold], cuts, n_boot)
        report[kind] = row
        print(kind, {k: (v['accuracy'], v['any_auc'], v['any_fpr_at_half']) for k, v in rows.items()}, flush=True)
    return dict(fits=fits, train_cuts=cuts, groups=report,
                fit_ids=np.unique(ids[train]).tolist(), score_ids=np.unique(ids[~train]).tolist())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('cache', 'control', 'views', 'out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    prov = provenance.collect(seed=SEED, config=dict(ridge=RIDGE, weights=WEIGHTS, n_boot=N_BOOT,
                              split='D169-pooled', held_draw='B', device='cpu'),
                              dataset_version='Stage 3 exploratory validation classifier refit',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh output')
    results = compare(*inputs(args.cache, args.control, args.views))
    results.update(noise_record=file_sha256(NOISE), views_record=file_sha256(E.VIEWS))
    write_results(args.out, results=results, provenance=prov)
