"""D-337. Joint evidence on fixed trial apertures and matched secondary pixels."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_protected as M
from lenser import arc_block, arc_scale

D,T,S = M.D,M.T,M.S
PATH = ROOT/'results/p6/s3_arc_joint_pixels_v1.json'
ARMS = ('none','opposite','low','high')


def inputs():
    plan,jobs,seed = M.inputs()
    doc = D.read_results(M.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,M.__file__,seed)!=plan:
        raise ValueError('wrong parent')
    plan.update(joint=D.file_sha256(M.PATH),joint_arms=list(ARMS))
    return plan,list(zip(jobs,doc['results']['rows'],strict=True)),seed


def joint(cov,residual,templates,a,b):
    """Whiten in target-first order. Last rows are conditional donor innovations."""
    if (a&b).any() or not a.any() or a.dtype!=bool or b.dtype!=bool:
        raise ValueError('invalid regions')
    ids = np.r_[np.flatnonzero(a),np.flatnonzero(b)]
    v = cov[np.ix_(ids,ids)]
    r = S.white(v,residual[ids])
    t = S.white(v,templates[ids])
    terms = t*(r[:,None]-.5*t)
    split = a.sum()
    score = terms.sum(0)
    # Separate dense solve in native order, independent of triangular whitening.
    u = a|b
    check = np.linalg.solve(cov[np.ix_(u,u)],templates[u])
    np.testing.assert_allclose(score,((residual[u,None]-.5*templates[u])*check).sum(0),
                               rtol=1.e-7,atol=1.e-7)
    return dict(scores=score.tolist(),increment=terms[split:].sum(0).tolist(),
                energy=(t*t).sum(0).tolist(),count=int(b.sum())),(ids,v,t,split)


def diagnose(state,parts,exact,score):
    ids,v,t,split = state
    y = S.white(v,parts[ids])
    z = S.white(v,exact[ids])
    terms = y.T@t
    np.testing.assert_allclose(terms.sum(0)-.5*(t*t).sum(0),score,atol=1.e-7,rtol=1.e-7)
    # Raw Gram matrices also retain the control case with zero injection.
    cols = np.column_stack([y[:,1],t[:,-1],z])
    return dict(terms=terms.tolist(),extra=(y[split:].T@t[split:]).tolist(),
                gram=(cols.T@cols).tolist())


def evaluate(image,site,ref,old,record,prev):
    state,keep,windows,(a,b),x,jac = T.reconstruct(image,site,ref,old)
    m = D.B.S.model
    pool = b|np.any(windows,axis=0)
    mapping = T.select(state,a,b,pool)
    D.B.D.check(mapping,record['disk'])
    held = a|pool
    p,q,light = state[1]
    peak = state[0]['peak']
    prior = D.P.precision(m.n,m.cfg['smooth_width'])
    y = image.ravel()
    mean,cov,op,_ = arc_block.predict((p+q).tocsr(),jac,prior,keep,held,
                                       np.where(keep,y,0.),m.f.sky**2+abs(light))
    def project(v):
        return v[held]-op@v[keep]
    fields = D.B.bank[[site,site+len(D.B.grid)]]
    templates = project(D.P.C.templates(m,x,peak,fields))
    donors = M.selections(mapping,np.flatnonzero(held))
    arms,states = {},{}
    for key in ARMS:
        rec,aux = joint(cov,y[held]-mean,templates,a[held],donors[key])
        np.testing.assert_allclose(np.subtract(rec['scores'],rec['increment']),
                                   prev['arms']['none']['scores'],rtol=1.e-7,atol=1.e-7)
        arms[key],states[key] = rec,aux
    def diagnostic(cols,position):
        meta = D.B.settings['meta']['base']
        cfg = meta['config']['scan']
        args = arc_scale.halo(D.B.S.S.cosmo,cfg['mass']*meta['fraction'],cfg['concentration'],cfg['truncation'])
        field = arc_scale.TNFW().derivatives(m.f.x,m.f.y,center_x=position[0],center_y=position[1],**args)
        exact = project(D.P.C.templates(m,x,peak,[field]))[:,0]
        parts = project(cols[:,1:])
        return dict(site=site,arms=arms,diagnostics={
            key:diagnose(states[key],parts,exact,arms[key]['scores']) for key in ARMS})
    return diagnostic


def measure(job):
    (((task,ref),old),trace),prev = job
    image,cols,_ = D.scene(task)
    if any(old[k]!=prev[k] or old[k]!=trace[k] for k in ('galaxy','scene','stream','digest')):
        raise ValueError('changed image')
    records = []
    for p,z,base,r,v in zip(task[-1],old['records'],ref['records'],trace['records'],prev['records'],strict=True):
        try:
            if p!=r['site'] or p!=v['site']:
                raise ValueError('site')
            diagnostic = evaluate(image,p,base,z,r,v)
            records.append(diagnostic(cols,task[1]['position']))
        except Exception as exc:
            records.append(dict(site=p,failure=type(exc).__name__,reason=str(exc)))
    return {**old,'records':records}


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,T.R.P.M.setup)
