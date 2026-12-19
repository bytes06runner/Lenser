"""D-277. Opposite detector windows and a provisional blind scan on spent pairs."""
import argparse
import hashlib
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_donor as D, s3_arc_donor_repeat as B
from lenser import arc_context as C, arc_scale, provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results
from lenser.source_grid import hats

S = D.S
METHODS = ('fixed','cut','joint')


def path(i):
    return ROOT/f'results/p6/s3_arc_context_v1_{i}.json'


def inputs():
    meta,grid,_,rows = D.R.plan()
    cfg = meta['base']['config']
    parents = [D.PATH,B.PATH]
    saved = []
    for name,module in zip(parents,[D,B]):
        doc = read_results(name)
        producer = doc['provenance']['git_commit']
        expected = (D.inputs()[0] if module==D else
                    dict(retention=file_sha256(D.R.PATH), first=file_sha256(D.PATH),
                         entry=D.committed_sha(producer,'scripts/s3_arc_donor.py'),order=list(B.ORDER)))
        if D.archive(doc,module.__file__,cfg['seed']) != expected:
            raise ValueError('changed donor experiment')
        saved.extend([doc['results']] if module==D else doc['results']['records'])
    if [0,*B.ORDER] != list(range(len(saved))):
        raise ValueError('nonconsecutive cohort')
    rows = rows[:len(saved)]
    for row, ref in zip(rows,saved,strict=True):
        if (row['galaxy'],row['images'][:2]) != (ref['galaxy'],ref['images']):
            raise ValueError('wrong scene order')
    return dict(base=meta['base'], parents=[file_sha256(p) for p in parents],
                grid=grid.tolist(), methods=list(METHODS), primary='cut'), rows


def crop(a,n):
    i=(len(a)-n)//2
    return a[i:i+n,i:i+n]


def replay(row):
    mu,_,small = D.R.exposures(row)
    seed = np.random.SeedSequence(S.cfg['seed'],spawn_key=tuple(row['id']))
    blank = S.observe(mu, S.model.f.sky, seed, S.cfg['noise_stream'])
    if hashlib.sha256(blank.tobytes()).hexdigest()!=row['images'][0]:
        raise ValueError('control mismatch')
    return [crop(a,S.model.f.n) for a in (blank,small)]


def blind(model, image, regions, fields):
    """This interface has no injection or smooth truth and no companion exposure."""
    records = []
    for masks in regions:
        try:
            records.append(C.infer(model,image,masks,fields))
        except (np.linalg.LinAlgError, RuntimeError, ValueError) as exc:
            records.append(dict(fit=dict(failed=True,error=f'{type(exc).__name__}: {exc}')))
    return records


def oracle(row, regions, images, results):
    """Diagnostic only, never used to build the location maps."""
    parts = S.sim.draw('no_sub',np.random.SeedSequence(S.cfg['seed'],spawn_key=tuple(row['id'])))
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    params = parts.lens_kw[:2]+S.A.simulator.angular(parts,'MULTIPOLE_ELL')
    m = S.model
    f = m.f
    dx,dy = S.sim._lens_model(names,None).alpha(f.x,f.y,params)
    source = m.blur@hats(f.x-dx,f.y-dy,m.n,m.step)
    prior = C.precision(m.n,m.cfg['smooth_width'])
    for image,records in zip(images,results,strict=True):
        for masks,r in zip(regions,records,strict=True):
            if r['fit']['failed']:
                continue
            y = image.ravel()
            keep,a,b = masks
            post = C.predict(source*r['peak'],prior,keep,a|b,y,np.asarray(r.pop('variance_proxy')))
            r['oracle'] = C.experiment(post,y,masks)


def run(meta,row):
    base = meta['base']
    cfg = base['config']
    S.setup(cfg)
    m = S.model
    fields = arc_scale.fields(m,S.S.cosmo,cfg['scan'],np.array(meta['grid']),base['fraction'])
    regions = list(C.folds(m,cfg['annulus_arcsec']))
    images = replay(row)
    result = [blind(m,y,regions,fields) for y in images]
    oracle(row,regions,images,result)
    return dict(galaxy=row['galaxy'],images=row['images'][:2],
                folds=[[np.flatnonzero(q).tolist() for q in masks] for masks in regions],
                control=result[0], small=result[1])


def peak(records,method,arm,grid):
    scores = np.array([d[arm]['scores'] for r in records for d in r[method]])
    if scores.shape!=(4,2*len(grid)) or not np.isfinite(scores).all():
        raise ValueError('incomplete search')
    combined = scores.mean(0)
    return grid[combined.argmax()%len(grid)], float(combined.max())


def report(meta,rows):
    cfg = meta['base']['config']
    grid = np.array(meta['grid'])
    checked = []
    for i,row in enumerate(rows):
        doc = read_results(path(i))
        if D.archive(doc,__file__,cfg['seed'])!=dict(meta,index=i):
            raise ValueError('changed record')
        r = doc['results']
        if (r['images'],r['galaxy'])!=(row['images'][:2],row['galaxy']):
            raise ValueError('wrong pair')
        checked.append(r)
    print('# Inferring the lens from outside the prediction regions\n')
    print('D-277 · Previously examined simulations · Generated by `scripts/s3_arc_context.py --report`.\n')
    print('Records — '+', '.join(f"[{r['galaxy']}](../../results/p6/{path(i).name})" for i,r in enumerate(checked))+'.\n')
    failed = sum(t['fit']['failed'] for r in checked for scene in ('control','small') for t in r[scene])
    bound = sum(t['fit'].get('final',{}).get('lens_bound',False) for r in checked for scene in ('control','small') for t in r[scene])
    print(f'Failed foreground fits {failed}. Lens boundary flags {bound}. '
          'Pairs with failed fits have no composite result. Overlap is the mean opposite-parity source weight supported by the other window.\n')
    print('Galaxy | Scene | Overlap | Lens treatment | Loss alone → matched | RMSE alone → matched | Matched whitened MSE | Disrupted loss')
    print('---|---|---:|---|---:|---:|---:|---:')
    winners = []
    for row,r in zip(rows,checked,strict=True):
        if any(f['fit']['failed'] for k in ('control','small') for f in r[k]):
            print(f"{r['galaxy']} | Failed | — | — | — | — | — | —")
            continue
        for scene in ('control','small'):
            overlap = np.mean([t['overlap'] for t in r[scene]])
            for method in ('oracle',*METHODS):
                seq = [d for t in r[scene] for d in t[method]]
                def mean(arm,key):
                    return np.mean([z[arm][key] for z in seq])
                def pair(key):
                    return ' → '.join(f'{mean(arm,key):.3f}' for arm in ['context','matched'])
                scr = f"{mean('scrambled','loss'):.3f}" if method=='cut' else '—'
                print(f"{r['galaxy']} | {scene} | {overlap:.3f} | {method} | {pair('loss')} | {pair('rmse')} | "
                      f"{mean('matched','mse'):.3f} | {scr}")
        for m in ('cut','fixed','joint'):
            for arm in (['context','matched','scrambled'] if m=='cut' else ['context','matched']):
                if m=='joint' and arm=='context':
                    continue
                _,negative = peak(r['control'],m,arm,grid)
                position,signal = peak(r['small'],m,arm,grid)
                distance = np.linalg.norm(position-row['position'])
                winners.append(f"{r['galaxy']} | {m} | {arm} | {negative:.3f} | {signal:.3f} | {distance:.3f} | "
                               f"{'yes' if distance<=cfg['localization'] else 'no'}")
    print('\nMeans over both directions on both axes. Lower loss is better. RMSE is in counts per pixel. '
          'Oracle supplies smooth geometry with common noise weights. Cut holds the context lens distribution '
          'fixed. Joint allows lens feedback. Fixed ignores lens uncertainty.\n')
    print('## Location search without supplied position\n')
    print(f"Mean conditional log likelihood change across overlapping predictions. Search over {len(grid)} positions "
          f"at each of two parent masses. Compare to the original {cfg['localization']:g} arcsec tolerance only after ranking. "
          'Maxima are uncalibrated and a winner is forced even for a control. No detection decisions.\n')
    print('Galaxy | Lens | Prediction | Control peak | Injection peak | Error (arcsec) | Within tolerance')
    print('---|---|---|---:|---:|---:|---')
    print(*winners,sep='\n')


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write',type=int)
    mode.add_argument('--report',action='store_true')
    args = parser.parse_args()
    meta,rows = inputs()
    if args.report:
        return report(meta,rows)
    i = args.write
    if not 0<=i<len(rows) or path(i).exists():
        raise ValueError('new record in fixed cohort required')
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=meta['base']['config']['seed'],config=dict(meta,index=i,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-273 and D-274 fixed development pairs',repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('clean code required')
    result = run(meta,rows[i])
    if stamp!=provenance.code_fingerprint(ROOT) or inputs()[0]!=meta:
        raise ValueError('changed inputs')
    write_results(path(i),results=result,provenance=p)
    print('saved',path(i),flush=True)


if __name__=='__main__':
    main()
