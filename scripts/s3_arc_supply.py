"""D-368. Supply simulator rays or source light on the D-367 controls only."""
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular
from lenstronomy.LightModel.light_model import LightModel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_anchor as A, s3_arc_anchor_report as V
from lenser.source_grid import hats

D, F, R = A.D, A.F, A.E.R
L = R.L
PATH = ROOT/'results/p6/s3_arc_supply_v1.json'
ARMS = ('native', 'padded', 'rays', 'centered', 'light', 'both', 'interaction')


def inputs():
    plan, jobs, seed = A.inputs()
    doc = D.read_results(A.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc, A.__file__, seed) != plan:
        raise ValueError('invalid D-367')
    work = []
    for (pair, native), row in zip(jobs, doc['results']['rows'], strict=True):
        ref, = row['records']
        V.summary(ref, native)
        if row['galaxy'] != pair[0][0][0][1]['galaxy']:
            raise ValueError('wrong galaxy')
        work.append((pair, native, ref))
    plan.update(anchor_sha256=D.file_sha256(A.PATH), substitutions=list(ARMS),
                comparison='native geometry per anchor, control mean, frozen projections')
    return plan, work, seed


def support(blur, keep, held):
    if (not keep.any() or not held.any() or (keep & held).any()
            or np.any(blur[held] @ (np.asarray(blur[keep].sum(0)).ravel() > 0))):
        raise ValueError('overlapping or empty padded support')


def solve(design, state):
    e, h, mu = state['keep'], state['held'], state['mean']
    # The independent coefficient solve in A.light also checks this single RHS.
    op = A.light(design, state['prior'], e, h, state['var'], mu, np.empty((0,e.sum())))
    return op @ mu[e]


def continuous(uv, origin, light, blur, scale):
    return (blur @ light(uv[0]+origin[0], uv[1]+origin[1])) * scale


def predictions(s):
    model = D.B.S.model
    e, h = s['keep'], s['held']
    support(L.blur, e, h)
    x, parts, mu = s['x'], s['parts'], s['mean']
    uv, counts, _ = L.rays(parts, model, x)
    center = [parts.src_kw[0][k] for k in ('center_x','center_y')]
    brightness = LightModel(parts.src_list)
    scale = D.B.S.sim.s.pix_scale**2 * parts.exp_time

    def render(key, origin):
        return continuous(uv[key], origin,
                          lambda u,v: brightness.surface_brightness(u,v,parts.src_kw),
                          L.blur, scale)

    both = render('translated', x[:2])
    for v in (counts, both, render('exact', center)):
        np.testing.assert_allclose(v, mu, rtol=1e-7, atol=1e-6, equal_nan=False)
    values = [solve(s['source'], s)]
    for key in ('fitted', 'translated', 'exact'):
        design = (L.blur @ hats(*uv[key], model.n, model.step)).tocsr()*s['peak']
        values.append(solve(design, s))
    values.extend([render('fitted', x[:2])[h], both[h]])
    return np.stack(values)


def contrasts(values, mu, sd, states, ref, idx):
    if (values.shape != (len(ARMS)-1, len(mu)) or not np.all(sd > 0)
            or not np.isfinite(values).all() or len(states) != 2):
        raise ValueError('invalid substitution')
    r = (mu-values)/sd
    F.close(r[0], ref['bias'][idx])
    delta = r[5]-r[2]-r[4]+r[1]
    rows = np.vstack([r,delta])
    banks = []
    for s, old in zip(states, ref['banks'], strict=True):
        t = s['templates']
        w = solve_triangular(s['lower'], (rows*sd).T, lower=True).T
        proj = w @ (t[:,1:]-t[:,:1])
        F.close(proj[0], old['bias'][idx])
        F.close(proj[-1], proj[5]-proj[2]-proj[4]+proj[1])
        banks.append(proj.tolist())
    return dict(pixel=rows.tolist(), banks=banks)


def measure(job):
    pair, native, ref = job
    states = [A.M.frozen(item, with_design=True) for item in pair]
    F.matched(*states)
    D.B.D.check([s['state'] for s in states],native['states'])
    a = states[0]
    e, h, mu = a['keep'], a['held'], a['mean']
    if (A.M.digest(e,h) != native['support'] or A.M.digest(mu) != native['mean']
            or A.M.digest(a['grid']) != native['grid'] or a['optics'] != native['optics']):
        raise ValueError('changed reference')
    sd = np.sqrt(abs(mu[h])+a['sky']**2)
    anchors = [contrasts(predictions(s), mu[h], sd, states, ref['anchors'][i], i)
               for i,s in enumerate(states)]
    z = dict(site=ref['site'], digests=ref['digests'], anchors=anchors)
    return dict(galaxy=pair[0][0][0][1]['galaxy'],records=[z])


if __name__ == '__main__':
    D.run(*inputs(), PATH, __file__, measure, R.setup)
