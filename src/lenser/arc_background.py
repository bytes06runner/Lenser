"""Predict residual spatial structure using only simulated negative galaxies."""
from dataclasses import dataclass
import numpy as np
from sklearn.preprocessing import PolynomialFeatures

from lenser.arc_null import scores


def distant_weights(grid,radius):
    """Zero influence within the localization tolerance, including boundary ties."""
    if (grid.ndim!=2 or grid.shape[1]!=2 or not np.isfinite(grid).all()
            or len(np.unique(grid,axis=0))!=len(grid) or not 0<radius<np.inf):
        raise ValueError('invalid spatial grid')
    d = np.linalg.norm(grid[:,None]-grid[None,:],axis=-1)
    tol = 64*np.finfo(d.dtype).eps*max(d.max(),radius)
    w = np.divide(1.,d*d,out=np.zeros_like(d),where=d>radius+tol)
    if np.any(w.sum(1)==0):
        raise ValueError('no distant templates')
    return w/w.sum(1,keepdims=True)


def features(fit,grid,weights,context=True):
    """Rows are templates. The local response is a target, never a predictor."""
    t = fit['terms']
    r = fit['rms']
    y = scores(t,r)['guarded']
    if y.shape!=(len(grid),):
        raise ValueError('map dimension')
    h,v,u,b = (np.asarray(t[k]) for k in ('energy','variance','robust','bias'))
    avg = weights@y
    spread = np.sqrt((weights*(y[None,:]-avg[:,None])**2).sum(1))
    x = np.column_stack([np.linalg.norm(grid,axis=1),np.log(h),np.log(v/h),np.log(u/v),
                         b/np.sqrt(u),np.full_like(avg,np.log(r)),avg,spread])
    if not context:
        x = x[:,:-2]
    return PolynomialFeatures(2,include_bias=False).fit_transform(x),y


@dataclass(frozen=True)
class Background:
    intercept: float
    coef: np.ndarray

    def predict(self,x):
        return self.intercept+x@self.coef


def ridge(x,y,penalties):
    """Use average squared error plus lambda times squared standardized slopes."""
    x = x.reshape(-1,x.shape[-1])
    y = y.ravel()
    mean = x.mean(0)
    scale = x.std(0)
    # Exactly constant columns carry no information on this training fold.
    constant = np.ptp(x,axis=0)==0
    z = (x-mean)/np.where(constant,1.,scale)
    z[:,constant] = 0.
    gram = z.T@z/len(z)
    rhs = z.T@(y-y.mean())/len(z)
    models = []
    for penalty in penalties:
        if not 0<penalty<np.inf:
            raise ValueError('invalid penalty')
        beta = np.linalg.solve(gram+penalty*np.eye(len(rhs)),rhs)
        coef = beta/np.where(constant,1.,scale)
        models.append(Background(float(y.mean()-mean@coef),coef))
    return models


def train(x,y,penalties):
    """Never split individual templates from a galaxy across folds."""
    if (x.ndim!=3 or x.shape[:2]!=y.shape or len(x)<3 or not np.isfinite(x).all()
            or not np.isfinite(y).all() or not len(penalties)):
        raise ValueError('invalid grouped training data')
    losses = []
    for i in range(len(x)):
        keep = np.arange(len(x))!=i
        models = ridge(x[keep],y[keep],penalties)
        losses.append([np.mean((m.predict(x[i])-y[i])**2) for m in models])
    losses = np.mean(losses,axis=0)
    best = int(np.argmin(losses))
    return ridge(x,y,[penalties[best]])[0],best,losses
