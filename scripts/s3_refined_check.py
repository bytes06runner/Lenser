"""Re-render the observations and check selected maps with double precision optics."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_refined_report as RR, s3_sensitivity_pixels as V
from lenser.halo_scan import halo, TNFW
from lenser.source_grid import hats, negative_gradient
from lenser.refinement import score_pair

R, S = RR.R, V.S


def setup(cfg):
    global fields
    S.setup(cfg)
    scan = cfg['scan']
    hp = halo(S.S.cosmo, scan['mass'], scan['concentration'], scan['truncation'])
    f, profile = S.model.f, TNFW()
    fields = np.array([profile.derivatives(f.x, f.y, center_x=a, center_y=b, **hp)
                       for a, b in R.grid_for(cfg)])


def double_maps(image, fit):
    model = S.model
    state = model.joint.measure(image)
    obs, w, x, initial, _ = model.fit_null(image, state['source_fit']['params'])
    if initial['vector_sha256'] != fit['image_fit'] or x[12] != 0:
        raise ValueError('different null fit')
    u, v, scale, log = model.rays(x, np.zeros_like(fields[0]))
    light = hats(u, v, model.n, model.step) @ x[13:]
    residual = (obs - model.blur @ light) * w
    gx, gy = negative_gradient(u, v, model.n, model.step, x[13:])
    radial = (gx*model.f.x + gy*model.f.y)*scale
    jac = gx[:, None]*model.dx + gy[:, None]*model.dy
    jac[:, 2] = radial*(1+x[11])
    lens = w[:, None]*(model.blur @ np.column_stack([jac, -x[2]*radial*log]))
    source = sparse.diags(w) @ model.blur @ hats(u, v, S.cfg['grid_nodes'], S.cfg['step_arcsec'])
    t = w[:, None]*(model.blur @ (gx[:, None]*fields[:, 0].T + gy[:, None]*fields[:, 1].T))
    a, b, _ = score_pair(residual, t, lens, source*S.cfg['prior_fraction'])
    return dict(old=a, corrected=b)


def check(task):
    row, selected, cuts = task
    data = []
    V.verify_scene(row, data)
    count, error = 0, 0.
    for i, ((_, image), fit) in enumerate(zip(data, row['fits'], strict=True)):
        boundary = any(max(fit[key]) >= cuts[key+'_fine'] for key in ('old', 'corrected'))
        if not (selected or boundary):
            continue
        for key, scores in double_maps(image, fit).items():
            saved, cut = np.array(fit[key]), cuts[key+'_fine']
            np.testing.assert_allclose(scores, saved, atol=1.e-4, rtol=1.e-5)
            # For calibration, a score equal to the cutoff defines that cutoff.
            if (scores.argmax() != saved.argmax() or
                    (saved.max() != cut and (scores.max() > cut) != (saved.max() > cut))):
                raise ValueError((row['galaxy'], i, key, 'different winner or flag'))
            error = max(error, float(np.abs(scores-saved).max()))
        count += 1
    return len(data), count, error


if __name__ == '__main__':
    cfg, run = RR.replay()
    chosen, omitted = S.select(cfg)
    rows = run['rows']
    if chosen != [(r['id'][-1], r['galaxy']) for r in rows] or omitted != run['omitted']:
        raise ValueError('different selection')
    rng = np.random.default_rng(cfg['seed'])
    n = cfg['cal_groups']
    subset = {int(i) for group in (np.arange(n), np.arange(n, len(rows)))
              for i in rng.choice(group, int(np.sqrt(len(group))), replace=False)}
    with ProcessPoolExecutor(3, initializer=setup, initargs=(cfg,)) as pool:
        result = list(pool.map(check, [(r, i in subset, run['cuts']) for i, r in enumerate(rows)]))
    print('Images regenerated, images with double maps', np.sum(result, axis=0)[:2].astype(int))
    print('Maximum absolute score discrepancy', max(e for _, _, e in result))
