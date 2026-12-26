"""D-419. Independently switch the transferred template and fitted covariance."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_conflict_report as V
from scripts import s3_arc_lens_factors as G

R, B, F, D = V.C, V.B, V.F, G.D
line, fmt, table, ratio = R.line, R.fmt, R.table, R.L.ratio
PAIRS = V.PAIRS
PIN = '6a300839cd67c1ec60947ec05c0dfee0cad378b1'
PRODUCER = '217a1fed8bef9116318b1a544cda16b8f2d76e68'
CODES = tuple(p+c for p in 'IC' for c in G.CELLS)
DIRECT = tuple('H'+c for c in G.CELLS)


def average(records):
    def combine(seq):
        values = []
        for code in G.CELLS:
            cells = [r['cells'][code] for r in seq]
            q,e = (np.array([c[k] for c in cells]) for k in ('q','energy'))
            if (e.ndim!=2 or len(e)!=2 or e.shape[1]<2 or q.shape!=(2,3,e.shape[1])
                    or not np.isfinite(q).all() or not np.isfinite(e).all() or (e<=0).any()):
                raise ValueError('invalid projection')
            values.append(q.mean(axis=0)/np.sqrt(e.mean(axis=0)))
        return np.stack(values)
    z = combine(records)
    np.testing.assert_array_equal(z,combine(records[::-1]))
    return z


def maps(z):
    if z.shape[:2]!=(len(G.CELLS),3) or z.ndim!=3 or not np.isfinite(z).all():
        raise ValueError('bad cells')
    scores,terms = {},{}
    control = z[G.CELLS.index('CC'),0]
    for cell,(c,i,h) in zip(G.CELLS,z,strict=True):
        scores['H'+cell] = h
        for p,m in [('C',c),('I',i)]:
            scores[p+cell] = m+h
            terms[p+cell] = h,m,control
    return scores,terms


def prepare():
    prepared,variance,errors = {},[],[]
    for batch in range(2*len(PAIRS)):
        src = G.path(batch)
        if D.file_sha256(src)!=D.B.D.committed_sha(PIN,str(src.relative_to(ROOT))):
            raise ValueError('changed batch')
        doc,parent = D.read_results(src),D.read_results(G.C.path(batch))
        seed = parent['provenance']['seed']
        cfg = D.B.D.archive(parent,G.C.__file__,seed)
        if (D.B.D.archive(doc,G.__file__,seed)!=dict(cfg,**G.config(batch))
                or doc['provenance']['git_commit']!=PRODUCER or not doc['results']['complete']):
            raise ValueError('invalid replay')
        for row,ref in zip(doc['results']['rows'],parent['results']['rows'],strict=True):
            x, = row['records']
            old, = ref['records']
            key = x['site'],cfg['pair414']
            if key in prepared or x['site']!=old['site'] or row['galaxy']!=ref['galaxy']:
                raise ValueError('wrong disk')
            for a,b in zip(x['exposures'],old['exposures'],strict=True):
                if (any(a[k]!=b[k] for k in ('key','normals')) or set(a['cells'])!=set(G.CELLS)):
                    raise ValueError('wrong draw or cells')
                variance.append(a['variance_max_difference'])
                for code,f in zip(('CC','II'),b['filters'],strict=True):
                    for k in ('q','energy'):
                        v,w = a['cells'][code][k],f['joint'][k]
                        D.B.D.check(v,w)
                        errors.append(abs(np.asarray(v)-w).max())
            z = average(x['exposures'])
            for code,o in zip(('CC','II'),R.average(old['exposures'])[0].transpose(1,0,2),strict=True):
                R.close(z[G.CELLS.index(code)],o)
            prepared[key] = maps(z)
    if not np.isfinite(variance).all() or min(variance)<0:
        raise ValueError('invalid variance change')
    return prepared,variance,max(errors)


def inputs():
    prepared,variance,error = prepare()
    rows,ref = V.inputs()
    planes = {}
    for r in rows:
        r['scores'],r['terms'],r['positions'] = {},{},{}
        for name in PAIRS:
            site,j = r['site'],r['j']
            x,terms = prepared.pop((site,name))
            pos = {k:F.position(y,r) for k,y in x.items()}
            r['scores'][name],r['terms'][name],r['positions'][name] = x,terms,pos
            ctrl,old = F.maps(R.average(r['cross'][name])[0])
            for code,(h,m,c) in terms.items():
                R.close(c,ctrl)
                matched = code[1]==code[2]
                if matched:
                    R.P.Q.check_order(x[code],old[code[:2]])
                    R.P.Q.check_order(h,old['H'+code[1]])
                for clear in (False,True):
                    key = site,name,code,clear
                    a = list(B.constraints(h,m,c,j,clear,f'{site} {name}'))
                    if matched and a!=ref[key]:
                        raise ValueError('changed D-418 constraints')
                    for u,k in [(0,'H'+code[1:]),(1,code)]:
                        gap = pos[k]['gap']
                        if clear:
                            gap = min(gap,x[k][j]-u*c.max())
                        R.close(min(float(i+u*s) for i,s,_ in a),gap)
                    planes[key] = a
    if prepared:
        raise ValueError('unused disks')
    return rows,planes,variance,error

def metrics(x,j):
    """Reopen every trial including the zero alternative for each map."""
    if x.ndim!=2 or len(x)!=4 or not 0<=j<x.shape[1] or not np.isfinite(x).all():
        raise ValueError('bad score grid')
    gaps = x[:,j]-np.maximum(0.,np.delete(x,j,axis=1).max(axis=1))
    v = R.P.Q.effects(gaps)
    R.close(v[0]+v[3],gaps[3]-gaps[0])
    R.close(v[1]+v[2],gaps[3]-gaps[0])
    return np.stack([v,abs(v),R.P.Q.pair_rms(x)**2])


def larger(t,w):
    if np.isclose(t,w,rtol=1e-7,atol=1e-7):
        return '?'
    return 'T' if t>w else 'W'


def winners(v):
    # T first, W first, and order averaged
    return ''.join(larger(v[i],v[j]) for i,j in ((0,3),(1,2),(5,6)))


def aggregate(rows,p):
    items = []
    for r in rows:
        values = [metrics(np.stack([r['scores'][name][p+c] for c in G.CELLS]),r['j'])
                  for name in PAIRS]
        items.append((r['galaxy'],values))
    mean,mag,rms2 = R.pooled(items)
    return mean,mag,np.sqrt(rms2)


def effects_table(rows):
    table('Switch effects','T changes pattern and W changes weighting from I to C. '
          'Signed means use nearest minus strongest other trial or zero. Positive helps. '
          'Abs takes the magnitude after averaging paths within a pair. Int is T second '
          'minus T first. Grid RMS uses all distinct trial differences excluding zero. '
          'Average pairs per disk, disks per galaxy and galaxies equally, before rooting '
          'for RMS. For each lead code read T first path, W first path, then averaged '
          'effects. ? means unresolved at replay tolerance.',
          ['Group','Drop','Prediction','T','W','Int','Abs T','Abs W','Abs Int',
           'Abs T first','Abs W second','Abs T second','Abs W first','Gap lead',
           'Grid T','Grid W','Grid lead','T first','W second','T second','W first'])
    summary = []
    for label,sub in R.P.Q.strata(rows):
        for p in 'ICH':
            leads = [set(),set()]
            for omit in [None,*sorted({r['galaxy'] for r in sub})]:
                v,a,g = aggregate([r for r in sub if r['galaxy']!=omit],p)
                for s,vals in zip(leads,(a,g)):
                    s.update(winners(vals))
                line(label,omit if omit is not None else 'none',p,
                     *map(fmt,[*v[5:],v[4],*a[5:],a[4],a[0],a[3],a[1],a[2]]),
                     winners(a),*map(fmt,g[5:]),winners(g),*map(fmt,[v[0],v[3],v[1],v[2]]))
            summary.append((label,p,*[next(iter(s)) if len(s)==1 and '?' not in s
                                      else 'mixed' for s in leads]))
    table('Stable magnitude leads','Require agreement across both orders, the order '
          'average and all galaxy omissions. A large effect can move the wrong way.',
          ['Group','Prediction','Nearest gap','Grid RMS'])
    for row in summary:
        line(*row)

    table('Individual switch effects','Each row averages the two pairs at one disk. '
          'RMS uses the mean square over pairs and trial differences.',
          ['Disk','Prediction','T first','W second','T second','W first','T','W','Int',
           'Abs T','Abs W','Grid T','Grid W'])
    for r in rows:
        for p in 'ICH':
            v,a,g = aggregate([r],p)
            line(r['site'],p,*map(fmt,[v[0],v[3],v[1],v[2],*v[5:],v[4],*a[5:],*g[5:]]))


def location_table(rows):
    table('Reopened searches','Nearest requires a unique positive peak. Repeat requires '
          'both pairs in a disk. Clear also beats the maximum matched control and zero. '
          'H isolates direct injected light and has no control comparison. Other columns '
          'count pairs, including ties for a positive maximum and missing positive peaks.',
          ['Group','Map','Nearest','Repeat','Region','Clear','Tied','None','Mean gap'])
    for group,sub in R.P.Q.strata(rows):
        for code in CODES+DIRECT:
            values = [(r,n,r['positions'][n][code]) for r in sub for n in PAIRS]
            counts = [len(R.P.V.positive_peaks(r['scores'][n][code])) for r,n,_ in values]
            gaps = [(r['galaxy'],[r['positions'][n][code]['gap'] for n in PAIRS]) for r in sub]
            line(group,code,ratio(v['near'] for _,_,v in values),
                 ratio(all(r['positions'][n][code]['near'] for n in PAIRS) for r in sub),
                 ratio(v['region'] for _,_,v in values),
                 ratio(v['near'] and R.L.cmp(r['scores'][n][code][r['j']],
                       max(0.,r['terms'][n][code][2].max()))=='+' for r,n,v in values)
                 if code in CODES else 'N/A',
                 ratio(k>1 for k in counts),ratio(k==0 for k in counts),fmt(R.pooled(gaps)))


def conflicts(rows,planes):
    table('Rivals on the prespecified disk','Nearest gap to each rival equals the '
          'direct intercept plus the retained smooth fraction times the slope.',
          ['Disk','Pair','Nearest','Map','Rival','Intercept','Slope','Full gap'])
    r, = [r for r in rows if r['site']=='135499/114']
    j = r['j']
    for name in PAIRS:
        for code,(h,m,c) in r['terms'][name].items():
            for k in (29,23):
                a,b = h[j]-h[k],m[j]-m[k]
                line(r['site'],name,j,code,k,fmt(a),fmt(b),fmt(a+b))
    table('Residual limits','Same retained fraction throughout each row. Nearest must '
          'beat all rivals and zero. Clear additionally beats every control trial scaled '
          'by that fraction. Intervals use strict inequalities with rounded endpoints. '
          'LP checks the best achievable minimum gap separately. No fraction was fitted.',
          ['Group','Pairs','Map','Nearest interval','LP','Best gap','Clear interval',
           'LP','Best gap','Clear lower source','Clear upper source','Constant blocker'])
    for label,sites,names in V.groups(rows):
        for code in CODES:
            nearest,clear = [B.bound_row([item for site in sites for n in names
                             for item in planes[site,n,code,flag]]) for flag in (False,True)]
            line(label,''.join(names),code,*nearest[:3],*clear[:3],clear[4],clear[6],clear[7])


def report():
    rows,planes,variance,error = inputs()
    print('# D-419 · Pattern or pixel weighting?\n')
    print('[Protocol](../research/P6_arc_lens_factors.md) · '
          '[Prior bounds](P6_arc_lens_conflict.md)\n')
    print('Previously examined simulations with noisy exterior fits and clean hidden '
          'targets. Letters give prediction, transferred pattern and pixel weighting, '
          'in that order. I uses the injected fit and C the matched no-halo fit. '
          'H omits the smooth residual. Hybrids use simulation information. '
          'Disks and pairs overlap in information. Counts are descriptive.\n')
    print(f'{len(rows)} disks, {len(set(r["galaxy"] for r in rows))} galaxies. '
          f'Maximum absolute discrepancy from original projections and energies {error:.6g}. '
          f'Maximum absolute fitted hidden-pixel variance difference between twins {max(variance):.6g} '
          f'with a nonzero difference in {ratio(v>0 for v in variance)} draws.\n')
    location_table(rows)
    effects_table(rows)
    conflicts(rows,planes)
    table('All individual maps','The control uses the C prediction and CC filter '
          'without injection. Rivals include the zero alternative.',
          ['Disk','Nearby','Pair','Nearest','Map','Peak','Rivals','Gap','Control peak',
           'Control maximum'])
    for r in rows:
        for n in PAIRS:
            c = r['terms'][n]['CCC'][2]
            for code in CODES+DIRECT:
                v = r['positions'][n][code]
                line(r['site'],r['near'],n,r['j'],code,v['leader'],v['rivals'],fmt(v['gap']),
                     R.P.code(c) if code in CODES else 'N/A',
                     fmt(max(0.,c.max())) if code in CODES else 'N/A')


if __name__=='__main__':
    report()
