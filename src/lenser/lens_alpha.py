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

import torch

S_SCALE = 1e-10
POINT_MASS_RMIN = 1e-25


def _col(t: torch.Tensor) -> torch.Tensor:
    return t.reshape(-1, 1, 1)


def alpha_sie(x, y, theta_E, e1, e2):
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
