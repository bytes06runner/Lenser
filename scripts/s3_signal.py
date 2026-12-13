"""Development diagnostic: class offsets and same-lens injection response."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp, softmax
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import write_results

RAW = ROOT / "results/kaggle/p6_s3_familiarity/v1/familiarity.json"
REVIEW = ROOT / "results/p6/s3_familiarity_review_v1.json"
SEED = 20261213


def logits(p):
    return np.log(np.clip(p.astype(float), 1e-15, 1))


def offsets(p):
    """Minimize balanced triplet log loss, fixing the first intercept for identifiability."""
    z = logits(p).reshape(-1, 3)

    def objective(x):
        u = z + np.r_[0., x]
        return (logsumexp(u, axis=1).mean() - u.mean(),
                (softmax(u, axis=1).mean(0) - 1/3)[1:])

    fit = minimize(objective, np.zeros(2), jac=True, method='BFGS', options={'gtol': 1e-8})
    if not fit.success or not np.isfinite(fit.x).all():
        raise ValueError(fit.message)
    return np.r_[0., fit.x]


def scores(p):
    # Renders, lenses, truth, class. Only the last axis is available to the decision rule.
    hits = (p.argmax(-1) == np.arange(3)).mean(axis=(0, 1))
    brier = ((p - np.eye(3))**2).sum(-1).mean(axis=(0, 1))
    out = dict(accuracy=float(hits.mean()), recall=hits.tolist(), brier=float(brier.mean()),
               worst_class_brier=float(brier.max()), n_lenses=p.shape[1])
    for k, name in [(1, 'cdm'), (2, 'axion')]:
        target = p[:, :, [0, k], k]
        diff = target[:, :, 1] - target[:, :, 0]
        out[name] = dict(auc=float(roc_auc_score(np.tile([0, 1], diff.size), target.ravel())),
                         paired_win=float((diff > 0).mean() + .5 * (diff == 0).mean()),
                         mean_response=float(diff.mean()))
    return out


def run(folder, bank):
    review = json.loads(REVIEW.read_text())['results']
    if review['raw_sha256'] != file_sha256(RAW):
        raise ValueError('review mismatch')
    r = json.loads(RAW.read_text())['results']
    if file_sha256(bank / 'BANK.json') != r['manifests']['bank_val']:
        raise ValueError('unexpected bank')
    meta = {}
    for name, digest in json.loads((bank / 'BANK.json').read_text())['files'].items():
        if not name.endswith('.json'):
            continue
        if file_sha256(bank / name) != digest:
            raise ValueError(name)
        for item in json.loads((bank / name).read_text()):
            meta[item['index']] = item
    views, groups = {}, {}
    for key in ('clean', 'shifted_plain', 'shifted_random'):
        path = folder / (key + '.npz')
        if file_sha256(path) != r[key]['predictions_sha256']:
            raise ValueError(key)
        with np.load(path) as f:
            views[key] = f['probabilities']
            ids = f['rows'][:, -1]
        if any(meta[i]['r0_lens'] != (key != 'shifted_random') for i in ids):
            raise ValueError('stratum mismatch')
        if key == 'shifted_random':
            kinds = np.array([meta[i]['world']['substructure_model'] for i in ids])
            groups = {str(kind): kinds == kind for kind in np.unique(kinds)}
    out = {}
    for m, size in enumerate(review['sizes']):
        # Shared first training band. No lens type, tier or other truth supplied at prediction time.
        fit = np.concatenate([views[k][:, :, m, 0] for k in ('shifted_plain', 'shifted_random')], axis=1)
        bias = offsets(fit)
        results = {'offsets': bias.tolist()}
        for key, data in views.items():
            p = data[:, :, m, -1].astype(float)
            q = softmax(logits(p) + bias, axis=-1)
            for label, mask in {key: slice(None), **(groups if key == 'shifted_random' else {})}.items():
                results[label] = {'raw': scores(p[:, mask]), 'adjusted': scores(q[:, mask])}
        out[str(size)] = results
    return {'models': out, 'input_sha256': file_sha256(RAW), 'review_sha256': file_sha256(REVIEW)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for arg in ('folder', 'bank', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    prov = provenance.collect(seed=SEED, config={'fit': 'shared training band, all shifted paints'},
                              dataset_version='D-167 development', entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh output')
    result = run(args.folder, args.bank)
    write_results(args.out, results=result, provenance=prov)
    for n, d in result['models'].items():
        for name, s in d.items():
            if name != 'offsets':
                print(n, name, *[np.round([z['accuracy'], z['recall'][0], z['brier'], z['worst_class_brier'],
                                           z['cdm']['auc'], z['cdm']['paired_win']], 4) for z in s.values()])
