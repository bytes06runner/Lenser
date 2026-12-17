"""D-214. Low-mass development test on fresh paired COSMOS morphologies."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_grid as G
from scripts.s3_evidence import load
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_positive_v1.yaml'
ARMS = ('source', 'screen', 'refit')
VIEWS = G.C.VIEWS


def plan():
    _, meta, sha = load('grid')
    _, _, updated = load('grid_update')
    cfg = dict(meta['plan'], **yaml.safe_load(CONFIG.read_text()))
    cfg['masses'] = [min(cfg['masses'])]
    if cfg['bucket'] != 7 or cfg['masses'] != [1.e9] or cfg.get('update_gradient'):
        raise ValueError('only the development low-mass comparison is supported')
    return dict(plan=cfg, parents=[sha, updated, file_sha256(G.C.MANIFEST), file_sha256(CONFIG)])


def lock(calibration, cfg):
    if len(calibration) != cfg['cal_groups']:
        raise ValueError('incomplete calibration')
    k = cfg['calibration_flags']
    cuts = {}
    for arm in ARMS:
        z = np.array([r[arm]['score'] for r in calibration])
        if not np.isfinite(z).all() or not 0 < k < len(z):
            raise ValueError('invalid calibration')
        cuts[arm] = float(np.sort(z)[-k-1])
        if (z > cuts[arm]).sum() != k:
            raise ValueError('ambiguous cutoff')
    return cuts


def evaluate(rows, cfg, cuts, grid):
    n = cfg['groups']
    rng = np.random.default_rng(cfg['seed']+1)
    draws = rng.integers(n, size=(cfg['bootstrap'], n))
    def paired(d):
        return dict(delta=d.mean(), ci=np.quantile(d[draws].mean(1), [.025, .975]).tolist())
    out = {}
    for view in VIEWS:
        records = [r[view] for r in rows]
        if len(records) != n or any(len(r['scores']) != 2 for r in records):
            raise ValueError('incomplete evaluation')
        truth = np.asarray([r['scene']['position'] for r in records])
        scores = [r['scores'] for r in records]
        table, found = {}, {}
        for arm in ARMS:
            z = np.array([[s[arm]['score'] for s in group] for group in scores])
            positions = np.array([[s[arm]['position'] for s in group] for group in scores])
            if not np.isfinite(z).all() or not np.isfinite(positions).all():
                raise ValueError('bad search')
            near = np.linalg.norm(positions-truth[:, None], axis=2) <= cfg['localization']
            neg, pos = (z > cuts[arm]).T
            hit = pos & near[:, 1]
            found[arm] = hit.astype(float)
            table[arm] = dict(near=int(near[:, 1].sum()), flags=int(pos.sum()), false=int(neg.sum()),
                              located=int(hit.sum()), quiet=int((hit & ~neg).sum()),
                              neg_location=int((pos & near[:, 0]).sum()),
                              increased=int((z[:, 1] > z[:, 0]).sum()))
        def diagnostics(s):
            best = min(s['trials'], key=lambda t: t['cost'])
            return [any(t['status'] != 0 for t in (s['initial'], s['null'], s['retry'], *s['trials'])),
                    best['upper'], s['initial']['lens_bound'], best['lens_bound'],
                    s['retry']['cost'] < min(s['null']['cost'], s['initial']['cost']),
                    s['start_failed']]
        counts = np.array([[diagnostics(s) for s in g] for g in scores]).sum(0).T.tolist()
        shortlist = [any(np.linalg.norm(grid[t['index']]-target) <= cfg['localization']
                         for t in g[1]['trials']) for target, g in zip(truth, scores, strict=True)]
        out[view] = dict(arms=table, shortlist=int(sum(shortlist)),
                         diagnostics=dict(zip(('incomplete','strength_bound','start_bound','best_bound',
                                               'retry_lower','joint_incomplete'), counts, strict=True)),
                         paired={a: paired(found['refit']-found[a]) for a in ARMS[:-1]})
    checks = dict(gain=all(r['ci'][0] > 0 for r in out['cosmos']['paired'].values()),
                  false=all(r['arms']['refit']['false']/n <= cfg['max_false_rate'] for r in out.values()),
                  numerical=all(max(r['diagnostics']['incomplete'])/n <= cfg['max_failed_fraction']
                                for r in out.values()))
    return dict(views=out, checks=checks, passed=all(checks.values()))


def instrument():
    from scripts import s3_placement as A
    old = read_results(A.H.P.PARENT)['provenance']['config']
    return A.H.P.B.instrument(old['plan'], old['inherited'])


def archives():
    from scripts import s3_placement as A
    prior = A.H.P.prior_groups(read_results(A.H.P.PARENT))
    for path in (A.H.PROFILE, A.C.STABILITY):
        prior += read_results(path)['results']['hashes']
    for path in (A.C.I.SCAN, G.J.R.CONTROL):
        prior.extend(v for side in read_results(path)['results']['truth'] for v in side)
    for path in (G.J.R.PLACEMENT, G.J.M.SPENT, G.J.REFERENCE, G.C.PARENT, G.S.TRANSFER, G.STRESS):
        prior += read_results(path)['results']['truth']
    for name in ('grid', 'grid_update'):
        prior += load(name)[0]['truth']
    return prior


def check(cal, rows, cfg):
    from scripts import s3_placement as A
    fresh = [[r[v]['scene'] for r in rows] for v in VIEWS]
    G.C.check(fresh, cfg)
    earlier = archives()
    negatives = [r['cosmos']['scene'] for r in cal]
    ids = [r['galaxy'] for r in negatives+fresh[0]]
    used = {g.get('galaxy') for view in earlier for g in view}
    if len(ids) != len(set(ids)) or used.intersection(ids):
        raise ValueError('reused galaxy')
    from lenser.sim.sources import pool_bucket
    if any(pool_bucket(i) != cfg['bucket'] for i in ids):
        raise ValueError('wrong bucket')
    A.D.check([negatives], earlier)
    A.D.check(fresh, earlier+[negatives])
    for r in negatives+fresh[0]+fresh[1]:
        if r['parent_M200c_msun'] != cfg['masses'][0] or r['position'] != r['positions'][1]:
            raise ValueError('changed injection')


def setup(cfg):
    from scripts import s3_placement as A
    from lenser.joint_light import JointLight
    from lenser.source_grid import GridScan
    from lenser.positive_refit import PositiveRefit
    global engines
    settings, cosmo, probe = instrument()
    scan = A.H.HaloScan(probe.fit, cosmo, cfg)
    np.testing.assert_allclose(scan.grid, load('grid')[0]['grid'], atol=1.e-12, rtol=0.)
    joint = JointLight(scan, cfg)
    sims = {v:A.simulator.dl.DeepLenseLikeSimulator(replace(settings[0], source_model=v,
                 cosmos_buckets=(cfg['bucket'],))) for v in VIEWS}
    engines = cfg, sims, cosmo, joint, GridScan(joint, cfg), PositiveRefit(joint, cfg)


def measure(task):
    from scripts import s3_placement as A
    cfg, sims, cosmo, joint, reference, method = engines
    i, calibration = task
    results = {}
    for view in (('cosmos',) if calibration else VIEWS):
        images, scene = A.draw(sims[view], cosmo, cfg, i, None)
        scene['position'] = scene['positions'][1]
        group = []
        for image in ([images[0]] if calibration else [images[0], images[2]]):
            base = joint.measure(image)
            state = base['source_fit']
            src = reference.measure(image, state)['source']
            row = method.measure(image, state['params'])
            row['source'] = dict(score=src['score'], position=src['position'])
            row['start_failed'] = min(base['start_status']+state['status']) <= 0
            group.append(row)
        results[view] = dict(scene=scene, scores=group)
    return results


def run(cfg, workers):
    from scripts import s3_placement as A
    settings, _, _ = instrument()
    G.C.verify_files(ROOT/settings[0].cosmos_root)
    sim = A.simulator.dl.DeepLenseLikeSimulator(replace(settings[0], source_model='cosmos',
                                               cosmos_buckets=(cfg['bucket'],)))
    used = {g.get('galaxy') for v in archives() for g in v}
    # Exclude galaxies touched in the pre-run pipeline smoke test.
    for i in cfg['smoke_indices']:
        used.add(sim.draw('no_sub', A.simulator.dl.image_seed(cfg['seed'], 1, 0, i)).params['source_galaxy'])
    ids, skipped = [], []
    for i in range(10*(cfg['cal_groups']+cfg['groups'])):
        seed = A.simulator.dl.image_seed(cfg['seed'], 1, 0, i)
        gid = sim.draw('no_sub', seed).params['source_galaxy']
        if gid in used:
            skipped.append(i)
            continue
        used.add(gid)
        ids.append(i)
        if len(ids) == cfg['cal_groups']+cfg['groups']:
            break
    grid = np.array(load('grid')[0]['grid'])
    with ProcessPoolExecutor(workers, initializer=setup, initargs=(cfg,)) as pool:
        def batch(indices, calibration):
            result = []
            for row in pool.map(measure, [(i, calibration) for i in indices]):
                result.append(row)
                if len(result)%4 == 0:
                    print('calibration' if calibration else 'paired', len(result), '/', len(indices), flush=True)
            return result
        cal = batch(ids[:cfg['cal_groups']], True)
        cuts = lock([r['cosmos']['scores'][0] for r in cal], cfg)
        print('locked', cuts, flush=True)
        rows = batch(ids[cfg['cal_groups']:], False)
    check(cal, rows, cfg)
    return dict(cal=cal, rows=rows, skipped=skipped, grid=grid.tolist(), cuts=cuts,
                evaluation=evaluate(rows, cfg, cuts, grid))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    parser.add_argument('--workers', type=int, default=2, choices=(1,2,3,4))
    args = parser.parse_args()
    meta = plan()
    cfg = meta['plan']
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(meta, fingerprint=stamp),
             dataset_version='P6 positive source development, GalSim COSMOS 23.5',
             packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy','scikit-learn'),
             entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean code and new output')
    result = run(cfg, args.workers)
    if stamp != provenance.code_fingerprint(ROOT) or meta != plan():
        raise RuntimeError('changed inputs')
    write_results(args.out, results=result, provenance=prov)
    print(read_results(args.out)['results']['evaluation'])
