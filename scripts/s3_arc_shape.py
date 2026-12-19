"""D-297. Split ellipsoid and angular approximation at fixed control maxima."""
from pathlib import Path
import sys
import argparse
import hashlib
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_geometry as G
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

W,A,D,L,S = G.W,G.A,G.D,G.L,G.S
PATH = ROOT/'results/p6/s3_arc_shape_v1.json'


def inputs():
    config,rows = G.inputs()
    return dict(parent=config,geometry=file_sha256(G.PATH)),rows


def split(f,model,host,angular):
    """Unbounded linear projection onto the same basis for each component."""
    b = np.vstack([f.dx[:,2:],f.dy[:,2:]])
    lo,hi = model.cfg['annulus_arcsec']
    radius = np.hypot(f.x,f.y)
    keep = np.tile((radius>=lo)&(radius<=hi),2)
    both = np.column_stack([np.concatenate(host),np.concatenate(angular)])
    coeff,_,rank,_ = np.linalg.lstsq(b[keep],both[keep],rcond=None)
    if rank!=b.shape[1]:
        raise ValueError('rank deficient projection')
    delta = (both-b@coeff).T.reshape(2,2,-1)
    return coeff,delta


def run(row,ref,old,bank,cfg):
    model = S.model
    f = L.O.padded
    seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id']))
    parts = S.sim.draw('no_sub',seed)
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    pars = parts.lens_kw[:2]+S.A.simulator.angular(parts,'MULTIPOLE_ELL')
    base = S.sim.render(names,pars,parts.src_list,parts.src_kw,parts.exp_time)
    if (hashlib.sha256(S.observe(base,model.f.sky,seed,cfg['noise_stream']).tobytes()).hexdigest()!=row['images'][0]
            or old['image']!=row['images'][0] or old['outside'] or old['galaxy']!=row['galaxy']):
        raise ValueError('wrong pair or active projection bound')
    def alpha(k):
        return np.array(S.sim._lens_model(names[k],None).alpha(f.x,f.y,pars[k]))
    host,angular = alpha(slice(0,2)),alpha(slice(2,4))
    np.testing.assert_allclose(host+angular,alpha(slice(None)),atol=1.e-11)
    coeff,(dh,da) = split(f,model,host,angular)
    np.testing.assert_allclose(coeff.sum(1),old['projection'],atol=1.e-10)
    out = dict(galaxy=row['galaxy'],image=row['images'][0],coeff=coeff.tolist(),streams=[])
    for i,(r,z) in enumerate(zip(ref['control'],old['streams'],strict=True)):
        image = A.crop(S.observe(base,model.f.sky,seed,cfg['noise_stream']+i),model.f.n)
        fit = model.joint.measure(image)
        obs,w,x,initial,continued = model.fit_null(image,fit['source_fit']['params'])
        if (min(fit['start_status']+fit['source_fit']['status'])<=0 or initial['status'] or
                continued['status'] or x[12]!=0 or initial['vector_sha256']!=r['digest']):
            raise ValueError('changed fit')
        j = int(np.argmax(r['scores']))
        if j!=z['j']:
            raise ValueError('wrong candidate')
        rec,h,_,_ = W.fixed_columns(model,[bank[j]],obs,w,x,image.max(),r['digest'])
        D.check(rec['scores'][0],r['scores'][j])
        truth = np.array([f.x-x[0],f.y-x[1]])-host-angular
        vals = dict(j=j,projected=z['projected']['term'],exact=z['supplied']['term'])
        for key,err in [('host_exact',da),('angular_exact',dh)]:
            uv = truth+err
            pred,info,_ = L.refit(model,uv,w,obs,return_light=True)
            delta = w*(A.crop(base,model.f.n).ravel()/image.max()-pred)
            vals[key] = float(delta@h[:,0])
            vals[key+'_fit'] = info
        out['streams'].append(vals)
    return out


def report(plan,rows):
    doc = read_results(PATH)
    if D.archive(doc,__file__,plan['parent']['meta']['base']['config']['seed'])!=plan:
        raise ValueError('wrong producer')
    print('# Which approximation contributes to a false peak?\n')
    print('D-297 · [Original geometry](P6_arc_geometry.md) · [Record](../../results/p6/s3_arc_shape_v1.json). '
          'Signed smooth mismatch at each original control winner. The host includes shear. '
          'Each substitution keeps the same translation, scoring direction, mask, weights and noisy image.\n')
    print('COSMOS | Stream | Both projected | Exact host only | Exact angular only | Both exact | Interaction')
    print('---|---|---:|---:|---:|---:|---:')
    for r,row in zip(doc['results']['rows'],rows,strict=True):
        if r['image']!=row['images'][0] or r['galaxy']!=row['galaxy']:
            raise ValueError('wrong control')
        for k,z in zip(['A','B'],r['streams'],strict=True):
            a,b,c,d = [z[t] for t in ['projected','host_exact','angular_exact','exact']]
            print(f"{row['galaxy']} | {k} | {a:+.5f} | {b:+.5f} | {c:+.5f} | {d:+.5f} | {d-c-b+a:+.5f}")
    print('\nInteraction is the difference of changes after refitting the light. '
          'These are fixed directions selected on the same controls. Neither hybrid is a detector.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true')
    args = ap.parse_args()
    plan,rows = inputs()
    if not args.write:
        return report(plan,rows)
    cfg = plan['parent']['meta']['base']['config']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=cfg['seed'],config=dict(plan,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-296 controls',repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    old = read_results(G.PATH)
    if p['git_dirty'] or PATH.exists() or D.archive(old,G.__file__,cfg['seed'])!=plan['parent']:
        raise ValueError('dirty, wrong parent or existing result')
    meta,_,refs = W.read()
    L.setup(cfg)
    bank = W.R.fields(meta)
    results = [run(row,z,r,bank,cfg) for row,z,r in zip(rows,refs,old['results']['rows'],strict=True)]
    if stamp!=provenance.code_fingerprint(ROOT) or inputs()[0]!=plan:
        raise ValueError('changed inputs')
    write_results(PATH,results=dict(rows=results),provenance=p)


if __name__=='__main__':
    main()
