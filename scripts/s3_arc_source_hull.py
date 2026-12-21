"""D-392. Bound nearest-trial recovery over nested families of score maps."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_source_pool as P

S, W, EPS = P.S, P.W, P.EPS
line, fmt = W.line, W.fmt
GROUPS = ('Native','Whole','Full')


def families(cells):
    full = {(ot,c):np.asarray(v) for ot,block in cells.items() for c,v in block.items()}
    whole = {o+u+t:full[o+t,u*5] for o,u,t in P.A.ARMS}
    return [np.stack([whole[x*3] for x in 'AB']), np.stack(list(whole.values())),
            np.stack(list(full.values()))]


def bounds(v, j):
    if v.ndim!=2 or v.shape[1]<2 or not 0<=j<v.shape[1]:
        raise ValueError('invalid trial matrix')
    rivals = np.delete(np.arange(v.shape[1]),j)
    m = v[:,[j]]-v[:,rivals]
    lo,hi = P.game(m)
    best = m.min(axis=1).max()
    upper = m.max(axis=0).min()
    if best>lo+EPS or upper<hi-EPS:
        raise ValueError('violates single-action bound')
    common = rivals[m.max(axis=0)<-EPS]
    return dict(lo=lo,hi=hi,best=best,upper=upper,shared=common,n=len(v),
                possible='yes' if lo>EPS else 'no' if hi < -EPS else 'uncertain')


def nested(cells,j):
    results = list(map(lambda v:bounds(v,j),families(cells)))
    for a,b in zip(results,results[1:]):
        if a['lo']>b['hi']+EPS or not set(b['shared']).issubset(a['shared']):
            raise ValueError('nonmonotone map family')
    return dict(zip(GROUPS,results,strict=True))


def records():
    sites = P.observations()
    pairs = {(r['label'],r['start']):r for r in sites}
    rows,tol = S.read(False)
    for label,near,scene,rec in rows:
        if scene!='Injected':
            continue
        cells = rec['scores']
        for a,b in ('AB','BA'):
            site = pairs.pop((label,a))
            if site['near']!=near or site['tol']!=tol:
                raise ValueError('wrong cohort')
            v = [cells[a*2][k*5] for k in (a,b)]
            np.testing.assert_allclose(v,[site[1]['scores'][0],site[1]['other']],rtol=1e-7,atol=1e-7)
            value,_ = P.bound(v,site['j'])
            np.testing.assert_allclose(value,bounds(np.stack(v),site['j'])['hi'],rtol=0,atol=EPS)
        yield label,near,site['j'],nested(cells,site['j'])
    if pairs:
        raise ValueError('unmatched sites')


def report(rows):
    print('# D-392 · Can the nearest location win under any convex score blend?\n')
    print('[Plan](../research/P6_arc_source_hull.md) · [Scores](../../results/p6/s3_arc_source_design_v1.json) · '
          '[Previous bound](P6_arc_source_pool.md)\n')
    print('Simulation-only diagnostic. We supply the nearest trial and optimize separately at each '
          'injected site. Each blend uses the same weights at all trial locations. Native uses the '
          'original fits, Whole allows all complete covariance swaps, Full adds every archived '
          'conditional covariance combination. Control images have no true location.\n')
    print('## Nearby sites\n')
    line('Family','Maps','Positive margin','Ruled out','Unresolved','With shared rival')
    line('---','---:','---:','---:','---:','---:')
    for name in GROUPS:
        group = [v[name] for _,near,_,v in rows if near]
        line(name,group[0]['n'],*(W.count([r['possible']==k for r in group]) for k in ('yes','no','uncertain')),
             W.count([bool(len(r['shared'])) for r in group]))
    W.title('Per-site bounds')
    print('Best is the largest worst-rival margin among single maps. Lower and upper come from '
          'feasible mixtures of maps and rivals respectively. Single rival is the tightest bound '
          'using one competitor. Shared lists rivals that beat the nearest on every map. '
          f'Tolerance {EPS:g}. A positive optimum describes feasibility only.\n')
    line('Site','Nearby','Nearest','Family','Best','Lower','Upper','Single rival','Shared','Possible')
    line('---','---','---:','---',*(['---:']*4),'---','---')
    for label,near,j,arms in rows:
        for name,v in arms.items():
            line(label,near,j,name,*[fmt(v[k]) for k in ('best','lo','hi','upper')],
                 W.ids(v['shared']) or 'none',v['possible'])


if __name__=='__main__':
    report(list(records()))
