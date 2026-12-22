"""D-408. Fixed repeat averages and truth-assisted, disk-wide margin bounds."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_exterior_repeat_report as P

line, table, fmt, ratio = P.line, P.R.table, P.fmt, P.ratio
MATCH = ('AA', 'BB')
CROSS = ('AB', 'BA')
FIXED = {'AA': MATCH[:1], 'BB': MATCH[1:], 'matched': MATCH,
         'crossed': CROSS, 'all': MATCH+CROSS}
ENDPOINTS = {'NN': ('NN',), 'CC': ('CC',), 'both': P.ENDS}
KINDS = ('full', 'direct', 'paired')


def gaps(x, j):
    x = np.asarray(x, float)
    if (x.ndim != 2 or not x.shape[0] or x.shape[1] < 2 or
            not np.isfinite(x).all() or not 0 <= j < x.shape[1]):
        raise ValueError('bad grid')
    # The target column stands in for zero. All other trial indices stay intact.
    g = x[:, [j]] - x
    g[:, j] = x[:, j]
    return g


def maximize(g):
    """Nonnegative row player weights with a free, possibly negative floor."""
    m, n = g.shape
    result = linprog(np.r_[np.zeros(m), -1.],
                     A_ub=np.column_stack((-g.T, np.ones(n))), b_ub=np.zeros(n),
                     A_eq=np.r_[np.ones(m), 0.][None], b_eq=[1.],
                     bounds=[(0., None)]*m + [(None, None)], method='highs-ds',
                     options={'primal_feasibility_tolerance': 1e-10,
                              'dual_feasibility_tolerance': 1e-10})
    if not result.success:
        raise ValueError(result.message)
    w = result.x[:-1]
    if not np.isfinite(w).all() or min(w) < -1e-8 or abs(w.sum()-1.) > 1e-8:
        raise ValueError('infeasible simplex')
    w = np.maximum(w, 0.)
    return w / w.sum()


def bound(x, j):
    g = gaps(x, j)
    scale = max(1., abs(g).max())
    w = maximize(g/scale)
    p = maximize(-g.T/scale)
    lo, hi = min(w @ g), max(g @ p)
    tol = 1e-8*scale
    if not (np.isfinite([lo, hi]).all() and abs(hi-lo) <= tol):
        raise ValueError('uncertified margin')
    if lo+tol < g.min(axis=1).max() or hi-tol > g.max(axis=0).min():
        raise ValueError('single-strategy bound failed')
    if len(g) == 2:
        # An affine lower envelope peaks at an endpoint or an intersection.
        i, k = np.triu_indices(g.shape[1], 1)
        slope = g[1]-g[0]
        d = slope[i]-slope[k]
        t = np.divide(g[0,k]-g[0,i], d, out=np.full_like(d, -1.), where=d!=0)
        points = np.r_[0., t[(t>=0) & (t<=1)], 1.]
        best = (g[0]+points[:, None]*slope).min(axis=1).max()
        if abs(best-lo) > tol:
            raise ValueError('envelope mismatch')
    verdict = 'possible' if lo > tol else 'blocked' if hi < -tol else 'boundary'
    return lo, hi, verdict, w, p


def terms(row, end, cell):
    u, v = [row['refits'][s][end][cell] for s in ('control', 'injected')]
    return {'control': u.sum(axis=0), 'full': v.sum(axis=0),
            'direct': v[1], 'paired': (v-u).sum(axis=0)}


def fixed(row, ends, cells):
    xs = [terms(row, end, cell) for end in ends for cell in cells]
    out = {k: np.mean([x[k] for x in xs], axis=0) for k in xs[0]}
    P.S.close(out['full']-out['control'], out['paired'])
    return out


def candidates(row, kind):
    base = {end+'.'+cell: terms(row, end, cell)[kind]
            for end in P.ENDS for cell in MATCH+CROSS}
    sym = {end+'.'+name: fixed(row, [end], FIXED[name])[kind]
           for end in P.ENDS for name in ('matched', 'crossed')}
    return {'symmetric matched': {k: v for k,v in sym.items() if k.endswith('.matched')},
            'matched': {k: v for k,v in base.items() if k.split('.')[1] in MATCH},
            'symmetric all': sym, 'all': base}


def bounds(row, kind):
    out = {name: (list(maps), bound(list(maps.values()), row['j']))
           for name, maps in candidates(row, kind).items()}
    for child in ('matched', 'symmetric all'):
        for sub, sup in [('symmetric matched', child), (child, 'all')]:
            low, high = out[sub][1][0], out[sup][1][1]
            if low > high + 1e-8*max(1., abs(low), abs(high)):
                raise ValueError('nested feasible sets inconsistent')
    if kind == 'direct':
        for prefix in ('', 'symmetric '):
            P.S.close(np.array(out[prefix+'matched'][1][:2]),
                      np.array(out[prefix+'all'][1][:2]))
    return out


def binding(x, j, w):
    g = gaps(x, j)
    v = w @ g
    indices = np.flatnonzero(v <= v.min()+1e-8*max(1., abs(g).max()))
    return ', '.join('zero' if i == j else str(i) for i in indices)


def sparse(labels, weights):
    return ', '.join(f'{label}={v:.17g}' for label,v in zip(labels,weights,strict=True) if v)


def report(rows):
    print('# D-408 · Are the missed positions recoverable by averaging?\n')
    print('[Plan](../research/P6_arc_refit_blend.md) · [Input grid](P6_arc_exterior_repeat.csv)\n')
    print('Reused simulations with clean hidden light and fresh exterior fits. NN and CC '
          'are the native and cubic endpoints. A and B denote exposure pairs. '
          'Disks on one galaxy share light and noise. These are dependent comparisons. A positive no-halo peak has no calibrated significance.\n')
    fixed_rows, oracle = {}, {}
    for row in rows:
        site = row['site']
        for method, ends in ENDPOINTS.items():
            for label, cells in FIXED.items():
                fixed_rows[site, method, label] = fixed(row, ends, cells)
        for kind in KINDS:
            oracle[site, kind] = bounds(row, kind)
    table('Fixed comparisons', 'Average signed maps over the specified cells and endpoints. '
          'Matched uses AA and BB, crossed uses AB and BA. Wins require positive unique '
          'leadership. The paired lift compares each injection with its control at the nearest '
          'trial. Direct and paired wins use simulation truth.',
          ['Group','End','Maps','Disks','Positive controls','Positive targets','Paired lift',
           'Full wins','Direct wins','Paired wins'])
    for group, subset in P.Q.strata(rows):
        for method in ENDPOINTS:
            for label in FIXED:
                data = [(r['j'], fixed_rows[r['site'], method, label]) for r in subset]
                line(group, method, label, len(data),
                     ratio(bool(P.V.positive_peaks(d['control'])) for j,d in data),
                     ratio(P.R.positive(d['full'][j]) for j,d in data),
                     ratio(P.R.positive(d['paired'][j]) for j,d in data),
                     *(ratio(P.winner(d[k], j) for j,d in data) for k in KINDS))
    table('Truth-assisted limits', 'Possible means some disk-specific mixture could win. '
          'Blocked means the upper bound is strictly negative beyond tolerance. '
          'Full uses the injected map, direct keeps only held signal and paired subtracts '
          'the matched control. Symmetric rows impose equal weights under A/B exchange.',
          ['Group','Input','Family','Possible','Blocked','Boundary'])
    for group, subset in P.Q.strata(rows):
        for kind in KINDS:
            for family in oracle[subset[0]['site'], kind]:
                verdicts = [oracle[r['site'], kind][family][1][2] for r in subset]
                line(group, kind, family, *(ratio(v==key for v in verdicts)
                     for key in ('possible', 'blocked', 'boundary')))
    table('Site checks', 'Each site uses galaxy/disk. A missing leader means no positive peak. '
          'Margins include zero as a competitor. Maxima are signed before clipping.',
          ['Site','Nearby','Trial','End','Maps','Control max','Full leader','Full target',
           'Full margin','Direct margin','Paired margin','Paired lift'])
    for r in rows:
        site, j = r['site'], r['j']
        for method in ENDPOINTS:
            for label in FIXED:
                d = fixed_rows[site, method, label]
                line(site, r['near'], j, method, label, fmt(max(d['control'])), P.code(d['full']),
                     fmt(d['full'][j]), *(fmt(gaps([d[k]], j).min()) for k in KINDS),
                     fmt(d['paired'][j]))
    table('Margin certificates', 'For each disk compute the worst gap under the listed map '
          'weights and the best gap against the listed distribution over rivals. '
          'Zero enforces positivity. Binding lists every rival attaining the minimum within scaled tolerance. Omitted entries have zero weight. These weights use '
          'the answer and cannot serve as a detector.',
          ['Site','Trial','Input','Family','Lower','Upper','Verdict','Map weights','Rival weights','Binding'])
    for r in rows:
        site, j = r['site'], r['j']
        for kind in KINDS:
            for name, (keys, (lo, hi, verdict, w, p)) in oracle[site, kind].items():
                rivals = ['zero' if i==j else str(i) for i in range(len(p))]
                line(site, j, kind, name, f'{lo:.14g}', f'{hi:.14g}', verdict,
                     sparse(keys, w), sparse(rivals, p),
                     binding(list(candidates(r, kind)[name].values()), j, w))


if __name__ == '__main__':
    report(P.records())
