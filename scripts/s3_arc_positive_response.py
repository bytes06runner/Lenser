"""D-411 finite source responses, matched scores, and post-score truth probe."""
import argparse
from pathlib import Path
import sys
import time

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_positive_pilot as U

X, S, D = U.X, U.S, U.D
METHODS = ('joint','signed','positive')
BATCHES = 4


def path(part):
    if part not in range(BATCHES):
        raise ValueError('invalid batch')
    return ROOT/f'results/p6/s3_arc_positive_response_v1_{part}.json'


def inputs(part):
    cfg, jobs, seed = U.inputs(part//2)
    sites = {}
    chosen = []
    for job, row in jobs:
        key = row['galaxy'], row['records'][0]['site']
        if sites.setdefault(key,len(sites))%2 == part%2:
            chosen.append((job,row))
    cfg.update(batch411=part,methods411=list(METHODS),target411='D407 clean held, frozen Cubic covariance',
               truth411='add clean signal to fixed control after scoring',pilot411=D.file_sha256(U.PATH))
    return cfg,chosen,seed


def white(lower,x):
    return solve_triangular(lower,x,lower=True)


def size(x):
    return float(np.linalg.norm(x))


def finite(src,lower,change):
    slopes,checks = {}, []
    for step in U.STEPS:
        mu,_,_,d = src.perturb(step*change)
        slopes[step] = mu/step
        error = (np.sqrt(2*src.gap)+np.sqrt(2*d['gap']))/abs(step)
        checks.append([d['gap'],d['steps'],d['changed'],d['active'],d['residual'],float(error)])
    forward,backward,half,minus = [slopes[t] for t in U.STEPS]
    norms = [size(white(lower,x)) for x in (forward-backward,half-minus,forward-half,
                                           backward-minus,(forward+backward-half-minus)/2)]
    return forward,dict(steps=checks,slopes=norms)


def physical(src,lower,signal,e,h,source,joint):
    raw = white(lower,signal[h])
    norm = size(raw)
    if not norm>0:
        raise ValueError('undefined physical signal ratio')
    mu, diag = finite(src,lower,signal[e])
    response = dict(joint=joint@signal[e],signed=source@signal[e],positive=mu)
    terms = {}
    for name,change in response.items():
        residual = raw-white(lower,change)
        terms[name] = [size(residual),float(residual@raw/norm)]
    return dict(raw=norm,terms=terms,diagnostics=diag)


def evaluate(data,repeat,index):
    a,mean,e,h,fields,light,spec = data
    fit,state,src,op = U.restore(data,repeat,index)
    joint,cov = fit['models']['Cubic']
    lower = np.linalg.cholesky(cov)
    # This establishes the K-energy bound on the whitened hidden response.
    source_cov = src.H@src.lu.solve(src.H.T.toarray())
    S.close(source_cov,source_cov.T)
    np.linalg.cholesky(cov-(source_cov+source_cov.T)/2)
    bank = fit['bank']
    transfer = joint@bank[e]
    signed = op@bank[e]
    change, diagnostics = [], []
    for j, delta in enumerate(bank[e].T):
        mu, diag = finite(src,lower,delta)
        diag['difference'] = size(white(lower,mu-signed[:,j]))
        change.append(mu)
        diagnostics.append(diag)
    terms = {}
    for name, t in zip(METHODS,(transfer,signed,np.column_stack(change)),strict=True):
        terms[name] = U.project(fit,bank[h]-t,mean[h])
        S.close(np.sum(terms[name]['q'],axis=0),terms[name]['observed'])
    D.B.D.check(terms['joint'],a['cells']['CC'][repeat*2][index])
    record = dict(terms=terms,diagnostics=diagnostics,baseline_gap=src.gap,
                  original_gap=src.original_gap,active=int((src.x==0).sum()),
                  observed_norm=size(white(lower,mean[h,1]+mean[h,2]-fit['mu'])),
                  normals=a['streams'][repeat][index]['normals'])
    return record,(src,lower,op,joint)


def measure(work):
    start = time.monotonic()
    data = U.scene(work)
    a,_,e,h,_,_,spec = data
    ref = work[1]
    if ref['scene']==0:
        ((item,_),_),_,_ = work[0]
        original_pair = item[0][0][0]
        source = original_pair[0][0][0][0][0][1]
        base, small, _ = D.B.D.R.exposures(source)
        n = D.B.S.model.f.n
        probe_signal = D.B.A.crop(small,n).ravel()-D.B.A.crop(base,n).ravel()
    repeats = {}
    for repeat in spec['repeats']:
        pair = []
        for i in range(spec['exposures_per_repeat']):
            record, frozen = evaluate(data,repeat,i)
            # Truth-only probe, after computing and storing every blind trial for this fit.
            if ref['scene']==0:
                src,lower,op,joint = frozen
                record['probe'] = physical(src,lower,probe_signal,e,h,op,joint)
                record['signal'] = X.A.digest(probe_signal)
                del src,lower,op,joint
            del frozen
            pair.append(record)
            print(a['site'],repeat,i,round(time.monotonic()-start,1),flush=True)
        for name in METHODS:
            terms = [v['terms'][name] for v in pair]
            np.testing.assert_array_equal(X.T.components(terms), X.T.components(terms[::-1]))
        repeats[repeat] = pair
    z = dict(site=a['site'],identity=a['identity'],repeats=repeats,seconds=time.monotonic()-start)
    return dict(galaxy=ref['galaxy'],scene=ref['scene'],records=[z])


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('batch',type=int)
    batch = parser.parse_args().batch
    out = path(batch)
    D.run(*inputs(batch),out,__file__,measure,X.A.H.E.R.setup)
