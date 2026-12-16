"""D-184. Fresh development triplets. Can fit information improve the actual decisions?"""
import argparse
from dataclasses import replace, asdict
from pathlib import Path
import sys

import numpy as np
import torch
import yaml
from scipy.special import softmax
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_hst_gate as G
from lenser import provenance
from lenser.hashing import assert_disjoint, file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_hst_readout_v1.yaml'
PILOT = ROOT/'results/p6/s3_hst_gate_v1.json'
VIEWS = ('nominal', 'knots', 'blur')


def conditions(s, plan):
    # All components have n=1 and product-average radii. Integrated flux scales as amp*R^2.
    if s.source_n_sersic != 1 or s.source_knots or not 0 < plan['knot_flux_share'] < 1:
        raise ValueError('requires smooth exponential source and valid knot share')
    share = plan['knot_flux_share']
    clumpy = replace(s, source_amp=s.source_amp*(1-share), source_knots=plan['clumps'],
                     source_knot_amp=s.source_amp*share*(s.source_r_sersic/s.source_knot_r_sersic)**2/plan['clumps'])
    return (s, clumpy, replace(s, psf_fwhm=s.psf_fwhm*plan['blur_factor']))


def paired(rows):
    anchor = rows[0]
    for other in rows[1:]:
        for x, y in zip(anchor, other, strict=True):
            for key in ('id', 'macro', 'modes', 'population', 'exp_time'):
                if x[key] != y[key]:
                    raise ValueError(f'unmatched {key}')
    if any(x['source'] != y['source'] for x, y in zip(anchor, rows[2])):
        raise ValueError('blur comparison changed source')


def render(plan, base, old):
    sim, cosmo, record = G.H.setup(base)
    s = sim.s
    variants = conditions(s, plan)
    # Instrument metadata available to all methods is always the nominal description.
    t = 10**s.log10_exp_time_range[0]
    fit = G.AngularFit(s.pix_scale, s.psf_fwhm, s.background_rms*t, **base['fit'])
    out, manifests, status = [], [], []
    for side in range(2):
        stack, rows = [], []
        for view, settings in zip(VIEWS, variants):
            generator = G.H.dl.DeepLenseLikeSimulator(settings)
            images, info = zip(*(G.H.draw_group(generator, cosmo, base, side, i) for i in range(plan['groups'])))
            rows.append(info)
            angular = np.asarray(images)[:, 1, :3]
            diagnostics, states = zip(*(fit(im) for scene in angular for im in scene))
            stack.append((angular, np.asarray(diagnostics).reshape(len(info), 3, -1)))
            status.append(states)
            print('rendered and fitted', side, view, flush=True)
        paired(rows)
        manifests.append(rows)
        out.append(stack)
    for a, b in zip(*manifests):
        G.validate([a, b])
    # Cross-condition leakage, including prior smoke scenes. Same-group reuse is intentional.
    for key in ('source', 'macro', 'images'):
        def hashes(groups):
            return {v for group in groups for row in group
                    for v in (row[key] if key == 'images' else [row[key]])}
        assert_disjoint(dict(previous=hashes(old['scenes']), train=hashes(manifests[0]),
                             held=hashes(manifests[1])))
    model, ref = G.baseline()
    images, features = (np.stack([[v[i] for v in side] for side in out]) for i in range(2))
    logits = G.infer(model, images, s, t)
    bad = np.array([[min(x['rigid'], x['flexible']) <= 0 for x in row] for row in status])
    # Save reconstruction hashes, group identifiers and exact fit diagnostics, omitting
    # repeated simulator parameters that can be recovered deterministically from seeds.
    return logits, features, dict(reference=ref, instrument=record, conditions=[asdict(v) for v in variants],
                                 split_hashes=[G.H.digest(side) for side in manifests],
                                 hashes=[[[{k: g[k] for k in ('id', 'macro', 'source', 'images')}
                                           for g in view] for view in side] for side in manifests],
                                 fits=status, unconverged=int(bad.sum()))


def classify(logits, features, plan):
    shape = logits[1].shape
    if shape != (len(VIEWS), plan['groups'], 3, 3) or logits.shape != features.shape:
        raise ValueError('expected matched class triplets')
    out = {'original': softmax(logits[1], axis=-1)}
    fitted = {}
    design = dict(logits=logits, strength=features[..., 1:2], fits=features, combined=np.concatenate([logits, features], axis=-1))
    for name, x in design.items():
        train, held = x.reshape(2, -1, x.shape[-1])
        model = make_pipeline(StandardScaler(), LogisticRegression(C=plan['C'], max_iter=1000))
        model.fit(train, np.tile(np.arange(3), len(train)//3))
        out[name] = model.predict_proba(held).reshape(shape)
        scale, reg = model.steps[0][1], model.steps[1][1]
        if max(reg.n_iter_) >= reg.max_iter:
            raise ValueError('readout did not converge')
        fitted[name] = dict(mean=scale.mean_.tolist(), std=scale.scale_.tolist(),
                            weight=reg.coef_.tolist(), bias=reg.intercept_.tolist())
    return out, fitted


def comparison(probs, plan):
    n = plan['groups']
    draws = np.random.default_rng(plan['seed']+1).integers(n, size=(plan['bootstrap'], n))
    stats, paired_deltas = {}, {}
    for name, p in probs.items():
        pred = p.argmax(-1)
        acc = pred == np.arange(3)
        brier = ((p - np.eye(3))**2).sum(-1)
        stats[name] = {}
        for i, view in enumerate(VIEWS):
            confusion = [np.bincount(col, minlength=3).tolist() for col in pred[i].T]
            stats[name][view] = dict(accuracy=acc[i].mean(), recall=acc[i].mean(0).tolist(),
                                     confusion=confusion, brier=brier[i].mean(),
                                     worst_class_brier=brier[i].mean(0).max())
        # Each scene contributes equally across class and observing variants.
        paired_deltas[name] = dict(accuracy=acc.mean((0, 2)), brier=brier.mean((0, 2)))
    contrasts = {}
    for baseline in ('logits', 'original', 'fits', 'strength'):
        contrasts[baseline] = {}
        for metric in ('accuracy', 'brier'):
            d = paired_deltas['combined'][metric]-paired_deltas[baseline][metric]
            contrasts[baseline][metric] = dict(mean=d.mean(),
                ci=np.quantile(d[draws].mean(1), [.025, .975]).tolist())
    screens = dict(accuracy=all(contrasts[k]['accuracy']['ci'][0] > 0 and
                                contrasts[k]['accuracy']['mean'] >= plan['min_gain']
                                for k in ('original', 'logits')),
                   probability=all(contrasts[k]['brier']['ci'][1] < 0 for k in ('original', 'logits')),
                   recall=all(min(v['recall']) >= plan['min_class_recall'] for v in stats['combined'].values()))
    return dict(methods=stats, combined_minus=contrasts, screens=screens)


def run(plan, base):
    previous = read_results(PILOT)
    if (previous['provenance']['git_dirty'] or previous['provenance']['config']['plan'] != base
            or base['seed'] == plan['seed']):
        raise ValueError('wrong pilot or seed reuse')
    z, features, info = render(plan, dict(base, seed=plan['seed']), previous['results'])
    probs, fitted = classify(z, features, plan)
    results = comparison(probs, plan)
    return dict(**info, **results, pilot=file_sha256(PILOT), logits=z.tolist(),
                features=features.tolist(), fitted=fitted,
                promising=not info['unconverged'] and all(results['screens'].values()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    cfg = yaml.safe_load(CONFIG.read_text())
    base = yaml.safe_load((ROOT/cfg['base_config']).read_text())
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(plan=cfg, base=base, fingerprint=stamp,
                              training_config=file_sha256(ROOT/G.CFG)),
                              dataset_version='P6 HST-like readout development', entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('need a clean checkout and fresh output')
    result = run(cfg, base)
    if stamp != provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out, results=result, provenance=prov)
    saved = read_results(args.out)['results']
    for name, views in saved['methods'].items():
        print(name, [(v, d['accuracy'], d['recall']) for v, d in views.items()])
    print(saved['combined_minus'], saved['screens'], saved['unconverged'])
