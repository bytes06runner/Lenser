"""D-269. Truth-informed diagnosis only, after the blind D-267 comparisons."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import hashlib
import sys

import numpy as np
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_scale_report as R
from lenser import provenance
from lenser.arc_prediction import operators,precision
from lenser.arc_retention import diagnose
from lenser.halo_scan import halo,TNFW
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results
from lenser.source_grid import hats

D,S = R.D,R.D.S
LABELS = ('injected difference','original nearest','small coarse nearest','small fine nearest',
          'small exact centre','injected profile and centre','blind combined winner')
PATH = ROOT/'results/p6/s3_arc_retention_v1.json'


def plan():
    base = D.plan()
    grid, count, batches = D.cohorts(base)
    meta = dict(base=base,labels=list(LABELS),files=[file_sha256(D.path(i)) for i in range(len(batches))])
    return meta, grid, count, [r for cal,batch in batches if not cal for r in batch]


def setup(cfg):
    S.setup(cfg)


def exposures(row):
    seed = np.random.SeedSequence(S.cfg['seed'],spawn_key=tuple(row['id']))
    parts = S.sim.draw('no_sub',seed)
    if parts.params['source_galaxy']!=row['galaxy']:
        raise ValueError('wrong galaxy')
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    lens = parts.lens_kw[:2]+S.A.simulator.angular(parts,'MULTIPOLE_ELL')
    x,y = row['position']
    small = dict(row['angular'][0],center_x=x,center_y=y)
    def draw(keys,params,i):
        mu = S.sim.render(keys,params,parts.src_list,parts.src_kw,parts.exp_time)
        im = S.observe(mu,S.sim.s.background_rms*parts.exp_time,seed,S.cfg['noise_stream']+i)
        if hashlib.sha256(im.tobytes()).hexdigest()!=row['images'][i]:
            raise ValueError('changed exposure')
        return mu,im
    base,_ = draw(names,lens,0)
    expected,image = draw(names+['TNFW'],lens+[small],1)
    return base,expected,image


def measure(job):
    row,grid,count,maps,fraction = job
    model = S.model
    base,expected,image = exposures(row)
    fit = model.joint.measure(image)
    obs,w,x,initial,continued = model.fit_null(image,fit['source_fit']['params'])
    ref = row['fits'][1]
    if (initial['status'] or continued['status'] or initial['vector_sha256']!=ref['digest']
            or continued['vector_sha256']!=ref['continued'] or x[12]!=0):
        raise ValueError('foreground changed')
    f = model.f
    i,j = (np.array(image.shape)-f.n)//2
    def crop(a):
        return a[i:i+f.n,j:j+f.n].ravel()
    scale = crop(image).max()
    np.testing.assert_array_equal(crop(image)/scale,obs)
    u,v,_,_ = model.rays(x,np.zeros_like(model.fields[0]))
    def light(a,b):
        return model.blur@(hats(a,b,model.n,model.step)@x[13:])
    pred = light(u,v)
    signal = w*((crop(expected)-crop(base))/scale)
    noise = w*(obs-crop(expected)/scale)
    mismatch = w*(crop(base)/scale-pred)
    plus,minus,lens = operators(model,x,1.)
    scan = S.cfg['scan']
    large,small = [halo(S.S.cosmo,scan['mass']*mult,scan['concentration'],scan['truncation'])
                   for mult in (1.,fraction)]
    xy = row['position']
    distance = np.linalg.norm(grid-xy,axis=1)
    coarse, fine = int(distance[:count].argmin()), int(distance.argmin())
    peak = int(maps.max(0).argmax())
    winning = (large,small)[maps[:,peak].argmax()]
    trial = [(large,grid[coarse]),(small,grid[coarse]),(small,grid[fine]),
             (small,xy),(row['angular'][0],xy),(winning,grid[peak])]
    def template(args,pos):
        a,b = TNFW().derivatives(f.x,f.y,center_x=pos[0],center_y=pos[1],**args)
        return w*(light(u-a,v-b)-pred)
    result = diagnose(signal,noise,mismatch,np.column_stack([template(*t) for t in trial]),
                      sparse.diags(w)@(plus+minus),sparse.diags(w)@lens,
                      precision(model.n,model.cfg['smooth_width']))
    values = np.asarray(result['terms']['score'])
    np.testing.assert_allclose(values[[1,2,3,-1]],
        [maps[0,coarse],maps[1,coarse],maps[1,fine],maps.max()],atol=1.e-6,rtol=1.e-7)
    return dict(galaxy=row['galaxy'],image=row['images'][1],**result)


def main():
    meta,grid,count,rows = plan()
    cfg = meta['base']['config']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=cfg['seed'],config=dict(meta,fingerprint=stamp),entry_point=__file__,
        dataset_version='D-267 diagnostic at small injections',repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy','scikit-learn'))
    if p['git_dirty'] or PATH.exists():
        raise ValueError('fresh output and clean run required')
    data = R.replay()[-1][False]
    jobs = [(r,grid,count,np.asarray(m['guarded'][1]),meta['base']['fraction'])
            for r,m in zip(rows,data,strict=True)]
    results = []
    with ProcessPoolExecutor(4,initializer=setup,initargs=(cfg,)) as pool:
        for record in pool.map(measure,jobs):
            results.append(record)
            print(len(results),'/',len(jobs),flush=True)
    if stamp!=provenance.code_fingerprint(ROOT) or plan()[0]!=meta:
        raise ValueError('changed inputs')
    write_results(PATH,results=dict(rows=results),provenance=p)


def report():
    meta,_,_,rows = plan()
    doc = read_results(PATH)
    p = doc['provenance']
    if (p['git_dirty'] or not p['entry_point']['clean'] or p['entry_point']['path']!='scripts/s3_arc_retention.py'
            or p['config']!=dict(meta,fingerprint=p['config']['fingerprint'])):
        raise ValueError('wrong run')
    records = doc['results']['rows']
    if [(r['galaxy'],r['image']) for r in records]!=[(r['galaxy'],r['images'][1]) for r in rows]:
        raise ValueError('different trial')
    cfg = meta['base']['config']
    n = len(records)
    draws = np.random.default_rng(cfg['seed']).integers(n,size=(cfg['bootstrap'],n))
    def estimate(x):
        return R.interval(np.r_[np.median(x),np.median(x[draws],axis=1)])
    print('# What remains of the small perturbation after local model adjustments?\n')
    print('Generated by `scripts/s3_arc_retention.py --report` from [saved components]'
          f'(../../{PATH.relative_to(ROOT)}) for {n} previously examined small injections. '
          'The simulated light difference is supplied for diagnosis. The linear adjustments use '
          'the reconstructed noisy lens and allow signed light changes. Fractions compare minimum '
          'penalized squared mismatch with the squared noise-weighted input. They are neither detection '
          f'rates nor direct measurements of physical light loss. Medians with 95% ranges over '
          f'{len(draws)} whole-galaxy bootstrap draws.\n')
    for key in ('lens','light','both'):
        x = np.array([r[key] for r in records])
        if not np.all((x>=0)&(x<=1.+1.e-7)):
            raise ValueError('invalid retention')
        print(f'- {key.capitalize()} adjustments — {estimate(x)}')
    values = {k:np.array([r['terms'][k] for r in records]) for k in records[0]['terms']}
    np.testing.assert_allclose(values['score'],values['injection']+values['noise']+values['mismatch'],atol=1.e-8)
    print('\nProfiled cosine compares each pattern with the true finite image change after nuisance '
          'adjustment. The other columns split its guarded score. Each column is a separate median. '
          'Mismatch includes optics, fitted light and main lens. The fit depends on the injection. '
          'The selected winner has selection bias.\n')
    print('| Pattern | Cosine | Injection | Noise | Mismatch | Score |')
    print('|---|---:|---:|---:|---:|---:|')
    for i,label in enumerate(LABELS):
        print('| '+label+' | '+' | '.join(f'{np.median(values[k][:,i]):+.4f}' for k in
                ('cosine','injection','noise','mismatch','score'))+' |')
    print('\nMedian within-galaxy changes in cosine.\n')
    for i in range(2,len(LABELS)-1):
        print(f"- {LABELS[i]} minus {LABELS[i-1]} — {estimate(values['cosine'][:,i]-values['cosine'][:,i-1])}")
    print('\nNo cutoff is applied to these supplied positions. This analysis cannot count new blind detections.')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--report',action='store_true')
    if parser.parse_args().report:
        report()
    else:
        main()
