"""Replay location training, independence checks and negative maxima."""
from pathlib import Path
import sys

import numpy as np
from scipy.special import logsumexp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_choice as D
from scripts.s3_arc_calibration import interval
from scripts.s3_arc_repeat_peak import peak
from lenser.results_io import read_results
from lenser.hashing import assert_disjoint


def replay(verify_catalog=False):
    meta = D.plan(-1)
    cfg,spec = meta['config'],meta['spec']
    n,c = cfg['groups'],cfg['cal_groups']
    stamp = read_results(D.path(-1))['provenance']['config']['fingerprint']
    D.V.replay()  # Includes D-261 producer checks and all training image hashes.
    fit = D.read(-1,stamp)
    trained = D.train(meta)
    if trained['training']!=fit['training'] or trained['grid']!=fit['grid']:
        raise ValueError('changed training sample')
    for k,v in trained['model'].items():
        np.testing.assert_allclose(fit['model'][k],v,rtol=1.e-6,atol=1.e-7)
    _,parent,grid = D.D.W.D.R.replay()
    np.testing.assert_array_equal(fit['grid'],grid)
    cal = D.read(0,stamp)
    chosen = cal['chosen']
    if (len(chosen)!=n+c or len(set(g for i,g in chosen))!=n+c or
            len(set(i for i,g in chosen))!=n+c or chosen!=sorted(chosen)):
        raise ValueError('incomplete or repeated galaxies')
    # Recompute the first eligible draws from the public development catalogue.
    if verify_catalog and list(map(tuple,chosen))!=D.select(cfg,parent):
        raise ValueError('different source selection')
    if D.cuts(cal['rows'],fit['model'],cfg)!=cal['cuts']:
        raise ValueError('different calibration')
    rows = [None]*n
    for i in range(1,spec['parts']+1):
        part = D.read(i,stamp)
        if part['cuts']!=cal['cuts']:
            raise ValueError('different cut in evaluation')
        rows[i-1::spec['parts']] = part['rows']
    history = D.S.previous(cfg)+[parent['rows']]
    D.verify(cal['rows'],history,chosen[:c])
    D.verify(rows,history+[cal['rows']],chosen[c:])
    if set(parent['omitted'])&{g for i,g in chosen}:
        raise ValueError('overlap with smoke tests')
    previous = [h for r in D.M.R.replay()[3] for h in r['images']]
    previous.extend(t['image'] for r in read_results(D.M.PATH)['results']['rows'] for t in r['trials'])
    assert_disjoint(dict(previous=previous,current=[h for r in cal['rows']+rows for h in r['images']]))
    for i,r in enumerate(cal['rows']+rows):
        if (r['id']!=[1,0,chosen[i][0]] or len(r['images'])!=(1 if i<c else 3)
                or len(r['fits'])!=len(r['images'])):
            raise ValueError('misaligned scene')
        if i>=c:
            D.V.verify_profile(r['angular'][1],r['angular'][0],spec['mass_fraction'])
            if not cfg['annulus_arcsec'][0]<=np.linalg.norm(r['position'])<=cfg['annulus_arcsec'][1]:
                raise ValueError('location outside prescribed annulus')
        for item in r['fits']:
            if (len(item['digest'])!=64 or len(item['continued'])!=64 or
                    any(np.shape(v)!=(len(grid),) for v in item['terms'].values())):
                raise ValueError('invalid map')
    return cfg,spec,grid,cal,rows,fit


def decisions(fit,model):
    # Score from the fitted summaries. Check each against the worker function.
    raw = D.D.arc_null.scores(fit['terms'],fit['rms'])
    x = D.C.features(fit)
    beta = np.array(model['beta'])
    logits = beta[0]+((x-model['mean'])/model['scale'])@beta[1:]-np.log(len(x))
    data = {k:(raw[k].max(),peak(raw[k])) for k in ('joint','guarded')}
    data['choice'] = (logsumexp(logits),peak(logits))
    actual = D.scores(fit,model)
    for k,(a,b) in actual.items():
        np.testing.assert_allclose(data[k][0],a)
        if data[k][1]!=b:
            raise ValueError('changed winner')
    return data


def evaluate(cal,signals,idx,near,k,train,test):
    thresholds = np.maximum(0.,np.sort(cal[train],axis=1)[:,-1-k])
    alarms = signals[test]>thresholds[:,None,None]
    close = near[np.arange(len(idx))[:,None],idx]
    result = []
    for j in (1,2):
        detected = alarms[...,j]
        false = alarms[...,0]
        right = close[test,j]
        hits = right&detected
        repeat = (idx[:,0]==idx[:,j])&~close[:,j]
        result.append(dict(near=right,alarms=detected,hits=hits,quiet=hits&~false,
                           false=false,control=detected&close[test,0],repeat=repeat[test]))
    return thresholds,result


def report(verify_catalog=False):
    cfg,spec,grid,cal,rows,fit = replay(verify_catalog)
    def predict(groups):
        return [[decisions(v,fit['model']) for v in r['fits']] for r in groups]
    refs = predict(cal['rows'])
    outcomes = predict(rows)
    n,c = len(rows),len(refs)
    xy = np.array([r['position'] for r in rows])
    near = np.linalg.norm(grid[None]-xy[:,None],axis=-1)<=cfg['localization']
    rng = np.random.default_rng(cfg['seed'])
    def draws(size):
        return np.vstack([np.arange(size),rng.integers(size,size=(cfg['bootstrap'],size))])
    train,test = draws(c),draws(n)
    mass = cfg['masses'][0]
    masses = [mass*spec['mass_fraction'],mass]
    links = ', '.join(f'[{i}](../../{D.path(i).relative_to(ROOT)})' for i in range(-1,spec['parts']+1))
    print('# Can a joint location and no-halo model transfer to different galaxies?\n')
    print(f"Generated by `scripts/s3_arc_choice_report.py` from model, calibration and evaluation files {links}. "
          f"Fit on {len(fit['training'])} previous pairs, calibrated on {c} separate negatives, evaluated on "
          f"{n} additional galaxies. IDs are new for location development. Earlier classifier work "
          "used this source pool. All lenses are simulated using COSMOS galaxy stamps.\n")
    print(f"Parent mass in solar masses before truncation. Primary {masses[0]:g}. "
          "For each galaxy the positive views share position and standard-normal noise draws. "
          "The negative has independent draws. The search never receives those relationships. "
          f"Nearby means within {cfg['localization']} arcsec irrespective of cutoff. Hits must also "
          "strictly exceed the calibrated threshold. Quiet hits require a silent companion. "
          "Control uses the companion location for the alarm. Repeat counts identical wrong winners. "
          "Ranking compares positives to other galaxies’ negatives. False counts repeat across masses.\n")
    print('| Method | Mass | Cut | Cal flags | Nearby | Alarms | Hits | Quiet | False | Control | Repeat | Ranking |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    stats = {}
    for name,cut in cal['cuts'].items():
        negative = np.array([v[0][name][0] for v in refs])
        pairs = np.array([[v[name] for v in batch] for batch in outcomes])
        signals = pairs[...,0]
        thresholds,stats[name] = evaluate(negative,signals,pairs[...,1].astype(int),near,
                                        cfg['calibration_flags'],train,test)
        np.testing.assert_allclose(thresholds[0],cut)
        for j,m in enumerate(masses):
            rank = D.D.W.D.R.A.rate(signals[:,0],signals[:,j+1])
            print(f'| {name} | {m:g} | {cut:.4f} | {(negative>cut).sum()} | '+
                  ' | '.join(str(a[0].sum()) for a in stats[name][j].values())+f' | {rank:.4f} |')
    print(f"\nChoice minus joint. Rates with exploratory 95% ranges over {cfg['bootstrap']} "
          "paired whole-galaxy resamples. Calibration and evaluation resampled separately. "
          "The model is held fixed. No spread cannot establish equivalence.\n")
    print('| Mass | Nearby | Hits | Quiet | False | Wrong repeats |')
    print('|---|---:|---:|---:|---:|---:|')
    for j,m in enumerate(masses):
        a,b = stats['choice'][j],stats['joint'][j]
        delta = {k:a[k].mean(1)-b[k].mean(1) for k in ('near','hits','quiet','false','repeat')}
        if not j:
            eligible = np.quantile(delta['hits'][1:],.025)>0 and a['false'][0].mean()<=cfg['max_false_rate']
        print(f'| {m:g} | '+' | '.join(interval(v) for v in delta.values())+' |')
    print(f"\nPrimary lower bound above zero and negative rate at most {cfg['max_false_rate']:.1%} "
          f"— {'yes' if eligible else 'no'}. This is an exploratory comparison. "
          "It does not establish a real-sky detection limit.")


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify-catalog',action='store_true')
    report(parser.parse_args().verify_catalog)
