"""D-354. Forward response and exterior transfer at known development injections."""
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_bank_split as M
from lenser import arc_block, arc_scale
from lenser.source_grid import hats

D, T, F = M.D, M.T, M.F
L = D.L
PATH = ROOT / 'results/p6/s3_arc_response_v1.json'
LABELS = ('nearest', 'center', 'profile', 'fit_grid', 'fit_refit', 'fit_true',
          'true_grid', 'true_refit', 'true_true')


def inputs():
    plan, pairs, seed = M.inputs()
    jobs = []
    meta = plan['meta']['meta']
    for pair in pairs:
        task, ref, old, trace, fine, _ = pair[1]
        for i, site in enumerate(task[-1]):
            records = [r['records'][i] for r in (ref,old,trace,fine)]
            if any(r.get('site',site) != site for r in records):
                raise ValueError('different site')
            grid = np.asarray(records[-1]['grid'])
            tol = meta['base']['config']['localization']
            np.testing.assert_allclose(grid, meta['grid'][site]+F.offsets(records[-1]['step'],tol))
            distance = np.linalg.norm(grid-task[1]['position'],axis=1)
            if distance[0] <= tol:
                jobs.append((task,site,records,int(distance.argmin())))
    if not jobs:
        raise ValueError('no nearby disks')
    plan.update(response=list(LABELS), sample='D338 near, injected only',
                stages=['raw','source','joint'], masks=['none','high'])
    return plan,jobs,seed


def setup(plan):
    D.B.setup(plan['meta'])
    L.setup(plan['meta']['meta']['base']['config'])


def metrics(cov, h, e, operators):
    """Columns hold the simulated response, then candidate responses in counts."""
    if h.ndim!=2 or h.shape[1]<2 or e.shape[1]!=h.shape[1] or not np.isfinite(np.vstack([h,e])).all():
        raise ValueError('invalid responses')
    chol = np.linalg.cholesky(cov)
    raw = solve_triangular(chol,h,lower=True)
    out = {}
    for key,op in [('raw',None),*operators.items()]:
        ext = np.zeros_like(raw) if op is None else solve_triangular(chol,op@e,lower=True)
        z = raw-ext
        power = (z*z).sum(0)
        if not (power>0).all() or not np.isfinite(power).all():
            raise ValueError('degenerate response')
        signal = z[:,0]@z[:,1:]
        u,v = [a[:,1:]-a[:,[0]] for a in (raw,ext)]
        err = ((z[:,1:]-z[:,[0]])**2).sum(0)
        cross = -2*(u*v).sum(0)
        np.testing.assert_allclose(err,(u*u).sum(0)+(v*v).sum(0)+cross,atol=1e-8)
        out[key] = dict(power=float(power[0]), relative_power=float(power[0]/(raw[:,0]@raw[:,0])),
                        energy=power[1:].tolist(), signal=signal.tolist(),
                        cosine=(signal/np.sqrt(power[0]*power[1:])).tolist(),
                        amplitude=np.sqrt(power[1:]/power[0]).tolist(),
                        error=(err/power[0]).tolist(), exterior=(v*v).sum(0).tolist(),
                        cross=cross.tolist())
    return out


def system(image,site,records):
    ref,old,trace,fine = records
    state,keep,windows,(a,b),x,jac = T.reconstruct(image,site,ref,old)
    if state[0]['fit']['final']['vector_sha256'] != trace['digest']:
        raise ValueError('fit')
    m = D.B.S.model
    pool = b | np.any(windows,axis=0)
    held = a | pool
    if (keep&held).any() or (a&pool).any():
        raise ValueError('overlap')
    mapping = T.select(state,a,b,pool)
    D.B.D.check(mapping,trace['disk'])
    high = F.M.selections(mapping,np.flatnonzero(held))['high']
    masks = dict(none=a[held],high=a[held]|high)
    p,q,light = state[1]
    design = (p+q).tocsr()
    prior = D.P.precision(m.n,m.cfg['smooth_width'])
    var = m.f.sky**2+abs(light)
    data = np.where(keep,image.ravel(),0.)
    _,cov,joint,within = arc_block.predict(design,jac,prior,keep,held,data,var)
    _,check,source = D.P.C.predict(design,prior,keep,held,data,var)
    np.testing.assert_allclose(check,within)
    return x,state[0]['peak'],keep,held,masks,cov,dict(source=source,joint=joint),var


def render(row,parts,x,peak,keep,var,cols,nearest):
    from lenstronomy.LightModel.light_model import LightModel
    m = D.B.S.model
    meta = D.B.settings['meta']['base']
    pos = row['position']
    native = F.bank(m,x,peak,np.array([nearest,pos]),meta)
    def field(f):
        return arc_scale.TNFW().derivatives(f.x,f.y,center_x=pos[0],center_y=pos[1],**row['angular'][0])
    delta = D.P.C.templates(m,x,peak,[field(m.f)])
    u,v,*_ = m.rays(x,np.zeros_like(m.fields[0]))
    dx,dy = field(m.f)
    def grid(a,b):
        return hats(a,b,m.n,m.step)
    np.testing.assert_allclose(m.blur@((grid(u-dx,v-dy)-grid(u,v))@(peak*x[13:])),
                               delta[:,0],atol=1e-7)
    uv,counts,_ = L.rays(parts,m,x)
    np.testing.assert_allclose(counts,cols[:,1],atol=1e-6,rtol=1e-7)
    dx,dy = field(L.O.padded)
    light = LightModel(parts.src_list)
    def continuous(u,v):
        return (L.blur@light.surface_brightness(u+x[0],v+x[1],parts.src_kw)
                * D.B.S.sim.s.pix_scale**2 * parts.exp_time)
    columns = [cols[:,2],native,delta]
    fits = {}
    for key in ('fitted','translated'):
        u,v = uv[key]
        basis = grid(u-dx,v-dy)-grid(u,v)
        _,fits[key],coeff = L.refit(m,(u,v),np.where(keep,peak/np.sqrt(var),0.),
                                   np.where(keep,cols[:,0]/peak,0.),return_light=True)
        columns.append(L.blur@(basis@(peak*np.column_stack([x[13:],coeff]))))
        columns.append(continuous(u-dx,v-dy)-continuous(u,v))
    values = np.column_stack(columns)
    np.testing.assert_allclose(values[:,-1],values[:,0],atol=1e-6,rtol=1e-7)
    return values,fits


def evaluate(job):
    task,site,records,index = job
    image,cols,parts = D.scene(task)
    x,peak,keep,held,masks,cov,ops,var = system(image,site,records)
    fine = records[-1]
    values,fits = render(task[1],parts,x,peak,keep,var,cols,fine['grid'][index])
    arms = {}
    for name,mask in masks.items():
        arms[name] = metrics(cov[np.ix_(mask,mask)],values[held][mask],values[keep],
                             {k:v[mask] for k,v in ops.items()})
        ref = fine['diagnostics'][name]
        j = arms[name]['joint']
        np.testing.assert_allclose([j['power'],j['energy'][0],j['signal'][0]],
            [ref['power'],ref['energy'][index],ref['terms'][1][index]],rtol=1e-7,atol=1e-7)
    return dict(galaxy=task[1]['galaxy'],stream=task[3],digest=task[4],
                records=[dict(site=site,index=index,arms=arms,fits=fits)])


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,evaluate,setup)
