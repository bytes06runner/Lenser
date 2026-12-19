"""D-279. Cover the full annulus on the same spent simulations."""
import argparse
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_context as A
from lenser import arc_ring as ring, provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

D,S = A.D,A.S
PAIRS = 4


def path(i):
    return ROOT/f'results/p6/s3_arc_ring_v1_{i}.json'


def inputs():
    base,rows = A.inputs()
    parents = [file_sha256(A.path(i)) for i in range(len(rows))]
    return dict(meta=base,original=parents,axes=PAIRS,primary='matched Gaussian',
                df=base['base']['config']['conjugate']['student_df']),rows


def run(config,row):
    base = config['meta']['base']
    cfg = base['config']
    S.setup(cfg)
    fields = A.arc_scale.fields(S.model,S.S.cosmo,cfg['scan'],np.array(config['meta']['grid']),base['fraction'])
    regions = ring.sectors(S.model,cfg['annulus_arcsec'],config['axes'])
    out = dict(galaxy=row['galaxy'],images=row['images'][:2],
               folds=[[np.flatnonzero(q).tolist() for q in t] for t in regions])
    for label, image in zip(('control','small'), A.replay(row),strict=True):
        records = A.blind(S.model,image,regions,fields)
        for r in records:
            for key in ['variance_proxy','fixed','joint']:
                r.pop(key,None)
        out[label] = records
    return out


def masks(r,side):
    def make(ids):
        z = np.zeros(side**2,dtype=bool)
        z[ids] = True
        return z
    return [[make(q) for q in f] for f in r['folds']]


def report(config,rows):
    meta = config['meta']
    cfg = meta['base']['config']
    grid = np.array(meta['grid'])
    df = config['df']
    print('# Does covering the annulus help locate the halo?\n')
    print('D-279 · `scripts/s3_arc_ring.py --report` · [Rectangular baseline](P6_arc_context.md). '
          'Exploratory ranking on the same previously examined simulations. No alarm threshold.\n')
    print('Sector records — '+', '.join(f"[{row['galaxy']}](../../results/p6/{path(i).name})"
                                       for i,row in enumerate(rows))+'.\n')
    print("The primary comparison is matched Gaussian sector versus rectangle error. "
          "The alternative allows an independent scale per window using a multivariate Student distribution "
          f"with {df:g} degrees of freedom. Distances are arcseconds. Tolerance {cfg['localization']:g}.\n")
    print('Galaxy | Windows | Failures | Bound fits | Predicted pixels | Control loss alone → matched | Injected loss alone → matched')
    print('---|---|---:|---:|---:|---:|---:')
    lines = []
    for i,row in enumerate(rows):
        for kind,source,expected in [('rectangles',A,meta),('sectors',sys.modules[__name__],config)]:
            doc = read_results(source.path(i))
            if D.archive(doc,source.__file__,cfg['seed'])!=dict(expected,index=i):
                raise ValueError('changed provenance')
            r = doc['results']
            if (r['images'], r['galaxy'])!=(row['images'][:2],row['galaxy']):
                raise ValueError('wrong scene')
            side = int(np.sqrt(max(max(ids) for fold in r['folds'] for ids in fold)+1))
            if side*side-1 != max(max(ids) for fold in r['folds'] for ids in fold):
                raise ValueError('unexpected corner exclusion')
            regions = masks(r,side)
            n = sum(int(a.sum()+b.sum()) for _,a,b in regions)
            fits = r['control']+r['small']
            failed = sum(z['fit']['failed'] for z in fits)
            bounds = sum(z['fit'].get('final',{}).get('lens_bound',False) for z in fits)
            prefix = f"{r['galaxy']} | {kind} | {failed} | {bounds} | {n}"
            if failed:
                print(prefix+' | — | —')
                continue
            def losses(key):
                return ' → '.join(f"{np.mean([z[arm]['loss'] for f in r[key] for z in f['cut']]):.3f}"
                                  for arm in ['context','matched'])
            print(f"{prefix} | {losses('control')} | {losses('small')}")
            for arm in ['context','matched','scrambled']:
                for name,nu in [('Gaussian',None),('Student',df)]:
                    def winner(key):
                        values = ring.combine(r[key],arm,regions,nu)
                        if values.shape!=(2*len(grid),) or not np.isfinite(values).all():
                            raise ValueError('invalid maps')
                        return values.max(),grid[values.argmax()%len(grid)]
                    neg,npos = winner('control')
                    pos,xy = winner('small')
                    error = np.linalg.norm(xy-row['position'])
                    gap = np.linalg.norm(npos-xy)
                    lines.append(f"{r['galaxy']} | {kind} | {arm} | {name} | {neg:.3f} | {pos:.3f} | "
                                 f"{gap:.3f} | {error:.3f} | {'yes' if error<=cfg['localization'] else 'no'}")
    print('\nLoss comparisons use the same pixels within a row. Neither the target pixels nor score scales '
          'are identical across window layouts. A forced maximum can be close by chance.\n')
    print('Galaxy | Windows | Donor | Score | Control peak | Injection peak | Peak separation | Error | Near')
    print('---|---|---|---|---:|---:|---:|---:|---')
    print(*lines,sep='\n')


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write',type=int)
    mode.add_argument('--report',action='store_true')
    args = parser.parse_args()
    config,rows = inputs()
    if args.report:
        return report(config,rows)
    i=args.write
    if not 0<=i<len(rows) or path(i).exists():
        raise ValueError('new record in fixed cohort required')
    stamp = provenance.code_fingerprint(ROOT)
    p=provenance.collect(seed=config['meta']['base']['config']['seed'],config=dict(config,index=i,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-277 fixed development pairs',repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('clean code required')
    result = run(config,rows[i])
    if stamp!=provenance.code_fingerprint(ROOT) or inputs()[0]!=config:
        raise ValueError('changed inputs')
    write_results(path(i),results=result,provenance=p)
    print('saved',path(i))


if __name__=='__main__':
    main()
