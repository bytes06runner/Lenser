"""Nested location grid and fixed-strength penalised fit improvement."""
import numpy as np
from scipy import sparse
from scipy.ndimage import gaussian_filter1d

from lenser.local_sensitivity import filters
from lenser.source_grid import hats, negative_gradient


def nested_grid(scan, factor):
    """Old coordinates first. Refine the angular and radial intervals only."""
    radii = np.asarray(scan['radii'])
    angles = scan['angles']
    if factor<2 or not isinstance(factor,int) or np.any(np.diff(radii)<=0) or min(radii)<=0:
        raise ValueError('invalid refinement')
    rr = np.interp(np.arange((len(radii)-1)*factor+1)/factor,np.arange(len(radii)),radii)
    idx = np.indices((len(rr),angles*factor)).reshape(2,-1)
    old = (idx%factor==0).all(0)
    i,j = idx[:,np.argsort(~old,kind='stable')]
    phi = (j/factor)*2*np.pi/angles
    return rr[i,None]*np.column_stack([np.cos(phi),np.sin(phi)])


def score_pair(residual, templates, lens, source):
    """Evaluate the existing surrogate and the improvement in the ridge objective."""
    _,clean,amp,p = filters(templates,lens,source,include_projection=True)
    scale = max(1.,np.mean(residual**2))
    old = amp*(residual@clean-amp/2)/scale
    energy = (templates*p).sum(0)
    new = (residual@p-energy/2)/scale
    multiplier = energy/(p*p).sum(0)
    np.testing.assert_allclose(new*multiplier,old,atol=1.e-8,rtol=1.e-9)
    return old,new,multiplier


class NestedSearch:
    def __init__(self,model,cosmo,config):
        import torch
        from lenser.halo_scan import halo,TNFW
        self.device = config['device']
        if self.device not in ('mps','cuda'):
            raise ValueError('use a GPU for the dense optical projection')
        sc,f = model.cfg['scan'],model.f
        self.grid = nested_grid(sc,config['subdivide'])
        self.base = len(model.fields)
        np.testing.assert_allclose(self.grid[:self.base],model.joint.scan.grid,atol=1.e-12)
        hp = halo(cosmo,sc['mass'],sc['concentration'],sc['truncation'])
        profile = TNFW()
        fields = np.array([profile.derivatives(f.x,f.y,center_x=x,center_y=y,**hp)
                           for x,y in self.grid])
        np.testing.assert_allclose(fields[:self.base],model.fields,atol=1.e-12)
        self.fields = self.tensor(fields)
        kernel = gaussian_filter1d(np.eye(f.n),f.sigma,axis=0,mode='constant',truncate=3.)
        self.blur = self.tensor(np.repeat(kernel/f.sampling,f.sampling,axis=1))

    def tensor(self,values):
        import torch
        return torch.as_tensor(values,device=self.device,dtype=torch.float32)

    def templates(self,gx,gy,w):
        """First-order surface brightness response and separable optical integration."""
        k = self.blur.shape[1]
        field = self.fields[:,0]*self.tensor(gx)+self.fields[:,1]*self.tensor(gy)
        values = (self.blur@field.reshape(-1,k,k))@self.blur.T
        return values.flatten(1).T.cpu().numpy().astype(float)*w[:,None]

    def __call__(self,model,image):
        fit = model.joint.measure(image)
        state = fit['source_fit']
        obs,w,x,initial,continued = model.fit_null(image,state['params'])
        f,cfg = model.f,model.cfg
        u,v,scale,log = model.rays(x,np.zeros_like(model.fields[0]))
        light = hats(u,v,model.n,model.step)@x[13:]
        residual = (obs-model.blur@light)*w
        gx,gy = negative_gradient(u,v,model.n,model.step,x[13:])
        radial = (gx*f.x+gy*f.y)*scale
        j = gx[:,None]*model.dx+gy[:,None]*model.dy
        j[:,2] = radial*(1+x[11])
        blur = sparse.diags(w)@model.blur
        lens = blur@np.column_stack([j,-x[2]*radial*log])
        source = (blur@hats(u,v,cfg['grid_nodes'],cfg['step_arcsec']))*cfg['prior_fraction']
        t = self.templates(gx,gy,w)
        # Reuse double-precision original templates for every shared point.
        coarse = blur@(gx[:,None]*model.fields[:,0].T+gy[:,None]*model.fields[:,1].T)
        rel = np.linalg.norm(t[:,:self.base]-coarse)/np.linalg.norm(coarse)
        if not rel < 1.e-5:
            raise ValueError('GPU optical disagreement')
        t[:,:self.base] = coarse
        old,new,factor = score_pair(residual,t,lens,source)
        statuses = fit['start_status']+state['status']
        return dict(image_fit=initial['vector_sha256'],statuses=statuses,
                    failed=bool(min(statuses)<=0 or initial['status'] or continued['status']),
                    initial=initial,continued=continued,device=self.device,optical_rel=rel,
                    old=old.tolist(),corrected=new.tolist(),factor=factor.tolist())
