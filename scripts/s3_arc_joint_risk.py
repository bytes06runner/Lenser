"""D-378. Joint whole-grid uncertainty with the D-377 operator frozen."""
import argparse
from pathlib import Path
import sys

import numpy as np
from scipy.special import ndtr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_wide_physics_report as R
from lenser import provenance
from lenser.results_io import write_results

P, D, I, W = R.P, R.D, R.I, R.W
PATH = ROOT/'results/p6/s3_arc_joint_risk_v1.json'
PINS = {P: '74e674fabf862bf8f8a90494730daf79de50bcf5',
        I: 'ba78e4da4f00299958a0089ae1bf23432c3e75e8'}
DRAWS = 2**15
TIE = 100*np.finfo(float).eps


def hashes():
    return {m.PATH.name: D.file_sha256(m.PATH) for m in PINS}


def load():
    digest = hashes()
    docs = {}
    for m, commit in PINS.items():
        if digest[m.PATH.name] != D.B.D.committed_sha(commit, str(m.PATH.relative_to(ROOT))):
            raise ValueError('parent has changed')
        docs[m] = D.read_results(m.PATH)
    seed = docs[P]['provenance']['seed']
    plans = {m: D.B.D.archive(doc, m.__file__, seed) for m, doc in docs.items()}
    if not all(doc['results']['complete'] for doc in docs.values()):
        raise ValueError('incomplete parent')
    plan = dict(inputs=digest, tolerance=plans[I]['tolerance'], draws=DRAWS,
                banks=list(P.MATRICES), seed_keys='seed decision galaxy site stream scene bank')
    by_key = {}
    for r in docs[P]['results']['rows']:
        rec, = r['records']
        k = r['galaxy'], rec['site'], r['stream'], r['scene']
        if k in by_key:
            raise ValueError('duplicate scene')
        by_key[k] = r['digest'], rec
    jobs = []
    for pair in docs[I]['results']['rows']:
        key = pair['galaxy'], pair['site'], 'AB'.index(pair['stream'])
        d = np.asarray(pair['distances'])
        j = pair['nearest']
        if (j != d.argmin() or np.count_nonzero(d == d[j]) != 1
                or pair['near'] != (d[0] <= plan['tolerance'])):
            raise ValueError('bad location')
        for scene, name in enumerate(('control', 'injected')):
            identity, rec = by_key.pop((*key, scene))
            if identity != pair[name]:
                raise ValueError('exposure mismatch')
            for bank, arm in enumerate(P.MATRICES):
                m = rec['arms'][arm]
                R.validate(m, rec['wide'], scene, True)
                jobs.append(([*key, scene, bank], m, d, j, pair['near']))
    if by_key or not jobs:
        raise ValueError('unmatched archives')
    return plan, seed, jobs


def factor(v):
    if v.ndim != 2 or v.shape[0] != v.shape[1] or not np.isfinite(v).all() or not np.array_equal(v, v.T):
        raise ValueError('invalid covariance')
    w, u = np.linalg.eigh(v)
    if w.min() < -TIE*len(v)*abs(w).max():
        raise ValueError('negative variance')
    a = u*np.sqrt(np.maximum(w, 0))
    # Duplicate templates must see bitwise identical draws even when
    # the eigensolver rounds an exact zero eigenvalue slightly upward.
    _, first, inverse = np.unique(v, axis=0, return_index=True, return_inverse=True)
    a = a[first[inverse.ravel()]]
    np.testing.assert_allclose(a@a.T, v, atol=TIE*len(v)*abs(w).max(), rtol=TIE)
    return a


def pairwise(mu, v, j):
    diff = mu-mu[j]
    scale = np.diag(v)+v[j,j]
    var = scale-2*v[:,j]
    if np.any(var < -TIE*scale):
        raise ValueError('negative difference variance')
    ok = var > 0
    p = (diff > TIE*np.maximum(1., np.maximum(abs(mu), abs(mu[j])))).astype(float)
    p[ok] = ndtr(diff[ok]/np.sqrt(var[ok]))
    return p


def estimate(x):
    return [float(x.mean()), float(x.std(ddof=1)/np.sqrt(len(x)))]


def check_mc(actual, target, se, size, span=1):
    if np.any(abs(actual-target) > 7*se+5*span/size):
        raise ValueError('Monte Carlo validation failed')


def outcomes(mu, v, noise, d, tol, j):
    x = noise+mu
    if j is None:
        return dict(peak=x.max(axis=1)), {}
    p = pairwise(mu, v, j)
    ref = x[:, [j]]
    above = x-ref > TIE*np.maximum(1., np.maximum(abs(x), abs(ref)))
    ranks = 1.+above.sum(axis=1)
    n = len(noise)
    check_mc(above.mean(axis=0), p, np.sqrt(p*(1-p)/n), n)
    check_mc(ranks.mean(), 1+p.sum(), estimate(ranks)[1], n, len(mu)-1)
    best = x.max(axis=1, keepdims=True)
    unique = ((best-x) <= TIE*np.maximum(1., abs(best))).sum(axis=1) == 1
    idx = x.argmax(axis=1)
    events = dict(nearest=(unique & (idx == j)).astype(float),
                  radius=(unique & (d[idx] <= tol)).astype(float))
    return events, dict(rank=float(1+p.sum()), outrank=p.tolist(), sampled_rank=estimate(ranks))


def simulate(means, v, d, tol, j, entropy, draws=DRAWS):
    a = factor(v)
    noise = np.random.default_rng(entropy).standard_normal((draws, len(v)))@a.T
    var = np.diag(v)
    if np.any(abs(noise.var(axis=0, ddof=1)-var) > 7*var*np.sqrt(2/(draws-1)) + TIE*var.max()):
        raise ValueError('simulated variance mismatch')
    data, previous = {}, None
    for name, m in zip(('with', 'without'), means, strict=True):
        events, row = outcomes(m, v, noise, d, tol, j)
        row.update({k: estimate(x) for k, x in events.items()})
        data[name] = row
        if previous is not None:
            data['change'] = {k: estimate(x-previous[k]) for k, x in events.items()}
        previous = events
    return data


def analyze(job, seed, tol):
    keys, m, d, j, near = job
    g, s, u, injected, bank = keys
    if len(m['scores']) != len(d)+1:
        raise ValueError('center column absent')
    v = R.unpack(m['noise'], len(d)+1)[:-1, :-1]
    grid = {k: np.asarray(m[k])[..., :-1] for k in ('scores','energy','terms')}
    scores = W.scores(grid, control=not injected)
    obs = {k: W.measure(x, d, j, tol) if injected else dict(peak=float(max(x)))
           for k, x in zip(W.ARMS, scores, strict=True)}
    mc = simulate(scores[2:], v, d, tol, j if injected else None, [seed, 378, *keys])
    return dict(label=f"{g}/{s}/{'AB'[u]}", bank=P.MATRICES[bank], near=near,
                injected=bool(injected), observed=obs, mc=mc, target=j if injected else None)


def run(report):
    if not report and PATH.exists():
        raise FileExistsError(PATH)
    stamp = provenance.code_fingerprint(ROOT)
    plan, seed, jobs = load()
    rows = [analyze(job, seed, plan['tolerance']) for job in jobs]
    if report:
        doc = D.read_results(PATH)
        if not doc['results']['complete'] or D.B.D.archive(doc, __file__, seed) != plan:
            raise ValueError('invalid archive')
        D.B.D.check(rows, doc['results']['rows'])
        display(doc['results']['rows'], plan)
        return
    p = provenance.collect(seed=seed, config=dict(plan, fingerprint=stamp), entry_point=__file__,
                           dataset_version='D-377 moments and D-373 development grids', repo_root=ROOT)
    if p['git_dirty'] or stamp != provenance.code_fingerprint(ROOT) or hashes() != plan['inputs']:
        raise ValueError('changed code or inputs')
    write_results(PATH, results=dict(complete=True, rows=rows), provenance=p)


def display(rows, plan):
    line, fmt, count = W.line, W.fmt, W.count

    def se(x):
        return f'{x[0]:.5f} ± {x[1]:.5f}'

    print('# D-378 · Whole-grid competition under direct noise\n')
    print('[Protocol](../research/P6_arc_joint_risk.md) · [Inputs](P6_arc_wide_physics.md) · '
          '[Archive](../../results/p6/s3_arc_joint_risk_v1.json)\n')
    print(f"{plan['draws']} joint Gaussian draws per map. Radius {plan['tolerance']} arcsec. "
          'Native uses fitted inputs. SGP supplies simulated source, rays and halo profile. '
          'Fixed fits and unit strength. The true center is excluded. Repeated development '
          'views share galaxies. No alarm cut or refitting.\n')
    print('## Archived draws on nearby injections\n')
    line('Bank','Errors included','Nearest','Inside radius')
    line('---','---','---:','---:')
    for bank in P.MATRICES:
        sub = [r for r in rows if r['bank']==bank and r['near'] and r['injected']]
        for k in W.ARMS:
            line(bank, k, count([r['observed'][k]['winners']==[r['target']] for r in sub]),
                 count([r['observed'][k]['inside'] for r in sub]))
    for near in (True, False):
        group = [r for r in rows if r['near']==near]
        W.title(('Nearby' if near else 'Other')+' development views')
        print('Fresh direct noise. Expected ranks are analytic. Probabilities show estimate ± '
              'simulation standard error. Changes remove the smooth residual using the same '
              'draws. A zero empirical error can reflect no observed transitions.\n')
        line('Injection','Bank','Rank with','Rank without','Nearest with','Nearest without',
             'Change','Radius with','Radius without','Change')
        line('---','---',*(['---:']*8))
        for r in group:
            if r['injected']:
                m = r['mc']
                line(r['label'], r['bank'], *(fmt(m[k]['rank']) for k in ('with','without')),
                     *(se(m[k][metric]) for metric in ('nearest','radius')
                       for k in ('with','without','change')))
        print('\nControl peaks are maximum scores. They have no true location.\n')
        line('Control','Bank','Observed','Noise only','Smooth only','Neither',
             'Fresh with','Fresh without','Change')
        line('---','---',*(['---:']*7))
        for r in group:
            if not r['injected']:
                line(r['label'], r['bank'], *(fmt(r['observed'][k]['peak']) for k in W.ARMS),
                     *(se(r['mc'][k]['peak']) for k in ('with','without','change')))
    print('\nSimulation uncertainty covers numerical integration only. The fits and masks '
          'retain dependence on the original data. No estimate of blind detection performance.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', action='store_true')
    run(parser.parse_args().report)
