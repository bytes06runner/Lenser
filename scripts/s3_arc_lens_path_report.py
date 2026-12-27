"""D-430. Certify nearest-location exclusions on the precision segment."""
from fractions import Fraction as Q
from itertools import product
from math import sqrt
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_pool_report as B

line,table,ratio,fmt = B.line,B.table,B.ratio,B.fmt
MAX_DEPTH = 16


def raw():
    out = {}
    for batch in range(2*yaml.safe_load(B.M.X.CONFIG.read_text())['shards']):
        src = B.J.path(batch)
        if B.D.file_sha256(src)!=B.D.B.D.committed_sha(B.PIN,str(src.relative_to(ROOT))):
            raise ValueError('modified D-429 input')
        doc = B.D.read_results(src)
        for row in doc['results']['rows']:
            if row['scene']!=1:
                continue
            z, = row['records']
            site = f"{row['galaxy']}/{z['site']}"
            for n,draws in z['pairs'].items():
                if (site,n) in out:
                    raise ValueError('duplicate injection')
                modes = []
                for mode in B.J.MODES:
                    a,b = [v[mode] for v in draws]
                    def avg(x,y):
                        return [(Q(i)+Q(j))/2 for i,j in zip(x,y,strict=True)]
                    q = avg(a['observed'],b['observed'])
                    e = avg(a['energy'],b['energy'])
                    h = avg(a['q'][1],b['q'][1])
                    if min(e)<=0:
                        raise ValueError('invalid energy')
                    modes.append(list(zip(q,e,h,strict=True)))
                out[site,n] = list(zip(*modes,strict=True))
    return out


def at(pair,a):
    return tuple(x+a*(y-x) for x,y in zip(*pair,strict=True))


def clipped_square(point):
    q,e = point
    if e<=0:
        raise ValueError('invalid energy')
    return max(q,0)**2/e


def bounds(pair):
    """Exact range of the squared positive response on a local segment."""
    (q,e),(v,f) = pair
    values = list(map(clipped_square,pair))
    high = max(values)
    if min(q,v)>0 and v!=q and f!=e:
        x = (q*(f-e)-2*(v-q)*e)/((v-q)*(f-e))
        if 0<x<1:
            values.append(clipped_square(at(pair,x)))
    return min(values),high


def verify(pair,level,lower):
    """Check the quadratic q² - level E without differentiating the ratio."""
    (q,e),(v,f) = pair
    if lower and min(q,v)<=0:
        raise ValueError('rival not strictly positive')
    if not lower:
        if max(q,v)<=0:
            return
        if min(q,v)<0:
            root = at(pair,-q/(v-q))
            pair = (root,pair[1]) if q<0 else (pair[0],root)
    (q,e),(v,f) = pair
    a,b,c = (v-q)**2,2*q*(v-q)-level*(f-e),q*q-level*e
    values = [c,a+b+c]
    if a and -2*a<b<0:
        values.append(c-b*b/(4*a))
    if (lower and min(values)<0) or (not lower and max(values)>0):
        raise ValueError('bad rational certificate')


def certify(paths,j,depth=0):
    """Return a partition of failed intervals, or a strict witness if found."""
    target = paths[j]
    _,high = bounds(target)
    if high==0:
        if any(q>0 for q,_ in target):
            raise ValueError('invalid null exclusion')
        return [('Zero',depth,None,None)]
    rivals = [(bounds(p)[0],i) for i,p in enumerate(paths) if i!=j]
    low,k = max(rivals)
    if low>high:
        verify(paths[k],low,True)
        verify(target,high,False)
        return [('Rival',depth,k,(low,high))]
    mid = [at(pair,Q(1,2)) for pair in paths]
    trial = [clipped_square(x) for x in mid]
    if trial[j]>max(v for i,v in enumerate(trial) if i!=j):
        return [('Possible',depth,None,None)]
    if depth>=MAX_DEPTH or (low==high and bounds(target)[0]==high):
        return [('Unresolved',depth,None,None)]
    children = []
    for side in (0,1):
        branch = [(p[0],m) if side==0 else (m,p[1]) for p,m in zip(paths,mid,strict=True)]
        result = certify(branch,j,depth+1)
        if any(v[0]=='Possible' for v in result):
            return result
        children.extend(result)
    return children


def result(paths,j):
    if not 0<=j<len(paths) or len(paths)<2:
        raise ValueError('invalid roster')
    for pair in paths:
        for p in pair:
            clipped_square(p)
    # Also check both endpoints for a strict win.
    for s in (0,1):
        z = [clipped_square(p[s]) for p in paths]
        if z[j]>max(v for i,v in enumerate(z) if i!=j):
            return 'Possible',[],None,None
    parts = certify(paths,j)
    if parts[0][0]=='Possible':
        return 'Possible',[],None,None
    if sum(Q(1,2**p[1]) for p in parts)!=1:
        raise ValueError('incomplete coverage')
    if any(p[0]=='Unresolved' for p in parts):
        return 'Unresolved',parts,None,None
    gaps = [p[3] for p in parts if p[0]=='Rival']
    separation = min((float(lo-hi)/(sqrt(lo)+sqrt(hi)) for lo,hi in gaps),default=None)
    close = any(B.T.change_label(sqrt(hi),sqrt(lo))!='+' for lo,hi in gaps)
    return 'Excluded',parts,separation,close if gaps else None


def report():
    products = raw()
    maps = B.read()
    rows,data = B.inputs()
    records = []
    for r,n in product(rows,B.M.PAIRS):
        j = r['j']
        key = r['site'],n
        pair = products.pop(key)
        for idx,mode in enumerate(B.J.MODES):
            q,e,h = np.array([v[idx] for v in pair],float).T
            score,components = maps[key+(mode,1)]
            B.R.P.Q.check_order(score,q/np.sqrt(e))
            B.R.close(components[0],h/np.sqrt(e))
            B.R.close(data[key][mode]['gap'],score[j]-max(0.,np.delete(score,j).max()))
        paths = [tuple((q,e) for q,e,_ in v) for v in pair]
        verdict,parts,gap,close = result(paths,j)
        direct = [(h,e) for _,e,h in pair[j]]
        drops = min(p[0] for p in direct)>0 and clipped_square(direct[0])>clipped_square(direct[1])
        if drops:
            verify(direct,clipped_square(direct[0]),False)
        records.append((r,n,verdict,parts,gap,close,drops))
    if products:
        raise ValueError('extra injection')
    print('# D-430 · Continuous precision mixtures\n')
    print('[Protocol](../research/P6_arc_lens_path.md) · [Native and Pool](P6_arc_lens_pool.md)\n')
    print('Exact comparisons on stored simulation products, allowing a separate '
          'mixture per pair and disk. Each coefficient is shared by all positions '
          'and exposures of that map. A strict positive nearest win must beat '
          'every alternative and zero. Excluded covers the entire interval. '
          'Possible means a strict arithmetic witness, with no tolerance qualification or coefficient selection. Unresolved gives no verdict.\n')
    table('Per pair','Rivals are sufficient blockers, not necessarily the peak. '
          'Zero blocks a nonpositive target. Separation is a rounded lower bound '
          'on rival minus target on positive-rival pieces only. Close flags the conservative D-419 '
          'response tolerance there. The peak tie rule is tighter. Direct decrease means the positive '
          'isolated response is strictly below Native for every nonzero mix in '
          'exact arithmetic. It need not be measurably smaller for tiny changes.',
          ['Disk','Nearby','Pair','Nearest','Verdict','Pieces','Depth','Zero pieces',
           'Blocking trials','Separation','Close','Direct decrease'])
    for r,n,status,parts,gap,close,drops in records:
        ids = sorted({v[2] for v in parts if v[2] is not None})
        line(r['site'],r['near'],n,r['j'],status,len(parts),max((p[1] for p in parts),default='N/A'),
             sum(p[0]=='Zero' for p in parts),', '.join(map(str,ids)) or 'N/A',
             fmt(gap) if gap is not None else 'N/A','N/A' if close is None else close,drops)
    table('Counts','These development pairs share galaxies. No fitted mixing value or holdout.',
          ['Group','Excluded','Zero alone','Rival alone','Possible','Unresolved','Direct decrease'])
    for name,sub in B.R.P.Q.strata(rows):
        sites = {r['site'] for r in sub}
        values = [row for row in records if row[0]['site'] in sites]
        line(name,ratio(v[2]=='Excluded' for v in values),
             *(ratio({p[0] for p in v[3]}=={s} for v in values) for s in ('Zero','Rival')),
             *(ratio(v[2]==s for v in values) for s in ('Possible','Unresolved')),
             ratio(v[-1] for v in values))


if __name__=='__main__':
    report()
