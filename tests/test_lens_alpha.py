"""GPU analytic deflections equal lenstronomy's (D-161)."""

import importlib.util

import numpy as np
import pytest

needed = pytest.mark.skipif(not all(importlib.util.find_spec(m) for m in ("lenstronomy", "torch")),
                            reason="needs the sim and ml extras")


@needed
def test_macro_and_point_masses_match_lenstronomy():
    import torch
    from lenstronomy.LensModel.lens_model import LensModel

    from lenser import lens_alpha as L

    rng = np.random.default_rng(0)
    x = rng.uniform(-3, 3, (1, 30, 30))
    y = rng.uniform(-3, 3, (1, 30, 30))
    x[0, 0, 0], y[0, 0, 0] = 0.0, 0.0           # the singular centre
    for e1, e2, a3, a4 in ((0.1, 0.0, 0.0, 0.0), (-0.25, 0.18, 0.012, -0.02), (0.0, 0.0, 0.0, 0.01)):
        macro = np.array([[1.2, e1, e2, 0.05, -0.03, a3, 0.4, a4, -1.1]])
        names = ["SIE", "SHEAR"]
        kw = [{"theta_E": 1.2, "e1": e1, "e2": e2, "center_x": 0.0, "center_y": 0.0}, {"gamma1": 0.05, "gamma2": -0.03}]
        if a3 or a4:
            names += ["MULTIPOLE", "MULTIPOLE"]
            kw += [{"m": 3, "a_m": a3, "phi_m": 0.4, "center_x": 0.0, "center_y": 0.0},
                   {"m": 4, "a_m": a4, "phi_m": -1.1, "center_x": 0.0, "center_y": 0.0}]
        pm = np.array([[[0.3, -0.2, 0.05], [1.0, 1.1, 0.02], [0.0, 0.0, 0.0]]])
        names_pm = names + ["POINT_MASS", "POINT_MASS"]
        kw_pm = kw + [{"theta_E": 0.05, "center_x": 0.3, "center_y": -0.2}, {"theta_E": 0.02, "center_x": 1.0, "center_y": 1.1}]
        rx, ry = LensModel(names_pm).alpha(x.ravel(), y.ravel(), kw_pm)
        # a round lens (e1 = e2 = 0) sets q = 0.99999999 in both codes; sqrt(1 - q^2) ~ 1e-4 then amplifies rounding
        # differences between numpy's and torch's arctan/arctanh to ~1e-8 relative (1e-8 arcsec: irrelevant)
        rtol = 1e-7 if (e1, e2) == (0.0, 0.0) else 1e-10
        tx, ty = torch.tensor(x), torch.tensor(y)
        ax, ay = L.alpha_macro(tx, ty, torch.tensor(macro))
        bx, by = L.alpha_point_masses(tx, ty, torch.tensor(pm))
        np.testing.assert_allclose((ax + bx).numpy().ravel(), rx, rtol=rtol, atol=1e-12, err_msg=str((e1, e2, a3, a4)))
        np.testing.assert_allclose((ay + by).numpy().ravel(), ry, rtol=rtol, atol=1e-12)


@needed
def test_bicubic_weights_reproduce_grid_sample():
    import torch

    from lenser import lens_alpha as L

    rng = np.random.default_rng(1)
    N, pix = 12, 0.05
    f = torch.tensor(rng.normal(size=(1, 1, N, N)))
    pts = torch.tensor(rng.uniform(-0.3, 0.3, (50, 2)))                  # includes points beyond the outer centres
    half = (N - 1) / 2.0
    ref = torch.nn.functional.grid_sample(f, (pts / (pix * half))[None, None], mode="bicubic", padding_mode="border",
                                          align_corners=True)[0, 0, 0]
    u, v = pts[:, 0] / pix + half, pts[:, 1] / pix + half
    u0, v0 = torch.floor(u), torch.floor(v)
    ia = torch.arange(-1, 3, dtype=f.dtype)
    iu = (u0[:, None] + ia).clamp(0, N - 1).long()
    iv = (v0[:, None] + ia).clamp(0, N - 1).long()
    w = L.bicubic_weights(v - v0)[:, :, None] * L.bicubic_weights(u - u0)[:, None, :]
    got = (w * f[0, 0][iv[:, :, None], iu[:, None, :]]).sum((1, 2))
    np.testing.assert_allclose(got.numpy(), ref.numpy(), rtol=1e-12, atol=1e-14)


@needed
def test_point_mass_window_correction_gives_exact_deflection_inside_window():
    import torch

    from lenser import lens_alpha as L
    from lenser.s3_stream import raymap_theta, subpixel_positions

    N, pix, ss = 30, 0.05, 4
    pm = torch.tensor([[[0.112, -0.231, 0.04], [0.0, 0.0, 0.0], [-0.5, 0.31, 0.02]],
                       [[0.3, 0.3, 0.03], [0.71, -0.7, 0.05], [0.0, 0.0, 0.0]]], dtype=torch.float64)
    shift = torch.tensor([[0.01, -0.02], [0.0, 0.0]], dtype=torch.float64)
    x, y = subpixel_positions(N, pix, ss)
    xg, yg = x[0], y[:, 0]
    gx, gy = raymap_theta(N, pix)
    gx, gy = gx.expand(2, -1, -1), gy.expand(2, -1, -1)
    grid_x, grid_y = L.alpha_point_masses(gx, gy, pm)                     # point masses sampled on the base grid
    xs, ys = x - shift[:, 0, None, None], y - shift[:, 1, None, None]
    half = pix * (N - 1) / 2.0
    g = torch.stack([xs / half, ys / half], -1)
    a = torch.nn.functional.grid_sample(torch.stack([grid_x, grid_y], 1), g, mode="bicubic", padding_mode="border",
                                        align_corners=True)
    cx, cy = L.point_mass_window_correction(xg, yg, shift, pm, pix, N, radius=0.2, chunk=2)
    ex, ey = L.alpha_point_masses(xs, ys, pm)
    hx, hy = a[:, 0] + cx, a[:, 1] + cy
    for b in range(2):
        for (px, py, te) in pm[b].tolist():
            if te == 0:
                continue
            near = (torch.abs(xs[b] - px) <= 0.19) & (torch.abs(ys[b] - py) <= 0.19)
            far = ~near
            # inside the window: exact up to rounding (the other point masses there are only interpolated, so
            # compare a field that has just this one point mass nearby)
            assert torch.abs(hx[b][near] - ex[b][near]).max() < 2e-3 * te
        err = torch.hypot(hx[b] - ex[b], hy[b] - ey[b])
        assert err.max() < 1e-3, err.max()          # everywhere: below 1e-3 arcsec (0.02 base pixel)


def test_needle_lens_is_finite_in_float32_and_matches_lenstronomy():
    """|e| >= 1 (lenstronomy caps it at 0.9999, axis ratio 5e-5): float32 inputs must give finite deflections equal
    to lenstronomy's float64 ones (the bank's priors produce a few such lenses; D-162)."""
    pytest.importorskip("lenstronomy")
    import torch
    from lenstronomy.LensModel.lens_model import LensModel

    from lenser import lens_alpha as L

    x = np.linspace(-3, 3, 121)
    X, Y = np.meshgrid(x, x)
    for e1, e2 in ((1.05, 0.4), (0.0, -1.2), (0.7, 0.69)):
        ax, ay = L.alpha_sie(torch.tensor(X[None], dtype=torch.float32), torch.tensor(Y[None], dtype=torch.float32),
                             torch.tensor([1.1]), torch.tensor([e1]), torch.tensor([e2]))
        assert ax.dtype == torch.float32 and torch.isfinite(ax).all() and torch.isfinite(ay).all()
        rx, ry = LensModel(["SIE"]).alpha(X.astype(np.float32).astype(float), Y.astype(np.float32).astype(float),
                                          [{"theta_E": 1.1, "e1": e1, "e2": e2, "center_x": 0.0, "center_y": 0.0}])
        np.testing.assert_allclose(ax[0].numpy(), rx, rtol=1e-5, atol=1e-5)
        np.testing.assert_allclose(ay[0].numpy(), ry, rtol=1e-5, atol=1e-5)
