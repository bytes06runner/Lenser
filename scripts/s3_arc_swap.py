"""D-293. Cross the two existing noise streams with both simulation means."""
from pathlib import Path
import sys
import argparse
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_suppress as U
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

A,D,L,S,R,T = U.A,U.D,U.L,U.S,U.R,U.T
KEYS = ['control','small']


def path(i):
    return ROOT/f'results/p6/s3_arc_swap_v1_{i}.json'


def inputs():
    parent,rows = U.inputs()
    return dict(parent=parent,old=[file_sha256(U.path(i)) for i in range(len(rows))]),rows


def columns(model,image,bank):
    fit = model.joint.measure(image)
    obs,w,x,initial,continued = model.fit_null(image,fit['source_fit']['params'])
    if min(fit['start_status']+fit['source_fit']['status'])<=0 or initial['status'] or continued['status'] or x[12]!=0:
        raise ValueError('failed smooth fit')
    return fixed_columns(model,bank,obs,w,x,image.max(),initial['vector_sha256'])


def fixed_columns(model,bank,obs,w,x,peak,digest):
    """Score a fixed lens and source-grid origin against one full exposure."""
    f = L.O.padded
    uv = R.arc_isolate.fitted_rays(f,x)
    null,light,z = L.refit(model,uv,w,obs,return_light=True)
    n,step = model.n,model.step
    a = U.sparse.diags(w)@(L.blur@R.hats(*uv,n,step))
    p = T.precision(n,model.cfg['smooth_width'])
    j = U.lens_columns(f,L.blur,x,z,n,step,w)
    t = w[:,None]*np.stack([L.blur@T._sample(uv[0]-dx,uv[1]-dy,n,step,z,z,False)-null
                             for dx,dy in bank]).T
    q = U.remaining(a,p,z,t)
    g = U.remaining(a,p,z,j)
    r = w*(obs-null)
    scores,rank = U.suppress(r,q,g)
    # Independent least squares elimination and direct difference of squares.
    def project(b):
        return b-g@np.linalg.lstsq(g,b,rcond=None)[0]
    h = project(q)
    v = project(r)
    np.testing.assert_allclose(scores,.5*(v@v-np.sum((v[:,None]-h)**2,axis=0)),atol=1.e-7)
    return dict(scores=scores.tolist(),light=light,rank=rank,digest=digest),h,w/peak,null*peak


def split(h,w,base,truth,image,null):
    pieces = np.stack([base-null,truth-base,image-truth])*w
    return np.vstack([pieces@h,-.5*np.sum(h*h,axis=0)])


def run(config,row,i):
    cfg = config['parent']['parent']['parent']['parent']['parent']['meta']['base']['config']
    old = read_results(U.path(i))
    if (D.archive(old,U.__file__,cfg['seed'])!=dict(config['parent'],index=i)
            or old['results']['images']!=row['images'][:2]):
        raise ValueError('different parent')
    L.setup(cfg)
    bank = R.fields(config['parent']['parent']['parent']['parent']['parent']['meta'])
    seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id']))
    base,mu,_ = D.R.exposures(row)
    originals = A.replay(row)
    def crop(a):
        return A.crop(a,S.model.f.n)
    out = dict(galaxy=row['galaxy'],images=row['images'][:2])
    for idx,(name,truth) in enumerate(zip(KEYS,[base,mu],strict=True)):
        out[name] = []
        for stream in range(len(KEYS)):
            image = crop(S.observe(truth,S.model.f.sky,seed,cfg['noise_stream']+stream))
            result,h,w,null = columns(S.model,image,bank)
            if idx==stream:
                np.testing.assert_array_equal(image,originals[idx])
                ref = old['results'][name]
                D.check(result['scores'],ref['adjusted'])
                D.check(result['light'],ref['light'])
            terms = split(h,w,crop(base).ravel(),crop(truth).ravel(),image.ravel(),null)
            np.testing.assert_allclose(terms.sum(0),result['scores'],atol=1.e-7)
            result['terms'] = terms.tolist()
            out[name].append(result)
    return out


def read():
    config,rows = inputs()
    meta = config['parent']['parent']['parent']['parent']['parent']['meta']
    cfg = meta['base']['config']
    results = []
    for i,row in enumerate(rows):
        doc = read_results(path(i))
        z = doc['results']
        if (D.archive(doc,__file__,cfg['seed'])!=dict(config,index=i)
                or z['images']!=row['images'][:2] or z['galaxy']!=row['galaxy']):
            raise ValueError('changed record')
        results.append(z)
    return meta,rows,results


def report():
    meta,rows,saved = read()
    grid = np.array(meta['grid'])
    tol = meta['base']['config']['localization']
    print('# Does a false peak survive a noise swap?\n')
    print('D-293 · [Original ranking](P6_arc_suppress.md). Each exposure is refitted independently. '
          'A is the original control noise stream. B is the original injection stream. At fixed stream '
          'the standard draws agree but the shot amplitude follows the image mean.\n')
    print('COSMOS | Exposure | Stream | Winner x (″) | y (″) | Distance (″) | Peak | Smooth | Signal | Noise | Cost')
    print('---|---|---|---:|---:|---:|---:|---:|---:|---:|---:')
    for i,(z,row) in enumerate(zip(saved,rows,strict=True)):
        for k in KEYS:
            for stream,r in zip(['A','B'],z[k],strict=True):
                v = np.array(r['scores']).reshape(2,len(grid))
                pos = v.max(0).argmax()
                j = pos+len(grid)*v[:,pos].argmax()
                x,y = grid[pos]
                d = np.linalg.norm(grid[pos]-row['position'])
                terms = np.array(r['terms'])[:,j]
                np.testing.assert_allclose(terms.sum(),v.max(),atol=1.e-7)
                print(f"[{z['galaxy']}](../../results/p6/{path(i).name}) | {k} | {stream} | "
                      f"{x:.4f} | {y:.4f} | {d:.4f} | {v.max():+.4f} | "+' | '.join(f'{x:+.4f}' for x in terms))
    print(f'\nDistance on controls uses the paired injection site only as a reference. Tolerance {tol:g} arcsec. '
          'Terms are projections after selecting each winner. The fitted smooth term also depends on '
          'noise and any injection through the fit. No independent alarm rate.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--write',type=int)
    i = ap.parse_args().write
    if i is None:
        return report()
    config,rows = inputs()
    if not 0<=i<len(rows) or path(i).exists():
        raise ValueError('requires existing development pair and new path')
    cfg = config['parent']['parent']['parent']['parent']['parent']['meta']['base']['config']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=cfg['seed'],config=dict(config,index=i,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-292 matched noise controls',
        repo_root=ROOT,packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('requires clean code')
    result = run(config,rows[i],i)
    if stamp!=provenance.code_fingerprint(ROOT) or config!=inputs()[0]:
        raise ValueError('changed inputs')
    write_results(path(i),results=result,provenance=p)
    print('saved',path(i))


if __name__=='__main__':
    main()
