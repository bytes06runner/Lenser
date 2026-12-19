"""D-259. Replay the blind fitted-null scan before opening position labels."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_null as D
from scripts.s3_arc_repeat_peak import peak
from scripts.s3_arc_calibration import interval
from lenser.results_io import read_results


def replay():
    _,old,grid,wide = D.W.replay()
    cfg = D.plan(0)['config']
    n,c = cfg['groups'],cfg['cal_groups']
    seen = set()
    evals = [None]*n
    for i in range(D.PARTS+1):
        doc = read_results(D.path(i))
        p = doc['provenance']
        if not i:
            stamp = p['config']['fingerprint']
            commit = p['git_commit']
        if (p['git_dirty'] or not p['entry_point']['clean'] or
                p['entry_point']['path']!='scripts/s3_arc_null.py' or
                p['git_commit']!=commit or p['seed']!=cfg['seed'] or
                p['config']!=dict(D.plan(i),fingerprint=stamp)):
            raise ValueError('changed worker or parents')
        rows = doc['results']['rows']
        for row,parent in zip(rows,D.subset(wide,i,cfg),strict=True):
            if (row['galaxy']!=parent['galaxy'] or row['images'][:2]!=parent['images'][:2]
                    or len(row['fits'])!=(3 if i else 1) or len(row['images'])!=len(row['fits'])):
                raise ValueError('invalid group')
            for fit,h in zip(row['fits'],row['images'],strict=True):
                if h in seen or len(h)!=64 or any(np.shape(x)!=(len(grid),) for x in fit['terms'].values()):
                    raise ValueError('duplicate or malformed exposure')
                seen.add(h)
                D.arc_null.scores(fit['terms'],fit['rms'])
            for fit,ref in zip(row['fits'][:2],parent['fits'][:2],strict=True):
                D.check(fit,ref)
        if i:
            evals[i-1::D.PARTS] = rows
        else:
            cal = rows
    if (len(cal)!=c or None in evals or
            [r['galaxy'] for r in cal+evals]!=[r['galaxy'] for r in old['rows']]
            or len({r['galaxy'] for r in cal+evals})!=c+n):
        raise ValueError('missing or reused scene')
    return cfg,grid,cal,evals,old['rows'][c:]


def evaluate(cal,ev,near,k,train_draws,test_draws):
    """Recompute each strict order statistic, keeping galaxy draws paired."""
    if not 0<=k<len(cal):
        raise ValueError('invalid calibration rank')
    idx = peak(ev)
    cuts = np.maximum(0.,np.sort(cal.max(-1)[train_draws],axis=1)[:,-k-1])
    best = ev.max(-1)
    alarm = best[test_draws]>cuts[:,None,None]
    nearby = near[np.arange(len(ev))[:,None],idx]
    result = []
    for j in (1,2):
        flag = alarm[...,j]
        false = alarm[...,0]
        hit = flag & nearby[test_draws,j]
        repeat = (idx[:,0]==idx[:,j])&~nearby[:,j]
        vals = dict(nearby=nearby[test_draws,j],false=false,alarms=flag,hits=hit,quiet=hit&~false,
                    control=flag&nearby[test_draws,0],wrong_repeat=repeat[test_draws])
        rank = D.W.D.R.A.rate(best[:,0],best[:,j])
        result.append((rank,vals))
    return cuts[0],int((cal.max(-1)>cuts[0]).sum()),result


def maps(rows,scorer):
    outcomes = [[scorer(f) for f in row['fits']] for row in rows]
    return {m:np.array([[x[m] for x in group] for group in outcomes]) for m in outcomes[0][0]}


def compare(cfg,grid,cal,ev,truth,primary,reference,flags):
    n,c = len(truth),len(next(iter(cal.values())))
    pos = np.array([r['positions'][0] for r in truth])
    near = np.linalg.norm(grid[None]-pos[:,None],axis=-1)<=cfg['localization']
    if not near.any(1).all() or set(cal)!=set(ev):
        raise ValueError('search mismatch')
    rng = np.random.default_rng(cfg['seed']+9)
    def draws(size):
        return np.vstack([np.arange(size),rng.integers(size,size=(cfg['bootstrap'],size))])
    fit,test = draws(c),draws(n)
    print(f"Each search uses {c} calibration galaxies. Strict cut at rank {flags+1} "
          f"among descending maxima with a zero floor. The {n} evaluation galaxies have simulated parent masses "
          f"of {cfg['masses'][0]:g} solar masses before truncation. "
          f"A hit requires exceeding the cutoff within {cfg['localization']} arcsec. "
          "Quiet also requires no alarm on the negative. Control substitutes the location from the negative. "
          "Repeat counts identical wrong winners regardless of threshold. Ranking compares image maxima across different galaxies.\n")
    print(f"With continuous exchangeable no-halo maxima and an inactive zero floor, the "
          f"expected exceedance on a new negative is {(flags+1)/(c+1):.2%}. This rank calculation "
          "is not a measured false-alarm rate or a guaranteed rate for shifted data.\n")
    print('Independent noise is primary. Shared reuses the standard-normal draws from the negative '
          'with the injected scene’s own shot noise scale. The negative is identical across these rows.\n')
    print('| Search | Noise | Cut | Calibration flags | Nearby | False | Alarms | Hits | Quiet | Control | Repeat | Ranking |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    results = {}
    for name,values in cal.items():
        cut,count,stats = evaluate(values[:,0],ev[name],near,flags,fit,test)
        results[name] = stats
        for noise,(rank,vals) in zip(('independent','shared'),stats,strict=True):
            print(f'| {name} | {noise} | {cut:.4f} | {count} | '+
                  ' | '.join(str(x[0].sum()) for x in vals.values())+f' | {rank:.4f} |')
    print(f"\n{primary} minus {reference}. Rate changes with 95% exploratory intervals over "
          f"{cfg['bootstrap']} paired whole-galaxy resamples. Calibration and evaluation are "
          "resampled separately and the cutoffs recomputed. Neither placements nor noise views are "
          "independent replications. A flat interval cannot establish equivalence.\n")
    print('| Noise | Nearby | False | Hits | Quiet | Repeat |')
    print('|---|---:|---:|---:|---:|---:|')
    for j,name in enumerate(('independent','shared')):
        new,base = [results[k][j][1] for k in (primary,reference)]
        print(f'| {name} | '+' | '.join(interval(new[k].mean(1)-base[k].mean(1))
              for k in ('nearby','false','hits','quiet','wrong_repeat'))+' |')
    stats = results[primary][0][1]
    print(f"\nIndependent false rate {stats['false'][0].mean():.3f}, "
          f"guard {cfg['max_false_rate']:.3f}. These are previously examined development simulations.")


def report():
    cfg,grid,cal,ev,truth = replay()
    def score(f):
        return D.arc_null.scores(f['terms'],f['rms'])
    print('# Suppressing the response of the fitted smooth galaxy\n')
    print('Generated by `scripts/s3_arc_null_report.py` from '+
          ', '.join(f'[part {i}](../../{D.path(i).relative_to(ROOT)})' for i in range(D.PARTS+1))+
          '. The joint and direction maps replay the earlier wide search. Centered subtracts the '
          'linear smooth-scene response and uses the projected noise norm. Guarded also discounts '
          'large pixel residuals. No companion or true position enters scoring.\n')
    compare(cfg,grid,maps(cal,score),maps(ev,score),truth,'guarded','joint',cfg['calibration_flags'])


if __name__=='__main__':
    report()
