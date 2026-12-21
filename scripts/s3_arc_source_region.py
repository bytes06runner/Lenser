"""D-401. Geometry of the common retained-error region in D-400."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_source_feasibility as F

R, W, P = F.R, F.W, F.P
line,fmt = W.line,W.fmt


def polygon(gaps):
    points = np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
    for a,b,c in gaps.T:
        d = a+points@[b,c]
        if np.all(d>=0):
            continue
        if np.all(d<0):
            return np.empty((0,2))
        keep = []
        for i,q in enumerate(points):
            p = points[i-1]
            if (d[i-1]<0)!=(d[i]<0):
                keep.append(p+(q-p)*d[i-1]/(d[i-1]-d[i]))
            if d[i]>=0:
                keep.append(q)
        points = np.stack(keep)
    return points


def area(points):
    x,y = points.T
    return .5*abs(x@np.roll(y,1)-y@np.roll(x,1))


def inspect(gaps):
    value,_ = F.bounds(gaps,'Both')
    diagonal,_ = P.game(F.CORNERS[[0,-1]]@gaps)
    poly = polygon(gaps)
    reverse = polygon(gaps[:,::-1])
    size = area(poly)
    np.testing.assert_allclose(size,area(reverse),atol=1e-12,rtol=1e-9)
    if abs(value)<=P.EPS:
        raise ValueError('unresolved optimum')
    if value<0:
        if poly.size or reverse.size:
            raise ValueError('inconsistent emptiness')
        return value,diagonal,None
    if not size>0:
        raise ValueError('missing feasible polygon')
    for fn in (np.min,np.max):
        np.testing.assert_allclose(fn(poly,axis=0),fn(reverse,axis=0),atol=1e-10,rtol=0)
    edges = np.column_stack([gaps,[[0.,1.,0.,1.],[1.,-1.,0.,0.],[0.,0.,1.,-1.]]])
    cost = np.abs(edges[1:]).sum(axis=0)
    fit = linprog([0.,0.,-1.],A_ub=np.column_stack([-edges[1:].T,cost]),
                  b_ub=edges[0],bounds=(0.,1.),method='highs')
    if not fit.success or fit.x[2]<=0:
        raise ValueError('missing robust center')
    u,v,r = fit.x
    for point in (np.r_[1.,u,v],np.r_[1.,poly.mean(axis=0)]):
        if np.min(point@edges)<=0:
            raise ValueError('center failed')
    corners = np.array([u,v])+r*(2*F.CORNERS[:,1:]-1)
    if (edges[0]+corners@edges[1:]).min() < -1e-9:
        raise ValueError('invalid inscribed square')
    return value,diagonal,(poly,size,fit.x)


def verify(center,cases):
    u,v,_ = center
    for signal,j,ctrls,sign in cases:
        def score(terms):
            q,s,n,c = terms[[1,0,2,3]]
            return R.X.A.profile(q+u*s+sign*v*n,-2*c)
        values = score(signal)
        control = max(score(t).max() for t in ctrls)
        if W.peaks(values,range(len(values)))!=[j] or values[j]<=max(control,0.):
            raise ValueError('witness failed on full grid')


def records():
    rows = R.D.read_results(R.C.PATH)['results']['rows']
    inputs = {}
    for row in rows:
        z, = row['records']
        for arm,cells in z['scores'].items():
            inputs[f"{row['galaxy']}/{z['site']}",row['scene'],arm] = np.mean(
                [cell['terms'] for cell in cells],axis=0)
    previous = {(site,arm):full for site,_,arm,(_,full,_) in F.records()}
    nearby = {r['label']:r['j'] for r in R.records() if r['near']}
    for arm in R.C.ARMS:
        controls = {label:t for (label,i,a),t in inputs.items() if i==0 and a==arm}
        def normalize(t):
            return t[[1,0,2]]/np.sqrt(-2*t[-1])
        for name in ('Paired','All','All and reflected'):
            cases,blocks = [],[]
            for label,j in nearby.items():
                raw = inputs[label,1,arm]
                x = normalize(raw)
                group = [controls[label]] if name=='Paired' else list(controls.values())
                y = np.hstack([normalize(t) for t in group])
                np.testing.assert_array_equal(y[0],0.)
                block = np.column_stack([x[:,j],x[:,[j]]-np.delete(x,j,axis=1),x[:,[j]]-y])
                if name=='Paired':
                    np.testing.assert_allclose(block,previous[label,arm],rtol=1e-12,atol=1e-12)
                for sign in ((1,-1) if name=='All and reflected' else (1,)):
                    blocks.append(block*np.array([[1],[1],[sign]]))
                    cases.append((raw,j,group,sign))
            value,diagonal,result = inspect(np.hstack(blocks))
            if result is not None:
                verify(result[-1],cases)
            yield arm,name,value,diagonal,result


def report(rows):
    print('# D-401 · How narrow is the shared feasible region?\n')
    print('[Design](../research/P6_arc_source_region.md) · [Previous bound](P6_arc_source_feasibility.md) · '
          '[Archive](../../results/p6/s3_arc_source_cubic_v1.json)\n')
    print('Same retained fractions for all nearby injections. All compares each to every '
          'control grid. Reflected additionally requires success with the opposite direct noise '
          'term at those same fractions. The diagonal forces equal fractions. Positive gap '
          'means feasible. Area is a fraction of the unit square. Ranges and radius are '
          'limits and may include ties at the boundary. This is geometry under supplied '
          'truth and frozen fits. It gives no probability or exposure-time estimate.\n')
    line('Basis','Controls','Best gap','Diagonal','Smooth range','Noise range','Area','Radius','Center smooth','Center noise')
    line('---','---',*(['---:']*8))
    for arm,name,value,diag,result in rows:
        fields = ['N/A','N/A','0','N/A','N/A','N/A']
        if result is not None:
            poly,size,(u,v,r) = result
            fields = [f'{fmt(p.min())} to {fmt(p.max())}' for p in poly.T]+[fmt(x) for x in (size,r,u,v)]
        line(arm,name,fmt(value),fmt(diag),*fields)


if __name__=='__main__':
    report(list(records()))
