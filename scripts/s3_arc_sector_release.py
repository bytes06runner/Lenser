"""D-330. Separate changes in shot noise, nonlinear lens and reconstructed light."""
from copy import copy
from pathlib import Path
import sys
import numpy as np
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_pairs as P

D,S = P.D,P.S
PATH = ROOT/'results/p6/s3_arc_sector_release_v1.json'
RELEASES = ('lens','light','joint')


def inputs():
    plan,items,seed = P.inputs()
    doc = D.read_results(P.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,P.__file__,seed)!=plan:
        raise ValueError('changed pairs')
    plan.update(pairs=D.file_sha256(P.PATH),release=list(RELEASES),
                weights='control exterior',reference='restored injection direct')
    pairs = {}
    for ((task,ref),_),row in zip(items,doc['results']['rows'],strict=True):
        _,src,j,s,digest,sites = task
        g = src['galaxy']
        if (g,j,s,digest)!=(row['galaxy'],row['scene'],row['stream'],row['digest']):
            raise ValueError('exposure')
        pair = pairs.setdefault((g,s),{})
        if j in pair or list(sites)!=[r['site'] for r in row['records']]:
            raise ValueError('sites or duplicates')
        pair[j] = (task,ref,row)
    if any(set(pair)!={0,1} for pair in pairs.values()):
        raise ValueError('missing pair')
    return plan,list(pairs.values()),seed


def weights(control,mask,peak,sky):
    mean = gaussian_filter(np.where(mask,control,0.),1.)
    support = gaussian_filter(mask.astype(float),1.)
    mean = np.divide(mean,support,out=np.zeros_like(mean),where=support>0)
    return (mask*peak/np.sqrt(sky**2+np.maximum(mean,0.))).ravel()


def release(model,x,obs,wt,mode):
    if mode not in RELEASES or x[12]!=0:
        raise ValueError('invalid release')
    m = copy(model)
    m.lo,m.hi = model.lo.copy(),model.hi.copy()
    fixed = np.zeros_like(x,dtype=bool)
    if mode=='lens':
        fixed[13:] = True
    if mode=='light':
        fixed[:12] = True
    m.lo[fixed] = m.hi[fixed] = x[fixed]
    y,info = m.solve(x,None,obs,wt,m.cfg['initial_steps'])
    np.testing.assert_allclose(y[fixed],x[fixed],rtol=1.e-12,atol=1.e-12)
    if y[12]!=0 or info['status']:
        raise ValueError(('release failure',mode,info))
    # Ignore artificial equality constraints when recording physical limits.
    bound = (y<=model.lo+1.e-9)|(y>=model.hi-1.e-9)
    info.update(lens_bound=bool(bound[:12].any()),active_nodes=int(bound[13:].sum()))
    return y,info


def residuals(state,image,keep,regions):
    _,_,cov,op,basis = state
    held = np.any(regions,axis=0)
    r = image.ravel()[held]-op@image.ravel()[keep]
    out = []
    for region in regions:
        valid = region[held]
        adjust,_,_ = S.learn(basis,cov,r,valid)
        out.append(np.column_stack([r[valid],r[valid]-basis[valid].sum(1),r[valid]-adjust]))
    return out


def probe(model,images,delta,keep,regions,old):
    mask = keep.reshape(images[0].shape)
    ext = [np.where(mask,v,0.) for v in images]
    x,peak,info = S.C.patch_prediction.fit(model,ext[0],mask,normalize_mask=True)
    if info['failed']:
        raise ValueError('failed control')
    frozen = S.around(model,ext[0],keep,regions,x,peak,info)
    independent = S.fit(model,images[1],keep,regions)
    def apply(state,y):
        return np.concatenate(residuals(state,y,keep,regions))
    control,inj = [apply(state,y) for state,y in zip([frozen,independent],images,strict=True)]
    for state,z,r in zip([frozen,independent],old,[control,inj],strict=True):
        D.B.D.check(state[0],z['fit'])
        if z['kept']!=keep.sum() or [np.flatnonzero(q).tolist() for q in regions]!=[f['held'] for f in z['folds']]:
            raise ValueError('changed mask')
        np.testing.assert_allclose(r,np.concatenate([f['residual'] for f in z['folds']]),rtol=1.e-7,atol=1.e-8)
    outcomes = dict(mean=apply(frozen,images[0]+delta)-control,
                    shot=apply(frozen,images[1])-control,independent=inj-control)
    wt = weights(images[0],mask,peak,model.f.sky)
    pos,neg,_ = S.C.operators(model,x,peak)
    var = model.f.sky**2+abs((pos+neg)@x[13:])
    diagnostics = {}
    for mode in RELEASES:
        fits,records,fixed = [],[],[]
        for y,e in zip(images,ext,strict=True):
            xx,meta = release(model,x,e.ravel()/peak,wt,mode)
            fits.append(apply(S.around(model,e,keep,regions,xx,peak,meta),y))
            fixed.append(apply(S.around(model,e,keep,regions,xx,peak,meta,variance=var),y))
            records.append(meta)
        outcomes[mode+'_fixed'] = fixed[1]-fixed[0]
        outcomes[mode] = fits[1]-fits[0]
        diagnostics[mode] = records
    folds = []
    start = 0
    for f in old[1]['folds']:
        t = np.asarray(f['direct'])
        stop = start+len(t)
        scores = {key:(t@a[start:stop]).tolist() for key,a in outcomes.items()}
        folds.append(dict(held=f['held'],energy=float(t@t),scores=scores))
        start = stop
    if start!=len(control):
        raise ValueError('missing observations')
    return dict(folds=folds,fits=diagnostics)


def measure(pair):
    tasks,refs,rows = zip(pair[0],pair[1])
    scenes = [D.scene(t) for t in tasks]
    images = [v[0] for v in scenes]
    np.testing.assert_array_equal(scenes[0][1][:,1],scenes[1][1][:,1])
    delta = scenes[1][1][:,2].reshape(images[1].shape)
    cfg,m = D.B.settings,D.B.S.model
    records = []
    for site,a,b,ref in zip(tasks[0][-1],rows[0]['records'],rows[1]['records'],refs[0]['records'],strict=True):
        try:
            if a['site']!=site or b['site']!=site:
                raise ValueError('different sites')
            args = m,D.B.grid[site],cfg['widths'],cfg['axes']
            _,sectors,_ = S.layout(*args)
            e = D.P.aperture(*args)[0]
            if np.flatnonzero(e).tolist()!=ref['masks'][0]:
                raise ValueError('changed exterior')
            results = []
            for j,old in zip(range(2),zip(a['restored'],b['restored'],strict=True),strict=True):
                regions = sectors[j::2]
                keep = P.pair_layout(m,e,regions)
                results.append(probe(m,images,delta,keep,regions,old))
            records.append(dict(site=site,results=results))
        except Exception as exc:
            records.append(dict(site=site,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=rows[0]['galaxy'],stream=rows[0]['stream'],
                digests=[v['digest'] for v in rows],records=records)


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,P.M.setup)
