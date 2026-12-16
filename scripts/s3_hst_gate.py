"""Development-only paired HST-like angular-structure smoke test. No sealed inputs."""
import argparse
from dataclasses import asdict
from pathlib import Path
import sys

import numpy as np
import torch
import yaml
from scipy.special import softmax
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.s3_lens_views import CFG, T, S, train
from scripts.s3_operating_point import split
from lenser import provenance
from lenser.hashing import assert_disjoint, file_sha256
from lenser.inference_gate import AngularFit, fit_scores
from lenser.results_io import read_results, write_results
from lenser.sim import hard_negatives as H
from lenser.sim.resample import resample_to_grid

CONFIG = ROOT/'configs/p6_s3_hst_gate_v1.yaml'
CACHE = ROOT/'data/cache'
REFERENCE = ROOT/'results/p6/s3_spatial_review_v1.json'
PARENT = ROOT/'results/p6/s3_lens_groups_v1.json'


def baseline():
    folder = CACHE/'s3_runs_20261215/spatial-v1'
    view = folder/'shifted_varied.npz'
    review = read_results(REFERENCE)
    meta = read_results(folder/'spatial.json')
    parent = read_results(PARENT)
    student = parent['results']['models']['teacher_off']
    control = CACHE/'s3_runs_20261213/lens-groups-v1/s3train/student_n15000_s0_teacher_off'
    if (any(d['provenance']['git_dirty'] for d in (review, meta, parent))
            or review['results']['record'] != file_sha256(folder/'spatial.json')
            or meta['results']['views']['shifted_varied']['sha256'] != file_sha256(view)
            or meta['results']['state'] != student['state']
            or file_sha256(control/'results.json') != student['record']):
        raise ValueError('unverified development baseline')
    with np.load(view) as f:
        if f['names'][0] != 'original':
            raise ValueError('wrong reference model')
        idx = ~split(f['keys'])
        p = softmax(f['logits'][0, idx].astype(float), axis=-1)
        held = f['ids'][idx].tolist()
    auc = roc_auc_score(np.tile([0, 1, 1], len(p)), (1-p[..., 0]).ravel())
    expected = review['results']['groups']['shifted_varied']['scores']['original']['any_auc']
    if not np.isclose(auc, expected, atol=1.e-12, rtol=0):
        raise ValueError('failed baseline reproduction')
    model = T.FiLMResNet18(pretrained=False)
    model.load_state_dict(torch.load(control/'student.pt', map_location='cpu', weights_only=True)['state'])
    if train.sha_state(model) != student['state']:
        raise ValueError('unexpected weight digest')
    return model.eval(), dict(auc=auc, reference=file_sha256(REFERENCE), parent=file_sha256(PARENT),
                              checkpoint=file_sha256(control/'student.pt'), state=student['state'],
                              held_ids=H.digest(held), view=file_sha256(view), n=len(p),
                              reference_commit=review['provenance']['git_commit'])


@torch.no_grad()
def infer(model, images, settings, exp_time):
    base = H.dl.PRESETS['deeplensesim_model_I']
    recipe = S.Recipe.from_settings(base)
    scaler = T.CondScaler.from_prior(yaml.safe_load((ROOT/CFG).read_text())['prior'], recipe)
    native = images.reshape(-1, settings.num_pix, settings.num_pix)
    vals = dict(pixel_scale=settings.pix_scale, exp_time=exp_time, psf_fwhm=settings.psf_fwhm,
                background_rms=settings.background_rms, psf_family=0., moffat_beta=1.)
    d = {k: np.full(len(native), v) for k, v in vals.items()}
    counts = np.stack([resample_to_grid(im, settings.pix_scale, base.num_pix, base.pix_scale) for im in native])
    sigma = T.background_sigma(d, recipe, base.num_pix)
    x = T.whiten(torch.from_numpy(counts), sigma).float().unsqueeze(1)
    cond = torch.from_numpy(scaler(S.condition_vector(d, recipe)))
    z = torch.cat([model(a, b) for a, b in zip(x.split(24), cond.split(24))])
    if not torch.isfinite(z).all():
        raise ValueError('invalid prediction')
    return z.numpy().astype(float).reshape(*images.shape[:-2], 3)


def validate(groups):
    for key in ('id', 'source', 'macro', 'images'):
        sides = {}
        for i, rows in enumerate(groups):
            vals = ([v for g in rows for v in g[key]] if key == 'images'
                    else [str(g[key]) for g in rows])
            if len(set(vals)) != len(vals):
                raise ValueError('repeated '+key)
            sides[str(i)] = vals
        assert_disjoint(sides)


def select(score, tie, coverage):
    """Exactly the nearest integer budget on the last two axes, per draw."""
    s = score.reshape(*score.shape[:-2], -1)
    ix = np.lexsort((tie.reshape(s.shape), -s), axis=-1)
    count = round(s.shape[-1]*coverage)
    mask = np.zeros_like(s, bool)
    np.put_along_axis(mask, ix[..., :count], True, axis=-1)
    return mask.reshape(score.shape)


def counts(keep, error, positive):
    n = keep.sum()
    return dict(n=keep.size, accepted=n, deferred=keep.size-n, coverage=keep.mean(),
                errors=(keep & error).sum(), risk=error[keep].mean() if n else None,
                accepted_flags=(keep & positive).sum())


def detail(keep, error, positive):
    out = counts(keep, error, positive)
    out['classes'] = [counts(k, e, p) for k, e, p in zip(keep.T, error.T, positive.T)]
    return out


def evaluate(logits, features, cfg):
    # [side, group, plain/angular, no_sub/point/vortex/TNFW, logit]
    z = logits[..., :3, :]
    score, fitted = fit_scores(z[0, :, 1], features[0, :, 1])
    target = cfg['coverage']
    cal = score(z[0, :, 1], features[0, :, 1])
    # Fixed calibration cut with ties retained on transfer. Separate from exact budgets.
    cuts = {k: np.sort(v.ravel())[-round(v.size*target)] for k, v in cal.items()}
    signal = 1-softmax(logits, axis=-1)[..., 0]
    neg = signal[0, :, :, 0].ravel()
    cut = np.sort(neg)[len(neg)-1-int(np.floor(cfg['false_alarm_target']*len(neg)))]
    rng = np.random.default_rng(cfg['seed']+1)
    n = z.shape[1]
    boot = rng.integers(n, size=(cfg['bootstrap'], n))
    tie = rng.random((n, 3))
    report = {}
    for j, family in enumerate(('plain', 'angular')):
        pred = z[1, :, j].argmax(-1)
        error = pred != np.arange(3)
        flag = pred != 0
        hits = signal[1, :, j] > cut
        methods = score(z[1, :, j], features[1, :, j])
        rows, risks = {}, {}
        for k, s in methods.items():
            keep = select(s, tie, target)
            resampled = select(s[boot], tie[boot], target)
            risks[k] = (error[boot] & resampled).sum((1, 2))/resampled.sum((1, 2))
            rows[k] = dict(fixed=detail(keep, error, flag), locked=detail(s >= cuts[k], error, flag),
                           curve={str(t): counts(select(s, tie, t), error, flag)
                                  for t in (.4, .5, .6, .7, target, .9, 1.)})
        for k in rows:
            rows[k]['delta_vs_raw'] = rows[k]['fixed']['risk'] - rows['raw']['fixed']['risk']
            rows[k]['delta_ci'] = np.quantile(risks[k]-risks['raw'], [.025, .975]).tolist()
        for other in ('confidence', 'temperature', 'fit'):
            contrast = risks['combined'] - risks[other]
            rows['combined'][f'delta_vs_{other}_ci'] = np.quantile(contrast, [.025, .975]).tolist()
        report[family] = dict(methods=rows, n=n, default_false_flags=flag[:, 0].sum(),
                              default_false_rate=flag[:, 0].mean(), accuracy=1-error.mean(),
                              false_flags=hits[:, 0].sum(), false_rate=hits[:, 0].mean(),
                              tnfw_recovered=hits[:, 3].sum(), tnfw_recovery=hits[:, 3].mean())
    m = report['angular']['methods']
    r, c = m['raw'], m['combined']
    criteria = dict(vs_temperature=c['delta_vs_temperature_ci'][1] < 0.,
                    incremental=c['delta_vs_confidence_ci'][1] < 0.,
                    gain=c['delta_vs_raw'] <= -cfg['min_gain'], interval=c['delta_ci'][1] < 0.,
                    coverage=all(b['coverage'] >= max(.5, a['coverage']-cfg['max_class_loss'])
                                 for a, b in zip(r['fixed']['classes'], c['fixed']['classes'])),
                    false_flags=(c['fixed']['classes'][0]['accepted_flags'] -
                                 r['fixed']['classes'][0]['accepted_flags'])/n <= cfg['max_negative_rise'])
    return dict(fitted=fitted, thresholds=cuts, binary_threshold=cut,
                calibration_false_rate=(neg > cut).mean(), development=report, screens=criteria,
                promising_for_replication=all(criteria.values()))


def run(cfg):
    model, reference = baseline()
    sim, cosmo, record = H.setup(cfg)
    s = sim.s
    if cfg['families'] != ['MULTIPOLE', 'MULTIPOLE_ELL'] or len(set(s.log10_exp_time_range)) != 1:
        raise ValueError('expected distinct angular families and fixed exposure')
    groups, images = [], []
    for side in range(2):
        im, group = zip(*(H.draw_group(sim, cosmo, cfg, side, i) for i in range(cfg['groups_per_side'])))
        groups.append(group)
        images.append(im)
    validate(groups)
    images = np.asarray(images)
    exposure = groups[0][0]['exp_time']
    logits = infer(model, images, s, exposure)
    fit = AngularFit(s.pix_scale, s.psf_fwhm, s.background_rms*exposure, **cfg['fit'])
    features, status = zip(*(fit(im) for im in images[:, :, :, :3].reshape(-1, s.num_pix, s.num_pix)))
    features = np.array(features).reshape(2, -1, 2, 3, 3)
    scores = evaluate(logits, features, cfg)
    bad = np.array([min(row['rigid'], row['flexible']) <= 0 for row in status]).reshape(2, -1, 2, 3)
    failures = int(bad.sum())
    scores['unconverged_by_side_shape_class'] = bad.sum(axis=1).tolist()
    scores['mean_log_improvement_by_side_shape_class'] = features[..., 0].mean(axis=1).tolist()
    if failures:
        scores['promising_for_replication'] = False
    return dict(reference=reference, settings=asdict(s), instrument=record,
                split_hashes=[H.digest(row) for row in groups], scenes=groups, fits=status,
                unconverged=failures, logits=logits.tolist(), features=features.tolist(), **scores)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    cfg = yaml.safe_load(CONFIG.read_text())
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(plan=cfg, training_config=file_sha256(ROOT/CFG),
                              fingerprint=stamp), dataset_version='P6 development HST-like angular pilot',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('need a clean checkout and new result')
    result = run(cfg)
    if stamp != provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out, results=result, provenance=prov)
    saved = read_results(args.out)['results']
    print('baseline', saved['reference']['auc'], 'unconverged', saved['unconverged'])
    for family, d in saved['development'].items():
        print(family, d['false_rate'], d['tnfw_recovery'])
        for name, m in d['methods'].items():
            print(name, m['fixed']['risk'], m['delta_ci'], m['locked']['coverage'])
    print(saved['screens'])
