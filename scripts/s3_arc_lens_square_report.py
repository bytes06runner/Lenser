"""D-432. Test the entire square of exposure-specific suppression strengths."""
from fractions import Fraction as Q
from itertools import product
from math import sqrt
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_null_report as N
from scripts import s3_arc_lens_path_report as C

SQUARE = ((Q(0),Q(1)),)*2


def projections(pair,point):
    """Exact pair means at (a,b), with one coefficient per exposure."""
    return [tuple(sum(x+s*(y-x) for (x,y),s in zip(field,point,strict=True))/2
                  for field in trial) for trial in pair]


def triple_check(target,rival):
    if min(q for q,_ in rival)<=0:
        raise ValueError('nonpositive rival')
    for i,j,k in product(range(4),repeat=3):
        if (rival[i][0]*rival[j][0]*target[k][1] <=
                max(0,target[i][0])*max(0,target[j][0])*rival[k][1]):
            raise ValueError('invalid certificate')


def search(pair,j,box=SQUARE,depth=0,limit=C.MAX_DEPTH):
    corners = [projections(pair,p) for p in product(*box)]
    trials = list(zip(*corners,strict=True))
    if not 0<=j<len(trials) or len(trials)<2 or any(e<=0 for t in trials for q,e in t):
        raise ValueError('invalid trials or energy')
    qmax = max(q for q,_ in trials[j])
    if qmax<=0:
        return [('Zero',depth,None,None)]
    upper = qmax*qmax/min(e for _,e in trials[j])
    lower,k = max((max(Q(0),min(q for q,_ in t))**2/max(e for _,e in t),i)
                  for i,t in enumerate(trials) if i!=j)
    if lower>upper:
        triple_check(trials[j],trials[k])
        return [('Rival',depth,k,(lower,upper))]
    mid = tuple((lo+hi)/2 for lo,hi in box)
    for point in [*corners,projections(pair,mid)]:
        sq = [C.clipped_square(p) for p in point]
        if sq[j]>max(v for i,v in enumerate(sq) if i!=j):
            return [('Possible',depth,None,None)]
    if depth>=limit:
        return [('Unresolved',depth,None,None)]
    axis = max(range(2),key=lambda i:box[i][1]-box[i][0])
    a,b = box[axis]
    out = []
    for half in [(a,mid[axis]),(mid[axis],b)]:
        child = list(box)
        child[axis] = half
        piece = search(pair,j,tuple(child),depth+1,limit)
        if piece[0][0]=='Possible':
            return piece
        out.extend(piece)
    return out


def summarize(pieces):
    if pieces[0][0]=='Possible':
        return 'Possible',None,None
    if sum(Q(1,2**d) for _,d,_,_ in pieces)!=1:
        raise ValueError('incomplete square')
    if any(p[0]=='Unresolved' for p in pieces):
        return 'Unresolved',None,None
    gaps = [p[3] for p in pieces if p[0]=='Rival']
    bound = min((float(lo-hi)/(sqrt(lo)+sqrt(hi)) for lo,hi in gaps),default=None)
    close = any(N.B.T.change_label(sqrt(hi),sqrt(lo))!='+' for lo,hi in gaps)
    return 'Excluded',bound,close if gaps else None


def corner_certificate(pair,j):
    """Post-check using a concave lower bound with common energy extrema."""
    corners = [projections(pair,p) for p in product(*SQUARE)]
    trials = list(zip(*corners,strict=True))
    target = trials[j]
    if max(q for q,_ in target)<=0:
        return 'Zero',None
    emin = min(e for _,e in target)
    for k,t in enumerate(trials):
        if k==j or min(q for q,_ in t)<=0:
            continue
        emax = max(e for _,e in t)
        if all(q*q*emin>max(h,0)**2*emax for (q,_),(h,_) in zip(t,target,strict=True)):
            return 'Rival',k
    return 'Unknown',None


def raw():
    # Validate all pinned controls and injections and compare both endpoints in report().
    spec = yaml.safe_load(N.M.X.CONFIG.read_text())
    out = {}
    for batch in range(1,2*spec['shards'],2):
        src = N.J.path(batch)
        if N.D.file_sha256(src)!=N.D.B.D.committed_sha(N.PIN,str(src.relative_to(ROOT))):
            raise ValueError('changed archive')
        for row in N.D.read_results(src)['results']['rows']:
            z, = row['records']
            for n,draws in z['pairs'].items():
                key = f"{row['galaxy']}/{z['site']}",n
                if row['scene']!=1 or key in out or len(draws)!=2:
                    raise ValueError('invalid exposure pair')
                out[key] = [tuple(tuple(tuple(Q(draw[m][k][i]) for m in N.J.MODES)
                                       for draw in draws) for k in ('observed','energy'))
                            for i in range(len(draws[0]['Native']['energy']))]
    return out


def report():
    rows,data = N.inputs()
    values = raw()
    print('# D-432 · Independent strengths on the two exposures\n')
    print('[Protocol](../research/P6_arc_lens_square.md) · [Endpoints](P6_arc_lens_null.md)\n')
    print('Existing dependent development pairs. Excluded covers the entire square. '
          'Possible is a strict arithmetic witness only. Unresolved means no conclusion. '
          'Each exposure has a single strength over every trial in its map.\n')
    N.table('Nearest feasibility','Rivals suffice to block a win. Zero excludes a nonpositive '
            'target. Bound is a rounded lower bound on rival minus target on rival boxes. '
            'Close flags the inherited response tolerance. A witness stops the search.',
            ['Disk','Nearby','Pair','Nearest','Verdict','Pieces','Depth','Zero pieces',
             'Blockers','Bound','Close'])
    verdicts,checks = {},{}
    for r,n in product(rows,N.M.PAIRS):
        key = r['site'],n
        pair = values.pop(key)
        for idx,m in enumerate(N.J.MODES):
            q,e = np.array(projections(pair,(idx,idx)),float).T
            N.R.P.Q.check_order(data[key][m]['full'],q/np.sqrt(e))
        pieces = search(pair,r['j'])
        status,bound,close = summarize(pieces)
        verdicts[key] = status
        check,_ = corner_certificate(pair,r['j'])
        if check!='Unknown' and status=='Possible':
            raise ValueError('contradictory certificates')
        checks[key] = check
        rivals = sorted({v[2] for v in pieces if v[2] is not None})
        N.line(r['site'],r['near'],n,r['j'],status,len(pieces),max(p[1] for p in pieces),
               sum(p[0]=='Zero' for p in pieces),', '.join(map(str,rivals)) or 'N/A',
               'N/A' if bound is None else N.fmt(bound),'N/A' if close is None else close)
    if values:
        raise ValueError('unused pairs')
    names = ['Excluded','Possible','Unresolved']
    N.table('Counts','Pairs share galaxies and hidden images.',['Group',*names])
    for label,sub in N.R.P.Q.strata(rows):
        outcomes = [verdicts[r['site'],n] for r,n in product(sub,N.M.PAIRS)]
        N.line(label,*(N.ratio(v==name for v in outcomes) for name in names))
    N.table('Additional check','Whole-square concave lower bound with fixed energy '
            'extrema. Zero means a nonpositive target everywhere. Unknown would give '
            'no additional evidence.', ['Group','Zero','Rival','Unknown'])
    for label,sub in N.R.P.Q.strata(rows):
        outcomes = [checks[r['site'],n] for r,n in product(sub,N.M.PAIRS)]
        N.line(label,*(N.ratio(v==name for v in outcomes) for name in ('Zero','Rival','Unknown')))


if __name__=='__main__':
    report()
