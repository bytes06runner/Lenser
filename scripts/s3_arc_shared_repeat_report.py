"""D-406. Fresh held measurements conditional on the same fitted exterior."""
from pathlib import Path
import sys

import numpy as np
from scipy.special import log_ndtr, ndtr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_shared_repeat as L

Q, S, T, D = L.Q, L.S, L.T, L.D
V, R = Q.V, Q.R
line, fmt = R.line, R.fmt
PIN = '9c13a11b88109e26281b85393b821a0c42962ed9'


def root(k):
    if (k.ndim != 2 or k.shape[0] != k.shape[1] or not np.isfinite(k).all()
            or not np.allclose(k, k.T, atol=1e-12, rtol=1e-12)):
        raise ValueError('invalid projected covariance')
    eig, vec = np.linalg.eigh(k)
    tol = 100*len(k)*np.finfo(float).eps*max(1., abs(eig).max())
    if eig.min() < -tol:
        raise ValueError('negative variance')
    h = (vec*np.sqrt(eig.clip(min=0.))) @ vec.T
    np.testing.assert_allclose(h @ h.T, k, rtol=1e-10, atol=2*tol)
    return h


def prob(gap, sigma):
    return float(ndtr(gap/sigma)) if sigma > 0 else float(gap > 0)


def log_bound(m, h, j):
    """Smallest log probability, retaining tails that underflow as probabilities."""
    def logp(gap, scale):
        if scale > 0:
            return float(log_ndtr(gap/scale)/np.log(10.))
        return 0. if gap > 0 else -np.inf
    risks = [(logp(m[j], np.linalg.norm(h[j])), 'positivity')]
    for i in range(len(m)):
        if i != j:
            risks.append((logp(m[j]-m[i], np.linalg.norm(h[j]-h[i])), f'trial {i}'))
    return min(risks)


def bounds(m, h, j):
    p = prob(m[j], np.linalg.norm(h[j]))
    rivals = {i: prob(m[j]-m[i], np.linalg.norm(h[j]-h[i]))
              for i in range(len(m)) if i != j}
    return p, rivals, min(p, min(rivals.values()))


def sample(m, h, seed, key, n):
    seq = np.random.SeedSequence(seed, spawn_key=key)
    rng = np.random.Generator(np.random.PCG64(seq))
    trials = m+rng.standard_normal((n, len(m))) @ h.T
    top = np.argmax(trials, axis=1)
    next_best, maximum = np.partition(trials, -2, axis=1)[:, -2:].T
    eps = 100*np.finfo(float).eps
    positive = maximum > eps*np.maximum(1., abs(maximum))
    unique = maximum-next_best > eps*np.maximum(1., np.maximum(abs(maximum), abs(next_best)))
    return np.where(positive & unique, top, -1), float(positive.mean())


def measure(m, k, observed, nearest, seed, key, n):
    h = root(k)
    draw, alarm = sample(m, h, seed, key, n)
    peaks = V.positive_peaks(observed)
    targets = peaks if nearest is None else [nearest]
    records = []
    for j in targets:
        rest = [i for i in range(len(m)) if i != j]
        p, rivals, limit = bounds(m, h, j)
        hit = int(np.count_nonzero(draw == j))
        freq = hit/n
        records.append(dict(j=j, p=p, rivals=rivals, bound=limit, hit=hit,
                            se=np.sqrt(freq*(1-freq)/n),
                            seen=V.W.peaks(observed, rest), expected=V.W.peaks(m, rest)))
    return dict(targets=records, peaks=peaks, mean_peaks=V.positive_peaks(m),
                alarm=alarm, m=m, h=h, draws=n)


def records():
    _, seed, _ = V.R.X.S.R.J.load()
    rows = V.R.X.S.pinned(L, PIN, seed)
    old = V.R.X.S.pinned(T, Q.PIN, seed)
    cfg = D.B.D.archive(D.read_results(L.PATH), L.__file__, seed)
    if cfg['transfer_parent'] != D.file_sha256(T.PATH) or cfg['endpoints'] != ['NN', 'CC']:
        raise ValueError('different parent or endpoint order')
    index = {}
    for row, ref in zip(rows, old, strict=True):
        z, = row['records']
        prev, = ref['records']
        if (any(row[k] != ref[k] for k in ('galaxy','scene','digests'))
                or any(z[k] != prev[k] for k in ('site','smooth','mean','identity'))):
            raise ValueError('changed scene')
        key = (f"{row['galaxy']}/{z['site']}", row['scene'])
        if key in index:
            raise ValueError('duplicate')
        index[key] = z
    result = []
    for r in Q.records():
        for i, scene in enumerate(Q.SCENES):
            z = index.pop((r['site'], i))
            for j, cell in enumerate(cfg['endpoints']):
                obs, center = r['maps'][scene][:, T.CELLS.index(cell)]
                law = z['laws'][cell]
                Q.check_order(np.array(law['center']), center)
                key = (406, int(r['galaxy']), int(z['site']), i, j)
                data = measure(center, np.array(law['covariance']), obs,
                               r['j'] if i else None, seed, key, cfg['draws'])
                result.append(dict(site=r['site'], near=r['near'], scene=scene, cell=cell, **data))
    if index:
        raise ValueError('unused scene')
    return result


def report(rows):
    print('# D-406 · What repeats with new noise in the hidden pixels?\n')
    print('[Protocol](../research/P6_arc_shared_repeat.md) · [Conditional laws](../../results/p6/s3_arc_shared_repeat_v1.json) · '
          '[D-404 maps](P6_arc_shared_transfer.md)\n')
    n = rows[0]['draws']
    print(f'Each endpoint uses {n} projected noise draws per scene. The exterior fits and '
          'previously selected grids stay fixed. NN and CC denote the D-404 positive residuals. '
          'These are conditional probabilities under the simulator. No detection threshold is applied.\n')
    R.table('Injected nearest trials', 'Equal weight per disk. Below half counts exact upper bounds '
            'strictly below one half. A positive score must lead uniquely. Draws do not increase '
            'the number of galaxies.',
            ['Group', 'Cell', 'Disks', 'Bound below half', 'Mean upper bound', 'Mean simulated win fraction'])
    for name, subset in Q.strata(rows):
        for c in ('NN','CC'):
            targets = [t for r in subset if r['scene']=='injected' and r['cell']==c for t in r['targets']]
            line(name, c, len(targets), R.ratio(t['bound'] < .5 for t in targets),
                 fmt(np.mean([t['bound'] for t in targets])), fmt(np.mean([t['hit']/n for t in targets])))
    R.table('Conditional full-grid check',
            'Controls target the observed positive peak, injections the nearest trial. A control '
            'without a positive peak has no chosen target. Any positive includes all trials. '
            'The bound is the minimum of positivity and all pairwise probabilities. SE is the '
            'plug-in Monte Carlo standard error. Zero hits do not imply zero probability.',
            ['Site', 'Nearby', 'Scene', 'Cell', 'Observed peak', 'Mean peak', 'Any positive',
             'Target', 'P positive', 'Upper bound', 'Wins', 'Fraction', 'SE'])
    for r in rows:
        for t in r['targets'] or [None]:
            values = ['N/A']*6 if t is None else [t['j'], fmt(t['p']), fmt(t['bound']),
                                                   t['hit'], fmt(t['hit']/n), fmt(t['se'])]
            line(r['site'], r['near'], r['scene'], r['cell'], R.ids(r['peaks']) or 'none',
                 R.ids(r['mean_peaks']) or 'none', fmt(r['alarm']), *values)
    R.table('Which condition gives the tightest bound?',
            'Additional numerical check. The closest competitor in probability can differ '
            'from the largest mean score because the gap variance changes. Log probabilities '
            'are base ten. A displayed probability of zero above can be numerical underflow. '
            'A bound is a ceiling on the target winning, not an estimate of the win rate.',
            ['Site', 'Scene', 'Cell', 'Target', 'Constraint', 'Log10 upper bound'])
    for r in rows:
        for t in r['targets']:
            logp, who = log_bound(r['m'], r['h'], t['j'])
            if not np.isclose(10.**logp, t['bound'], rtol=1e-8, atol=1e-300):
                raise ValueError('Gaussian tail mismatch')
            line(r['site'], r['scene'], r['cell'], t['j'], who, fmt(logp))
    R.table('Fixed competitors',
            'Probabilities are for the signed target minus one rival before clipping. '
            'Observed and mean indicate which map selected the rival. SD accounts for '
            'the same detector noise entering both scores. Small probabilities may underflow.',
            ['Site', 'Scene', 'Cell', 'Target', 'Rival selection', 'Rival', 'Mean gap', 'SD', 'P ahead'])
    for r in rows:
        m, h = r['m'], r['h']
        for t in r['targets']:
            j = t['j']
            for label, indices in [('observed', t['seen']), ('mean', t['expected'])]:
                for i in indices:
                    line(r['site'], r['scene'], r['cell'], j, label, i, fmt(m[j]-m[i]),
                         fmt(np.linalg.norm(h[j]-h[i])), fmt(t['rivals'][i]))


if __name__ == '__main__':
    report(records())
