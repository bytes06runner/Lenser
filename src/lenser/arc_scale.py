"""Nested position grids with physical truncated halo deflections."""
import numpy as np
from lenstronomy.LensModel.Profiles.tnfw import TNFW
from lenser.halo_scan import halo
from lenser.refinement import nested_grid


def nested(scan, subdivide):
    """Keep old centres as an exact prefix. Wrap angles, never extend radii."""
    radii = np.asarray(scan['radii'], dtype=float)
    n = scan['angles']
    if (not isinstance(subdivide, int) or subdivide < 2 or n < 3 or radii.ndim != 1
            or len(radii) < 2 or not np.isfinite(radii).all()
            or radii[0] <= 0 or np.any(np.diff(radii) <= 0)):
        raise ValueError('invalid search grid')
    return nested_grid(scan, subdivide), n*len(radii)


def fields(model, cosmo, scan, grid, fraction):
    if not 0 < fraction < 1:
        raise ValueError('invalid mass fraction')
    profile = TNFW()
    args = [halo(cosmo, scan['mass']*a, scan['concentration'], scan['truncation'])
            for a in (1., fraction)]
    for key, exponent in [('Rs', 1/3), ('r_trunc', 1/3), ('alpha_Rs', 2/3)]:
        np.testing.assert_allclose(args[1][key]/args[0][key], fraction**exponent, rtol=1.e-6)
    out = np.empty((len(args)*len(grid), 2, model.f.x.size))
    for i, params in enumerate(args):
        for j, (x, y) in enumerate(grid):
            out[i*len(grid)+j] = profile.derivatives(
                model.f.x, model.f.y, center_x=x, center_y=y, **params)
    np.testing.assert_array_equal(out[:len(model.fields)], model.fields)
    return out


def searches(maps, count):
    """One spatial map per search. Pooled search maximizes over both masses."""
    m = np.asarray(maps)
    if m.ndim < 2 or m.shape[-2] != 2 or not 0 < count < m.shape[-1] or not np.isfinite(m).all():
        raise ValueError('incomplete maps')
    return {name+'_'+resolution: z[..., :end] for name, z in
            [('reference', m[..., 0, :]), ('small', m[..., 1, :]), ('both', m.max(-2))]
            for resolution, end in [('coarse', count), ('fine', m.shape[-1])]}
