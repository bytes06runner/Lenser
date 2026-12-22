"""D-411 pilot and checked access to the D-407 matched development inputs."""
from pathlib import Path
import resource
import sys
import time

import numpy as np
from scipy.sparse.linalg import LinearOperator, onenormest, norm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_exterior_repeat_report as P
from lenser import arc_context, arc_spline, bounded_profile
from lenser.arc_positive_response import Source

X, S, D = P.X, P.S, P.D
STEPS = (1., -1., .5, -.5)
PATH = ROOT/'results/p6/s3_arc_positive_pilot_v1.json'


def inputs(part):
    cfg,jobs,seed = X.inputs(part)
    data,old = P.archive(part, cfg['noise'], seed)
    if old != {k:v for k,v in cfg.items() if k!='part'}:
        raise ValueError('different parent')
    cfg.update(parent407=D.file_sha256(X.path(part)), steps411=list(STEPS))
    return cfg,list(zip(jobs,data,strict=True)),seed


def scene(work):
    job, archived = work
    ((item,_),transfer),parent,spec = job
    old,z,_,_,_,mean,h,e,fields = S.prepare(item,include_fields=True)
    for row in (old,transfer,parent):
        if any(row[k]!=archived[k] for k in ('galaxy','scene','digests')):
            raise ValueError('changed identity')
    a, = archived['records']
    if any(a[k]!=z[k] for k in ('identity','mean','site')):
        raise ValueError('changed masks')
    pair = item[0][0][0]
    source = pair[0][0][0][0][0][1]
    if source != pair[1][0][0][0][0][1] or X.A.digest(mean[:,1])!=a['smooth']:
        raise ValueError('changed exposure identity')
    base,small,_ = D.B.D.R.exposures(source)
    light = (base,small)[archived['scene']]
    if X.A.digest(light)!=a['light'] or list(source['id'])!=a['image_id']:
        raise ValueError('wrong frame')
    n = D.B.S.model.f.n
    S.close(D.B.A.crop(light,n).ravel(),mean[:,1]+mean[:,2])
    S.close(D.B.A.crop(base,n).ravel(),mean[:,1])
    if bool(np.any(mean[:,2])) != bool(archived['scene']):
        raise ValueError('changed scene')
    return a,mean,e,h,fields,light,spec


def restore(data, repeat, index):
    a,mean,e,h,fields,light,spec = data
    model = D.B.S.model
    im, record = X.observation(light,model.f.sky,a['image_id'],spec,
                                spec['repeats'].index(repeat),index)
    crop = D.B.A.crop(im,model.f.n)
    counts = X.E.visible(crop,e)
    np.testing.assert_array_equal(counts,X.E.visible(np.where(e.reshape(crop.shape),crop,np.nan),e))
    state = {}
    fit = X.E.reconstruct(model,counts,e,h,fields,source_state=state)
    expected = a['streams'][repeat][index]
    record.update(exterior=X.A.digest(counts),fit=fit['digest'])
    if any(record[k]!=expected[k] for k in record):
        raise ValueError('altered refit')
    D.B.D.check(fit['fit'], expected['refit'])
    op,cov = fit['models']['Cubic']
    bank = fit['bank']
    terms = project(fit,bank[h]-op@bank[e],mean[h])
    D.B.D.check(terms,a['cells']['CC'][repeat*2][index])
    src = Source(state,e,h)
    S.close(src.H@src.original,fit['mu'])
    _,_,signed = arc_context.predict(state['design']*state['peak'],state['prior'],
                                      e,h,state['data'],state['var'])
    S.close(src.H@src.lu.solve(src.E.T@(bank[e]*src.w[:,None])),signed@bank[e])
    return fit, state, src, signed


def project(fit,t,held):
    cov = fit['models']['Cubic'][1]
    parts = np.column_stack((held[:,1]-fit['mu'],held[:,2],np.zeros(len(held))))
    return X.T.solve(t,cov,parts.sum(axis=1),parts)


def pilot(work):
    start = time.monotonic()
    data = scene(work)
    a,_,e,h,_,_,_ = data
    fit,state,s,op = restore(data,'A',0)
    elapsed = time.monotonic()-start
    k = s.K
    inv = LinearOperator(k.shape,matvec=s.lu.solve,rmatvec=lambda x:s.lu.solve(x,'T'))
    condition = float(norm(k,1)*onenormest(inv,t=1))
    print('prepared',elapsed,s.matrix.shape,condition,flush=True)
    columns = []
    for j in range(3):
        for step in STEPS:
            change = fit['bank'][e,j]*step
            t = time.monotonic()
            mu,x,rhs,diag = s.perturb(change)
            dt = time.monotonic()-t
            diag.update(step=step,j=j,seconds=dt,hidden_norm=float(np.linalg.norm(mu)),
                        discrepancy=float(np.linalg.norm(mu-op@change)))
            if j==0 and step==1.:
                counts = state['data'].copy()
                counts[e] += change
                coef,old = arc_spline.refit(state['design'],state['gradient'],e,counts,
                                            state['var'],state['peak'],state['limit'])
                ref = coef/state['peak']
                gap = s.check(ref,rhs)[0]
                S.close(gap,old['gap'])
                diag.update(reference_gap=gap,distance=s.norm(x-ref,diag['gap'],gap))
                if np.prod(s.matrix.shape)<12_000_000:
                    q = bounded_profile.qr_gap(s.matrix,rhs[:,None],np.zeros(len(x)),
                                              np.full(len(x),np.inf),x[:,None])
                    if abs(q['gaps'][0]-diag['gap'])>1e-12:
                        raise ValueError('QR disagreement')
                    diag['qr'] = q
            columns.append(diag)
            print(j,step,dt,diag['steps'],flush=True)
    scale = 1 if sys.platform=='darwin' else 1024
    return dict(galaxy=work[1]['galaxy'], records=[dict(site=a['site'], columns=columns,
        design=list(s.matrix.shape), condition=condition, original_gap=s.original_gap, gap=s.gap,
        active=int((s.x==0).sum()), initial=elapsed, total=time.monotonic()-start,
        memory_bytes=scale*resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        trials=fit['bank'].shape[1])])


if __name__=='__main__':
    cfg,jobs,seed = inputs(0)
    cfg.update(pilot='first scene, first fresh fit, first three trials')
    D.run(cfg,jobs[:1],seed,PATH,__file__,pilot,X.A.H.E.R.setup)
