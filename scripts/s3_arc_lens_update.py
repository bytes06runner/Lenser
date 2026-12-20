"""D-319. Check the D-318 update by independent elimination."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_curvature as M, s3_arc_fixed_report as R
from lenser import arc_lens_update as U

D = M.D
PATH = ROOT/'results/p6/s3_arc_lens_update_v1.json'


def inputs():
    plan,jobs,seed = M.inputs()
    old = D.read_results(M.PATH)
    list(R.records(plan,jobs,old,M.__file__,seed))
    plan['joint'] = D.file_sha256(M.PATH)
    return plan,jobs,seed,old['results']['rows']


def evaluate(image, cols, site, ref, expected):
    model = D.B.S.model
    x,peak,src,jac,var,masks,fields = D.fit(image,site,ref)
    prior = D.P.precision(model.n,model.cfg['smooth_width'])
    templates = D.P.C.templates(model,x,peak,fields)
    data = np.column_stack([cols,templates])
    extra = M.C.column(model,x,peak)
    arms = {}
    for base,changed,reg in [('base','lens',prior),('light','both',M.C.curvature(prior))]:
        z = U.account(src,jac,reg,extra,masks,data,var)
        for key,arm in [('before',base),('after',changed)]:
            old = expected['arms'][arm]
            for actual,want in [(z[key]['score'],old['scores']),(-2*np.array(z[key]['cost']),old['energy'])]:
                np.testing.assert_allclose(actual,want,atol=1.e-7,rtol=1.e-7)
        arms[base] = z
    return dict(site=site,fit=ref['fit'],arms=arms)


def measure(item):
    (task,ref),old = item
    image,cols,_ = D.scene(task)
    records = []
    for site,r,z in zip(task[-1],ref['records'],old['records'],strict=True):
        try:
            records.append(evaluate(image,cols,site,r,z))
        except Exception as exc:
            records.append(dict(site=site,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=task[1]['galaxy'],scene=task[2],stream=task[3],digest=task[4],records=records)


if __name__=='__main__':
    plan,jobs,seed,rows = inputs()
    D.run(plan,list(zip(jobs,rows,strict=True)),seed,PATH,__file__,measure,M.setup)
