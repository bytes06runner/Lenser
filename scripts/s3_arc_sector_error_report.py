"""Read the frozen D-327 transfer screen. This does not adjust any halo scores."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_error as M
D = M.D
NAMES = ('none','self','learned')


def check(f):
    s = f['stats']
    for name in NAMES:
        m = s[name]
        if not np.isfinite([*m['mse'],*m['alignment'],m['power']]).all():
            raise ValueError('nonfinite value')
        np.testing.assert_allclose(np.array(s['none']['mse'])+m['power']-2*np.array(m['alignment']),
                                   m['mse'],rtol=1.e-7,atol=1.e-9)
    if len(f['held'])!=f['count'] or not f['count']:
        raise ValueError('bad window')
    a = np.asarray(f['signal_gram'])
    if not np.allclose(a,a.T) or np.linalg.eigvalsh(a).min() < -1.e-8:
        raise ValueError('invalid signal Gram matrix')


def read():
    plan,jobs,seed = M.inputs()
    doc = D.read_results(M.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,M.__file__,seed)!=plan:
        raise ValueError('incomplete or changed experiment')
    D.B.setup(plan['meta'])
    data = {}
    for (task,old),row in zip(jobs,doc['results']['rows'],strict=True):
        _,src,j,s,digest,sites = task
        g = src['galaxy']
        if (g,j,s,digest)!=(row['galaxy'],row['scene'],row['stream'],row['digest']):
            raise ValueError('changed exposure')
        for p,ref,r in zip(sites,old['records'],row['records'],strict=True):
            if (r['site']!=p or r['fit']['failed'] or len(r['folds'])!=4 or
                    not 0<r['kept']<r['available'] or r['available']!=len(ref['masks'][0])):
                raise ValueError('changed location or invalid fit')
            cfg = D.B.settings
            pos = D.B.grid[p]
            args = D.B.S.model,pos,cfg['widths'],cfg['axes']
            masks = D.P.aperture(*args)
            if [np.flatnonzero(q).tolist() for q in masks]!=ref['masks']:
                raise ValueError('parent mask changed')
            keep,sectors,_ = M.S.layout(*args)
            if keep.sum()!=r['kept'] or [np.flatnonzero(q).tolist() for q in sectors]!=[f['held'] for f in r['folds']]:
                raise ValueError('changed exterior or validation geometry')
            used = set()
            for f in r['folds']:
                check(f)
                if not j:
                    np.testing.assert_allclose(f['signal_gram'],0.)
                    np.testing.assert_allclose(f['direct'],0.)
                new = set(f['held'])
                if used & new or len(new)!=f['count'] or not new.issubset(ref['masks'][0]):
                    raise ValueError('invalid disjoint window')
                used.update(new)
            pair = data.setdefault((g,s),{}).setdefault(p,{})
            if j in pair:
                raise ValueError('duplicate')
            pair[j] = r
    if not data or any({s for k,s in data if k==g}!={0,1} for g,s in data):
        raise ValueError('empty or missing stream')
    return data


def summary(sites):
    control, paired, sig, signed, wins = [],[],[],[],[]
    for pair in sites.values():
        if set(pair)!={0,1}:
            raise ValueError('missing pair')
        by_window = []
        for c,i in zip(pair[0]['folds'],pair[1]['folds'],strict=True):
            if c['held']!=i['held']:
                raise ValueError('unmatched windows')
            values = np.array([c['stats'][k]['mse'] for k in NAMES])
            by_window.append(values)
            wins.append((values[2]<values[:2].min(0)).astype(int))
            signed.append(c['stats']['learned']['alignment'])
            sig.append(i['signal_gram'])
            ref = np.array(i['direct'])
            paired.append(np.r_[ref@ref,ref@(np.array(i['residual'])-c['residual'])])
        control.append(np.mean(by_window,axis=0))
    err = np.mean(control,axis=0)
    gram = np.sum(sig,axis=0)
    pairs = np.sum(paired,axis=0)
    if gram[0,0]<=0 or pairs[0]<=0:
        raise ValueError('undefined signal')
    return (err,np.mean(signed,axis=0),np.sum(wins,axis=0),len(wins),
            gram[0,1]/gram[0,0],gram[1,1]/gram[0,0],pairs[1:]/pairs[0])


def transfer(m):
    x = np.array(m)
    if x.ndim!=3 or not len(x) or x.shape[1:]!=(3,3) or not np.isfinite(x).all():
        raise ValueError('incomplete metrics')
    return np.all(x[:,2,:2] < x[:,:2,:2].min(axis=1),axis=0)


def fmt(seq):
    return ' | '.join(f'{v:.7f}' for v in seq)


def main():
    data = read()
    rows = {k:summary(v) for k,v in data.items()}
    metrics = np.array([v[0] for v in rows.values()])
    results = transfer(metrics)
    records = [r for sites in data.values() for pair in sites.values() for r in pair.values()]
    fractions = [r['kept']/r['available'] for r in records]
    print('# Can a reconstruction error learned on other arcs predict a hidden window?\n')
    print(f'D-327 · [Archive](../../results/p6/{M.PATH.name}) · [Method](../research/P6_arc_sector_error.md). '
          f'{len(records)} fits on {len(set(g for g,s in rows))} development galaxies. '
          f'{sum(len(r["folds"]) for r in records)} window checks across exposures and masks. '
          f'{sum(r["fit"]["final"]["lens_bound"] for r in records)} lens-bound fits. '
          f'The fit retains {min(fractions):.1%} to {max(fractions):.1%} of each original exterior.\n')
    print(f'## Transfer screen — {"pass" if results.all() else "fail"}\n')
    for n,k in enumerate(('Observed','Conditional mean','Smooth reference')):
        wins = metrics[:,2,n]<metrics[:,:2,n].min(axis=1)
        print(f'- {k} error lower than both alternatives in {wins.sum()}/{len(rows)} galaxy–stream groups.')
    print('\nMean squared error, lower is better. Same whitening for all predictions. '
          'The first two metrics must improve in every group. Self uses the D-281 principle '
          'on these masks. Each window then each disk receives equal weight. '
          'The final column counts conditional mean wins within the group.\n')
    print('Galaxy | Stream | Observed none | Self | Learned | Conditional none | Self | Learned | '
          'Smooth none | Self | Learned | Conditional wins')
    print('---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for (g,s),(err,_,wins,n,*_) in rows.items():
        print(f"{g} | {'AB'[s]} | "+fmt(err.T.ravel())+f' | {wins[1]}/{n}')
    print('\n## Signed transfer and halo safety\n')
    print('First columns are mean whitened inner products with the learned correction on controls. '
          'The injection columns give the frozen linear response along the original residualized '
          'injection and the retained energy ratio. A value of one retains the original. '
          'Paired columns are independent-refit changes projected along the same reference '
          'in raw counts, normalized by its energy, pooled within group.\n')
    print('Galaxy | Stream | Observed | Conditional | Smooth | Frozen response | Energy ratio | Paired none | Paired self | Paired learned')
    print('---|---|---:|---:|---:|---:|---:|---:|---:|---:')
    for (g,s),(_,signed,_,_,ratio,energy,paired) in rows.items():
        print(f"{g} | {'AB'[s]} | "+fmt([*signed,ratio,energy,*paired]))
    print('\nError prediction only. Signal diagnostics use simulated changes. No modified detector scores, '
          'thresholds, fresh galaxies or blind localization.')


if __name__=='__main__':
    main()
