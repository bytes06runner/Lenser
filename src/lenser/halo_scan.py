"""Blind first-order scan for extended perturbations on a fixed detector grid."""
import numpy as np
from lenstronomy.LensModel.Profiles.tnfw import TNFW
from scipy.ndimage import gaussian_filter, maximum_filter


def halo(cosmo, mass, concentration, truncation):
    rs, alpha = cosmo.nfw_physical2angle(mass, concentration)
    return dict(Rs=rs, alpha_Rs=alpha, r_trunc=truncation*rs)


def response(residual, nuisance, templates):
    """One-sided linear response after removing a local nuisance basis.

    No conversion to sigma. Calibrate the maximum on whole negative images.
    """
    u, s, _ = np.linalg.svd(nuisance, full_matrices=False)
    q = u[:, s > s[0]*1.e-8]
    signal = templates - q@(q.T@templates)
    r = residual - q@(q.T@residual)
    norms = np.linalg.norm(signal, axis=0)
    if np.any(norms < 1.e-8):
        raise ValueError('degenerate scan direction')
    return (r@signal)/norms


class HaloScan:
    def __init__(self, fit, cosmo, cfg):
        self.fit = fit
        cfg = cfg['scan']
        self.scales = cfg['knot_scales']
        self.peaks = cfg['peaks']
        args = halo(cosmo, cfg['mass'], cfg['concentration'], cfg['truncation'])
        profile = TNFW()
        phi = np.arange(cfg['angles'])*2*np.pi/cfg['angles']
        self.grid = np.array([(r*np.cos(t), r*np.sin(t)) for r in cfg['radii'] for t in phi])
        self.fields = np.array([profile.derivatives(fit.x, fit.y, center_x=x, center_y=y, **args)
                                for x, y in self.grid]).transpose(1, 2, 0)

    def measure(self, image):
        f = self.fit
        rigid, flex, obs, sigma = f.solve_image(image)
        p = flex.x
        u, v = f.x-f.dx@p[4:], f.y-f.dy@p[4:]
        log_peak, a, b, c = p[:4]
        h, k = a*u+b*v, c*v
        rho = np.sqrt(h*h+k*k+1.e-12)
        factor = np.exp(log_peak-rho)/rho
        dx, dy = self.fields
        flux = (factor*a*h)[:, None]*dx + (factor*(b*h+c*k))[:, None]*dy
        templates = f.project(flux)/sigma[:, None]
        residual = -flex.fun
        smooth = gaussian_filter(residual.reshape(obs.shape), 1.)
        peaks = np.flatnonzero((smooth == maximum_filter(smooth, 5)) & (smooth > 0))
        peaks = peaks[np.argsort(-smooth.ravel()[peaks], kind='stable')[:self.peaks]]
        nuisance = flex.jac
        if len(peaks):
            def centres(z):
                return z.reshape(f.n, f.sampling, f.n, f.sampling).mean((1, 3)).ravel()[peaks]
            distance = np.hypot(u[:, None]-centres(u), v[:, None]-centres(v))
            basis = f.project(np.concatenate([np.exp(-distance/r) for r in self.scales], axis=1))
            columns = basis/sigma[:, None]
            # Unit columns avoid dependence on the fitted brightness units.
            nuisance = np.column_stack([nuisance, columns/np.linalg.norm(columns, axis=0)])
        row = dict(capped=min(rigid.status, flex.status) <= 0, boundary=bool(flex.active_mask.any()))
        for name, jac in [('standard', flex.jac), ('knots', nuisance)]:
            z = response(residual, jac, templates)
            if not np.isfinite(z).all():
                raise ValueError('nonfinite response')
            row[name] = dict(score=z.max(), position=self.grid[z.argmax()].tolist())
        return row
