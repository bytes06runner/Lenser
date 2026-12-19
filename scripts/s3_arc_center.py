"""D-281. Can a model built on context predict its own smooth response?"""
import argparse
from pathlib import Path
import sys
import numpy as np
from scipy import sparse
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_context as A
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

C,D,S = A.C,A.D,A.S


def path(i):
    return ROOT/f'results/p6/s3_arc_center_v1_{i}.json'


def project(residual,bias,templates,cov):
    """The same frozen linear transfer applies to the image and fitted mean."""
    l = np.linalg.cholesky(cov)
    r,b = solve_triangular(l,np.column_stack([residual,bias]),lower=True).T
    t = solve_triangular(l,templates,lower=True)
    cost = .5*(t*t).sum(0)
    return dict(raw=(r@t-cost).tolist(), predicted=(b@t).tolist(),
                adjusted=((r-b)@t-cost).tolist(), mse=float(r@r/len(r)),
                adjusted_mse=float((r-b)@(r-b)/len(r)))


def correct(model, image, masks, fields):
    """Single observed image. No oracle, noiseless difference or supplied coordinates."""
    e,left,right = masks
    h = left|right
    x,peak,record = C.patch_prediction.fit(model,image,e.reshape(image.shape),normalize_mask=True)
    if record['failed']:
        raise ValueError('incomplete foreground')
    p,m,lens = C.operators(model,x,peak)
    source = p+m
    y = image.ravel()
    smooth = source@x[13:]
    prior = C.precision(model.n,model.cfg['smooth_width'])
    joint = sparse.hstack([source,lens],format='csr')
    penalty = sparse.block_diag([prior,sparse.csc_matrix((lens.shape[1],)*2)])
    var = model.f.sky**2+abs(smooth)
    within = C.predict(source,prior,e,h,y,var)[1]
    mu,cov,op = C.predict(joint,penalty,e,h,y,var)
    field = C.templates(model,x,peak,fields)
    tmpl = field[h]-op@field[e]
    bias = smooth[h]-op@smooth[e]
    signed = y-smooth
    direct = signed[h]-op@signed[e]
    out = []
    for target,other in [(left,right),(right,left)]:
        a,b = target[h],other[h]
        pred,c,gain = C.condition(mu,cov,a,b,y[other],within)
        r = y[target]-pred
        adj = bias[a]-gain@bias[b]
        np.testing.assert_allclose(r-adj,direct[a]-gain@direct[b],rtol=1.e-7,atol=1.e-7)
        out.append(project(r,adj,tmpl[a]-gain@tmpl[b],c))
    return dict(fit=record,views=out)


def inputs(i):
    meta,rows = A.inputs()
    if not 0<=i<len(rows):
        raise ValueError('outside cohort')
    doc = read_results(A.path(i))
    if D.archive(doc,A.__file__,meta['base']['config']['seed'])!=dict(meta,index=i):
        raise ValueError('changed parent')
    parent = doc['results']
    if parent['images']!=rows[i]['images'][:2] or parent['galaxy']!=rows[i]['galaxy']:
        raise ValueError('changed scene')
    return dict(original=file_sha256(A.path(i)),index=i),meta,rows[i],parent


def run(meta,row,original):
    base = meta['base']
    cfg = base['config']
    S.setup(cfg)
    fields = A.arc_scale.fields(S.model,S.S.cosmo,cfg['scan'],np.array(meta['grid']),base['fraction'])
    regions = list(C.folds(S.model,cfg['annulus_arcsec']))
    result = dict(galaxy=row['galaxy'],images=row['images'][:2])
    for key,y in zip(('control','small'),A.replay(row),strict=True):
        views = [correct(S.model,y,z,fields) for z in regions]
        for t,ref in zip(views,original[key],strict=True):
            if t['fit']!=ref['fit']:
                raise ValueError('changed foreground fit')
            for z,o in zip(t['views'],ref['cut'],strict=True):
                np.testing.assert_allclose(z['raw'],o['matched']['scores'],rtol=1.e-7,atol=1.e-7)
                np.testing.assert_allclose(z['mse'],o['matched']['mse'],rtol=1.e-7)
                del z['raw']
        result[key]=views
    return result


def report():
    meta,rows = A.inputs()
    grid = np.array(meta['grid'])
    cfg = meta['base']['config']
    print('# Predicting the smooth response from one exposure\n')
    print('D-281 · [Original predictions](P6_arc_context.md) · `scripts/s3_arc_center.py --report`. '
          'Matched cut, original fixed windows. Compare original → adjusted under the same local covariance.\n')
    print('Galaxy | Control whitened MSE | Injection whitened MSE | Control peak | Injection peak | Injection error (arcsec) | Near after')
    print('---|---:|---:|---:|---:|---:|---:')
    for i,row in enumerate(rows):
        doc = read_results(path(i))
        r = doc['results']
        expected = dict(original=file_sha256(A.path(i)),index=i)
        if (D.archive(doc,__file__,cfg['seed'])!=expected or r['images']!=row['images'][:2]
                or r['galaxy']!=row['galaxy']):
            raise ValueError('wrong record')
        values = []
        for key in ['control','small']:
            views = [v for z in r[key] for v in z['views']]
            values.append([np.mean([v[k] for v in views]) for k in ('mse','adjusted_mse')])
        for key in ['control','small']:
            views = [v for z in r[key] for v in z['views']]
            adjusted = np.mean([v['adjusted'] for v in views],axis=0)
            raw = adjusted+np.mean([v['predicted'] for v in views],axis=0)
            values.append([raw.max(),adjusted.max()])
        errors = [np.linalg.norm(grid[z.argmax()%len(grid)]-row['position']) for z in (raw,adjusted)]
        values.append(errors)
        print(f"[{r['galaxy']}](../../results/p6/{path(i).name}) | "+
              ' | '.join(f'{a:.4f} → {b:.4f}' for a,b in values)+
              (' | yes' if errors[-1]<=cfg['localization'] else ' | no'))
    print('\nThe estimated correction uses only the exterior reconstruction within each fold. '
          'The adjustment can remove genuine signal as well. Peaks have no calibrated threshold.')


def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write',type=int)
    mode.add_argument('--report',action='store_true')
    args = ap.parse_args()
    if args.report:
        return report()
    i = args.write
    cfg,meta,row,original = inputs(i)
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=meta['base']['config']['seed'],config=dict(cfg,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-277 opposing rectangles',repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty'] or path(i).exists():
        raise ValueError('clean code and new record required')
    result = run(meta,row,original)
    if stamp!=provenance.code_fingerprint(ROOT) or cfg['original']!=file_sha256(A.path(i)):
        raise ValueError('changed inputs')
    write_results(path(i),results=result,provenance=p)
    print('saved',path(i))


if __name__=='__main__':
    main()
