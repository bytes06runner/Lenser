"""D-322. Re-evaluate nearby physical templates on each fixed D-307 disk."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_curvature as M, s3_arc_evidence as E
from lenser import arc_neighborhood as N
D = M.D
PATH = ROOT/'results/p6/s3_arc_neighborhood_v1.json'


def inputs():
    plan,jobs,seed = M.inputs()
    doc = D.read_results(E.PATH)
    parent = D.B.D.archive(doc,E.__file__,seed)
    if (any(parent[k]!=v for k,v in plan.items())
            or parent['overlap']!=D.file_sha256(E.R.A.PATH)):
        raise ValueError('wrong parent')
    plan['center'] = D.file_sha256(E.PATH)
    plan['radius'] = plan['meta']['meta']['base']['config']['localization']
    plan['weight'] = 'uniform discrete within radius'
    return plan,jobs,seed,doc['results']['rows']


def setup(plan):
    M.setup(plan)
    global radius
    radius = plan['radius']


def evaluate(image,site,ref,center):
    m = D.B.S.model
    x,peak,src,jac,var,masks,_ = D.fit(image,site,ref)
    prior = D.P.precision(m.n,m.cfg['smooth_width'])
    sites = N.centers(D.B.grid,site,radius)
    bank = D.B.bank[np.column_stack([sites, sites+len(D.B.grid)]).ravel()]
    templates = D.P.C.templates(m,x,peak,bank)
    extra = M.C.column(m,x,peak)
    out = N.evaluate(src,jac,prior,extra,masks,image.ravel(),var,templates)
    for name,v in out['per_center'].items():
        D.B.D.check(v[0],center['scores'][name])
    D.B.D.check(out['loss'],center['loss'])
    return dict(site=site,fit=ref['fit'],locations=sites.tolist(),arms=dict(base=out))


def measure(job):
    (task,ref),baseline = job
    image = D.T.S.A.image_for(task)
    records = []
    for site,old,c in zip(task[-1],ref['records'],baseline,strict=True):
        try:
            records.append(evaluate(image,site,old,c))
        except Exception as exc:
            records.append(dict(site=site,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=task[1]['galaxy'],scene=task[2],stream=task[3],digest=task[4],records=records)


if __name__=='__main__':
    plan,jobs,seed,rows = inputs()
    old = iter(rows)
    items = []
    for job in jobs:
        _,src,j,s,_,sites = job[0]
        baseline = []
        for site in sites:
            r = next(old)
            if r['key']!=[src['galaxy'],site,j,s]:
                raise ValueError('wrong disk')
            baseline.append(r['arms']['base'])
        items.append((job,baseline))
    if next(old,None) is not None:
        raise ValueError('extra record')
    D.run(plan,items,seed,PATH,__file__,measure,setup)
