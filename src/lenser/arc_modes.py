"""Local changes to the main lens in a conditional, image-only search."""
import numpy as np
from lenstronomy.LensModel.Profiles.multipole import Multipole
from lenser.arc_isolate import fitted_rays
from lenser.source_grid import negative_gradient
from lenser.arc_transfer import suppress


def angular_columns(f,blur,x,z,n,step,w,modes):
    """New angular directions at the fitted rays. Both orientations per order."""
    if (not modes or len(set(modes))!=len(modes)
            or any(type(m) is not int or m<=4 for m in modes)):
        raise ValueError('expected distinct additional orders above four')
    u,v = fitted_rays(f,x)
    gx,gy = negative_gradient(u,v,n,step,z)
    model = Multipole()
    columns = []
    for m in modes:
        for phi in (0.,np.pi/(2*m)):
            a,b = model.derivatives(f.x,f.y,m,1.,phi)
            columns.append(w*(blur@(gx*a+gy*b)))
    return np.column_stack(columns)


def rank_maps(residual,templates,standard,extra):
    """Project both data and templates and independently check by nested QR."""
    results = {}
    energy = []
    for label,j in [('original',standard),('expanded',np.column_stack([standard,extra]))]:
        scores,rank = suppress(residual,templates,j)
        if rank!=j.shape[1] or not np.isfinite(scores).all():
            raise ValueError('incomplete angular span')
        b,_ = np.linalg.qr(j,mode='reduced')
        z = residual-b@(b.T@residual)
        t = templates-b@(b.T@templates)
        np.testing.assert_allclose(scores,.5*(z@z-np.sum((z[:,None]-t)**2,axis=0)),atol=1.e-7)
        energy.append(np.sum(t*t,axis=0))
        results[label] = scores.tolist()
    if not (np.all(energy[0]>0.) and np.all(energy[1]<=energy[0]+1.e-8)):
        raise ValueError('projection changed energy inconsistently')
    results['fraction'] = (energy[1]/energy[0]).tolist()
    return results
