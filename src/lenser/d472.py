"""D-472 FP64 arc measurements and streaming affine estimator. No image loader."""
from dataclasses import dataclass
from hashlib import sha256
import json
import math

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

ARMS = ("disk", "rival", "swapped", "paired")


def require(condition, what):
    if not condition:
        raise ValueError(what)


def valid(x):
    require(not np.ma.isMaskedArray(x) and np.isfinite(x).all(), "invalid numbers")
    return x


def tensor(x, shape):
    require(type(x) is np.ndarray and x.dtype == np.float64 and x.dtype.metadata is None
            and x.shape == shape, "FP64 shape")
    return valid(x)


def scale_info(spec, alt):
    obs = spec["physics"]["observation"]
    p = obs["scale_arcsec"]
    sigma = obs["fwhm_arcsec"] / (math.sqrt(8*math.log(2))*p)
    sky = obs["seconds"]*p*p*10**(0.4*(obs["zp"]-obs["sky_mag_arcsec2"])) + obs["read_e"]**2
    return math.sqrt(sky), tuple(sigma*s for s in alt["scales_psf_sigma"])


def smooth(z, sigma):
    radius = math.ceil(6*sigma)
    kernel = np.exp(-0.5*(np.arange(-radius, radius+1, dtype=float)/sigma)**2)
    kernel /= kernel.sum()
    for axis in (1, 0):
        pad = [(0, 0)]*2
        pad[axis] = (radius, radius)
        extended = np.pad(z, pad, mode="symmetric")
        windows = sliding_window_view(extended, len(kernel), axis=axis)
        z = valid(np.einsum("ijk,k->ij", windows, kernel, optimize=False))
    return z


def derivatives(light, s):
    a = np.pad(light, 1, mode="symmetric")
    l, r, u, d = a[1:-1, :-2], a[1:-1, 2:], a[:-2, 1:-1], a[2:, 1:-1]
    return tuple(valid(x) for x in (
        s*(r-l)/2, s*(d-u)/2, s*s*(l-2*light+r), s*s*(u-2*light+d),
        s*s*(a[:-2, :-2]+a[2:, 2:]-a[:-2, 2:]-a[2:, :-2])/4))


def features(image, spec, alt):
    n = spec["physics"]["observation"]["crop"]
    sky, scales = scale_info(spec, alt)
    z = valid(np.arcsinh(tensor(image, (n, n))/sky))
    out = []
    for s in scales:
        light = smooth(z, s)
        x, y, xx, yy, xy = derivatives(light, s)
        tr = xx+yy
        t = (xx-yy)/2
        res = z-light
        out.extend((light, abs(res), res**2, x*x+y*y, tr, tr*tr, 2*(t*t+xy*xy),
                    t*(x*x-y*y)+2*x*y*xy))
    return valid(np.stack(out, axis=-1))


def sample(field, sites, spec):
    obs = spec["physics"]["observation"]
    n = obs["crop"]
    tensor(field, (n, n, field.shape[-1]))
    tensor(sites, (len(sites), 2))
    uv = sites/obs["scale_arcsec"]+(n-1)/2
    require(((uv >= 0) & (uv <= n-1)).all(), "off crop")
    q = np.minimum(np.floor(uv).astype(int), n-2)
    i, j = q.T
    x, y = (uv-q).T[:, :, None]
    return valid((1-y)*((1-x)*field[j,i]+x*field[j,i+1])
                 + y*((1-x)*field[j+1,i]+x*field[j+1,i+1]))


def geometry(truth, sites, spec):
    tensor(truth, (2,))
    tensor(sites, (len(sites), 2))
    obs = spec["physics"]["observation"]
    n, p = obs["crop"], obs["scale_arcsec"]
    axis = (np.arange(n)-(n-1)/2)*p
    r = spec["learning"]["disk_radius_pixels"]*p
    disk = (axis[None, :]-truth[0])**2 + (axis[:, None]-truth[1])**2 <= r*r
    d = valid(((sites-truth)**2).sum(axis=1))
    target = int(d.argmin())
    outside = d > spec["decision"]["tolerance_arcsec"]**2
    require(d[target] <= r*r and disk.any() and outside.any() and not outside[target],
            "invalid mask")
    return disk, target, outside


def contrast(injected, smooth, t, outside):
    a = injected[t]-injected[outside]
    return valid(a), valid(a-(smooth[t]-smooth[outside]))


def rows(x, y):
    return np.column_stack((x, np.broadcast_to(y, len(x))))


def gram(x):
    return valid(np.einsum("ij,ik->jk", x, x, optimize=False))


def affine(mu, sd):
    """[1, raw] @ A = [1, standardized]. A also maps coefficients to raw units."""
    require((valid(sd) > 0).all(), "zero scale")
    a = np.diag(np.r_[1., 1/sd])
    a[0, 1:] = -valid(mu)/sd
    return valid(a)


def solve_spd(g, h):
    factor = np.linalg.cholesky(valid(g))
    return valid(np.linalg.solve(factor.T, valid(np.linalg.solve(factor, valid(h)))))


def evaluate(m, theta):
    residual = valid(np.r_[theta, -1.])
    derivative = valid(np.einsum("ij,j->i",m,residual))
    return float(valid(np.sum(residual*derivative))), valid(2*derivative[:-1])


def solve(blocks, sites, spec, alt, limits):
    """Pool raw pixel sufficient statistics. Contrast weights sum to one per injection."""
    d = len(alt["scales_psf_sigma"])*alt["channels_per_scale"]
    n = spec["physics"]["observation"]["crop"]
    learn = spec["learning"]
    accum = {k: np.zeros((d+2, d+2)) for k in ("pos","neg","rival","swapped","paired")}
    counts = dict.fromkeys(accum, 0)
    masks = []
    pairs = 0
    for images, truth in blocks:
        tensor(images, (2, 2, n, n))
        tensor(truth, (2, 2))
        maps = []
        for twin in images:
            planes = [features(image, spec, alt) for image in twin]
            maps.append((planes, [sample(f, sites, spec) for f in planes]))
        for i, where in enumerate(truth):
            disk, t, outside = geometry(where, sites, spec)
            masks.append((t, int(disk.sum()), int(outside.sum())))
            (smooth, inj), (s, z) = maps[i]
            for key, pixels, label in (("pos", inj[disk], 1.), ("neg", inj[~disk], -1.),
                                       ("neg", smooth.reshape(-1,d), -1.)):
                accum[key] += gram(rows(np.column_stack((np.ones(len(pixels)),pixels)), label))
                counts[key] += len(pixels)
            a, same = contrast(z, s, t, outside)
            _, other = contrast(z, maps[1-i][1][0], t, outside)
            for key, delta in (("rival",a), ("paired",same), ("swapped",other)):
                design = rows(np.column_stack((np.zeros(len(delta)),delta)), learn["margin"])
                accum[key] += gram(design)/len(delta)
                counts[key] += len(delta)
            pairs += 1
    require(pairs and counts["pos"] and counts["neg"], "no support")
    total = valid(accum["pos"] + accum["neg"])
    pooled = total[:-1,:-1]/total[0,0]
    mu = pooled[0,1:]
    cov = valid(pooled[1:,1:]-np.outer(mu,mu))
    require((np.diag(cov)>0).all(), "degenerate channels")
    sd = np.sqrt(np.diag(cov))
    check_rank(cov, sd, limits)
    a = affine(mu, sd)
    transform = np.eye(d+2)
    transform[:-1,:-1] = a
    base = .5*(accum["pos"]/counts["pos"]+accum["neg"]/counts["neg"])
    ridge = np.diag(np.r_[0.,np.full(d,alt["ridge"]),0.])
    result, matrices = {}, {}
    for name in ARMS:
        raw = base.copy()
        if name != "disk":
            raw += learn["coefficient"]*(accum["rival"]+accum[name])/(2*pairs)
        m = valid(np.einsum("ij,jk->ik",valid(np.einsum("ji,jk->ik", transform, raw)),transform) + ridge)
        m = valid((m+m.T)/2)
        g, h = m[:-1,:-1], m[:-1,-1]
        eig = valid(np.linalg.eigvalsh(g))
        require(eig[0] > 0, "rank")
        singular = np.sqrt(eig[::-1])
        cond = float(singular[0]/singular[-1])
        require(cond < limits["condition"], "ill conditioned")
        theta = solve_spd(g, h)
        obj, grad = evaluate(m, theta)
        probe, gp = evaluate(m, np.arange(1,d+2,dtype=float)/(d+1))
        stationarity = float(np.linalg.norm(grad, np.inf) /
                             (2*(np.linalg.norm(g,np.inf)*np.linalg.norm(theta,np.inf)
                                 +np.linalg.norm(h,np.inf))))
        require(0 <= stationarity < limits["residual"] and obj >= 0, "fit error")
        result[name] = dict(theta=theta, objective=obj, gradient=grad, singular=singular,
                            condition=cond, stationarity=stationarity,
                            probe_gradient=gp, probe_objective=probe)
        matrices[name] = m
    for name, values in result.items():
        other = dict(paired="swapped", swapped="paired").get(name, name)
        values["cross"] = evaluate(matrices[name], result[other]["theta"])[1]
    return dict(mean=mu, std=sd, raw_ratio=float(np.sqrt(np.linalg.eigvalsh(cov)[0]/np.linalg.eigvalsh(cov)[-1])),
                arms=result, masks=masks, counts=counts, pairs=pairs,
                matrices=matrices, rank=d)


def check_rank(cov, sd, limits):
    for m in (cov, cov/sd[:,None]/sd[None,:]):
        e = valid(np.linalg.eigvalsh(valid(m)))
        require(e[0] > e[-1]*limits["rank_rtol"]**2 and e[-1] > 0, "unresolved channel rank")


def peak(values, cutoff):
    tensor(values, (len(values),))
    require(math.isfinite(cutoff) and cutoff >= 0, "threshold")
    largest = values.max()
    ids = np.flatnonzero(values == largest)
    return bool(largest > cutoff), int(ids[0]) if len(ids)==1 and largest > 0 else None


@dataclass(frozen=True)
class Predictor:
    """One learner. No paired, truth or fitting inputs in the scoring API."""
    mean: np.ndarray
    sd: np.ndarray
    theta: np.ndarray

    def payload(self):
        record = [valid(x).tolist() for x in (self.mean,self.sd,self.theta)]
        return json.dumps(record, allow_nan=False, separators=(",",":")).encode("ascii")

    @classmethod
    def restore(cls, blob, digest, d):
        require(sha256(blob).hexdigest() == digest, "prediction integrity")
        record = json.loads(blob)
        require(len(record)==3, "schema")
        mu, sd, theta = (tensor(np.asarray(x), (n,)) for x,n in zip(record,(d,d,d+1)))
        require((sd > 0).all(), "scale")
        return cls(mu,sd,theta)

    def predict(self, image, sites, spec, alt):
        f = features(image, spec, alt)
        z = valid((f-self.mean)/self.sd)
        pixel = valid(self.theta[0] + np.einsum("ijk,k->ij",z,self.theta[1:]))
        return sample(pixel[...,None], sites, spec)[:,0]
