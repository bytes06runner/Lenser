"""D-383. Use another matched exposure only through exterior measurement differences."""
from functools import partial
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import cho_solve

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_noise_paths as N

D,H,P = N.D,N.H,N.P
PATH = ROOT/'results/p6/s3_arc_paired_exterior_v1.json'
ARMS = ('base','source','lens','joint')


def key(job):
    (task,site,_),_ = job[0]
    return task[1]['galaxy'],site,task[2],task[3]


def inputs():
    plan,jobs,seed = H.inputs()
    by_key = {key(j):j for j in jobs}
    if len(by_key)!=len(jobs):
        raise ValueError('duplicate exposure')
    pairs = []
    for job in jobs:
        g,k,scene,u = key(job)
        mate = by_key[g,k,scene,1-u]
        a,b = job[0][0][0],mate[0][0][0]
        if (u not in (0,1) or a[4]==b[4] or tuple(a[1]['id'])!=tuple(b[1]['id'])):
            raise ValueError('invalid stream pairing')
        pairs.append((job,b))
    plan.update(averaging=list(ARMS),anchor='original fit and scoring covariance',scored='native')
    return plan,pairs,seed


def shifts(first, other, e, weights):
    # Never use any non-exterior pixels from the mate.
    diff = (other[e]-first[e])/2
    return {name:a.T@diff for name,a in weights.items()}


def observed(first, other, e, h, op, s, cov, templates):
    t = templates[h]-op@templates[e]
    w = cho_solve((np.linalg.cholesky(cov),True),t)
    direct = w.T@(first[h]-op@first[e])-.5*(w*t).sum(axis=0)
    weights = {k:a.T@w for k,a in zip(ARMS,(np.zeros_like(op),s,op-s,op),strict=True)}
    changes = shifts(first,other,e,weights)
    np.testing.assert_allclose(changes['source']+changes['lens'],changes['joint'],rtol=1e-7,atol=1e-8)
    combined = first[h]-op@((first[e]+other[e])/2)
    scores = {name:direct-delta for name,delta in changes.items()}
    np.testing.assert_allclose(scores['joint'],w.T@combined-.5*(t*w).sum(axis=0),rtol=1e-7,atol=1e-7)
    return scores,weights,w


def audit(first,other,cov,s,both,ref,values,shot,e,h,op,projected,noise):
    np.testing.assert_allclose(projected[:,:-2],ref,rtol=1e-7,atol=1e-8)
    cols = values[:,:-2]
    scores,weights,w = observed(first,other,e,h,op,s,cov,cols)
    for extra in both.T:
        delta = shifts(first,other,e,weights)
        delta2 = shifts(first+extra,other+extra,e,weights)
        for k in ARMS:
            np.testing.assert_allclose(delta[k],delta2[k],rtol=1e-7,atol=1e-7)
    signal = w.T@(both[h,1]-op@both[e,1])
    smooth = w.T@(both[h,0]-op@both[e,0])
    packed = {}
    full = weights['joint']
    for k,u in weights.items():
        a,b = full-u/2,u/2
        ext = (a.T*shot[e])@a+(b.T*shot[e])@b
        packed[k] = P.packed(ext)
        if k=='base':
            np.testing.assert_allclose(ext+(w.T*shot[h])@w,noise,rtol=1e-7,atol=1e-8)
    np.testing.assert_allclose(packed['joint'],np.asarray(packed['base'])/2)
    return dict(scores={k:v.tolist() for k,v in scores.items()},exterior=packed,
                signal=signal.tolist(),smooth=smooth.tolist())


def prepare(other,both,ref,source,prior,e,h,data,var,op,cov):
    s = N.prepare(source,prior,e,h,data,var,op,cov).args[0]
    return partial(audit,data,other,cov,s,both,ref)


def measure(item):
    job,mate = item
    _,a,_ = D.scene(job[0][0][0])
    other,b,_ = D.scene(mate)
    np.testing.assert_array_equal(a[:,1:3],b[:,1:3])
    physical = job[1]['records'][0]['arms']['native']
    ref = H.M.grid_matrix(physical['gram'],len(physical['energy'])-1)
    row = H.replay(job,None,native_only=True,prepare=partial(prepare,other.ravel(),a[:,1:3],ref))
    rec, = row['records']
    m = rec.pop('arms')
    if m['SGP'] or not m['native']:
        raise ValueError('ambiguous bank')
    rec.update(m['native'],mate=mate[4])
    for k,expected in [('signal',physical['terms'][1]),('smooth',physical['terms'][0]),
                       ('base',physical['scores'])]:
        actual = rec['scores'][k] if k=='base' else rec[k]
        np.testing.assert_allclose(actual,expected[:-1],rtol=1e-7,atol=1e-7)
    return row


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,H.E.R.setup)
