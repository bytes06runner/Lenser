"""Engineering check of fixed and candidate-specific source fits on a spent pair."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_partial as P, s3_arc_partial_report as R
from lenser import provenance
from lenser.arc_profile import compare_light
from lenser.hashing import file_sha256
from lenser.results_io import write_results
from lenser.source_grid import hats

OUT = 's3_arc_probe_v1.json'


def plan():
    return dict(config=P.plan(0)['config'], pair=0, blocks=4, tolerance=1.e-7,
                parents=[file_sha256(P.path(i)) for i in range(P.PARTS+1)],
                search=file_sha256(P.K.O.B.PATH))


def geometry(image):
    """One exposure and the estimated mapping only. No injection metadata."""
    model = P.S.model
    fit = model.joint.measure(image)
    obs,w,x,rec,cont = model.fit_null(image,fit['source_fit']['params'])
    if (min(fit['start_status']+fit['source_fit']['status'])<=0 or
            rec['status'] or cont['status'] or x[12]!=0):
        raise ValueError('incomplete null fit')
    f = P.K.O.padded
    r = np.hypot(f.x,f.y)
    t = 1.-x[2]*((r/x[2])**(-x[11])-1.)/r
    u,v = f.x*t-f.dx@x[:11], f.y*t-f.dy@x[:11]
    return (obs,w,u,v),rec['vector_sha256']


def setup(parts,blur,fields,n,step,smooth_width,limit,tolerance):
    global states, B, bank, side, spacing, penalty, budget, tol
    states,B,bank,side,spacing = parts,blur,fields,n,step
    penalty = P.L.gradient(n,smooth_width)
    budget,tol = limit,tolerance


def chunk(task):
    exposure,indices = task
    start = time.monotonic()
    obs,w,u,v = states[exposure]
    def design(a,b):
        return B@hats(u-a,v-b,side,spacing)
    out = compare_light(obs,w,penalty,design(0.,0.),(design(*bank[i]) for i in indices),
                        limit=budget,tolerance=tol)
    return dict(exposure=exposure,indices=indices,seconds=time.monotonic()-start,**out)


def order(records,n):
    """Require exactly one complete scan and a reversed endpoint check per image."""
    ordered = []
    for exposure in range(2):
        group = [r for r in records if r['exposure']==exposure]
        reverse = [r for r in group if r['indices']==[n-1,0]]
        if len(reverse)!=1:
            raise ValueError('missing reverse check')
        result = [None]*n
        for r in group:
            if r['null']!=group[0]['null']:
                raise ValueError('inconsistent null')
            if r is reverse[0]:
                continue
            for i,f in zip(r['indices'],r['candidates'],strict=True):
                if not 0<=i<n or result[i] is not None or f['profiled']+1.e-8<f['frozen']:
                    raise ValueError('invalid candidate')
                result[i] = f
        if None in result or reverse[0]['candidates']!=[result[-1],result[0]]:
            raise ValueError('incomplete or order-dependent')
        ordered.append(dict(null=group[0]['null'],candidates=result))
    return ordered


def run(meta,cache,prov):
    cfg,old,grid,_,parents = R.replay()
    known = parents[cfg['cal_groups']+meta['pair']]
    row = old['rows'][cfg['cal_groups']+meta['pair']]
    P.setup(meta['config'],grid)
    images = []
    generated = P.S.measure(((row['id'][-1],row['galaxy']),False),
                            score=lambda model,image: images.append(image))
    if generated['images'][:2]!=known['images'] or known['galaxy']!=row['galaxy']:
        raise ValueError('Kaggle exposure hashes changed')
    states,digests = zip(*(geometry(im) for im in images[:2]),strict=True)
    if list(digests)!=[f['digest'] for f in known['fits']]:
        raise ValueError('Kaggle host solutions changed')
    model = P.S.model
    args = (states,P.K.blur,P.K.fields,model.n,model.step,model.cfg['smooth_width'],
            model.cfg['initial_steps'],meta['tolerance'])
    # Verify the frozen branch at every candidate against direct ray sampling
    # and the prior null loss, without using source or lens truth.
    audits = []
    for (obs,w,u,v),fit in zip(states,known['fits'],strict=True):
        pred,desc,x = P.L.refit(model,(u,v),w,obs,return_light=True)
        np.testing.assert_allclose(desc['loss'],fit['estimated']['loss'],rtol=1.e-9)
        raw = np.sum((w*(obs-pred))**2)
        def direct(a,b):
            light = P._sample(u-a,v-b,model.n,model.step,x,x,False)
            f = P.K.O.padded
            j = (f.n-model.f.n)//2
            image = f.project(light).reshape(f.n,f.n)[j:-j,j:-j].ravel()
            return float((raw-np.sum((w*(obs-image))**2))/2)
        audits.append([direct(a,b) for a,b in P.K.fields])
    blocks = [list(range(i,len(grid),meta['blocks'])) for i in range(meta['blocks'])]
    jobs = [(i,b) for i in range(2) for b in [[len(grid)-1,0],*blocks]]
    records = []
    with ProcessPoolExecutor(meta['blocks'],initializer=setup,initargs=args) as pool:
        pending = {pool.submit(chunk,job):j for j,job in enumerate(jobs)}
        for future in as_completed(pending):
            r = future.result()
            checkpoint = cache/f'probe_block_{pending[future]}.json'
            if checkpoint.exists():
                raise ValueError('existing checkpoint')
            write_results(checkpoint,results=r,provenance=prov)
            records.append(r)
            print('finished',len(records),'of',len(jobs),flush=True)
    ordered = order(records,len(grid))
    for r,a in zip(ordered,audits,strict=True):
        np.testing.assert_allclose([x['frozen'] for x in r['candidates']],a,atol=1.e-6,rtol=1.e-8)
    return dict(records=records,galaxy=row['galaxy'],images=known['images'],digests=list(digests),
                direct=audits,grid=grid.tolist())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    dest = parser.parse_args().out/OUT
    meta = plan()
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=meta['config']['seed'],config=dict(meta,fingerprint=stamp),
        dataset_version='D-242 first evaluation pair, D-252 reference worker',entry_point=__file__,
        repo_root=ROOT,packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy','scikit-learn'))
    if prov['git_dirty'] or dest.exists():
        raise ValueError('requires clean code and fresh output')
    start = time.monotonic()
    result = run(meta,dest.parent,prov)
    if stamp!=provenance.code_fingerprint(ROOT) or plan()!=meta:
        raise RuntimeError('changed inputs')
    write_results(dest,results=dict(result,seconds=time.monotonic()-start),provenance=prov)


if __name__=='__main__':
    main()
