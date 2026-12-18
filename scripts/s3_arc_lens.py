"""D-248. Diagnose main lens and source reconstruction using simulated deflections."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import argparse
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_origins as O
from lenser import provenance
from lenser.bounded_profile import solve
from lenser.source_grid import hats, optics
from lenser.results_io import read_results, write_results
from lenser.hashing import file_sha256

S = O.S
PATH = ROOT/'results/p6/s3_arc_lens_v1.json'


def plan():
    return dict(**O.plan(), components=file_sha256(O.PATH))


def setup(cfg):
    global blur
    O.setup(cfg)
    f = O.padded
    j = (f.n-S.model.f.n)//2
    ix = np.arange(f.n**2).reshape(f.n,f.n)[j:-j,j:-j].ravel()
    blur = optics(f)[ix]


def gradient(side, width):
    d = sparse.diags([-1.,1.],[0,1],shape=(side-1,side))
    eye = sparse.eye(side)
    return sparse.vstack([sparse.kron(eye,d),sparse.kron(d,eye)])/width


def projected(f, dx, dy, model):
    """Approximate true deflection, without a translation, at the isothermal slope."""
    a = np.vstack([f.dx[:,2:],f.dy[:,2:]])
    r = np.hypot(f.x,f.y)
    inner,outer = model.cfg['annulus_arcsec']
    use = np.tile((r>=inner)&(r<=outer),2)
    coef,_,rank,_ = np.linalg.lstsq(a[use], np.r_[dx,dy][use], rcond=None)
    if rank != a.shape[1]:
        raise ValueError('rank deficient deflection basis')
    pred = a@coef
    return pred[:len(dx)],pred[len(dx):],coef


def rays(parts, model, x):
    f = O.padded
    sim = S.sim
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    truth = parts.lens_kw[:2]+S.A.simulator.angular(parts,'MULTIPOLE_ELL')
    dx,dy = sim._lens_model(names,None).alpha(f.x,f.y,truth)
    mx,my,coef = projected(f,dx,dy,model)
    cx,cy = [parts.src_kw[0][k] for k in ('center_x','center_y')]
    radius = np.hypot(f.x,f.y)
    factor = 1.-x[2]*((radius/x[2])**(-x[11])-1.)/radius
    fitted = (f.x*factor-f.dx@x[:11], f.y*factor-f.dy@x[:11])
    arm = dict(fitted=fitted,exact=(f.x-dx-cx,f.y-dy-cy),projected=(f.x-mx-cx,f.y-my-cy),
               translated=(f.x-dx-x[0],f.y-dy-x[1]))
    from lenstronomy.LightModel.light_model import LightModel
    light = LightModel(parts.src_list).surface_brightness(f.x-dx,f.y-dy,parts.src_kw)
    counts = blur@light * sim.s.pix_scale**2 * parts.exp_time
    lo,hi = model.cfg['annulus_arcsec']
    annulus = (radius>=lo)&(radius<=hi)
    err = (dx-mx)**2+(dy-my)**2
    return arm, counts, dict(annular_rms=float(np.sqrt(err[annulus].mean())),
                     rms=float(np.sqrt(np.mean((dx-mx)**2+(dy-my)**2))),
                     outside=bool(np.any(coef<model.lo[2:11]) or np.any(coef>model.hi[2:11])))


def refine_light(matrix,rhs,coeff,limit):
    """Recenter the identical quadratic so the solver can resolve small improvements."""
    old = coeff[:,0]
    residual = rhs-matrix@old
    delta,_,_,nit = solve(matrix,residual[:,None],-old,np.full_like(old,np.inf),limit)
    x = old+delta[:,0]
    r = matrix@x-rhs
    if (x<0).any() or not r@r <= residual@residual+1.e-9:
        raise ValueError('infeasible or worse correction')
    # Check the final vector directly, including any roundoff in the addition.
    g = matrix.T@r
    p = np.where((x==0)&(g>0),0.,g)
    h = (matrix.T@matrix).tocsc()
    d = splu(h,permc_spec='MMD_AT_PLUS_A').solve(p)
    gap = .5*(p@d)
    if not (0<=gap<np.inf and np.linalg.norm(h@d-p)<=1.e-7*max(1.,np.linalg.norm(p))):
        raise ValueError('unstable correction')
    return x[:,None],np.array([.5*(r@r)]),np.array([gap]),nit


def refit(model, coord, w, obs, wide=False, *, return_light=False):
    n = 2*model.n-1 if wide else model.n
    penalty = gradient(n, model.cfg['smooth_width'])
    design = blur@hats(*coord,n,model.step)
    matrix = sparse.vstack([sparse.diags(w)@design,penalty],format='csr')
    rhs = np.r_[w*obs,np.zeros(penalty.shape[0])]
    coeff, cost, gap, steps = solve(matrix,rhs[:,None],np.zeros(matrix.shape[1]),
                                  np.full(matrix.shape[1],np.inf),model.cfg['initial_steps'])
    initial_gap = gap[0]
    refinements = 0
    if return_light:
        while gap[0] > 1.e-7*max(1.,cost[0]) and refinements < 2:
            coeff,cost,gap,nit = refine_light(matrix,rhs,coeff,model.cfg['initial_steps'])
            steps[0] += nit[0]
            refinements += 1
    if gap[0] > 1.e-7*max(1.,cost[0]) or np.any(coeff<0):
        raise ValueError(('source fit precision',gap,cost))
    out = design@coeff[:,0]
    record = dict(loss=float(cost[0]),gap=float(gap[0]),iterations=steps[0])
    if return_light:
        record.update(refinements=refinements,initial_gap=float(initial_gap))
        return out, record, coeff[:,0]
    return out, record


def check(task):
    row, diag = task
    data = []
    O.B.P.V.verify_scene(row,data)
    clean,image = data[0]
    model = S.model
    fit = row['fits'][0]
    start = model.joint.measure(image)['source_fit']['params']
    obs,w,x,record,_ = model.fit_null(image,start)
    if record['vector_sha256'] != fit['initial']['vector_sha256'] or row['galaxy']!=diag['galaxy']:
        raise ValueError('unmatched fit')
    i,j = (np.array(image.shape)-model.f.n)//2
    def crop(y):
        return y[i:i+model.f.n,j:j+model.f.n].ravel()
    target = crop(clean)/crop(image).max()
    seed = np.random.SeedSequence(S.cfg['seed'],spawn_key=tuple(row['id']))
    source = S.sim.draw('no_sub',seed)
    arms, counts, info = rays(source,model,x)
    np.testing.assert_allclose(counts,crop(clean),rtol=1.e-6,atol=1.e-6)
    info['max_count_error'] = float(np.max(np.abs(counts-crop(clean))))
    idx = int(np.argmax(fit['maps']['joint']))
    u,v,_,_ = model.rays(x,np.zeros_like(model.fields[0]))
    a,b = model.fields[idx]
    t = w*(model.blur@((hats(u-a,v-b,model.n,model.step)-hats(u,v,model.n,model.step))@x[13:]))
    plus, minus, lens = O.B.D.A.operators(model,x,1.)
    design = sparse.diags(w)@sparse.hstack([plus+minus,lens])
    prior = sparse.block_diag([O.B.D.A.precision(model.n,model.cfg['smooth_width']),
                               sparse.csr_matrix((lens.shape[1],lens.shape[1]))])
    h = (design.T@design+prior).tocsc()
    filt = t-design@splu(h,permc_spec='MMD_AT_PLUS_A').solve(design.T@t)
    def stats(pred):
        mismatch = w*(target-pred)
        return dict(mse=float(np.mean(mismatch**2)),term=float(mismatch@filt/fit['rms']**2))
    original = stats(O.predict(O.padded,model,x))
    np.testing.assert_allclose(original['term'],diag['outcomes'][0]['values']['mismatch'][0],atol=1.e-6)
    out = dict(original=original)
    for name,coord in arms.items():
        pred, desc = refit(model,coord,w,obs)
        out[name] = dict(**stats(pred),**desc)
    for name in ('exact','fitted','projected','translated'):
        pred, desc = refit(model,arms[name],w,obs,wide=True)
        out['wide_'+name] = dict(**stats(pred),**desc)
    return dict(galaxy=row['galaxy'],index=idx,arms=out,approximation=info)


def path(part):
    return PATH.with_name(PATH.stem+f'_part{part}.json')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('part',type=int,choices=range(3))
    part = parser.parse_args().part
    dest = path(part)
    meta = plan()
    cfg, run, _ = O.R.replay()
    diag = read_results(O.PATH)
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'],config=dict(meta,fingerprint=stamp,part=part),
        dataset_version='D-242 no-halo source refits at fixed deflection',packages=provenance.DEFAULT_PACKAGES+
        ('numba','scipy','astropy','scikit-learn'),entry_point=__file__,repo_root=ROOT)
    if prov['git_dirty'] or dest.exists() or diag['provenance']['git_dirty']:
        raise ValueError('requires clean code and new output')
    tasks = list(zip(run['rows'][cfg['cal_groups']:],diag['results']['rows'],strict=True))
    if any(diag['provenance']['config'][k]!=v for k,v in O.plan().items()):
        raise ValueError('wrong parent')
    tasks = tasks[part::3]
    rows = []
    with ProcessPoolExecutor(3,initializer=setup,initargs=(cfg,)) as pool:
        for record in pool.map(check,tasks):
            rows.append(record)
            if len(rows)%8==0:
                print('checked',len(rows),flush=True)
    if stamp!=provenance.code_fingerprint(ROOT) or plan()!=meta:
        raise RuntimeError('changed inputs')
    write_results(dest,results=dict(rows=rows),provenance=prov)


if __name__=='__main__':
    main()
