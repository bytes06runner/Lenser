"""D-374. Exact strength certificates from the existing D-373 development replay."""
from fractions import Fraction as Q
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_interference as I

D = I.D


def bounds(rows):
    """Tight lower, upper and constant obstruction for a*t > b (or >= b)."""
    low = high = flat = None
    for a, b, strict, key in rows:
        if not a:
            if b > 0 or (strict and not b):
                if flat is None or b > flat[0]:
                    flat = (b, strict, key)
            continue
        edge = (b/a, strict, key)
        if a > 0 and (low is None or edge[:2] > low[:2]):
            low = edge
        if a < 0 and (high is None or (-edge[0], strict) > (-high[0], high[1])):
            high = edge
    return low, high, flat


RAY = [(Q(1), Q(0), False, 'zero')]
UNIT = RAY + [(Q(-1), Q(-1), False, 'full')]
POSITIVE = [(Q(1), Q(0), True, 'zero')]


def feasible(rows, domain=()):
    lo, hi, flat = bounds([*rows, *domain])
    if flat:
        return False
    if not lo or not hi:
        return True
    return lo[0] < hi[0] or (lo[0] == hi[0] and not (lo[1] or hi[1]))


def constraints(scores, pattern, label, j=None):
    v, y = list(map(Q, scores)), list(map(Q, pattern))
    if len(v) != len(y) or len(v) < 2 or y[0] != 0:
        raise ValueError('invalid grid or pattern')
    if j is None:
        peak = max(v)
        return [(w, x-peak, False, (label, k)) for k, (x, w) in enumerate(zip(v, y))]
    if not 0 <= j < len(y):
        raise ValueError('invalid nearest trial')
    return [(y[k]-y[j], v[k]-v[j], True, (label, k)) for k in range(len(y)) if k != j]


def contrasts(m, j, k):
    smooth, signal, noise = np.asarray(m['terms'])
    cost = -.5*np.asarray(m['energy'])
    parts = [float(v[j]-v[k]) for v in (smooth, signal, noise, cost)]
    gap = m['scores'][j]-m['scores'][k]
    I.B.F.close(sum(parts), gap)
    return [*parts, gap]


def read():
    plan, seed, rows = I.inputs()
    doc = D.read_results(I.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc, I.__file__, seed) != plan:
        raise ValueError('invalid interference archive')
    D.B.D.check(rows, doc['results']['rows'])
    maps, patterns = {}, {}
    for rec in D.read_results(I.E.E.PATH)['results']['rows']:
        z, = rec['records']
        key = rec['galaxy'], z['site'], 'AB'[rec['stream']], rec['scene']
        if key in maps:
            raise ValueError('duplicate map')
        maps[key] = (rec['digest'], z['maps'][I.MAP])
    for rec in D.read_results(I.B.PATH)['results']['rows']:
        for bank in rec['banks']:
            key = rec['galaxy'], rec['site'], bank['bank']
            if key in patterns:
                raise ValueError('duplicate pattern')
            patterns[key] = [0., *bank['other']]
    pairs = []
    for r in rows:
        key = r['galaxy'], r['site'], r['stream']
        dc, c = maps.pop((*key, 0))
        di, inj = maps.pop((*key, 1))
        if dc != r['control'] or di != r['injected']:
            raise ValueError('mismatched exposure')
        pairs.append((key, c, inj, patterns.pop(key), r['nearest'] if r['near'] else None))
    if maps or patterns or I.hashes() != plan['inputs']:
        raise ValueError('incomplete join or changed input')
    return pairs


def edge(v, symbol):
    if v is None:
        return '—'
    value, strict, (label, k) = v
    return f'{symbol}{"" if strict else "="}{float(value):.7g} ({label}/{k})'


def verdict(rows, domain):
    return 'yes' if feasible(rows, domain) else 'no'


def report(pairs):
    all_ranks, controls, near, limits, rivals = [], [], [], [], []
    for (g, site, stream), c, inj, y, j in pairs:
        label = f'{g}/{site}/{stream}'
        safe = constraints(c['scores'], y, label)
        controls.extend(safe)
        limits.append((label, edge(bounds(safe)[1], '<'), verdict(safe, POSITIVE),
                       verdict(safe, [(Q(1), Q(1), False, 'full')]+UNIT)))
        if j is None:
            continue
        rank = constraints(inj['scores'], y, label, j)
        all_ranks.extend(rank)
        near.append((label, j, *(verdict(rr, domain) for rr, domain in (
            (rank, ()), (rank, UNIT), (rank+safe, UNIT), (rank, RAY), (rank+safe, RAY)))))
        for side, limit in zip(('lower', 'upper', 'parallel'), bounds(rank), strict=True):
            if limit is None:
                continue
            k = limit[2][1]
            value = 'blocked' if side == 'parallel' else f'{float(limit[0]):.7g}'
            rivals.append((label, k, side, value, *(f'{v:.7g}' for v in contrasts(inj, j, k))))
    if not near:
        raise ValueError('no nearby pairs')
    galaxies = {key[0] for key, _, _, _, j in pairs if j is not None}
    print('# D-374 · Can changing the strength rescue the nearest location?\n')
    print('[Protocol](../research/P6_arc_signed_bound.md) · [Paired replay](P6_arc_interference.md) · '
          '[Control patterns](P6_arc_bias_transfer.md)\n')
    print(f'{len(pairs)} controls, {len(near)} nearby pairs on '
          f'{len(galaxies)} nearby development galaxies. '
          'Each row can use its own strength. Signed allows reversal. Unit runs from zero to full. '
          'Ray allows any nonnegative strength. Safe adds the paired no-halo peak constraint.\n')
    print('Galaxy/site/stream | Nearest | Signed | Unit | Unit safe | Ray | Ray safe')
    print('---|---:|---|---|---|---|---')
    for row in near:
        print(*row, sep=' | ')
    print('Total', '—', *(f'{col.count("yes")}/{len(col)}' for col in list(zip(*near))[2:]), sep=' | ')
    print('\nShared strength | Unit | Ray | Positive')
    print('---|---|---|---')
    for name, rows in [('Rankings', all_ranks), ('Controls', controls), ('Both', all_ranks+controls)]:
        print(name, *(verdict(rows, domain) for domain in (UNIT, RAY, POSITIVE)), sep=' | ')
    print('\n## Rival certificates\n')
    print('The strength must exceed every lower bound and stay below every upper bound. '
          'A parallel obstruction rules out all strengths. One witness per bound. '
          'Use the verdicts for exact stored-score comparisons. Displayed bounds are rounded. '
          'Contributions are nearest minus rival at zero strength on the injected map.\n')
    print('Galaxy/site/stream | Rival | Bound | Strength | Smooth | Direct | Noise | Cost | Gap')
    print('---|---:|---|---:|---:|---:|---:|---:|---:')
    for row in rivals:
        print(*row, sep=' | ')
    print('\n## Control limits\n')
    print('All controls accept zero. The last index identifies a limiting trial. A dash means no upper bound.\n')
    print('Galaxy/site/stream | Upper bound (map/trial) | Allows positive | Allows full')
    print('---|---|---|---')
    for row in limits:
        print(*row, sep=' | ')
    print('Total', '—', *(f'{col.count("yes")}/{len(col)}' for col in list(zip(*limits))[2:]), sep=' | ')


if __name__ == '__main__':
    report(read())
