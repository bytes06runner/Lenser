"""D-289. Restore fitted source light and compare a consensus of inferred lenses."""
from pathlib import Path
import argparse
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_oracle as O
from lenser import provenance, arc_isolate
from lenser.hashing import file_sha256
from lenser.positive_refit import _sample
from lenser.source_grid import hats
from lenser.results_io import read_results,write_results

A,D,L,S,K = O.A,O.D,O.L,O.S,O.K
ARMS = ['given','full','horizontal','vertical']


def path(i):
    return ROOT/f'results/p6/s3_arc_restore_v1_{i}.json'


def inputs():
    parent,rows,refs = O.inputs()
    return dict(parent=parent,oracle=file_sha256(O.PATH),arms=ARMS),rows,refs


def fields(meta):
    f = L.O.padded
    c = meta['base']['config']['scan']
    h = O.TNFW()
    out = []
    for scale in (1.,meta['base']['fraction']):
        kw = O.halo(S.S.cosmo,c['mass']*scale,c['concentration'],c['truncation'])
        for x,y in meta['grid']:
            out.append(h.derivatives(f.x,f.y,center_x=x,center_y=y,**kw))
    return out


def predict(model,coord,obs,w,peak,bank):
    """At each lens, fit one nonnegative light map and then hold it fixed."""
    null,record,z = L.refit(model,coord,w,obs,return_light=True)
    u,v = coord
    def render(a,b):
        return L.blur@_sample(u-a,v-b,model.n,model.step,z,z,False)
    np.testing.assert_allclose(null,render(0.,0.),atol=1.e-9)
    means = np.stack([null]+[render(a,b) for a,b in bank])
    for j in (0,len(bank)-1):
        a,b = bank[j]
        np.testing.assert_allclose(means[j+1],L.blur@hats(u-a,v-b,model.n,model.step)@z,
                                   rtol=1.e-7,atol=1.e-9)
    return means*peak,record


def score(data,means,sky):
    return K.ratios(data[None,:],means,sky)[0]


def blind(model,image,bank):
    """One exposure only. Three center estimates from full or masked lens fits."""
    fit = model.joint.measure(image)
    obs,w,x,initial,continued = model.fit_null(image,fit['source_fit']['params'])
    if min(fit['start_status']+fit['source_fit']['status'])<=0 or initial['status'] or continued['status'] or x[12]!=0:
        raise ValueError('failed full fit')
    peak = image.max()
    np.testing.assert_array_equal(obs,image.ravel()/peak)
    keys = dict(full=(x,dict(initial=initial,continued=continued)))
    for k,(e,_,_) in zip(ARMS[2:],A.C.folds(model,model.cfg['annulus_arcsec']),strict=True):
        p,_,rec = A.C.patch_prediction.fit(model,image,e.reshape(image.shape),normalize_mask=True)
        if rec['failed'] or p[12]!=0:
            raise ValueError('failed exterior fit')
        keys[k] = p,rec
    out = {}
    for k,(p,rec) in keys.items():
        uv = arc_isolate.fitted_rays(L.O.padded,p)
        means,light = predict(model,uv,obs,w,peak,bank)
        out[k] = dict(fit=rec,light=light,scores=score(image.ravel(),means,model.f.sky).tolist())
    return out,(obs,w,peak,x)


def consensus(record):
    values = np.array([record[name]['scores'] for name in ARMS[1:]])
    if values.ndim!=2 or not np.isfinite(values).all():
        raise ValueError('invalid scores')
    return values.mean(axis=0)


def run(config,row,ref):
    meta = config['parent']['meta']
    cfg = meta['base']['config']
    L.setup(cfg)
    model = S.model
    bank = fields(meta)
    images = A.replay(row)
    out = dict(galaxy=row['galaxy'],images=row['images'][:2])
    for i,(key,image) in enumerate(zip(('control','small'),images,strict=True)):
        record,(obs,w,peak,x) = blind(model,image,bank)
        fit = record['full']['fit']
        if (fit['initial']['vector_sha256']!=row['fits'][i]['digest'] or
                fit['continued']['vector_sha256']!=row['fits'][i]['continued']):
            raise ValueError('different smooth fit')
        for arm,f in zip(ARMS[2:],ref[key],strict=True):
            if record[arm]['fit']!=f['fit']:
                raise ValueError('different masked fit')
        # Only this diagnostic has access to the simulated lens.
        seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id']))
        parts = S.sim.draw('no_sub',seed)
        coords,base,_ = L.rays(parts,model,x)
        mu = D.R.exposures(row)[0]
        np.testing.assert_allclose(base,A.crop(mu,model.f.n).ravel(),rtol=1.e-7,atol=1.e-7)
        means,light = predict(model,coords['translated'],obs,w,peak,bank)
        record['given'] = dict(light=light,scores=score(image.ravel(),means,model.f.sky).tolist())
        out[key] = record
    return out


def read():
    config,rows,_ = inputs()
    plan,_,oracle = O.read()
    if plan!=config['parent']:
        raise ValueError('wrong oracle')
    cfg = plan['meta']['base']['config']
    saved = []
    for i,row in enumerate(rows):
        doc = read_results(path(i))
        z = doc['results']
        if (D.archive(doc,__file__,cfg['seed'])!=dict(config,index=i)
                or z['galaxy']!=row['galaxy'] or z['images']!=row['images'][:2]):
            raise ValueError('changed scene')
        saved.append(z)
    return plan['meta'],rows,oracle,saved


def maps(z,oracle):
    yield 'supplied',np.asarray(oracle['full']['scores'])
    for arm in ARMS:
        yield arm,np.array([z[s][arm]['scores'] for s in ['control','small']])
    yield 'consensus',np.stack([consensus(z[s]) for s in ['control','small']])


def report():
    meta,rows,oracle,saved = read()
    grid = np.array(meta['grid'])
    tol = meta['base']['config']['localization']
    print('# Where does the full-image location change?\n')
    print('D-289 · [Supplied-model diagnostic](P6_arc_oracle.md). Given uses simulated smooth '
          'deflection with an estimated source. Full uses an estimated lens. Horizontal and '
          'vertical name the omitted windows in the lens fit. All light fits use the full '
          'exposure. Consensus averages the three inferred-lens log ratios before maximizing.\n')
    print('COSMOS | Model | Error (″) | Gap | Injected peak | Control peak | Near')
    print('---|---|---:|---:|---:|---:|---:')
    for i,(row,ref,z) in enumerate(zip(rows,oracle,saved,strict=True)):
        distance = np.linalg.norm(grid-row['position'],axis=1)
        for name,values in maps(z,ref):
            if values.shape!=(2,2*len(grid)) or not np.isfinite(values).all():
                raise ValueError('invalid map')
            ctrl,v = values.reshape(2,2,-1).max(1)
            err = distance[v.argmax()]
            gap = v[distance<=tol].max()-v[distance>tol].max()
            print(f"[{row['galaxy']}](../../results/p6/{path(i).name}) | {name} | {err:.4f} | "
                  f"{gap:+.4f} | {v.max():+.4f} | {ctrl.max():+.4f} | {'yes' if err<=tol else 'no'}")
    print(f'\nNear means within {tol:g} arcsec. Gap is the best nearby minus best distant score. '
          'Negative peaks favour the smooth prediction everywhere. No calibrated alarm threshold.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--write',type=int)
    i = ap.parse_args().write
    if i is None:
        return report()
    config,rows,refs = inputs()
    if not 0<=i<len(rows) or path(i).exists():
        raise ValueError('requires existing development pair and new path')
    cfg = config['parent']['meta']['base']['config']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=cfg['seed'],config=dict(config,index=i,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-277 development pairs',
        repo_root=ROOT,packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('requires clean code')
    result = run(config,rows[i],refs[i])
    if stamp!=provenance.code_fingerprint(ROOT) or config!=inputs()[0]:
        raise ValueError('changed inputs')
    write_results(path(i),results=result,provenance=p)
    print('saved',path(i))


if __name__=='__main__':
    main()
