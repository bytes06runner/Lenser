"""D-400. Bounds on joint and separate suppression of two signed residual terms."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_source_residuals as Z

R, W = Z.R, Z.W
P = R.F.P
fmt,line = W.fmt,W.line
CORNERS = np.array([[1.,0.,0.],[1.,1.,0.],[1.,0.,1.],[1.,1.,1.]])
DOMAINS = {'Both':[0,1,2,3], 'Smooth':[2,3], 'Noise':[1,3]}


def bounds(gaps,domain):
    if gaps.ndim!=2 or gaps.shape[0]!=3 or not gaps.shape[1] or not np.isfinite(gaps).all():
        raise ValueError('invalid inequalities')
    vertices = CORNERS[DOMAINS[domain]]
    payoffs = vertices@gaps
    lo,hi = P.game(payoffs)
    limits = list(zip(vertices.min(axis=0)[1:],vertices.max(axis=0)[1:],strict=True))
    res = linprog([0.,0.,-1.],A_ub=np.column_stack([-gaps[1:].T,np.ones(gaps.shape[1])]),
                  b_ub=gaps[0],bounds=limits+[(None,None)],method='highs',
                  options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    if not res.success:
        raise ValueError(res.message)
    u,v,t = res.x
    w = np.array([(1-u)*(1-v),u*(1-v),(1-u)*v,u*v])
    if w.min() < -1e-9:
        raise ValueError('outside retention square')
    np.testing.assert_allclose(w@CORNERS,[1.,u,v],atol=1e-10,rtol=0)
    np.testing.assert_allclose([lo,hi,(w@CORNERS@gaps).min()],t,atol=P.EPS,rtol=0)
    if payoffs.min(axis=1).max()>lo+P.EPS or payoffs.max(axis=0).min()<hi-P.EPS:
        raise ValueError('bad corner bound')
    return t,np.flatnonzero(payoffs.max(axis=0)<-P.EPS)


def limit(gaps):
    """Supremum of equal fractions continuously feasible from the isolated signal."""
    if gaps[0].min()<=P.EPS:
        return None
    slope = gaps[1:].sum(axis=0)
    falling = slope<0
    return min(1.,np.min(-gaps[0,falling]/slope[falling],initial=1.))


def compare(site,arm,pair,control,j):
    a,b = (Z.separate(cells,j) for cells in (pair,control))
    np.testing.assert_array_equal(b['normed'][0],0.)
    x,y = a['normed'],b['normed']
    rivals = [k for k in range(x.shape[1]) if k!=j]
    local = np.column_stack([x[:,j],x[:,[j]]-x[:,rivals]])
    full = np.column_stack([local,x[:,[j]]-y])
    labels = ['null']+[f'trial {k}' for k in rivals]+[f'control {k}' for k in range(y.shape[1])]
    for idx,c in enumerate(CORNERS):
        for z,data in ((x,a),(y,b)):
            np.testing.assert_allclose(.5*(c@z).clip(min=0)**2,data['maps'][idx],atol=1e-8,rtol=1e-8)
        for g,threshold in ((local,0.),(full,b['maps'][idx].max())):
            gap = (c@g).min()
            win = a['winners'][idx]==[j] and a['maps'][idx,j]>threshold
            if abs(gap)>P.EPS and (gap>0)!=win:
                raise ValueError('corner equivalence failed')
    return local,full,[f'{site} {t}' for t in labels]


def records():
    pairs = {}
    for row in R.D.read_results(R.C.PATH)['results']['rows']:
        z, = row['records']
        pairs[f"{row['galaxy']}/{z['site']}",row['scene']] = z['scores']
    combined = {a:[] for a in R.C.ARMS}
    for r in R.records():
        label = r['label']
        a,b = [pairs.pop((label,i)) for i in (1,0)]
        for arm in R.C.ARMS:
            data = compare(label,arm,a[arm],b[arm],r['j'])
            yield label,r['near'],arm,data
            if r['near']:
                combined[arm].append(data)
    if pairs:
        raise ValueError('unmatched data')
    for arm,group in combined.items():
        local,full,names = zip(*group,strict=True)
        yield 'Nearby together',True,arm,(np.hstack(local),np.hstack(full),sum(names,[]))


def report(rows):
    print('# D-400 · Can scaling down errors restore a clear nearest win?\n')
    print('[Plan](../research/P6_arc_source_feasibility.md) · [Archive](../../results/p6/s3_arc_source_cubic_v1.json) · '
          '[Endpoints](P6_arc_source_residuals.md)\n')
    print('Each optimum is a gap in normalized linear response. Positive permits a win, '
          f'negative excludes one, and magnitudes up to {P.EPS:g} are unresolved. '
          'Local includes rivals and zero. Clear adds all matched control positions. '
          'Smooth only and Noise only require a clear win with the other error unchanged. '
          'Together requires the same two fractions across nearby sites. Equal limit is '
          'the supremum of simultaneous equal fractions continuously clear from zero, '
          'N/A when the isolated response fails or is unresolved. The endpoint need not win. '
          'Blockers count individual constraints strictly violated throughout the square. '
          'This is an idealized bound with known signal and frozen fits.\n')
    line('Site','Nearby','Basis','Local','Clear','Smooth only','Noise only','Equal limit','Blockers','First blocker')
    line('---','---','---',*(['---:']*6),'---')
    for label,near,arm,(local,full,names) in rows:
        t,b = bounds(full,'Both')
        line(label,near,arm,fmt(bounds(local,'Both')[0]),fmt(t),
             fmt(bounds(full,'Smooth')[0]),fmt(bounds(full,'Noise')[0]),fmt(limit(full)),
             len(b),names[b[0]] if len(b) else 'none')


if __name__=='__main__':
    report(list(records()))
