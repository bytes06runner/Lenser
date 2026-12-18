"""D-231. Re-render each observation, audit arc matches and measure lost signal."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import sys
import numpy as np
from scipy.spatial.distance import cdist

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_sensitivity_pixels as V
from lenser import conjugate as C, provenance
from lenser.results_io import write_results
from lenser.hashing import file_sha256

S = V.S
PATH = ROOT/'results/p6/s3_conjugate_v1.json'


def project(y, lens):
    return y-lens@np.linalg.lstsq(lens,y,rcond=None)[0]


def signal(shift, mismatch, w, lens, pairs):
    changes = C.contrast(shift,w,pairs)
    nuisance = C.contrast(lens,w,pairs)
    saved = project(changes,nuisance)
    error = C.contrast(mismatch[:,None],w,pairs)[:,0]
    final = np.linalg.norm(saved,axis=0)
    if np.any(final<=0):
        raise ValueError('degenerate direction')
    return dict(full=np.linalg.norm(shift,axis=0).tolist(),
                paired=np.linalg.norm(changes,axis=0).tolist(),
                projected=final.tolist(), bias=(error@(saved/final)).tolist())


def check_pairs(xy,uv,jac,pairs,cfg,fit):
    first,second = np.flatnonzero(jac>0),np.flatnonzero(jac<0)
    dist = cdist(uv[first],uv[second])
    min_sep = cfg['min_separation_fwhm']*fit.sigma*np.sqrt(8*np.log(2))
    dist[cdist(xy[first],xy[second])<min_sep] = np.inf
    j = dist.argmin(1)
    i = np.flatnonzero((dist.argmin(0)[j]==np.arange(len(first))) &
                       (dist.min(1)<=cfg['max_source_pixels']))
    reference = np.column_stack([first[i],second[j[i]]])
    return len(set(map(tuple,reference))^set(map(tuple,pairs)))


def audit(row):
    from lenser import local_sensitivity as L
    cfg,model = S.cfg,S.model
    spec = cfg['conjugate']
    data = []
    V.verify_scene(row, data)
    f = model.f
    origin = (len(data[0][0])-f.n)//2
    def crop(light):
        return light[origin:origin+f.n,origin:origin+f.n].ravel()
    delta = np.column_stack([crop(mu)-crop(data[0][0]) for mu,_ in data[1:]]) if len(data)>1 else None
    records = []
    for index,((light,image),old) in enumerate(zip(data,row['fits'],strict=True)):
        state = model.joint.measure(image)
        obs,w,x,initial,continued = model.fit_null(image,state['source_fit']['params'])
        if initial['vector_sha256']!=old['initial']['vector_sha256'] or continued['vector_sha256']!=old['continued']['vector_sha256']:
            raise ValueError('different fit')
        u,v,scale,log = model.rays(x,np.zeros_like(model.fields[0]))
        xy,uv,jac = C.geometry(u,v,f)
        pairs = np.array(old['arc']['pairs'])
        if len(pairs)!=old['arc']['count'] or len(np.unique(pairs))!=pairs.size:
            raise ValueError('invalid pair record')
        disagreements = check_pairs(xy,uv,jac,pairs,spec,f)
        first,second = pairs.T
        offsets = np.linalg.norm(uv[first]-uv[second],axis=1)
        np.testing.assert_allclose(np.median(offsets),old['arc']['median_offset'])
        if not np.all(jac[first]*jac[second]<0):
            raise ValueError('parity')
        gx,gy = L.negative_gradient(u,v,model.n,model.step,x[13:])
        radial = (gx*f.x+gy*f.y)*scale
        j = gx[:,None]*model.dx + gy[:,None]*model.dy
        j[:,2] = radial*(1+x[11])
        lens = w[:,None]*(model.blur@np.column_stack([j,-x[2]*radial*log]))
        templates = w[:,None]*(model.blur@(gx[:,None]*model.fields[:,0].T+gy[:,None]*model.fields[:,1].T))
        pred = model.blur@(L.hats(u,v,model.n,model.step)@x[13:])
        residual = (obs-pred)*w
        values = np.column_stack([residual,lens,templates])
        result = dict(pair_difference=disagreements)
        for name,other in [('arc',second),('scrambled',np.roll(second,len(second)//2)),('tight',second)]:
            which = np.column_stack([first,other])
            if name=='tight':
                which = which[offsets<=spec['max_source_pixels']/2]
            a,b = which.T
            # Reconstruct in double precision with independent normalisation.
            noise = 1./w
            diff = ((values[a]*noise[a,None]-values[b]*noise[b,None]) /
                    np.hypot(noise[a],noise[b])[:,None])
            rank = lens.shape[1]
            z = project(np.column_stack([diff[:,0],diff[:,1+rank:]]),diff[:,1:1+rank])
            df = spec['student_df']
            def loss(y):
                return (df+1)/2*np.log1p(y*y/df)
            scores = (loss(z[:,:1])-loss(z[:,:1]-z[:,1:])).sum(0)
            record = dict(count=len(which),offset=float(np.median(np.linalg.norm(uv[a]-uv[b],axis=1))),
                          distance=float(np.median(np.linalg.norm(xy[a]-xy[b],axis=1))),
                          flux_gap=float(np.median(np.abs(obs[a]-obs[b]))))
            if name!='tight':
                raw = np.array(old['maps'][name])
                np.testing.assert_allclose(scores,raw,atol=2.e-4,rtol=1.e-5)
                record.update(max_error=float(np.max(np.abs(scores-raw))),
                              changed=bool(np.argmax(scores)!=np.argmax(raw)))
            else:
                repeat = C.robust_gain(diff,rank,df,spec['device'])
                np.testing.assert_allclose(repeat,scores,atol=2.e-4,rtol=1.e-5)
                record.update(scores=repeat.tolist())
            if index==0 and delta is not None:
                sigma_inv = w/np.max(crop(image))
                mismatch = crop(light)*sigma_inv-pred*w
                record.update(signal=signal(delta*sigma_inv[:,None],mismatch,w,lens,which))
            result[name] = record
        records.append(result)
    return dict(galaxy=row['galaxy'],records=records)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    cfg,run,_ = V.R.replay(PATH)
    stamp = provenance.code_fingerprint(ROOT)
    meta = dict(config=cfg,parent=file_sha256(PATH),fingerprint=stamp)
    prov = provenance.collect(seed=cfg['seed'],config=meta,repo_root=ROOT,entry_point=__file__,
         packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy','scikit-learn'),
         dataset_version='P6 conjugate pixel and signal replay')
    if args.out.exists() or prov['git_dirty']:
        parser.error('requires new path and committed code')
    chosen, omitted = S.select(cfg)
    if chosen!=[(r['id'][-1],r['galaxy']) for r in run['rows']] or omitted!=run['omitted']:
        raise ValueError('different selection')
    rows = []
    with ProcessPoolExecutor(3,initializer=S.setup,initargs=(cfg,)) as pool:
        for r in pool.map(audit,run['rows']):
            rows.append(r)
            if len(rows)%8==0:
                print('replayed',len(rows),flush=True)
    if stamp!=provenance.code_fingerprint(ROOT) or meta['parent']!=file_sha256(PATH):
        raise RuntimeError('inputs changed')
    write_results(args.out,results=dict(rows=rows),provenance=prov)
