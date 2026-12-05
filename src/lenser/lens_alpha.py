"""Exact deflections of the analytic lens components on the GPU (stage 3, D-161).

The supersampled painter (lenser.s3_stream) needs the deflection alpha(theta) between pixel centres. Interpolating
the stored ray maps is accurate where alpha is smooth, but not near the singular points of the analytic components:
the centre of the main lens (SIE) and every point mass (DeepLenseSim subhaloes, the vortex). So these components are
evaluated exactly here, with lenstronomy's formulas, and only the rest (pyHalo subhaloes and line-of-sight haloes,
which are smooth on pixel scales) is interpolated.

Formulas (lenstronomy 1.14, tested against it in tests/test_lens_alpha.py):
- SIE = lenstronomy NIE with smoothing s_scale = 1e-10: axis ratio q and angle phi from (e1, e2); major-axis
  Einstein radius b = theta_E / sqrt((1 + q^2) / (2 q)) * sqrt((1 + q^2) / 2); in the rotated frame
  alpha_x = b / sqrt(1 - q^2) arctan(sqrt(1 - q^2) x / (psi + s)), alpha_y = b / sqrt(1 - q^2)
  artanh(sqrt(1 - q^2) y / (psi + q^2 s)), psi = sqrt(q^2 (s^2 + x^2) + y^2), s = s_scale / sqrt(q).
- SHEAR: alpha = (g1 x + g2 y, g2 x - g1 y).
- MULTIPOLE (m >= 2): alpha_x = cos(phi) a/(1 - m^2) cos(m (phi - phi_m)) + sin(phi) m a/(1 - m^2) sin(m (phi - phi_m)),
  alpha_y = sin(phi) a/(1 - m^2) cos(m (phi - phi_m)) - cos(phi) m a/(1 - m^2) sin(m (phi - phi_m)).
- POINT_MASS: alpha = theta_E^2 (x, y) / r^2 with r >= 1e-25.

Parameter layout (per image): macro (9,) = theta_E, e1, e2, gamma1, gamma2, a3, phi3, a4, phi4 (a_m = 0 when the lens
has no multipoles); point masses (K, 3) = x, y, theta_E, padded with theta_E = 0.
"""

from __future__ import annotations

import numpy as np
import torch

S_SCALE = 1e-10
POINT_MASS_RMIN = 1e-25


def _col(t: torch.Tensor) -> torch.Tensor:
    return t.reshape(-1, 1, 1)


def alpha_sie(x, y, theta_E, e1, e2):
    """lenstronomy's SIE (NIE form, core S_SCALE) deflection. Always computed in float64 and returned in x's dtype:
    for very elongated lenses (|e| near or above 1, which lenstronomy caps at 0.9999, axis ratio 5e-5) float32
    rounds sqrt(1 - q^2) to exactly 1 and atanh(1) is infinite. The bank's priors produce such lenses rarely
    (D-162), and lenstronomy, which made the bank, works in float64."""
    dt = x.dtype
    x, y, theta_E, e1, e2 = (torch.as_tensor(t, device=x.device).double() for t in (x, y, theta_E, e1, e2))
    ax, ay = _alpha_sie64(x, y, theta_E, e1, e2)
    return ax.to(dt), ay.to(dt)


def _alpha_sie64(x, y, theta_E, e1, e2):
    phi = 0.5 * torch.atan2(e2, e1)
    c = torch.sqrt(e1 ** 2 + e2 ** 2).clamp(max=0.9999)
    q = (1 - c) / (1 + c)
    q = torch.where(q >= 1, torch.full_like(q, 0.99999999), q)
    b = theta_E / torch.sqrt((1 + q ** 2) / (2 * q)) * torch.sqrt((1 + q ** 2) / 2)
    s = S_SCALE / torch.sqrt(q)
    phi, q, b, s = _col(phi), _col(q), _col(b), _col(s)
    xr = torch.cos(phi) * x + torch.sin(phi) * y
    yr = -torch.sin(phi) * x + torch.cos(phi) * y
    psi = torch.sqrt(q ** 2 * (s ** 2 + xr ** 2) + yr ** 2)
    sq = torch.sqrt(1 - q ** 2)
    fx = b / sq * torch.atan(sq * xr / (psi + s))
    fy = b / sq * torch.atanh(sq * yr / (psi + q ** 2 * s))
    # rotate back: util.rotate(f, -phi)
    return torch.cos(phi) * fx - torch.sin(phi) * fy, torch.sin(phi) * fx + torch.cos(phi) * fy


def alpha_multipole(x, y, m: int, a, phi_m):
    a, phi_m = _col(a), _col(phi_m)
    r_phi = torch.atan2(y, x)
    c = a / (1 - m ** 2)
    ax = torch.cos(r_phi) * c * torch.cos(m * (r_phi - phi_m)) + torch.sin(r_phi) * m * c * torch.sin(m * (r_phi - phi_m))
    ay = torch.sin(r_phi) * c * torch.cos(m * (r_phi - phi_m)) - torch.cos(r_phi) * m * c * torch.sin(m * (r_phi - phi_m))
    return ax, ay


def alpha_macro(x: torch.Tensor, y: torch.Tensor, macro: torch.Tensor):
    """Deflection of SIE + shear + multipoles m = 3, 4 (centred at the origin) at (x, y) (B, H, W); macro (B, 9)."""
    t, e1, e2, g1, g2, a3, p3, a4, p4 = macro.unbind(-1)
    ax, ay = alpha_sie(x, y, t, e1, e2)
    ax = ax + _col(g1) * x + _col(g2) * y
    ay = ay + _col(g2) * x - _col(g1) * y
    for m, a, p in ((3, a3, p3), (4, a4, p4)):
        if bool((a != 0).any()):
            mx, my = alpha_multipole(x, y, m, a, p)
            ax, ay = ax + mx, ay + my
    return ax, ay


def alpha_point_masses(x: torch.Tensor, y: torch.Tensor, pm: torch.Tensor):
    """Sum of point-mass deflections at (x, y) (B, H, W); pm (B, K, 3) = x_i, y_i, theta_E_i (0 = absent)."""
    ax = torch.zeros_like(x)
    ay = torch.zeros_like(y)
    for k in range(pm.shape[1]):
        te = pm[:, k, 2]
        if not bool((te != 0).any()):
            continue
        dx = x - _col(pm[:, k, 0])
        dy = y - _col(pm[:, k, 1])
        r = torch.sqrt(dx ** 2 + dy ** 2).clamp_min(POINT_MASS_RMIN)
        f = _col(te) ** 2 / r ** 2
        ax, ay = ax + f * dx, ay + f * dy
    return ax, ay


# ----------------------------------------------------------------------------- point masses near their centres only

BICUBIC_A = -0.75          # torch's cubic-convolution constant (grid_sample mode="bicubic")


def bicubic_weights(t: torch.Tensor) -> torch.Tensor:
    """Weights of taps -1, 0, 1, 2 for fractional offset t in [0, 1), as torch's grid_sample computes them."""
    A = BICUBIC_A

    def c1(x):
        return ((A + 2) * x - (A + 3)) * x * x + 1

    def c2(x):
        return ((A * x - 5 * A) * x + 8 * A) * x - 4 * A

    return torch.stack([c2(t + 1), c1(t), c1(1 - t), c2(2 - t)], -1)


def _pm_alpha(x, y, cx, cy, te):
    dx, dy = x - cx, y - cy
    r = torch.sqrt(dx ** 2 + dy ** 2).clamp_min(POINT_MASS_RMIN)
    f = te ** 2 / r ** 2
    return f * dx, f * dy


def point_mass_window_correction(xg: torch.Tensor, yg: torch.Tensor, shift: torch.Tensor | None, pm: torch.Tensor,
                                 base_pix: float, N: int, radius: float, chunk: int = 16,
                                 fg: torch.Tensor | None = None):
    """Correction (B, H', W') x 2 that turns a bicubic interpolation of point-mass deflections sampled on the base grid
    into their exact values, applied only within `radius` (arcsec, a square window) of each point mass.

    The painter interpolates the deflection rest INCLUDING the point masses (lenser.s3_stream.interp_deflection); near a
    point mass that interpolation is poor (its deflection grows as 1/distance), farther out it is accurate. So for
    each point mass k and each sub-pixel within the window: correction = alpha_k(x) - bicubic[alpha_k on grid](x),
    with exactly torch's bicubic taps (A = -0.75, border clamping), so the two cancel to rounding and the result is
    the exact point-mass deflection inside the window. Cost: B x K x window, not B x K x image.

    xg (W',), yg (H',): the sub-pixel sky positions (shared); shift (B, 2) the lens shift (sky = lens + shift);
    pm (B, K, 3) = x, y, theta_E (theta_E = 0 for padding); the base grid has N x N pixels of base_pix.

    fg (B, 2, N, N): the foreground displacement on the base grid (theta - theta_L, where theta_L is where the ray
    crosses the main-lens plane; lenser.sim.bank fg maps). Point masses sit on that plane, so each is evaluated at
    theta_L: at the window points from the bicubic interpolation of fg, at the grid nodes from fg itself (exactly
    what the bank's ray maps used)."""
    B, K = pm.shape[0], pm.shape[1]
    H, W = yg.shape[0], xg.shape[0]
    dev, dt = pm.device, xg.dtype
    out_x = torch.zeros(B * H * W, device=dev, dtype=dt)
    out_y = torch.zeros(B * H * W, device=dev, dtype=dt)
    if K == 0:
        return out_x.view(B, H, W), out_y.view(B, H, W)
    hx = float(xg[1] - xg[0]) if W > 1 else 1.0
    hy = float(yg[1] - yg[0]) if H > 1 else 1.0
    wx, wy = int(np.ceil(radius / hx)), int(np.ceil(radius / hy))
    sx = shift[:, 0] if shift is not None else torch.zeros(B, device=dev, dtype=dt)
    sy = shift[:, 1] if shift is not None else torch.zeros(B, device=dev, dtype=dt)
    off_x = torch.arange(-wx, wx + 1, device=dev)
    off_y = torch.arange(-wy, wy + 1, device=dev)
    half = (N - 1) / 2.0
    b_index = torch.arange(B, device=dev).view(B, 1, 1, 1)
    for k0 in range(0, K, chunk):
        p = pm[:, k0:k0 + chunk].to(dt)                                        # (B, k, 3)
        cx, cy, te = p[..., 0], p[..., 1], p[..., 2]
        # sub-pixel index nearest to each point mass (sky position = lens position + shift [+ foreground offset])
        ox, oy = cx, cy
        if fg is not None:
            d = _sample(fg, cx[:, :, None], cy[:, :, None], base_pix, N)        # (B, 2, k, 1)
            ox, oy = cx + d[:, 0, :, 0], cy + d[:, 1, :, 0]
        jx = torch.round((ox + sx[:, None] - xg[0]) / hx).long()
        jy = torch.round((oy + sy[:, None] - yg[0]) / hy).long()
        ix = jx[..., None] + off_x                                             # (B, k, wx)
        iy = jy[..., None] + off_y                                             # (B, k, wy)
        ok = ((ix >= 0) & (ix < W))[..., None, :] & ((iy >= 0) & (iy < H))[..., :, None] & (te != 0)[..., None, None]
        ixc, iyc = ix.clamp(0, W - 1), iy.clamp(0, H - 1)
        X = (xg[ixc] - sx[:, None, None])[..., None, :]                         # lens-frame positions (B, k, 1, wx)
        Y = (yg[iyc] - sy[:, None, None])[..., :, None]                         # (B, k, wy, 1)
        shape = (X.shape[0], X.shape[1], Y.shape[2], X.shape[3])
        X, Y = X.expand(shape), Y.expand(shape)
        c = (cx[..., None, None], cy[..., None, None], te[..., None, None])
        if fg is not None:
            kk, wyy, wxx = X.shape[1:]
            d = _sample(fg, X.reshape(B, kk * wyy, wxx), Y.reshape(B, kk * wyy, wxx), base_pix, N)
            ex, ey = _pm_alpha(X - d[:, 0].reshape(X.shape), Y - d[:, 1].reshape(Y.shape), *c)
        else:
            ex, ey = _pm_alpha(X, Y, *c)
        # bicubic interpolation of the same point mass sampled on the base grid (torch's taps and clamping)
        u, v = X / base_pix + half, Y / base_pix + half
        u0, v0 = torch.floor(u), torch.floor(v)
        wu, wv = bicubic_weights(u - u0), bicubic_weights(v - v0)              # (..., 4)
        ia = torch.arange(-1, 3, device=dev, dtype=dt)
        iu = (u0[..., None] + ia).clamp(0, N - 1)
        iv = (v0[..., None] + ia).clamp(0, N - 1)
        nu = ((iu - half) * base_pix)[..., None, :]                             # node x (..., 1, 4)
        nv = ((iv - half) * base_pix)[..., :, None]                             # node y (..., 4, 1)
        if fg is not None:
            iul, ivl = iu.long()[..., None, :], iv.long()[..., :, None]
            bsel = torch.arange(B, device=dev).view(B, *([1] * (iul.dim() - 1)))
            nu = nu - fg[bsel, 0, ivl, iul]
            nv = nv - fg[bsel, 1, ivl, iul]
        fx, fy = _pm_alpha(nu, nv, *(t[..., None, None] for t in c))           # (..., 4, 4)
        w2 = wv[..., :, None] * wu[..., None, :]
        bx, by = (w2 * fx).sum((-1, -2)), (w2 * fy).sum((-1, -2))
        flat = b_index * (H * W) + iyc[..., :, None] * W + ixc[..., None, :]
        out_x.index_add_(0, flat[ok], (ex - bx)[ok])
        out_y.index_add_(0, flat[ok], (ey - by)[ok])
    return out_x.view(B, H, W), out_y.view(B, H, W)


def _sample(field: torch.Tensor, x: torch.Tensor, y: torch.Tensor, base_pix: float, N: int) -> torch.Tensor:
    """Bicubic samples (B, C, *x.shape[1:]) of a base-grid field (B, C, N, N) at lens-frame positions x, y (B, h, w),
    with border clamping (as the painter interpolates)."""
    half = base_pix * (N - 1) / 2.0
    g = torch.stack([x / half, y / half], -1).to(field.dtype)
    return torch.nn.functional.grid_sample(field, g, mode="bicubic", padding_mode="border", align_corners=True)
