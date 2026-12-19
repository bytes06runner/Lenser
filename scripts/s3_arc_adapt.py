"""D-286. Relax the source penalty only in predicted bright regions."""
from pathlib import Path
import argparse
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_slope as B
from lenser import arc_adapt as adapt, provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

A,C,D,S=B.A,B.C,B.D,B.S


def path(i):
    return ROOT/f'results/p6/s3_arc_adapt_v1_{i}.json'


def inputs():
    meta,rows = A.inputs()
    return dict(meta=meta,original=[file_sha256(A.path(i)) for i in range(len(rows))],
                primary='adaptive',secondary='relaxed',relax=2.),rows


def run(config,row,i):
    meta=config['meta']
    base=meta['base']
    cfg=base['config']
    old=read_results(A.path(i))
    if (D.archive(old,A.__file__,cfg['seed'])!=dict(meta,index=i) or
            row['images'][:2]!=old['results']['images'] or row['galaxy']!=old['results']['galaxy']):
        raise ValueError('wrong scene')
    S.setup(cfg)
    fields=A.arc_scale.fields(S.model,S.S.cosmo,cfg['scan'],np.array(meta['grid']),base['fraction'])
    regions=list(C.folds(S.model,cfg['annulus_arcsec']))
    result=dict(galaxy=row['galaxy'],images=row['images'][:2])
    for key,y in zip(['control','small'],A.replay(row),strict=True):
        result[key]=[]
        for masks,z in zip(regions,old['results'][key],strict=True):
            record=adapt.score(S.model,y,masks,fields,config['relax'])
            if record['fit']!=z['fit']:
                raise ValueError('changed foreground')
            D.check(record['original'],[d['matched'] for d in z['cut']])
            result[key].append(record)
    return result


def report(config,rows):
    cfg=config['meta']['base']['config']
    grid=np.array(config['meta']['grid'])
    print('# Should bright source features be smoothed less?\n')
    print('D-286 · `scripts/s3_arc_adapt.py --report` · [Earlier fit](P6_arc_context.md). '
          'The exterior lens fit and templates stay fixed. Adaptive allows larger differences near bright '
          'source nodes. Relaxed permits the same maximum flexibility everywhere. Lower loss is better.\n')
    print('COSMOS | Penalty | Control loss | Injection loss | Control peak | Injection peak | Error (arcsec) | Near')
    print('---|---|---:|---:|---:|---:|---:|---:')
    for i,row in enumerate(rows):
        doc=read_results(path(i))
        r=doc['results']
        if (D.archive(doc,__file__,cfg['seed'])!=dict(config,index=i) or row['images'][:2]!=r['images']
                or row['galaxy']!=r['galaxy']):
            raise ValueError('wrong record')
        for method in ['original','adaptive','relaxed']:
            a,b=[B.summary(r[key],method,grid) for key in ['control','small']]
            err=np.linalg.norm(b[2]-row['position'])
            print(f"[{r['galaxy']}](../../results/p6/{path(i).name}) | {method} | "
                  f"{a[0]:.4f} | {b[0]:.4f} | {a[1]:.4f} | {b[1]:.4f} | {err:.4f} | "
                  f"{'yes' if err<=cfg['localization'] else 'no'}")
    print(f"\nOriginal tolerance {cfg['localization']:g} arcsec. No alarm cutoff. Covariance changes with smoothing.")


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
    p=provenance.collect(seed=config['meta']['base']['config']['seed'],config=dict(config,index=i,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-277 fixed development cohort',repo_root=ROOT,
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
