"""D-424. Recover signal energy in each unchanged D-420 fitted metric."""
import argparse
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_blocks_report as W

G,D = W.G,W.D


def path(batch):
    if batch not in range(2*len(W.P.PAIRS)):
        raise ValueError('unknown batch')
    return ROOT/f'results/p6/s3_arc_lens_norm_v1_{batch}.json'


def parent(batch):
    src = G.path(batch)
    sha = D.file_sha256(src)
    if sha!=D.B.D.committed_sha(W.PIN,str(src.relative_to(ROOT))):
        raise ValueError('changed parent')
    doc = D.read_results(src)
    if not doc['results']['complete'] or doc['provenance']['git_commit']!=W.PRODUCER:
        raise ValueError('wrong parent')
    return doc,dict(parent420=sha,batch424=batch,power424='direct hidden injection per fitted metric')


def inputs(batch):
    doc,extra = parent(batch)
    cfg,jobs,seed = G.inputs(batch)
    if D.B.D.archive(doc,G.__file__,seed)!=cfg:
        raise ValueError('changed D-420 config')
    return dict(cfg,**extra),list(zip(jobs,doc['results']['rows'],strict=True)),seed


def power(cov,h,templates,cells):
    lower = np.linalg.cholesky(cov)
    v = solve_triangular(lower,h,lower=True)
    d = float(v@v)
    if not np.isfinite(d) or d<=0 or set(templates)!=set(cells):
        raise ValueError('invalid signal or cells')
    W.R.P.S.close(d,h@np.linalg.solve(cov,h))
    for key,t in templates.items():
        q = np.asarray(cells[key]['q'][2])
        e = np.asarray(cells[key]['energy'])
        if not np.isfinite(e).all() or (e<=0).any():
            raise ValueError('invalid template energy')
        cosine = q/np.sqrt(e*d)
        if not np.isfinite(cosine).all() or (abs(cosine)>1+1e-10).any():
            raise ValueError('inconsistent overlap')
        w = solve_triangular(lower,t,lower=True)
        W.R.close(cosine,(w/np.linalg.norm(w,axis=0)).T@(v/np.sqrt(d)))
    return d


def measure(item):
    ((ref,name,jobs),previous),row = item
    old, = row['records']
    prev, = previous['records']
    data = [G.G.U.scene(j) for j in jobs]
    a,mean,e,h,*_ = data[0]
    b,inj,ei,hi,*_ = data[1]
    if (row['galaxy']!=previous['galaxy'] or old['site']!=prev['site']
            or ref['site']!=old['site'] or old['site']!=f"{row['galaxy']}/{a['site']}"
            or any(a[k]!=b[k] for k in ('identity','smooth','image_id','site'))
            or any(a[k]!=ref[k] for k in ('identity','smooth'))):
        raise ValueError('changed twins')
    for x,y in ((e,ei),(h,hi),(mean[:,1],inj[:,1])):
        np.testing.assert_array_equal(x,y)
    np.testing.assert_array_equal(mean[:,2],0.)
    out = []
    for k,(u,v,target) in enumerate(zip(a['streams'][name],b['streams'][name],
                                        old['exposures'],strict=True)):
        if any(u[z]!=v[z] or u[z]!=target[z] for z in ('key','normals')):
            raise ValueError('changed draw')
        fits = {s:G.restore(d,name,k) for s,d in zip('CI',data,strict=True)}
        cells,conditions = G.project(fits,mean[h,1],inj[h,2])
        D.B.D.check(cells,target['cells'])
        D.B.D.check(conditions,target['conditions'])
        D.B.D.check({s:f['info'] for s,f in fits.items()},target['checks'])
        templates = {s:f['template'] for s,f in fits.items()}
        powers = {}
        for code in G.CODES:
            cov = sum(fits[c]['blocks'][i] for i,c in enumerate(code))
            if len(set(code))==1:
                W.R.P.S.close(cov,fits[code[0]]['cov'])
                cov = fits[code[0]]['cov']
            powers[code] = power(cov,inj[h,2],templates,
                                 {s:target['cells'][s+code] for s in templates})
        out.append(dict(key=u['key'],normals=u['normals'],power=powers))
        print(old['site'],name,k,'checked',flush=True)
    return dict(galaxy=row['galaxy'],records=[dict(site=old['site'],exposures=out)])


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('batch',type=int)
    batch = parser.parse_args().batch
    dest = path(batch)
    if dest.exists():
        raise FileExistsError(dest)
    D.run(*inputs(batch),dest,__file__,measure,G.G.X.A.H.E.R.setup)
