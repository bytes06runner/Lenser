"""D-288. Supplied light and deflections, with the D-267 search bank."""
import argparse
from pathlib import Path
import sys

import numpy as np
from scipy.stats import norm
from lenstronomy.LightModel.light_model import LightModel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_trace as T, s3_arc_known as K, s3_arc_lens as L
from lenser import provenance
from lenser.halo_scan import TNFW, halo
from lenser.results_io import read_results, write_results

A,D,S = T.A,T.D,T.S
PATH = ROOT/'results/p6/s3_arc_oracle_v1.json'


def inputs():
    refs,meta,rows,old = T.inputs()
    return dict(meta=meta, **refs, draws=128, stream=288), rows, old


def render_bank(parts,grid,profiles):
    """Full non-linear backward rays, in the same mass-major order as D-267."""
    f = L.O.padded
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    lens = parts.lens_kw[:2]+S.A.simulator.angular(parts,'MULTIPOLE_ELL')
    dx,dy = S.sim._lens_model(names,None).alpha(f.x,f.y,lens)
    light = LightModel(parts.src_list)
    u,v = f.x-dx, f.y-dy
    unit = S.sim.s.pix_scale**2*parts.exp_time
    def render(a,b):
        return (L.blur@light.surface_brightness(u-a,v-b,parts.src_kw))*unit
    profile = TNFW()
    means = np.stack([render(0.,0.)]+[
        render(*profile.derivatives(f.x,f.y,center_x=x,center_y=y,**kw))
        for kw in profiles for x,y in grid])
    # Check the first and last position at each mass with the simulator.
    for i,kw in enumerate(profiles):
        for j in (0,len(grid)-1):
            x,y = grid[j]
            test = S.sim.render(names+['TNFW'], lens+[dict(kw,center_x=x,center_y=y)],
                                parts.src_list,parts.src_kw,parts.exp_time)
            np.testing.assert_allclose(means[1+i*len(grid)+j],A.crop(test,S.model.f.n).ravel(),
                                       rtol=1.e-7,atol=1.e-7)
    return means


def likelihood(images,mu,means,sky):
    """Validate the fast quadratic score and analytic expectation independently."""
    var = abs(means)+sky**2
    w = 1./var
    sq = -.5*(w[1:]-w[:1])
    lin = means*w
    offset = -.5*(np.log(var)+means**2*w).sum(axis=1)
    ll = (images**2)@sq.T + images@(lin[1:]-lin[:1]).T + (offset[1:]-offset[0])
    expected = K.expected_ratios(mu,means,sky)
    direct = norm.logpdf(images[:2,None,:],means,np.sqrt(var)).sum(axis=2)
    np.testing.assert_allclose(ll[:2],direct[:,1:]-direct[:,:1],rtol=1.e-7,atol=1.e-6)
    for q,row in zip(mu,expected,strict=True):
        r = (abs(q)+sky**2)/var
        kl = .5*(r-1.-np.log(r)+(means-q)**2/var).sum(axis=1)
        np.testing.assert_allclose(row,kl[0]-kl[1:],rtol=1.e-7,atol=1.e-6)
    if not np.isfinite(ll).all():
        raise ValueError('invalid scores')
    return ll,expected


def masks(cfg,old):
    folds = list(A.C.folds(S.model,cfg['annulus_arcsec']))
    for q,r in zip(folds,old['folds'],strict=True):
        if [np.flatnonzero(z).tolist() for z in q]!=r:
            raise ValueError('changed masks')
    covered = np.logical_or.reduce([a|b for _,a,b in folds])
    return dict(full=np.ones_like(covered),windows=covered)


def run(plan,row,old):
    meta = plan['meta']
    cfg = meta['base']['config']
    grid = np.array(meta['grid'])
    c = cfg['scan']
    np.testing.assert_array_equal(A.arc_scale.nested(c,meta['base']['settings']['subdivide'])[0],grid)
    profiles = [halo(S.S.cosmo,c['mass']*a,c['concentration'],c['truncation'])
                for a in (1.,meta['base']['fraction'])]
    seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id']))
    parts = S.sim.draw('no_sub',seed)
    sky = S.sim.s.background_rms*parts.exp_time
    np.testing.assert_allclose(sky,S.model.f.sky,rtol=1.e-10)
    means = render_bank(parts,grid,profiles)
    base,truth,_ = D.R.exposures(row)
    n = S.model.f.n
    mu = np.stack([A.crop(z,n).ravel() for z in [base,truth]])
    np.testing.assert_allclose(means[0],mu[0],rtol=1.e-7,atol=1.e-7)
    observed = A.replay(row)
    # Independent Gaussian shot and sky terms on the same injected mean.
    rng = np.random.SeedSequence(seed.entropy,spawn_key=seed.spawn_key+(plan['stream'],))
    draws = [A.crop(S.observe(truth,sky,rng,i),n) for i in range(plan['draws'])]
    images = np.stack(observed+draws).reshape(len(draws)+2,-1)
    out = dict(galaxy=row['galaxy'],images=row['images'][:2],id=row['id'],profiles=profiles)
    for name,idx in masks(cfg,old).items():
        m = means[:,idx]
        ll,exp = likelihood(images[:,idx],mu[:,idx],m,sky)
        opt = K.expected_ratios(mu[:,idx],mu[:,idx],sky)[1,0]
        if exp[1].max()>opt+1.e-6:
            raise ValueError('expected score exceeds true-profile bound')
        out[name] = dict(pixels=int(idx.sum()),scores=ll[:2].tolist(),expected=exp.tolist(),
                         optimum=float(opt),repeats=ll[2:].argmax(1).tolist())
    return out


def summary(arm,grid,position,tol):
    n = len(grid)
    d = np.linalg.norm(grid-position,axis=1)
    if not ((d<=tol).any() and (d>tol).any()):
        raise ValueError('need both near and far positions')
    def best(key):
        flat = np.array(arm[key])[1]
        m = flat.reshape(2,n).max(axis=0)
        # Same mass-major tie order as the stored repeat winners.
        return d[flat.argmax()%n],m.max(),m[d<=tol].max()-m[d>tol].max()
    indices = np.asarray(arm['repeats'])
    if (indices<0).any() or (indices>=2*n).any():
        raise ValueError('invalid template index')
    return best('expected'),best('scores'),int((d[indices%n]<=tol).sum())


def read():
    plan,rows,_ = inputs()
    cfg = plan['meta']['base']['config']
    doc = read_results(PATH)
    if D.archive(doc,__file__,cfg['seed'])!=plan:
        raise ValueError('wrong archive')
    data = doc['results']['rows']
    for row,z in zip(rows,data,strict=True):
        if (z['galaxy']!=row['galaxy'] or z['images']!=row['images'][:2] or z['id']!=row['id']
                or any(len(z[k]['repeats'])!=plan['draws'] for k in ['full','windows'])):
            raise ValueError('wrong cohort')
    return plan,rows,data


def report():
    plan,rows,data = read()
    meta = plan['meta']
    grid = np.asarray(meta['grid'])
    cfg = meta['base']['config']
    tol = cfg['localization']
    mass = cfg['scan']['mass']
    print('# Can the physical grid locate the injection with the galaxy and lens supplied?\n')
    print('D-288 · [Archive](../../results/p6/s3_arc_oracle_v1.json) · '
          '[Earlier masked search](P6_arc_factor.md) · Development simulations only.\n')
    print(f"Search over {len(grid)} positions per mass ({mass:g} and {mass*meta['base']['fraction']:g} "
          f"solar masses). Near means within {tol:g} arcsec. Repeats give nearby peaks among "
          f"{plan['draws']} new noise draws on each fixed scene. Same draws for both pixel sets.\n")
    print('COSMOS | Pixels | Count | Expected error (″) | Observed error (″) | Repeat near | '
          'Expected gap | Observed gap | Best expected | True bound | Control peak')
    print('---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for row,z in zip(rows,data,strict=True):
        for name in ['full','windows']:
            arm = z[name]
            e,o,count = summary(arm,grid,row['position'],tol)
            print(f"{row['galaxy']} | {name} | {arm['pixels']} | {e[0]:.4f} | {o[0]:.4f} | "
                  f"{count} | {e[2]:+.4f} | {o[2]:+.4f} | {e[1]:.4f} | {arm['optimum']:.4f} | "
                  f"{max(arm['scores'][0]):.4f}")
    print('\nExpected error is the distance to the maximum of the expected log likelihood ratio. '
          'Gap is the best nearby score minus the best distant score. True bound uses the injected '
          'profile and position only after the search. The control peak is the maximum log ratio '
          'on the matched no-halo exposure. No alarm threshold. These are forced positions. '
          'Windows are the union of the earlier target pixels, with a supplied model and direct likelihood.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true')
    if not ap.parse_args().write:
        return report()
    plan,rows,old = inputs()
    cfg = plan['meta']['base']['config']
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'],config=dict(plan,fingerprint=stamp),
        dataset_version='D-277 development scenes',packages=provenance.DEFAULT_PACKAGES+
        ('numba','scipy','astropy'),entry_point=__file__,repo_root=ROOT)
    if prov['git_dirty'] or PATH.exists():
        raise ValueError('requires clean code and new output')
    L.setup(cfg)
    data = [run(plan,row,ref) for row,ref in zip(rows,old,strict=True)]
    if stamp!=provenance.code_fingerprint(ROOT) or inputs()[0]!=plan:
        raise ValueError('changed code or inputs')
    write_results(PATH,results=dict(rows=data),provenance=prov)


if __name__=='__main__':
    main()
