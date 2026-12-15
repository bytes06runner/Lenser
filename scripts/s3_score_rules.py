"""D-181. Exploratory single-image readouts using only class scores.

The original and all spatial heads are fixed. Fit on the calibration side of
D-179 only. No simulator flags, paired images, true class or lens ID at inference.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.special import log_softmax, softmax
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_spatial_review as R
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

PARENT = ROOT / 'results/p6/s3_spatial_review_v1.json'
TREE = dict(loss='log_loss', learning_rate=.08, max_iter=60, max_leaf_nodes=7,
            min_samples_leaf=80, l2_regularization=2., early_stopping=False, random_state=181)


def features(z):
    # Independent per image. No normalization over scenes or the triplet dimension.
    if z.ndim != 3 or z.shape[1:] != (len(R.NAMES), 3) or not np.isfinite(z).all():
        raise ValueError('bad scores')
    margin = z[..., 1:] - z[..., :1]
    base = margin[:, 0]
    residuals = []
    for arm in R.J.ARMS:
        use = [i for i, name in enumerate(R.NAMES) if name.startswith(arm + '_')]
        residuals.append(margin[:, use].mean(1) - base)
    return dict(dirichlet=log_softmax(z[:, 0], axis=-1), boosted=base,
                stacked=np.column_stack([base] + residuals))


def predict(z, fit):
    original = softmax(z[:, 0].astype(float), axis=-1)
    out = {'original': original}
    flat = z.transpose(0, 2, 1, 3).reshape(-1, len(R.NAMES), 3).astype(float)
    train = np.repeat(fit, 3)
    labels = np.tile(np.arange(3), len(z))
    for name, data in features(flat).items():
        if name == 'dirichlet':
            model = LogisticRegression(C=1., solver='lbfgs', max_iter=1000, tol=1.e-8)
        else:
            model = HistGradientBoostingClassifier(**TREE)
        model.fit(data[train], labels[train])
        if name == 'dirichlet' and max(model.n_iter_) >= model.max_iter:
            raise ValueError('logistic fit did not converge')
        if not np.array_equal(model.classes_, np.arange(3)):
            raise ValueError('wrong class order')
        out[name] = model.predict_proba(data).reshape(-1, 3, 3)
    return out


def evaluate(z, ids, keys, tags, n_boot=R.P.N_BOOT):
    groups, fit = R.M.grouped(ids, keys, tags)
    cal = fit & (tags != 'clean')
    scores = predict(z, cal)
    adjust, calibration = R.P.calibrate(z[cal, 0].astype(float))
    scores['scaled'] = softmax(adjust(z[:, 0].astype(float)), axis=-1)
    cuts = {k: R.P.E.threshold(1-p[cal, 1:, 0]) for k, p in scores.items()}
    report = {}
    for tag in R.P.E.STRATA:
        held = ~fit & (tags == tag)
        pred = {k: v[held] for k, v in scores.items()}
        stats = {k: R.measures(v, cuts[k]) for k, v in pred.items()}
        row = dict(scores=stats, n=int(held.sum()), n_groups=len(np.unique(groups[held])))
        if tag != 'shifted_plain':
            row['paired'] = R.P.bootstrap({k: pred[k] for k in ('original', 'dirichlet', 'boosted', 'stacked')},
                                          groups[held], cuts, n_boot)
            row['paired'].update(R.P.bootstrap({k: pred[k] for k in ('original', 'scaled', 'boosted', 'dirichlet')},
                                                groups[held], cuts, n_boot))
            row['mean_brier_change'] = mean_brier(pred, groups[held], n_boot)
        report[tag] = row
        print(tag, {k: [round(float(v[m]), 5) for m in ('accuracy','any_auc','any_fpr_at_half',
                    'worst_class_brier')] for k,v in stats.items()}, flush=True)
    return dict(cuts=cuts, calibration=calibration, groups=report, uniform_brier=2/3, fit_ids=np.unique(ids[fit]).tolist(),
                held_ids=np.unique(ids[~fit]).tolist())


def mean_brier(pred, keys, n_boot):
    _, inv = np.unique(keys, return_inverse=True)
    count = np.bincount(inv)
    idx = np.random.default_rng(R.P.SEED).integers(len(count), size=(n_boot, len(count)))
    result = {}
    def loss(p):
        return ((p - np.eye(3))**2).sum(-1).mean(1)
    for name, p in pred.items():
        difference = loss(p) - loss(pred['original'])
        total = np.bincount(inv, weights=difference)
        sample = total[idx].sum(1)/count[idx].sum(1)
        result[name] = dict(delta=difference.mean(), ci95=np.quantile(sample, [.025, .975]).tolist())
    return result


def run(folder):
    ref = read_results(PARENT)
    if ref['provenance']['git_dirty'] or ref['results']['record'] != file_sha256(folder / 'spatial.json'):
        raise ValueError('wrong prediction parent')
    results = evaluate(*R.inputs(folder))
    for key in ('fit_ids', 'held_ids'):
        if results[key] != ref['results'][key]:
            raise ValueError('changed partition')
    for tag, row in results['groups'].items():
        if row['scores']['original'] != ref['results']['groups'][tag]['scores']['original']:
            raise ValueError('original baseline did not reproduce')
    results['parent'] = file_sha256(PARENT)
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    prov = provenance.collect(seed=R.P.SEED, config=dict(tree=TREE, logistic_C=1., n_boot=R.P.N_BOOT,
                              primary='shifted_varied boosted_minus_original any_auc', split='D169-pooled',
                              fit='shifted only', clean_accuracy_tolerance=.01),
                              packages=(*provenance.DEFAULT_PACKAGES, 'scikit-learn'),
                              dataset_version='D-179 exploratory decision rules',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh output')
    write_results(args.out, results=run(args.folder), provenance=prov)
