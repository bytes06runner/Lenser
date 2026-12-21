"""D-398. Compare exterior predictors for identical cubic halo templates."""
from pathlib import Path
import sys

import numpy as np
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_anchor_effects as A, s3_arc_anchor_covariance as X
from lenser import arc_block, arc_spline

D = A.D
PATH = ROOT/'results/p6/s3_arc_source_cubic_v1.json'
ARMS = ('Native','Cubic')


def inputs():
    cfg,jobs,seed = A.inputs()
    doc = D.read_results(A.PATH)
    sha = D.file_sha256(A.PATH)
    if (sha!=D.B.D.committed_sha(X.PIN,str(A.PATH.relative_to(ROOT)))
            or not doc['results']['complete'] or D.B.D.archive(doc,A.__file__,seed)!=cfg):
        raise ValueError('changed anchor archive')
    cfg.update(anchor_sha256=sha,local_bases=list(ARMS),fixed='geometry variance prior templates',
               difference_step=1.e-6)
    return cfg,list(zip(jobs,doc['results']['rows'],strict=True)),seed


def negative_gradient(u,v,n,step,coeff):
    """Derivatives for an unfiltered, zero-extended cardinal cubic expansion."""
    if (u.ndim!=1 or u.shape!=v.shape or n<3 or n%2!=1 or not 0<step<np.inf
            or coeff.shape!=(n*n,) or not np.isfinite(coeff).all()
            or not np.isfinite([u,v]).all()):
        raise ValueError('bad grid')
    def axis(x):
        z = x/step+n//2
        nodes = np.floor(z).astype(int)[:,None]+np.arange(-1,3)
        d = z[:,None]-nodes
        a = abs(d)
        b = np.where(a<1,(4-6*a*a+3*a**3)/6,(2-a)**3/6)
        slope = np.sign(d)*np.where(a<1,2*a-1.5*a*a,(2-a)**2/2)/step
        return nodes,b,slope
    i,bx,dx = axis(u)
    j,by,dy = axis(v)
    padded = np.pad(coeff.reshape(n,n),1)
    local = padded[(j+1).clip(0,n+1)[:,:,None],(i+1).clip(0,n+1)[:,None,:]]
    return (np.einsum('ijk,ij,ik->i',local,by,dx),
            np.einsum('ijk,ij,ik->i',local,dy,bx))


def derivative(m,x,coeff):
    field = np.zeros_like(m.fields[0])
    u,v,scale,log = m.rays(x,field)
    gx,gy = negative_gradient(u,v,m.n,m.step,coeff)
    radial = (gx*m.f.x+gy*m.f.y)*scale
    j = gx[:,None]*m.dx+gy[:,None]*m.dy
    j[:,2] = (1+x[11])*radial
    lens = m.blur@np.column_stack([j,-x[2]*log*radial])
    def render(delta):
        a,b = m.rays(x+delta,field)[:2]
        return m.blur@arc_spline.sample(a,b,coeff,m.n,m.step,3)
    direction = np.zeros_like(x)
    direction[:12] = np.cos(np.arange(12))
    step = 1.e-6
    change = (render(step*direction)-render(-step*direction))/(2*step)
    err = np.linalg.norm(lens@direction[:12]-change)/np.linalg.norm(change)
    if not err < 1.e-6:
        raise ValueError(f'derivative residual {err}')
    return sparse.csr_matrix(lens),float(err)


def extract(job):
    state = {}
    def note(x,peak):
        state.update(x=x,peak=peak)
    def build(source,prior,e,h,data,var,cov):
        m = D.B.S.model
        x,peak = state['x'],state['peak']
        u,v = m.rays(x,np.zeros_like(m.fields[0]))[:2]
        design = m.blur@arc_spline.basis(u,v,m.n,m.step,3)
        grad = A.H.L.gradient(m.n,m.cfg['smooth_width'])
        np.testing.assert_allclose((grad.T@grad-prior).data,0.,atol=1.e-9)
        coeff,record = arc_spline.refit(design,grad,e,data,var,peak,m.cfg['initial_steps'])
        D.B.D.check(record,job[0][1]['records'][0]['fit'])
        np.testing.assert_allclose(design@coeff,m.blur@arc_spline.sample(u,v,coeff,m.n,m.step,3),
                                   rtol=1.e-8,atol=1.e-7)
        lens,err = derivative(m,x,coeff)
        _,c,o,_ = arc_block.predict(design*peak,lens,prior,e,h,np.where(e,data,0.),var)
        return o,c,err
    return A.extract(job,recover=build,observe_fit=note)


def measure(item):
    pair,parent = item
    z, = parent['records']
    for i,(job,r) in enumerate(pair):
        if (r['digest']!=parent['digests'][i] or
                A.B.A.key(job)!=(parent['galaxy'],z['site'],parent['scene'],i)):
            raise ValueError('changed anchor')
    fits = [extract(job) for job,_ in pair]
    mean,terms = A.common(*fits)
    if z['mean']!=A.digest(mean) or z['identity']!={k:A.digest(fits[0][k]) for k in ('e','h','grid')}:
        raise ValueError('different measurement or support')
    scores = {k:[] for k in ARMS}
    errors = []
    for tag,f in zip(('AAA','BBB'),fits,strict=True):
        e,h = f['e'],f['h']
        op,cov,err = f['blocks']
        errors.append(err)
        for name,(o,c) in zip(ARMS,((f['O'],f['C']),(op,cov)),strict=True):
            result,_ = A.project(o,c,f['T'],e,h,mean,terms)
            if name=='Native':
                for k in ('scores','terms'):
                    np.testing.assert_allclose(result[k],z['arms'][tag][k],rtol=1e-7,atol=1e-7)
            if not parent['scene']:
                np.testing.assert_array_equal(result['terms'][1],np.zeros(len(f['grid'])))
            for k,y in (('observed',mean),('smooth',terms[:,0])):
                result[k] = float(np.sqrt(np.mean((y[h]-o@y[e])**2)))
            scores[name].append(result)
    result = dict(site=z['site'],mean=z['mean'],identity=z['identity'],scores=scores,errors=errors)
    return dict(galaxy=parent['galaxy'],scene=parent['scene'],digests=parent['digests'],records=[result])


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,A.H.E.R.setup)
