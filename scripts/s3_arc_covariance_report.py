"""D-370. Conditional covariance effects, fixed-pattern reversals and disk omissions."""
from collections import Counter
from itertools import permutations
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_covariance as X, s3_arc_filter_cross_report as R

D, F = X.D, X.F
line, lower = R.line, X.C.V.lower
ROWS = R.ROWS


def analyze(cells, old):
    # First dimension is always the covariance combination.
    coeff = X.validate(cells,old)
    ix = [X.C.S.ARMS.index(k) for k in X.C.ARMS]
    q = cells[:,:,:,ix,:]
    delta = q[:,:,:,1:,:]-q[:,:,:,:1,:]
    energy = np.mean(q*q,axis=-1)
    F.close(energy[:,:,:,1:]-energy[:,:,:,:1],
            np.mean(delta**2 + 2*q[:,:,:,:1,:]*delta,axis=-1))
    v = coeff[:,:,:,ix,:]
    changes = X.effects(delta)
    F.close(changes,v[:,:,:,1:,:]-v[:,:,:,:1,:])
    values = np.mean(np.concatenate([v,changes],axis=3)**2,axis=-1)
    return np.moveaxis(values,0,-1),np.moveaxis(energy,0,-1)


def read():
    plan,jobs,seed = X.inputs()
    doc = D.read_results(X.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,X.__file__,seed)!=plan:
        raise ValueError('incorrect covariance archive')
    sites,checks = {},{}
    for (job,row) in zip(jobs,doc['results']['rows'],strict=True):
        pair,_,ref,old = job
        z, = row['records']
        key = row['galaxy'],z['site']
        if (key in checks or key!=(pair[0][0][0][1]['galaxy'],old['site'])
                or z['digests']!=ref['digests'] or any(z[k]!=old[k] for k in ('grid','support'))):
            raise ValueError('changed control')
        values,energy = analyze(np.asarray(z['cells']),old)
        for p,pattern in enumerate('AB'):
            for a,anchor in enumerate('AB'):
                sites[key+(pattern,anchor)] = values[p,a],energy[p,a]
        cond = np.asarray(z['conditions'])
        if cond.shape!=(8,) or not np.isfinite(cond).all() or np.any(cond<1):
            raise ValueError('invalid condition numbers')
        checks[key] = z['blocks'],cond
    return sites,checks


def leader(v):
    varying = v[1:]
    top = np.argmax(varying)
    if not lower(np.sort(varying)[-2],varying[top]):
        return 'tie'
    return X.TERMS[top+1]


def reversal(base,arm):
    sign = lower(base,arm).astype(int)-lower(arm,base).astype(int)
    if not sign[0] or not sign[-1]:
        return 'tie'
    if sign[0]==sign[-1]:
        return 'same'
    labels = set()
    for order in permutations(range(3)):
        cell = 0
        flips = []
        for k in order:
            other = cell | (4 >> k)
            if not sign[other]:
                return 'mixed'
            if sign[cell]!=sign[other]:
                flips.append(X.BLOCKS[k])
            cell = other
        if len(flips)!=1:
            return 'mixed'
        labels.add(flips[0])
    return R.unanimous(labels)


def average(values):
    return tuple(np.mean(v,axis=0) for v in zip(*values,strict=True))


def group(sites):
    if not sites:
        raise ValueError('no disks')
    disks = {}
    for (g,d,p,a),(terms,energy) in sites.items():
        if (p not in ('A','B') or a not in ('A','B') or
                any((g,d,i,j) not in sites for i in 'AB' for j in 'AB')
                or terms.shape!=(len(ROWS),8) or energy.shape!=(len(X.C.ARMS),8)
                or any(not np.isfinite(v).all() or np.any(v<0) for v in (terms,energy))):
            raise ValueError('incomplete or invalid metrics')
        disks.setdefault((g,'all',p,a),[]).append((terms,energy))
    groups, omissions = {},{}
    for k,vals in disks.items():
        if len(vals)<2:
            raise ValueError('cannot omit sole disk')
        groups[k] = average(vals)
        omissions[k] = [average(vals[:j]+vals[j+1:]) for j in range(len(vals))]
    return groups,omissions


def reversals(rows):
    return Counter(reversal(v[0],w) for _,v in rows.values() for w in v[1:])


def flipped(label):
    return label not in ('same','tie')


def summary(groups,omissions,sites):
    print('## Largest varying term in signed projections\n')
    print('Counts use one galaxy, fixed pattern and anchor per comparison. Stable counts '
          'require the same unique leader after every single-disk omission. A common '
          'leader requires unanimity before omissions.\n')
    line('Input',*X.TERMS[1:],'Tie','Common','Stable')
    line('---',*(['---:']*8),'---','---:')
    for i,name in enumerate(ROWS):
        labels = {k:leader(v[i]) for k,(v,_) in groups.items()}
        n = Counter(labels.values())
        stable = sum(label!='tie' and all(leader(x[i])==label for x,_ in omissions[k])
                     for k,label in labels.items())
        line(name,*(n[k] for k in (*X.TERMS[1:],'tie')),R.unanimous(labels.values()),
             f'{stable}/{len(labels)}')
    print('\n## Reversals at fixed pattern\n')
    print('A reversal means an apparent improvement with AAA becomes a worsening '
          'with BBB or vice versa. A single label must explain the only flip in '
          'every swap order. Mixed includes tied intermediate values. Same and '
          'endpoint ties are outside the reversal verdict.\n')
    line('Grouping','Comparisons','Same','Endpoint tie','Reversals',*X.BLOCKS,'Mixed','Verdict')
    line('---',*(['---:']*8),'---')
    for name,rows in [('Galaxy',groups),('Disk',sites)]:
        n = reversals(rows)
        labels = [k for k in n if flipped(k)]
        line(name,sum(n.values()),n['same'],n['tie'],sum(n[k] for k in labels),
             *(n[k] for k in (*X.BLOCKS,'mixed')),R.unanimous(labels) if labels else 'none')
    print('\n### Omit one disk from a galaxy reversal\n')
    print('Each omission drops a different disk. Same label also requires a reversal.\n')
    line('Galaxy','Pattern','Anchor','Arm','Label','Omissions','Still reversed','Same label')
    line('---','---','---','---','---','---:','---:','---:')
    for key,(_,v) in groups.items():
        g,_,p,a = key
        for j,name in enumerate(X.C.ARMS[1:],1):
            label = reversal(v[0],v[j])
            if flipped(label):
                other = [reversal(x[0],x[j]) for _,x in omissions[key]]
                line(g,p,a,name,label,len(other),sum(map(flipped,other)),other.count(label))


def details(rows):
    print('\n### Mean squares of signed effects\n')
    line('Galaxy','Disk','Pattern','Anchor','Input',*X.TERMS,'Leader')
    line(*(['---']*5),*(['---:']*8),'---')
    for key,(v,_) in rows.items():
        for name,x in zip(ROWS,v,strict=True):
            line(*key,name,*x,leader(x))
    print('\n### Change in mean square relative to Padded\n')
    line('Galaxy','Disk','Pattern','Anchor','Arm',*X.CODES,'Reversal')
    line(*(['---']*5),*(['---:']*8),'---')
    for key,(_,energy) in rows.items():
        for name,y in zip(X.C.ARMS[1:],energy[1:],strict=True):
            line(*key,name,*(y-energy[0]),reversal(energy[0],y))


def main():
    sites,checks = read()
    groups,omissions = group(sites)
    print('# D-370 · Which covariance block changes the projection?\n')
    print('[Protocol](../research/P6_arc_covariance.md) · [Archive](../../results/p6/'
          +X.PATH.name+') · [D-369](P6_arc_filter_cross.md)\n')
    print(f'{len(checks)} reused control disks from {len(groups)//4} simulated galaxies. '
          'Both patterns and residual anchors repeat the same disks. No injected halos. '
          'Disks have equal weight within each galaxy.\n')
    print('M is held measurement variance, S is source uncertainty at fixed lens, '
          'L is additional lens uncertainty conditional on the source model. '
          'Combined letters are interactions. A and B select the corresponding fit '
          'in M, S, L order. The anchor fixes the residual, the pattern fixes the '
          'raw trial contrast. Change rows take signed differences from Padded '
          'before squaring. Reversal tables subtract mean squares after squaring. '
          'Negative values in those tables indicate a reduction.\n')
    summary(groups,omissions,sites)
    print('\n## Galaxy averages')
    details(groups)
    print('\n## Individual disks')
    details(sites)
    print('\n## Covariance checks\n')
    print('Minimum eigenvalues and tolerance are in squared counts. The condition '
          'range spans all crossed totals for the disk.\n')
    line('Galaxy','Disk','Fit','Tolerance','M minimum','S minimum','L minimum','Min condition','Max condition')
    line('---','---','---',*(['---:']*6))
    for key,(blocks,cond) in checks.items():
        for label,info in zip('AB',blocks,strict=True):
            line(*key,label,info['tolerance'],*(v['minimum'] for v in info['components']),
                 cond.min(),cond.max())


if __name__ == '__main__':
    main()
