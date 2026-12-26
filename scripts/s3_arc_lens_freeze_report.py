"""D-416. Freeze the original prediction and filter in matched development scenes."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_cross_report as C
from scripts import s3_arc_lens_rivals_report as B
from scripts import s3_arc_refit_blend_report as E

P, R, line, fmt, table, ratio = C.P, C.A.R, C.line, C.fmt, C.table, C.L.ratio
FULL = ('II','CI','IC','CC')
DIRECT = ('HC','HI')
NAMES = FULL + DIRECT


def maps(z):
    """Axes are prediction (last row is direct light), filter, trial."""
    if z.ndim!=3 or z.shape[:2]!=(3,2) or z.shape[2]<2 or not np.isfinite(z).all():
        raise ValueError('bad joint terms')
    x = dict(HC=z[2,0].copy(),HI=z[2,1].copy())
    for p, a in enumerate('CI'):
        for f,b in enumerate('CI'):
            x[a+b] = z[p,f]+z[2,f]
    C.close(x['CC']-z[0,0],x['HC'])
    return z[0,0].copy(),x


def position(x,r):
    j = r['j']
    n = len(x)
    ids, top = B.rivals(np.r_[x,0.],j)
    gap = x[j]-top
    C.close(gap,E.gaps(x[None],j).min())
    v = R.evaluate(x,r['d'],r['inside'])
    return dict(leader=v['peak'], offset=v['offset'], near=v['nearest'], region=v['win'],
                rivals=B.labels(ids,n), gap=gap)


def contrast(direct,full,j):
    d,x = np.pad(np.stack([direct,full]),((0,0),(0,1)))
    old,u = B.rivals(d,j)
    _,v = B.rivals(x,j)
    residual = x-d
    change = residual[j]-residual[old].mean()
    cost = v-x[old].mean()
    if cost < -1e-10:
        raise ValueError('negative cost')
    C.close(change-cost,(x[j]-v)-(d[j]-u))
    return change,cost


def build():
    """Construct the maps from pinned projections before loading spatial labels."""
    out = {}
    for batch in range(2*len(C.L.PAIRS)):
        path = C.C.path(batch)
        if C.D.file_sha256(path)!=C.D.B.D.committed_sha(C.PIN,str(path.relative_to(ROOT))):
            raise ValueError('changed projection archive')
        doc = C.D.read_results(path)
        name = doc['provenance']['config']['pair414']
        for row in doc['results']['rows']:
            z, = row['records']
            key = (z['site'],name)
            if key in out:
                raise ValueError('duplicate projection')
            out[key] = maps(C.average(z['exposures'])[0])
    return out


def replay(r,name,prepared):
    control,x = prepared
    check,other = maps(C.average(r['cross'][name])[0])
    np.testing.assert_array_equal(check,control)
    for k in NAMES:
        np.testing.assert_array_equal(x[k],other[k])
    # CC is the upstream Cubic/Cubic choice here, not the scene label.
    ref = E.terms(r,'CC',name*2)
    for a,b in ((control,ref['control']),(x['HI'],ref['direct']),(x['II'],ref['full'])):
        P.Q.check_order(a,b)
    z = {k:position(x[k],r) for k in NAMES}
    top = max(0.,control.max())
    for k in FULL:
        h = 'H'+k[1]
        change,cost = contrast(x[h],x[k],r['j'])
        C.close(change-cost,z[k]['gap']-z[h]['gap'])
        z[k].update(change=change,cost=cost,above=z[k]['near'] and
                    P.V.compare(x[k][r['j']],top)=='+')
    return z, top


def compare(pairs, label):
    """Count outcomes per direction and repeated wins per disk."""
    values = [v for disk in pairs for v in disk]
    def vs(k):
        return [ratio(v[win]['near'] and not v[lose]['near'] for v in values)
                for win,lose in ((label,k),(k,label))]
    return [ratio(v[label]['near'] for v in values),
            ratio(all(v[label]['near'] for v in disk) for disk in pairs),
            ratio(v[label]['region'] for v in values),
            ratio(v[label]['above'] for v in values) if label in FULL else 'N/A',
            *vs('II'),*(vs('H'+label[1]) if label in FULL else ['N/A','N/A'])]


def measures(v,k):
    z = v[k]
    return np.array([z['gap'], z['gap']-v['II']['gap'],
                     z.get('change',0.),z.get('cost',0.)])


def report():
    prepared = build()
    rows = C.read()
    for r in rows:
        C.replay(r)
    data = {r['site']:[replay(r,n,prepared.pop((r['site'],n))) for n in C.L.PAIRS] for r in rows}
    if prepared:
        raise ValueError('unmatched projections')
    print('# D-416 · Does freezing the original fit recover the location?\n')
    print('[Protocol](../research/P6_arc_lens_freeze.md) · [Projections](P6_arc_lens_cross.md)\n')
    print('Development diagnostics. C uses the control fit and I the injected fit. '
          'First letter supplies the predicted light, second the whole filter. '
          'II is original. HC and HI score isolated halo light under each filter. '
          'The hidden measurement is clean. These comparisons share galaxies and exposures.\n')
    table('Location outcomes','Count directions except Repeat, which counts disks winning '
          'nearest on both pairs. Clear requires a nearest win higher than the full control '
          'maximum and zero. Each gain or loss concerns a nearest win relative to II or '
          'relative to the direct map H with the same filter. No calibrated alarm applied.',
          ['Group','Map','Nearest','Repeat','Regional','Clear','Gain vs II','Loss vs II',
           'Gain vs H','Loss vs H'])
    for group, sub in P.Q.strata(rows):
        pairs = [[z for z,_ in data[r['site']]] for r in sub]
        for k in NAMES:
            line(group,k,*compare(pairs,k))
    table('Margins','Nearest versus strongest rival including zero. Average pairs per disk, '
          'disks per galaxy, galaxies equally. Smooth compares target and original direct rival. '
          'Subtract switch cost to obtain the difference from H. Directions within 1e-7 '
          'absolute or relative tolerance of II are unresolved.',
          ['Group','Omit','Map','Gap','Change vs II','Direction','Smooth','Cost','Change vs H'])
    for group,sub in P.Q.strata(rows):
        for omit in [None,*sorted({r['galaxy'] for r in sub})]:
            for k in NAMES:
                items = [(r['galaxy'],[measures(z,k) for z,_ in data[r['site']]])
                         for r in sub if r['galaxy']!=omit]
                gap,diff,change,cost = C.pooled(items)
                direction = 'unresolved' if np.isclose(gap,gap-diff,rtol=1e-7,atol=1e-7) else (
                    'up' if diff>0 else 'down')
                fields = [fmt(x) for x in (change,cost,change-cost)] if k in FULL else ['N/A']*3
                line(group,omit or 'None',k,fmt(gap),fmt(diff),direction,*fields)
    table('Every direction','Indices start at zero. Offsets are in arcseconds for unique '
          'positive leaders. Zero is a rival, none means no positive leader. The full maps '
          'share the no-halo control maximum. Direct maps have no control comparison.',
          ['Site','Nearby','Pair','Target','Map','Leader','Offset','Rivals','Gap','Nearest',
           'Regional','Control max','Clear','Smooth','Cost'])
    for r in rows:
        for name,(v,top) in zip(C.L.PAIRS,data[r['site']],strict=True):
            for k in NAMES:
                z = v[k]
                fields = [fmt(top),z['above'],fmt(z['change']),fmt(z['cost'])] if k in FULL else ['N/A']*4
                line(r['site'],r['near'],name,r['j'],k,z['leader'],fmt(z['offset']),
                     z['rivals'],fmt(z['gap']),z['near'],z['region'],*fields)


if __name__=='__main__':
    report()
