"""D-358. Frozen score differences versus the best linear crop separation."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_oracle_grid as G

D,R = G.D,G.R
PATH = ROOT/'results/p6/s3_arc_separation_v1.json'


def inputs():
    plan,jobs,seed = G.inputs()
    doc = D.read_results(G.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,G.__file__,seed)!=plan:
        raise ValueError('wrong parent')
    plan.update(oracle_sha256=D.file_sha256(G.PATH),comparison='true profile vs grid then null',
                noise='fresh draw at injected mean, fixed operators')
    return plan,list(zip(jobs,doc['results']['rows'],strict=True)),seed


def separation(delta,target,keep,op,cov,var,smooth,noise):
    if ((target&keep).any() or not np.isfinite(var).all() or (var<=0).any()
            or not target.any() or not keep.any()):
        raise ValueError('invalid support or variance')
    projected = delta[target]-op@delta[keep]
    f = np.linalg.solve(cov,projected)
    w = np.zeros_like(delta,dtype=float)
    w[target] = f
    w[keep] = -op.T@f
    sd = np.sqrt(var@(w*w))
    direct = np.sum(w*delta,axis=0)
    if not (sd>0).all() or not (direct>0).all():
        raise ValueError('zero separation')
    np.testing.assert_allclose(direct,np.sum(f*projected,axis=0),rtol=1e-8,atol=1e-10)
    whitened = delta/np.sqrt(var[:,None])
    full = np.linalg.norm(whitened,axis=0)
    support = np.linalg.norm(whitened[target|keep],axis=0)
    actual = direct/sd
    if (actual>support*(1+1e-8)).any():
        raise ValueError('linear bound exceeded')
    return dict(crop=full,target=np.linalg.norm(whitened[target],axis=0),support=support,
                actual=actual,sd=sd,margin=.5*direct,smooth=smooth@w,noise=noise@w)


def measure(item):
    ((job,_),old) = item
    task,site,records,index = job
    z, = old['records']
    if (old['galaxy'],old['stream'],old['digest'],z['site'],z['index'])!=(
            task[1]['galaxy'],task[3],task[4],site,index):
        raise ValueError('wrong view')
    image,cols,parts = D.scene(task)
    x,peak,keep,held,masks,cov,ops,_ = R.system(image,site,records)
    mask = masks['none']
    target = np.zeros_like(held)
    target[held] = mask
    m = D.B.S.model
    grid = np.vstack([records[-1]['grid'],task[1]['position']])
    np.testing.assert_allclose(z['distances'],np.linalg.norm(grid[:-1]-grid[-1],axis=1))
    for name,v in G.banks(m,x,peak,parts,grid,task[1],cols[:,1]):
        if name=='true_profile':
            break
    else:
        raise ValueError('no supplied templates')
    np.testing.assert_allclose(v[:,-1],cols[:,2],rtol=1e-7,atol=1e-6)
    delta = np.column_stack([v[:,[-1]]-v[:,:-1],v[:,-1]])
    var = m.f.sky**2+abs(cols[:,1]+cols[:,2])
    out = separation(delta,target,keep,ops['joint'][mask],cov[np.ix_(mask,mask)],var,cols[:,1],cols[:,3])
    ref = z['arms']['true_profile']
    smooth,signal,noise = np.asarray(ref['terms'])
    for k,values in [('smooth',smooth),('noise',noise),('margin',signal-.5*np.array(ref['energy']))]:
        np.testing.assert_allclose(out[k],values[-1]-np.r_[values[:-1],0.],atol=1e-7,rtol=1e-7)
    return dict(galaxy=old['galaxy'],stream=old['stream'],digest=old['digest'],
                records=[dict(site=site,index=index,distances=z['distances'],
                              values={k:a.tolist() for k,a in out.items()})])


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,R.setup)
