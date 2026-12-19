"""D-283. Repeat the same fitting algorithm on the noiseless injected means."""
import argparse
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_factor as F
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results
from lenser.arc_factor import compare,average,ARMS

A,D,S,T,C = F.A,F.D,F.S,F.T,F.T.C


def path(i):
    return ROOT/f'results/p6/s3_arc_clean_v1_{i}.json'


def inputs():
    config,meta,rows,saved = T.inputs()
    config['trace'] = file_sha256(T.PATH)
    return config,meta,rows,saved


def replay(meta,row,original):
    base = meta['base']
    cfg = base['config']
    S.setup(cfg)
    grid = np.array(meta['grid'])
    fields = A.arc_scale.fields(S.model,S.S.cosmo,cfg['scan'],grid,base['fraction'])
    model = S.model
    n = model.f.n
    mu0,mu1,image = [A.crop(a,n) for a in D.R.exposures(row)]
    components = np.column_stack([(mu1-mu0).ravel(),(image-mu1).ravel(),mu0.ravel()])
    values,records = [],[]
    for masks,ids in zip(C.folds(model,cfg['annulus_arcsec']),original['folds'],strict=True):
        if [np.flatnonzero(q).tolist() for q in masks]!=ids:
            raise ValueError('changed masks')
        kept,a,b = masks
        both = a|b
        try:
            x,peak,record = C.patch_prediction.fit(model,mu1,kept.reshape(n,n),normalize_mask=True)
        except (ValueError,RuntimeError,np.linalg.LinAlgError) as exc:
            records.append(dict(failed=True,error=f'{type(exc).__name__}: {exc}'))
            continue
        records.append(record)
        if record['failed']:
            continue
        p,m,j = C.operators(model,x,peak)
        src = p+m
        smooth = C.precision(model.n,model.cfg['smooth_width'])
        joint = C.sparse.hstack([src,j],format='csr')
        prior = C.sparse.block_diag([smooth,C.sparse.csc_matrix((j.shape[1],)*2)])
        var = model.f.sky**2+abs(src@x[13:])
        y = mu1.ravel()
        within = C.predict(src,smooth,kept,both,y,var)[1]
        post = C.predict(joint,prior,kept,both,y,var)
        mu,cov,op = post
        templates = C.templates(model,x,peak,fields)
        direct = C.experiment(post,y,masks,templates,within=within)
        patterns = templates[both]-op@templates[kept]
        terms = components[both]-op@components[kept]
        for t,d,ref in zip([a,b],[b,a],direct,strict=True):
            target,other = t[both],d[both]
            pred,v,g = C.condition(mu,cov,target,other,y[d],within)
            z = terms[target]-g@terms[other]
            np.testing.assert_allclose(z[:,0]+z[:,2],y[t]-pred,atol=1.e-7)
            parts = T.partition(patterns[target]-g@patterns[other],z,v)
            np.testing.assert_allclose(T.maps(parts)['without_noise'],ref['matched']['scores'],atol=1.e-7)
            values.append(dict(matched=parts))
    return dict(galaxy=row['galaxy'],images=row['images'][:2],fits=records,
                folds=values if len(values)==2*len(records) else [])


def report(config,meta,rows):
    cfg=meta['base']['config']
    archive = read_results(T.PATH)
    if D.archive(archive,T.__file__,cfg['seed'])!=dict(original=config['original']):
        raise ValueError('changed noisy trace')
    print('# Does fitting on a noiseless exposure change the diagnosis?\n')
    print('D-283 · `scripts/s3_arc_clean.py --report` · [Noisy-fit comparison](P6_arc_factor.md).\n')
    print('All columns below use the noiseless injected exposure to estimate the exterior fit, '
          'including its shot-variance proxy. The algorithm and detector grid stay fixed. '
          'Noise and Both add the same realized draw only after fitting. '
          'Errors are in arcseconds. The reconstruction-only column reruns the actual estimator without detector noise.\n')
    print('COSMOS | Signal | Noise | Reconstruction | Both | Bound fits | Fit effect | Fit noise × baseline')
    print('---|---:|---:|---:|---:|---:|---:|---:')
    for i,(row,ref) in enumerate(zip(rows,archive['results']['records'],strict=True)):
        doc = read_results(path(i))
        r = doc['results']
        if (D.archive(doc,__file__,cfg['seed'])!=dict(config,index=i) or
                row['images'][:2]!=r['images'] or row['galaxy']!=r['galaxy'] or ref['galaxy']!=r['galaxy']):
            raise ValueError('changed scene')
        link = f"[{r['galaxy']}](../../results/p6/{path(i).name})"
        if not r['folds']:
            print(link+' | failed | — | — | — | — | — | —')
            continue
        grid = np.asarray(meta['grid'])
        dist = np.tile(np.linalg.norm(grid-row['position'],axis=1),2)
        old = average(ref['folds'])
        score = T.maps(old)['observed']
        fixed = [np.where(z,score,-np.inf).argmax() for z in [dist<=cfg['localization'],dist>cfg['localization']]]
        def evaluate(parts):
            return compare(parts,grid,row['position'],cfg['localization'],fixed)['arms']
        clean,noisy = evaluate(average(r['folds'])),evaluate(old)
        bound = sum(z['final']['lens_bound'] for z in r['fits'])
        change = {k:noisy[k]['fixed']-clean[k]['fixed'] for k in ARMS}
        print(link+' | '+' | '.join(f"{clean[k]['error']:.4f}" for k in ARMS)+
              f" | {bound} | {change['both']:+.4f} | {change['reconstruction']-change['reference']:+.4f}")
    print('\nFit effect is the noisy-fit minus clean-fit gap with all terms present, at the near and distant '
          'candidates selected by the original noisy scores. The final column is the change in the smooth residual contribution when noise '
          'enters the fit. It includes any shifts in templates, weights and lens solution. One realization per scene.')


def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write',type=int)
    mode.add_argument('--report',action='store_true')
    args = ap.parse_args()
    config,meta,rows,saved = inputs()
    if args.report:
        return report(config,meta,rows)
    i=args.write
    if not 0<=i<len(rows) or path(i).exists():
        raise ValueError('new cohort record required')
    stamp = provenance.code_fingerprint(ROOT)
    p=provenance.collect(seed=meta['base']['config']['seed'],config=dict(config,index=i,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-277 noiseless injected means',repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('clean code required')
    result = replay(meta,rows[i],saved[i])
    if stamp!=provenance.code_fingerprint(ROOT) or config!=inputs()[0]:
        raise ValueError('changed inputs')
    write_results(path(i),results=result,provenance=p)
    print('saved',path(i))


if __name__=='__main__':
    main()
