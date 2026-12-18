"""D-252. Freeze the same kind of nonnegative source estimate under both templates."""
from concurrent.futures import ProcessPoolExecutor, as_completed
import argparse
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_known as K, s3_arc_wide_report as W, s3_arc_lens as L
from lenser import provenance
from lenser.positive_refit import _sample
from lenser.results_io import write_results,read_results
from lenser.hashing import file_sha256

S = K.S
MODES = ('estimated','given')
PARTS = 3


def path(part):
    return ROOT/f'results/p6/s3_arc_partial_v1_part{part}.json'


def plan(part):
    return dict(config=W.D.plan(0)['config'],part=part,parts=PARTS,
                known=[file_sha256(K.path(k)) for k in ('cal','eval')],
                wide=[file_sha256(W.D.path(i)) for i in range(W.D.PARTS+1)],
                original=file_sha256(K.O.B.PATH),calibration=file_sha256(path(0)) if part else None)


def setup(cfg,grid):
    K.setup(cfg,grid)
    L.blur = K.blur


def scan(u,v,obs,w,peak,sky):
    """Fit only at null, then freeze the coefficients for the entire template bank."""
    model = S.model
    pred,info,z = L.refit(model,(u,v),w,obs,return_light=True)
    def render(a,b):
        return K.blur@_sample(u-a,v-b,model.n,model.step,z,z,False)
    np.testing.assert_allclose(pred,render(0.,0.),rtol=1.e-8,atol=1.e-9)
    means = np.stack([pred]+[render(a,b) for a,b in K.fields])*peak
    ratio = K.ratios((obs*peak)[None,:],means,sky)[0]
    return dict(scores=ratio.tolist(),**info)


def estimated(image):
    model = S.model
    fit = model.joint.measure(image)
    start = fit['source_fit']['params']
    obs,w,x,rec,continued = model.fit_null(image,start)
    n = model.f.n
    i,j = (np.array(image.shape)-n)//2
    peak = image[i:i+n,j:j+n].max()
    f = K.O.padded
    radius = np.hypot(f.x,f.y)
    factor = 1.-x[2]*((radius/x[2])**(-x[11])-1.)/radius
    u,v = f.x*factor-f.dx@x[:11],f.y*factor-f.dy@x[:11]
    inputs = (obs,w,peak,model.f.sky)
    statuses = fit['start_status']+fit['source_fit']['status']
    failed = bool(min(statuses)<=0 or rec['status'] or continued['status'])
    return scan(u,v,*inputs),inputs,x[:2],rec['vector_sha256'],failed


def measure(task):
    row,prior,known = task
    images = []
    def capture(model,image):
        images.append(image)
    local = S.measure(((row['id'][-1],row['galaxy']),len(row['images'])==1),score=capture)
    np.testing.assert_allclose(local['exp_time'],row['exp_time'],rtol=1.e-12,atol=0.)
    if local['id']!=row['id']:
        raise ValueError('changed scene')
    if 'positions' in row:
        np.testing.assert_allclose(local['positions'],row['positions'],rtol=1.e-9,atol=1.e-10)
    seed = np.random.SeedSequence(S.cfg['seed'],spawn_key=tuple(row['id']))
    source = S.sim.draw('no_sub',seed)
    sky = S.sim.s.background_rms*source.exp_time
    np.testing.assert_allclose(S.model.f.sky,sky,rtol=1.e-10)
    n = S.model.f.n
    def crop(image):
        i,j = (np.array(image.shape)-n)//2
        return image[i:i+n,j:j+n].ravel()
    # Check the full conditional map across platforms before using the refits.
    reference = K.ratios(np.stack([crop(im) for im in images]),K.predict(source),sky)
    np.testing.assert_allclose(reference,known['scores'],atol=1.e-5,rtol=1.e-6)
    out = []
    for index,image in enumerate(images[:2]):
        blind,args,centre,digest,failed = estimated(image)
        matched = digest==prior['fits'][index]['initial']['vector_sha256']
        # Only this diagnostic arm receives deflections from the simulator.
        names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
        truth = source.lens_kw[:2]+S.A.simulator.angular(source,'MULTIPOLE_ELL')
        f = K.O.padded
        dx,dy = S.sim._lens_model(names,None).alpha(f.x,f.y,truth)
        given = scan(f.x-dx-centre[0],f.y-dy-centre[1],*args)
        out.append(dict(estimated=blind,given=given,digest=digest,matched=matched,failed=failed))
    return dict(galaxy=row['galaxy'],images=local['images'][:2],fits=out,
                max_error=float(np.max(abs(reference-known['scores']))),reference=reference.tolist())


def subset(rows,cfg,part):
    c = cfg['cal_groups']
    return rows[:c] if not part else rows[c+part-1::PARTS]


def cuts(rows,cfg):
    return {m: K.cutoff([dict(scores=[r['fits'][0][m]['scores']]) for r in rows],cfg) for m in MODES}


def references(old,grid):
    c = K.O.plan()['config']['cal_groups']
    a,sa = K.read('cal',old['rows'][:c],grid)
    b,sb = K.read('eval',old['rows'][c:],grid)
    if sa!=sb or a['cut']!=b['cut']:
        raise ValueError('bad reference')
    return a['rows']+b['rows']


def read(part,wide,grid,refs):
    doc = read_results(path(part))
    meta = plan(part)
    p,run = doc['provenance'],doc['results']
    if p['git_dirty'] or not p['entry_point']['clean'] or any(p['config'][k]!=v for k,v in meta.items()):
        raise ValueError('bad provenance')
    cfg = meta['config']
    for r,parent,ref in zip(run['rows'],subset(wide['rows'],cfg,part),subset(refs,cfg,part),strict=True):
        np.testing.assert_allclose(r['reference'],ref['scores'],atol=1.e-5,rtol=1.e-6)
        np.testing.assert_allclose(r['max_error'],np.max(abs(np.array(r['reference'])-ref['scores'])))
        if len(r['images'])!=len(parent['images'][:2]) or r['galaxy']!=parent['galaxy']:
            raise ValueError('wrong match')
        for a,b in zip(r['fits'],parent['fits'][:2],strict=True):
            if a['matched']!=(a['digest']==b['initial']['vector_sha256']):
                raise ValueError('wrong fit')
            for m in MODES:
                z = a[m]
                if not np.isfinite(z['loss']) or z['loss']<0 or np.shape(z['scores'])!=(len(grid),) or not np.isfinite(z['scores']).all() or not (
                        0<=z['gap']<=1.e-7*max(1.,z['loss'])):
                    raise ValueError('bad profile')
    if not part and run['cuts']!=cuts(run['rows'],meta['config']):
        raise ValueError('changed calibration')
    return run,p['config']['fingerprint']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('part',type=int,choices=range(PARTS+1))
    parser.add_argument('--checkpoints',type=Path,required=True)
    args = parser.parse_args()
    part = args.part
    meta = plan(part)
    cfg,old,grid,wide = W.replay()
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(meta,fingerprint=stamp),
        dataset_version='D-242 fixed source comparison',packages=provenance.DEFAULT_PACKAGES+
        ('numba','scipy','astropy','scikit-learn'),entry_point=__file__,repo_root=ROOT)
    if prov['git_dirty'] or path(part).exists():
        raise ValueError('requires clean code and new output')
    refs = references(old,grid)
    if part:
        cal,code = read(0,wide,grid,refs)
        if code!=stamp:
            raise ValueError('changed code')
    jobs = list(zip(subset(old['rows'],cfg,part),subset(wide['rows'],cfg,part),subset(refs,cfg,part),strict=True))
    rows = [None]*len(jobs)
    with ProcessPoolExecutor(4,initializer=setup,initargs=(meta['config'],grid)) as pool:
        pending = {}
        for i,job in enumerate(jobs):
            dest = args.checkpoints/f'partial_{part}_{i}.json'
            if dest.exists():
                doc = read_results(dest)
                row = doc['results']['row']
                if any(doc['provenance'][k]!=prov[k] for k in (
                        'git_dirty','git_commit','config','entry_point','packages','python_version')) or (
                        doc['results']['index']!=i or row['galaxy']!=job[0]['galaxy']):
                    raise ValueError('mismatched checkpoint')
                rows[i] = row
            else:
                pending[pool.submit(measure,job)] = i,dest
        for future in as_completed(pending):
            i,dest = pending[future]
            rows[i] = future.result()
            write_results(dest,results=dict(row=rows[i],index=i),provenance=prov)
            print(part,sum(r is not None for r in rows),len(jobs),flush=True)
    cut = cal['cuts'] if part else cuts(rows,cfg)
    if stamp!=provenance.code_fingerprint(ROOT) or plan(part)!=meta:
        raise RuntimeError('changed inputs')
    write_results(path(part),results=dict(rows=rows,cuts=cut),provenance=prov)


if __name__=='__main__':
    main()
