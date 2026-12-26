"""D-419. Cross scene-specific joint templates with both fitted covariances."""
import argparse
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_cross_report as R

C, D = R.C, R.D
U, X = C.U, C.X
CELLS = ('II','CI','IC','CC')  # template, covariance


def path(batch):
    if batch not in range(2*len(C.PAIRS)):
        raise ValueError('unknown batch')
    return ROOT/f'results/p6/s3_arc_lens_factors_v1_{batch}.json'


def config(batch):
    src = C.path(batch)
    sha = D.file_sha256(src)
    if sha != D.B.D.committed_sha(R.PIN,str(src.relative_to(ROOT))):
        raise ValueError('changed D-414 input')
    return dict(parent414=sha, cells419=list(CELLS), batch419=batch,
                contrasts419='template, covariance. Both predictions and direct signal')


def inputs(batch):
    extra = config(batch)
    doc = D.read_results(C.path(batch))
    cfg, jobs, seed = U.inputs(batch//len(C.PAIRS))
    parent = D.B.D.archive(doc,C.__file__,seed)
    if (parent!=dict(cfg,**C.additions(batch)) or not doc['results']['complete']
            or doc['provenance']['git_commit']!=R.PRODUCER):
        raise ValueError('wrong parent')
    index = {}
    for job in jobs:
        row = job[1]
        rec, = row['records']
        key = f"{row['galaxy']}/{rec['site']}",row['scene']
        if key in index:
            raise ValueError('duplicate scene')
        index[key] = job
    work = []
    for row in doc['results']['rows']:
        ref, = row['records']
        work.append((ref,parent['pair414'],[index.pop((ref['site'],i)) for i in (0,1)]))
    if index:
        raise ValueError('missing scenes')
    return dict(parent,**extra),work,seed


def restore(scene,name,k):
    fit,_,_,_ = U.restore(scene,name,k)
    e,h = scene[2:4]
    op,cov = fit['models']['Cubic']
    bank = fit['bank']
    return fit['mu'],bank[h]-op@bank[e],cov,fit['variance']


def project(fits,base,signal):
    if len(fits)!=2 or not np.isfinite([base,signal]).all():
        raise ValueError('invalid matched data')
    by_scene = dict(zip('CI',fits,strict=True))
    parts = np.column_stack([base-fits[0][0],base-fits[1][0],signal])
    cells = {}
    for t,w in CELLS:
        template,cov = by_scene[t][1],by_scene[w][2]
        if (not np.isfinite(cov).all() or not np.isfinite(template).all()
                or not np.isfinite(parts).all() or not np.allclose(cov,cov.T,rtol=1e-7,atol=1e-7)):
            raise ValueError('invalid filter')
        q = (np.linalg.solve(cov,template).T@parts).T
        for col,projection in zip(parts.T,q,strict=True):
            check,energy = X.E.project(template,cov,col)
            R.P.S.close(check,projection)
        cells[t+w] = dict(q=q.tolist(),energy=energy.tolist())
    return cells


def measure(job):
    ref,name,jobs = job
    data = [U.scene(j) for j in jobs]
    a,mean,e,h,*_ = data[0]
    b,inj,ei,hi,*_ = data[1]
    galaxy = jobs[0][1]['galaxy']
    if (any(a[k]!=b[k] for k in ('identity','smooth','image_id','site'))
            or ref['site']!=f"{galaxy}/{a['site']}"
            or any(a[k]!=ref[k] for k in ('identity','smooth'))):
        raise ValueError('mismatched scenes')
    for x,y in ((e,ei),(h,hi),(mean[:,1],inj[:,1])):
        np.testing.assert_array_equal(x,y)
    np.testing.assert_array_equal(mean[:,2],0.)
    out = []
    for k,(u,v,old) in enumerate(zip(a['streams'][name],b['streams'][name],
                                       ref['exposures'],strict=True)):
        if any(u[z]!=v[z] or u[z]!=old[z] for z in ('key','normals')):
            raise ValueError('incorrect draw')
        fits = [restore(d,name,k) for d in data]
        cells = project(fits,mean[h,1],inj[h,2])
        for code,f in zip(('CC','II'),old['filters'],strict=True):
            for field,value in cells[code].items():
                D.B.D.check(value,f['joint'][field])
        var = np.array([f[3] for f in fits])
        if not np.isfinite(var).all() or not (var>0).all():
            raise ValueError('invalid variance')
        out.append(dict(key=u['key'],normals=u['normals'],cells=cells,
                        variance_max_difference=float(abs(var[0]-var[1]).max())))
        print(ref['site'],name,k,'checked',flush=True)
    return dict(galaxy=galaxy,records=[dict(site=ref['site'],exposures=out)])


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('batch',type=int)
    batch = parser.parse_args().batch
    dest = path(batch)
    if dest.exists():
        raise FileExistsError(dest)
    D.run(*inputs(batch),dest,__file__,measure,X.A.H.E.R.setup)
