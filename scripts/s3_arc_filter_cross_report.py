"""D-369. Signed projection effects and reversals in the change of energy."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_filter_cross as C
from scripts.s3_arc_fit_noise_report import line

D, F = C.D, C.F
ROWS = C.ARMS + tuple('change '+name for name in C.ARMS[1:])


def measure(cells, ref):
    effects = C.validate(cells,ref)
    ix = [C.S.ARMS.index(name) for name in C.ARMS]
    q = cells[:,ix]
    delta = q[:,1:]-q[:,:1]
    energy = np.mean(q*q,axis=-1).T
    F.close(energy[1:]-energy[0], np.mean(delta**2+2*q[:,:1]*delta,axis=-1).T)
    values = effects[:,ix]
    changes = values[:,1:]-values[:,:1]
    F.close(changes.reshape(4,-1), F.effects(delta.reshape(4,-1)))
    return np.mean(np.concatenate([values,changes],axis=1)**2,axis=-1).T, energy


def read():
    plan, jobs, seed = C.inputs()
    doc = D.read_results(C.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,C.__file__,seed) != plan:
        raise ValueError('wrong filters archive')
    sites, filters = {}, {}
    for ((pair, native, ref), row) in zip(jobs,doc['results']['rows'],strict=True):
        z, = row['records']
        key = row['galaxy'],z['site']
        if (key in filters or key != (pair[0][0][0][1]['galaxy'],native['site'])
                or any(z[k]!=native[k] for k in ('support','grid'))):
            raise ValueError('changed control')
        D.B.D.check([v['state'] for v in z['filters']],native['states'])
        filters[key] = z['filters']
        for j,(v,old) in enumerate(zip(z['anchors'], ref['anchors'], strict=True)):
            cells = np.asarray(v['cells'])
            F.close(v['effects'],C.validate(cells,old))
            sites[key+('AB'[j],)] = measure(cells, old)
    return sites, filters


def group(sites):
    if not sites:
        raise ValueError('no controls')
    groups = {}
    for (g,d,a),(effects,energy) in sites.items():
        if (a not in ('A','B') or (g,d,'B' if a=='A' else 'A') not in sites
                or effects.shape!=(len(ROWS),4) or energy.shape!=(len(C.ARMS),4)
                or any(not np.isfinite(v).all() or np.any(v<0) for v in (effects,energy))):
            raise ValueError('incomplete metrics')
        groups.setdefault((g,'all',a),[]).append((effects,energy))
    return {k:tuple(np.mean(x,axis=0) for x in zip(*v,strict=True)) for k,v in groups.items()}


def leader(row):
    v = np.asarray(row[1:])
    if not C.V.lower(np.sort(v)[-2],v.max()):
        return 'tie'
    return C.EFFECTS[1+np.argmax(v)]


def reversal(baseline, candidate):
    """Strict sign of energy change in AA, AB, BA, BB order."""
    aa,ab,ba,bb = (C.V.lower(baseline,candidate).astype(int)
                   - C.V.lower(candidate,baseline).astype(int))
    if not aa or not bb:
        return 'tie'
    if aa == bb:
        return 'same'
    if ab == aa and ba == bb:
        return 'pattern'
    if ab == bb and ba == aa:
        return 'weights'
    return 'mixed'


def unanimous(labels):
    found = set(labels)
    if len(found)==1 and 'tie' not in found:
        return next(iter(found))
    return 'mixed'


def tally(rows):
    return Counter(reversal(energy[0],v) for _,energy in rows.values() for v in energy[1:])


def verdict(rows):
    directions = set(tally(rows)) - {'same','tie'}
    return unanimous(directions) if directions else 'no reversals'


def detail(rows):
    print('### Change in mean squared projection\n')
    print('Galaxy | Disk | Anchor | Substitution | AA | AB | BA | BB | Reversal')
    print('---|---|---|---|---:|---:|---:|---:|---')
    for key,(_,energy) in rows.items():
        for name,v in zip(C.ARMS[1:],energy[1:],strict=True):
            line(*key,name,*list(v-energy[0]),reversal(energy[0],v))
    print('\n### Mean squares of signed effects\n')
    print('Galaxy | Disk | Anchor | Input | Mean | Pattern | Weights | Interaction | Largest varying term')
    print('---|---|---|---|---:|---:|---:|---:|---')
    for key,(values,_) in rows.items():
        for name,v in zip(ROWS,values,strict=True):
            line(*key,name,*v,leader(v))
    print()


def sensitivity(sites, galaxies):
    for (g,_,a),(_,energy) in galaxies.items():
        disks = [v for (galaxy,_,anchor),(_,v) in sites.items() if (galaxy,anchor)==(g,a)]
        if len(disks) < 2:
            raise ValueError('cannot omit the only disk')
        for j,arm in enumerate(C.ARMS[1:],1):
            def verdict_for(v):
                return reversal(v[0],v[j])
            result = verdict_for(energy)
            def flips(x):
                return x not in ('same','tie')
            if flips(result):
                omitted = [verdict_for(np.mean(disks[:i]+disks[i+1:], axis=0))
                           for i in range(len(disks))]
                yield (g,a,arm,result,len(disks),sum(flips(verdict_for(d)) for d in disks),
                       sum(map(flips,omitted)),omitted.count(result))


def main():
    sites, filters = read()
    galaxies = group(sites)
    print('# D-369 · Search patterns or pixel weights?\n')
    print('[Protocol](../research/P6_arc_filter_cross.md) · [Archive](../../results/p6/'
          +C.PATH.name+') · [Control substitutions](P6_arc_supply.md)\n')
    print(f'{len(filters)} development disks across {len(galaxies)//2} simulated galaxies. '
          'Both anchors reuse the same disks. No injected halos or blind search.\n')
    print('## Reversals of apparent benefit\n')
    print('AA and BB are original pattern and weight pairs. AB uses pattern A with weights B. '
          'BA swaps the other way. An anchor fixes the control residuals for these comparisons. '
          'Negative changes mean smaller squared projections than Padded. '
          'Same means AA and BB agree in direction. Only strict reversals are attributed. '
          'Mixed means the paths disagree or a swap ties.\n')
    print('Grouping | Comparisons | Same | Endpoint tie | Reversals | Pattern | Weights | Mixed')
    print('---|---:|---:|---:|---:|---:|---:|---:')
    for name,data in [('Galaxy',galaxies),('Disk',sites)]:
        n = tally(data)
        line(name,sum(n.values()),n['same'],n['tie'],sum(n[k] for k in ('pattern','weights','mixed')),
             n['pattern'],n['weights'],n['mixed'])
    print('\nGalaxy reversal verdict **'+verdict(galaxies)+'**. Disks have equal weight within each galaxy.\n')
    print('## Variation in signed projections\n')
    print('Change rows use differences of signed projections from Padded before squaring. '
          'These measure variation, not whether error increased or decreased. '
          'A leader must agree across all galaxy and anchor rows to give a common direction.\n')
    print('Input | Pattern | Weights | Interaction | Tie | Common direction')
    print('---|---:|---:|---:|---:|---')
    for i,name in enumerate(ROWS):
        counts = Counter(leader(v[i]) for v,_ in galaxies.values())
        line(name,*(counts[k] for k in (*C.EFFECTS[1:],'tie')),unanimous(counts))
    print('\n## Galaxy means\n')
    detail(galaxies)
    print('## Post hoc sensitivity of galaxy reversals\n')
    print('Each omission drops one disk. The last column requires the reversal and its '
          'original label to survive. A galaxy mean can reverse even when no disk reverses '
          'if the size of opposing disk changes shifts between banks.\n')
    print('Galaxy | Anchor | Substitution | Label | Disks | Disks reversing | Omissions reversing | Same label')
    print('---|---|---|---|---:|---:|---:|---:')
    for row in sensitivity(sites,galaxies):
        line(*row)
    print()
    print('## Disk results\n')
    detail(sites)
    print('## Frozen fit diagnostics\n')
    print('Bound columns list zero-based fit indices. Peak is in counts. Exterior inverse variance '
          'is in inverse squared counts. Held covariance diagonal is in squared counts. '
          'Each triplet gives minimum, median and maximum. The swaps use full matrices.\n')
    print('Galaxy | Disk | Bank | Bound | Peak | Exterior min | Median | Max | Held min | Median | Max')
    print('---|---:|---|---|---:|---:|---:|---:|---:|---:|---:')
    for key,states in filters.items():
        for bank,f in zip('AB',states,strict=True):
            s = f['state']
            line(*key,bank,','.join(map(str,s['bound'])) or 'none',s['peak'],*s['weights'],*f['diagonal'])


if __name__ == '__main__':
    main()
