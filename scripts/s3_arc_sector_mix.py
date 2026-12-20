"""D-331. Bound the adjustment using a model comparison on the opposite sector."""
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_pairs_report as P
from scripts.s3_arc_sector_error_report import fmt


def weight(count,observed_alignment,power):
    """Log likelihood ratio from training counts alone under common covariance."""
    if not np.isfinite([count,observed_alignment,power]).all() or count<=0 or power<0:
        raise ValueError('invalid training metrics')
    return float(expit(count*(observed_alignment-power/2)))


def rotate(folds,rule=weight):
    n = len(folds)
    if n<2 or n%2:
        raise ValueError('opposite window unavailable')
    weights = []
    for j in range(n):
        t = folds[(j+n//2)%n]
        if set(t['held']).intersection(folds[j]['held']):
            raise ValueError('overlapping pixels')
        m = t['stats']['self']
        weights.append(rule(t['count'],m['alignment'][0],m['power']))
    return weights


def adjusted(f,w):
    if not 0<=w<=1:
        raise ValueError('outside hull')
    r = np.asarray(f['residual'])
    m = f['stats']['self']
    mse = np.array(f['stats']['none']['mse'])-2*w*np.array(m['alignment'])+w*w*m['power']
    if not np.isfinite(mse).all() or np.any(mse < -1.e-8):
        raise ValueError('invalid error')
    return (1-w)*r[:,0]+w*r[:,1],mse


def group(sites,rule=weight):
    scores,signals,raw,weights = [],[],[],[]
    for pair in sites.values():
        a,b = pair[0]['folds'],pair[1]['folds']
        u,v = rotate(a,rule),rotate(b,rule)
        per_site = []
        for c,i,w,h in zip(a,b,u,v,strict=True):
            if c['held']!=i['held']:
                raise ValueError('changed windows')
            control,mse = adjusted(c,w)
            inj,_ = adjusted(i,h)
            per_site.append([*[c['stats'][k]['mse'] for k in P.R.NAMES],mse])
            raw.append(np.mean(control**2))
            t = np.asarray(i['direct'])
            signals.append([t@t,t@(inj-control)])
            weights.append((w,h))
        scores.append(np.mean(per_site,axis=0))
    energy,numerator = np.sum(signals,axis=0)
    if energy<=0:
        raise ValueError('undefined projection')
    drift = np.max(np.abs(np.diff(weights,axis=1)))
    return np.mean(scores,axis=0),np.mean(raw),numerator/energy,drift


def main():
    data,_ = P.read()
    sites = data['restored']
    rows = [group(v) for v in sites.values()]
    m = np.array([r[0] for r in rows])
    wins = (m[:,3]<m[:,:2].min(axis=1)).sum(0)
    ok = P.R.transfer(m[:,[0,1,3]]).all()
    print('# Can a bounded correction transfer across the image?\n')
    print(f'D-331 · [D-328 archive](../../results/p6/{P.M.PATH.name}) · [Method](../research/P6_arc_sector_release.md). '
          f'Transfer screen **{"pass" if ok else "fail"}**. Beats both none and self in '
          f'{wins[0]}/{len(rows)} observed and {wins[1]}/{len(rows)} conditional groups.\n')
    for j,key in enumerate(['Observed','Conditional','Smooth']):
        print(f'## {key} control error · same whitening within groups\n')
        print('Galaxy | Stream | None | Self | Learned | Bounded')
        print('---|---|---:|---:|---:|---:')
        for (g,s),(e,*_) in zip(sites,rows,strict=True):
            print(f"{g} | {'AB'[s]} | "+fmt(e[:,j]))
        print()
    print('## Control error in counts squared and paired projections\n')
    print('Drift is the largest absolute change in weight within a pair. '
          'Projection uses separate reconstructions. No detection or frozen-retention claim.\n')
    print('Galaxy | Stream | Raw none | Self | Learned | Bounded | Paired none | Self | Learned | Bounded | Drift')
    print('---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for ((g,s),v),(_,raw,ratio,drift) in zip(sites.items(),rows,strict=True):
        print(f"{g} | {'AB'[s]} | "+fmt([*P.raw(v),raw,*P.R.summary(v)[-1],ratio,drift]))


if __name__=='__main__':
    main()
