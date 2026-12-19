"""D-298. Paired angular comparison using archived development selections."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import argparse
import hashlib
import time
import numpy as np
import yaml
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_geometry as G, s3_arc_scale as P
from lenser import provenance
from lenser.arc_modes import angular_columns,rank_maps
from lenser.hashing import assert_disjoint,file_sha256,array_sha256
from lenser.results_io import read_results,write_results

W,A,D,L,S = G.W,G.A,G.D,G.L,G.S
R,T = W.R,W.T
SPEC = ROOT/'configs/p6_s3_arc_modes_v1.yaml'


def path(split):
    return ROOT/f'results/p6/s3_arc_modes_v1_{split}.json'


def distinct(groups):
    for key in ['galaxy','id','images']:
        fields = {k:[q for r in rows for q in
                      (r[key] if key=='images' else [str(r[key])])] for k,rows in groups.items()}
        if any(len(set(vals))!=len(vals) for vals in fields.values()):
            raise ValueError('duplicate '+key)
        assert_disjoint(fields)


def inputs(split):
    spec = yaml.safe_load(SPEC.read_text())
    parent,design = G.inputs()
    meta = parent['meta']
    cfg = meta['base']['config']
    grid,_,batches = P.cohorts(meta['base'])
    np.testing.assert_array_equal(grid,meta['grid'])
    cal = [r for is_cal,batch in batches if is_cal for r in batch]
    ev = [r for is_cal,batch in batches if not is_cal for r in batch]
    if (len(cal)!=cfg['cal_groups'] or len(ev)!=cfg['groups'] or ev[:len(design)]!=design
            or not 0<spec['evaluation_pairs']<=len(ev)-len(design)):
        raise ValueError('unexpected parent selection')
    sample = ev[len(design):len(design)+spec['evaluation_pairs']]
    groups = dict(design=design,cal=cal,eval=sample)
    distinct(groups)
    selected = {k:[r['galaxy'] for r in rows] for k,rows in groups.items()}
    if split!='design':
        selected['design_record'] = file_sha256(path('design'))
    return dict(meta=meta,settings=spec,spec=file_sha256(SPEC),split=split,selected=selected,
                calibration=file_sha256(path('cal')) if split=='eval' else None),groups


def setup(plan):
    global cfg,bank,spec
    meta = plan['meta']
    spec = plan['settings']
    cfg = meta['base']['config']
    L.setup(cfg)
    bank = R.fields(meta)


def blind(model,image,bank,modes):
    """No control, injected position, source catalogue or simulation labels."""
    fit = model.joint.measure(image)
    obs,w,x,initial,continued = model.fit_null(image,fit['source_fit']['params'])
    if min(fit['start_status']+fit['source_fit']['status'])<=0 or initial['status'] or continued['status'] or x[12]!=0:
        raise ValueError('failed smooth fit')
    f = L.O.padded
    uv = R.arc_isolate.fitted_rays(f,x)
    null,light,z = L.refit(model,uv,w,obs,return_light=True)
    n,step = model.n,model.step
    a = sparse.diags(w)@(L.blur@R.hats(*uv,n,step))
    p = T.precision(n,model.cfg['smooth_width'])
    j = W.U.lens_columns(f,L.blur,x,z,n,step,w)
    extra = angular_columns(f,L.blur,x,z,n,step,w,modes)
    t = w[:,None]*np.stack([L.blur@T._sample(uv[0]-dx,uv[1]-dy,n,step,z,z,False)-null
                             for dx,dy in bank]).T
    q = W.U.remaining(a,p,z,t)
    g = W.U.remaining(a,p,z,np.column_stack([j,extra]))
    rec = rank_maps(w*(obs-null),q,g[:,:j.shape[1]],g[:,j.shape[1]:])
    return dict(**rec,digest=initial['vector_sha256'],continued=continued['vector_sha256'],fit=light)


def source(row):
    seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id']))
    parts = S.sim.draw('no_sub',seed)
    if parts.params['source_galaxy']!=row['galaxy']:
        raise ValueError('wrong stamp')
    return seed,parts,array_sha256(np.asarray(parts.src_kw[0]['image']))


def measure(row):
    seed,parts,stamp = source(row)
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    pars = parts.lens_kw[:2]+S.A.simulator.angular(parts,'MULTIPOLE_ELL')
    fits = []
    for i,digest in enumerate(row['images'][:2]):
        if i:
            x,y = row['position']
            names = names+['TNFW']
            pars = pars+[dict(row['angular'][0],center_x=x,center_y=y)]
        mu = S.sim.render(names,pars,parts.src_list,parts.src_kw,parts.exp_time)
        image = S.observe(mu,S.sim.s.background_rms*parts.exp_time,seed,cfg['noise_stream']+i)
        if hashlib.sha256(image.tobytes()).hexdigest()!=digest:
            raise ValueError('changed image')
        rec = blind(S.model,A.crop(image,S.model.f.n),bank,spec['modes'])
        if any(rec[k]!=row['fits'][i][k] for k in ['digest','continued']):
            raise ValueError('changed foreground')
        fits.append(rec)
    return dict(galaxy=row['galaxy'],stamp=stamp,images=row['images'][:2],fits=fits)


def validate(plan,groups,data):
    n = len(plan['meta']['grid'])
    for row,result in zip(groups[plan['split']],data,strict=True):
        if (result['galaxy']!=row['galaxy'] or result['images']!=row['images'][:2]
                or len(result['fits'])!=(1 if plan['split']=='cal' else 2)):
            raise ValueError('incomplete pairs')
        for i,fit in enumerate(result['fits']):
            if any(fit[k]!=row['fits'][i][k] for k in ['digest','continued']):
                raise ValueError('wrong foreground')
            z = np.array([fit[k] for k in ('original','expanded','fraction')])
            if z.shape!=(3,2*n) or not np.isfinite(z).all() or not ((z[2]>=0)&(z[2]<=1+1.e-7)).all():
                raise ValueError('invalid score map')


def cuts(data,config):
    if len(data)!=config['cal_groups'] or not 0<=config['calibration_flags']<len(data):
        raise ValueError('wrong calibration size')
    out = {}
    for k in ['original','expanded']:
        peaks = [max(r['fits'][0][k]) for r in data]
        out[k] = max(0.,sorted(peaks)[-1-config['calibration_flags']])
    return out


def guarded(row):
    try:
        return measure(row)
    except Exception as exc:
        return dict(galaxy=row['galaxy'],failure=type(exc).__name__,reason=str(exc))


def read(split):
    plan,groups = inputs(split)
    doc = read_results(path(split))
    if D.archive(doc,__file__,plan['meta']['base']['config']['seed'])!=plan:
        raise ValueError('wrong protocol')
    z = doc['results']
    validate(plan,groups,z['rows'])
    check_stamps(z['stamps'])
    if [r['stamp'] for r in z['rows']]!=z['stamps'][split]:
        raise ValueError('wrong source content')
    if split=='cal' and z['cuts']!=cuts(z['rows'],plan['meta']['base']['config']):
        raise ValueError('different calibration thresholds')
    return doc


def check_stamps(stamps):
    if any(len(set(v))!=len(v) for v in stamps.values()):
        raise ValueError('duplicate source content')
    assert_disjoint(stamps)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('split',choices=('design','cal','eval'))
    split = ap.parse_args().split
    plan,groups = inputs(split)
    config = plan['meta']['base']['config']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=config['seed'],config=dict(plan,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-262 archive order excluding D-277 for evaluation',
        repo_root=ROOT,packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty'] or path(split).exists():
        raise ValueError('clean code and empty output required')
    parent = None
    if split!='design':
        design = read('design')
        for i,z in enumerate(design['results']['rows']):
            ref = read_results(W.U.path(i))['results']
            for k,rec in zip(W.KEYS,z['fits'],strict=True):
                D.check(rec['original'],ref[k]['adjusted'])
        parent = design
    if split=='eval':
        parent = read('cal')
        if (parent['provenance']['config']['fingerprint']!=stamp or
                parent['results']['stamps']!=design['results']['stamps']):
            raise ValueError('calibration code or sources differ')
    setup(plan)
    stamps = {k:[source(r)[2] for r in v] for k,v in groups.items()}
    check_stamps(stamps)
    if parent and stamps!=parent['results']['stamps']:
        raise ValueError('stamp change across runs')
    start = time.monotonic()
    data = []
    with ProcessPoolExecutor(4,initializer=setup,initargs=(plan,)) as pool:
        for i,z in enumerate(pool.map(guarded,groups[split])):
            if 'failure' not in z and z['stamp']!=stamps[split][i]:
                raise ValueError('changed source')
            data.append(z)
            if len(data)%4==0 or len(data)==len(groups[split]):
                print(split,len(data),len(groups[split]),round(time.monotonic()-start,1),flush=True)
    failures = [z for z in data if 'failure' in z]
    if failures:
        if stamp!=provenance.code_fingerprint(ROOT) or inputs(split)[0]!=plan:
            raise ValueError('changed code or data')
        dest = path(split).with_suffix(f'.failed_{time.time_ns()}.json')
        write_results(dest,results=dict(rows=data,stamps=stamps,complete=False),provenance=p)
        raise RuntimeError((dest,failures))
    validate(plan,groups,data)
    if split=='design':
        for i,z in enumerate(data):
            old = read_results(W.U.path(i))['results']
            for k,rec in zip(W.KEYS,z['fits'],strict=True):
                D.check(rec['original'],old[k]['adjusted'])
    if stamp!=provenance.code_fingerprint(ROOT) or inputs(split)[0]!=plan:
        raise ValueError('changed code or data')
    result = dict(rows=data,stamps=stamps,seconds=time.monotonic()-start)
    if split=='cal':
        result['cuts'] = cuts(data,config)
        print('frozen cutoffs',result['cuts'],flush=True)
    if split=='eval':
        result['cuts'] = parent['results']['cuts']
    write_results(path(split),results=result,provenance=p)


if __name__=='__main__':
    main()
