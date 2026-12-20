"""D-361. Full joint target on the complement of the exterior blur footprint."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_spline as S
from lenser import arc_block

D,F,R = S.D,S.F,S.R
PATH = ROOT/'results/p6/s3_arc_eligible_v1.json'
ARMS = ('original','cubic','wide_original','wide_cubic')


def inputs():
    plan,jobs,seed = S.inputs()
    doc = D.read_results(S.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,S.__file__,seed)!=plan:
        raise ValueError('changed spline archive')
    plan.update(spline_sha256=D.file_sha256(S.PATH),eligible=list(ARMS))
    return plan,list(zip(jobs,doc['results']['rows'],strict=True)),seed


def eligible(blur,keep):
    footprint = np.asarray(blur[keep].sum(axis=0)).ravel()>0
    held = blur@footprint.astype(float)==0.
    if not held.any() or not keep.any() or np.any(held&keep):
        raise ValueError('invalid exterior')
    return held


def exterior(image,site,records):
    ref,old,trace,fine = records
    state,keep,_,(target,_),x,jac = R.T.reconstruct(image,site,ref,old)
    if state[0]['fit']['final']['vector_sha256']!=trace['digest']:
        raise ValueError('changed fit')
    peak = state[0]['peak']
    m = D.B.S.model
    held = eligible(m.blur,keep)
    if np.any(target&~held) or not (held&~target).any():
        raise ValueError('target not nested')
    small = target[held]
    p,q,light = state[1]
    var = m.f.sky**2+abs(light)
    y = image.ravel()
    prior = D.P.precision(m.n,m.cfg['smooth_width'])
    args = ((p+q).tocsr(),jac,prior,keep)
    rest = (np.where(keep,y,0.),var)
    _,cov,op,_ = arc_block.predict(*args,held,*rest)
    _,sub,base,_ = arc_block.predict(*args,target,*rest)
    np.testing.assert_allclose(sub,cov[np.ix_(small,small)],atol=1e-6,rtol=1e-7)
    np.testing.assert_allclose(base,op[small],atol=1e-7,rtol=1e-7)
    return x,peak,keep,held,var,prior,args[0],op,cov,sub,small


def templates(x,peak,keep,var,y,site,fine):
    m = D.B.S.model
    meta = D.B.settings['meta']['base']
    scan = meta['config']['scan']
    grid = np.array(fine['grid'])
    np.testing.assert_allclose(grid,D.B.grid[site]+F.offsets(fine['step'],meta['config']['localization']))
    kw = S.arc_scale.halo(D.B.S.S.cosmo,scan['mass']*meta['fraction'],scan['concentration'],scan['truncation'])
    lens = S.arc_scale.TNFW()
    fields = [lens.derivatives(m.f.x,m.f.y,center_x=u,center_y=v,**kw) for u,v in grid]
    original = D.P.C.templates(m,x,peak,fields)
    grad = R.L.gradient(m.n,m.cfg['smooth_width'])
    cubic,fit = S.arc_spline.templates(m,x,peak,keep,y,var,fields,grad,3)
    return original,cubic,fit


def components(image,site,records):
    x,peak,keep,held,var,_,_,op,cov,sub,small = exterior(image,site,records)
    original,cubic,fit = templates(x,peak,keep,var,image.ravel(),site,records[-1])
    def residual(v):
        return v[held]-op@v[keep]
    return cov,sub,small,residual,original,cubic,fit,int(small.sum()),int(held.sum())


def compare(image,site,records):
    cov,sub,small,residual,original,cubic,fit,n_target,n_held = components(image,site,records)
    y = image.ravel()
    def both(v):
        z = residual(v)
        return F.S.white(sub,z[small]),F.S.white(cov,z)
    a,b = both(y)
    t,u = both(original)
    h,k = both(cubic)
    maps = {}
    templates = (t,h,u,k)
    for name,w,r in zip(ARMS,templates,(a,a,b,b),strict=True):
        energy = (w*w).sum(0)
        maps[name] = dict(scores=(r@w-.5*energy).tolist(),energy=energy.tolist())

    def diagnose(cols):
        c,d = both(cols[:,1:])
        power,wide = (float(v[:,1]@v[:,1]) for v in (c,d))
        if wide+1e-8<power:
            raise ValueError('non-nested power')
        for name,w,r in zip(ARMS,templates,(c,c,d,d),strict=True):
            terms = r.T@w
            z = maps[name]
            np.testing.assert_allclose(terms.sum(0)-.5*np.array(z['energy']),z['scores'],atol=1e-7,rtol=1e-7)
            z['terms'] = terms.tolist()
        return dict(site=site,power=power,wide=wide,maps=maps,fit=fit,
                    target_pixels=n_target,wide_pixels=n_held)
    return diagnose


def measure(item):
    (task,site,records),old = item
    if (task[1]['galaxy'],*task[2:5])!=tuple(old[k] for k in ('galaxy','scene','stream','digest')):
        raise ValueError('exposure')
    image,cols,_ = D.scene(task)
    z = compare(image,site,records)(cols)
    ref, = old['records']
    if z['site']!=ref['site']:
        raise ValueError('wrong disk')
    D.B.D.check(z['fit'],ref['fits']['cubic'])
    for key in ('original','cubic'):
        D.B.D.check(z['maps'][key],ref['maps'][key])
    np.testing.assert_allclose(z['power'],ref['power'],atol=1e-7)
    return {**old,'records':[z]}


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,R.T.R.P.M.setup)
