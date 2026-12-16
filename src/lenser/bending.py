"""Single-image response to centred mass perturbations after projecting out lens nuisances."""
import numpy as np
from scipy.ndimage import gaussian_filter


def line(x, y, half_length, angle, softening):
    """Mean of (position - mass) / (distance^2 + softening^2) along a uniform segment."""
    if half_length <= 0 or softening <= 0:
        raise ValueError('positive length and softening required')
    c, s = np.cos(angle), np.sin(angle)
    u, v = x*c+y*s, y*c-x*s
    b = np.hypot(v, softening)
    lo, hi = u-half_length, u+half_length
    parallel = (np.log(hi**2+b**2)-np.log(lo**2+b**2))/(4*half_length)
    normal = v*(np.arctan(hi/b)-np.arctan(lo/b))/(2*half_length*b)
    return c*parallel-s*normal, s*parallel+c*normal


def project_scores(residual, jac, columns):
    """Cosine in the weighted complement, not a significance after searching over lines."""
    u, sv, _ = np.linalg.svd(jac, full_matrices=False)
    q = u[:, sv > sv[0]*1.e-8]
    z = columns - q@(q.T@columns)
    y = residual - q@(q.T@residual)
    denom = np.linalg.norm(z, axis=0)*np.linalg.norm(y)
    return np.divide(y@z, denom, out=np.zeros(z.shape[1]), where=denom > 1.e-9)


class Bending:
    def __init__(self, fit, plan):
        self.fit = fit
        x, y, e = fit.x, fit.y, plan['softening']
        self.angles = plan['angles']
        r2 = x*x+y*y+e*e
        # A concentration-like radial contrast, a central softened point, then lines.
        slope = -.5*np.log(r2)/np.sqrt(r2)
        modes = [(x*slope, y*slope), (x/r2, y/r2)]
        modes.extend(line(x, y, length, a*np.pi/self.angles, e)
                     for length in plan['lengths'] for a in range(self.angles))
        self.fields = np.array(modes).transpose(1, 2, 0)

    def derivatives(self, params):
        fit = self.fit
        u = fit.x-fit.dx@params[4:]
        v = fit.y-fit.dy@params[4:]
        log_peak, a, b, c = params[:4]
        h, k = a*u+b*v, c*v
        rho = np.sqrt(h*h+k*k+1.e-12)
        factor = np.exp(log_peak-rho)/rho
        gx, gy = (factor*a*h)[:, None], (factor*(b*h+c*k))[:, None]
        dx, dy = self.fields
        # Rotate deflection vectors, keeping their magnitudes and positions fixed.
        return fit.project(np.concatenate([gx*dx+gy*dy, -gx*dy+gy*dx], axis=1))

    def measure(self, image, inherited):
        fit = self.fit
        rigid, flex, obs, sigma = fit.solve_image(image)
        diff = -flex.fun.reshape(obs.shape)
        gain = 2*(rigid.cost-flex.cost)/obs.size
        base = [np.log1p(max(gain, 0.)), np.log1p(2*flex.cost/obs.size),
                np.log1p(np.abs(gaussian_filter(diff, 1.)).max())]
        base.extend(fit.source_features(flex.x, diff, sigma, inherited['peak_count'],
                                        inherited['scales_arcsec']))
        columns = self.derivatives(flex.x)/sigma[:, None]
        scores = project_scores(-flex.fun, flex.jac, columns)
        def compress(z):
            rows = z[2:].reshape(-1, self.angles)
            return np.r_[z[:2], rows.max(1), rows.mean(1), rows.std(1)]
        return np.r_[base, compress(scores[:len(scores)//2]), compress(scores[len(scores)//2:])], dict(
            rigid=rigid.status, flexible=flex.status, boundaries=int(np.count_nonzero(flex.active_mask)))
