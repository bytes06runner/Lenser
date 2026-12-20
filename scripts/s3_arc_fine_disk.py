"""D-338. Position uncertainty on the D-337 fixed pixel sets."""
from pathlib import Path
import sys
import numpy as np
from scipy.special import logsumexp
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_joint_pixels as J
from lenser import arc_block,arc_scale

D,T,S,M = J.D,J.T,J.S,J.M
PATH = ROOT/'results/p6/s3_arc_fine_disk_v1.json'
ARMS = ('none','low','high')


def inputs():
    plan,items,seed = J.inputs()
    doc = D.read_results(J.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,J.__file__,seed)!=plan:
        raise ValueError('parent')
    plan.update(fine_parent=D.file_sha256(J.PATH),spacing='native',prior='uniform discrete disk')
    return plan,list(zip(items,doc['results']['rows'],strict=True)),seed


def offsets(step,radius):
    if not 0<step<=radius:
        raise ValueError('invalid step')
    n = int(np.ceil(radius/step))
    a = np.arange(-n,n+1)*step
    x,y = np.meshgrid(a,a)
    r = np.hypot(x,y)
    q = (r>0)&(r<=np.nextafter(radius,np.inf))
    return np.vstack([np.zeros(2),np.column_stack([x[q],y[q]])])


def evidence(values):
    if values.ndim!=1 or not values.size or not np.isfinite(values).all():
        raise ValueError('bad evidence')
    return dict(winner=int(values.argmax()),mixture=float(logsumexp(values)-np.log(len(values))),
                scores=values.tolist())


def bank(m,x,peak,grid,meta):
    scan = meta['config']['scan']
    kw = arc_scale.halo(D.B.S.S.cosmo,scan['mass']*meta['fraction'],scan['concentration'],scan['truncation'])
    lens = arc_scale.TNFW()
    fields = [lens.derivatives(m.f.x,m.f.y,center_x=u,center_y=v,**kw) for u,v in grid]
    return D.P.C.templates(m,x,peak,fields)


def evaluate(image,site,ref,old,record,prev):
    state,keep,windows,(a,b),x,jac = T.reconstruct(image,site,ref,old)
    m = D.B.S.model
    pool = b|np.any(windows,axis=0)
    mapping = T.select(state,a,b,pool)
    D.B.D.check(mapping,record['disk'])
    held = a|pool
    p,q,light = state[1]
    y = image.ravel()
    prior = D.P.precision(m.n,m.cfg['smooth_width'])
    mean,cov,op,_ = arc_block.predict((p+q).tocsr(),jac,prior,keep,held,
                                       np.where(keep,y,0.),m.f.sky**2+abs(light))
    def project(v):
        return v[held]-op@v[keep]
    meta = D.B.settings['meta']['base']
    axis = m.f.x.reshape(m.f.n,m.f.sampling,m.f.n,m.f.sampling).mean((1,3))[0]
    step = float(np.mean(np.diff(axis)))
    np.testing.assert_allclose(np.diff(axis),step)
    grid = D.B.grid[site]+offsets(step,meta['config']['localization'])
    trials = project(bank(m,x,state[0]['peak'],grid,meta))
    donors = M.selections(mapping,np.flatnonzero(held))
    scores,aux = {},{}
    for arm in ARMS:
        ids = np.flatnonzero(a[held]|donors[arm])
        v = cov[np.ix_(ids,ids)]
        r = S.white(v,(y[held]-mean)[ids])
        t = S.white(v,trials[ids])
        energy = (t*t).sum(0)
        values = r@t-.5*energy
        z = prev['arms'][arm]
        np.testing.assert_allclose([values[0],energy[0]],[z['scores'][-1],z['energy'][-1]],
                                   rtol=1.e-7,atol=1.e-7)
        scores[arm] = evidence(values)
        aux[arm] = ids,v,t,energy
    def diagnose(cols):
        parts = project(cols[:,1:])
        diagnostics = {}
        for arm,(ids,v,t,e) in aux.items():
            raw = S.white(v,parts[ids])
            terms = raw.T@t
            np.testing.assert_allclose(terms.sum(0)-.5*e,scores[arm]['scores'],rtol=1.e-7,atol=1.e-7)
            diagnostics[arm] = dict(terms=terms.tolist(),energy=e.tolist(),power=float(raw[:,1]@raw[:,1]))
        return dict(site=site,grid=grid.tolist(),step=step,arms=scores,diagnostics=diagnostics)
    return diagnose


def measure(job):
    ((((task,ref),old),trace),protected),prev = job
    image,cols,_ = D.scene(task)
    if any(any(r[k]!=old[k] for k in ('galaxy','scene','stream','digest')) for r in (trace,protected,prev)):
        raise ValueError('wrong image')
    records = []
    for p,z,base,r,v in zip(task[-1],old['records'],ref['records'],trace['records'],prev['records'],strict=True):
        try:
            if p!=r['site'] or p!=v['site']:
                raise ValueError('wrong site')
            diagnose = evaluate(image,p,base,z,r,v)
            records.append(diagnose(cols))
        except Exception as exc:
            records.append(dict(site=p,failure=type(exc).__name__,reason=str(exc)))
    return {**old,'records':records}


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,T.R.P.M.setup)
