"""D-379. Trial discrimination and common-covariance reweighting after projection."""
import argparse
from pathlib import Path
import sys

import numpy as np
from scipy.special import ndtr
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_joint_risk as J
from lenser import provenance
from lenser.results_io import write_results

R, W, P, D = J.R, J.W, J.P, J.D
PATH = ROOT/'results/p6/s3_arc_grid_information_v1.json'
PIN = 'f23de2e143716336514960595704c046052b1a1b'
AVERAGES = (1, 4, 16)


def inputs():
    plan, seed, jobs = J.load()
    sha = D.file_sha256(J.PATH)
    if sha != D.B.D.committed_sha(PIN, str(J.PATH.relative_to(ROOT))):
        raise ValueError('changed risk archive')
    parent = D.read_results(J.PATH)
    if not parent['results']['complete'] or D.B.D.archive(parent, J.__file__, seed) != plan:
        raise ValueError('invalid risk record')
    plan.update(averages=list(AVERAGES), joint_sha256=sha)
    return plan, seed, zip(jobs, parent['results']['rows'], strict=True)


def grid_matrix(packed, size):
    # Lower-triangle row order puts the entire center row last.
    if len(packed) != (size+1)*(size+2)//2:
        raise ValueError('unexpected center row')
    return R.unpack(packed[:size*(size+1)//2], size)


def operators(g, v):
    rank = int(np.linalg.matrix_rank(v))
    if rank != len(v):
        raise ValueError('singular projected covariance')
    l = np.linalg.cholesky(v)
    h = solve_triangular(l, g, lower=True)
    a = solve_triangular(l.T, h, lower=False).T
    cov = h.T@h
    np.testing.assert_allclose(v@a.T, g, rtol=1e-7, atol=1e-9)
    # Avoid cancellation from two amplified products with dense V.
    propagated = a@l
    np.testing.assert_allclose(propagated, h.T, rtol=1e-7, atol=1e-9)
    for m in (propagated@propagated.T, a@g):
        np.testing.assert_allclose(m, cov, rtol=1e-7, atol=1e-9)
    return a, cov, h, dict(rank=rank, condition=float(np.linalg.cond(v)))


def contrasts(g, v, h, j):
    idx = np.delete(np.arange(len(v)), j)
    diff = h[:, [j]]-h[:, idx]
    ideal = np.linalg.norm(diff, axis=0)
    width = v[j,j]+np.diag(v)[idx]-2*v[j,idx]
    gap = g[j,j]+np.diag(g)[idx]-2*g[j,idx]
    if np.any(width <= 0) or np.any(gap < 0):
        raise ValueError('invalid pair contrast')
    current = gap/np.sqrt(width)
    if not np.isfinite([ideal, current]).all() or np.any(current > ideal+1e-8*np.maximum(ideal,1.)):
        raise ValueError('invalid separation')
    return [dict(k=int(idx[i]), ideal=float(ideal[i]), current=float(current[i]),
                 accuracy=float(ndtr(ideal[i]/2))) for i in np.argsort(ideal, kind='stable')]


def one_rule(y, noise, a, cov, energy, d, tol, j):
    mean = a@y-energy/2
    events, data = J.outcomes(mean, cov, noise, d, tol, j)
    data.update({k:J.estimate(x) for k,x in events.items()})
    return events, data


def compare(y, noise, a, v, cov, e, d, tol, j, n):
    results = {}
    x = noise/np.sqrt(n)
    left, results['base'] = one_rule(y, x, np.eye(len(e)), v/n, e, d, tol, j)
    right, results['weighted'] = one_rule(y, x@a.T, a, cov/n, np.diag(cov), d, tol, j)
    results['change'] = {k:J.estimate(right[k]-left[k]) for k in left}
    return results


def analyze(job, parent, seed, tol):
    keys, m, d, j, near = job
    g, s, u, scene, bank = keys
    identity = dict(label=f"{g}/{s}/{'AB'[u]}", bank=P.MATRICES[bank], near=near,
                    injected=bool(scene), target=j if scene else None)
    if any(parent[k] != val for k, val in identity.items()):
        raise ValueError('map identity differs')
    size = len(d)
    gram, v = [grid_matrix(m[k], size) for k in ('gram', 'noise')]
    e = np.asarray(m['energy'])[:-1]
    np.testing.assert_allclose(np.diag(gram), e)
    b, signal, direct = np.asarray(m['terms'])[:, :-1]
    a, cov, h, info = operators(gram, v)
    j = identity['target']
    rivals = contrasts(gram, v, h, j) if scene else None
    noise = np.random.default_rng([seed, 378, *keys]).standard_normal((J.DRAWS, size))@J.factor(v).T
    expected = np.diag(cov)
    if np.any(abs((noise@a.T).var(axis=0, ddof=1)-expected) >
              7*expected*np.sqrt(2/(len(noise)-1)) + J.TIE*expected.max()):
        raise ValueError('weighted covariance check failed')
    observed = {}
    for k,y in zip(W.ARMS, (signal+b+direct, signal+direct, signal+b, signal), strict=True):
        obs = {}
        for name, x in [('base',y-e/2), ('weighted',a@y-expected/2)]:
            obs[name] = W.measure(x, d, j, tol) if scene else dict(peak=float(max(x)))
        D.B.D.check(obs['base'], parent['observed'][k])
        observed[k] = obs
    fresh = {}
    for mode,y in [('with',signal+b), ('without',signal)]:
        fresh[mode] = {str(n):compare(y,noise,a,v,cov,e,d,tol,j,n) for n in AVERAGES}
        D.B.D.check(fresh[mode]['1']['base'], parent['mc'][mode])
    return dict(**identity, info=info, rivals=rivals, observed=observed, fresh=fresh)


def run(report):
    if not report and PATH.exists():
        raise FileExistsError(PATH)
    stamp = provenance.code_fingerprint(ROOT)
    plan, seed, pairs = inputs()
    rows = [analyze(job, parent, seed, plan['tolerance']) for job, parent in pairs]
    if report:
        doc = D.read_results(PATH)
        if not doc['results']['complete'] or D.B.D.archive(doc, __file__, seed) != plan:
            raise ValueError('invalid archive')
        D.B.D.check(rows, doc['results']['rows'])
        display(doc['results']['rows'], plan)
        return
    p = provenance.collect(seed=seed, config=dict(plan, fingerprint=stamp), entry_point=__file__,
                           dataset_version='D-377 projected summaries and D-378 ranks', repo_root=ROOT)
    if (p['git_dirty'] or stamp != provenance.code_fingerprint(ROOT) or J.hashes()!=plan['inputs']
            or D.file_sha256(J.PATH)!=plan['joint_sha256']):
        raise ValueError('changed code or inputs')
    write_results(PATH, results=dict(complete=True, rows=rows), provenance=p)


def display(rows, plan):
    line, fmt, count = W.line, W.fmt, W.count
    def se(x):
        return f'{x[0]:.5f} ± {x[1]:.5f}'

    def subset(bank, scene):
        return [r for r in rows if r['injected']==scene and r['bank']==bank and r['near']]

    print('# D-379 · Trial separation in projected measurements\n')
    print('[Protocol](../research/P6_arc_grid_information.md) · [Baseline](P6_arc_joint_risk.md) · '
          '[Archive](../../results/p6/s3_arc_grid_information_v1.json)\n')
    print(f"{len(rows)} development maps including repeats and controls. "
          f"Minimum covariance rank {min(r['info']['rank'] for r in rows)}. "
          f"Largest condition number {max(r['info']['condition'] for r in rows):.5g}. "
          f"Radius {plan['tolerance']} arcsec. {plan['draws']} paired draws per map. "
          'SGP uses supplied source, rays and profile. Weighting uses simulated noise covariance. '
          'The known center is excluded from the measurements and search.\n')
    print('## Ideal binary discrimination on nearby views\n')
    print('The nearest grid template competes against its least separated rival. Equal priors, '
          'fixed covariance, no smooth residual. Accuracy applies to that pair alone, assuming '
          'one template is exact. Separations are in noise standard deviations.\n')
    line('View','Bank','Nearest','Rival','Current separation','Ideal separation','Ideal pair accuracy')
    line('---','---',*(['---:']*5))
    for r in rows:
        if r['near'] and r['injected']:
            h = r['rivals'][0]
            line(r['label'], r['bank'], r['target'], h['k'], fmt(h['current']),
                 fmt(h['ideal']), fmt(h['accuracy']))
    W.title('Actual off-grid injections on nearby views')
    print('Counts require a unique winner. No threshold. Controls use every archived pair '
          'and count peak increases relative to the current rule.\n')
    line('Bank','Errors','Base nearest','Weighted nearest','Base inside','Weighted inside','Controls rising')
    line('---','---',*(['---:']*5))
    for bank in P.MATRICES:
        for k in W.ARMS:
            group = subset(bank, True)
            controls = [r['observed'][k] for r in rows if not r['injected'] and r['bank']==bank]
            line(bank, k, *(count([r['observed'][k][name]['winners']==[r['target']] for r in group])
                           for name in ('base','weighted')),
                 *(count([r['observed'][k][name]['inside'] for r in group]) for name in ('base','weighted')),
                 count([x['weighted']['peak'] > x['base']['peak'] for x in controls]))
    for mode in ('with','without'):
        W.title('Fresh draws '+mode+' the smooth residual')
        print('Nearby injections. n averages independent direct noise with all else fixed. '
              'Expected ranks are analytic. Probabilities and paired changes show simulation '
              'standard errors. Repeated views share galaxies.\n')
        line('View','Bank','n','Rank base','Rank weighted','Nearest base','Nearest weighted','Change',
             'Radius base','Radius weighted','Change')
        line('---','---',*(['---:']*9))
        for r in rows:
            if r['near'] and r['injected']:
                for n in AVERAGES:
                    m = r['fresh'][mode][str(n)]
                    line(r['label'], r['bank'], n, fmt(m['base']['rank']), fmt(m['weighted']['rank']),
                         *(se(m[k][metric]) for metric in ('nearest','radius')
                           for k in ('base','weighted','change')))
        print('\nAll controls. Counts use the sign of the estimated mean change. '
              'Archive includes individual peak estimates and paired errors.\n')
        line('Bank','n','Mean peaks rising','Minimum change','Maximum change')
        line('---','---:','---:','---:','---:')
        for bank in P.MATRICES:
            for n in AVERAGES:
                x = [r['fresh'][mode][str(n)]['change']['peak'][0] for r in rows
                     if r['bank']==bank and not r['injected']]
                line(bank, n, count([v>0 for v in x]), fmt(min(x)), fmt(max(x)))
    print('\nAn empirical zero error can miss rare transitions. Raw peaks use different '
          'score scales. No calibrated false alarm estimate, refit or blind deployment test.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', action='store_true')
    run(parser.parse_args().report)
