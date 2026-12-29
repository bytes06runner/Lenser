"""Fixed products only. No science inputs, RNG, solver fits or calibration."""
from collections import Counter
from math import fsum
from operator import mul
import warnings

import numpy as np


def finite(x):
    if not np.isfinite(x).all():
        raise FloatingPointError("nonfinite intermediate")
    return x


def scalar_product(a, b):
    """All entries via scalar Python, including products with near cancellation."""
    n = a.shape[-1]
    rows = (a[None, :] if a.ndim == 1 else a).tolist()
    cols = (b[None, :] if b.ndim == 1 else b.T).tolist()
    out = np.empty((len(rows), len(cols)), dtype=np.float64)
    size = np.empty_like(out)
    for i, row in enumerate(rows):
        for j, col in enumerate(cols):
            if len(row) != n or len(col) != n:
                raise ValueError("nonconformable dot")
            p = list(map(mul, row, col))
            out[i, j] = fsum(p)
            size[i, j] = fsum(map(abs, p))
    shape = a.shape[:-1] + b.shape[1:]
    return finite(out.reshape(shape)), finite(size.reshape(shape))


def compare(result, expected, size, n, exact):
    """Classical dot-product roundoff bound with room for reference rounding."""
    finite(result)
    finite(expected)
    finite(size)
    if np.shape(result) != expected.shape or expected.shape != size.shape:
        raise ValueError("contraction shape")
    nu = (2*n + 2) * 2.**-53
    delta = finite(np.abs(result - expected))
    limit = finite(size * (nu / (1. - nu)))
    if np.any(delta > limit) or (exact and np.any(delta != 0)):
        raise ArithmeticError("reference discrepancy")
    return float(np.max(delta, initial=0.))


class Panel:
    def __init__(self):
        self.records = []

    def dot(self, site, a, b, *, exact=False):
        finite(a)
        finite(b)
        if a.dtype != np.float64 or b.dtype != np.float64:
            raise TypeError("expected float64")
        if a.ndim not in (1, 2) or b.ndim not in (1, 2) or a.shape[-1] != b.shape[0]:
            raise ValueError("contraction dimensions")
        with warnings.catch_warnings(record=True) as flags, np.errstate(all="warn"):
            warnings.simplefilter("always")
            value = a @ b
        finite(value)
        kinds = Counter(str(w.message) for w in flags)
        if any(not str(w.message).endswith(" encountered in matmul")
               or not issubclass(w.category, RuntimeWarning) for w in flags):
            raise ArithmeticError("unexpected warning")
        ref, scale = scalar_product(a, b)
        delta = compare(value, ref, scale, a.shape[-1], exact)
        self.records.append(dict(site=site, left=list(a.shape), right=list(b.shape),
                                 strides=[list(a.strides), list(b.strides)], exact=exact,
                                 entries=ref.size, max_abs=delta, warnings=dict(kinds)))
        return value, ref


def wave(n, offset):
    """Signed, non-dyadic operands with bounded scale, indexed without a seed."""
    x = np.arange(n) + offset
    return finite(np.ldexp(np.sin(x * .37) + np.cos(x * .013), x % 17 - 8))


def ray_products(p, samples, pixels):
    # Column views of a transposed basis, followed by PositiveRefit's copies.
    axes = wave(11*2*samples, 1).reshape(11, 2, samples).transpose(1, 2, 0)
    lens = []
    fields = []
    for axis, basis in enumerate(axes):
        for width in (7, 11):
            p.dot(f"inference_gate.py:{48+axis}", basis[:, :width], wave(width, axis+1))
        p.dot("joint_light.py:32", basis, wave(11, axis+2))
        dense = np.ascontiguousarray(basis)
        p.dot(f"positive_refit.py:{93+axis}", dense, wave(11, axis+3))
        gradient = wave(samples, axis+9)
        lens.append(p.dot("positive_refit.py:106", gradient, dense)[0])
        fields.append(p.dot("positive_refit.py:110", gradient, np.zeros(samples), exact=True)[0])
        p.dot("positive_refit.py:110", gradient, wave(samples, axis+11))
    finite(lens[0]+lens[1])
    finite(fields[0]+fields[1])
    p.dot("positive_refit.py:109", wave(samples, 4), wave(samples, 7))
    residual = wave(pixels, 2)
    p.dot("positive_refit.py:111", residual, residual)


def projectors(p, pixels, width, max_rank):
    """Dyadic orthonormal columns, signed integer residuals and template columns.

    Embedding a Walsh basis in a block of rows keeps every intermediate
    product exact. Also includes empty and reduced-rank nuisance spaces.
    """
    h = np.ones((1, 1))
    while h.shape[0] < 256:
        h = np.block([[h, h], [h, -h]])
    if not max_rank <= len(h) < pixels:
        raise ValueError("inconsistent rank bound")
    basis = np.zeros((max_rank, pixels))
    basis[:, :len(h)] = h[:max_rank] / 16.
    t = ((np.arange(pixels * width) % 23) - 11.).reshape(pixels, width)
    r = (np.arange(pixels) % 13) - 6.
    for rank in range(max_rank+1):
        q = basis[:rank].T
        coeff, _ = p.dot("halo_scan.py:19", q.T, t, exact=True)
        template = finite(t - p.dot("halo_scan.py:19", q, coeff, exact=True)[0])
        coeff, _ = p.dot("halo_scan.py:20", q.T, r, exact=True)
        residual = finite(r - p.dot("halo_scan.py:20", q, coeff, exact=True)[0])
        norms = finite(np.sqrt(finite((template**2).sum(0))))
        if np.any(norms < 1.e-8):
            raise ValueError("degenerate algebra template")
        z = p.dot("halo_scan.py:24", residual, template, exact=True)[0]
        finite(z/norms)


def moments(p, pixels, width, params, blocks, tol):
    """Reference reductions, including the signed winner and the variance floor."""
    residual = wave(pixels, 21)
    prior_product = wave(params, 27)
    weight = finite(np.maximum(1., finite(residual*residual)))
    values, references = [], []
    identifiers = set()
    for i in range(blocks):
        coef = wave(params*width, 31+i*params*width).reshape(width, params).T
        q = wave(pixels*width, 49+i*pixels*width).reshape(pixels, width)
        identifiers.update(q[:, k].tobytes() for k in range(width))
        p.dot("arc_null.py:29", prior_product, coef)
        c, rc = p.dot("arc_null.py:30", residual, q)
        q2 = finite(q*q)
        variance = finite(q2.sum(axis=0))
        u, ru = p.dot("arc_null.py:32", weight, q2)
        if (np.any(variance <= 0) or np.any(u < variance*(1-1.e-10))
                or np.any(ru <= 0)):
            raise ValueError("invalid moments")
        values.append(finite(c / finite(np.sqrt(u))))
        references.append(finite(rc / finite(np.sqrt(ru))))
    if len(identifiers) != blocks*width:
        raise ValueError("repeated moment columns")
    a, b = (np.concatenate(x).reshape(2, -1) for x in (values, references))
    def maps(x):
        return [*x, x.max(0), x[0, :width]]
    for x, y in zip(maps(a), maps(b), strict=True):
        if not np.allclose(x, y, atol=tol["replay_atol"], rtol=tol["replay_rtol"]):
            raise ArithmeticError("score discrepancy")
        if (bool(x.max() > 0) != bool(y.max() > 0)
                or not np.array_equal(x == x.max(), y == y.max())):
            raise ArithmeticError("leader changed")
    return float(np.max(np.abs(a-b)))


def run(spec, tol, sites):
    panel = Panel()
    b = spec["baseline"]
    pixels = spec["physics"]["observation"]["crop"]**2
    samples = pixels * b["fit_sampling"]**2
    width = len(b["radii_arcsec"])*b["angles"]
    positions = ((len(b["radii_arcsec"])-1)*b["subdivision"]+1)*b["angles"]*b["subdivision"]
    blocks, extra = divmod(2*positions, width)
    if extra:
        raise ValueError("partial template block")
    max_rank = 16 + 3*b["solver"]["components"]
    with np.errstate(all="raise"):
        ray_products(panel, samples, pixels)
        projectors(panel, pixels, width, max_rank)
        score_error = moments(panel, pixels, width, b["source_fit"]["nodes"]**2+12, blocks, tol)
    if set(sites) != {x["site"] for x in panel.records}:
        raise ValueError("unmatched warning sites")
    return dict(products=panel.records, max_score_error=score_error, max_rank=max_rank,
                sites=sorted(sites), leaders_equal=True)
