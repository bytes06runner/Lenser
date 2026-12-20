"""D-325. Signed contributions to D-322 joint_base on selected development disks."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_neighborhood as M, s3_arc_fixed_report as R
from lenser import arc_overlap as O
D = M.D


def inputs():
    plan,jobs,seed,parents = M.inputs()
    doc = D.read_results(M.PATH)
    records = list(R.records(plan,jobs,doc,M.__file__,seed))
    expected = {tuple(x['key']):x['group'] for x in parents}
    prev = D.read_results(M.E.R.A.PATH)['results']['rows']
    originals = {(r['galaxy'],z['site'],r['scene'],r['stream']):z['arms']['base']
                 for r in prev for z in r['records']}
    selected = {}
    for key,group,z,old in records:
        if expected[key]!=group:
            raise ValueError('changed selection')
        if group=='near':
            g,p,j,s = key
            selected.setdefault((g,j,s),[]).append((p,z,old,originals[key]))
    items = [(t,selected[(t[1]['galaxy'],t[2],t[3])]) for t,_ in jobs
             if (t[1]['galaxy'],t[2],t[3]) in selected]
    if not items or len(items)!=len(selected):
        raise ValueError('missing exposure')
    plan['positions'] = D.file_sha256(M.PATH)
    plan['products'] = D.file_sha256(M.E.R.A.PATH)
    return plan,items,seed


def decompose(gram):
    if gram.shape[0]!=gram.shape[1] or gram.shape[0]<6:
        raise ValueError('missing template')
    t = slice(4,-1)
    cost = -.5*np.diag(gram)[t]
    cols = np.column_stack([gram[1:4,t].T,cost])
    np.testing.assert_allclose(cols.sum(1),gram[0,t]+cost,atol=1.e-7,rtol=1.e-7)
    return cols


def evaluate(image,cols,p,old,ref,original):
    model = D.B.S.model
    x,peak,src,jac,var,masks,_ = D.fit(image,p,ref)
    prior = D.P.precision(model.n,model.cfg['smooth_width'])
    ids = M.N.centers(D.B.grid,p,D.B.settings['meta']['base']['config']['localization'])
    np.testing.assert_array_equal(ids,old['locations'])
    fields = D.B.bank[ids+len(D.B.grid)]
    data = np.column_stack([cols,D.P.C.templates(model,x,peak,fields)])
    extra = M.M.C.column(model,x,peak)
    v = O.products(src,jac,prior,extra,masks,data,var)
    terms = {}
    for name in ('exterior','target'):
        gram = np.array(v[name])
        pick = [0,1,2,3,4,-1]
        indices = [0,1,2,3,5,6]
        np.testing.assert_allclose(gram[np.ix_(pick,pick)],np.array(original[name])[np.ix_(indices,indices)],
                                   atol=1.e-7,rtol=1.e-7)
        terms[name] = decompose(gram)
    scores = old['arms']['base']['per_center']
    for name,mat in [('base',terms['target']),('joint_base',terms['target']+terms['exterior'])]:
        np.testing.assert_allclose(mat.sum(1),np.array(scores[name])[:,1],atol=1.e-7,rtol=1.e-7)
    return dict(site=p,locations=ids.tolist(),terms={k:v.tolist() for k,v in terms.items()})


def measure(item):
    task,sites = item
    image,cols,_ = D.scene(task)
    records = []
    for site in sites:
        try:
            records.append(evaluate(image,cols,*site))
        except Exception as exc:
            records.append(dict(site=site[0],failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=task[1]['galaxy'],scene=task[2],stream=task[3],digest=task[4],records=records)


PATH = ROOT/'results/p6/s3_arc_preference_v1.json'
if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,M.setup)
