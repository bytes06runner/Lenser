"""D-333. Is the assignment of weights informative beyond their distribution?"""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_mix as M


def amplitude(count,observed_alignment,power):
    if count<=0 or power<0 or not np.isfinite([count,observed_alignment,power]).all():
        raise ValueError('invalid donor')
    if power==0:
        if observed_alignment!=0:
            raise ValueError('nonzero alignment without power')
        return 0.
    return float(np.clip(observed_alignment/power,0.,1.))


def guided(a,b,c,w):
    # Errors have one row per validation window, one column per metric.
    a,b,c,w = [np.asarray(v,dtype=float) for v in (a,b,c,w)]
    if (a.shape!=b.shape or a.ndim!=2 or w.shape!=c.shape or w.shape!=(len(a),)
            or not len(w) or (c<0).any() or ((w<0)|(w>1)).any()
            or not all(np.isfinite(v).all() for v in (a,b,c,w))):
        raise ValueError('bad assignment')
    actual = (a-2*w[:,None]*b+(w*w*c)[:,None]).mean(0)
    shuffled = a.mean(0)-2*w.mean()*b.mean(0)+(w@w/len(w))*c.mean()
    best = np.clip(b.mean(0)/c.mean(),0.,1.) if c.mean()>0 else np.zeros(a.shape[1])
    oracle = a.mean(0)-2*best*b.mean(0)+best**2*c.mean()
    return actual,shuffled,oracle


def assess(sites,rule):
    scores,raw,ratio,drift = M.group(sites,rule)
    a,b,c,weights = [],[],[],[]
    if len({len(v[0]['folds']) for v in sites.values()})!=1:
        raise ValueError('unequal sites')
    for pair in sites.values():
        folds = pair[0]['folds']
        weights.extend(M.rotate(folds,rule))
        for f in folds:
            a.append(f['stats']['none']['mse'])
            b.append(f['stats']['self']['alignment'])
            c.append(f['stats']['self']['power'])
    actual,shuffled,oracle = guided(a,b,c,weights)
    np.testing.assert_allclose(scores[-1],actual)
    return scores,shuffled,oracle,ratio,drift,raw


def main():
    data,_ = M.P.read()
    sites = data['restored']
    print('# Does the opposite region guide the strength of correction?\n')
    print('D-333 · [Restored folds](../../results/p6/s3_arc_sector_pairs_v1.json) · '
          '[Method](../research/P6_arc_sector_release.md). Lower control MSE is better. '
          'Shuffled and best constant use control answers and are diagnostic only.\n')
    for name,rule in [('Endpoint mixture',M.weight),('Continuous fit',amplitude)]:
        results = [assess(v,rule) for v in sites.values()]
        scores = np.array([v[0] for v in results])
        shuf = np.array([v[1] for v in results])
        best = np.array([v[2] for v in results])
        ok = M.P.R.transfer(scores[:,[0,1,3]]).all()
        print(f'## {name} · transfer {"pass" if ok else "fail"}\n')
        for j,label in enumerate(['Observed','Conditional']):
            actual = scores[:,3,j]
            print(f"- {label} wins against both endpoints "
                  f"{(actual<scores[:,:2,j].min(1)).sum()}/{len(results)}, "
                  f"against shuffled {(actual<shuf[:,j]).sum()}/{len(results)}, "
                  f"against best constant {(actual<best[:,j]).sum()}/{len(results)}.")
        print('\nGalaxy | Stream | Observed | Shuffled | Best constant | Conditional | Shuffled | Best constant | '
              'Paired projection | Max weight drift | Raw control MSE')
        print('---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
        for (g,s),(m,h,o,r,d,x) in zip(sites,results,strict=True):
            vals = [v[j] for j in range(2) for v in (m[-1],h,o)]
            print(f"{g} | {'AB'[s]} | "+M.fmt([*vals,r,d,x]))
        print()


if __name__=='__main__':
    main()
