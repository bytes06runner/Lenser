"""Joint halo-free source and lens fits for a blind, first-order position search."""
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.optimize import least_squares

from lenser.halo_scan import response


class JointLight:
    """Fit compact light and a radial slope correction alongside AngularFit.

    Lens coordinates and knot scale lengths are in arcsec. Each triple is
    (amplitude relative to observed peak, x, y). Source centres are offsets
    from the host centre. Detector controls stay fixed under ray deflection.
    """

    def __init__(self, scan, cfg):
        self.scan = scan
        self.f = scan.fit
        self.cfg = cfg
        self.r = np.hypot(self.f.x, self.f.y)
        self.width = cfg['scale_arcsec']
        self.lo = np.array([-5.,1.,-8.,1.,-.7,-.7,.5,-.25,-.25,-.3,-.3]+[-.04]*4+[-.35])
        self.hi = np.array([20.,20.,8.,20.,.7,.7,1.8,.25,.25,.3,.3]+[.04]*4+[.35])

    def rays(self, p):
        f = self.f
        theta, slope = p[6], p[15]
        # Replace the spherical isothermal deflection only. Keep angular modes.
        scale = np.exp(-slope*np.log(self.r/theta))
        change = theta*(scale-1.)/self.r
        return (f.x-f.dx@p[4:15]-f.x*change, f.y-f.dy@p[4:15]-f.y*change, scale)

    def model(self, p, peak, plane, extra=None):
        """Return pixel counts, their Jacobian, and negative source gradients.

        extra is a fixed test deflection, used for numerical derivative checks.
        """
        if plane not in ('source','detector') or (len(p)-16)%3:
            raise ValueError('invalid joint model')
        f = self.f
        u,v,scale = self.rays(p)
        if extra is not None:
            u, v = u-extra[0], v-extra[1]
        log_amp,a,b,c = p[:4]
        h,k = a*u+b*v, c*v
        rho = np.sqrt(h*h+k*k+1.e-12)
        base = np.exp(log_amp-rho)
        w = base/rho
        smooth = (w*a*h, w*(b*h+c*k))
        gx,gy = (x.copy() for x in smooth)
        jac = np.empty((len(u), len(p)))
        jac[:, :4] = np.column_stack((base,-w*h*u,-w*h*v,-w*k*v))
        x,y = (u,v) if plane == 'source' else (f.x,f.y)
        for j in range(16,len(p),3):
            amp,cx,cy = p[j:j+3]
            rx, ry = x-cx, y-cy
            dist = np.sqrt(rx*rx+ry*ry+1.e-12)
            basis = peak*np.exp(-dist/self.width)
            contribution = amp*basis
            d = contribution/(self.width*dist)
            jac[:,j], jac[:,j+1], jac[:,j+2] = basis,d*rx,d*ry
            if plane == 'source':
                gx += jac[:,j+1]
                gy += jac[:,j+2]
        jac[:,4:15] = gx[:,None]*f.dx + gy[:,None]*f.dy
        radial = (gx*f.x+gy*f.y)*scale/self.r
        jac[:,6] = radial*(1+p[15])
        jac[:,15] = -p[6]*radial*np.log(self.r/p[6])
        # Projection is linear. Apply once after integrating over subpixels.
        rendered = f.project(jac)
        predicted = rendered[:,0].copy()
        if len(p)>16:
            predicted += rendered[:,16::3]@p[16::3]
        return predicted, rendered, (gx,gy), smooth

    def solve(self, start, obs, sigma, plane, *, initial=False):
        f = self.f
        peak = obs.max()
        def fit(p0):
            cache = {}
            def fun(p):
                pred,jac,_,_ = self.model(p,peak,plane)
                cache['x'] = p.copy()
                cache['jac'] = jac/sigma[:,None]
                return (pred-obs.ravel())/sigma
            def jacobian(p):
                if 'x' not in cache or not np.array_equal(cache['x'],p):
                    fun(p)
                return cache['jac']
            count = (len(p0)-16)//3
            limit = self.cfg['position_bound']
            bounds = (np.r_[self.lo,np.tile([0.,-limit,-limit],count)],
                      np.r_[self.hi,np.tile([self.cfg['amplitude_bound'],limit,limit],count)])
            return least_squares(fun,p0,jac=jacobian,bounds=bounds,x_scale='jac',
                                 ftol=self.cfg['ftol'],max_nfev=self.cfg['max_nfev'])
        if initial:
            return fit(start)
        current = start
        statuses = []
        for _ in range(self.cfg['components']):
            smooth = gaussian_filter(-current.fun.reshape(obs.shape), 1.)
            i = smooth.argmax()
            if smooth.flat[i] < self.cfg['min_peak']:
                break
            x,y = self.rays(current.x)[:2] if plane=='source' else (f.x,f.y)
            def centre(t):
                return t.reshape(f.n,f.sampling,f.n,f.sampling).mean((1,3)).flat[i]
            p0 = np.r_[current.x,.25,centre(x),centre(y)]
            candidate = fit(p0)
            statuses.append(int(candidate.status))
            if candidate.cost >= current.cost:
                break
            current = candidate
        return current, statuses

    def measure(self, image):
        f = self.f
        rigid, flex, obs, sigma = f.solve_image(image)
        # Optimise the slope jointly before choosing any additional light.
        start = self.solve(np.r_[flex.x,0.],obs,sigma,"source",initial=True)
        out = dict(start_status=[rigid.status,flex.status,start.status])
        for plane in ('source','detector'):
            fit, status = self.solve(start, obs, sigma, plane)
            _,_,full,host = self.model(fit.x,obs.max(),plane)
            residual = -fit.fun
            rms = np.sqrt(np.mean(residual**2))
            out[plane+'_fit'] = dict(status=status, boundary=bool(fit.active_mask.any()),
                                    rms=rms, params=fit.x.tolist())
            def best(gradient):
                gx,gy = gradient
                dx,dy = self.scan.fields
                template = f.project(gx[:,None]*dx+gy[:,None]*dy)/sigma[:,None]
                z = response(residual,fit.jac,template)/max(1., rms)
                if not np.isfinite(z).all():
                    raise ValueError('invalid scan')
                return dict(score=z.max(), position=self.scan.grid[z.argmax()].tolist())
            out[plane] = best(full)
            if plane=='source':
                out['host'] = best(host) if len(fit.x)>16 else out[plane]
        return out
