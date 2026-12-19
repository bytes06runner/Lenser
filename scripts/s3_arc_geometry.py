"""D-296. Control-only geometry substitutions at a fixed false-peak direction."""
from pathlib import Path
import sys
import argparse
import hashlib
import numpy as np
from scipy.optimize import lsq_linear
from lenstronomy.LightModel.light_model import LightModel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_swap as W
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

A,D,L,S,R = W.A,W.D,W.L,W.S,W.R
PATH = ROOT/'results/p6/s3_arc_geometry_v1.json'


def inputs():
    config,rows = W.inputs()
    meta = config['parent']['parent']['parent']['parent']['parent']['meta']
    return dict(meta=meta,parents=[file_sha256(W.path(i)) for i in range(len(rows))]),rows


def bounded(f,model,dx,dy):
    """D-248 angular least squares, now respecting the actual coefficient box."""
    _,_,raw = L.projected(f,dx,dy,model)
    lo,hi = model.lo[2:11],model.hi[2:11]
    inner,outer = model.cfg['annulus_arcsec']
    r = np.hypot(f.x,f.y)
    use = (r>=inner)&(r<=outer)
    a = np.vstack([f.dx[use,2:],f.dy[use,2:]])
    b = np.r_[dx[use],dy[use]]
    solve = lsq_linear(a,b,bounds=(lo,hi),method='bvls',tol=1.e-12)
    if not solve.success or not np.all((solve.x>=lo)&(solve.x<=hi)):
        raise ValueError('invalid angular projection')
    outside = bool(((raw<lo)|(raw>hi)).any())
    if not outside:
        np.testing.assert_allclose(raw,solve.x,atol=1.e-10)
    else:
        if np.linalg.norm(a@solve.x-b)>np.linalg.norm(a@np.clip(raw,lo,hi)-b)+1.e-9:
            raise ValueError('bounded solution worse than clipping')
    return solve.x,outside


def run(row,ref,bank,cfg):
    model = S.model
    seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id']))
    parts = S.sim.draw('no_sub',seed)
    if parts.params['source_galaxy']!=row['galaxy']:
        raise ValueError('wrong source')
    def crop(a):
        return A.crop(a,model.f.n)
    f = L.O.padded
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    pars = parts.lens_kw[:2]+S.A.simulator.angular(parts,'MULTIPOLE_ELL')
    base = S.sim.render(names,pars,parts.src_list,parts.src_kw,parts.exp_time)
    control = S.observe(base,S.model.f.sky,seed,cfg['noise_stream'])
    if hashlib.sha256(control.tobytes()).hexdigest()!=row['images'][0]:
        raise ValueError('changed control')
    dx,dy = S.sim._lens_model(names,None).alpha(f.x,f.y,pars)
    u,v = f.x-dx,f.y-dy
    intensity = LightModel(parts.src_list).surface_brightness(u,v,parts.src_kw)
    np.testing.assert_allclose((L.blur@intensity)*(S.sim.s.pix_scale**2*parts.exp_time),
                               crop(base).ravel(),rtol=1.e-7,atol=1.e-7)
    weight = np.maximum(intensity,0.)*np.asarray(L.blur.sum(axis=0)).ravel()
    coef,outside = bounded(f,model,dx,dy)
    out = dict(galaxy=row['galaxy'],image=row['images'][0],outside=outside,
               projection=coef.tolist(),streams=[])
    for i,z in enumerate(ref['control']):
        image = crop(S.observe(base,model.f.sky,seed,cfg['noise_stream']+i))
        fit = model.joint.measure(image)
        obs,w,x,initial,continued = model.fit_null(image,fit['source_fit']['params'])
        if (min(fit['start_status']+fit['source_fit']['status'])<=0 or
                initial['vector_sha256']!=z['digest'] or initial['status'] or continued['status'] or x[12]!=0):
            raise ValueError('different lens fit')
        j = int(np.argmax(z['scores']))
        peak = image.max()
        result,h,_,_ = W.fixed_columns(model,[bank[j]],obs,w,x,peak,z['digest'])
        D.check(result['scores'][0],z['scores'][j])
        projected = x.copy()
        projected[2:11],projected[11] = coef,0.
        coords = dict(fitted=R.arc_isolate.fitted_rays(f,x),
                      projected=R.arc_isolate.fitted_rays(f,projected),
                      supplied=(u-x[0],v-x[1]))
        record = dict(j=j)
        for name,uv in coords.items():
            pred,info,_ = L.refit(model,uv,w,obs,return_light=True)
            delta = w*(crop(base).ravel()/peak-pred)
            error = (uv[0]-coords['supplied'][0])**2+(uv[1]-coords['supplied'][1])**2
            record[name] = dict(fit=info,term=float(delta@h[:,0]),mismatch=float(np.mean(delta**2)),
                                flux_rms=float(np.sqrt(np.average(error,weights=weight))))
        D.check(record['fitted']['term'],z['terms'][0][j])
        out['streams'].append(record)
    return out


def report(config,rows):
    doc = read_results(PATH)
    seed = config['meta']['base']['config']['seed']
    if D.archive(doc,__file__,seed)!=config:
        raise ValueError('wrong geometry experiment')
    print('# Can the fitted lens family describe the rays?\n')
    print('D-296 · [Original control peaks](P6_arc_swap.md) · [Archive](../../results/p6/s3_arc_geometry_v1.json). '
          'Hold each no-halo winner and its weighted template fixed. Refit the light for each '
          'geometry using the same noisy image, weights and source translation.\n')
    print('COSMOS | Noise | Unbounded outside | Fitted RMS (″) | Projected RMS (″) | '
          'Fitted term | Projected term | Supplied term | Fitted MSE | Projected MSE | Supplied MSE')
    print('---|---|---|---:|---:|---:|---:|---:|---:|---:|---:')
    for z,row in zip(doc['results']['rows'],rows,strict=True):
        if z['galaxy']!=row['galaxy'] or z['image']!=row['images'][0]:
            raise ValueError('wrong scene')
        for k,q in zip(['A','B'],z['streams'],strict=True):
            modes = ['fitted','projected','supplied']
            values = [q[m][key] for key in ['flux_rms','term','mismatch'] for m in modes
                      if key!='flux_rms' or m!='supplied']
            print(f"{z['galaxy']} | {k} | {z['outside']} | "+' | '.join(f'{v:.5f}' for v in values))
    print('\nRMS weights ray errors by positive simulated brightness and detector throughput. '
          'Projection approximates supplied deflections in the bounded isothermal angular basis '
          'by annular least squares. Term is the signed smooth mismatch along the old direction. '
          'MSE is the mean squared noise-weighted smooth image error. These are diagnostic substitutions '
          'with no new search or recalibrated scores.')


def main():
    ap = argparse.ArgumentParser()
    group = ap.add_mutually_exclusive_group()
    group.add_argument('--write',action='store_true')
    group.add_argument('--verify',action='store_true')
    args = ap.parse_args()
    config,rows = inputs()
    if not (args.write or args.verify):
        return report(config,rows)
    cfg = config['meta']['base']['config']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=cfg['seed'],config=dict(config,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-293 control-only geometry',
        repo_root=ROOT,packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty'] or PATH.exists()!=args.verify:
        raise ValueError('check clean code and output mode')
    meta,parents,refs = W.read()
    if meta!=config['meta'] or [z['images'] for z in parents]!=[z['images'] for z in rows]:
        raise ValueError('wrong parent')
    L.setup(cfg)
    bank = R.fields(meta)
    results = [run(row,z,bank,cfg) for row,z in zip(rows,refs,strict=True)]
    if stamp!=provenance.code_fingerprint(ROOT) or config!=inputs()[0]:
        raise ValueError('changed inputs')
    if args.verify:
        old = read_results(PATH)
        if D.archive(old,__file__,cfg['seed'])!=config:
            raise ValueError('wrong original protocol')
        D.check(results,old['results']['rows'])
        print('Control-only replay agreed with all archived geometry records.')
    else:
        write_results(PATH,results=dict(rows=results),provenance=p)


if __name__=='__main__':
    main()
