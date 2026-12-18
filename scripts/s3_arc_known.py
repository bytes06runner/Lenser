"""D-251. Search without the injected position given simulator source and main lens."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import sys
import numpy as np
from lenstronomy.LightModel.light_model import LightModel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_origins as O
from lenser import provenance
from lenser.halo_scan import TNFW, halo
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results
from lenser.source_grid import optics

S = O.S


def path(split):
    return ROOT/f'results/p6/s3_arc_known_v1_{split}.json'


def plan(split):
    return dict(**O.plan(),split=split,calibration=file_sha256(path('cal')) if split=='eval' else None)


def setup(cfg,grid):
    global blur, fields, profile
    O.setup(cfg)
    f = O.padded
    k = (f.n-S.model.f.n)//2
    ix = np.arange(f.n**2).reshape(f.n,f.n)[k:-k,k:-k].ravel()
    blur = optics(f)[ix]
    c = cfg['scan']
    profile = halo(S.S.cosmo,c['mass'],c['concentration'],c['truncation'])
    h = TNFW()
    np.testing.assert_allclose(S.model.joint.scan.grid,grid,rtol=0.,atol=1.e-12)
    fields = [h.derivatives(f.x,f.y,center_x=x,center_y=y,**profile) for x,y in grid]


def ratios(y,means,sky):
    """Rows of y are exposures. Row zero of means is the negative prediction."""
    var = np.abs(means)+sky**2
    if not (var>0.).all():
        raise ValueError('invalid variance')
    ll = np.stack([-.5*(np.log(var)+(image-means)**2/var).sum(1) for image in y])
    scores = ll[:,1:]-ll[:,:1]
    if not np.isfinite(scores).all():
        raise ValueError('nonfinite likelihood')
    return scores


def expected_ratios(truth,means,sky):
    # E[(Y-mu)^2] = variance of Y plus squared bias.
    var = np.abs(means)+sky**2
    ll = np.stack([-.5*(np.log(var)+(abs(m)+sky**2+(m-means)**2)/var).sum(1) for m in truth])
    diff = ll[:,1:]-ll[:,:1]
    if not np.isfinite(diff).all() or (diff[0]>1.e-7).any():
        raise ValueError('invalid expected ratio')
    return diff


def predict(source):
    f = O.padded
    sim = S.sim
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    truth = source.lens_kw[:2]+S.A.simulator.angular(source,'MULTIPOLE_ELL')
    dx,dy = sim._lens_model(names,None).alpha(f.x,f.y,truth)
    u,v = f.x-dx,f.y-dy
    light = LightModel(source.src_list)
    def render(a,b):
        flux = light.surface_brightness(u-a,v-b,source.src_kw)
        return (blur@flux)*(sim.s.pix_scale**2*source.exp_time)
    return np.stack([render(0.,0.)]+[render(a,b) for a,b in fields])


def measure(row):
    data = []
    O.B.P.V.verify_scene(row,data)
    sim = S.sim
    seed = np.random.SeedSequence(S.cfg['seed'],spawn_key=tuple(row['id']))
    source = sim.draw('no_sub',seed)
    n = S.model.f.n
    def crop(image):
        i,j = (np.array(image.shape)-n)//2
        return image[i:i+n,j:j+n].ravel()
    means = predict(source)
    y = np.stack([crop(image) for _,image in data])
    sky = sim.s.background_rms*source.exp_time
    scores = ratios(y,means,sky)
    average = expected_ratios(np.stack([crop(mu) for mu,_ in data]),means,sky)
    # Validate a grid point chosen independently of the score or injection.
    j = int(row['id'][-1])%len(fields)
    x,z = S.model.joint.scan.grid[j]
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL','TNFW']
    truth = source.lens_kw[:2]+S.A.simulator.angular(source,'MULTIPOLE_ELL')
    test = sim.render(names,truth+[dict(profile,center_x=x,center_y=z)],source.src_list,
                      source.src_kw,source.exp_time)
    expected = np.stack([crop(data[0][0]),crop(test)])
    np.testing.assert_allclose(means[[0,j+1]],expected,rtol=1.e-7,atol=1.e-7)
    from scipy.stats import norm
    check = norm.logpdf(y[:,None,:],loc=expected,scale=np.sqrt(abs(expected)+sky**2)).sum(2)
    np.testing.assert_allclose(scores[:,j],check[:,1]-check[:,0],rtol=1.e-7,atol=1.e-6)
    truth = np.stack([crop(mu) for mu,_ in data])[:,None,:]
    ratio = (abs(truth)+sky**2)/(abs(expected)+sky**2)
    kl = .5*np.sum(ratio-1.-np.log(ratio)+(truth-expected)**2/(abs(expected)+sky**2),axis=2)
    np.testing.assert_allclose(average[:,j],kl[:,0]-kl[:,1],rtol=1.e-7,atol=1.e-6)
    return dict(galaxy=row['galaxy'],images=row['images'],scores=scores.tolist(),average=average.tolist(),audit_index=j,
                max_error=float(np.max(abs(expected-means[[0,j+1]]))),
                ratio_error=float(np.max(abs(scores[:,j]-check[:,1]+check[:,0]))))


def cutoff(rows,cfg):
    z = np.array([np.max(r['scores'][0]) for r in rows])
    k = cfg['calibration_flags']
    cut = np.sort(z)[-k-1]
    if len(rows)!=cfg['cal_groups'] or (z>cut).sum()!=k:
        raise ValueError('invalid calibration')
    return float(cut)


def read(split,parents,grid):
    doc = read_results(path(split))
    meta = plan(split)
    p,run = doc['provenance'],doc['results']
    if p['git_dirty'] or not p['entry_point']['clean'] or any(p['config'][k]!=v for k,v in meta.items()):
        raise ValueError('bad provenance')
    for r,parent in zip(run['rows'],parents,strict=True):
        z = np.asarray(r['scores'])
        errors = np.array([r['max_error'],r['ratio_error']])
        if not np.isfinite(errors).all() or np.any(errors<0) or np.max(r['average'][0])>1.e-7:
            raise ValueError('invalid diagnostic')
        if (np.shape(r['average'])!=z.shape or not np.isfinite(r['average']).all()
            or z.shape!=(len(parent['images']),len(grid)) or not np.isfinite(z).all()
            or r['images']!=parent['images'] or r['galaxy']!=parent['galaxy']
            or r['audit_index']!=parent['id'][-1]%len(grid)):
            raise ValueError('wrong match')
    if split=='cal' and run['cut']!=cutoff(run['rows'],meta['config']):
        raise ValueError('wrong cutoff')
    return run,p['config']['fingerprint']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('split',choices=('cal','eval'))
    split = parser.parse_args().split
    meta = plan(split)
    cfg,run,grid = O.R.replay()
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(meta,fingerprint=stamp),
        dataset_version='D-242 conditional template search',packages=provenance.DEFAULT_PACKAGES+
        ('numba','scipy','astropy','scikit-learn'),entry_point=__file__,repo_root=ROOT)
    if prov['git_dirty'] or path(split).exists():
        raise ValueError('requires clean code and new output')
    c = cfg['cal_groups']
    jobs = run['rows'][:c]
    if split=='eval':
        cal,old = read('cal',jobs,grid)
        if old!=stamp:
            raise ValueError('different code')
        jobs = run['rows'][c:]
    rows = []
    with ProcessPoolExecutor(4,initializer=setup,initargs=(cfg,grid)) as pool:
        for r in pool.map(measure,jobs):
            rows.append(r)
            if len(rows)%8==0:
                print(split,len(rows),flush=True)
    cut = cutoff(rows,cfg) if split=='cal' else cal['cut']
    if stamp!=provenance.code_fingerprint(ROOT) or plan(split)!=meta:
        raise RuntimeError('changed code')
    write_results(path(split),results=dict(rows=rows,cut=cut),provenance=prov)


if __name__=='__main__':
    main()
