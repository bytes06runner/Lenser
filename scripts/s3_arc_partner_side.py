"""D-314. Combine separately masked narrow sectors at fixed development patches."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import time
import numpy as np
from scipy.special import logsumexp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_partner_bound as A
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

B,P,W = A.B,A.P,A.W
PATH = ROOT/'results/p6/s3_arc_partner_side_v1.json'


def mixture(arms,n):
    """Mix complete patch densities before forming a ratio, never individual pixels."""
    if n<=0 or not arms:
        raise ValueError('empty mixture')
    null = -n*np.array([a['loss'] for a in arms])
    gains = np.array([a['scores'] for a in arms])
    if (not np.isfinite(null).all() or not np.isfinite(gains).all()
            or gains.shape!=(len(arms),2)):
        raise ValueError('bad component')
    logw = null-logsumexp(null)
    return dict(loss=(np.log(len(arms))-logsumexp(null))/n,
                scores=logsumexp(gains+logw[:,None],axis=0).tolist(),
                null_weights=np.exp(logw).tolist())


def shifted(model,pos,widths,axes,turn):
    if turn not in (-1,1):
        raise ValueError('invalid offset')
    angle = turn*np.pi/axes
    c,s = np.cos(angle),np.sin(angle)
    direction = np.array([[c,-s],[s,c]])@pos
    _,a,original = P.aperture(model,pos,widths,axes)
    _,_,other = P.aperture(model,direction,widths,axes)
    other = other & ~original
    footprint = model.blur[a|other].sum(0).A1>0
    ext = model.blur@footprint.astype(float)==0.
    P.validate_masks(model.blur,ext,a,other)
    return ext,a,other


def evaluate(model,image,position,fields,plan,prev):
    results = []
    for turn in (-1,1):
        e,a,b = shifted(model,position,plan['widths'],plan['axes'],turn)
        if np.flatnonzero(a).tolist()!=prev['masks'][1]:
            raise ValueError('target changed')
        state = P.prepare(model,image,(e,a,b),fields,block=True)
        d = P.evaluate(state,image,model.f.radius.ravel(),a,b,plan['spec'])
        results.append(dict(turn=turn,**state[0],direction=d,
                            masks=[np.flatnonzero(z).tolist() for z in (e,a,b)]))
    if set(results[0]['masks'][2]).intersection(results[1]['masks'][2]):
        raise ValueError('repeated donor pixel')
    return results


def combine(original,offsets):
    if len(offsets)!=2 or [z['turn'] for z in offsets]!=[-1,1]:
        raise ValueError('missing offset')
    arms = [original['directions'][0]['arms']]+[z['direction']['arms'] for z in offsets]
    return {k:mixture([a[k] for a in arms],len(original['masks'][1])) for k in B.ARMS}


def measure(job):
    task,ref = job
    image = A.image_for(task)
    records = []
    for site,prev in zip(task[-1],ref['records'],strict=True):
        try:
            fields = B.bank[[site,site+len(B.grid)]]
            views = evaluate(B.S.model,image,B.grid[site],fields,B.settings,prev)
            records.append(dict(site=site,views=views,combined=combine(prev,views)))
        except Exception as exc:
            records.append(dict(site=site,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=task[1]['galaxy'],scene=task[2],stream=task[3],digest=task[4],records=records)


def inputs():
    parent,tasks,patch = W.inputs()
    jobs = list(zip(tasks,patch,strict=True))
    for (_,row,j,s,digest,_),r in jobs:
        if (row['galaxy'],j,s,digest)!=(r['galaxy'],r['scene'],r['stream'],r['digest']):
            raise ValueError('changed exposure')
    return dict(meta=parent['parent'],patch=parent['archive'],offsets=[-1,1],
                combine='equal_patch_density',side_solver='source_then_qr'),jobs


def run(plan,jobs,seed):
    if PATH.exists():
        raise FileExistsError(PATH)
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=seed,config=dict(plan,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-307 separate sector fits',
        repo_root=ROOT,packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('dirty inputs')
    rows = []
    with ProcessPoolExecutor(4,initializer=B.setup,initargs=(plan['meta'],)) as pool:
        for rec in pool.map(measure,jobs):
            rows.append(rec)
            print(len(rows),rec['galaxy'],[r.get('failure','ok') for r in rec['records']],flush=True)
    if (stamp!=provenance.code_fingerprint(ROOT) or file_sha256(B.path('patch'))!=plan['patch']
            or any(file_sha256(ROOT/k)!=v for k,v in plan['meta']['inputs'].items())):
        raise ValueError('changed inputs')
    ok = all('failure' not in z for r in rows for z in r['records'])
    dest = PATH if ok else PATH.with_suffix(f'.failed_{time.time_ns()}.json')
    write_results(dest,results=dict(complete=ok,rows=rows),provenance=p)
    if not ok:
        raise RuntimeError(dest)


def report(plan,jobs,seed):
    doc = read_results(PATH)
    if not doc['results']['complete'] or B.D.archive(doc,__file__,seed)!=plan:
        raise ValueError('invalid record')
    print('# Can separately masked views preserve the lens fit?\n')
    print('D-314 · [Archive](../../results/p6/s3_arc_partner_side_v1.json) · '
          '[Centre](P6_arc_partner_patch.md). The centre and each adjacent sector predict the '
          'same disk under separate exterior fits. Equal mixture of patch densities. Loss is per pixel. '
          'Δ loss is mixture minus centre using high overlap. Scores use the smaller template at the '
          'previously selected site, which need not be the injection position.\n')
    print('COSMOS | Site | Scene | Stream | Partner counts centre/left/right | Centre loss | Δ loss | Centre score | Mixed score')
    print('---|---:|---|---|---|---:|---:|---:|---:')
    groups = {}
    fits = bounds = 0
    for ((_,_,_,_,_,sites),ref),row in zip(jobs,doc['results']['rows'],strict=True):
        if any(ref[k]!=row[k] for k in ('galaxy','stream','scene','digest')):
            raise ValueError('wrong image')
        for site,x,z in zip(sites,ref['records'],row['records'],strict=True):
            if z['site']!=site:
                raise ValueError('wrong site')
            num = [x['directions'][0]['selection']['n']]
            occupied = set(x['masks'][2])
            for v in z['views']:
                e,a,b = map(set,v['masks'])
                if (v['fit']['failed'] or v['masks'][1]!=x['masks'][1] or b & occupied or
                        e & (a|b) or a & b):
                    raise ValueError('invalid sector')
                occupied |= b
                fits += 1
                bounds += int(v['fit']['final']['lens_bound'])
                W.R.verify_selection(v['direction'],v['masks'][2],plan['meta']['spec'])
                num.append(v['direction']['selection']['n'])
            mix = combine(x,z['views'])
            B.D.check(mix,z['combined'])
            old = x['directions'][0]['arms']['high']
            new = mix['high']
            diff = new['loss']-old['loss']
            groups.setdefault((row['galaxy'],row['scene']),[]).append(diff)
            print(f"{row['galaxy']} | {site} | {B.U.W.KEYS[row['scene']]} | {'AB'[row['stream']]} | "
                  f"{'/'.join(map(str,num))} | {old['loss']:.6f} | {diff:+.6f} | "
                  f"{old['scores'][1]:+.6f} | {new['scores'][1]:+.6f}")
    print(f'\nLens bound in {bounds}/{fits} new fits. Unavailable views use their own exterior prediction.\n')
    print('COSMOS | Scene | Mean Δ loss | Lower loss')
    print('---|---|---:|---:')
    for (gal,j),v in groups.items():
        print(f'{gal} | {B.U.W.KEYS[j]} | {np.mean(v):+.6f} | {sum(x<0 for x in v)}/{len(v)}')
    print('\nEach row conditions on a different patch. These scores cannot rank sites or measure detection.')


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--report',action='store_true')
    args = ap.parse_args()
    plan,jobs = inputs()
    seed = plan['meta']['meta']['base']['config']['seed']
    if args.report:
        report(plan,jobs,seed)
    else:
        run(plan,jobs,seed)
