"""D-199. Calibrate the locked spatial search by residual scale on spent negatives."""
import argparse
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_residual_cuts_v1.yaml'
PLACEMENT = ROOT/'results/p6/s3_placement_v1.json'
CONTROL = ROOT/'results/p6/s3_scan_control_v1.json'
VIEWS = ('smooth', 'knots', 'smooth_slope', 'knots_slope')


def features(row):
    # D-194 stores both maxima. The positive scale is constant across the grid.
    p, j = row['profile'], row['joint']
    if j['score'] == 0 or p['position'] != j['position']:
        raise ValueError('cannot reconstruct residual scale')
    scale = p['score']/j['score']
    if scale < 1.-1e-10 or not np.isfinite([j['score'], scale, *j['position']]).all():
        raise ValueError('invalid scan')
    return j['score'], scale


def calibrate(control, cfg):
    pairs = [features(g[0]) for v in control['scores'][0] for g in v]
    z, scale = np.array(pairs).T
    low = scale <= cfg['scale_split']
    cuts = {'historical': control['cuts']['joint']['cut']}
    counts = {}
    for name, a in [('pooled', z), ('low', z[low]), ('high', z[~low])]:
        budget = int(len(a)*cfg['calibration_fraction'])
        if not budget:
            raise ValueError('insufficient calibration')
        cuts[name] = np.sort(a)[-1-budget]
        counts[name] = dict(total=len(a), flags=int(sum(a > cuts[name])))
    if counts['low']['flags']+counts['high']['flags'] != counts['pooled']['flags']:
        raise ValueError('unequal calibration budgets')
    return dict(cuts=cuts, counts=counts)


def evaluate(scores, truth, cuts, cfg):
    n = cfg['groups']
    if n % 2 or len(scores) != len(VIEWS):
        raise ValueError('unbalanced views')
    views, gains = {}, []
    for v, (name, rows, info) in enumerate(zip(VIEWS, scores, truth, strict=True)):
        if len(rows) != n or len(info) != n or any(len(g) != 3 for g in rows):
            raise ValueError('incomplete groups')
        for i, r in enumerate(info):
            if r['gamma'] != (cfg['slopes'][i%2] if v>=2 else None):
                raise ValueError('incorrect slope stratum')
        z, scale = np.asarray([[features(s) for s in g] for g in rows]).transpose(2, 0, 1)
        loc = np.array([[s['joint']['position'] for s in g[1:]] for g in rows])
        target = np.array([r['position'] for r in info])[:, None, :]
        near = np.linalg.norm(loc-target, axis=2) <= cfg['localization']
        conditional = np.where(scale <= cfg['scale_split'], cuts['low'], cuts['high'])
        view = dict(near=near.sum(0).tolist(), low_bin=(scale <= cfg['scale_split']).sum(0).tolist())
        successes = {}
        for key, threshold in [('historical', cuts['historical']), ('pooled', cuts['pooled']),
                               ('split', conditional)]:
            hit = z > threshold
            found = hit[:, 1:] & near
            successes[key] = found[:, 1].astype(float)
            view[key] = dict(false=int(hit[:, 0].sum()), located=found.sum(0).tolist(),
                             wrong=(hit[:, 1:] & ~near).sum(0).tolist(),
                             missed=(~hit[:, 1:] & near).sum(0).tolist(),
                             by_slope=[dict(false=int(hit[i::2, 0].sum()),
                                            located=found[i::2].sum(0).tolist())
                                       for i in (0,1)] if v>=2 else [])
        views[name] = view
        gains.append(successes['split']-successes['pooled'])
    rng = np.random.default_rng(cfg['seed']+1)
    idx = np.concatenate([2*rng.integers(n//2, size=(cfg['bootstrap'], n//2))+j for j in (0,1)], axis=1)
    delta = np.mean(gains, axis=0)
    ci = np.quantile(delta[idx].mean(1), [.025,.975])
    capped = sum(s['capped'] for view in scores for g in view for s in g)
    return dict(views=views, gain=delta.mean(), ci=ci.tolist(), capped=capped,
                screen=bool(not capped and ci[0]>0 and
                            max(t['split']['false']/n for t in views.values()) <= cfg['max_view_false']))


def draw_pair(A, sim, cosmo, cfg, i, gamma):
    images, params = [], []
    for mass in cfg['masses']:
        batch, record = A.draw(sim, cosmo, dict(cfg, masses=[mass]), i, gamma)
        if not images:
            images.append(batch[0])
            base = record
        for key in ('id', 'source', 'macro', 'positions', 'exp_time', 'concentration', 'truncation_over_Rs'):
            if record[key] != base[key]:
                raise ValueError('unmatched injections')
        np.testing.assert_array_equal(batch[0], images[0])
        images.append(batch[2])
        params.append(dict(mass=mass, angular=record['angular'], digest=record['images'][2]))
    info = {k: base[k] for k in ('id','gamma','source','macro','modes','exp_time','profile',
                                  'concentration','truncation_over_Rs','z_l','z_s')}
    info.update(position=base['positions'][1], parameters=params,
                images=[base['images'][0]]+[p['digest'] for p in params])
    if 'galaxy' in base:
        info.update(galaxy=base['galaxy'], rotation=base['rotation'])
    return images, info


def run(control, placement, cfg):
    from scripts import s3_placement as A
    calibration = calibrate(control, cfg)
    original = read_results(A.H.P.PARENT)
    old = original['provenance']['config']
    settings, cosmo, probe = A.H.P.B.instrument(old['plan'], old['inherited'])
    scan = A.H.HaloScan(probe.fit, cosmo, cfg)
    if scan.grid.tolist() != control['grid'] or list(cfg['masses']) != sorted(set(cfg['masses'])):
        raise ValueError('changed grid or mass order')
    prior = A.H.P.prior_groups(original)+read_results(A.H.PROFILE)['results']['hashes']
    prior += read_results(A.C.STABILITY)['results']['hashes']+placement['truth']
    for ref in (read_results(A.C.I.SCAN)['results'], control):
        prior.extend(view for batch in ref['truth'] for view in batch)
    scores, truth = [], []
    for v, name in enumerate(VIEWS):
        sim = A.simulator.dl.DeepLenseLikeSimulator(settings[v%2])
        rows, infos = [], []
        for i in range(cfg['groups']):
            gamma = cfg['slopes'][i%2] if v>=2 else None
            images, info = draw_pair(A, sim, cosmo, cfg, i, gamma)
            rows.append([scan.measure(im, extended=True) for im in images])
            infos.append(info)
        scores.append(rows)
        truth.append(infos)
        print('scanned', name, flush=True)
    A.D.check(truth, prior)
    for group in zip(*truth, strict=True):
        for key in ('position', 'concentration', 'truncation_over_Rs'):
            if any(r[key] != group[0][key] for r in group):
                raise ValueError('unmatched views')
    return dict(calibration=calibration, truth=truth, scores=scores, split_hash=A.simulator.digest(truth),
                evaluation=evaluate(scores, truth, calibration['cuts'], cfg))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    control, placement = map(read_results, (CONTROL, PLACEMENT))
    old = placement['provenance']['config']
    if old['parent'] != file_sha256(CONTROL) or any(d['provenance']['git_dirty'] for d in (control, placement)):
        parser.error('invalid parent')
    cfg = dict(old['plan'], **yaml.safe_load(CONFIG.read_text()))
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(plan=cfg, fingerprint=stamp,
                              parents=[file_sha256(p) for p in (CONTROL, PLACEMENT)]),
                              dataset_version='P6 residual-conditioned cuts development',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean code and new output')
    result = run(control['results'], placement['results'], cfg)
    if stamp != provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out, results=result, provenance=prov)
    print(read_results(args.out)['results']['evaluation'])
