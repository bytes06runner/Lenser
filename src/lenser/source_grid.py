"""Profile a signed pixelised brightness correction in the linearised halo search."""
import numpy as np
from scipy import sparse
from scipy.linalg import cho_factor, cho_solve
from scipy.ndimage import gaussian_filter, gaussian_filter1d


def optics(fit):
    """Sparse equivalent of AngularFit.project, with the same boundary convention."""
    n, k = fit.n, fit.sampling
    blur = gaussian_filter1d(np.eye(n),fit.sigma,axis=0,mode='constant',truncate=3.)
    b = sparse.csr_matrix(np.repeat(blur/k,k,axis=1))
    return sparse.kron(b,b,format='csr')


def hats(x,y,n,step):
    """Tensor-product linear hat functions. Centres outside the grid have zero weight."""
    if step<=0 or n<3 or n%2!=1 or x.shape!=y.shape or x.ndim!=1:
        raise ValueError('invalid grid')
    u,v = x/step+n//2,y/step+n//2
    i,j = np.floor(u).astype(int),np.floor(v).astype(int)
    rows,cols,vals = [],[],[]
    for dx,dy in ((0,0),(0,1),(1,0),(1,1)):
        a,b = i+dx,j+dy
        ok = (a>=0)&(a<n)&(b>=0)&(b<n)
        rows.append(np.flatnonzero(ok))
        cols.append((b*n+a)[ok])
        vals.append(((1-np.abs(u-a))*(1-np.abs(v-b)))[ok])
    return sparse.csr_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),
                             shape=(len(x),n*n))


def profile(residual,templates,jac,design=None):
    """Return the score, residual RMS and template attenuation for a unit ridge.

    First partial out the original unpenalised Jacobian. Solve the Schur
    complement for the extra light with the prior width absorbed into design.
    """
    u,s,_ = np.linalg.svd(jac,full_matrices=False)
    q = u[:,s>s[0]*1.e-8]
    r = residual-q@(q.T@residual)
    t = templates-q@(q.T@templates)
    original = np.sum(t*t,axis=0)
    energy = original.copy()
    if design is not None:
        b = design.T@q
        gram = (design.T@design).toarray()-b@b.T
        gram.flat[::len(gram)+1] += 1.
        rhs = design.T@np.column_stack([r,t])
        solution = cho_solve(cho_factor(gram),rhs)
        r = r-design@solution[:,0]+q@(b.T@solution[:,0])
        energy -= (rhs[:,1:]*solution[:,1:]).sum(0)
    if np.any(energy<=0) or not np.isfinite(energy).all():
        raise ValueError('degenerate template')
    rms = np.sqrt(np.mean(r*r))
    z = (t.T@r)/np.sqrt(energy)/max(1.,rms)
    if not np.isfinite(z).all():
        raise ValueError('invalid score')
    return z, rms, np.sqrt(energy/original)


class GridScan:
    def __init__(self,joint,cfg):
        self.joint = joint
        self.cfg = cfg
        self.blur = optics(joint.f)

    def measure(self,image,fit):
        f, cfg = self.joint.f,self.cfg
        i,j = (np.array(image.shape)-f.n)//2
        obs = image[i:i+f.n,j:j+f.n]
        sigma = np.sqrt(f.sky**2+np.maximum(gaussian_filter(obs,1.),0)).ravel()
        p = np.array(fit['params'])
        pred,jac,(gx,gy),_ = self.joint.model(p,obs.max(),'source')
        residual = (obs.ravel()-pred)/sigma
        np.testing.assert_allclose(np.sqrt(np.mean(residual**2)),fit['rms'],rtol=1.e-8)
        dx,dy = self.joint.scan.fields
        templates = f.project(gx[:,None]*dx+gy[:,None]*dy)/sigma[:,None]
        u,v,_ = self.joint.rays(p)
        results = {}
        for name,x,y,step in [('baseline',None,None,None),('source',u,v,cfg['step_arcsec']),
                              ('detector',f.x,f.y,cfg['detector_step_arcsec'])]:
            design = None
            if name!='baseline':
                grid = hats(x,y,cfg['grid_nodes'],step)
                design = sparse.diags(obs.max()*cfg['prior_fraction']/sigma)@(self.blur@grid)
            z,rms,retained = profile(residual,templates,jac/sigma[:,None],design)
            results[name] = dict(score=z.max(),position=self.joint.scan.grid[z.argmax()].tolist(),
                                 rms=rms,retained=retained.tolist())
        return results
