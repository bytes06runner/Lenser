"""D-224. Separate shared-noise cancellation from matched galaxy information."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_strength_report as R, s3_joint_signal as signal
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

STREAMS = (101, 9103)


def plan():
    return dict(config=R.S.plan()['long'], streams=list(STREAMS), parent=file_sha256(R.PATH))


def compare(z, grid, target, radius, draws):
    """Group x noise x negative/positive x position. Target used only after scoring."""
    n = len(target)
    if (z.shape != (n,2,2,len(grid)) or not np.isfinite(z).all() or
            grid.shape != (len(grid),2) or target.shape != (n,2) or
            not np.isfinite(grid).all() or not np.isfinite(target).all() or radius<=0):
        raise ValueError('bad noise experiment')
    neg, pos = z[:,:,0], z[:,:,1]
    def hit(scores):
        where = grid[scores.argmax(axis=-1)]
        return ((scores.max(axis=-1)>0) &
                (np.linalg.norm(where-target[:,None,:],axis=-1)<=radius))
    masks = dict(blind=hit(pos), matched=hit(pos-neg), independent=hit(pos-neg[:,::-1]),
                 null=hit(neg-neg[:,::-1]))
    counts = {k:m.sum(0).tolist() for k,m in masks.items()}
    contrasts = {}
    for a,b in [('matched','blind'),('independent','blind'),('matched','independent'),
                ('independent','null')]:
        delta = masks[a].mean(1)-masks[b].mean(1)
        contrasts[a+'-'+b] = dict(change=delta.mean(),ci=np.quantile(
            delta[draws].mean(1),[.025,.975]).tolist())
    return dict(counts=counts, contrasts=contrasts)


def summary(rows, cfg, grid):
    n = cfg['groups']
    if len(rows)!=n or len(set(r['galaxy'] for r in rows))!=n:
        raise ValueError('missing or repeated galaxy')
    hashes = [s['image'] for r in rows for pair in r['pairs'] for s in pair]
    if len(set(hashes))!=4*n:
        raise ValueError('duplicate observation')
    z = np.asarray([[[s['ranking'] for s in pair] for pair in r['pairs']] for r in rows])
    target = np.asarray([r['position'] for r in rows])
    draws = np.random.default_rng(cfg['seed']+4).integers(n,size=(cfg['bootstrap'],n))
    result = compare(z,np.array(grid),target,cfg['localization'],draws)
    result['incomplete'] = sum(bool(s['failed']) for r in rows for p in r['pairs'] for s in p)
    return result


def setup(meta):
    R.S.setup(meta)


def simulate(row):
    from scripts import s3_placement as A
    sim, model, cfg = R.S.sims['cosmos'], R.S.models['long'], R.S.cfg
    samples, local = A.draw(sim,R.S.cosmo,cfg,row['id'][-1],None)
    if any(local[k]!=row[k] for k in ('galaxy','id','macro','exp_time','rotation','parent_M200c_msun')):
        raise ValueError('changed development scene')
    # This separate local rendering shares physical parameters with the
    # original. Transcendental functions differ at floating-point roundoff.
    for k in ('positions','concentration','truncation_over_Rs'):
        np.testing.assert_allclose(local[k],row[k],rtol=0.,atol=1.e-12)
    source = dict(local,position=local['positions'][1],parameters=[dict(angular=local['angular'])],
                  images=[local['images'][0],local['images'][2]])
    mu,_ = signal.render(sim,cfg,source)
    pairs = []
    for stream in STREAMS:
        seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id'])+(stream,))
        shot,sky = np.random.default_rng(seed).standard_normal((2,*mu[0].shape))
        pair = []
        for j,m in enumerate(mu):
            image = m+np.sqrt(abs(m))*shot+sim.s.background_rms*local['exp_time']*sky
            if stream==STREAMS[0]:
                np.testing.assert_array_equal(image,samples[2*j])
            fit = model.joint.measure(image)
            state = fit['source_fit']
            obs,w,x,initial,_ = model.fit_null(image,state['params'])
            z,_ = model.rank(x,obs,w)
            failed = min(fit['start_status']+state['status'])<=0 or initial['status']!=0
            pair.append(dict(image=hashlib.sha256(image.tobytes()).hexdigest(),
                             ranking=z.tolist(), failed=bool(failed), initial=initial))
        pairs.append(pair)
    return dict(galaxy=row['galaxy'],id=row['id'],position=local['positions'][1],source=local['source'],
                concentration=local['concentration'],truncation_over_Rs=local['truncation_over_Rs'],
                macro=local['macro'],pairs=pairs)


def run(workers):
    _,run,meta = R.replay()
    R.S.P.G.C.verify_files(ROOT/R.S.P.instrument()[0][0].cosmos_root)
    sources = [r['cosmos']['scene'] for r in run['rows']]
    rows = []
    with ProcessPoolExecutor(workers,initializer=setup,initargs=(meta,)) as pool:
        for row in pool.map(simulate,sources):
            rows.append(row)
            if len(rows)%4==0:
                print('processed',len(rows),flush=True)
    return dict(rows=rows,grid=run['grid'],summary=summary(rows,meta['long'],run['grid']))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('--workers',type=int,choices=(1,2,3,4),default=2)
    args = parser.parse_args()
    settings = plan()
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=settings['config']['seed'],config=dict(settings,fingerprint=stamp),
        dataset_version='P6 paired COSMOS noise diagnostic, local rendering',
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy','scikit-learn'),
        entry_point=__file__,repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean code and a fresh output')
    result = run(args.workers)
    if stamp!=provenance.code_fingerprint(ROOT) or settings!=plan():
        raise RuntimeError('changed inputs')
    write_results(args.out,results=result,provenance=prov)
    print(read_results(args.out)['results']['summary'])
