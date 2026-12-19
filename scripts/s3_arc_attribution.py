"""D-280. Why did a distant peak beat the strongest nearby candidate?"""
import argparse
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_trace as T, s3_arc_ring as B
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

A,C,D,S = T.A,T.C,T.D,T.S


def path(i):
    return ROOT/f'results/p6/s3_arc_attribution_v1_{i}.json'


def inputs():
    cfg,rows = B.inputs()
    files = [T.PATH]+[B.path(i) for i in range(len(rows))]
    return dict(records=[file_sha256(f) for f in files],protocol=cfg),rows


def contrast(folds,grid,pos,tol):
    """Separate selection from comparisons at the two observed winners."""
    near = np.tile(np.linalg.norm(grid-pos,axis=1)<=tol,2)
    if not near.any() or near.all():
        raise ValueError('missing comparison')
    q = {k:np.mean([z['matched'][k] for z in folds],axis=0)
         for k in ('signal','baseline','noise','cost')}
    scores = T.maps(q)
    observed = scores['observed']
    i,j = [int(np.where(region,observed,-np.inf).argmax()) for region in (near,~near)]
    gap = {k:float(v[i]-v[j]) for k,v in q.items()}
    gap['cost'] *= -1
    np.testing.assert_allclose(sum(gap.values()),observed[i]-observed[j],atol=1.e-8)
    distance = lambda a: float(np.linalg.norm(grid[np.argmax(a)%len(grid)]-pos))
    good = [T.maps(z['matched'])['observed'] for z in folds if not z['bound']]
    return dict(near=i,far=j,margin=float(observed[i]-observed[j]),terms=gap,
                errors={k:distance(v) for k,v in scores.items()},
                omit_bound=distance(np.mean(good,axis=0)) if 0<len(good)<len(folds) else None,
                mean_energy=float(np.mean([z['matched']['energy'] for z in folds])))


def run(config,rows,i):
    protocol = config['protocol']
    meta = protocol['meta']
    cfg = meta['base']['config']
    S.setup(cfg)
    grid = np.array(meta['grid'])
    fields = A.arc_scale.fields(S.model,S.S.cosmo,cfg['scan'],grid,meta['base']['fraction'])
    row = rows[i]
    prior = read_results(T.PATH)
    if D.archive(prior,T.__file__,cfg['seed'])!=dict(original=protocol['original']):
        raise ValueError('wrong trace')
    result = dict(galaxy=row['galaxy'])
    for kind,mod,plan,regions in [
        ('rectangles',A,meta,C.folds(S.model,cfg['annulus_arcsec'])),
        ('sectors',B,protocol,B.ring.sectors(S.model,cfg['annulus_arcsec'],protocol['axes']))]:
        old = read_results(mod.path(i))
        record = old['results']
        if (D.archive(old,mod.__file__,cfg['seed'])!=dict(plan,index=i) or
                record['images']!=row['images'][:2] or record['galaxy']!=row['galaxy']):
            raise ValueError('changed cohort')
        trial = T.trace_pair(meta,row,record,fields,regions=regions,check_scramble=True)
        if kind=='rectangles':
            for new,saved in zip(trial['folds'],prior['results']['records'][i]['folds'],strict=True):
                D.check({k:new[k] for k in saved},saved)
        result[kind] = contrast(trial['folds'],grid,row['position'],cfg['localization'])
    return result


def report(config,rows):
    seed = config['protocol']['meta']['base']['config']['seed']
    print('# Why did another location win?\n')
    print('D-280 · `scripts/s3_arc_attribution.py --report` · '
          '[Rectangle scan](P6_arc_context.md) · [Sector scan](P6_arc_ring.md).\n')
    print('Matched cut score of the best nearby candidate minus that of the strongest distant one. '
          'The candidates are fixed at the observed winners. Negative terms favour the distant candidate. '
          'Cost includes its minus sign. The final columns instead re-rank the grid after dropping terms and '
          'give the error in arcseconds. These changes require simulation truth.\n')
    print('Galaxy | Layout | Margin | Injection | Cost | Baseline | Noise | Observed | Signal only | Drop noise | Drop baseline | Omit bounds')
    print('---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for i,row in enumerate(rows):
        doc = read_results(path(i))
        r = doc['results']
        if D.archive(doc,__file__,seed)!=dict(config,index=i) or r['galaxy']!=row['galaxy']:
            raise ValueError('changed record')
        for k in ('rectangles','sectors'):
            v = r[k]
            gap = [v['margin']]+[v['terms'][p] for p in ('signal','cost','baseline','noise')]
            err = [v['errors'][p] for p in ('observed','signal_only','without_noise','without_baseline')]
            x = '—' if v['omit_bound'] is None else f"{v['omit_bound']:.3f}"
            print(f"[{r['galaxy']}](../../results/p6/{path(i).name}) | {k} | "+
                  ' | '.join([f'{g:+.3f}' for g in gap]+[f'{e:.3f}' for e in err]+[x]))
    print('\nThe replay checks all context, matched and disrupted Gaussian cut maps on injected exposures. '
          'Noise and smooth-source terms still depend on the fitted expansion point. No alarm threshold.')


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write',type=int)
    mode.add_argument('--report',action='store_true')
    args = parser.parse_args()
    config,rows = inputs()
    if args.report:
        return report(config,rows)
    i = args.write
    if not 0<=i<len(rows) or path(i).exists():
        raise ValueError('new record in fixed cohort required')
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=config['protocol']['meta']['base']['config']['seed'],
        config=dict(config,index=i,fingerprint=stamp),entry_point=__file__,
        dataset_version='D-277 and D-279 injected development exposures',repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('clean code required')
    result = run(config,rows,i)
    if stamp!=provenance.code_fingerprint(ROOT) or inputs()[0]!=config:
        raise ValueError('changed inputs')
    write_results(path(i),results=result,provenance=p)
    print('saved',path(i))


if __name__=='__main__':
    main()
