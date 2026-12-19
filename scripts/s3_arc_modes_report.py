"""D-298. Paired exploratory comparison, re-estimating both cuts in each draw."""
from pathlib import Path
import sys
import numpy as np
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_modes as M
from scripts.s3_arc_calibration import paired,interval


def events(cal,ev,near,flags,train,test):
    """Rows of indices are the observed sample and whole-galaxy resamples."""
    cuts = np.maximum(0.,np.sort(cal[train],axis=1)[:,-1-flags])
    peak = ev.argmax(-1)
    alarms = ev.max(-1)[test]>cuts[:,None,None]
    close = near[np.arange(len(near)),peak[:,1]][test]
    hit = close&alarms[:,:,1]
    false = alarms[:,:,0]
    same = (peak[:,0]==peak[:,1])[test]
    return cuts,dict(near=close,alarms=alarms[:,:,1],hits=hit,quiet=hit&~false,
                      false=false,repeat=same&~close)


def eligible(gain,original,expanded,cap):
    return bool(np.quantile(gain[1:],.025)>0 and expanded<=cap and expanded<=original)


def exact(k,n):
    ci = binomtest(int(k),n).proportion_ci(.95,method='exact')
    return f'{k}/{n} [{ci.low:.3f}, {ci.high:.3f}]'


def read():
    schedule,groups = M.inputs('eval')
    docs = {k:M.read(k) for k in groups}
    meta = schedule['meta']
    cfg = meta['base']['config']
    stamps = docs['design']['results']['stamps']
    for k,doc in docs.items():
        if doc['results']['stamps']!=stamps:
            raise ValueError('stamp mismatch')
        if k!='design' and doc['provenance']['config']['fingerprint']!=docs['cal']['provenance']['config']['fingerprint']:
            raise ValueError('evaluation protocol differs')
    if docs['cal']['results']['cuts']!=docs['eval']['results']['cuts']:
        raise ValueError('threshold changed')
    for i,z in enumerate(docs['design']['results']['rows']):
        old = M.read_results(M.W.U.path(i))['results']
        for key,r in zip(M.W.KEYS,z['fits'],strict=True):
            M.D.check(r['original'],old[key]['adjusted'])
    return cfg,schedule,groups,{k:z['results'] for k,z in docs.items()}


def report():
    cfg,plan,groups,records = read()
    c,n = len(groups['cal']),len(groups['eval'])
    grid = np.tile(plan['meta']['grid'],(2,1))
    truth = np.array([r['position'] for r in groups['eval']])
    distance = np.linalg.norm(grid[None,:,:]-truth[:,None,:],axis=-1)
    near = distance<=cfg['localization']
    rng = np.random.default_rng(cfg['seed'])
    def indices(size):
        return np.vstack([np.arange(size),rng.integers(size,size=(cfg['bootstrap'],size))])
    train,test = indices(c),indices(n)
    print('# Does extra angular freedom improve the blind search?\n')
    print('D-298 · [Protocol](../../configs/p6_s3_arc_modes_v1.yaml) · '
          '[Design](../../results/p6/s3_arc_modes_v1_design.json) · '
          '[Calibration](../../results/p6/s3_arc_modes_v1_cal.json) · '
          '[Evaluation](../../results/p6/s3_arc_modes_v1_eval.json).\n')
    print(f"Previously examined development simulations. {len(groups['design'])} design galaxies excluded. "
          f"{c} separate no-halo images set the thresholds. {n} other galaxies each give a no-halo "
          "and a small-halo image. The groups have disjoint galaxy IDs, draws, source-stamp hashes "
          "and exposure hashes. No new galaxies.\n")
    print(f"Search mass {cfg['scan']['mass']*plan['meta']['base']['fraction']:g} and "
          f"{cfg['scan']['mass']:g} solar masses over {len(grid)//2} sites per mass. "
          f"Injected mass {cfg['scan']['mass']*plan['meta']['base']['fraction']:g} solar masses. "
          f"Added angular orders {plan['settings']['modes']}. Near means within {cfg['localization']:g} arcsec. "
          "A hit requires a nearby maximum strictly above cutoff. Quiet also requires no control alarm. "
          "False counts control alarms. Repeats are identical mass and location winners away from the injection.\n")
    print('Method | Cut | Cal flags | Near | Alarms | Hits | Quiet | False | Wrong repeats')
    print('---|---:|---:|---:|---:|---:|---:|---:|---:')
    out = {}
    errors = {}
    for key in [plan['settings']['reference'],plan['settings']['primary']]:
        cal = np.array([max(z['fits'][0][key]) for z in records['cal']['rows']])
        ev = np.array([[v[key] for v in z['fits']] for z in records['eval']['rows']])
        cuts,values = events(cal,ev,near,cfg['calibration_flags'],train,test)
        if cuts[0]!=records['cal']['cuts'][key]:
            raise ValueError('wrong observed cutoff')
        out[key] = values
        errors[key] = distance[np.arange(n),ev[:,1].argmax(1)]
        print(f"{key} | {cuts[0]:.6f} | {(cal>cuts[0]).sum()} | "+
              ' | '.join(str(v[0].sum()) for v in values.values()))
    print(f"\nExpanded minus original. Exploratory 95% percentile ranges from {cfg['bootstrap']} "
          "paired whole-galaxy resamples. Calibration and evaluation are resampled separately. "
          "Both cutoffs are recomputed. Exact paired tests use observed thresholds.\n")
    print('Quantity | Rate difference | Added | Lost | Two-sided paired p')
    print('---|---:|---:|---:|---:')
    base,new = out['original'],out['expanded']
    for k in ['hits','false','quiet','near']:
        diff = new[k].mean(1)-base[k].mean(1)
        up,down,p = paired(new[k][0],base[k][0])
        print(f'{k} | {interval(diff)} | {up} | {down} | {p:.5f}')
    print('\nConditional exact binomial 95% intervals at the observed cutoffs. '
          'These do not account for development reuse. A zero-width difference interval '
          'with no discordances does not show equivalence.\n')
    for k,v in out.items():
        print(f"- {k} hits {exact(v['hits'][0].sum(),n)}, false alarms {exact(v['false'][0].sum(),n)}")
    fraction = np.array([r['fits'][1]['fraction'] for r in records['eval']['rows']])
    gain = new['hits'].mean(1)-base['hits'].mean(1)
    cap = cfg['max_false_rate']
    passed = eligible(gain,base['false'][0].mean(),new['false'][0].mean(),cap)
    print(f"\nMedian retained squared template norm over injected-image candidate maps "
          f"{np.median(fraction):.5f}. This is a change in modeled patterns, not a recovery rate. "
          f"Positive lower hit gain, no extra control alarms and false fraction at most {cap:g} "
          f"all met — {'yes' if passed else 'no'}.\n")
    print('COSMOS | Original error (″) | Expanded error (″) | Original hit | Expanded hit | Original false | Expanded false')
    print('---|---:|---:|---:|---:|---:|---:')
    for i,r in enumerate(groups['eval']):
        print(f"{r['galaxy']} | {errors['original'][i]:.4f} | {errors['expanded'][i]:.4f} | "+
              ' | '.join(str(int(v[k][0,i])) for k in ['hits','false'] for v in [base,new]))


if __name__=='__main__':
    report()
