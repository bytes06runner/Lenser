"""D-318. Image-only local model comparison at D-307 sites."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_fixed as D
from lenser import arc_curvature as C

PATH = ROOT/'results/p6/s3_arc_curvature_v1.json'


def inputs():
    plan, jobs, seed = D.inputs()
    del plan['relax']
    plan['arms'] = ['base', 'lens', 'light', 'both']
    plan['diagnostic'] = D.file_sha256(D.PATH)
    return plan, jobs, seed


def setup(plan):
    D.B.setup(plan['meta'])


def evaluate(image, site, ref):
    model = D.B.S.model
    x, peak, src, jac, var, masks, fields = D.fit(image, site, ref)
    prior = D.P.precision(model.n, model.cfg['smooth_width'])
    templates = D.P.C.templates(model, x, peak, fields)
    extra = C.column(model, x, peak)
    arms = C.compare(src, jac, prior, extra, masks, image.ravel(), var, templates)
    D.B.D.check(arms['base'], ref['directions'][0]['arms']['high'])
    return dict(site=site, fit=ref['fit'], arms=arms, partners=int(masks[2].sum()),
                column_norm=float(np.linalg.norm(extra/np.sqrt(var))))


def measure(job):
    task, ref = job
    image = D.T.S.A.image_for(task)
    records = []
    for site, old in zip(task[-1], ref['records'], strict=True):
        try:
            records.append(evaluate(image, site, old))
        except Exception as exc:
            records.append(dict(site=site, failure=type(exc).__name__, reason=str(exc)))
    return dict(galaxy=task[1]['galaxy'], scene=task[2], stream=task[3],
                digest=task[4], records=records)


if __name__ == '__main__':
    D.run(*inputs(), PATH, __file__, measure, setup)
