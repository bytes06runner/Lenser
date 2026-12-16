"""D-189. Compare residual features with a directional lens-response scan and its rotated control."""
import argparse
from dataclasses import replace, asdict
from pathlib import Path
import sys

import numpy as np
import yaml
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_cross_arc as D
from lenser import provenance
from lenser.bending import Bending
from lenser.hashing import file_sha256, assert_disjoint
from lenser.results_io import read_results, write_results

G = D.G
CONFIG = ROOT/'configs/p6_s3_bending_v1.yaml'
VIEWS = ('smooth', 'knots')


def instrument(plan, old):
    sim, cosmo, _ = G.H.setup(old['base'])
    s = replace(sim.s, psf_fwhm=old['plan']['psf_arcsec'], supersampling=plan['render_sampling'])
    fit = G.AngularFit(s.pix_scale, s.psf_fwhm, s.background_rms*10**s.log10_exp_time_range[0],
                       old['base']['fit']['half_width'], plan['max_nfev'], sampling=plan['sampling'])
    return D.L.R.conditions(s, old['mix'])[:2], cosmo, Bending(fit, plan)


def render(plan, old):
    settings, cosmo, probe = instrument(plan, old)
    previous = D.previous()+read_results(ROOT/'results/p6/s3_cross_arc_v1.json')['results']['hashes']
    groups, blocks, statuses = [], [], []
    for side in range(2):
        data, table = [], []
        for s, view in zip(settings, VIEWS):
            sim = G.H.dl.DeepLenseLikeSimulator(s)
            values, rows = [], []
            for i in range(plan['groups']):
                images, row = G.H.draw_group(sim, cosmo, dict(old['base'], seed=plan['seed']), side, i)
                rows.append(row)
                triplet = []
                for image in images[1, :3]:
                    v, record = probe.measure(image, old['plan'])
                    triplet.append(v)
                    statuses.append(record)
                values.append(triplet)
            table.append(rows)
            data.append(values)
            print('measured', side, view, flush=True)
        D.check(table, previous)
        previous.extend(table)
        groups.append(table)
        blocks.append(data)
    return np.array(blocks), dict(settings=[asdict(s) for s in settings],
        split_hashes=[G.H.digest(side) for side in groups], fits=statuses,
        hashes=[[[{k: g[k] for k in ('id', 'macro', 'source', 'images')} for g in view]
                  for view in side] for side in groups],
        unconverged=sum(min(t['rigid'], t['flexible']) <= 0 for t in statuses))


def designs(x):
    base, fields = x[..., :8], x[..., 8:]
    physical, rotated = np.split(fields, 2, axis=-1)
    return dict(source=base, radial=np.concatenate([base, physical[..., :2]], -1),
                rotated=np.concatenate([base, rotated], -1),
                bending=np.concatenate([base, physical], -1))


def train(features, cfg):
    result = {}
    for name, x in designs(features).items():
        model = make_pipeline(StandardScaler(), LogisticRegression(C=cfg['C'], max_iter=1000))
        model.fit(x.reshape(-1, x.shape[-1]), np.tile(np.arange(3), 2*cfg['groups']))
        norm, reg = model.steps[0][1], model.steps[1][1]
        if reg.n_iter_.max() >= reg.max_iter:
            raise ValueError('nonconverged readout')
        result[name] = dict(mean=norm.mean_.tolist(), scale=norm.scale_.tolist(),
                            weight=reg.coef_.tolist(), bias=reg.intercept_.tolist())
    return result


def predict(features, fitted):
    out = {}
    for name, x in designs(features).items():
        w = fitted[name]
        z = ((x-w['mean'])/w['scale'])@np.asarray(w['weight']).T+w['bias']
        power = np.exp(z-z.max(-1, keepdims=True))
        out[name] = power/power.sum(-1, keepdims=True)
    return out


def assess(x, cfg):
    n = cfg['groups']
    width = 8 + 2*(2 + 3*len(cfg['lengths']))
    if x.shape != (2, 2, n, 3, width) or not np.isfinite(x).all():
        raise ValueError('incomplete measurement array')
    fitted = train(x[0], cfg)
    scores, stats = {}, {}
    for name, p in predict(x[1], fitted).items():
        labels = p.argmax(-1)
        correct = labels == np.arange(3)
        brier = ((p-np.eye(3))**2).sum(-1)
        scores[name] = dict(accuracy=correct.mean(-1), brier=brier.mean(-1))
        stats[name] = {view: dict(accuracy=correct[j].mean(), recall=correct[j].mean(0).tolist(),
                                   brier=brier[j].mean(), false_rate=1-correct[j, :, 0].mean(),
                                   confusion=[np.bincount(c, minlength=3).tolist() for c in labels[j].T])
                       for j, view in enumerate(VIEWS)}
    draws = np.random.default_rng(cfg['seed']+1).integers(n, size=(cfg['bootstrap'], n))
    effect = {}
    for k in ('source', 'radial', 'rotated'):
        effect[k] = {}
        for m in ('accuracy', 'brier'):
            delta = scores['bending'][m] - scores[k][m]
            effect[k][m] = {view: dict(mean=v.mean(), ci=np.quantile(v[draws].mean(1), [.025,.975]).tolist())
                            for view, v in zip(VIEWS, delta)}
    screens = dict(gain=effect['source']['accuracy']['knots']['mean'] >= cfg['min_gain'] and
                   effect['source']['accuracy']['knots']['ci'][0] > 0,
                   probability=effect['source']['brier']['knots']['ci'][1] < 0,
                   retention=effect['source']['accuracy']['smooth']['mean'] >= -cfg['max_nominal_loss'],
                   recall=all(min(v['recall']) >= cfg['min_recall'] for v in stats['bending'].values()))
    return dict(methods=stats, fitted=fitted, bending_minus=effect, screens=screens)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    plan = yaml.safe_load(CONFIG.read_text())
    old = read_results(D.PARENT)['provenance']['config']
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=plan['seed'], config=dict(plan=plan, inherited=old,
                              parent=file_sha256(D.PARENT), fingerprint=stamp),
                              dataset_version='P6 single-image bending response development',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires a clean checkout and new result')
    x, meta = render(plan, old)
    result = assess(x, plan)
    if stamp != provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out, results=dict(**meta, **result, features=x.tolist(),
                  promising=not meta['unconverged'] and all(result['screens'].values())), provenance=prov)
    saved = read_results(args.out)['results']
    for k, v in saved['methods'].items():
        print(k, [(d['accuracy'],d['recall']) for d in v.values()])
    print(saved['bending_minus'], saved['screens'], saved['unconverged'])
