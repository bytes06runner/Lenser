"""D-409. Contrast nearest localization with the inherited spatial check."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_refit_blend_report as B

P = B.P
line, table, ratio, fmt = B.line, B.table, B.ratio, B.fmt
LABELS = ('AA', 'BB', 'matched')
MAPS = ('control', *B.KINDS)


def locations(rows):
    src = {}
    for obs in P.V.R.F.P.observations():
        key = obs['label'], obs['start']
        if key in src:
            raise ValueError('duplicate coordinates')
        src[key] = obs
    for r in rows:
        a, b = [src.pop((r['site'], k)) for k in 'AB']
        d, tol = a['d'], a['tol']
        np.testing.assert_array_equal(d, b['d'])
        if (not np.isfinite(d).all() or min(d) < 0 or not 0 < tol < np.inf
                or tol != b['tol'] or not (r['j']==a['j']==b['j']==d.argmin())
                or not (r['near']==a['near']==b['near']==(d[0] <= tol))
                or len(d) != len(B.terms(r, 'NN', 'AA')['full'])):
            raise ValueError('location or roster mismatch')
        r.update(d=d, tol=tol, inside=d<=tol)
    if src or len({r['tol'] for r in rows}) != 1:
        raise ValueError('unmatched site or changed tolerance')


def evaluate(x, d, inside):
    if (x.shape != d.shape or x.shape != inside.shape or inside.dtype != bool):
        raise ValueError('different support')
    leaders = P.V.positive_peaks(x)
    j = leaders[0] if len(leaders)==1 else None
    win = j is not None and bool(inside[j])
    gap = x[inside].max()-max(0., x[~inside].max(initial=0.)) if inside.any() else None
    return dict(peak=P.code(x), top=x.max(), win=win,
                nearest=j is not None and j==d.argmin(),
                offset=None if j is None else d[j],
                gap=gap, quiet=not leaders or (j is not None and not win))


def trial(data, d, inside):
    out = {k:evaluate(v, d, inside) for k,v in data.items()}
    u,v = out['control'], out['full']
    out['above'] = v['win'] and P.V.compare(v['top'], max(0., u['top']))=='+'
    out['distinct'] = out['above'] and u['quiet']
    return out


def value(x):
    return 'N/A' if x is None else fmt(x)


def report(rows):
    locations(rows)
    print('# D-409 · Spatial offsets after fresh exterior fits\n')
    print('[Protocol](../research/P6_arc_refit_radius.md) · [Trial values](P6_arc_exterior_repeat.csv) · '
          '[Nearest limits](P6_arc_refit_blend.md)\n')
    print(f"The inherited radius is {rows[0]['tol']} arcsec. These selected disks share images. "
          "Nearby refers to the original disk center. Reachable needs any trial inside. "
          "The hidden target is clean. No new thresholds or blind evaluations.\n")
    table('Geometry', 'Inside counts describe grid coverage only. All offsets are in arcseconds. '
          'Index is zero-based. A control uses the paired injection location only for comparison.',
          ['Galaxy/disk','Nearby','Center offset','Nearest index','Minimum offset','Inside','Trials'])
    scores = {}
    for r in rows:
        d = r['d']
        line(r['site'],r['near'],fmt(d[0]),r['j'],fmt(d.min()),r['inside'].sum(),len(d))
        for end, ends in B.ENDPOINTS.items():
            for label in LABELS:
                data = B.fixed(r, ends, B.FIXED[label])
                scores[r['site'],end,label] = trial(data,d,r['inside'])
    groups = [*P.Q.strata(rows), ('Reachable',[r for r in rows if r['inside'].any()])]
    table('Regional wins', 'AA and BB use separate fresh pairs. Matched averages signed scores. '
          'Inside requires a unique positive peak. Above also beats the control maximum. '
          'Distinct additionally requires no positive control peak or a unique one outside. '
          'Direct and paired changes require simulation truth.',
          ['Group','End','Cell','Full nearest','Full inside','Control inside','Above','Distinct',
           'Direct inside','Paired inside'])
    for group, sub in groups:
        for end in B.ENDPOINTS:
            for label in LABELS:
                ds = [scores[r['site'],end,label] for r in sub]
                line(group,end,label,ratio(v['full']['nearest'] for v in ds),
                     ratio(v['full']['win'] for v in ds),ratio(v['control']['win'] for v in ds),
                     ratio(v['above'] for v in ds), ratio(v['distinct'] for v in ds),
                     ratio(v['direct']['win'] for v in ds),ratio(v['paired']['win'] for v in ds))
    table('Repeatability', 'Both AA and BB must satisfy the same criterion on the same disk. '
          'Individual leaders need not coincide. Controls have no true position.',
          ['Group','End','Full inside','Control inside','Above','Distinct','Direct inside','Paired inside'])
    for group, sub in groups:
        for end in B.ENDPOINTS:
            def repeat(k):
                return ratio(all(v[k]['win'] if k in MAPS else v[k]
                                 for v in (scores[r['site'],end,c] for c in B.MATCH)) for r in sub)
            line(group,end,*(repeat(k) for k in ('full','control','above','distinct','direct','paired')))
    table('Positions and signed margins', 'Gap is best inside minus the stronger of zero and '
          'the best outside. No inside trial gives N/A. An absent or tied positive leader has '
          'no single offset. Control offsets refer to the paired location. Full and control '
          'peaks are signed maxima, including when nonpositive.',
          ['Galaxy/disk','End','Cell','Map','Leaders','Offset','Inside','Gap','Peak'])
    for r in rows:
        for end in B.ENDPOINTS:
            for label in LABELS:
                for k in MAPS:
                    v = scores[r['site'],end,label][k]
                    line(r['site'],end,label,k,v['peak'],value(v['offset']),v['win'],
                         value(v['gap']),fmt(v['top']))


if __name__ == '__main__':
    report(P.records())
