"""One-image diagnostics. Neither the simulator nor a reference lens is an input."""
import numpy as np
from lenstronomy.LensModel.Profiles.multipole import Multipole
from scipy.ndimage import gaussian_filter
from scipy.optimize import least_squares, minimize_scalar
from scipy.special import log_softmax, softmax, logsumexp
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


class AngularFit:
    """Centred isothermal monopole, shear, quadrupole, optional third and fourth modes.

    A free exponential ellipse represents the source. Deflections are linear in
    the lens coefficients, including sine and cosine terms of each mode.
    These approximate nuisance fits are not a test of the presence of a halo.
    """
    def __init__(self, pixel_scale, fwhm, background_counts, half_width, max_nfev, *, sampling=2):
        if not isinstance(sampling, int) or sampling < 2 or sampling % 2:
            raise ValueError('need even subpixel sampling')
        self.sampling = sampling
        self.n = 2*half_width
        self.sigma = fwhm / (np.sqrt(8*np.log(2))*pixel_scale)
        self.sky = background_counts
        self.limit = max_nfev
        t = (np.arange(sampling*self.n) - sampling*self.n/2 + .5)*pixel_scale/sampling
        x, y = (v.ravel() for v in np.meshgrid(t, t))
        self.x, self.y = x, y
        r = np.hypot(x, y)
        # First two columns translate the source in the source plane.
        terms = [(np.ones_like(x), 0*x), (0*x, np.ones_like(y)), (x/r, y/r), (x, -y), (y, x)]
        for m in (2, 3, 4):
            for phase in (0., np.pi/(2*m)):
                terms.append(Multipole().derivatives(x, y, m, 1., phase))
        self.dx, self.dy = np.array(terms).transpose(1, 2, 0)
        self.radius = r.reshape(self.n, self.sampling, self.n, self.sampling).mean((1, 3))

    def project(self, values):
        channels = values.reshape(self.n, self.sampling, self.n, self.sampling, -1).mean((1, 3))
        return gaussian_filter(channels, (self.sigma, self.sigma, 0.), mode='constant',
                               truncate=3.).reshape(self.n**2, -1)

    def forward(self, params):
        # log peak and Cholesky-like source shape followed by deflection coefficients
        log_peak, a, b, c = params[:4]
        dx, dy = self.dx[:, :len(params)-4], self.dy[:, :len(params)-4]
        u = self.x - dx @ params[4:]
        v = self.y - dy @ params[4:]
        h, k = a*u + b*v, c*v
        rho = np.sqrt(h*h + k*k + 1.e-12)
        pred = np.exp(log_peak - rho)
        scale = pred/rho
        jac = np.empty((len(u), len(params)))
        jac[:, :4] = np.column_stack([pred, -scale*h*u, -scale*h*v, -scale*k*v])
        jac[:, 4:] = (scale*a*h)[:, None]*dx + (scale*(b*h+c*k))[:, None]*dy
        # d brightness / d log peak equals brightness itself.
        rendered = self.project(jac)
        return rendered[:, 0], rendered

    def solve_image(self, image, mask=None, *, normalize_mask=False):
        """Fit on selected native pixels. Remove all others before even initialising."""
        if image.ndim != 2 or min(image.shape) < self.n or not np.isfinite(image).all():
            raise ValueError('bad native image')
        i, j = (np.asarray(image.shape)-self.n)//2
        obs = image[i:i+self.n, j:j+self.n]
        if mask is None:
            mask = np.ones(obs.shape, dtype=bool)
        if mask.dtype != bool or mask.shape != obs.shape or not mask.any():
            raise ValueError('invalid fitting mask')
        obs = np.where(mask, obs, 0.)
        keep = mask.ravel()
        # Fixed plug-in weights and identical crop for both fits.
        mean = gaussian_filter(obs, 1.)
        if normalize_mask:
            support = gaussian_filter(mask.astype(float), 1.)
            mean = np.divide(mean, support, out=np.zeros_like(mean), where=support>0)
        sig = np.sqrt(self.sky**2 + np.maximum(mean, 0)).ravel()
        light = np.maximum(obs-4*self.sky, 0)
        if light.sum() == 0:
            raise ValueError('no bright pixels for initialisation')
        radius = np.clip(np.average(self.radius, weights=light), .6, 1.6)
        x0 = np.array([np.log(obs.max()), 6., 0., 6., 0., 0., radius, 0., 0., 0., 0.])
        lo = [-5., 1., -8., 1., -.7, -.7, .5, -.25, -.25, -.3, -.3] + [-.04]*4
        hi = [20., 20., 8., 20., .7, .7, 1.8, .25, .25, .3, .3] + [.04]*4

        def solve(start):
            cache = {}
            def fun(p):
                pred, jac = self.forward(p)
                cache['params'] = p.copy()
                cache['jac'] = jac[keep] / sig[keep, None]
                return (pred[keep]-obs.ravel()[keep])/sig[keep]
            def jacobian(p):
                if 'params' not in cache or not np.array_equal(p, cache['params']):
                    fun(p)
                return cache['jac']
            return least_squares(fun, start, jac=jacobian, method='trf',
                                 bounds=(lo[:len(start)], hi[:len(start)]), ftol=1.e-5,
                                 max_nfev=self.limit)
        rigid = solve(x0)
        flex = solve(np.r_[rigid.x, np.zeros(4)])
        return rigid, flex, obs, sig

    def __call__(self, image, *, source=None):
        rigid, flex, obs, sig = self.solve_image(image)
        resid = flex.fun.reshape(obs.shape)
        improvement = 2*(rigid.cost-flex.cost)/obs.size
        if improvement < -1.e-6:
            raise ValueError('nested objective increased')
        features = [np.log1p(max(0., improvement)), np.log1p(2*flex.cost/obs.size),
                    np.log1p(np.abs(gaussian_filter(resid, 1.)).max())]
        if source is not None:
            features.extend(self.source_features(flex.x, -resid, sig, **source))
        return features, dict(rigid=rigid.status, flexible=flex.status,
                              rigid_cost=rigid.cost, flexible_cost=flex.cost)


    def source_features(self, params, excess, sigma, peak_count, scales_arcsec, *, plane='source'):
        """Map positive residual peaks through the fitted lens and solve for extra source light.

        Fixed lens and smooth source. All candidate centres come from this same noisy image.
        Improvement is descriptive only. The search and amplitudes use the same pixels.
        """
        from scipy.ndimage import maximum_filter
        from scipy.optimize import nnls
        smooth = gaussian_filter(excess, 1.)
        positive = max(0., smooth.max())
        negative = max(0., -smooth.min())
        shape = [np.log1p(positive), np.log1p(negative)]
        peaks = np.flatnonzero((smooth == maximum_filter(smooth, 5)) & (smooth > 0))
        peaks = peaks[np.argsort(-smooth.ravel()[peaks], kind='stable')[:peak_count]]
        if not len(peaks):
            return shape + [0., np.log1p(np.mean(excess**2)), np.log1p(negative)]
        if plane == 'source':
            u, v = self.x-self.dx@params[4:], self.y-self.dy@params[4:]
        elif plane == 'detector':
            # Matched negative control. No lens deflection of the additional components.
            u, v = self.x, self.y
        else:
            raise ValueError('unknown light plane')
        def centres(vec):
            return vec.reshape(self.n, self.sampling, self.n, self.sampling).mean((1, 3)).ravel()[peaks]
        distance = np.hypot(u[:, None]-centres(u), v[:, None]-centres(v))
        # Positive circular exponential components, imaged with the same blur and pixel integration.
        basis = self.project(np.concatenate([np.exp(-distance/r) for r in scales_arcsec], axis=1))
        design = basis/sigma[:, None]
        weights, _ = nnls(design, excess.ravel())
        remainder = excess - (design@weights).reshape(excess.shape)
        power = np.mean(remainder**2)
        gain = np.mean(excess**2) - power
        if gain < -1.e-7:
            raise ValueError('positive source fit increased mismatch')
        return shape + [np.log1p(max(gain, 0.)), np.log1p(power),
                        np.log1p(np.max(np.abs(gaussian_filter(remainder, 1.))))]


def fit_scores(z, features):
    """Fit only on calibration triplets. The returned function needs no labels."""
    flat = z.reshape(-1, 3)
    y = np.tile(np.arange(3), len(z))
    correct = (flat.argmax(1) == y)
    def nll(t):
        return -log_softmax(flat / np.exp(t), axis=1)[np.arange(len(y)), y].mean()
    opt = minimize_scalar(nll, bounds=(-4, 4), method='bounded')
    if not opt.success or len(np.unique(correct)) < 2:
        raise ValueError('insufficient calibration variation')
    temp = np.exp(opt.x)

    def design(logits, f):
        largest = np.sort(logits, axis=-1)
        margin = largest[..., -1:] - largest[..., -2:-1]
        odds = largest[..., -1:] - logsumexp(largest[..., :-1], axis=-1, keepdims=True)
        confidence = np.concatenate([odds, margin], axis=-1)
        return {'fit': f, 'confidence': confidence, 'combined': np.concatenate([confidence, f], axis=-1)}

    models, record = {}, dict(temperature=temp)
    for name, x in design(z, features).items():
        model = make_pipeline(StandardScaler(), LogisticRegression(C=1., max_iter=500))
        model.fit(x.reshape(len(y), -1), correct)
        models[name] = model
        norm, reg = model.steps[0][1], model.steps[1][1]
        record[name] = dict(mean=norm.mean_.tolist(), scale=norm.scale_.tolist(),
                            coef=reg.coef_[0].tolist(), intercept=reg.intercept_[0])
    def score(logits, f):
        out = dict(raw=softmax(logits, axis=-1).max(-1),
                   temperature=softmax(logits/temp, axis=-1).max(-1))
        for name, x in design(logits, f).items():
            out[name] = models[name].predict_proba(x.reshape(-1, x.shape[-1]))[:, 1].reshape(x.shape[:-1])
        return out
    return score, record
