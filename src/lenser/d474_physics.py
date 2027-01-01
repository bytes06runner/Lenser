"""Independent optical and mixing checks. Used only by the trusted fixture process."""
from math import pi, sqrt, exp, hypot, log, cos, sin, fsum
from time import monotonic_ns
from types import FunctionType

import numpy as np

from lenser import d471_render as r
from lenser.d473 import require, digest, wire


def close(a,b,tol):
    require(np.shape(a)==np.shape(b) and np.isfinite(a).all() and np.isfinite(b).all()
            and np.allclose(a,b,rtol=tol,atol=tol),"physical arithmetic")
    return float(np.max(abs(np.subtract(a,b))))


def optics(obs,k,tol):
    """Sum normalized point response by independent integer detector coordinates."""
    n,m=obs["pixels"],obs["crop"]
    p=obs["scale_arcsec"]
    x,y=r._grid(obs,k)
    dist=(np.arange(n*k)//k+.5-n/2+((np.arange(n*k)%k+.5)/k-.5))*p
    coords=max(close(x,np.broadcast_to(dist,x.shape),tol),
               close(y,np.broadcast_to(dist[:,None],y.shape),tol))
    sigma=k*obs["fwhm_arcsec"]/p/sqrt(log(256))
    rad=int(6*sigma+.5)
    kernel=[exp(-.5*(j/sigma)**2) for j in range(-rad,rad+1)]
    norm=fsum(kernel)
    def bins(j):
        arr=np.zeros(n)
        for t,v in enumerate(kernel):
            u=j+t-rad
            if 0<=u<n*k:
                arr[u//k]+=v/norm
        return arr
    edge=(n-m)//2
    def check(row,col,size):
        z=np.zeros_like(x)
        z[row,col]=(k/p)**2
        start=(n-size)//2
        ref=np.outer(bins(row),bins(col))[start:start+size,start:start+size]
        require(0<ref.sum()<1,"PSF footprint")
        return close(r._detector(z,dict(obs,crop=size),k),ref,tol)
    return dict(axis=coords,outside=check((edge+7)*k+1,edge*k-1,m),corner=check(0,0,n))


def mixing(clean,obs,tol):
    common,extra,brighter,sigma=r._noise_terms(clean,obs)
    expected_bg=obs["seconds"]*obs["scale_arcsec"]**2*10**(
        (obs["zp"]-obs["sky_mag_arcsec2"])/2.5)+obs["read_e"]**2
    require(np.array_equal(common,clean.min(0)) and np.array_equal(extra,clean.max(0)-clean.min(0))
            and np.array_equal(brighter,np.stack([clean[0]>clean[1],clean[1]>clean[0]])),
            "Poisson attribution")
    close(sigma**2,expected_bg,tol)
    require(r._moments_ok(clean,obs,common,extra,brighter,sigma),"marginals or covariance")
    return common,extra,brighter,sigma


def controls(obs,tol):
    mu=np.array([[8.,2.,4.,0.],[1.,9.,4.,0.]])
    _,_,side,sigma=mixing(mu,obs,tol)
    shot=np.array([2,3,1,0])
    delta=np.array([3,7,0,0])
    z=np.array([.25,-.5,1.,-1.])
    sample=r._combine(shot,delta,z,side,sigma)
    err=close(sample,np.array([[5,3,1,0],[2,10,1,0]])+z*sigma,tol)
    require(sample.min()<0,"negative clipping")
    a,b=1.08,.041
    angle=.32
    x=np.array([.48,-.61,.7])
    y=np.array([-.39,.3,.68])
    bx,by=r._macro(x,y,dict(theta_E=a,gamma=2.,phi=0.,q=1.,shear=b,psi=angle))
    g1,g2=b*cos(2*angle),b*sin(2*angle)
    ref=np.array([(u-a*u/hypot(u,v)-g1*u-g2*v,v-a*v/hypot(u,v)-g2*u+g1*v)
                  for u,v in zip(x,y,strict=True)])
    ray=close(np.column_stack([bx,by]),ref,tol)
    scale=.13
    light=[exp(-hypot(u-.023,v+.014)/scale)/(2*pi*scale**2) for u,v in ref]
    intensity=close(r._brightness(bx-.023,by+.014,scale),light,tol)
    return dict(optics=[optics(obs,k,tol) for k in (4,8)],noise=err,ray=ray,intensity=intensity,
                count=close(r._electrons(obs,obs["zp"]-2.5),obs["seconds"]*10.,tol))


def check_fields(spec):
    from lenser import arc_scale, d471_guard as g
    from lenstronomy.LensModel.Profiles.tnfw import TNFW
    b,p=spec["baseline"],spec["physics"]
    sites,_,count=g._grids(b)
    model,cosmo=g._model(b,p)
    fields=arc_scale.fields(model,cosmo,model.cfg["scan"],sites,b["mass_fraction"])
    g._check_fields(b,p["observation"],cosmo,TNFW(),sites,fields)
    return dict(grid=digest(sites.tobytes()),fields=digest(fields.tobytes()),prefix=count)


def one(spec,index,tol):
    """Observe the exact renderer calls locally without replacing RNGs or drawing twice."""
    state={}
    elapsed={}
    def deflections(*args):
        errors=r._deflection_errors(*args)
        require(len(errors)==3 and max(errors)<=1e-4,"signed bending")
        return errors
    def convergence(*args):
        result=r._convergence(*args)
        require(all(result[-1].values()),"unresolved sampling")
        return result
    def flux(*args):
        integral=r._integral(*args)
        require(abs(integral-1)<=1e-10,"flux normalization")
        return integral
    def render(obs,k,*args):
        start=monotonic_ns()
        pair,checks=r._render(obs,k,*args)
        elapsed[str(k)]=monotonic_ns()-start
        require(all(checks.values()),"zero amplitude, grid or pixel area")
        return pair,checks
    def terms(clean,obs):
        a,b,m,s=mixing(clean,obs,tol)
        state.update(mean=clean,mask=m)
        return a,b,m,s
    def combine(common,extra,z,mask,s):
        # _moments_ok is the original function, with its original module bindings.
        require(mask is state["mask"] and "checked" not in state,"unexpected mixing")
        actual=r._combine(common,extra,z,mask,s)
        clean=state["mean"]
        expected=np.stack([common+np.where(u>v,extra,0)+z*s
                           for u,v in ((clean[0],clean[1]),(clean[1],clean[0]))])
        require(np.array_equal(actual,expected),"shared noise or increment")
        state["checked"]=True
        return actual
    fn=FunctionType(r.fixture.__code__,dict(vars(r),_render=render,_noise_terms=terms,_combine=combine,
                    _integral=flux,_convergence=convergence,_deflection_errors=deflections))
    pair,audit=fn(spec,index)
    require(state["checked"] and set(elapsed)=={"4","8"},"unverified draw")
    obs=spec["physics"]["observation"]
    close(audit["unlensed_electrons"],obs["seconds"]*10**((obs["zp"]-audit["source"]["ab"])/2.5),tol)
    n=obs["crop"]
    return [wire(a,(n,n)) for a in pair],audit,elapsed
