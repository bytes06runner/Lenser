"""D-356. Exact comparisons of the stored terms, with all fits held fixed."""
from fractions import Fraction as Q
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_spline_report as P


def margins(row,nearest):
    smooth,signal,noise = row['terms']
    values = [(Q(s)-Q(e)/2,Q(m),Q(n)) for s,e,m,n in
              zip(signal,row['energy'],smooth,noise,strict=True)]
    if not 0<=nearest<len(values) or len(values)<2:
        raise ValueError('invalid comparison')
    return [tuple(a-b for a,b in zip(values[nearest],v,strict=True))
            for i,v in enumerate(values) if i!=nearest]


def gap(line,point):
    c,u,v = line
    return c+u*point[0]+v*point[1]


def wins(lines,point):
    return all(gap(row,point)>0 for row in lines)


def interval(lines,start,end):
    lo,hi = Q(0),Q(1)
    for line in lines:
        a = Q(gap(line,start))
        b = gap(line,end)-a
        if b>0:
            lo = max(lo,-a/b)
        elif b<0:
            hi = min(hi,-a/b)
        elif a<=0:
            return None
        if hi<=lo:
            return None
    return lo,hi


def feasible(lines):
    poly = [(Q(x),Q(y)) for x,y in [(0,0),(1,0),(1,1),(0,1)]]
    for line in lines:
        updated = []
        for a,b in zip(poly,poly[1:]+poly[:1],strict=True):
            u,v = gap(line,a),gap(line,b)
            if u>=0:
                updated.append(a)
            if u*v<0:
                updated.append(tuple(x+u*(y-x)/(u-v) for x,y in zip(a,b,strict=True)))
        if not updated:
            return False
        poly = updated
    return wins(lines,tuple(sum(z)/len(poly) for z in zip(*poly,strict=True)))


def inspect(lines):
    corners = [wins(lines,p) for p in ((0,0),(0,1),(1,0),(1,1))]
    paths = [interval(lines,p,(1,1)) for p in ((0,1),(1,0),(0,0))]
    any_scale = feasible(lines)
    if (any(corners) or any(paths)) and not any_scale:
        raise ValueError('missed feasible solution')
    return [*corners,*(p is not None for p in paths),any_scale], paths[2][1] if corners[0] else None


def main():
    pairs,tol = P.read()
    rows = {}
    for key,pair in pairs.items():
        z,grid,xy = pair[1]
        d = np.linalg.norm(grid-xy,axis=1)
        if d[0]>tol:
            continue
        if (d==d.min()).sum()!=1:
            raise ValueError('ambiguous nearest trial')
        rows[key] = {k:margins(v,int(d.argmin())) for k,v in z['maps'].items()}
    if not rows:
        raise ValueError('no eligible views')
    print('# Can reducing reconstruction error alone rescue the nearest peak?\n')
    print('D-356 · [Archived terms](../../results/p6/'+P.S.PATH.name+') · '
          '[Derivation](../research/P6_arc_response.md)\n')
    print('Counts require a unique win by the nearest trial. First columns name the errors left in place. '
          'The last columns allow any retained fraction from zero through one, separately in each view. '
          'Reducing just one term keeps the other at full strength. Simulated components only.\n')
    print('Method | Neither | Noise only | Smooth only | Both | Reduce smooth | Reduce noise | Reduce equally | Reduce independently')
    print('---|---:|---:|---:|---:|---:|---:|---:|---:')
    details,common = [],[]
    for k in P.S.ARMS:
        flags = []
        combined = []
        for (g,s,site),item in rows.items():
            lines = item[k]
            tests,radius = inspect(lines)
            flags.append(tests)
            combined.extend(lines)
            radius = 'no margin' if radius is None else f'{float(radius):.6g}'
            details.append(f"{g} | {'AB'[s]} | {site} | {k} | {radius}")
        common.append((k,inspect(combined)[0][4:]))
        print(k,*(f'{sum(q)}/{len(q)}' for q in zip(*flags,strict=True)),sep=' | ')
    print('\n## Can shared fractions work in every view?\n')
    print('Method | Reduce smooth | Reduce noise | Reduce equally | Reduce independently')
    print('---|---|---|---|---')
    for k,tests in common:
        print(k,*('yes' if t else 'no' for t in tests),sep=' | ')
    print('\n## Equal scaling from zero\n')
    print('Largest retained fraction before the first tie, rounded. No margin means the nearest trial '
          'already fails to win uniquely with both errors removed. These are score terms, not exposure times.\n')
    print('Galaxy | Stream | Site | Method | Supremum retained')
    print('---|---|---:|---|---:')
    print(*details,sep='\n')


if __name__=='__main__':
    main()
