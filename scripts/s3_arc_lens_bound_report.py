"""D-417. Strict residual tolerance on matched clean-target development maps."""
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_freeze_report as F

C, fmt, line, table = F.C, F.fmt, F.line, F.table
MODES = ('II','CC')
TOL = 1e-7


def exact(x):
    return Fraction.from_float(float(x))


def constraints(h,m,c,j,clear,tag):
    if (h.ndim!=1 or len(h)<2 or h.shape!=m.shape or h.shape!=c.shape or
            not 0<=j<len(h) or not np.isfinite([h,m,c]).all()):
        raise ValueError('invalid map')
    a,b = exact(h[j]),exact(m[j])
    yield a,b,tag+' zero'
    for k in range(len(h)):
        if k!=j:
            yield a-exact(h[k]),b-exact(m[k]),f'{tag} rival {k}'
        if clear:
            yield a,b-exact(c[k]),f'{tag} control {k}'


def intersect(planes):
    """Return exact bounds. Each plane excludes equality, even at domain edges."""
    lo,hi = Fraction(0),Fraction(1)
    left,right,bad = [],[],[]
    for a,b,name in planes:
        if not b:
            if a<=0:
                bad.append(name)
            continue
        edge = -a/b
        if b>0 and edge>=lo:
            if edge>lo:
                left = []
            lo = edge
            left.append(name)
        if b<0 and edge<=hi:
            if edge<hi:
                right = []
            hi = edge
            right.append(name)
    if not planes:
        raise ValueError('empty constraints')
    return lo, hi, left, right, bad


def verify(planes, interval):
    """Maximize t subject to t <= a+b*u. Check both a witness and a dual bound."""
    a,b = np.array([(float(v),float(w)) for v,w,_ in planes]).T
    res = linprog([0.,-1.],A_ub=np.column_stack([-b,np.ones_like(b)]),b_ub=a,
                  bounds=[(0.,1.),(None,None)],method='highs-ds',
                  options={'primal_feasibility_tolerance':1e-10,
                           'dual_feasibility_tolerance':1e-10})
    if not res.success:
        raise ValueError(res.message)
    u,t = res.x
    weights = np.maximum(0.,-res.ineqlin.marginals)
    if not weights.sum()>0 or not -1e-10<=u<=1+1e-10:
        raise ValueError('invalid optimization')
    weights /= weights.sum()
    lower = np.min(a+np.clip(u,0.,1.)*b)
    upper = weights@a + max(0.,weights@b)
    np.testing.assert_allclose([lower,upper],t,atol=1e-8,rtol=1e-9)
    lo,hi,_,_,bad = interval
    feasible = not bad and lo<hi
    if feasible:
        mid = (lo+hi)/2
        if min(x+y*mid for x,y,_ in planes)<=0:
            raise ValueError('invalid interior')
    if lower>TOL and upper>TOL:
        verdict = 'yes'
    elif upper < -TOL and lower < -TOL:
        verdict = 'no'
    else:
        verdict = 'unresolved'
    if verdict!='unresolved' and (verdict=='yes')!=feasible:
        raise ValueError('contradictory margin')
    return verdict,t


def inputs():
    # Preserve the D-416 order, using raw M instead of differencing rounded scores.
    prepared = F.build()
    rows = C.read()
    index = {}
    for r in rows:
        C.replay(r)
        for name in C.L.PAIRS:
            ctrl,x = prepared.pop((r['site'],name))
            v,top = F.replay(r,name,(ctrl,x))
            z = C.average(r['cross'][name])[0]
            for i,k in enumerate(('CC','II')):
                h,m = z[2,i],z[i,i]
                j = r['j']
                C.close(h+m,x[k])
                C.close(h,x['H'+k[0]])
                tag = f"{r['site']} {name}"
                for clear in (False,True):
                    planes = list(constraints(h,m,ctrl,j,clear,tag))
                    for u,endpoint in [(0,'H'+k[0]),(1,k)]:
                        gap = v[endpoint]['gap']
                        if clear:
                            gap = min(gap,x[endpoint][j]-u*top)
                        C.close(min(float(a+u*b) for a,b,_ in planes),gap)
                        win = v[k]['above'] if u and clear else v[endpoint]['near']
                        if abs(gap)>TOL and bool(win)!=(gap>0):
                            raise ValueError('endpoint mismatch')
                    index[r['site'],name,k,clear] = planes
    if prepared:
        raise ValueError('unmatched site')
    return rows,index


def bound_row(planes):
    iv = intersect(planes)
    lo,hi,left,right,bad = iv
    verdict,t = verify(planes,iv)
    limits = ('(' if left else '[')+fmt(float(lo))+', '+fmt(float(hi))+(')' if right else ']')
    return ('empty' if bad or lo>=hi else limits,verdict,fmt(t),
            fmt(float(lo)),', '.join(left) or 'domain',fmt(float(hi)),
            ', '.join(right) or 'domain',', '.join(bad) or 'none')


def report(rows,index):
    print('# D-417 · How much smooth error can remain?\n')
    print('[Protocol](../research/P6_arc_lens_bound.md) · [Map definitions](P6_arc_lens_freeze.md)\n')
    print('Development simulations. II uses the original injected fit and CC the no-halo '
          'fit. Zero removes the smooth score completely. One retains all of it. '
          'Halo scores and filters stay fixed. A matched control receives the same factor. '
          'Nearest tests positivity and every rival. Clear also beats the control maximum.\n')
    def section(title, note, groups):
        table(title,note+' Open endpoints exclude ties. Bounds are displayed rounded. '
              'Best gap is the maximum of the smallest signed gap. LP is unresolved '
              'within 1e-7 of zero. A constant blocker rules out every fraction.',
              ['Group','Pairs','Fit','Rule','Interval','LP','Best gap','Lower','Lower source',
               'Upper','Upper source','Constant blocker'])
        for group,sites,names in groups:
            for k in MODES:
                for clear in (False,True):
                    planes = [p for site in sites for name in names for p in index[site,name,k,clear]]
                    line(group,','.join(names),k,'Clear' if clear else 'Nearest',*bound_row(planes))
    near = [r for r in rows if r['near']]
    groups = [('Nearby',[r['site'] for r in near],C.L.PAIRS)]
    for g in sorted({r['galaxy'] for r in near}):
        groups.append((f'Omit {g}',[r['site'] for r in near if r['galaxy']!=g],C.L.PAIRS))
    section('Shared fraction','All included sites and pairs must succeed together.',groups)
    section('Both pairs per disk','The same fraction must work in both directions.',
            [(r['site'],[r['site']],C.L.PAIRS) for r in rows])
    section('Individual pairs','These intervals can differ between repeats.',
            [(r['site'],[r['site']],[n]) for r in rows for n in C.L.PAIRS])


if __name__ == '__main__':
    report(*inputs())
