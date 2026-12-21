"""D-393. Fixed-fit simulation diagnostics for the attainable nearest-trial margin."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_source_hull as H

S, W, P = H.S,H.W,H.P
line, fmt = W.line, W.fmt
ARMS = ('Both','Noise only','Smooth only','Neither')


def components(cell, injected):
    v = np.asarray(cell['scores'])
    smooth, signal, noise, cost = np.asarray(cell['terms'])
    if (not np.isfinite([v,smooth,signal,noise,cost]).all() or np.any(cost>0)
            or (not injected and signal.any())):
        raise ValueError('invalid simulated terms')
    keep = signal+cost
    parts = np.stack([keep+smooth+noise,keep+noise,keep+smooth,keep])
    np.testing.assert_allclose(parts,[v,v-smooth,v-noise,v-smooth-noise],rtol=1e-7,atol=1e-7)
    parts[0] = v
    return parts


def records():
    previous = {(label,near,j):bounds for label,near,j,bounds in H.records()}
    doc = S.D.read_results(S.Y.PATH)
    pairs = {}
    for row in doc['results']['rows']:
        z, = row['records']
        label = f"{row['galaxy']}/{z['site']}"
        pair = pairs.setdefault(label,{})
        i = row['scene']
        if i in pair:
            raise ValueError('duplicate scene')
        pair[i] = {k:{c:components(rec, i) for c,rec in vs.items()} for k,vs in z['maps'].items()}
    for (label,near,j),old in previous.items():
        pair = pairs.pop(label)
        if set(pair)!={0,1}:
            raise ValueError('missing control')
        ordered = [np.stack([cells[ot][c] for ot in S.STATES for c in S.Y.CODES])
                   for cells in (pair[0],pair[1])]
        control,positive = ordered
        peak = control.max(axis=-1)
        for idx,arm in enumerate(ARMS):
            values = {k:{c:v[idx] for c,v in vs.items()} for k,vs in pair[1].items()}
            bounds = H.nested(values,j)
            for k,group in bounds.items():
                if idx==0:
                    for field in ('best','lo','hi','upper'):
                        np.testing.assert_allclose(group[field],old[k][field],rtol=0,atol=P.EPS)
                    np.testing.assert_array_equal(group['shared'],old[k]['shared'])
            increased = [W.I.compare(x,y)=='+' for x,y in zip(peak[:,idx],peak[:,0],strict=True)]
            wins = [W.peaks(v,range(len(v)))==[j] for v in positive[:,idx,:]]
            yield dict(site=label,near=near,j=j,arm=arm,bounds=bounds,
                       higher=W.count(increased),wins=W.count(wins))
    if pairs:
        raise ValueError('unmatched sites')


def report(rows):
    print('# D-393 · Removing simulated errors from the score maps\n')
    print('[Design](../research/P6_arc_source_terms.md) · [Terms](../../results/p6/s3_arc_source_design_v1.json) · '
          '[Measured bounds](P6_arc_source_hull.md)\n')
    print('Simulation-only interventions. Each label names the errors retained. All scores keep '
          'their signed injection term and template penalty. Fits still depend on noise. '
          'Weights in the diagnostic bound can differ by site. No blind location or alarm test.\n')
    print('## Nearby sites\n')
    line('Errors kept','Family','Single map possible','Blend possible','Ruled out','Unresolved','Shared rival')
    line('---','---',*(['---:']*5))
    for arm in ARMS:
        for name in H.GROUPS:
            g = [r['bounds'][name] for r in rows if r['arm']==arm and r['near']]
            line(arm,name,W.count([v['best']>P.EPS for v in g]),
                 *(W.count([v['possible']==k for v in g]) for k in ('yes','no','uncertain')),
                 W.count([bool(len(v['shared'])) for v in g]))
    W.title('All sites with the full family')
    print('Best single and blend bounds are nearest minus strongest rival. The last columns '
          'count unique nearest wins and increases in the matched control peak relative to '
          'the measured control with that same map. The maps share pixels and fits.\n')
    line('Site','Nearby','Errors kept','Best single','Lower','Upper','Shared rivals','Wins','Controls up')
    line('---','---','---',*(['---:']*6))
    for r in rows:
        v = r['bounds']['Full']
        line(r['site'],r['near'],r['arm'],fmt(v['best']),fmt(v['lo']),fmt(v['hi']),
             len(v['shared']),r['wins'],r['higher'])


if __name__=='__main__':
    report(list(records()))
