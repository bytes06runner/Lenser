"""D-219. Spent-image sensitivity check with a smaller physical template."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_positive as P
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_strength_v1.yaml'
OLD = ROOT/'results/p6/s3_positive_v1.json'
ARMS = ('long','small')


def plan():
    doc = read_results(OLD)
    meta = P.plan()
    if doc['provenance']['git_dirty'] or doc['provenance']['config']['plan'] != meta['plan']:
        raise ValueError('unverified parent')
    overrides = yaml.safe_load(CONFIG.read_text())
    mass, limit = overrides.pop('target_mass'), overrides.pop('target_limit')
    if mass != meta['plan']['masses'][0] or not 1. <= limit < meta['plan']['max_strength']:
        raise ValueError('bad strength control')
    if set(overrides) != {'max_nfev','initial_steps','refine_steps'}:
        raise ValueError('changed design')
    base = dict(meta['plan'], **overrides)
    small = dict(base, scan=dict(base['scan'], mass=mass), max_strength=limit)
    return dict(long=base, small=small, parents=[file_sha256(OLD),file_sha256(CONFIG),file_sha256(P.G.C.MANIFEST)])


def failed(s):
    return bool(s['start_failed'] or any(t['status'] for t in
                (s['initial'],s['null'],s['retry'],*s['trials'])))


def lock(cal, cfg):
    result = {}
    k = cfg['calibration_flags']
    if len(cal) != cfg['cal_groups']:
        raise ValueError('bad calibration count')
    for arm in ARMS:
        scores = np.array([g['cosmos'][arm][0]['refit']['score'] for g in cal])
        cut = np.sort(scores)[-k-1]
        if not np.isfinite(scores).all() or sum(scores>cut) != k:
            raise ValueError('invalid calibration')
        result[arm] = float(cut)
    return result


def events(pair, target, cut, radius):
    a,b = pair
    if not np.isfinite([s['refit']['score'] for s in pair]).all():
        raise ValueError('bad score')
    neg, pos = [s['refit']['score'] > cut for s in pair]
    near = bool(b['refit']['score'] > 0 and
                np.linalg.norm(np.array(b['refit']['position'])-target) <= radius)
    winner = min(b['trials'],key=lambda t:t['cost'])
    return dict(near=near, false=neg, flag=pos, located=pos and near,
                complete_hit=pos and near and not failed(b),
                quiet=pos and near and not neg and not failed(a) and not failed(b),
                neg_failed=failed(a), pos_failed=failed(b), at_limit=winner['upper'])


def evaluate(cal, rows, meta, cuts):
    cfg = meta['long']
    if len(rows) != cfg['groups'] or cuts != lock(cal,cfg):
        raise ValueError('unmatched comparison')
    out = {}
    for arm in ARMS:
        negatives = [g['cosmos'][arm][0] for g in cal]
        tail = [s for s in negatives if s['refit']['score']>=cuts[arm]]
        failed_cal = sum(map(failed, negatives))
        ok = failed_cal/len(cal) <= cfg['max_failed_fraction']
        tables = {}
        for view in P.VIEWS:
            table = [events(g[view][arm],g[view]['scene']['position'],cuts[arm],cfg['localization'])
                     for g in rows]
            counts = {k:int(sum(d[k] for d in table)) for k in table[0]}
            ok &= max(counts['neg_failed'],counts['pos_failed'])/len(table) <= cfg['max_failed_fraction']
            tables[view] = counts
        out[arm] = dict(views=tables, numerical=bool(ok), failed_cal=failed_cal,
                        at_limit=sum(bool(min(s['trials'],key=lambda t:t['cost'])['upper']) for s in tail),
                        tail=len(tail))
    return out


def setup(meta):
    from scripts import s3_placement as A
    from lenser.joint_light import JointLight
    from lenser.positive_refit import PositiveRefit
    global models, sims, cosmo, cfg
    settings, cosmo, probe = P.instrument()
    cfg = meta['long']
    probe.fit.limit = cfg['max_nfev']
    sims = {v:A.simulator.dl.DeepLenseLikeSimulator(replace(settings[0],source_model=v,
                     cosmos_buckets=(cfg['bucket'],))) for v in P.VIEWS}
    models = {arm: PositiveRefit(JointLight(A.H.HaloScan(probe.fit,cosmo,meta[arm]),meta[arm]),meta[arm])
              for arm in ARMS}
    for model in models.values():
        np.testing.assert_allclose(model.joint.scan.grid,P.load('grid')[0]['grid'],rtol=0.,atol=1.e-12)


def measure(task):
    from scripts import s3_placement as A
    group, calibration = task
    output = {}
    for view, record in group.items():
        row = record['scene']
        images, scene = A.draw(sims[view],cosmo,cfg,row['id'][-1],None)
        if any(scene[k] != row[k] for k in ('images','galaxy','source','macro','positions','id')):
            raise ValueError('scene replay differs')
        out = dict(scene=row,long=[],small=[])
        for image in ([images[0]] if calibration else [images[0],images[2]]):
            fit = models['long'].joint.measure(image)
            state = fit['source_fit']
            shared = models['long'].fit_null(image,state['params'])
            for arm,method in models.items():
                result = method.search(shared)
                result['start_failed'] = bool(min(fit['start_status']+state['status'])<=0)
                out[arm].append(result)
            if any(out['long'][-1][k] != out['small'][-1][k] for k in ('initial','null','rms')):
                raise ValueError('initial solution changed')
        output[view] = out
    return output


def run(meta, workers):
    old = read_results(OLD)['results']
    P.check(old['cal'],old['rows'],meta['long'])
    P.G.C.verify_files(ROOT/P.instrument()[0][0].cosmos_root)
    with ProcessPoolExecutor(workers,initializer=setup,initargs=(meta,)) as pool:
        def batch(key):
            result = []
            for item in pool.map(measure,[(r,key=='cal') for r in old[key]]):
                result.append(item)
                if len(result)%4==0:
                    print(key,len(result),flush=True)
            return result
        cal = batch('cal')
        cuts = lock(cal,meta['long'])
        print('locked',cuts,flush=True)
        rows = batch('rows')
    return dict(cal=cal,rows=rows,cuts=cuts,grid=old['grid'],evaluation=evaluate(cal,rows,meta,cuts))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('--workers',type=int,choices=(1,2,3,4),default=2)
    args = parser.parse_args()
    meta = plan()
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=meta['long']['seed'],config=dict(meta,fingerprint=stamp),
          dataset_version='P6 template strength sensitivity, GalSim COSMOS 23.5',
          packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy','scikit-learn'),
          entry_point=__file__,repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean code and fresh output')
    result = run(meta,args.workers)
    if stamp!=provenance.code_fingerprint(ROOT) or meta!=plan():
        raise RuntimeError('changed inputs')
    write_results(args.out,results=result,provenance=prov)
    print(read_results(args.out)['results']['evaluation'])
