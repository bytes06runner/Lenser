"""D-402. Compare frozen exterior warnings with measured D-398 maps."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_exterior_warning as E

R, D = E.R, E.D
W, line, fmt, count = R.W, R.line, R.fmt, R.count
compare = W.I.compare
PIN = 'd625bbdbaea074e910cb5e134e1e3309ab4e7ce3'


def positive_peaks(x):
    if x.ndim!=1 or not len(x) or not np.isfinite(x).all():
        raise ValueError('invalid peak map')
    return W.peaks(x,range(len(x))) if compare(x.max(),0.)=='+' else []


def flag(b):
    ks = positive_peaks(b)
    return ks[0] if len(ks)==1 else None


def concordance(x,y):
    if x.ndim!=1 or x.shape!=y.shape or len(x)<2 or not np.isfinite([x,y]).all():
        raise ValueError('invalid grid')
    i,j = np.triu_indices(len(x),1)
    def sign(z):
        return np.array([{'+':1,'-':-1,'tie':0}[compare(a,b)] for a,b in zip(z[i],z[j],strict=True)])
    return float(np.mean(sign(x)*sign(y)))


def inspect(cells,warning,scene):
    q,e,b = [np.asarray(warning[k]) for k in ('projection','energy','warning')]
    np.testing.assert_allclose(E.standardize(q,e),b,rtol=1e-12,atol=1e-12)
    terms = np.array([m['terms'] for m in cells])
    np.testing.assert_allclose(-2*terms[:,-1],e,rtol=1e-7,atol=1e-7)
    smooth,signal,noise = terms[:,:3].mean(axis=0)/np.sqrt(e.mean(axis=0))
    if not scene:
        np.testing.assert_array_equal(signal,0.)
    total = smooth+signal+noise
    profile = R.F.measured(cells)
    np.testing.assert_allclose(profile,.5*total.clip(min=0)**2,atol=1e-7,rtol=1e-7)
    return dict(b=b,flag=flag(b),smooth=smooth,noise=noise,signal=signal,total=total,
                profile=profile,peaks=positive_peaks(profile),
                smooth_tau=concordance(b,smooth),total_tau=concordance(b,total))


def records():
    _,seed,_ = R.X.S.R.J.load()
    rows = R.X.S.pinned(E,PIN,seed)
    original = R.X.S.pinned(E.C,R.PIN,seed)
    cfg = D.B.D.archive(D.read_results(E.PATH),E.__file__,seed)
    if cfg['cubic_parent']!=D.file_sha256(E.C.PATH):
        raise ValueError('wrong reference')
    sites = {r['label']:r for r in R.records()}
    coords = {r['label']:r for r in R.F.P.observations() if r['start']=='A'}
    pairs = {}
    for row,ref in zip(rows,original,strict=True):
        z, = row['records']
        w, = ref['records']
        if (any(row[k]!=ref[k] for k in ('galaxy','scene','digests')) or
                any(z[k]!=w[k] for k in ('site','identity','mean')) or set(z['arms'])!=set(E.C.ARMS)):
            raise ValueError('mismatched scenes')
        label = f"{row['galaxy']}/{z['site']}"
        scene = row['scene']
        if (label,scene) in pairs:
            raise ValueError('duplicate')
        pairs[label,scene] = {a:inspect(w['scores'][a],z['arms'][a],scene) for a in E.C.ARMS}
    for label,ref in sites.items():
        control,injected = [pairs.pop((label,i)) for i in (0,1)]
        j,d,tol = ref['j'],coords.pop(label)['d'],ref['tol']
        if j!=int(d.argmin()):
            raise ValueError('nearest mismatch')
        for a in E.C.ARMS:
            u,v = control[a],injected[a]
            old = ref[a]['Profile']
            winners = W.peaks(v['profile'],range(len(d)))
            if winners!=old['winners'] or len(d)!=len(u['b']):
                raise ValueError('winner mismatch')
            np.testing.assert_allclose(u['profile'].max(),old['control'],rtol=1e-8,atol=1e-8)
            v.update(winners=winners,eligible=any(d[k]<=tol for k in winners),
                     in_radius=v['flag'] is not None and bool(d[v['flag']]<=tol),
                     hit=v['flag']==j,
                     veto=v['flag'] in [k for k in winners if d[k]<=tol],
                     rise=compare(v['b'][j],u['b'][j])=='+')
        yield dict(site=label,near=ref['near'],j=j,control=control,injected=injected)
    if coords or pairs:
        raise ValueError('missing cases')


def screen(rows,a):
    u = [r['control'][a] for r in rows]
    v = [r['injected'][a] for r in rows]
    positive = [x for x in u if x['peaks']]
    negative = [x for x in u if not x['peaks']]
    good = [[x['peaks']==[x['flag']] for x in positive],
            [x['smooth_tau']>0 for x in u],[x['total_tau']>0 for x in u]]
    bad = [[x['flag'] is not None for x in negative],
           *[[x[k] for x in v] for k in ('hit','veto','rise')]]
    ok = bool(positive) and all(map(all,good)) and not any(map(any,bad))
    return good+bad,ok


def show(i):
    return 'none' if i is None else str(i)


def report(rows):
    print('# D-402 · Can visible arcs warn us about misleading halo peaks?\n')
    print('[Protocol](../research/P6_arc_exterior_warning.md) · [Warnings](../../results/p6/s3_arc_exterior_warning_v1.json) · '
          '[Measured maps](../../results/p6/s3_arc_source_cubic_v1.json)\n')
    print('Previously selected development disks. The warning marks the single strongest positive '
          'predicted disagreement on a disk. It changes no score. A control peak is the largest '
          'positive fitted score on a no-halo image. Neither term denotes a calibrated alarm.\n')
    line('Basis','Screen','Control hits','Smooth concordant','Observed concordant','Zero peak flagged',
         'Nearest flagged','Inside winner flagged','Warning rises at nearest')
    line('---','---',*(['---:']*7))
    for a in E.C.ARMS:
        stats,ok = screen(rows,a)
        line(a,'pass' if ok else 'fail',*[count(s) if s else 'N/A' for s in stats])
    W.title('Which injected winners could be flagged?')
    print('The screen above counts all injected disks. Here the first fraction includes only '
          'disks with at least one measured winner within the inherited tolerance. '
          'The second is an additional check for any flag within that radius, even away '
          'from a winning or nearest trial, across all injected disks.\n')
    line('Basis','Eligible winner flagged','Any flag inside radius')
    line('---','---:','---:')
    for a in E.C.ARMS:
        inj = [r['injected'][a] for r in rows]
        eligible = [v['veto'] for v in inj if v['eligible']]
        line(a,count(eligible) if eligible else 'N/A',count([v['in_radius'] for v in inj]))
    W.title('Attribution at unique positive control maxima')
    print('Dominance compares absolute magnitudes in signed projection space. '
          'The last column counts positive noise contributions at those trials.\n')
    line('Basis','Smooth larger','Smooth positive','Noise positive')
    line('---','---:','---:','---:')
    for a in E.C.ARMS:
        vals = [(u['smooth'][k],u['noise'][k]) for r in rows for u in [r['control'][a]]
                if len(u['peaks'])==1 for k in u['peaks']]
        line(a,count([abs(s)>abs(n) for s,n in vals]),count([s>0 for s,n in vals]),
             count([n>0 for s,n in vals]))
    W.title('Matched control peaks')
    print('Each row uses the indicated basis to choose the trial. Other columns evaluate '
          'the other basis at that identical trial. Signed smooth and noise projections '
          'add before clipping and squaring. Ranks start at one. Zero maxima have no '
          'positive trial. The final columns compare signed order across all trial pairs '
          'with ties contributing zero.\n')
    line('Site','Basis','Trial','Score','Smooth','Noise','Other smooth','Other noise','Warning','Rank',
         'Flag','Smooth order','Observed order')
    line('---','---',*(['---:']*11))
    for r in rows:
        u = r['control']
        for a,other in (E.C.ARMS,E.C.ARMS[::-1]):
            x,y = u[a],u[other]
            for k in x['peaks'] or [None]:
                cols = ['N/A']*6
                if k is not None:
                    rank = 1+sum(compare(z,x['b'][k])=='+' for z in x['b'])
                    cols = [fmt(v[w][k]) for v in (x,y) for w in ('smooth','noise')]+[fmt(x['b'][k]),rank]
                line(r['site'],a,show(k),fmt(x['profile'].max()),*cols,show(x['flag']),
                     fmt(x['smooth_tau']),fmt(x['total_tau']))
    W.title('Injection checks')
    print('Winner ties are listed together. Warning values are signed and use the nearest '
          'trial in each image. A positive change would reduce that signed paired contrast '
          'under subtraction. No subtraction or automatic rejection took place.\n')
    line('Site','Nearby','Basis','Nearest','Winners','Flag','Control warning','Injected warning','Change','Inside veto')
    line('---','---','---',*(['---:']*7))
    for r in rows:
        j = r['j']
        for a in E.C.ARMS:
            x = r['injected'][a]
            base = r['control'][a]['b'][j]
            line(r['site'],r['near'],a,j,W.ids(x['winners']),show(x['flag']),fmt(base),
                 fmt(x['b'][j]),fmt(x['b'][j]-base),x['veto'])


    W.title('Additional check after the screen')
    print('A single increasing cutoff needs the lowest warning at a positive control peak '
          'to exceed the highest at a protected nearest trial. Gap is lowest minus highest. '
          'The control set is unchanged in both rows. No cutoff was selected.\n')
    line('Basis','Protected trials','Control site','Lowest peak warning','Injected site','Highest nearest warning','Gap')
    line('---','---','---','---:','---','---:','---:')
    for a in E.C.ARMS:
        controls = [(r['control'][a]['b'][k],r['site']) for r in rows
                    for k in r['control'][a]['peaks']]
        lo,site = min(controls)
        for near in (False,True):
            hi,other = max((r['injected'][a]['b'][r['j']],r['site'])
                           for r in rows if r['near'] or not near)
            line(a,'Nearby' if near else 'All',site,fmt(lo),other,fmt(hi),fmt(lo-hi))


if __name__=='__main__':
    report(list(records()))
