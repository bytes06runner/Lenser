"""D-404. Compute signed switch effects and rival changes on pinned maps."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_shared_transfer as T

R, V, S, D = T.R, T.V, T.S, T.D
fmt, line, ids, ratio = R.fmt, R.line, R.ids, R.ratio
PIN = '02ede751b0d99ffb5d0038cc1cb69af8b344e30d'
MODES = ('Observed', 'Held noise removed')
SCENES = ('control', 'injected')
HEAD = ['P at N', 'P at C', 'W at N', 'W at C', 'Interaction', 'P mean', 'W mean']


def effects(x):
    nn, cn, nc, cc = np.asarray(x, dtype=float)
    p, q, w, v = cn-nn, cc-nc, nc-nn, cc-cn
    pm, wm = (p+q)/2, (w+v)/2
    S.close(pm+wm, cc-nn)
    S.close(q-p, v-w)
    return np.array([p, q, w, v, q-p, pm, wm])


def pair_rms(x):
    if x.ndim != 2 or x.shape[1] < 2 or not np.isfinite(x).all():
        raise ValueError('invalid maps')
    i, j = np.triu_indices(x.shape[1], 1)
    v = effects(x[:, i]-x[:, j])
    out = np.sqrt(np.mean(v*v, axis=1))
    S.close(out, np.std(effects(x), axis=1, ddof=1)*np.sqrt(2))
    return out


def gap_sets(x, j):
    if x.ndim != 2 or x.shape[1] < 2 or not 0 <= j < x.shape[1] or not np.isfinite(x).all():
        raise ValueError('invalid target')
    others = [k for k in range(x.shape[1]) if k != j]
    rivals = [V.W.peaks(v, others) for v in x]
    for k in rivals[0]:
        yield 'fixed', [str(k)]*len(x), x[:, j]-x[:, k]
    yield 'free', [ids(ks) for ks in rivals], x[:, j]-x[:, others].max(axis=1)


def score(x):
    return .5*x.clip(min=0.)**2


def check_order(x, y):
    S.close(x, y)
    i, j = np.triu_indices(len(x), 1)
    for a, b in ((x, y), (score(x), score(y))):
        if (any(V.compare(a[u], a[v]) != V.compare(b[u], b[v]) for u, v in zip(i, j))
                or V.positive_peaks(a) != V.positive_peaks(b)):
            raise ValueError('endpoint ranks or ties changed')


def maps(pair, scene):
    vals = T.components(pair)
    np.testing.assert_array_equal(vals, T.components(pair[::-1]))
    if not scene:
        np.testing.assert_array_equal(vals[1], 0.)
    measured = vals.sum(axis=0)
    clean = vals[:2].sum(axis=0)
    S.close(measured-vals[2], clean)
    return vals, (measured, clean)


def records():
    _, seed, _ = V.R.X.S.R.J.load()
    new = V.R.X.S.pinned(T, PIN, seed)
    old = V.R.X.S.pinned(S, R.PIN, seed)
    cfg = D.B.D.archive(D.read_results(T.PATH), T.__file__, seed)
    if cfg['residual_parent'] != D.file_sha256(S.PATH) or cfg['cells'] != list(T.CELLS):
        raise ValueError('changed parent or cells')
    index = {}
    for row, parent in zip(new, old, strict=True):
        a, = row['records']
        b, = parent['records']
        if (any(row[k] != parent[k] for k in ('scene', 'galaxy', 'digests'))
                or any(a[k] != b[k] for k in ('site', 'identity', 'mean'))
                or set(a['cells']) != set(T.CELLS)):
            raise ValueError('changed input or cell')
        key = (f"{row['galaxy']}/{a['site']}", row['scene'])
        if key in index:
            raise ValueError('duplicate scene')
        index[key] = a
    rows = R.records()
    for row in rows:
        row['galaxy'] = row['site'].split('/')[0]
        row['maps'] = {}
        for i, scene in enumerate(SCENES):
            a = index.pop((row['site'], i))
            if i and any(a[k] != control[k] for k in ('smooth', 'identity')):
                raise ValueError('different control light or support')
            if not i:
                control = a
            cells = [maps(a['cells'][c], i) for c in T.CELLS]
            parts = np.stack([v[0] for v in cells])
            x = np.stack([v[1] for v in cells], axis=1)
            for k, name in T.BASES.items():
                b = row[scene][name]
                loc = T.CELLS.index(k+k)
                for term, ref in zip(parts[loc], ('g', 's', 'n'), strict=True):
                    S.close(term, b[ref])
                check_order(x[0, loc], b['r'])
                check_order(x[1, loc], b['g']+b['s'])
            row['maps'][scene] = x
    if index:
        raise ValueError('unused scenes')
    return rows


def leaders(x):
    return [V.positive_peaks(v) for v in x]


def winners(x):
    return [ids(k) or 'none' for k in leaders(x)]


def anchors(row, scene):
    if scene == 'injected':
        yield 'nearest', row['j']
    else:
        for name in T.BASES.values():
            for j in row[scene][name]['peaks']:
                yield name, j


def lead(v):
    return {'+': 'pattern', '-': 'weight', 'tie': 'tie'}[V.compare(v[-2], v[-1])]


def pooled(rows, mode, scene):
    groups = {}
    for row in rows:
        v = pair_rms(row['maps'][scene][mode])
        groups.setdefault(row['galaxy'], []).append(v**2)
    return np.sqrt(np.mean([np.mean(g, axis=0) for g in groups.values()], axis=0))


def strata(rows):
    yield 'All', rows
    yield 'Nearby', [r for r in rows if r['near']]


def trial_csv(rows):
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['site', 'scene', 'mode', 'trial', 'NN', 'CN', 'NC', 'CC',
                     'NN_score', 'CN_score', 'NC_score', 'CC_score', 'native_z', 'cubic_z'])
    for row in rows:
        for scene, arr in row['maps'].items():
            for m, x in enumerate(arr):
                for j, values in enumerate(x.T):
                    z = [row[scene][a]['total'][j] for a in T.BASES.values()]
                    writer.writerow([row['site'], scene, MODES[m], j, *values, *score(values), *z])


def print_values(arr):
    return [fmt(v) for v in arr]


def report(rows):
    print('# D-404 · Which switch moves the false peaks?\n')
    print('[Protocol](../research/P6_arc_shared_transfer.md) · [Fit terms](../../results/p6/s3_arc_shared_transfer_v1.json) · '
          '[All signed and profiled maps](P6_arc_shared_transfer.csv) · [D-403](P6_arc_shared_residual.md)\n')
    print('Selected development simulations. NN, CN, NC, CC use the same held residual for each fit. '
          'The first letter selects the pattern (P), the second the covariance weights (W). '
          'N means Native and C means Cubic. Only direct held noise is removed in the alternate maps. '
          'The frozen measured z comparator always includes noise.\n')
    R.table('Leader changes and nearest wins',
            'Each switch count compares positive leader sets at the named fixed context, including '
            'ties and transitions to or from no positive peak. Nearest wins require a unique positive '
            'leader. Controls do not have a true location.',
            ['Mode', 'Group', 'Scene', 'P at N', 'P at C', 'W at N', 'W at C', *T.CELLS])
    for m, mode in enumerate(MODES):
        for group, subset in strata(rows):
            for scene in SCENES:
                data = [(r['maps'][scene][m], r['j']) for r in subset]
                switches = [ratio(leaders(x)[a] != leaders(x)[b] for x, j in data)
                            for a, b in ((0, 1), (2, 3), (0, 2), (1, 3))]
                hits = [ratio(leaders(x)[i] == [j] for x, j in data) for i in range(4)]
                line(mode, group, scene, *switches, *(hits if scene == 'injected' else ['N/A']*4))
    R.table('All-pair contrast RMS',
            'Contrast effects are signed before taking RMS. The lead compares P mean and W mean. '
            'Each galaxy has equal weight in pooled rows. A missing single-galaxy omission would leave no data.',
            ['Mode', 'Group', 'Scene', 'Source selection', *HEAD, 'Lead'])
    for m, mode in enumerate(MODES):
        for group, subset in strata(rows):
            for scene in SCENES:
                sets = [('Pooled', subset)]
                for galaxy in sorted({r['galaxy'] for r in subset}):
                    for keep in (True, False):
                        sub = [r for r in subset if (r['galaxy'] == galaxy) == keep]
                        if sub:
                            sets.append((('Only ' if keep else 'Omit ')+galaxy, sub))
                for key, sub in sets:
                    v = pooled(sub, m, scene)
                    line(mode, group, scene, key, *print_values(v), lead(v))
    R.table('Disk results',
            'Leader indices appear in cell order. Zero maps have no positive winner. '
            'The remaining columns summarize RMS of signed effects within a disk.',
            ['Site', 'Nearby', 'Scene', 'Mode', *T.CELLS, *HEAD, 'Lead'])
    for r in rows:
        for scene, arr in r['maps'].items():
            for m, x in enumerate(arr):
                v = pair_rms(x)
                line(r['site'], r['near'], scene, MODES[m], *winners(x), *print_values(v), lead(v))
    R.table('Paired transfer and control strength',
            'Injection minus control at the same nearest trial. Control maximum is the '
            'largest profiled control score. The measured z columns give paired changes.',
            ['Site', 'Nearby', 'Mode', 'Native z', 'Cubic z', *['Δ '+c for c in T.CELLS],
             *['Maximum '+c for c in T.CELLS]])
    for r in rows:
        j = r['j']
        z = [r['injected'][a]['total'][j]-r['control'][a]['total'][j] for a in T.BASES.values()]
        for m, mode in enumerate(MODES):
            u, v = [r['maps'][s][m] for s in SCENES]
            line(r['site'], r['near'], mode, *print_values(z), *print_values(v[:, j]-u[:, j]),
                 *print_values(score(u).max(axis=1)))
    R.table('Signed target gaps and conditional changes',
            'Control anchors are measured D-398 positive peaks in each basis. Missing peaks have '
            'no target. Fixed rows follow each NN rival. Free rows use the best other trial in '
            'each cell. Rival indices are listed in cell order, with commas for ties. '
            'The interaction is the change in a conditional effect. Do not add it to the means.',
            ['Site', 'Scene', 'Mode', 'Anchor', 'Trial', 'Rival type', 'Rivals', *T.CELLS, *HEAD])
    for r in rows:
        for scene, arr in r['maps'].items():
            for m, x in enumerate(arr):
                for name, j in anchors(r, scene):
                    for kind, rivals, gap in gap_sets(x, j):
                        line(r['site'], scene, MODES[m], name, j, kind, ' / '.join(rivals),
                             *print_values(gap), *print_values(effects(gap)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--maps', action='store_true')
    (trial_csv if parser.parse_args().maps else report)(records())
