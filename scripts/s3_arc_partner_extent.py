"""D-309. Geometry audit only on previously unmatched D-307 cases."""
import argparse
import hashlib
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_partner as B
from lenser import provenance
from lenser.arc_prediction import parity
from lenser.source_grid import hats
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

D, P, S = B.D, B.P, B.S
PATH = ROOT/'results/p6/s3_arc_partner_extent_v1.json'


def inputs():
    config, tasks = B.inputs('patch')
    doc = read_results(B.path('patch'))
    if (not doc['results']['complete'] or
            D.archive(doc,B.__file__,config['meta']['base']['config']['seed']) != config):
        raise ValueError('wrong patch source')
    cases = []
    for task, data in zip(tasks,doc['results']['rows'],strict=True):
        i,row,j,s,digest,sites = task
        if (data['galaxy'],data['scene'],data['stream'],data['digest']) != (row['galaxy'],j,s,digest):
            raise ValueError('wrong image')
        for site,z in zip(sites,data['records'],strict=True):
            if z['directions'][0]['selection']['n'] == 0:
                cases.append((task,site,z))
    return dict(parent=config, patch=file_sha256(B.path('patch'))),cases


def regions(model, position, target, sector):
    f = model.f
    def centres(x):
        return x.reshape(f.n,f.sampling,f.n,f.sampling).mean((1,3)).ravel()
    x,y = centres(f.x),centres(f.y)
    r = np.hypot(x,y)
    inner,outer = model.cfg['annulus_arcsec']
    halo = model.blur[target].sum(0).A1>0
    allowed = (model.blur@halo.astype(float)==0)&(x*position[0]+y*position[1]<0)
    ring = allowed&(r>=inner)&(r<=outer)
    if (sector&~ring).any() or not sector.any():
        raise ValueError('regions are not nested')
    return dict(sector=sector, half_ring=ring, half_crop=allowed)


def measure(config, job):
    (_,row,j,s,digest,_),site,ref = job
    f = S.model.f
    cfg = config['meta']['base']['config']
    pos = config['meta']['grid'][site]
    seed = np.random.SeedSequence(cfg['seed'], spawn_key=tuple(row['id']))
    base,mu,_ = D.R.exposures(row)
    data = S.observe((base,mu)[j],f.sky,seed,cfg['noise_stream']+s)
    if hashlib.sha256(data.tobytes()).hexdigest()!=digest:
        raise ValueError('image mismatch')
    e,a,b = P.aperture(S.model,pos,config['widths'],config['axes'])
    mask = e.reshape(f.n,f.n)
    image = np.where(mask,B.A.crop(data,f.n),0.)
    x,peak,info = P.C.patch_prediction.fit(S.model,image,mask,normalize_mask=True)
    D.check(info,ref['fit'])
    if info['failed'] or peak!=ref['peak']:
        raise ValueError('failed replay')
    parts = S.sim.draw('no_sub',seed)
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    pars = parts.lens_kw[:2]+S.A.simulator.angular(parts,'MULTIPOLE_ELL')
    dx,dy = S.sim._lens_model(names,None).alpha(f.x,f.y,pars)
    u,v = f.x-dx-x[0], f.y-dy-x[1]
    design = hats(u,v,S.model.n,S.model.step)
    ori = parity(u,v,f.n*f.sampling)
    truth = tuple((S.model.blur@design.multiply(q[:,None])).tocsr()*peak for q in (ori,~ori))
    p,m,_ = P.operators(S.model,x,peak)
    np.testing.assert_allclose(((truth[0]+truth[1])@x[13:]), S.model.blur@(design@x[13:])*peak)
    observed = P.direction((dict(peak=peak),(p,m,(p+m)@x[13:]),None),
                           f.radius.ravel(),a,b,config['spec'])
    D.check(observed,ref['directions'][0]['selection'])
    masks = regions(S.model,pos,a,b)
    out = dict(galaxy=row['galaxy'],site=site,scene=j,stream=s,image=digest)
    for key,(posop,negop) in [('inferred',(p,m)),('supplied',truth)]:
        result = {}
        for name,donor in masks.items():
            overlap,support,target = P.overlaps(posop,negop,a,donor,peak)
            minimum = config['spec']['min_grid_support']
            valid = (support>=minimum)&(target>=minimum)
            result[name] = dict(target=target,eligible=int(valid.sum()),
                                maximum=float(overlap[valid].max()) if valid.any() else None)
        out[key] = result
    return out


def report(plan, jobs):
    doc = read_results(PATH)
    if D.archive(doc,__file__,plan['parent']['meta']['base']['config']['seed']) != plan:
        raise ValueError('different geometry experiment')
    print('# Where is the missing partner?\n')
    print('D-309 · [Apertures](P6_arc_partner_patch.md) · [Geometry archive](../../results/p6/s3_arc_partner_extent_v1.json). '
          'Every D-307 direction with no qualifying match. Maximum opposite-orientation overlap over '
          'pixels meeting the original grid support requirement. The candidate areas are nested. '
          'The supplied rays use the simulated smooth lens and the fitted coordinate origin.\n')
    print('COSMOS | Site | Scene | Stream | Mapping | Target support | Sector | Opposite half of ring | Opposite half of crop')
    print('---|---:|---|---|---|---:|---:|---:|---:')
    for ((_,row,j,s,digest,_),site,_),r in zip(jobs,doc['results']['rows'],strict=True):
        if (r['galaxy'],r['site'],r['scene'],r['stream'],r['image'])!=(row['galaxy'],site,j,s,digest):
            raise ValueError('wrong site')
        for name in ('inferred','supplied'):
            vals = [r[name][k]['maximum'] for k in ('sector','half_ring','half_crop')]
            valid = [z for z in vals if z is not None]
            if valid != sorted(valid):
                raise ValueError('non-monotone maximum')
            print(f"{row['galaxy']} | {site} | {B.U.W.KEYS[j]} | {'AB'[s]} | {name} | "
                  f"{r[name]['sector']['target']:.4f} | "+' | '.join('N/A' if v is None else f'{v:.6g}' for v in vals))
    print('\nWider areas include pixels seen by the exterior fit. No counts from them were added to prediction. '
          'Overlap measures possible geometric support, irrespective of whether there is useful light.')


if __name__=='__main__':
    ar = argparse.ArgumentParser()
    ar.add_argument('--report',action='store_true')
    plan,jobs = inputs()
    if ar.parse_args().report:
        report(plan,jobs)
    else:
        config = plan['parent']
        cfg = config['meta']['base']['config']
        stamp = provenance.code_fingerprint(ROOT)
        p = provenance.collect(seed=cfg['seed'],config=dict(plan,fingerprint=stamp),
            entry_point=__file__,dataset_version='D-307 unmatched geometry',repo_root=ROOT,
            packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
        if p['git_dirty'] or PATH.exists():
            raise ValueError('requires clean tree and new destination')
        S.setup(cfg)
        rows = [measure(config,case) for case in jobs]
        if stamp!=provenance.code_fingerprint(ROOT) or file_sha256(B.path('patch'))!=plan['patch']:
            raise ValueError('inputs changed')
        write_results(PATH,results=dict(rows=rows),provenance=p)
