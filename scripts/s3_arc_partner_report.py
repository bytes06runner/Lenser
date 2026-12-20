"""Verify the archived calibration-free partner comparisons and produce tables."""
from pathlib import Path
import sys
import argparse
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_partner as B
from lenser.results_io import read_results


def verify_selection(d, mask, spec, *, fallback=True):
    sel = d['selection']
    left,right = sel['high'],sel['low']
    n = sel['n']
    if sel['pool'] != len(mask) or n < 0 or n > len(mask)*spec['max_sector_fraction']:
        raise ValueError('bad selection size')
    seen = set()
    for r in [left,right]:
        if set(r) != {'ids','overlap','support','predicted','radius'}:
            raise ValueError('incomplete donor metadata')
        if (any(len(v)!=n for v in r.values()) or not set(r['ids']).issubset(mask)
                or len(set(r['ids']))!=n or seen.intersection(r['ids'])):
            raise ValueError('bad match')
        seen.update(r['ids'])
        if n and (min(r['support']) < spec['min_grid_support'] or
                  not 0 <= min(r['overlap']) <= max(r['overlap']) <= 1.+1.e-8):
            raise ValueError('bad support')
    if n:
        if (sel['target_support'] < spec['min_grid_support'] or
                min(left['overlap']) - max(right['overlap']) < spec['min_overlap_difference']-1.e-12):
            raise ValueError('no contrast')
    elif fallback:
        for k in ('low','high'):
            B.D.check(d['arms'][k],d['arms']['context'])
    elif d['arms']:
        raise ValueError('unexpected scores for empty selection')


def verified(kind):
    plan,tasks = B.inputs(kind)
    doc = read_results(B.path(kind))
    if (not doc['results']['complete'] or
            B.D.archive(doc,B.__file__,plan['meta']['base']['config']['seed']) != plan):
        raise ValueError('different partner study')
    ring = kind=='ring'
    n = len(plan['meta']['grid']) if ring else 1
    out = {}
    for (i,row,j,s,digest,sites),r in zip(tasks,doc['results']['rows'],strict=True):
        if (r['galaxy'],r['scene'],r['stream'],r['digest']) != (row['galaxy'],j,s,digest):
            raise ValueError('wrong control')
        records = r['records']
        if len(records) != (plan['axes'] if ring else len(sites)):
            raise ValueError('wrong regions')
        if ring and j==s:
            ref = read_results(B.R.path(i))['results']
            B.replay(records,ref[B.U.W.KEYS[j]],ref['folds'])
        for z in records:
            if z['fit']['failed'] or len(z['directions']) != (2 if ring else 1):
                raise ValueError('incomplete fit')
            for ix,d in enumerate(z['directions']):
                verify_selection(d,z['masks'][2-ix],plan['spec'])
                for k in B.ARMS:
                    a = d['arms'][k]
                    if (np.shape(a['scores']) != (2*n,) or np.shape(a['energy']) != (2*n,) or
                            not np.isfinite([a['scores'],a['energy']]).all() or min(a['energy'])<0 or
                            not np.isfinite([a['loss'],a['rmse'],a['mse'],a['variance']]).all()):
                        raise ValueError('invalid arm')
        out.setdefault(row['galaxy'],dict(position=row['position'],sites=sites,views={}))['views'][j,s]=records
    return plan,out


def directions(folds):
    return [d for z in folds for d in z['directions']]


def header(plan,items):
    kind = plan['kind']
    spec = plan['spec']
    records = [v for obj in items.values() for v in obj['views'].values()]
    folds = [f for group in records for f in group]
    selections = [d['selection'] for group in records for d in directions(group)]
    used = [z for z in selections if z['n']]
    bound = sum(z['fit']['final']['lens_bound'] for z in folds)
    print(f"[Archive](../../results/p6/{B.path(kind).name}) · [Protocol](../research/P6_arc_partner.md) · "
          "[Review](../audits/P6_arc_partner_review.md)\n")
    print(f"Previously studied development simulations. {len(items)} galaxies, {len(records)} views including "
          f"controls and both streams. {bound}/{len(folds)} masked fits reached a lens bound. "
          f"{len(used)}/{len(selections)} directions have partner matches. Other directions keep the context prediction. "
          "Streams share a galaxy. Paired scenes within a stream share standardized noise.\n")
    if used:
        def values(k,field):
            return np.concatenate([r[k][field] for r in used])
        print(f"Paired pixels {sum(z['n'] for z in used)} across directions. Median overlap "
              f"{np.median(values('high','overlap')):.5f} versus {np.median(values('low','overlap')):.5f}. "
              f"Median absolute radius difference {np.median(abs(values('high','radius')-values('low','radius'))):.4f}″. "
              f"Median absolute log(1 + predicted counts) difference "
              f"{np.median(abs(np.log1p(values('high','predicted'))-np.log1p(values('low','predicted')))):.4f}.\n")
    print('Context hides the entire opposite sector. High and low add equal numbers of pixels. '
          'All adds the entire sector. Lower loss is better.\n')
    print('COSMOS | Scene | Context loss | Low loss | High loss | All loss | High minus low')
    print('---|---|---:|---:|---:|---:|---:')
    for gal,r in items.items():
        for j,name in enumerate(B.U.W.KEYS):
            ds = [d for s in (0,1) for d in directions(r['views'][j,s])]
            vals = [np.mean([d['arms'][k]['loss'] for d in ds]) for k in B.ARMS]
            print(f"{gal} | {name} | "+' | '.join(f'{x:.6f}' for x in [*vals,vals[2]-vals[1]]))
    print('\nAverages give equal weight to the directions and streams within a galaxy.\n')


def patch(plan, items):
    print('# D-307 · Can a partner predict a hidden candidate patch?\n')
    header(plan,items)
    base = plan['meta']['base']
    masses = base['config']['scan']['mass']*np.array([1.,base['fraction']])
    print('Fixed D-306 sites selected with prior knowledge of the images. '
          'Score is the Gaussian quadratic gain for the stated mass. '
          'Energy is the squared whitened halo response. Alignment equals score plus half the energy. Control and injected scores use separate fits.\n')
    print('COSMOS | Site | Stream | Scene | Pairs | Loss high − low | Mass (solar) | Score context | Score low | Score high | Energy low | Energy high | Alignment low | Alignment high')
    print('---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for gal,r in items.items():
        for i,site in enumerate(r['sites']):
            for s in (0,1):
                for j,scene in enumerate(B.U.W.KEYS):
                    d = r['views'][j,s][i]['directions'][0]
                    arms = d['arms']
                    contrast = arms['high']['loss']-arms['low']['loss']
                    for m,mass in enumerate(masses):
                        vals = [arms[k]['scores'][m] for k in B.ARMS[:3]]
                        vals += [arms[k]['energy'][m] for k in ('low','high')]
                        vals += [arms[k]['scores'][m]+.5*arms[k]['energy'][m] for k in ('low','high')]
                        print(f"{gal} | {site} | {'AB'[s]} | {scene} | {d['selection']['n']} | "
                              f"{contrast:+.5f} | {mass:g} | "+' | '.join(f'{v:.5f}' for v in vals))
    print('\nA different patch changes the observations used for prediction. These scores cannot rank sites across patches.')


def ring(plan, items):
    print('# D-308 · Can opposite-orientation partners improve search locations?\n')
    header(plan,items)
    meta = plan['meta']
    grid = np.array(meta['grid'])
    tol = meta['base']['config']['localization']
    counts = {k:[] for k in B.ARMS}
    print(f'Search {len(grid)} positions at both masses. Near means within {tol:g}″. '
          'Gap is the best nearby score minus the best distant one. Sites ignore mass. '
          'No threshold is applied.\n')
    print('COSMOS | Stream | Partner | Control site | Injected site | Control peak | Injected peak | Error (″) | Gap')
    print('---|---|---|---:|---:|---:|---:|---:|---:')
    for gal,r in items.items():
        for s in (0,1):
            for k in B.ARMS:
                maps = [B.P.average(r['views'][j,s],k) for j in (0,1)]
                a,b,values = B.U.compare(*maps,grid,r['position'],tol)
                counts[k].append((values[2]<=tol,a==b))
                print(f"{gal} | {'AB'[s]} | {k} | {a} | {b} | "+' | '.join(f'{v:.5f}' for v in values[:4]))
    print('\nPartner | Nearby guesses | Galaxies nearby in both streams | Same site on control and injection')
    print('---|---:|---:|---:')
    for k,values in counts.items():
        close,same = np.array(values).T
        print(f'{k} | {sum(close)}/{len(close)} | {close.reshape(-1,2).all(1).sum()}/{len(items)} | {sum(same)}/{len(same)}')
    print('\nThese are dependent forced guesses. No new alarm decisions, discovery claims or independent validation.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('kind',choices=('patch','ring'))
    kind = ap.parse_args().kind
    (patch if kind=='patch' else ring)(*verified(kind))
