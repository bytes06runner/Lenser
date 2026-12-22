"""D-413 sensitivity. Compare one exterior exposure with one other."""
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_lens_repeat_report as L

line, table, fmt, cmp, ratio = L.line, L.table, L.fmt, L.cmp, L.ratio


def single(first, other):
    if first['normals'] == other['normals']:
        raise ValueError('repeated noise')
    terms = [[v['terms'][m] for m in L.METHODS] for v in (first, other)]
    raw, energy = (np.asarray([[t[k] for t in row] for row in terms])
                   for k in ('observed', 'energy'))
    if (raw.shape != energy.shape or not np.isfinite([raw, energy]).all()
            or (energy <= 0).any()):
        raise ValueError('invalid single energy or projection')
    scale = np.sqrt(energy)
    scores = L.cross(raw / scale)
    leaders = L.select(scores)
    q = np.array([[t['q'] for t in row] for row in terms])
    if q.shape != (*raw.shape[:2], 3, raw.shape[2]):
        raise ValueError('incorrect components')
    np.testing.assert_array_equal(q[:,:,2], 0.)
    smooth, direct = (L.cross(q[:,:,k] / scale) for k in (0,1))
    np.testing.assert_allclose(scores, smooth+direct, atol=1e-10, rtol=1e-10)
    return dict(scores=scores, leaders=leaders, smooth=smooth, direct=direct)


def replay(row):
    keys = [(name,i) for name in L.PAIRS for i in range(len(row['fits'][0][name]))]
    out = []
    for a, b in combinations(keys, 2):
        data = {scene:single(fit[a[0]][a[1]],fit[b[0]][b[1]])
                for scene,fit in zip(L.SCENES,row['fits'],strict=True)}
        for i in range(2):
            losses = {(k,grid):L.losses(z,i,grid) for k,z in data.items() for grid in (False,True)}
            out.append((losses,L.safety(row,data,i,paired=False)))
    if len(out) != len(keys)*(len(keys)-1) or not out:
        raise ValueError('incomplete comparisons')
    return out


def counts(group, pairs):
    def down(field):
        return ratio(cmp(x[field],j[field])=='-' for j,_,x in pairs)
    def reversal(j,x):
        return cmp(j['paired'],0.)=='+' and cmp(x['paired'],0.)=='-'
    line(group, len(pairs), down('direct'), down('paired'),
         ratio(reversal(j,x) for j,_,x in pairs),
         ratio(cmp(x['control'],j['control'])=='+' for j,_,x in pairs),
         down('gap'),ratio(j['win'] and not x['win'] for j,_,x in pairs),
         *(ratio(p[k][metric] for p in pairs) for metric in ('nearest','win') for k in (0,1,2)))


def report(rows):
    data = {r['site']:replay(r) for r in rows}
    print('# D-413 · Single-exposure sensitivity check\n')
    print('[Secondary plan](../research/P6_arc_lens_repeat.md) · '
          '[Primary paired result and definitions](P6_arc_lens_repeat.md)\n')
    print('Every ordered pair of distinct exterior noise draws per development disk. '
          'Shared clean hidden pixels. Repeated directions reuse the same fits. '
          'This descriptive check follows the paired result. It cannot reverse it.\n')
    table('Forecasts at positive J leaders and across the grid', 'Mean absolute errors for smooth D at '
          'the same trial. Average ties, then available directions per disk, then disks '
          'per galaxy and galaxies equally. Agreement includes zero. Coverage counts '
          'eligible directions and represented galaxies. Grid includes every location.',
          ['Group','Omit','Scene','Scope','Coverage','Galaxies','Zero','Other mean','Same trial',
           'Sign agreement','Lower than both with coverage'])
    for group, sub in L.P.Q.strata(rows):
        for omit in [None,*sorted({r['galaxy'] for r in sub})]:
            for scene in L.SCENES:
                for grid in (False,True):
                    items = [(r['galaxy'],[loss[scene,grid] for loss,_ in data[r['site']]])
                             for r in sub if r['galaxy'] != omit]
                    v,n,g,complete = L.aggregate(items)
                    line(group,omit or 'None',scene,'Grid' if grid else 'Leaders',n,g,
                         *(fmt(a) for a in (v[:4] if v is not None else [None]*4)),
                         complete and cmp(v[2],min(v[:2]))=='-')
    table('Counts including absent leaders', 'Changes compare X to J. Reversal means '
          'positive paired lift became negative. Nearest and regional wins require a '
          'unique positive peak. Raw comparison counts are dependent.',
          ['Roster','Directions','Direct down','Lift down','Reversal','Control up','Gap down',
           'Lost region','J nearest','S nearest','X nearest','J region','S region','X region'])
    for group, sub in L.P.Q.strata(rows):
        counts(group,[p for r in sub for _,p in data[r['site']]])
    for site, items in data.items():
        counts(site,[p for _,p in items])


if __name__ == '__main__':
    report(L.A.records())
