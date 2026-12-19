"""D-285. Restrict or restart the exterior lens fit on existing development cases."""
from pathlib import Path
import sys
import argparse
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_context as A
from lenser import arc_slope as solver, provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

D,S,C = A.D,A.S,A.C


def path(i):
    return ROOT/f'results/p6/s3_arc_slope_v1_{i}.json'


def inputs():
    meta,rows = A.inputs()
    return dict(meta=meta,original=[file_sha256(A.path(i)) for i in range(len(rows))],
                primary='restricted',secondary='best'),rows


def run(config,row,i):
    meta = config['meta']
    base = meta['base']
    cfg = base['config']
    old = read_results(A.path(i))
    if (D.archive(old,A.__file__,cfg['seed'])!=dict(meta,index=i)
            or row['images'][:2]!=old['results']['images'] or row['galaxy']!=old['results']['galaxy']):
        raise ValueError('wrong scene')
    S.setup(cfg)
    fields = A.arc_scale.fields(S.model,S.S.cosmo,cfg['scan'],np.array(meta['grid']),base['fraction'])
    regions = list(C.folds(S.model,cfg['annulus_arcsec']))
    if [[np.flatnonzero(t).tolist() for t in fold] for fold in regions]!=old['results']['folds']:
        raise ValueError('changed folds')
    result = dict(galaxy=row['galaxy'],images=row['images'][:2])
    for scene,y in zip(('control','small'),A.replay(row),strict=True):
        records = []
        for masks,ref in zip(regions,old['results'][scene],strict=True):
            rec = solver.evaluate(S.model,y,masks,fields)
            if rec['initial']!=ref['fit']:
                raise ValueError('original foreground mismatch')
            D.check(rec['original'],[item['matched'] for item in ref['cut']])
            records.append(rec)
        result[scene] = records
    return result


def summary(folds,method,grid):
    if any(method not in z for z in folds):
        return None
    records = [d for fold in folds for d in fold[method]]
    maps = np.asarray([d['scores'] for d in records])
    if maps.shape!=(4,2*len(grid)) or not np.isfinite(maps).all():
        raise ValueError('incomplete maps')
    values = maps.mean(0)
    return float(np.mean([d['loss'] for d in records])),float(values.max()),grid[values.argmax()%len(grid)]


def report(config,rows):
    meta=config['meta']
    cfg=meta['base']['config']
    grid=np.array(meta['grid'])
    print('# Does a simpler smooth-lens fit help?\n')
    print('D-285 · `scripts/s3_arc_slope.py --report` · [Original matched cut](P6_arc_context.md). '
          'Same controls, grid, detector windows and masses. Restricted removes the radial slope adjustment '
          'from the fit and its uncertainty. Best selects the lower exterior loss between the original fit '
          'and a free fit restarted from the restricted solution. No target counts enter this choice.\n')
    print('COSMOS | Method | Control loss | Injected loss | Control peak | Injected peak | Error (arcsec) | Near')
    print('---|---|---:|---:|---:|---:|---:|---:')
    n,chosen,failed,bound=0,0,0,0
    for i,row in enumerate(rows):
        doc=read_results(path(i))
        r=doc['results']
        if (D.archive(doc,__file__,cfg['seed'])!=dict(config,index=i) or row['images'][:2]!=r['images']
                or row['galaxy']!=r['galaxy']):
            raise ValueError('wrong record')
        for f in r['control']+r['small']:
            n+=1
            chosen+=int(f['selected']=='restart')
            failed+=int(bool(f['isothermal']['status'] or f['restart']['status']))
            bound+=int(f['isothermal']['lens_bound'])
        for method in ['original','restricted','best']:
            a,b=[summary(r[key],method,grid) for key in ['control','small']]
            name=f"[{r['galaxy']}](../../results/p6/{path(i).name}) | {method}"
            if a is None or b is None:
                print(name+' | unavailable | — | — | — | — | —')
                continue
            err=np.linalg.norm(b[2]-row['position'])
            print(f"{name} | {a[0]:.4f} | {b[0]:.4f} | {a[1]:.4f} | {b[1]:.4f} | {err:.4f} | "
                  f"{'yes' if err<=cfg['localization'] else 'no'}")
    print(f'\nRestart selected on {chosen}/{n} exterior fits. Failed alternatives {failed}. '
          f'Restricted fits at another lens bound {bound}. Location tolerance {cfg["localization"]:g} arcsec. '
          'A maximum is always returned for complete maps. Neither score scale is calibrated for alarms.')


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
        entry_point=__file__, dataset_version='D-277 fixed development cohort',repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('clean code required')
    result=run(config,rows[i],i)
    if stamp!=provenance.code_fingerprint(ROOT) or config!=inputs()[0]:
        raise ValueError('inputs changed')
    write_results(path(i),results=result,provenance=p)
    print('saved',path(i))


if __name__=='__main__':
    main()
