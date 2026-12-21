"""D-384. Paired measurements with an unchanged exterior-only anchor fit."""
from functools import partial
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_paired_exterior as A

D,H = A.D,A.H
PATH = ROOT/'results/p6/s3_arc_paired_regions_v1.json'
PIN = '17e794ab45b5f270e3849a1554d658272528df58'
ARMS = ('base','exterior','held','full')


def inputs():
    plan,jobs,seed = A.inputs()
    parent = D.read_results(A.PATH)
    sha = D.file_sha256(A.PATH)
    if (sha != D.B.D.committed_sha(PIN,str(A.PATH.relative_to(ROOT)))
            or not parent['results']['complete'] or D.B.D.archive(parent,A.__file__,seed)!=plan):
        raise ValueError('invalid paired archive')
    plan.update(paired_sha256=sha,regions=list(ARMS))
    return plan,list(zip(jobs,parent['results']['rows'],strict=True)),seed


def region_scores(anchor, other, e, h, op, cov, templates):
    if np.any(e&h):
        raise ValueError('held pixels in fit')
    l = np.linalg.cholesky(cov)
    def whiten(x):
        return solve_triangular(l,x,lower=True)
    t = whiten(templates[h]-op@templates[e])
    penalty = .5*(t*t).sum(axis=0)
    def score(x,y):
        return t.T@whiten(x-op@y)-penalty
    base = score(anchor[h],anchor[e])
    held = t.T@whiten((other[h]-anchor[h])/2)
    exterior = -t.T@whiten(op@((other[e]-anchor[e])/2))
    full = score((anchor[h]+other[h])/2,(anchor[e]+other[e])/2)
    np.testing.assert_allclose(base+held+exterior,full,rtol=1e-7,atol=1e-7)
    return dict(base=base, exterior=base+exterior, held=base+held, full=full)


def prepare(other,signal,source,prior,e,h,data,var,op,cov):
    def score(values,shot,e,h,op,projected,noise):
        templates = values[:,:-2]
        result = region_scores(data,other,e,h,op,cov,templates)
        shifted = region_scores(data+signal,other+signal,e,h,op,cov,templates)
        for name in ARMS:
            np.testing.assert_allclose(shifted[name]-result[name],projected[:,-2],rtol=1e-7,atol=1e-7)
        return {k:v.tolist() for k,v in result.items()}
    return score


def measure(item):
    (job,mate),ref = item
    _,a,_ = D.scene(job[0][0][0])
    other,b,_ = D.scene(mate)
    np.testing.assert_array_equal(a[:,1:3],b[:,1:3])
    row = H.replay(job,None,native_only=True,prepare=partial(prepare,other.ravel(),a[:,2]))
    rec, = row['records']
    old, = ref['records']
    if (any(row[k]!=ref[k] for k in ('galaxy','scene','stream','digest'))
            or rec['site']!=old['site'] or old['mate']!=mate[4]):
        raise ValueError('incorrect anchor pairing')
    scores = rec.pop('arms')['native']
    for k,name in [('base','base'),('exterior','joint')]:
        np.testing.assert_allclose(scores[k],old['scores'][name],rtol=1e-7,atol=1e-7)
    rec.update(scores=scores,mate=mate[4])
    return row


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,H.E.R.setup)
