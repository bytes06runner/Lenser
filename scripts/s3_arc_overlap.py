"""D-320. Recover sufficient products for the D-319 conditional update."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_update as L
from lenser import arc_overlap as O
D,M = L.D,L.M
PATH = ROOT/'results/p6/s3_arc_overlap_v1.json'


def inputs():
    plan,jobs,seed,joint = L.inputs()
    doc = D.read_results(L.PATH)
    list(L.R.records(plan,jobs,doc,L.__file__,seed))
    plan['rank_one'] = D.file_sha256(L.PATH)
    plan['columns'] = ['observed','smooth','signal','noise','large','small','lens']
    old = list(zip(doc['results']['rows'],joint,strict=True))
    return plan,jobs,seed,old


def check(arms,ref,joint):
    for k,alt in [('base','lens'),('light','both')]:
        O.verify(arms[k],ref['arms'][k],[joint['arms'][name]['loss'] for name in (k,alt)])


def evaluate(image,cols,site,ref,old,joint):
    m = D.B.S.model
    x,peak,src,jac,var,masks,fields = D.fit(image,site,ref)
    prior = D.P.precision(m.n,m.cfg['smooth_width'])
    data = np.column_stack([cols,D.P.C.templates(m,x,peak,fields)])
    extra = M.C.column(m,x,peak)
    arms = {k:O.products(src,jac,reg,extra,masks,data,var)
            for k,reg in [('base',prior),('light',M.C.curvature(prior))]}
    check(arms,old,joint)
    return dict(site=site,fit=ref['fit'],arms=arms)


def measure(item):
    (task,ref),(old,joint) = item
    image,cols,_ = D.scene(task)
    records = []
    for site,r,z,q in zip(task[-1],ref['records'],old['records'],joint['records'],strict=True):
        try:
            records.append(evaluate(image,cols,site,r,z,q))
        except Exception as exc:
            records.append(dict(site=site,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=task[1]['galaxy'],scene=task[2],stream=task[3],digest=task[4],records=records)


if __name__=='__main__':
    plan,jobs,seed,old = inputs()
    D.run(plan,list(zip(jobs,old,strict=True)),seed,PATH,__file__,measure,M.setup)
