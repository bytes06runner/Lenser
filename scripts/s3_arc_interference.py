"""D-373. Test signal interference in archived ordered trial coordinates."""
import argparse
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_bias_transfer as B, s3_arc_eligible_report as E
from lenser import provenance
from lenser.results_io import write_results

D = B.D
PATH = ROOT/'results/p6/s3_arc_interference_v1.json'
PARENTS = (B.PATH, E.E.PATH)
ARMS = ('original', 'subtract', 'project', 'centered')
MAP = 'wide_cubic'
compare = B.R.compare


def hashes():
    return {p.name: D.file_sha256(p) for p in PARENTS}


def metric(v, arm):
    if arm not in ARMS[2:]:
        raise ValueError('unknown projection')
    return v - (v[0] if arm == 'project' else v.mean())


def project(v, y, arm):
    """Return projected map, central score unchanged, and signed overlap."""
    if (v.ndim != 1 or v.shape != y.shape or not np.isfinite([v, y]).all()
            or not v.size or y[0] != 0):
        raise ValueError('invalid vectors')
    a, b = metric(v, arm), metric(y, arm)
    aa, bb, ab = a@a, b@b, a@b
    if bb <= 0:
        raise ValueError('no nuisance direction')
    slope = ab/bb
    out = v - slope*y
    c = metric(out, arm)
    B.F.close((c@b)/max(1., np.sqrt(aa*bb)), 0.)
    B.F.close(c@c, aa - ab*slope)
    return out, dict(slope=float(slope), cosine=float(ab/np.sqrt(aa*bb)) if aa else None,
                     removed=float(ab**2/(aa*bb)) if aa else None)


def rank(v, j, d):
    if len(v) < 2 or v.shape != d.shape or not np.isfinite([v, d]).all():
        raise ValueError('invalid map')
    peaks = [i for i, x in enumerate(v) if compare(x, v.max()) == 'tie']
    return dict(value=float(v[j]), peak=float(v.max()), winners=peaks,
                distance=float(d[peaks[0]]) if len(peaks) == 1 else None,
                rank=1+sum(compare(x, v[j]) == '+' for x in v),
                margin=float(v[j]-np.delete(v, j).max()))


def replay(c, i, s, y, d, tol):
    j = int(d.argmin())
    if sum(compare(x, d[j]) == 'tie' for x in d) != 1:
        raise ValueError('ambiguous nearest')
    p = i-c
    arms = {}
    for arm in ARMS:
        info = {}
        if arm == 'original':
            maps = c, i, s, p
        elif arm == 'subtract':
            maps = c-y, i-y, s, p
        else:
            computed = [project(v, y, arm) for v in (c, i, s, p)]
            maps = [q[0] for q in computed]
            info = dict(zip(('control', 'injected', 'direct', 'paired'),
                            [q[1] for q in computed], strict=True))
        B.F.close(maps[1]-maps[0], maps[3])
        arms[arm] = dict(control=rank(maps[0], j, d), injected=rank(maps[1], j, d),
                         direct=rank(maps[2], j, d), paired=rank(maps[3], j, d),
                         overlap=info)
    return dict(nearest=j, near=bool(d[0] <= tol), distances=d.tolist(), arms=arms)


def analyze(pair, bank, tol, grid_digest):
    (control, grid, pos), (injected, g, xy) = pair[0], pair[1]
    np.testing.assert_array_equal(grid, g)
    np.testing.assert_array_equal(pos, xy)
    if (grid_digest != B.T.M.digest(grid) or
            any(control[k] != injected[k] for k in ('target_pixels', 'wide_pixels'))):
        raise ValueError('different trial geometry')
    a, b = control['maps'][MAP], injected['maps'][MAP]
    c, i = np.asarray(a['scores']), np.asarray(b['scores'])
    x, empty, n = np.asarray(a['terms'])
    h, s, m = np.asarray(b['terms'])
    B.F.close(empty, 0.)
    B.F.close(x[1:]-x[0], bank['native'])
    parts = dict(smooth=h-x, direct=s, noise=m-n, cost=.5*np.subtract(a['energy'], b['energy']))
    B.F.close(sum(parts.values()), i-c)
    y = np.r_[0., bank['other']]
    result = replay(c, i, s, y, np.linalg.norm(grid-pos, axis=1), tol)
    result['changes'] = {k: v.tolist() for k, v in parts.items()}
    result['same_bank'] = {arm: project(s, h-h[0], arm)[1] for arm in ARMS[2:]}
    return result


def inputs():
    before = hashes()
    B.read()
    base = D.read_results(B.PATH)
    prior = D.read_results(B.T.M.PATH)['provenance']
    eligible = D.read_results(E.E.PATH)
    seed = base['provenance']['seed']
    if (prior['config']['eligible_sha256'] != before[E.E.PATH.name]
            or eligible['provenance']['seed'] != seed):
        raise ValueError('changed map parent')
    pairs, tol = E.read()
    ids = {}
    for row in eligible['results']['rows']:
        rec, = row['records']
        key = row['galaxy'], row['stream'], rec['site'], row['scene']
        if key in ids:
            raise ValueError('duplicate exposure')
        ids[key] = row['digest']
    out = []
    for row in base['results']['rows']:
        for stream, bank in enumerate(row['banks']):
            key = row['galaxy'], stream, row['site']
            control, injected = [ids.pop((*key, scene)) for scene in (0, 1)]
            if control != row['digests'][stream] or bank['bank'] != 'AB'[stream]:
                raise ValueError('unmatched bank')
            v = analyze(pairs.pop(key), bank, tol, row['grid'])
            out.append(dict(galaxy=key[0], site=key[2], stream=bank['bank'],
                            grid=row['grid'], control=control, injected=injected, **v))
    if ids or pairs or not any(q['near'] for q in out) or before != hashes():
        raise ValueError('invalid roster or inputs changed')
    return dict(inputs=before, arms=list(ARMS), score_map=MAP, tolerance=tol), seed, out


def run(report):
    if not report and PATH.exists():
        raise FileExistsError(PATH)
    stamp = provenance.code_fingerprint(ROOT)
    plan, seed, rows = inputs()
    if report:
        doc = D.read_results(PATH)
        if not doc['results']['complete'] or D.B.D.archive(doc, __file__, seed) != plan:
            raise ValueError('invalid archive')
        D.B.D.check(rows, doc['results']['rows'])
        display(doc['results']['rows'], plan['tolerance'])
        return
    p = provenance.collect(seed=seed, config=dict(plan, fingerprint=stamp), entry_point=__file__,
                           dataset_version='D-361 development pairs and D-372 control patterns',
                           repo_root=ROOT)
    if p['git_dirty'] or stamp != provenance.code_fingerprint(ROOT) or plan['inputs'] != hashes():
        raise ValueError('changed code or inputs')
    write_results(PATH, results=dict(complete=True, rows=rows), provenance=p)


def checks(row, arm):
    old, new = row['arms']['original'], row['arms'][arm]
    a, b = old['injected']['distance'], new['injected']['distance']
    return [compare(new['control']['peak'], old['control']['peak']) in ('-', 'tie'),
            a is not None and b is not None and compare(b, a) == '-',
            *(compare(new[k]['value'], old[k]['value']) in ('+', 'tie') for k in ('direct', 'paired'))]


def display(rows, tol):
    near = [r for r in rows if r['near']]

    def count(v):
        return f'{sum(v)}/{len(v)}'

    def fmt(v):
        return 'N/A' if v is None else f'{v:.5g}'

    print('# D-373 · What does removing the recurring pattern cost?\n')
    print('[Protocol](../research/P6_arc_interference.md) · [Archive](../../results/p6/'+PATH.name+')\n')
    print(f'{len(rows)} disk and stream pairs from {len(set(r["galaxy"] for r in rows))} reused '
          f'development galaxies. {len(near)} nearby pairs, including '
          f'{sum(r["nearest"]==0 for r in near)} with the central trial nearest. '
          'Every control peak is checked. Other counts use nearby pairs. '
          'A tied winning distance is N/A. The direction uses simulator truth.\n')
    print('Method | Control no higher | Closer | Direct preserved | Paired preserved | Nearest wins | Screen')
    print('---|---:|---:|---:|---:|---:|---')
    for arm in ARMS:
        flags = [[checks(r, arm)[j] for r in (rows if j == 0 else near)] for j in range(4)]
        wins = [r['arms'][arm]['injected']['winners'] == [r['nearest']] for r in near]
        result = 'pass' if all(map(all, flags)) else 'fail'
        print(arm, *([count(x) for x in flags] if arm != 'original' else ['—']*4),
              count(wins), result if arm != 'original' else 'reference', sep=' | ')
    print('\nSigned nearest values use central-score anchoring. Equal subtraction preserves the '
          'paired response by construction. Projection fits an amplitude per map. '
          'The centered variant changes the metric only.\n')
    print(f'Additional descriptions for nearby pairs, outside the screen. Within tolerance uses '
          f'the inherited radius of {tol:.5g} arcsec. An improved margin means the nearest '
          'trial gained against the strongest rival, which may change between methods. '
          'Removed fractions summarize contrasts across the grid, not lost light.\n')
    print('Method | Within tolerance | Improved margin | Direct wins | Paired wins | Median direct removed | Median paired removed')
    print('---|---:|---:|---:|---:|---:|---:')
    for arm in ARMS:
        data = [r['arms'][arm] for r in near]
        ds = [v['injected']['distance'] for v in data]
        gains = [compare(v['injected']['margin'], r['arms']['original']['injected']['margin']) == '+'
                 for v, r in zip(data, near, strict=True)]
        wins, medians = [], []
        for k in ('direct', 'paired'):
            wins.append(count([v[k]['winners'] == [r['nearest']] for v, r in zip(data, near, strict=True)]))
            removed = [v['overlap'].get(k, {}).get('removed') for v in data]
            medians.append('N/A' if None in removed else fmt(np.median(removed)))
        print(arm, count([d is not None and d <= tol for d in ds]),
              count(gains) if arm != 'original' else '—', *wins, *medians, sep=' | ')
    print()
    print('Galaxy | Site | Stream | Nearby | Nearest index | Method | Control peak | Distance (arcsec) | Rank | Margin | Direct | Paired')
    print('---|---:|---|---|---:|---|---:|---:|---:|---:|---:|---:')
    for r in rows:
        for arm in ARMS:
            v = r['arms'][arm]
            q = v['injected']
            print(r['galaxy'], r['site'], r['stream'], r['near'], r['nearest'], arm,
                  fmt(v['control']['peak']), fmt(q['distance']), q['rank'], fmt(q['margin']),
                  fmt(v['direct']['value']), fmt(v['paired']['value']), sep=' | ')
    print('\nCosines and removed fractions of squared contrast. The last cosine uses '
          'the injected fit’s own smooth mismatch and direct signal.\n')
    print('Galaxy | Site | Stream | Metric | Direct cosine | Direct removed | Paired cosine | Paired removed | Same fit cosine')
    print('---|---:|---|---|---:|---:|---:|---:|---:')
    for r in rows:
        for arm in ARMS[2:]:
            o = r['arms'][arm]['overlap']
            print(r['galaxy'], r['site'], r['stream'], arm,
                  *(fmt(o[k][v]) for k in ('direct','paired') for v in ('cosine','removed')),
                  fmt(r['same_bank'][arm]['cosine']), sep=' | ')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', action='store_true')
    run(parser.parse_args().report)
