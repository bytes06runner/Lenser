"""D-336. Verify a constrained update on fixed candidate apertures."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_trace as T
from lenser import arc_protected as H, arc_block

D,S = T.D,T.S
PATH = ROOT/'results/p6/s3_arc_protected_v1.json'
ARMS = ('none','self','opposite','low','high','safe_low','safe_high')


def inputs():
    plan,jobs,seed = T.inputs()
    doc = D.read_results(T.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,T.__file__,seed)!=plan:
        raise ValueError('wrong trace')
    plan.update(trace_archive=D.file_sha256(T.PATH),arms=list(ARMS),protect='smaller TNFW')
    return plan,list(zip(jobs,doc['results']['rows'],strict=True)),seed


def selections(mapping,h):
    base = np.zeros(h.size,dtype=bool)
    out = dict(none=base,self=base)
    for key,scope,label in [('opposite','original','high'),('high','all','high'),('low','all','low')]:
        ids = mapping[scope][label]['ids']
        out[key] = np.isin(h,ids)
        if out[key].sum()!=len(ids) or len(ids)!=mapping[scope]['n']:
            raise ValueError('missing donor')
    out.update(safe_low=out['low'],safe_high=out['high'])
    return out


def evaluate(image,site,ref,old,record):
    m = D.B.S.model
    state,keep,windows,(a,b),x,jac = T.reconstruct(image,site,ref,old)
    pool = b|np.any(windows,axis=0)
    mapping = T.select(state,a,b,pool)
    D.B.D.check(mapping,record['disk'])
    if state[0]['fit']['final']['vector_sha256']!=record['digest']:
        raise ValueError('changed fit')
    held = a|pool
    h = np.flatnonzero(held)
    target = a[held]
    p,q,light = state[1]
    y = image.ravel()
    prior = D.P.precision(m.n,m.cfg['smooth_width'])
    mean,cov,op,within = arc_block.predict((p+q).tocsr(),jac,prior,keep,held,
                                            np.where(keep,y,0.),m.f.sky**2+abs(light))
    def residual(v):
        return v[held]-op@v[keep]
    model_fields = D.B.bank[[site,site+len(D.B.grid)]]
    delta = residual(D.P.C.templates(m,x,state[0]['peak'],model_fields))
    obs = y[held]-mean
    bias = residual(light)
    baseline = cov[np.ix_(target,target)]
    arms = {}
    for name,donor in selections(mapping,h).items():
        protected = name.startswith('safe_')
        g = H.gain(within,target,donor,delta[:,-1] if protected else None)
        v = H.propagate(cov,target,donor,g)
        change = H.remove(delta,target,donor,g)
        r = H.remove(obs,target,donor,g)
        if name=='self':
            r -= bias[target]
        if protected:
            np.testing.assert_allclose(change[:,-1],delta[target,-1],rtol=1.e-8,atol=1.e-7)
        z = D.P.C.measure(r,np.zeros_like(r),v,change)
        t = S.white(v,change)
        energy = np.sum(t*t,axis=0)
        np.testing.assert_allclose(z['scores'],S.white(v,r)@t-.5*energy,atol=1.e-7)
        arms[name] = (dict(scores=z['scores'],energy=energy.tolist(),loss=z['loss'],n=int(donor.sum())),r,g,donor)
    # Closure returned only after every prediction and score is fixed.
    def diagnose(truth):
        mu,signal = truth.T
        direct = residual(signal)
        result = {}
        for name,(z,r,g,donor) in arms.items():
            actual = H.remove(direct,target,donor,g)
            frozen = S.white(baseline,np.column_stack([direct[target],actual]))
            # Control conditional target, holding the noisy prediction fixed.
            err = S.white(baseline,np.column_stack([r,r+mu[a]-y[a]]))
            result[name] = dict(**z,residual=r.tolist(),mse=np.mean(err**2,axis=0).tolist(),
                                gram=(frozen.T@frozen).tolist())
        return dict(site=site,held=np.flatnonzero(a).tolist(),direct=direct[target].tolist(),arms=result)
    return diagnose


def measure(job):
    ((task,ref),old),trace = job
    image,cols,_ = D.scene(task)
    if any(old[k]!=trace[k] for k in ('galaxy','scene','stream','digest')):
        raise ValueError('changed trace')
    records = []
    for p,z,base,r in zip(task[-1],old['records'],ref['records'],trace['records'],strict=True):
        try:
            if p!=r['site']:
                raise ValueError('site mismatch')
            predict = evaluate(image,p,base,z,r)
            records.append(predict(cols[:,1:3]))
        except Exception as exc:
            records.append(dict(site=p,failure=type(exc).__name__,reason=str(exc)))
    return {**old,'records':records}


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,T.R.P.M.setup)
