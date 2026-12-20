"""D-335. Source footprint comparisons under a single guarded exterior fit."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_rays as R

D,S = R.D,R.S
PATH = ROOT/'results/p6/s3_arc_sector_trace_v1.json'
KEYS = ('reverse','same','any_parity')


def inputs():
    plan,items,seed = R.P.inputs()
    del plan['training']
    plan['trace'] = 'all D327 sectors under common mask, D307 matching'
    return plan,items,seed


def mass(ops,w,peak):
    if not w.any() or peak<=0:
        raise ValueError('empty region or normalization')
    return np.array([op[w].sum(axis=0).A1 for op in ops])/(peak*w.sum())


def choices(masses):
    n = len(masses)
    if n<2 or n%2:
        raise ValueError('missing opposite sector')
    return [dict(opposite=(i+n//2)%n,partners=[
        dict(index=j,**R.overlap(a,b)) for j,b in enumerate(masses) if i!=j])
        for i,a in enumerate(masses)]


def best(row,key):
    candidates = row['partners']
    top = max(z[key] for z in candidates)
    winners = [z['index'] for z in candidates if z[key]==top]
    opposite, = [z[key] for z in candidates if z['index']==row['opposite']]
    return opposite,top,winners[0] if top>0 and len(winners)==1 else None


def reconstruct(image,site,ref,old):
    cfg,m = D.B.settings,D.B.S.model
    args = m,D.B.grid[site],cfg['widths'],cfg['axes']
    keep,windows,n = S.layout(*args)
    masks = D.P.aperture(*args)
    if (site!=old['site'] or n!=old['available'] or keep.sum()!=old['kept'] or
        [np.flatnonzero(w).tolist() for w in windows]!=[z['held'] for z in old['folds']] or
        [np.flatnonzero(v).tolist() for v in masks]!=ref['masks']):
        raise ValueError('changed masks')
    mask = keep.reshape(image.shape)
    x,peak,info = S.C.patch_prediction.fit(m,np.where(mask,image,0.),mask,normalize_mask=True)
    if info['failed'] or info!=old['fit']:
        raise ValueError('changed nonlinear fit')
    plus,minus,jac = S.C.operators(m,x,peak)
    state = (dict(peak=peak,fit=info),(plus,minus,(plus+minus)@x[13:]),None)
    return state,keep,windows,masks[1:],x,jac


def select(state,target,opposite,pool):
    cfg,m = D.B.settings,D.B.S.model
    if (target&pool).any() or (opposite&~pool).any():
        raise ValueError('invalid pool')
    spec = cfg['spec']
    budget = int(spec['max_sector_fraction']*opposite.sum())
    def pick(mask):
        return D.P.direction(state,m.f.radius.ravel(),target,mask,spec,budget=budget)
    return dict(original=pick(opposite),all=pick(pool))


def trace(image,site,ref,old):
    state,_,windows,(a,b),_,_ = reconstruct(image,site,ref,old)
    masses = [mass(state[1][:2],w,state[0]['peak']) for w in windows]
    records = choices(masses)
    union = np.any(windows,axis=0)
    for w,row in zip(windows,records,strict=True):
        row['matches'] = select(state,w,windows[row['opposite']],union&~w)
    return dict(site=site,digest=state[0]['fit']['final']['vector_sha256'],
                sectors=records,disk=select(state,a,b,b|union))


def measure(job):
    (task,ref),old = job
    image,_,_ = D.scene(task)
    if (old['galaxy'],old['scene'],old['stream'],old['digest'])!=(task[1]['galaxy'],*task[2:5]):
        raise ValueError('changed exposure')
    records = []
    for p,z,base in zip(task[-1],old['records'],ref['records'],strict=True):
        try:
            records.append(trace(image,p,base,z))
        except Exception as exc:
            records.append(dict(site=p,failure=type(exc).__name__,reason=str(exc)))
    return {**old,'records':records}


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,R.P.M.setup)
