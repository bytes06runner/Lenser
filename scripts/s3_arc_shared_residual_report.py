"""D-403. Compare residual light and signed trial contrasts on fixed development disks."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_shared_residual as S

V, E, D = S.V, S.E, S.D
line, fmt, count, ids = V.line, V.fmt, V.count, V.W.ids
PIN = 'd76c1bcd63fe65f28bff27ed70468f8faaebe288'


def positive(v):
    return V.compare(v, 0.) == '+'


def contrast(z, b, r, j):
    """Compare the same rivals first, then let them move."""
    if z.ndim != 1 or len(z) < 2 or not 0 <= j < len(z) or z.shape != r.shape or z.shape != b.shape:
        raise ValueError('invalid trial grid')
    S.close(z-b, r)
    rest = [i for i in range(len(z)) if i != j]
    before, after = [V.W.peaks(x, rest) for x in (z, r)]
    fixed = max(r[k] for k in before)
    for k in before:
        S.close((z[j]-z[k])-(b[j]-b[k]), r[j]-r[k])
    return (ids(before), ids(after), fmt(z[j]-max(z[rest])), fmt(r[j]-fixed),
            fmt(r[j]-max(r[rest])))


def add_terms(x, part, ref, scene):
    terms = np.asarray(part['held_terms'])
    energy = np.asarray(ref['energy'])
    if terms.shape != (2, 3, len(x['total'])) or not np.isfinite(terms).all():
        raise ValueError('invalid terms')
    smooth, signal, noise = terms.mean(axis=0)/np.sqrt(energy.mean(axis=0))
    if not scene:
        np.testing.assert_array_equal(signal, 0.)
    r = smooth+signal+noise
    S.close(r, x['total']-x['b'])
    S.close(r, E.standardize(terms.sum(axis=1), energy))
    S.close(x['b'], x['smooth']-smooth+x['noise']-noise+x['signal']-signal)
    c = part['cosine']
    if c is not None and not abs(c) <= 1+1e-12:
        raise ValueError('invalid cosine')
    x.update(r=r, g=smooth, s=signal, n=noise, cosine=c,
             order=V.concordance(x['smooth'], smooth), remain=V.positive_peaks(r))
    if V.positive_peaks(x['total']) != x['peaks']:
        raise ValueError('ambiguous profile peak')


def records():
    _, seed, _ = V.R.X.S.R.J.load()
    new = V.R.X.S.pinned(S, PIN, seed)
    prior = V.R.X.S.pinned(E, V.PIN, seed)
    cfg = D.B.D.archive(D.read_results(S.PATH), S.__file__, seed)
    if cfg['warning_parent'] != D.file_sha256(E.PATH):
        raise ValueError('changed parent')
    pairs = {}
    for row, ref in zip(new, prior, strict=True):
        p, = row['records']
        w, = ref['records']
        if (any(row[k] != ref[k] for k in ('galaxy', 'scene', 'digests')) or
                any(p[k] != w[k] for k in ('site', 'identity', 'mean'))):
            raise ValueError('different measurements')
        key = (f"{row['galaxy']}/{p['site']}", row['scene'])
        if key in pairs:
            raise ValueError('duplicate case')
        pairs[key] = (p, w)
    rows = list(V.records())
    for row in rows:
        for i, scene in enumerate(('control', 'injected')):
            p, w = pairs.pop((row['site'], i))
            for a in E.C.ARMS:
                add_terms(row[scene][a], p['arms'][a], w['arms'][a], i)
    if pairs:
        raise ValueError('unpaired cases')
    return rows


def deltas(u, v, j):
    z, b, r, g, s, n = [v[k][j]-u[k][j] for k in ('total', 'b', 'r', 'g', 's', 'n')]
    S.close(z-b, r)
    S.close(g+s+n, r)
    return z, b, r, g, s, n


def table(title, text, names):
    V.W.title(title)
    print(text+'\n')
    line(*names)
    line(*(['---']*len(names)))


def ratio(checks):
    values = list(checks)
    return count(values) if values else 'N/A'


def common_leader(left, right):
    a, b = V.positive_peaks(left), V.positive_peaks(right)
    return len(a) == 1 and a == b


def report(rows):
    print('# D-403 · Do the reconstruction errors coincide?\n')
    print('[Plan](../research/P6_arc_shared_residual.md) · [Replay](../../results/p6/s3_arc_shared_residual_v1.json) · '
          '[Measured maps](P6_arc_source_cubic.md) · [Warning](P6_arc_exterior_warning.md)\n')
    print('Previously selected development disks. Each basis compares its signed predictor '
          'with the same positive cubic refit. The measured projection is z, the disagreement '
          'is b and the refit residual is r = z − b. All use the same weights within a basis. '
          'No detector score was changed.\n')
    arms = E.C.ARMS
    table('Controls without added halos',
          'The first columns cover all disks. Pixel cosine uses only defined values. Order is '
          'signed rank concordance over smooth trial pairs. Remaining columns condition on '
          'unique positive measured peaks. The shared smooth peak column requires the original trial '
          'to lead uniquely and positively in both smooth maps after excluding direct noise.',
          ['Basis', 'Pixel cosine positive', 'Undefined', 'Order positive', 'Both smooth positive at peak',
           'Shared smooth peak', 'r positive at peak', 'Same unique positive r peak'])
    for a in arms:
        c = [row['control'][a] for row in rows]
        peaks = [(x, x['peaks'][0]) for x in c if len(x['peaks']) == 1]
        line(a, ratio(positive(x['cosine']) for x in c if x['cosine'] is not None),
             sum(x['cosine'] is None for x in c), ratio(positive(x['order']) for x in c),
             ratio(positive(x['smooth'][j]) and positive(x['g'][j]) for x, j in peaks),
             ratio(all(V.positive_peaks(x[k]) == [j] for k in ('smooth', 'g')) for x, j in peaks),
             ratio(positive(x['r'][j]) for x, j in peaks), ratio(x['remain'] == [j] for x, j in peaks))
    matched = [c for row in rows for c in [row['control']] if len(c[arms[0]]['peaks']) == 1
               and c[arms[0]]['peaks'] == c[arms[1]]['peaks']]
    print('\nAmong controls with the same unique positive measured peak in both bases, '
          'both keep that trial as the unique positive r peak on '
          +ratio(all(c[a]['peaks'] == c[a]['remain'] for a in arms) for c in matched)+' disks.\n')
    table('Light errors and direct noise at measured control peaks',
          'G and N are the signed predictor’s smooth and noise terms. g and n are the '
          'positive refit’s smooth and held noise terms. All are signed projections. '
          'G − b mixes smooth error with exterior noise. Leader indices require positive '
          'projections. Ties list all indices. A disk without a positive peak has no peak terms.',
          ['Site', 'Basis', 'Cosine', 'Order', 'z peak', 'G peak', 'g peak', 'r peak',
           'G', 'N', 'b', 'G − b', 'g', 'n'])
    for row in rows:
        for a, x in row['control'].items():
            for j in x['peaks'] or [None]:
                terms = ['N/A']*6 if j is None else list(map(fmt, (
                    x['smooth'][j], x['noise'][j], x['b'][j], x['smooth'][j]-x['b'][j],
                    x['g'][j], x['n'][j])))
                line(row['site'], a, fmt(x['cosine']), fmt(x['order']), V.show(j),
                     ids(V.positive_peaks(x['smooth'])) or 'none', ids(V.positive_peaks(x['g'])) or 'none',
                     ids(x['remain']) or 'none', *terms)
    table('Common smooth target at frozen observed predictions',
          'Additional check. Both predictions use measured exterior counts. Subtract '
          'only held noise from the control projections. External noise can still affect '
          'both predictions. Compare the full ordering and each measured peak.',
          ['Site', 'Basis', 'Order', 'z peak', 'Signed at peak', 'Refit at peak',
           'Signed leader', 'Refit leader'])
    for row in rows:
        for a, x in row['control'].items():
            left, right = x['total']-x['n'], x['g']
            S.close(left-right, x['b'])
            for j in x['peaks'] or [None]:
                line(row['site'], a, fmt(V.concordance(left, right)), V.show(j),
                     *[fmt(t[j]) if j is not None else 'N/A' for t in (left, right)],
                     *[ids(V.positive_peaks(t)) or 'none' for t in (left, right)])
    print()
    line('Basis', 'Order positive', 'Both positive at peak', 'Same original unique positive peak')
    line('---', '---', '---', '---')
    for a in arms:
        controls = [row['control'][a] for row in rows]
        peaks = [(x['total']-x['n'], x['g'], x['peaks'][0]) for x in controls if len(x['peaks']) == 1]
        line(a, ratio(positive(V.concordance(x['total']-x['n'], x['g'])) for x in controls),
             ratio(positive(t[j]) and positive(g[j]) for t, g, j in peaks),
             ratio(V.positive_peaks(t) == V.positive_peaks(g) == [j] for t, g, j in peaks))
    table('Do the predictions point to the same location?',
          'Descriptive follow-up for controls with a unique positive measured peak in each '
          'basis. Remove direct held noise, keep both observed exterior fits and let the '
          'winner move. Agreement requires a unique positive leader for each prediction. '
          'The final row compares the signed Native and Cubic predictors across bases. '
          'They use different weights.',
          ['Comparison', 'Same leader', 'Same leader away from both measured peaks'])
    for name, a, other in [('Native vs refit', arms[0], None), ('Cubic vs refit', arms[1], None),
                           ('Native vs Cubic', arms[0], arms[1])]:
        agree, moved = [], []
        for row in rows:
            x = row['control'][a]
            y = row['control'][other or a]
            if len(x['peaks']) != 1 or len(y['peaks']) != 1:
                continue
            left, right = x['total']-x['n'], y['total']-y['n'] if other else y['g']
            same = common_leader(left, right)
            agree.append(same)
            moved.append(same and V.positive_peaks(left) not in (x['peaks'], y['peaks']))
        line(name, ratio(agree), ratio(moved))
    table('Target versus competitor',
          'Target is the measured positive control peak or the nearest injected trial. '
          'Fixed r gap uses the strongest r among the original top non-target rivals. '
          'Free r gap allows any rival. A positive gap alone does not require a positive target.',
          ['Site', 'Basis', 'Scene', 'Target', 'z rival', 'r rival', 'z gap', 'Fixed r gap', 'Free r gap',
           'z at target', 'r at target'])
    for row in rows:
        for scene in ('control', 'injected'):
            for a, x in row[scene].items():
                js = x['peaks'] if scene == 'control' else [row['j']]
                if not js:
                    line(row['site'], a, scene, 'none', *(['N/A']*7))
                for j in js:
                    line(row['site'], a, scene, j, *contrast(x['total'], x['b'], x['r'], j),
                         fmt(x['total'][j]), fmt(x['r'][j]))
    table('Paired change at the nearest injected trial',
          'Injection minus matched control. The direct held signal is s. '
          'Changes include refitting and reweighting. Nearby is the inherited disk classification.',
          ['Site', 'Nearby', 'Basis', 'Trial', 'Δz', 'Δb', 'Δr', 'Δg', 'Δs', 'Δn'])
    for row in rows:
        for a in arms:
            delta = deltas(row['control'][a], row['injected'][a], row['j'])
            line(row['site'], row['near'], a, row['j'], *map(fmt, delta))
    table('Signal safeguards',
          'The nearest trial must lead uniquely and positively to count as a win. '
          'These are component checks on reused simulations, not independent detection rates.',
          ['Basis', 'Disks', 'Positive Δz', 'Positive Δr', 'Δr below Δz', 'Nearest wins z', 'Nearest wins r'])
    for a in arms:
        for near in (False, True):
            data = [(row['control'][a], row['injected'][a], row['j']) for row in rows if not near or row['near']]
            diff = [deltas(*item) for item in data]
            line(a, 'Nearby' if near else 'All',
                 *[ratio(positive(d[k]) for d in diff) for k in (0, 2, 1)],
                 *[ratio(x[key] == [j] for _, x, j in data) for key in ('peaks','remain')])


if __name__ == '__main__':
    report(records())
