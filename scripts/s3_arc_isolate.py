"""D-284. Compare inferred and supplied rays, quadrature and regularization."""
from pathlib import Path
import argparse
import sys
import numpy as np
from scipy import sparse
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_attribution as H, s3_arc_lens as L
from lenser import provenance, arc_isolate as I
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

A,C,D,S = H.A,H.C,H.D,H.S
ARMS = ['cut','fitted','fine','padded','truth','truth_fine','truth_padded','truth_relaxed','relaxed']


def path(i):
    return ROOT/f'results/p6/s3_arc_isolate_v1_{i}.json'


def inputs():
    meta,rows = A.inputs()
    return dict(meta=meta,arms=ARMS,relax=2.,observed=[file_sha256(A.path(i)) for i in range(len(rows))],
                fixed=[file_sha256(H.path(i)) for i in range(len(rows))]),rows


def arms(m,x,peak,parts,baseline,source,prior,j,relax):
    penalty = sparse.block_diag([prior,sparse.csc_matrix((j.shape[1],)*2)])
    full = sparse.hstack([source,j],format='csr'), penalty
    yield 'cut',source,prior,full
    yield 'fitted',source,prior,None
    # The simulator's own integration, evaluated independently on padded rays.
    uv,counts,_ = L.rays(parts,m,x)
    np.testing.assert_allclose(counts,baseline,rtol=1.e-7,atol=1.e-6)
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    pars = parts.lens_kw[:2]+S.A.simulator.angular(parts,'MULTIPOLE_ELL')
    lens = S.sim._lens_model(names,None)
    for supplied,keys in [(False,['fitted','fine','padded']),
                          (True,['truth','truth_fine','truth_padded'])]:
        for f,key in zip([m.f,L.O.fine,L.O.padded],keys,strict=True):
            if key=='fitted':
                continue
            if supplied:
                dx,dy = lens.alpha(f.x,f.y,pars)
                coords = f.x-dx-x[0],f.y-dy-x[1]
            else:
                coords = I.fitted_rays(f,x)
            if f is L.O.padded:
                np.testing.assert_allclose(coords,uv['translated' if supplied else 'fitted'],atol=1.e-10)
            design = I.operator(f,m.f.n,m.n,m.step,*coords)*peak
            if not supplied:
                np.testing.assert_allclose(design@x[13:],L.O.predict(f,m,x)*peak,atol=1.e-7)
            yield key,design,prior,None
            if key=='truth_padded':
                yield 'truth_relaxed',design,prior/relax**2,None
    yield 'relaxed',source,prior/relax**2,None


def run(config,row,i):
    meta = config['meta']
    base = meta['base']
    cfg = base['config']
    L.setup(cfg)
    model = S.model
    old = read_results(A.path(i))
    ref = read_results(H.path(i))
    if (D.archive(old,A.__file__,cfg['seed'])!=dict(meta,index=i) or
            D.archive(ref,H.__file__,cfg['seed'])!=dict(H.inputs()[0],index=i) or
            ref['results']['galaxy']!=row['galaxy'] or old['results']['images']!=row['images'][:2]):
        raise ValueError('wrong pair')
    fixed = ref['results']['rectangles']
    ids = [fixed['near'],fixed['far']]
    field = A.arc_scale.fields(model,S.S.cosmo,cfg['scan'],np.asarray(meta['grid']),base['fraction'])[ids]
    seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id']))
    parts = S.sim.draw('no_sub',seed)
    n = model.f.n
    mu0,mu1,image = [A.crop(a,n) for a in D.R.exposures(row)]
    out = {k:[] for k in ARMS}
    for masks,original,indices in zip(C.folds(model,cfg['annulus_arcsec']),old['results']['small'],
                                      old['results']['folds'],strict=True):
        if [np.flatnonzero(z).tolist() for z in masks]!=indices:
            raise ValueError('changed folds')
        x,peak,record = C.patch_prediction.fit(model,image,masks[0].reshape(n,n),normalize_mask=True)
        if record!=original['fit'] or peak!=original['peak'] or record['failed']:
            raise ValueError('changed context')
        p,m,j = C.operators(model,x,peak)
        source = p+m
        var = model.f.sky**2+abs(source@x[13:])
        prior = C.precision(model.n,model.cfg['smooth_width'])
        columns = np.column_stack([mu0.ravel(),(mu1-mu0).ravel(),(image-mu1).ravel(),
                                   C.templates(model,x,peak,field)])
        for key,design,penalty,full in arms(model,x,peak,parts,mu0.ravel(),source,prior,j,config['relax']):
            rows = list(I.residuals(design,penalty,var,masks,columns,full=full))
            if key=='cut':
                anchor = [(c,solve_triangular(np.linalg.cholesky(c),z[:,3]-z[:,4],lower=True)) for z,c in rows]
            for raw,(cov,direction) in zip(rows,anchor,strict=True):
                out[key].append(I.summarize(raw,cov,direction))
    means = {k:{z:float(np.mean([r[z] for r in items])) for z in items[0]} for k,items in out.items()}
    for k,name in [('gap','baseline'),('signal_gap','signal'),('noise_gap','noise')]:
        np.testing.assert_allclose(means['cut'][k],fixed['terms'][name],atol=1.e-7)
    np.testing.assert_allclose(means['cut']['energy'],fixed['mean_energy'],atol=1.e-7)
    return dict(galaxy=row['galaxy'],images=row['images'][:2],indices=ids,folds=out,means=means)


def report(config,rows):
    seed=config['meta']['base']['config']['seed']
    print('# Which part of the reconstruction changes the residual?\n')
    print('D-284 · `scripts/s3_arc_isolate.py --report` · [D-280 fixed locations](P6_arc_attribution.md).\n')
    print('All rows hold the original cut whitening and winning template contrast fixed. Mismatch is mean squared '
          'whitened smooth residual per pixel. Gap is its contribution to nearby minus distant score. '
          'Energy is the squared whitened true change, averaged over dependent directions. '
          'The last column instead uses each arm’s own predictive covariance.\n')
    print('COSMOS | Lens / optics | Mismatch | Gap | Energy | Own energy')
    print('---|---|---:|---:|---:|---:')
    for i,row in enumerate(rows):
        doc=read_results(path(i))
        r=doc['results']
        if (D.archive(doc,__file__,seed)!=dict(config,index=i) or
                r['images']!=row['images'][:2] or r['galaxy']!=row['galaxy']):
            raise ValueError('wrong scene')
        for k in ARMS:
            v=r['means'][k]
            print(f"[{r['galaxy']}](../../results/p6/{path(i).name}) | {k} | {v['mismatch']:.4f} | "
                  f"{v['gap']:+.4f} | {v['energy']:.4f} | {v['adjusted_energy']:.4f}")
    print('\nCut propagates lens uncertainty. Other rows keep geometry fixed and reconstruct light. '
          'Fitted and truth use inferred and supplied deflections respectively with the same source origin. '
          'Fine uses simulation sampling, padded also models light from beyond the crop. Relaxed doubles the '
          'gradient prior width on fitted original or supplied padded rays. No blind claims.')


def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write',type=int)
    mode.add_argument('--report',action='store_true')
    args=ap.parse_args()
    config,rows=inputs()
    if args.report:
        return report(config,rows)
    i=args.write
    if not 0<=i<len(rows) or path(i).exists():
        raise ValueError('new record in fixed cohort required')
    stamp=provenance.code_fingerprint(ROOT)
    p=provenance.collect(seed=config['meta']['base']['config']['seed'],config=dict(config,index=i,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-277 context fits and D-280 candidates',repo_root=ROOT,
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
