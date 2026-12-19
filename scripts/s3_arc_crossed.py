"""D-287. Cross isothermal fitting with the adaptive prior, without tuning."""
from pathlib import Path
import sys
import argparse
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_adapt as V
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

B,A,D,S,C = V.B,V.A,V.D,V.S,V.C


def path(i):
    return ROOT/f'results/p6/s3_arc_crossed_v1_{i}.json'


def inputs():
    cfg,rows=V.inputs()
    return dict(prior=cfg,adapt=[file_sha256(V.path(i)) for i in range(len(rows))],
                slope=[file_sha256(B.path(i)) for i in range(len(rows))]),rows


def parent(module,i,row,config):
    doc = read_results(module.path(i))
    expected = dict(config['prior'],index=i)
    if module is B:
        expected.update(primary='restricted',secondary='best')
        del expected['relax']
    if D.archive(doc,module.__file__,expected['meta']['base']['config']['seed'])!=expected:
        raise ValueError('wrong parent')
    r = doc['results']
    if row['galaxy']!=r['galaxy'] or row['images'][:2]!=r['images']:
        raise ValueError('unexpected scene')
    return r


def run(config,row,i):
    prior=config['prior']
    meta=prior['meta']
    base=meta['base']
    cfg=base['config']
    old=parent(B,i,row,config)
    S.setup(cfg)
    fields=A.arc_scale.fields(S.model,S.S.cosmo,cfg['scan'],np.array(meta['grid']),base['fraction'])
    regions=list(C.folds(S.model,cfg['annulus_arcsec']))
    result=dict(galaxy=row['galaxy'],images=row['images'][:2])
    for key,y in zip(['control','small'],A.replay(row),strict=True):
        result[key]=[]
        for masks,z in zip(regions,old[key],strict=True):
            record=V.adapt.score(S.model,y,masks,fields,prior['relax'],isothermal=True)
            D.check(record['fit'],z['isothermal'])
            D.check(record['original'],z['restricted'])
            result[key].append(record)
    return result


def margin(records,method,grid,position,tol):
    q=np.mean([v['scores'] for r in records for v in r[method]],axis=0)
    mask=np.tile(np.linalg.norm(grid-position,axis=1)<=tol,2)
    return q[mask].max()-q[~mask].max()


def report(config,rows):
    meta=config['prior']['meta']
    cfg=meta['base']['config']
    grid=np.array(meta['grid'])
    print('# Does the combined correction change the winner?\n')
    print('D-287 · `scripts/s3_arc_crossed.py --report` · [Lens fit](P6_arc_slope.md) · '
          '[Source prior](P6_arc_adapt.md). Same development images and matched detector. '
          'Gap is best nearby minus best distant score, after ranking all positions. '
          'The post hoc combined arm is isothermal plus adaptive.\n')
    print('COSMOS | Lens | Prior | Control loss | Injection loss | Control peak | Gap | Error (arcsec) | Near')
    print('---|---|---|---:|---:|---:|---:|---:|---:')
    for i,row in enumerate(rows):
        doc=read_results(path(i))
        if D.archive(doc,__file__,cfg['seed'])!=dict(config,index=i):
            raise ValueError('changed record')
        r=doc['results']
        if row['galaxy']!=r['galaxy'] or row['images'][:2]!=r['images']:
            raise ValueError('wrong pair')
        for name,z in [('free',parent(V,i,row,config)),('isothermal',r)]:
            for k in ['original','adaptive','relaxed']:
                a,b=[B.summary(z[s],k,grid) for s in ['control','small']]
                err=np.linalg.norm(b[2]-row['position'])
                gap=margin(z['small'],k,grid,row['position'],cfg['localization'])
                print(f"[{r['galaxy']}](../../results/p6/{path(i).name}) | {name} | {k} | "
                      f"{a[0]:.4f} | {b[0]:.4f} | {a[1]:.4f} | {gap:+.4f} | {err:.4f} | "
                      f"{'yes' if err<=cfg['localization'] else 'no'}")
    print(f"\nLocation tolerance {cfg['localization']:g} arcsec. Loss includes uncertainty. "
          "Scores are uncalibrated, and the same galaxies appear throughout.")


def main():
    ap=argparse.ArgumentParser()
    mode=ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write',type=int)
    mode.add_argument('--report',action='store_true')
    args=ap.parse_args()
    config,rows=inputs()
    if args.report:
        return report(config,rows)
    i=args.write
    if not 0<=i<len(rows) or path(i).exists():
        raise ValueError('new cohort record required')
    stamp=provenance.code_fingerprint(ROOT)
    p=provenance.collect(seed=config['prior']['meta']['base']['config']['seed'],
        config=dict(config,index=i,fingerprint=stamp),entry_point=__file__,
        dataset_version='Fixed D-285 and D-286 scenes',repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('clean code required')
    result=run(config,rows[i],i)
    if stamp!=provenance.code_fingerprint(ROOT) or inputs()[0]!=config:
        raise ValueError('changed inputs')
    write_results(path(i),results=result,provenance=p)
    print('saved',path(i))


if __name__=='__main__':
    main()
