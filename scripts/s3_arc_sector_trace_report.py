"""D-335. Paired coverage, including missing matches and unstable choices."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_trace as T
D = T.D


def read():
    plan,jobs,seed = T.inputs()
    doc = D.read_results(T.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,T.__file__,seed)!=plan:
        raise ValueError('invalid trace')
    groups = {}
    for ((task,_),parent),row in zip(jobs,doc['results']['rows'],strict=True):
        if any(parent[k]!=row[k] for k in ('galaxy','stream','scene','digest')):
            raise ValueError('wrong exposure')
        key = row['galaxy'],row['scene']
        for p,r,old in zip(task[-1],row['records'],parent['records'],strict=True):
            if p!=r['site'] or r['digest']!=old['fit']['final']['vector_sha256']:
                raise ValueError('changed fit')
            site = groups.setdefault(key,{}).setdefault(p,{})
            if row['stream'] in site:
                raise ValueError('duplicate')
            site[row['stream']] = r
            n = len(old['folds'])
            if len(r['sectors'])!=n:
                raise ValueError('missing sector')
            for i,w in enumerate(r['sectors']):
                js = [v['index'] for v in w['partners']]
                if sorted(js)!=[j for j in range(n) if i!=j] or w['opposite']!=(i+n//2)%n:
                    raise ValueError('bad alternatives')
                for z in w['partners']:
                    for k in T.KEYS:
                        if not 0<=z[k]<=z['any_parity']+1.e-12<=1.+1.e-11:
                            raise ValueError('bad support')
    return groups


def summary(pairs,key):
    vals = [[T.best(w,key) for w in pair] for pair in pairs]
    x = np.array([[r[:2] for r in pair] for pair in vals]).reshape(-1,2)
    stable = sum(a[2] is not None and a[2]==b[2] for a,b in vals)
    return len(x),*x.mean(0),sum(x[:,1]>x[:,0]),sum(x[:,1]==0),stable


def main():
    data = read()
    print('# Does tracing beyond the opposite sector locate more common source coverage?\n')
    print(f'D-335 · [Archive](../../results/p6/{T.PATH.name}) · [Method](../research/P6_arc_trace.md). '
          'Common mass on the fitted source grid, averaged over directed sectors and noise streams. '
          'Stable means the same unique positive maximum in both streams. Missing matches stay in the denominator.\n')
    print('Galaxy | Scene | Orientation | Directions | Opposite | Best | Strict gains | No overlap | Stable')
    print('---|---|---|---:|---:|---:|---:|---:|---:')
    samples = []
    for (g,j),sites in data.items():
        sectors,disks = [],[]
        for pair in sites.values():
            sectors.extend(zip(pair[0]['sectors'],pair[1]['sectors'],strict=True))
            disks.append([pair[s]['disk'] for s in (0,1)])
        label = f"{g} | {('control','small')[j]}"
        for key in T.KEYS:
            n,a,b,up,zero,stable = summary(sectors,key)
            print(f'{label} | {key} | {n} | {a:.7f} | {b:.7f} | {up} | {zero} | {stable}/{len(sectors)}')
        samples.append((label,'sector',[[w['matches'] for w in pair] for pair in sectors]))
        samples.append((label,'disk',disks))
    print('\n## Reversed-orientation pixel matches with brightness and radius controls\n')
    print('Disk pool adds every diagonal window to the original opposite region. Sector pool uses the other diagonals. '
          'Common IDs means at least one identical selected high pixel across both streams. All counts include unavailable cases.\n')
    print('Galaxy | Scene | Target | Original eligible | Pool eligible | Pool in both streams | Common IDs | New matches | Lost')
    print('---|---|---|---:|---:|---:|---:|---:|---:')
    for label,name,pairs in samples:
        present = np.array([[[w[k]['n']>0 for k in ('original','all')] for w in pair] for pair in pairs])
        a,b = present.transpose(2,0,1)
        n = len(pairs)
        same = sum(bool(set(x['all']['high']['ids'])&set(y['all']['high']['ids'])) for x,y in pairs)
        print(f'{label} | {name} | {a.sum()}/{a.size} | {b.sum()}/{b.size} | {b.all(1).sum()}/{n} | '
              f'{same}/{n} | {(b&~a).sum()} | {(a&~b).sum()}')
    print('\nThese are dependent development exposures and selected sites. No detection rate or localization estimate.')


if __name__=='__main__':
    main()
