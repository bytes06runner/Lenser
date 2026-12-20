"""D-317. Simulation-only fixed-patch comparisons. No location search."""
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_partner_side_scores as T, s3_arc_isolate as I
from lenser import provenance, arc_fixed as F, arc_isolate
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

B,W,L = T.B,T.S.W,I.L
P = B.P
PATH = ROOT/'results/p6/s3_arc_fixed_v1.json'


def inputs():
    old,tasks,records = W.inputs()
    seed = old['parent']['meta']['base']['config']['seed']
    jobs = list(zip(tasks,records,strict=True))
    for (_,r,j,s,digest,sites),ref in jobs:
        if ((r['galaxy'],j,s,digest)!=(ref['galaxy'],ref['scene'],ref['stream'],ref['digest'])
                or len(sites)!=len(ref['records'])):
            raise ValueError('changed parent')
    return dict(meta=old['parent'],patch=old['archive'],relax=I.inputs()[0]['relax']),jobs,seed


def setup(plan):
    B.setup(plan['meta'])
    L.setup(plan['meta']['meta']['base']['config'])
    global relax
    relax = plan['relax']


def scene(task):
    _,row,j,s,digest,_ = task
    model = B.S.model
    cfg = B.settings['meta']['base']['config']
    seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id']))
    base,small,_ = B.D.R.exposures(row)
    full = B.S.observe((base,small)[j],model.f.sky,seed,cfg['noise_stream']+s)
    if hashlib.sha256(full.tobytes()).hexdigest()!=digest:
        raise ValueError('changed exposure')
    image,mu,positive = [B.A.crop(v,model.f.n) for v in (full,base,small)]
    signal = (positive-mu)*j
    cols = np.column_stack([v.ravel() for v in (image,mu,signal,image-mu-signal)])
    return image,cols,B.S.sim.draw('no_sub',seed)


def fit(image,site,ref):
    model = B.S.model
    masks = P.aperture(model,B.grid[site],B.settings['widths'],B.settings['axes'])
    if [np.flatnonzero(k).tolist() for k in masks]!=ref['masks']:
        raise ValueError('changed masks')
    e,a,b = masks
    keep = e.reshape(image.shape)
    x,peak,info = P.C.patch_prediction.fit(model,np.where(keep,image,0.),keep,normalize_mask=True)
    if info['failed'] or info!=ref['fit'] or peak!=ref['peak']:
        raise ValueError('changed fit')
    plus,minus,jac = P.operators(model,x,peak)
    src = (plus+minus).tocsr()
    pred = src@x[13:]
    state = (dict(peak=peak),(plus,minus,pred),None)
    sel = P.direction(state,model.f.radius.ravel(),a,b,B.settings['spec'])
    B.D.check(sel,ref['directions'][0]['selection'])
    donor = np.isin(np.arange(len(e)),sel['high']['ids'])
    fields = B.bank[[site,site+len(B.grid)]]
    return x,peak,src,jac,model.f.sky**2+abs(pred),(e,a,donor),fields


def project(design,reg,full,e,a,d,data,var,anchor):
    within = P.C.predict(design,reg,e,a|d,data[:,0],var)
    _,cov,op = within if full is None else P.C.predict(*full,e,a|d,data[:,0],var)
    raw = F.residual(op,cov,within[1],e,a,d,data)
    if anchor is None:
        anchor = raw
    terms = F.components(raw[0],anchor)
    coef = F.coefficients(anchor,op,cov,within[1],e,a,d)
    return anchor,terms,coef


def evaluate(image,cols,parts,site,ref):
    m = B.S.model
    x,peak,src,jac,var,masks,fields = fit(image,site,ref)
    prior = P.precision(m.n,m.cfg['smooth_width'])
    e,a,d = masks
    data = np.column_stack([cols,P.C.templates(m,x,peak,fields)])
    detail,weights = {},{}
    uv,baseline,info = L.rays(parts,m,x)
    np.testing.assert_allclose(baseline,cols[:,1],rtol=1.e-7,atol=1.e-6)
    anchor = None
    def designs():
        for key,design,reg,full in I.arms(m,x,peak,parts,cols[:,1],src,prior,jac,relax):
            yield key,design,reg,full
            if key=='padded':
                u,v = uv['projected']
                cx,cy = [parts.src_kw[0][name] for name in ['center_x','center_y']]
                proj = arc_isolate.operator(L.O.padded,m.f.n,m.n,m.step,u+cx-x[0],v+cy-x[1])*peak
                yield 'projection_padded',proj,prior,None
            if key=='truth':
                yield 'supplied_relaxed',design,prior/relax**2,None
    for key,design,reg,full in designs():
        anchor,terms,coef = project(design,reg,full,e,a,d,data,var,anchor)
        for i,term in enumerate(('smooth','signal','noise'),1):
            np.testing.assert_allclose(cols[:,i]@coef,terms[term],atol=1.e-6,rtol=1.e-7)
        terms['target_noise'] = (cols[a,3]@coef[a]).tolist()
        terms['propagated_noise'] = (cols[~a,3]@coef[~a]).tolist()
        detail[key] = terms
        weights[key] = coef
    from lenstronomy.LightModel.light_model import LightModel
    def continuous(key):
        u,v = uv[key]
        light = LightModel(parts.src_list).surface_brightness(u+x[0],v+x[1],parts.src_kw)
        return L.blur@light * B.S.sim.s.pix_scale**2 * parts.exp_time
    supplied = continuous('translated')
    np.testing.assert_allclose(supplied,cols[:,1],rtol=1.e-7,atol=1.e-6)
    direction = weights['cut'][a]
    known = (supplied[a]-continuous('fitted')[a])@direction
    recovered = np.array(detail['padded']['smooth'])-detail['truth_padded']['smooth']
    delta = weights['padded']-weights['truth_padded']
    noise_var = m.f.sky**2+abs(cols[:,1]+cols[:,2])
    shared_sd = np.sqrt(noise_var@(delta**2))
    contrast = dict(known=known.tolist(),refitted=recovered.tolist(),
                    interaction=(recovered-known).tolist(),paired_sd=shared_sd.tolist())
    orig = ref['directions'][0]['arms']['high']
    np.testing.assert_allclose(detail['cut']['score'],orig['scores'],rtol=1.e-7,atol=1.e-7)
    np.testing.assert_allclose(-2*np.array(detail['cut']['cost']),orig['energy'],rtol=1.e-7,atol=1.e-7)
    return dict(site=site,contrast=contrast,terms=detail,projection=info,fit=ref['fit'],partners=int(d.sum()))


def measure(job):
    task,ref = job
    image,cols,parts = scene(task)
    records = []
    for site,x in zip(task[-1],ref['records'],strict=True):
        try:
            records.append(evaluate(image,cols,parts,site,x))
        except Exception as exc:
            records.append(dict(site=site,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=task[1]['galaxy'],scene=task[2],stream=task[3],digest=task[4],records=records)


def run(plan,jobs,seed,dest,producer,worker,initializer):
    if dest.exists():
        raise FileExistsError(dest)
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=seed,config=dict(plan,fingerprint=stamp),entry_point=producer,
        dataset_version='D-307 fixed development disks',repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('dirty inputs')
    rows = []
    with ProcessPoolExecutor(4,initializer=initializer,initargs=(plan,)) as pool:
        for row in pool.map(worker,jobs):
            rows.append(row)
            print(len(rows),row['galaxy'],[r.get('failure','checked') for r in row['records']],flush=True)
    if (stamp!=provenance.code_fingerprint(ROOT) or plan['patch']!=file_sha256(B.path('patch'))
            or any(file_sha256(ROOT/k)!=v for k,v in plan['meta']['inputs'].items())):
        raise ValueError('changed inputs')
    ok = all('failure' not in z for r in rows for z in r['records'])
    if not ok:
        dest = dest.with_suffix(f'.failed_{time.time_ns()}.json')
    write_results(dest,results=dict(complete=ok,rows=rows),provenance=p)
    if not ok:
        raise RuntimeError(dest)


if __name__=='__main__':
    run(*inputs(),PATH,__file__,measure,setup)
