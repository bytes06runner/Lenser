"""D-371. Separate ordering, error scale and persistent mismatch."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_directional_risk as T
from scripts.s3_arc_fit_noise_report import line

D,F = T.D,T.F
TARGETS = ('Observed','Expected','Noise')
CHECKS = ('target vs quoted','rank','rank gain','scaled rank')


def tau(x,y):
    """Kendall tau-b without independent-offset p-values."""
    i,j = np.triu_indices(len(x),1)
    dx,dy = (np.sign(v[i]-v[j]) for v in (x,y))
    denom = np.sqrt((dx@dx)*(dy@dy))
    return float((dx@dy)/denom) if denom else np.nan


def metrics(values):
    z = np.asarray(values['zero'])
    v,m,s,l,b,h,e,nh,ne,o = (np.asarray(values[k],dtype=float) for k in
        ('quoted','measurement','source','lens','bias','held_var','exterior_var',
         'held_noise','exterior_noise','observed'))
    all_data = np.stack([v,m,s,l,b,h,e,nh,ne,o])
    if (z.dtype!=bool or z.shape!=v.shape or v.ndim!=1 or not v.size
            or not np.isfinite(all_data).all() or np.any(all_data[:,z]!=0.)
            or np.any(v[~z]<=0) or np.any(m[~z]<=0) or min(h.min(),e.min())<0):
        raise ValueError('invalid contrast or variance')
    F.close(v,m+s+l)
    F.close(o,b+nh+ne)
    n = h+e
    targets = [o**2,b**2+n,n]
    mean = np.mean([v,*targets,b**2,h,e,m,s,l],axis=1)
    x,y = v[~z],m[~z]
    ranks = []
    for target in targets:
        t = target[~z]
        ranks.append([tau(x,t),tau(y,t),tau(x/y,t/y)])
    return mean,np.array(ranks),int(z.sum()),len(z)


def read():
    plan,jobs,seed = T.inputs()
    doc = D.read_results(T.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,T.__file__,seed)!=plan:
        raise ValueError('invalid directional risk result')
    sites = {}
    for (pair,native,_,_),row in zip(jobs,doc['results']['rows'],strict=True):
        z, = row['records']
        key = row['galaxy'],z['site']
        keys = [list(item[0][0][1]['id'])+[plan['meta']['meta']['base']['config']['noise_stream']+i]
                for i,item in enumerate(pair)]
        if (key in sites or key!=(pair[0][0][0][1]['galaxy'],native['site'])
                or z['keys']!=keys or z['digests']!=[s['digest'] for s in native['states']]
                or any(z[k]!=native[k] for k in ('grid','support'))):
            raise ValueError('changed control or noise stream')
        result = []
        for i,(label,arm) in enumerate(zip(T.ORDERS,z['orders'],strict=True)):
            if arm['order']!=label:
                raise ValueError('changed exposure order')
            T.replay(arm['values'],native,i)
            result.append(metrics(arm['values']))
        sites[key] = result
    return sites


def average(rows):
    m,r,z,n = zip(*rows,strict=True)
    return np.mean(m,axis=0),np.mean(r,axis=0),sum(z),sum(n)


def groups(sites):
    if not sites:
        raise ValueError('empty controls')
    disks,by_galaxy = {},{}
    for (g,d),rows in sites.items():
        for order,row in zip(T.ORDERS,rows,strict=True):
            disks[g,d,order] = row
            by_galaxy.setdefault((g,'all',order),[]).append(row)
    full,omit = {},{}
    for key,rows in by_galaxy.items():
        if len(rows)<2:
            raise ValueError('cannot omit sole disk')
        full[key] = average(rows)
        omit[key] = [average(rows[:i]+rows[i+1:]) for i in range(len(rows))]
    return full,omit,disks


def compare(x,y):
    if not np.isfinite([x,y]).all():
        return 'undefined'
    if abs(x-y)<=100*np.finfo(float).eps*max(1.,abs(x),abs(y)):
        return 'tie'
    return '+' if x>y else '-'


def checks(entry,j):
    m,r,_,_ = entry
    v,ref,scaled = r[j]
    return (compare(m[j+1],m[0]) if m[0]>0 else 'undefined',
            compare(v,0.),compare(v,ref),compare(scaled,0.))


def summary(full,omit):
    flags = []
    for j,name in enumerate(TARGETS):
        passes = []
        for i,check in enumerate(CHECKS):
            labels = {k:checks(v,j)[i] for k,v in full.items()}
            n = Counter(labels.values())
            stable = sum(label in ('+','-') and all(checks(v,j)[i]==label for v in omit[k])
                         for k,label in labels.items())
            verdict = next(iter(n)) if len(n)==1 and stable==len(full) else 'mixed'
            line(name,check,n['+'],n['-'],n['tie'],n['undefined'],f'{stable}/{len(full)}',verdict)
            if i:
                passes.append(verdict=='+')
        flags.append(all(passes))
    return all(flags[:2])


def fmt(v):
    return float(v) if np.isfinite(v) else 'N/A'


def details(rows):
    print('### Scale and quoted shares\n')
    print('Galaxy | Disk | Order | Zero | Offsets | V | Observed/V | Expected/V | Noise/V | Bias²/V | Held/V | Exterior/V | M/V | S/V | L/V')
    line('---','---','---',*(['---:']*12))
    for key,(m,_,z,n) in rows.items():
        ratios = m[1:]/m[0] if m[0] else np.full(len(m)-1,np.nan)
        line(*key,z,n,m[0],*map(fmt,ratios))
    print('\n### Within-disk ranks and mean ranks\n')
    print('Galaxy | Disk | Order | Target | V rank | M rank | Gain | Scaled rank')
    line('---','---','---','---',*(['---:']*4))
    for key,(_,r,_,_) in rows.items():
        for name,(v,m,t) in zip(TARGETS,r,strict=True):
            line(*key,name,*map(fmt,[v,m,v-m,t]))
    print()


def sensitivity(full,omit,disks):
    print('## How much comes from persistent mismatch?\n')
    print('Bias²/Q is the fraction of expected squared error due to mean mismatch. '
          'Held/N is the fraction of fresh noise variance from the held pixels. '
          'The omission columns remove the indicated disk from its galaxy. '
          'N/A denotes a zero denominator. These are descriptive breakdowns.\n')
    line('Galaxy','Order','Omitted disk','Observed/V','Expected/V','Noise/V','Bias²/Q','Held/N')
    line('---','---','---',*(['---:']*5))
    for key,entry in full.items():
        g,_,order = key
        names = [d for galaxy,d,k in disks if (galaxy,k)==(g,order)]
        for name,(m,_,_,_) in zip(['none',*names],[entry,*omit[key]],strict=True):
            def ratio(i,j):
                return fmt(m[i]/m[j]) if m[j] else 'N/A'
            line(g,order,name,ratio(1,0),ratio(2,0),ratio(3,0),ratio(4,2),ratio(5,3))
    print()


def main():
    full,omit,disks = groups(read())
    print('# D-371 · Does quoted uncertainty predict opposite-exposure error?\n')
    print('[Protocol](../research/P6_arc_directional_risk.md) · [Archive](../../results/p6/'
          +T.PATH.name+') · [D-370](P6_arc_covariance.md)\n')
    print(f'{len(disks)//2} control disks across {len(full)//2} simulated galaxies. '
          'AB fits on A and uses B pixels. BA reverses the order. Both streams were '
          'used in historical site selection. Orders and offsets are dependent. '
          'No halo injections or blind searches.\n')
    print('## Consistency across galaxies and orders\n')
    print('Plus means target exceeds quoted variance for scale, positive association '
          'for rank, or improvement over measurement alone for gain. Stable requires '
          'the same strict sign after every single-disk omission. Mixed includes '
          'disagreement, ties, undefined inputs or unstable comparisons.\n')
    print('Target | Check | Plus | Minus | Tie | Undefined | Stable | Verdict')
    line('---','---',*(['---:']*5),'---')
    passed = summary(full,omit)
    print('\nIncremental warning criterion **'+('met' if passed else 'not met')+'**. '
          'Both observed and expected errors must pass every rank check. '
          'Scale is evaluated separately. Noise is diagnostic only.\n')
    print('V is the mean quoted variance of the linear trial contrast. M, S and L '
          'are its measurement, source and extra lens contributions. Observed is '
          'squared opposite-exposure error. Expected is squared mean mismatch plus '
          'simulated fresh-draw noise at the frozen fit. Noise combines held and '
          'propagated exterior variance. Ratios use means with equal disk weights.\n')
    print('Ranks use Kendall tau-b within disk. Gain is V rank minus M rank with the '
          'same filter. Scaled rank compares V/M with target/M. Exactly zero contrasts '
          'stay in means but leave ranks. Undefined ranks propagate to galaxy averages.\n')
    sensitivity(full,omit,disks)
    print('## Galaxy means\n')
    details(full)
    print('## Individual disks\n')
    details(disks)


if __name__=='__main__':
    main()
