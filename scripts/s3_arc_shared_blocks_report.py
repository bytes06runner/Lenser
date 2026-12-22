"""D-405. Attribute the D-404 weighting effect to conditional light and lens blocks."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_shared_blocks as B

Q, T, S, D = B.Q, B.T, B.S, B.D
V, R = Q.V, Q.R
line, fmt, ratio = R.line, R.fmt, R.ratio
PIN = '8a49410b797c3cfc934d772dcb7bffa3bff4517b'
HEAD = ['S at N', 'S at C', 'L at N', 'L at C', 'Interaction', 'S mean', 'L mean']


def nested(cells, original):
    """Average signed contributions across template contexts before taking RMS."""
    a, b = (Q.effects(x) for x in cells)
    joint = (a+b)/2
    S.close(joint[-2]+joint[-1], Q.effects(original)[-1])
    return joint


def records():
    _, seed, _ = V.R.X.S.R.J.load()
    rows = V.R.X.S.pinned(B, PIN, seed)
    prior = V.R.X.S.pinned(T, Q.PIN, seed)
    cfg = D.B.D.archive(D.read_results(B.PATH), B.__file__, seed)
    if cfg['transfer_parent'] != D.file_sha256(T.PATH):
        raise ValueError('different transfer archive')
    index = {}
    for row, old in zip(rows, prior, strict=True):
        a, = row['records']
        b, = old['records']
        if (any(row[k] != old[k] for k in ('galaxy', 'scene', 'digests'))
                or any(a[k] != b[k] for k in ('site', 'smooth', 'mean', 'identity'))
                or set(a['cells']) != {k+c for k in T.BASES for c in T.CELLS}):
            raise ValueError('changed scene or cells')
        key = (f"{row['galaxy']}/{a['site']}", row['scene'])
        if key in index:
            raise ValueError('duplicate scene')
        for check in a['checks']:
            m, n = (check['blocks'][k]['components'][0] for k in T.BASES)
            if m['block'] != 'M' or m['digest'] != n['digest']:
                raise ValueError('different measurement block')
        index[key] = a
    data = Q.records()
    for r in data:
        r['contexts'] = {}
        r['condition'] = {}
        for i, scene in enumerate(Q.SCENES):
            rec = index.pop((r['site'], i))
            contexts = []
            for k in T.BASES:
                cells = [Q.maps(rec['cells'][k+c], i) for c in T.CELLS]
                arr = np.stack([maps for parts, maps in cells], axis=1)
                for tag in T.BASES:
                    j = T.CELLS.index(tag+tag)
                    for x, y in zip(arr[:, j], r['maps'][scene][:, T.CELLS.index(k+tag)], strict=True):
                        Q.check_order(x, y)
                contexts.append(arr)
            r['contexts'][scene] = np.stack(contexts, axis=1)
            r['condition'][scene] = max(max(v['condition'].values()) for v in rec['checks'])
            for mode, x in enumerate(r['contexts'][scene]):
                nested(x, r['maps'][scene][mode])
    if index:
        raise ValueError('unmatched rows')
    return data


def summary(x):
    return np.stack((Q.pair_rms(x[0]), Q.pair_rms(x[1]), Q.pair_rms(x.mean(axis=0))))


def pooled(rows, scene, m):
    galaxies = {}
    for row in rows:
        galaxies.setdefault(row['galaxy'], []).append(summary(row['contexts'][scene][m])**2)
    return np.sqrt(np.mean([np.mean(v, axis=0) for v in galaxies.values()], axis=0))


def lead(x):
    return {'+': 'source', '-': 'lens', 'tie': 'tie'}[V.compare(x[-2], x[-1])]


def trial_csv(rows):
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['site', 'scene', 'mode', 'pattern', 'trial', *T.CELLS,
                     *[k+'_score' for k in T.CELLS]])
    for row in rows:
        for scene, arr in row['contexts'].items():
            for m, contexts in enumerate(arr):
                for pattern, x in zip(T.BASES, contexts, strict=True):
                    for j, v in enumerate(x.T):
                        writer.writerow([row['site'], scene, Q.MODES[m], pattern, j, *v, *Q.score(v)])


def report(rows):
    print('# D-405 · Source or lens uncertainty?\n')
    print('[Protocol](../research/P6_arc_shared_blocks.md) · [Fit terms](../../results/p6/s3_arc_shared_blocks_v1.json) · '
          '[Trial maps](P6_arc_shared_blocks.csv) · [D-404](P6_arc_shared_transfer.md)\n')
    print('Selected development disks. Pattern N or C is held fixed. Each cell now selects '
          'conditional source (S) then lens increment (L), Native or Cubic. The held measurement '
          'diagonal is identical within each fit. The alternate maps remove only direct held noise.\n')
    R.table('Switches and nearest wins', 'Switches count changes to positive leader sets, including '
            'empty sets. Injection wins require a unique positive nearest trial.',
            ['Mode', 'Group', 'Scene', 'Pattern', *HEAD[:4], *T.CELLS])
    for m, mode in enumerate(Q.MODES):
        for group, subset in Q.strata(rows):
            for scene in Q.SCENES:
                for k, pat in enumerate(T.BASES):
                    data = [(Q.leaders(r['contexts'][scene][m, k]), r['j']) for r in subset]
                    switches = [ratio(v[i] != v[j] for v, _ in data)
                                for i, j in ((0, 1), (2, 3), (0, 2), (1, 3))]
                    hits = [ratio(v[i] == [j] for v, j in data) for i in range(4)]
                    line(mode, group, scene, pat, *switches, *(hits if scene == 'injected' else ['N/A']*4))
    R.table('RMS change across trial pairs',
            'Equal weight per galaxy. Joint averages signed effects over the two patterns before RMS. '
            'The joint signed S and L effects sum to the previous weight effect before taking magnitudes.',
            ['Mode', 'Group', 'Scene', 'Selection', 'Pattern', *HEAD, 'Lead'])
    for m, mode in enumerate(Q.MODES):
        for group, subset in Q.strata(rows):
            for scene in Q.SCENES:
                selections = [('All', subset)]
                for g in sorted({r['galaxy'] for r in subset}):
                    for keep in (True, False):
                        sub = [r for r in subset if (r['galaxy'] == g) == keep]
                        if sub:
                            selections.append((('Only ' if keep else 'Omit ')+g, sub))
                for title, which in selections:
                    for pat, values in zip((*T.BASES, 'Joint'), pooled(which, scene, m), strict=True):
                        line(mode, group, scene, title, pat, *Q.print_values(values), lead(values))
    R.table('Disk checks', 'Maximum condition number is over both fits and all covariances. '
            'The joint columns summarize signed averages across patterns before RMS.',
            ['Site', 'Nearby', 'Scene', 'Mode', 'Max condition', 'S at pattern N', 'L at pattern N',
             'S at pattern C', 'L at pattern C', 'Joint S', 'Joint L', 'Lead'])
    for row in rows:
        for scene, arr in row['contexts'].items():
            for m, cells in enumerate(arr):
                rms = summary(cells)
                line(row['site'], row['near'], scene, Q.MODES[m], fmt(row['condition'][scene]),
                     *Q.print_values(rms[:, -2:].ravel()), lead(rms[-1]))
    R.table('Leader indices', 'None means no positive trial. Commas denote ties.',
            ['Site', 'Scene', 'Mode', 'Pattern', *T.CELLS])
    for row in rows:
        for scene, arr in row['contexts'].items():
            for m, cells in enumerate(arr):
                for pat, x in zip(T.BASES, cells, strict=True):
                    line(row['site'], scene, Q.MODES[m], pat, *Q.winners(x))
    R.table('Paired changes at the nearest trial',
            'Signed injection minus control. Maxima use profiled control scores.',
            ['Site', 'Nearby', 'Mode', 'Pattern', *['Δ '+c for c in T.CELLS],
             *['Maximum '+c for c in T.CELLS]])
    for row in rows:
        j = row['j']
        for m, mode in enumerate(Q.MODES):
            for k, pat in enumerate(T.BASES):
                u, v = [row['contexts'][s][m, k] for s in Q.SCENES]
                line(row['site'], row['near'], mode, pat, *Q.print_values(v[:, j]-u[:, j]),
                     *Q.print_values(Q.score(u).max(axis=1)))
    R.table('Target margins', 'Keep each NN rival fixed within a pattern, then allow competitors '
            'to move. Anchor controls at each measured positive D-398 leader and injections at '
            'the nearest trial. Gaps are signed before clipping. Rival sets follow cell order.',
            ['Site', 'Scene', 'Mode', 'Pattern', 'Anchor', 'Trial', 'Type', 'Rivals', *T.CELLS, *HEAD])
    for row in rows:
        for scene, arr in row['contexts'].items():
            for m, cells in enumerate(arr):
                for pat, x in zip(T.BASES, cells, strict=True):
                    for name, j in Q.anchors(row, scene):
                        for kind, rivals, gap in Q.gap_sets(x, j):
                            line(row['site'], scene, Q.MODES[m], pat, name, j, kind, ' / '.join(rivals),
                                 *Q.print_values(gap), *Q.print_values(Q.effects(gap)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--maps', action='store_true')
    (trial_csv if parser.parse_args().maps else report)(records())
