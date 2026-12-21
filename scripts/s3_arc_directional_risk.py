"""D-371. Compare native directional uncertainties to the other exposure."""
from pathlib import Path
import hashlib
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_covariance as X

D,F,M = X.D,X.F,X.M
PATH = ROOT/'results/p6/s3_arc_directional_risk_v1.json'
ORDERS = ('AB','BA')


def inputs():
    plan,jobs,seed = X.inputs()
    doc = D.read_results(X.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,X.__file__,seed)!=plan:
        raise ValueError('invalid D-370')
    work = []
    for (pair,native,ref,filters),row in zip(jobs,doc['results']['rows'],strict=True):
        z, = row['records']
        if (row['galaxy']!=pair[0][0][0][1]['galaxy'] or z['digests']!=ref['digests']
                or any(z[k]!=native[k] for k in ('site','support','grid'))):
            raise ValueError('changed control')
        X.validate(np.asarray(z['cells']),filters)
        work.append((pair,native,filters,z['blocks']))
    plan.update(covariance_sha256=D.file_sha256(X.PATH), orders=list(ORDERS),
                repeat='fixed native contrast, opposite observed image, conditional fresh draw')
    return plan,work,seed


def exposures(pair,states):
    cfg = D.B.settings['meta']['base']['config']
    row = pair[0][0][0][1]
    mu,_,_ = D.B.D.R.exposures(row)
    keys = []
    for i,(item,s) in enumerate(zip(pair,states,strict=True)):
        task = item[0][0]
        if task[1]!=row or tuple(task[2:4])!=(0,i):
            raise ValueError('wrong control or stream')
        key = (*row['id'],cfg['noise_stream']+i)
        rng = np.random.default_rng(np.random.SeedSequence(cfg['seed'],spawn_key=key))
        shot = rng.standard_normal(mu.shape)
        sky = rng.standard_normal(mu.shape)
        full = mu+np.sqrt(abs(mu))*shot+s['sky']*sky
        if hashlib.sha256(full.tobytes()).hexdigest()!=task[4]:
            raise ValueError('different noise law or stream')
        for img,vector in ((full,s['y']),(mu,s['mean'])):
            np.testing.assert_array_equal(D.B.A.crop(img,D.B.S.model.f.n).ravel(),vector)
        keys.append(list(key))
    if len(keys)!=2 or keys[0]==keys[1]:
        raise ValueError('missing distinct exposures')
    return keys


def directional(s,blocks,opposite):
    e,h,mu = s['keep'],s['held'],s['mean']
    if (e & h).any() or not e.any() or not h.any():
        raise ValueError('overlapping or empty masks')
    p = s['op']
    u = s['raw'][:,1:]-s['raw'][:,:1]
    F.close(u,X.C.patterns(s))
    a = np.linalg.solve(s['cov'],u)
    white = solve_triangular(s['lower'],u,lower=True)
    v = (a*u).sum(0)
    F.close(v,(white*white).sum(0))
    shares = np.stack([(a*(block@a)).sum(0) for block in blocks])
    F.close(shares.sum(0),v)
    zero = np.all(u==0.,axis=0)
    if np.any(v[~zero]<=0) or np.any(shares[0,~zero]<=0):
        raise ValueError('nonpositive variance')
    d = abs(mu)+s['sky']**2
    ext = p.T@a
    held_var = d[h]@(a*a)
    exterior_var = d[e]@(ext*ext)
    full = np.diag(d[h])+(p*d[e])@p.T
    F.close(held_var+exterior_var,(a*(full@a)).sum(0))
    bias = (mu[h]-p@mu[e])@a
    noise = opposite-mu
    held_noise = noise[h]@a
    exterior_noise = -noise[e]@ext
    observed = (opposite[h]-p@opposite[e])@a
    F.close(observed,bias+held_noise+exterior_noise)
    values = dict(quoted=v,measurement=shares[0],source=shares[1],lens=shares[2],
                  bias=bias,held_var=held_var,exterior_var=exterior_var,
                  held_noise=held_noise,exterior_noise=exterior_noise,observed=observed)
    if not np.isfinite(list(values.values())).all():
        raise ValueError('nonfinite directional value')
    return dict(zero=zero.tolist(),**{k:w.tolist() for k,w in values.items()})


def check_bias(s,native,i,values):
    # D-366 archives this residual in common pixel units, before projection.
    sd = np.sqrt(abs(s['mean'][s['held']])+s['sky']**2)
    white = solve_triangular(s['lower'],sd*native['bias'][i],lower=True)
    t = s['templates']
    F.close(white@(t[:,1:]-t[:,:1]),values['bias'])


def replay(data,native,i):
    bank = native['banks'][i]
    F.close(np.add(data['bias'],data['exterior_noise']),bank['cells'][i+1])
    F.close(data['observed'],np.add(bank['cells'][i+1],data['held_noise']))


def measure(job):
    pair,native,filters,prior = job
    states = [M.frozen(item,with_filters=True,with_design=True) for item in pair]
    F.matched(*states)
    D.B.D.check([s['state'] for s in states],native['states'])
    keys = exposures(pair,states)
    a = states[0]
    if (M.digest(a['keep'],a['held'])!=native['support'] or M.digest(a['grid'])!=native['grid']
            or M.digest(a['mean'])!=native['mean'] or a['optics']!=native['optics']
            or a['sky']!=native['sky']):
        raise ValueError('changed reference')
    rows = []
    for i,(s,old,diag) in enumerate(zip(states,filters['filters'],prior,strict=True)):
        blocks,info = X.recover(s,old)
        D.B.D.check(info,diag)
        arm = directional(s,blocks,states[1-i]['y'])
        check_bias(s,native,i,arm)
        replay(arm,native,i)
        raw = s['raw']
        observed = (s['y'][s['held']]-s['op']@s['y'][s['keep']])
        weighted = np.linalg.solve(s['cov'],raw)
        scores = observed@weighted-.5*np.sum(raw*weighted,axis=0)
        F.close(scores,s['scores'])
        F.close(scores[1:]-scores[0], np.add(native['banks'][i]['cells'][3*i],
                native['banks'][i]['noise'])+native['banks'][i]['cost'])
        rows.append(dict(order=ORDERS[i],values=arm))
    z = dict(site=native['site'],grid=native['grid'],support=native['support'],
             keys=keys,digests=[s['state']['digest'] for s in states],orders=rows)
    return dict(galaxy=pair[0][0][0][1]['galaxy'],records=[z])


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,X.C.S.A.E.R.T.R.P.M.setup)
