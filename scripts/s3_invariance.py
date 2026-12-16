"""D-192. Use spent development scenes to learn invariance to a changed lens profile."""
import argparse
from pathlib import Path
import sys

import numpy as np
import yaml
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_profile as P
from scripts import s3_halo_scan as H
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_invariance_v1.yaml'
SCAN = ROOT/'results/p6/s3_halo_scan_v1.json'
VIEWS = P.VIEWS


def train(x, cfg):
    """Full logit penalty on the matched difference of standardised measurements.

    For row-vector design X, fit ordinary regularised softmax to X M^(-1/2)
    so the penalty on original coefficients B is trace(B M B^T)/(2C).
    """
    if x.ndim != 4 or x.shape[0] != 4 or x.shape[2] != 3 or not np.isfinite(x).all():
        raise ValueError('expected matched profile triplets')
    result = {}
    for arm in ('reference', 'augmented', 'paired'):
        data = x[:2] if arm == 'reference' else x
        z = data.reshape(-1, x.shape[-1])
        norm = StandardScaler().fit(z)
        scaled = norm.transform(z)
        matrix = np.eye(z.shape[1])
        if arm == 'paired':
            a, b = np.split(scaled, 2)
            matrix += cfg['C']*cfg['penalty']*(b-a).T@(b-a)
        vals, vec = np.linalg.eigh(matrix)
        root = (vec/np.sqrt(vals))@vec.T
        reg = LogisticRegression(C=cfg['C'], max_iter=2000, tol=1.e-8)
        # Keep total loss weight the same when both versions are included.
        reg.fit(scaled@root, np.tile(np.arange(3), len(z)//3),
                sample_weight=np.full(len(z), 2./len(data)))
        if reg.n_iter_.max() >= reg.max_iter:
            raise ValueError('classifier did not converge')
        result[arm] = dict(mean=norm.mean_.tolist(), scale=norm.scale_.tolist(),
                           weight=(reg.coef_@root.T).tolist(), bias=reg.intercept_.tolist())
    return result


def predict(x, w):
    logits = ((x-w['mean'])/w['scale'])@np.asarray(w['weight']).T + w['bias']
    p = np.exp(logits-logits.max(-1, keepdims=True))
    return p/p.sum(-1, keepdims=True)


def evaluate(x, weights, cfg):
    n = cfg['groups']
    if n % 2 or x.shape[:3] != (4, n, 3) or not np.isfinite(x).all():
        raise ValueError('unbalanced or invalid evaluation')
    rng = np.random.default_rng(cfg['seed']+1)
    # Slope assignment alternates by group. Preserve both strata in every draw.
    draws = np.concatenate([2*rng.integers(n//2, size=(cfg['bootstrap'], n//2))+i
                            for i in (0, 1)], axis=1)
    def interval(v):
        return dict(mean=v.mean(), ci=np.quantile(v[draws].mean(1), [.025, .975]).tolist())
    stats, metrics = {}, {}
    for name, w in weights.items():
        prob = predict(x, w)
        labels = prob.argmax(-1)
        correct = labels == np.arange(3)
        brier = ((prob-np.eye(3))**2).sum(-1)
        stats[name] = {}
        for i, view in enumerate(VIEWS):
            row = dict(accuracy=correct[i].mean(), brier=brier[i].mean(),
                       recall=correct[i].mean(0).tolist(), false_rate=1-correct[i,:,0].mean(),
                       confusion=[np.bincount(col, minlength=3).tolist() for col in labels[i].T])
            if i >= 2:
                row['by_slope'] = {str(s): dict(accuracy=correct[i, j::2].mean(),
                                  false_rate=1-correct[i, j::2, 0].mean(),
                                  recall=correct[i, j::2].mean(0).tolist())
                                  for j,s in enumerate(cfg['slopes'])}
            stats[name][view] = row
        metrics[name] = dict(accuracy=correct[2:].mean((0, 2)), brier=brier[2:].mean((0, 2)),
                             false_rate=1-correct[2:,:,0].mean(0),
                             flip=(labels[:2] != labels[2:]).mean((0, 2)))
    contrasts, screens = {}, {}
    for arm in ('augmented', 'paired'):
        contrasts[arm] = {}
        for ref in ('reference', 'original', 'augmented'):
            if ref != arm:
                contrasts[arm][ref] = {m: interval(v-metrics[ref][m]) for m,v in metrics[arm].items()}
        groups = [r for v in VIEWS[2:] for r in stats[arm][v]['by_slope'].values()]
        refs = ('original', 'reference')
        screens[arm] = dict(gain=all(contrasts[arm][r]['accuracy']['ci'][0] > 0 for r in refs),
                         probability=all(contrasts[arm][r]['brier']['ci'][1] < 0 for r in refs),
                         retention=all(stats[arm][v]['accuracy'] >= stats[r][v]['accuracy']-cfg['max_clean_loss']
                                       for v in VIEWS[:2] for r in refs),
                         false_rate=max(g['false_rate'] for g in groups) <= cfg['max_false_rate'],
                         recall=min(min(g['recall']) for g in groups) >= cfg['min_recall'])
    return dict(methods=stats, contrasts=contrasts, screens=screens)


def run(cfg):
    parent, spent, scan = [read_results(p) for p in (P.PARENT, H.PROFILE, SCAN)]
    if (any(d['provenance']['git_dirty'] for d in (parent, spent, scan))
            or spent['provenance']['config']['parent'] != file_sha256(P.PARENT)
            or spent['results']['unconverged']):
        raise ValueError('unverified training source')
    features = P.B.designs(np.array(spent['results']['features']))['bending']
    fitted = train(features, cfg)
    fitted['original'] = parent['results']['fitted']['bending']
    data, meta = P.render(cfg, parent)
    P.D.check(meta['hashes'], spent['results']['hashes']+[v for s in scan['results']['truth'] for v in s])
    x = P.B.designs(data)['bending']
    scores = evaluate(x, fitted, cfg)
    return dict(**meta, **scores, fitted=fitted, features=x.tolist(),
                promising={name:not meta['unconverged'] and all(s.values())
                           for name, s in scores['screens'].items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    cfg = yaml.safe_load(CONFIG.read_text())
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(plan=cfg, fingerprint=stamp,
                              parents=[file_sha256(p) for p in (P.PARENT, H.PROFILE, SCAN)]),
                              dataset_version='P6 fresh profile invariance development',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('clean code and unused output required')
    scores = run(cfg)
    if stamp != provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out, results=scores, provenance=prov)
    saved = read_results(args.out)['results']
    for name, d in saved['methods'].items():
        print(name, [d[v]['accuracy'] for v in VIEWS], d['both']['by_slope'])
    print(saved['contrasts']['paired'], saved['screens'], saved['unconverged'])
