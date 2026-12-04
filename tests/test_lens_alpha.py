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
