"""D-194. Blind halo localisation with profile nuisance and residual scale controls."""
import argparse
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_halo_scan as H
from scripts import s3_invariance as I
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_scan_control_v1.yaml'
STABILITY = ROOT/'results/p6/s3_invariance_v1.json'
METHODS = ('knots', 'profile', 'scaled', 'joint')
VIEWS = ('smooth', 'knots', 'smooth_slope', 'knots_slope')


def lock(batch, cfg):
    result = {}
    for name in METHODS:
        scores = np.array([[group[0][name]['score'] for group in rows] for rows in batch])
        if scores.shape != (4, cfg['groups']) or not np.isfinite(scores).all():
            raise ValueError('bad calibration')
        cut = np.sort(scores.ravel())[-1-int(np.floor(cfg['false_alarm']*scores.size))]
        result[name] = dict(cut=cut, rates=(scores > cut).mean(1).tolist())
    return result


def evaluate(batch, truth, cuts, cfg):
    n = cfg['groups']
    if n % 2:
        raise ValueError('unbalanced slope strata')
    rng = np.random.default_rng(cfg['seed']+1)
    draws = np.concatenate([2*rng.integers(n//2, size=(cfg['bootstrap'], n//2))+i for i in range(2)], axis=1)
    def interval(v):
        return dict(mean=v.mean(), ci=np.quantile(v[draws].mean(1), [.025, .975]).tolist())
    rates, values = {}, {}
    for name in METHODS:
        scores = np.array([[[m[name]['score'] for m in group] for group in rows] for rows in batch])
        if scores.shape != (4, n, len(cfg['masses'])+1) or not np.isfinite(scores).all():
            raise ValueError('bad scores')
        hit = scores > cuts[name]['cut']
        located = np.zeros_like(hit[:, :, 1:])
        for v, rows in enumerate(truth):
            for i, record in enumerate(rows):
                for j, meta in enumerate(record['parameters']):
                    hp = meta['angular']
                    pos = np.array(batch[v][i][j+1][name]['position'])
                    located[v,i,j] = np.linalg.norm(pos-[hp['center_x'],hp['center_y']]) <= cfg['localization']
        found = hit[:, :, 1:] & located
        rates[name] = {}
        for v, view in enumerate(VIEWS):
            rates[name][view] = dict(false_rate=hit[v,:,0].mean(), recovery=hit[v,:,1:].mean(0).tolist(),
                                     localized=found[v].mean(0).tolist(),
                                     false_by_slope=[hit[v,j::2,0].mean() for j in (0, 1)] if v>=2 else [])
        values[name] = dict(false_rate=hit[:,:,0].mean(0), lower=found[:,:,0].mean(0), upper=found[:,:,1].mean(0))
    delta = {name: {k:interval(v-values[name][k]) for k,v in values['joint'].items()} for name in METHODS[:-1]}
    checks = dict(false_rates=max(max([v['false_rate']]+v['false_by_slope']) for v in rates['joint'].values()) <= cfg['max_false_rate'],
                  gain=delta['knots']['upper']['mean'] >= cfg['min_localization_gain'] and
                       delta['knots']['upper']['ci'][0] > 0,
                  beyond_scale=delta['scaled']['upper']['ci'][0] > 0)
    return dict(rates=rates, contrasts=delta, screens=checks)


def run(cfg):
    parent, profile, first, stability = [read_results(p) for p in (H.P.PARENT, H.PROFILE, I.SCAN, STABILITY)]
    if any(p['provenance']['git_dirty'] for p in (parent, profile, first, stability)):
        raise ValueError('dirty input')
    prior = H.P.prior_groups(parent)+profile['results']['hashes']+stability['results']['hashes']
    prior.extend(v for side in first['results']['truth'] for v in side)
    data = parent['provenance']['config']
    settings, cosmo, probe = H.P.B.instrument(data['plan'], data['inherited'])
    scan = H.HaloScan(probe.fit, cosmo, cfg)
    records, measurements = [], []
    for side in (0, 1):
        manifest, batch = [], []
        for j, view in enumerate(VIEWS):
            sim = H.H.dl.DeepLenseLikeSimulator(settings[j%2])
            rows, values = [], []
            for i in range(cfg['groups']):
                slope = None if j < 2 else cfg['slopes'][i%2]
                obs, row = H.scenes(sim, cosmo, cfg, side, i, gamma=slope)
                # D-191 uses the brightest pixel of each view. Retain that
                # convention even when changes in slope move the brightest arc.
                rows.append(dict(row, gamma=slope))
                values.append([scan.measure(im, extended=True) for im in obs])
            manifest.append(rows)
            batch.append(values)
            print('measured', side, view, flush=True)
        H.P.D.check(manifest, prior)
        prior.extend(manifest)
        if side == 0:
            cuts = lock(batch, cfg)
        measurements.append(batch)
        records.append(manifest)
    failed = sum(m['capped'] for b in measurements for v in b for g in v for m in g)
    result = evaluate(measurements[1], records[1], cuts, cfg)
    return dict(truth=records, scores=measurements, cuts=cuts, grid=scan.grid.tolist(),
                split_hashes=[H.H.digest(r) for r in records], unconverged=failed,
                promising=not failed and all(result['screens'].values()), **result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    cfg = dict(read_results(I.SCAN)['provenance']['config']['plan'], **yaml.safe_load(CONFIG.read_text()))
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(plan=cfg, fingerprint=stamp,
                              parents=[file_sha256(p) for p in (I.SCAN, STABILITY)]),
                              dataset_version='P6 profile-adjusted halo search development',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean reference, code and new output')
    result = run(cfg)
    if stamp != provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out, results=result, provenance=prov)
    saved = read_results(args.out)['results']
    for k, row in saved['rates'].items():
        print(k, [(v, r['false_rate'], r['localized']) for v,r in row.items()])
    print(saved['contrasts'], saved['screens'], saved['unconverged'])
