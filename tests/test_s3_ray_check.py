import numpy as np
import torch

from scripts import s3_ray_check as R


def test_direct_shift_applies_to_deflection_only():
    class Lens:
        def ray_shooting(self, x, y, kwargs):
            return .5*x, .3*y
    x, y = R.S.subpixel_positions(4, .12, 4, dtype=torch.float32)
    dx, dy = .023, -.076
    bx, by = R.direct_rays(Lens(), {}, x, y, torch.tensor([[dx, dy]]))
    torch.testing.assert_close(bx[0], .5*x + .5*dx)
    torch.testing.assert_close(by[0], .3*y + .7*dy)


def test_margin_uses_two_differences():
    z = np.zeros((2, 2, 3, 3))
    z[:, 0, :, 0] = 2
    z[:, 1, :, 0] = 1
    z[1, 1, 0, 1] = -2
    assert R.compare(z)['sign_changed'] == [True, False, False]
    assert R.compare(z)['abs_difference'] == [2, 0, 0]


def test_ray_check_excludes_changed_lenses_and_poisson():
    x = np.array([0., .009, .212])
    assert R.map_check(x.astype(np.float16), x, True)['matches']
    assert not R.map_check(x, x + .01, True)['matches']
    take = R.choose(dict(pixel_scale=np.array([.08, .15, .11, .12, .14]),
                         double_poisson=np.array([False, True, False, False, False])))
    assert take.tolist() == [2, 3]
