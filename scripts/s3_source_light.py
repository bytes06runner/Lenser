"""D-185. Is extra source light useful beyond the sign and size of image residuals?"""
import argparse
from dataclasses import asdict, replace
from pathlib import Path
import sys

import numpy as np
import yaml
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_hst_readout as R
from lenser import provenance
from lenser.hashing import assert_disjoint, file_sha256
from lenser.results_io import read_results, write_results

G = R.G
CONFIG = ROOT/'configs/p6_s3_source_light_v1.yaml'
READOUT = ROOT/'results/p6/s3_hst_readout_v1.json'
VIEWS = ('nominal', 'knots', 'knots_coarse')


def render(plan, base, mix, *, plane='source'):
    # The blur is specified for this check. All other settings inherit the development recipe.
    sim, cosmo, _ = G.H.setup(base)
    settings = replace(sim.s, psf_fwhm=plan['psf_arcsec'], supersampling=plan['fine'])
    smooth, knots, _ = R.conditions(settings, mix)
    variants = (smooth, knots, replace(knots, supersampling=plan['coarse']))
    fit = G.AngularFit(settings.pix_scale, settings.psf_fwhm,
                       settings.background_rms*10**settings.log10_exp_time_range[0], **base['fit'])
    extra = {k: plan[k] for k in ('peak_count', 'scales_arcsec')}
    extra['plane'] = plane
    manifests, features, status = [], [], []
    for side in range(2):
        blocks, measures = [], []
        for view, s in zip(VIEWS, variants):
            generator = G.H.dl.DeepLenseLikeSimulator(s)
            groups, values = [], []
            for i in range(plan['groups']):
                images, row = G.H.draw_group(generator, cosmo, dict(base, seed=plan['seed']), side, i)
                groups.append(row)
                triplet = []
                for image in images[1, :3]:
                    x, state = fit(image, source=extra)
                    triplet.append(x)
                    status.append(state)
                values.append(triplet)
            blocks.append(groups)
            measures.append(values)
            print('fitted', side, view, flush=True)
        R.paired([blocks[1], blocks[0], blocks[2]])
        manifests.append(blocks)
        features.append(measures)
    for a, b in zip(*manifests):
        G.validate([a, b])
    previous = [read_results(p) for p in (R.PILOT, READOUT)]
    if any(p['provenance']['git_dirty'] or p['provenance']['seed'] == plan['seed'] for p in previous):
        raise ValueError('unverified prior or seed reuse')
    prior = previous[0]['results']['scenes'] + [view for side in previous[1]['results']['hashes'] for view in side]
    for k in ('macro', 'source', 'images'):
        def pool(side):
            return {v for view in side for row in view for v in (row[k] if k == 'images' else [row[k]])}
        assert_disjoint(dict(prior=pool(prior), train=pool(manifests[0]), held=pool(manifests[1])))
    return np.array(features), dict(settings=[asdict(s) for s in variants], fits=status,
        unconverged=sum(min(r['rigid'], r['flexible']) <= 0 for r in status),
        split_hashes=[G.H.digest(side) for side in manifests],
        hashes=[[[{k: g[k] for k in ('id', 'source', 'macro', 'images')} for g in view]
                 for view in side] for side in manifests])


def assess(x, plan):
    n = plan['groups']
    if x.shape != (2, 3, n, 3, 8) or not np.isfinite(x).all():
        raise ValueError('wrong feature table')
    draws = np.random.default_rng(plan['seed']+1).integers(n, size=(plan['bootstrap'], n))
    scores, stats, coefficients = {}, {}, {}
    for name, end in [('fits', 3), ('signed', 5), ('source', 8)]:
        model = make_pipeline(StandardScaler(), LogisticRegression(C=plan['C'], max_iter=1000))
        # No coarse examples in any fit, including the feature scaling.
        model.fit(x[0, :2, ..., :end].reshape(-1, end), np.tile(np.arange(3), 2*n))
        norm, reg = model.steps[0][1], model.steps[1][1]
        if reg.n_iter_.max() >= reg.max_iter:
            raise ValueError('readout did not converge')
        coefficients[name] = dict(mean=norm.mean_.tolist(), scale=norm.scale_.tolist(),
                                  bias=reg.intercept_.tolist(), weight=reg.coef_.tolist())
        p = model.predict_proba(x[1, ..., :end].reshape(-1, end)).reshape(3, n, 3, 3)
        pred = p.argmax(-1)
        correct = pred == np.arange(3)
        brier = ((p-np.eye(3))**2).sum(-1)
        scores[name] = dict(accuracy=correct.mean(2), brier=brier.mean(2))
        stats[name] = {view: dict(accuracy=correct[i].mean(), recall=correct[i].mean(0).tolist(),
                                  brier=brier[i].mean(), false_rate=1-correct[i, :, 0].mean(),
                                  confusion=[np.bincount(col, minlength=3).tolist() for col in pred[i].T])
                       for i, view in enumerate(VIEWS)}
        stats[name]['sampling_flip'] = (pred[1] != pred[2]).mean()
    deltas = {}
    for other in ('fits', 'signed'):
        deltas[other] = {}
        for metric in scores[other]:
            delta = scores['source'][metric] - scores[other][metric]
            deltas[other][metric] = {view: dict(mean=d.mean(),
                ci=np.quantile(d[draws].mean(1), [.025, .975]).tolist()) for view, d in zip(VIEWS, delta)}
    screen = dict(gain=all(d['accuracy']['knots']['mean'] >= plan['min_gain'] and
                           d['accuracy']['knots']['ci'][0] > 0 for d in deltas.values()),
                  probability=all(d['brier']['knots']['ci'][1] < 0 for d in deltas.values()),
                  retention=all(d['accuracy']['nominal']['mean'] >= -plan['max_nominal_loss']
                                for d in deltas.values()),
                  recall=all(min(stats['source'][v]['recall']) >= plan['min_recall'] for v in VIEWS[:2]),
                  sampling=stats['source']['sampling_flip'] <= plan['max_sampling_flip'])
    return dict(methods=stats, fitted=coefficients, screens=screen, source_minus=deltas)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    plan = yaml.safe_load(CONFIG.read_text())
    base, mix = [yaml.safe_load((ROOT/plan[k]).read_text()) for k in ('base_config', 'source_config')]
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=plan['seed'], config=dict(plan=plan, base=base, mix=mix,
                              parents=[file_sha256(p) for p in (R.PILOT, READOUT)], fingerprint=stamp),
                              dataset_version='P6 development source-light comparison',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('need clean checkout and unused output')
    features, meta = render(plan, base, mix)
    summary = assess(features, plan)
    if stamp != provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out, results=dict(**meta, **summary, features=features.tolist(),
                  promising=not meta['unconverged'] and all(summary['screens'].values())), provenance=prov)
    saved = read_results(args.out)['results']
    for name, row in saved['methods'].items():
        print(name, [(v, row[v]['accuracy'], row[v]['recall']) for v in VIEWS], row['sampling_flip'])
    print(saved['screens'], saved['unconverged'])
