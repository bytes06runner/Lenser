"""Nonnegative source reconstruction and paired nonlinear deflection tests."""
import hashlib
import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter
from scipy.optimize import minimize

from lenser.halo_scan import response
from lenser.source_grid import optics, negative_gradient


@njit(cache=True)
def _sample(u, v, n, step, light, adjoint, reverse):
    """Apply zero-extended bilinear interpolation or its exact transpose."""
    out = np.zeros(n*n if reverse else len(u))
    for k in range(len(u)):
        x, y = u[k]/step+n//2, v[k]/step+n//2
        i, j = int(np.floor(x)), int(np.floor(y))
        for a in (i, i+1):
            for b in (j, j+1):
                if 0 <= a < n and 0 <= b < n:
                    w = (1.-abs(x-a))*(1.-abs(y-b))
                    if reverse:
                        out[b*n+a] += w*adjoint[k]
                    else:
                        out[k] += w*light[b*n+a]
    return out


@njit(cache=True)
def _grad(u, v, n, step, light, adjoint):
    # Differentiate the interpolation weights with respect to deflection.
    gx, gy = np.zeros_like(u), np.zeros_like(v)
    for k in range(len(u)):
        x, y = u[k]/step+n//2, v[k]/step+n//2
        i, j = int(np.floor(x)), int(np.floor(y))
        for a in (i, i+1):
            for b in (j, j+1):
                if 0 <= a < n and 0 <= b < n:
                    c = light[b*n+a]*adjoint[k]/step
                    gx[k] += c*(1 if a == i else -1)*(1.-abs(y-b))
                    gy[k] += c*(1 if b == j else -1)*(1.-abs(x-a))
    return gx, gy


def smoothness(light, n, width):
    """Half the squared neighbouring differences, plus its gradient."""
    z = light.reshape(n, n)
    a, b = np.diff(z, axis=0), np.diff(z, axis=1)
    g = np.zeros_like(z)
    g[1:] += a
    g[:-1] -= a
    g[:, 1:] += b
    g[:, :-1] -= b
    return .5*((a*a).sum()+(b*b).sum())/width**2, g.ravel()/width**2


class PositiveRefit:
    """Blind low-mass scan. Flux is relative to peak observed counts.

    The model vector holds the original lens terms, its slope correction,
    a nonnegative multiplier of the trial deflection and source node values.
    No input supplies an injection location, negative companion or true mass.
    """
    def __init__(self, joint, cfg):
        self.joint, self.cfg = joint, cfg
        self.f = joint.f
        self.n, self.step = cfg['nodes'], cfg['spacing']
        self.blur = optics(self.f)
        self.log_r = np.log(joint.r)
        self.dx, self.dy = np.ascontiguousarray(self.f.dx), np.ascontiguousarray(self.f.dy)
        self.fields = np.ascontiguousarray(joint.scan.fields.transpose(2, 0, 1))
        if self.step <= 0 or self.n < 3 or self.n % 2 != 1 or cfg['smooth_width'] <= 0:
            raise ValueError('bad grid')
        self.lo = np.r_[joint.lo[4:], 0., np.zeros(self.n**2)]
        self.hi = np.r_[joint.hi[4:], cfg['max_strength'], np.full(self.n**2, np.inf)]
        # Optimiser units only. Same transformation under both hypotheses.
        self.scale = np.r_[[.004]*5, [.008]*6, .012, .4, np.full(self.n**2, .09)]

    def start(self, p, peak):
        t = (np.arange(self.n)-self.n//2)*self.step
        x, y = np.meshgrid(t, t)
        light = np.exp(p[0]-np.hypot(p[1]*x+p[2]*y, p[3]*y))/peak
        for amp, a, b in p[16:].reshape(-1, 3):
            light += amp*np.exp(-np.hypot(x-a, y-b)/self.joint.width)
        return np.r_[p[4:16], 0., light.ravel()]

    def rays(self, x, field):
        theta, slope = x[2], x[11]
        log = self.log_r-np.log(theta)
        scale = np.exp(-slope*log)/self.joint.r
        change = theta*(scale-1./self.joint.r)
        u = self.f.x*(1.-change)-self.dx@x[:11]-x[12]*field[0]
        v = self.f.y*(1.-change)-self.dy@x[:11]-x[12]*field[1]
        return u, v, scale, log

    def loss(self, x, field, obs, weight):
        u, v, scale, log = self.rays(x, field)
        z = x[13:]
        light = _sample(u, v, self.n, self.step, z, z, False)
        residual = (self.blur@light-obs)*weight
        adjoint = self.blur.T@(residual*weight)
        penalty, g = smoothness(z, self.n, self.cfg['smooth_width'])
        g += _sample(u, v, self.n, self.step, z, adjoint, True)
        gx, gy = _grad(u, v, self.n, self.step, z, adjoint)
        lens = gx@self.dx+gy@self.dy
        radial = (gx*self.f.x+gy*self.f.y)*scale
        lens[2] = (1+x[11])*radial.sum()
        slope = -x[2]*(radial@log)
        amplitude = gx@field[0]+gy@field[1]
        return .5*(residual@residual)+penalty, np.r_[lens, slope, amplitude, g]

    def solve(self, x0, index, obs, weight, limit):
        hi = self.hi.copy()
        if index is None:
            hi[12] = 0.
        # A bound fixed at zero alone still passes a template-dependent
        # gradient to L-BFGS-B. Remove the field from every null solve.
        field = np.zeros_like(self.fields[0]) if index is None else self.fields[index]
        def fun(y):
            value, g = self.loss(y*self.scale, field, obs, weight)
            return value, g*self.scale
        result = minimize(fun, x0/self.scale, method='L-BFGS-B', jac=True,
                          bounds=list(zip(self.lo/self.scale, hi/self.scale)),
                          options=dict(ftol=self.cfg['tol'], maxiter=limit, maxcor=12))
        x = result.x*self.scale
        if not np.isfinite(result.fun) or not np.isfinite(x).all():
            raise ValueError('nonfinite refit')
        at_bound = (x <= self.lo+1.e-9) | (x >= hi-1.e-9)
        projected = result.x - np.clip(result.x-result.jac, self.lo/self.scale, hi/self.scale)
        return x, dict(vector_sha256=hashlib.sha256(x.tobytes()).hexdigest(),
                       projected_inf=float(np.max(np.abs(projected))), cost=float(result.fun), status=int(result.status), steps=int(result.nit),
                       lens_bound=bool(at_bound[:12].any()), active_nodes=int(at_bound[13:].sum()),
                       strength=float(x[12]), upper=bool(x[12] >= self.hi[12]-1.e-9))

    def rank(self, x, obs, weight):
        """Screen the full grid at the fitted source, projecting out lens derivatives."""
        u, v, scale, log = self.rays(x, np.zeros_like(self.fields[0]))
        z = x[13:]
        light = _sample(u, v, self.n, self.step, z, z, False)
        residual = (obs-self.blur@light)*weight
        gx, gy = negative_gradient(u, v, self.n, self.step, z)
        j = gx[:, None]*self.dx+gy[:, None]*self.dy
        radial = (gx*self.f.x+gy*self.f.y)*scale
        j[:, 2] = radial*(1+x[11])
        lens = np.column_stack((j, -x[2]*radial*log))
        templates = gx[:, None]*self.fields[:, 0].T+gy[:, None]*self.fields[:, 1].T
        z = response(residual, (self.blur@lens)*weight[:, None],
                     (self.blur@templates)*weight[:, None])
        return z, np.sqrt(np.mean(residual**2))

    def fit_null(self, image, params):
        """Solve both template-independent fits once for this image."""
        f, cfg = self.f, self.cfg
        i, j = (np.asarray(image.shape)-f.n)//2
        data = image[i:i+f.n, j:j+f.n]
        peak = data.max()
        sigma = np.sqrt(f.sky**2+np.maximum(gaussian_filter(data, 1.), 0)).ravel()
        obs, weight = data.ravel()/peak, peak/sigma
        x, initial = self.solve(self.start(np.asarray(params), peak), None, obs, weight, cfg['initial_steps'])
        _, null = self.solve(x, None, obs, weight, cfg['refine_steps'])
        for array in (obs, weight, x):
            array.setflags(write=False)
        return obs, weight, x, initial, null

    def measure(self, image, params):
        return self.search(self.fit_null(image, params))

    def search(self, shared):
        """Use the identical fitted source and lens, including all active bounds."""
        obs, weight, x, initial, null = shared
        cfg = self.cfg
        if x[12] != 0 or len(x) != len(self.scale):
            raise ValueError('invalid no-halo state')
        if hashlib.sha256(x.tobytes()).hexdigest() != initial['vector_sha256']:
            raise ValueError('changed no-halo state')
        rank, rms = self.rank(x, obs, weight)
        order = np.argsort(-rank, kind='stable')[:cfg['shortlist']]
        trials, solutions = [], []
        for index in order:
            fit, row = self.solve(x, index, obs, weight, cfg['refine_steps'])
            row['index'] = int(index)
            trials.append(row)
            solutions.append(fit)
        best = min(trials, key=lambda row: row['cost'])
        # If the best trial only escaped a bad local fit, give the
        # no-halo model access to the same lens and brightness solution.
        restart = solutions[trials.index(best)].copy()
        restart[12] = 0.
        _, retry = self.solve(restart, None, obs, weight, cfg['refine_steps'])
        base = min(initial['cost'], null['cost'], retry['cost'])
        improvement = max(0., base-best['cost'])
        score = np.sqrt(2*improvement)/max(1., rms) if best['strength']>0 else 0.
        def result(z, idx):
            return dict(score=float(z), position=self.joint.scan.grid[idx].tolist())
        return dict(screen=result(rank[order[0]]/max(1., rms), order[0]),
                    refit=result(score, best['index']), rms=rms, initial=initial, null=null, retry=retry,
                    trials=trials, ranking=rank.tolist())
