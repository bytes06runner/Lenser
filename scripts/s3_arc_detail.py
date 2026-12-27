"""D-433. Predict unseen exterior measurements from the opposing arc."""
import argparse
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_pool as P
from lenser import arc_detail as A

X,U,D = P.X,P.U,P.D
E = X.E
CONFIG = ROOT/'configs/p6_s3_arc_detail_v1.yaml'


def path(batch):
    return ROOT/f'results/p6/s3_arc_detail_v1_{batch}.json'


def config(cfg,batch):
    return dict(cfg,batch433=batch,detail433=yaml.safe_load(CONFIG.read_text()),
                hash433=D.file_sha256(CONFIG),modes433=list(A.MODES))


def inputs(batch):
    part,scene = divmod(batch,2)
    cfg,jobs,seed = U.inputs(part)
    selected = [v for v in jobs if v[1]['scene']==scene]
    if not selected or 2*len(selected)!=len(jobs):
        raise ValueError('wrong roster')
    return config(cfg,batch),selected,seed


def restore(work,m):
    """Verify the exterior inputs without fitting anything on the original exterior."""
    job,archived = work
    ((item,_),transfer),parent,spec = job
    pair = item[0][0][0]
    source = pair[0][0][0][0][0][1]
    if source!=pair[1][0][0][0][0][1] or source['galaxy']!=archived['galaxy']:
        raise ValueError('changed source')
    a, = archived['records']
    for ref in (transfer,parent):
        z, = ref['records']
        if (any(ref[k]!=archived[k] for k in ('galaxy','scene','digests'))
                or any(z[k]!=a[k] for k in ('site','identity','mean'))):
            raise ValueError('wrong parent')
    center = D.B.grid[a['site']]
    e,_,_ = E.arc_sector_error.layout(m,center,D.B.settings['widths'],D.B.settings['axes'])
    h = X.A.H.E.eligible(m.blur,e)
    grid = E.trial_grid(m,center,m.cfg['localization'])
    if a['identity']!=dict(e=X.A.digest(e),h=X.A.digest(h),grid=X.A.digest(grid)):
        raise ValueError('wrong mask')
    base,small,_ = D.B.D.R.exposures(source)
    light = (base,small)[archived['scene']]
    if X.A.digest(light)!=a['light'] or list(source['id'])!=a['image_id']:
        raise ValueError('wrong frame')
    return a,e,h,light,spec


def fit(m,counts,f,ids,split,cfg):
    """No donor or validation measurements enter this function."""
    if counts.shape!=(f.sum(),) or f[ids].any() or not np.isfinite(counts).all():
        raise ValueError('invalid fit support')
    data = np.zeros(f.size)
    data[f] = counts
    shape = (m.f.n,m.f.n)
    x,peak,info = E.arc_context.patch_prediction.fit(
        m,data.reshape(shape),f.reshape(shape),normalize_mask=True)
    if info['failed'] or peak!=counts.max() or x[12]!=0:
        raise ValueError('failed F fit')
    plus,minus,_ = E.arc_context.operators(m,x,peak)
    var = m.f.sky**2+abs((plus+minus)@x[13:])
    prior = E.arc_context.precision(m.n,m.cfg['smooth_width'])
    u,v = m.rays(x,np.zeros_like(m.fields[0]))[:2]
    design = m.blur@E.arc_spline.basis(u,v,m.n,m.step,3)
    gradient = E.A.H.L.gradient(m.n,m.cfg['smooth_width'])
    coeff,diag = E.arc_spline.refit(design,gradient,f,data,var,peak,m.cfg['initial_steps'])
    lens,_ = E.C.derivative(m,x,coeff)
    mask = np.zeros_like(f)
    mask[ids] = True
    if mask.sum()!=len(ids):
        raise ValueError('overlapping views')
    order = np.searchsorted(np.flatnonzero(mask),ids)
    _,cov,_,_ = E.arc_block.predict(design*peak,lens,prior,f,mask,data,var)
    k = cov[np.ix_(order,order)]
    mu = design[ids]@coeff
    b,hits = A.features(m,u,v,ids,split,cfg)
    return mu,k,b,hits,dict(fit=info['final']['vector_sha256'],refit=diag,
                            peak=float(peak),rank=b.shape[1],base=X.A.digest(counts))


def assess(model,image,f,a,b,cfg):
    counts = E.visible(image,f)
    poison = np.where(f.reshape(image.shape),image,np.nan)
    np.testing.assert_array_equal(counts,E.visible(poison,f))
    ids = np.r_[np.flatnonzero(a),np.flatnonzero(b)]
    n = int(a.sum())
    mu,k,factor,overlap,info = fit(model,counts,f,ids,n,cfg)
    r = image.ravel()[ids]-mu
    folds = []
    for i,(support,order,split) in enumerate([
        (overlap.max(axis=0),np.arange(len(ids)),n),
        (overlap.max(axis=1),np.r_[n:len(ids),:n],len(ids)-n)
    ]):
        risk,df = A.compare(k[np.ix_(order,order)],factor[order],split,r[order])
        if i:
            U.S.close(list(info['df'].values()),list(df.values()))
        info['df'] = df
        folds.append(dict(covered=int((support>=cfg['overlap_minimum']).sum()),
                          size=len(support),mean_overlap=float(support.mean()),risk=risk))
    return dict(**info,folds=folds)


def setup(plan):
    global settings
    X.A.H.E.R.setup(plan)
    settings = plan['detail433']


def measure(work):
    model = D.B.S.model
    a,e,h,light,spec = restore(work,model)
    f,left,right,axis = A.layout(model,e,h,settings)
    draws = []
    for idx,name in enumerate(spec['repeats']):
        for j in range(spec['exposures_per_repeat']):
            image,ident = X.observation(light,model.f.sky,a['image_id'],spec,idx,j)
            crop = D.B.A.crop(image,model.f.n)
            ident['exterior'] = X.A.digest(E.visible(crop,e))
            if any(a['streams'][name][j][k]!=v for k,v in ident.items()):
                raise ValueError('wrong exposure')
            draws.append(dict(identity=ident,**assess(model,crop,f,left,right,settings)))
        print(a['site'],name,'checked',flush=True)
    record = dict(site=a['site'],axis=axis,original=a['identity'],draws=draws,
                  masks=[X.A.digest(v) for v in (f,left,right)],sizes=[int(v.sum()) for v in (f,left,right)],
                  source_step=float(model.step),sky=float(model.f.sky))
    return dict(galaxy=work[1]['galaxy'],scene=work[1]['scene'],records=[record])


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('batch',type=int)
    batch = parser.parse_args().batch
    dest = path(batch)
    if dest.exists():
        raise FileExistsError(dest)
    D.run(*inputs(batch),dest,__file__,measure,setup)
