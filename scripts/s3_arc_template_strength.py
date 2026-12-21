"""D-376. Compare halo pattern scale and direction on archived D-361 maps."""
from contextlib import redirect_stdout
from fractions import Fraction as Q
from io import StringIO
from math import sqrt
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_wide_rerank as W

I, S = W.I, W.S
line, fmt, ids, count = W.line, W.fmt, W.ids, W.count
BASE = ROOT/'docs/generated/P6_arc_wide_rerank.md'
MODES = ('observed', 'isolated')


def linear(m, mode):
    """Preserve the exact projections rather than rounding score plus cost."""
    if mode not in MODES:
        raise ValueError('unknown mode')
    terms = m['terms'] if mode == 'observed' else [m['terms'][1]]
    return [(sum(map(Q, t)), Q(e)) for t, e in
            zip(zip(*terms, strict=True), m['energy'], strict=True)]


def profile(q, e):
    if e < 0 or (not e and q):
        raise ValueError('invalid template')
    if not e:
        return None, Q(0)
    a = max(q, Q(0))/e
    peak = a*q/2
    if peak < q-e/2 or peak < 0:
        raise ValueError('profile bound')
    return a, peak


def constraints(trials, j, label):
    q, e = trials[j]
    rivals = [(f-e, 2*(p-q), True, (label, k)) for k, (p, f) in enumerate(trials) if k != j]
    return rivals, (-e, -2*q, True, (label, 'null'))


def interval(rows):
    lo, hi, flat = S.bounds(rows+S.POSITIVE)
    if flat or (hi and lo[0] >= hi[0]):
        return 'empty'
    return f'({float(lo[0]):.8g}, {float(hi[0]):.8g})' if hi else f'({float(lo[0]):.8g}, inf)'


def alignment(q, e, power):
    d = Q(power)
    if d < 0 or e < 0 or (not d and q):
        raise ValueError('invalid response power')
    a, best = profile(q, e)
    if not d or not e:
        return None, None, None if a is None else float(a)
    if q*q > d*e*(1+Q('1e-10')):
        raise ValueError('Cauchy bound')
    ratio = sqrt(float(e/d))
    cosine = float(q/d)/ratio
    I.B.F.close(float(best/d), max(cosine, 0.)**2/2)
    I.B.F.close(float((d+e-2*q)/d), 1 + ratio**2 - 2*ratio*cosine)
    return cosine, ratio, float(a)


def curve(m, mode, control=False):
    fixed = W.scores(m, control)[0 if mode == 'observed' else -1]
    trials = linear(m, mode)
    a, scores = zip(*(profile(q, e) for q, e in trials), strict=True)
    fit = np.array(scores, dtype=float)
    replay = np.array([float(q-e/2) for q, e in trials])
    I.B.F.close(replay, fixed)
    if (not np.isfinite(fit).all() or W.peaks(replay, range(len(fit))) != W.peaks(fixed, range(len(fit)))):
        raise ValueError('invalid fit or changed winner')
    norms = [sqrt(float(e)) for _, e in trials if e]
    strengths = [float(v) for v in a if v is not None]
    return dict(fixed=fixed, replay=replay, fit=fit, trials=trials, norm=min(norms, default=None),
                largest=max(strengths, default=None), zero=len(trials)-len(norms))


def analyze(r, c, inj, power, tol, baseline):
    j, d = r['nearest'], np.asarray(r['distances'])
    out = dict(label=baseline['label'], j=j, near=r['near'], power=power)
    for mode, arm in zip(MODES, (0, -1), strict=True):
        x, z = curve(inj, mode), curve(c, mode, True)
        unit = W.measure(x['fixed'], d, j, tol)
        replay = W.measure(x['replay'], d, j, tol)
        if any(unit[k] != replay[k] for k in ('winners', 'rank', 'rivals', 'distance')):
            raise ValueError('changed reconstructed rank or rival')
        fit = W.measure(x['fit'], d, j, tol)
        for k, v in unit.items():
            if v != baseline['rows'][arm][k]:
                raise ValueError('D-375 baseline mismatch')
        rivals, null = constraints(x['trials'], j, out['label'])
        out[mode] = dict(x=x, z=z, unit=unit, fit=fit, rivals=rivals, joint=rivals+[null],
                         increase=I.compare(z['fit'].max(), z['fixed'].max()) == '+')
    v = out['isolated']
    geometry = [alignment(q, e, power) for q, e in v['x']['trials']]
    indices = sorted(set([j]+v['unit']['rivals']+v['fit']['rivals']))
    out['geometry'] = {k: geometry[k] for k in indices}
    cos = geometry[j][0]
    out['shape'] = (cos is not None and j not in v['fit']['winners']
                    and I.compare(v['fit']['margin'], 0.) == '-'
                    and any(geometry[k][0] is not None and
                            I.compare(geometry[k][0], max(cos, 0.)) == '+' for k in v['fit']['rivals']))
    return out


def scene_key(row, site):
    if any(type(row[k]) is not int or row[k] not in (0, 1) for k in ('stream', 'scene')):
        raise ValueError('invalid stream or scene')
    return row['galaxy'], site, 'AB'[row['stream']], row['scene']


def read():
    paths = [*I.PARENTS, I.PATH, BASE]
    before = [I.D.file_sha256(p) for p in paths]
    pairs = S.read()
    prior = I.D.read_results(I.PATH)
    tol = prior['provenance']['config']['tolerance']
    joined = list(W.join(pairs, prior['results']['rows']))
    baseline = [W.analyze(*entry, tol) for entry in joined]
    buf = StringIO()
    with redirect_stdout(buf):
        W.report(baseline, tol)
    if buf.getvalue() != BASE.read_text():
        raise ValueError('D-375 report differs')
    powers = {}
    for row in I.D.read_results(I.E.E.PATH)['results']['rows']:
        rec, = row['records']
        k = scene_key(row, rec['site'])
        if k in powers:
            raise ValueError('duplicate power')
        powers[k] = row['digest'], rec['wide']
    out = []
    for (r, c, inj, _), old in zip(joined, baseline, strict=True):
        dc, null = powers.pop((*W.key(r), 0))
        di, power = powers.pop((*W.key(r), 1))
        if (dc != r['control'] or di != r['injected'] or null != 0 or
                not np.isfinite(power) or power < 0):
            raise ValueError('invalid power or identity')
        out.append(analyze(r, c, inj, power, tol, old))
    if powers or not any(v['near'] for v in out) or before != [I.D.file_sha256(p) for p in paths]:
        raise ValueError('incomplete or changed inputs')
    return out, tol


def wins(r, mode, name, positive=False):
    v = r[mode][name]
    return v['winners'] == [r['j']] and (not positive or I.compare(v['peak'], 0.) == '+')


def witness(edge):
    if edge is None:
        return '—'
    value, _, key = edge
    return f'{float(value):.8g} ({key[1]})'


def report(rows, tol):
    near = [r for r in rows if r['near']]
    print('# D-376 · Halo template strength and alignment\n')
    print('[Plan](../research/P6_arc_template_strength.md) · [D-375 replay](P6_arc_wide_rerank.md) · '
          '[D-361 inputs](../../results/p6/s3_arc_eligible_v1.json)\n')
    print(f'{len(rows)} paired development maps, {len(near)} nearby comparisons on '
          f'{len({r["label"].split("/")[0] for r in near})} reused galaxies. Radius {tol:g} arcsec. '
          'Nearest means a unique grid winner. Positive means above the zero score of the null. '
          'Inside uses location alone. No alarm threshold or blind detections.\n')
    line('Map', 'Rule', 'Nearest', 'Nearest positive', 'Inside', 'Peak ties null')
    print('---|---|---:|---:|---:|---:')
    for mode in MODES:
        for name in ('unit', 'fit'):
            line(mode, name, count([wins(r, mode, name) for r in near]),
                 count([wins(r, mode, name, True) for r in near]),
                 count([r[mode][name]['inside'] for r in near]),
                 count([I.compare(r[mode][name]['peak'], 0.) == 'tie' for r in near]))
    print('\nUnit uses the fixed template. Fit gives every location its own best nonnegative amplitude. '
          'Isolated removes the direct noise and smooth terms at the original fit.\n')
    line('Map', 'Possible per map', 'Also above null', 'Shared across nearby', 'Shared above null',
         'Higher control peak, all sites')
    print('---|---:|---:|---|---|---:')
    for mode in MODES:
        sets = [[r[mode][k] for r in near] for k in ('rivals', 'joint')]
        line(mode, *(count([S.feasible(v, S.POSITIVE) for v in group]) for group in sets),
             *(interval(sum(group, [])) for group in sets), count([r[mode]['increase'] for r in rows]))
    print(f"\nStrict positive alignment advantage for a rival after isolated fitting "
          f"in {count([r['shape'] for r in near])} nearby cases. "
          "Observed and isolated maps share the same noise-dependent fitted operator.\n")
    print('## Location and common amplitude\n')
    print('One amplitude for all locations within each map. Open intervals use exact bounds '
          'with rounded display. Neither feasibility nor profiling selects a detector.\n')
    line('Galaxy/site/stream', 'Nearby', 'Map', 'Nearest', 'Unit winner', 'Unit peak', 'Fit winner',
         'Fit peak', 'Fit distance', 'Fit nearest margin', 'Interval', 'Also above null')
    print('---|---|---|---:|---|---:|---|---:|---:|---:|---|---')
    for r in rows:
        for mode in MODES:
            m = r[mode]
            u, f = m['unit'], m['fit']
            line(r['label'], r['near'], mode, r['j'], ids(u['winners']), fmt(u['peak']),
                 ids(f['winners']), fmt(f['peak']), fmt(f['distance']), fmt(f['margin']),
                 interval(m['rivals']), interval(m['joint']))
    W.title('Rival constraints and null comparisons')
    print('The nearest must exceed the lower bound and stay below the upper. '
          'Parentheses give a limiting rival. Parallel obstruction forbids all strengths. '
          'Positive strength and null constraints are added separately in the intervals above. '
          'Signs compare the winning score to the zero null. Alignment applies to isolated signals only.\n')
    line('Galaxy/site/stream', 'Map', 'Lower', 'Upper', 'Parallel obstruction',
         'Unit vs null', 'Fit vs null', 'Better aligned rival')
    print('---|---|---|---|---|---|---|---')
    for r in rows:
        for mode in MODES:
            m = r[mode]
            lo, hi, flat = S.bounds(m['rivals'])
            line(r['label'], mode, witness(lo), witness(hi), '—' if flat is None else flat[2][1],
                 I.compare(m['unit']['peak'], 0.), I.compare(m['fit']['peak'], 0.),
                 r['shape'] if mode == 'isolated' else 'N/A')
    W.title('Isolated signal geometry')
    print('Nearest and best rivals against the nearest. Ratio is template norm divided by '
          'injected signal norm. Cosine uses the whitened projected space. Undefined entries are N/A.\n')
    line('Galaxy/site/stream', 'Role', 'Index', 'Power', 'Cosine', 'Ratio', 'Best strength',
         'Linear', 'Cost', 'Unit score', 'Fit score')
    print('---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for r in rows:
        m = r['isolated']
        for k, stats in r['geometry'].items():
            roles = ['nearest'] if k == r['j'] else [a+' rival' for a in ('unit','fit') if k in m[a]['rivals']]
            x = m['x']
            q, e = x['trials'][k]
            line(r['label'], ', '.join(roles), k, fmt(r['power']), *map(fmt, stats),
                 fmt(float(q)), fmt(float(-e/2)), fmt(x['fixed'][k]), fmt(x['fit'][k]))
    W.title('Controls and scale checks')
    print('Peaks are raw maxima. On isolated controls fitting zero ties every location with the null. '
          'Minima are over positive norms and maxima over defined multipliers across all trials. '
          'These multipliers have no direct halo mass interpretation.\n')
    line('Galaxy/site/stream', 'Map', 'Control unit', 'Control fit', 'Higher', 'Fit vs null', 'Control min norm',
         'Control max strength', 'Control zeros', 'Injected min norm', 'Injected max strength', 'Injected zeros')
    print('---|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:')
    for r in rows:
        for mode in MODES:
            m = r[mode]
            z = m['z']
            line(r['label'], mode, fmt(z['fixed'].max()), fmt(z['fit'].max()), m['increase'], I.compare(z['fit'].max(), 0.),
                 *(v for x in (z, m['x']) for v in (fmt(x['norm']), fmt(x['largest']), x['zero'])))


if __name__ == '__main__':
    report(*read())
