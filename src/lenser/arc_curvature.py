"""Local light and lens alternatives evaluated on exterior data only."""
import numpy as np
from scipy import sparse
from lenstronomy.LensModel.Profiles.sie import SIE
from lenser import arc_partner as P
from lenser.source_grid import negative_gradient


def curvature(gradient):
    """Squared graph Laplacian, with the gradient precision's trace and null."""
    square = (gradient.T @ gradient).tocsc()
    size = square.diagonal().sum()
    if not np.isfinite(size) or size <= 0:
        raise ValueError('empty source precision')
    return square * (gradient.diagonal().sum()/size)


def residual_field(f, x, annulus):
    """Keep only the annular least-squares remainder of the inferred ellipse."""
    theta = x[2]
    if not (0 <= np.hypot(*x[5:7]) < theta):
        raise ValueError('invalid first-order ellipticity')
    if not x[5:7].any():
        return np.zeros_like(f.x), np.zeros_like(f.y)
    ax, ay = SIE().derivatives(f.x, f.y, theta, * (x[5:7]/theta))
    design = np.vstack([f.dx[:, 2:], f.dy[:, 2:]])
    r = np.hypot(f.x, f.y)
    use = np.tile((r >= annulus[0]) & (r <= annulus[1]), 2)
    field = np.r_[ax, ay]
    coef, _, rank, _ = np.linalg.lstsq(design[use], field[use], rcond=None)
    if rank != design.shape[1]:
        raise ValueError('unidentified angular projection')
    return np.split(field - design@coef, 2)


def column(model, x, peak):
    ax, ay = residual_field(model.f, x, model.cfg['annulus_arcsec'])
    u, v, _, _ = model.rays(x, np.zeros_like(model.fields[0]))
    gx, gy = negative_gradient(u, v, model.n, model.step, x[13:])
    return peak*(model.blur@(gx*ax + gy*ay))


def compare(src, jac, gradient, extra, masks, y, var, templates):
    e, a, d = masks
    if (e & (a|d)).any() or (a & d).any():
        raise ValueError('overlapping masks')
    held = a|d
    out = {}
    for light, prior in [(False, gradient), (True, curvature(gradient))]:
        within = P.C.predict(src, prior, e, held, y, var)[1]
        for lens in [False, True]:
            name = ('both' if lens else 'light') if light else ('lens' if lens else 'base')
            columns = [src, jac]
            penalties = [prior, sparse.csr_matrix((jac.shape[1],)*2)]
            if lens:
                columns.append(sparse.csr_matrix(extra[:, None]))
                penalties.append(sparse.eye(1))
            full = sparse.hstack(columns, format='csr')
            pen = sparse.block_diag(penalties)
            mu, cov, op = P.C.predict(full, pen, e, held, y, var)
            delta = templates[held]-op@templates[e]
            out[name] = P.score(mu, cov, within, delta, y[held], a[held], d[held])
    return out
