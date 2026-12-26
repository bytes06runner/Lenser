"""D-420. Separate the fitted measurement, conditional source and lens terms."""
import argparse
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.linalg import solve_triangular

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_covariance as A
from scripts import s3_arc_lens_factors_report as P

G, D = P.G, P.D
CODES = tuple(map(''.join,product('IC',repeat=len(A.BLOCKS))))


def path(batch):
    if batch not in range(2*len(P.PAIRS)):
        raise ValueError('unknown batch')
    return ROOT/f'results/p6/s3_arc_lens_blocks_v1_{batch}.json'


def parent(batch):
    src = G.path(batch)
    sha = D.file_sha256(src)
    if sha!=D.B.D.committed_sha(P.PIN,str(src.relative_to(ROOT))):
        raise ValueError('changed D-419')
    doc = D.read_results(src)
    if not doc['results']['complete'] or doc['provenance']['git_commit']!=P.PRODUCER:
        raise ValueError('bad D-419 provenance')
    extra = dict(parent419=sha,batch420=batch,blocks420=list(A.BLOCKS),
                 codes420=list(CODES),order420='template followed by M S L')
    return doc,extra


def inputs(batch):
    doc,extra = parent(batch)
    cfg,jobs,seed = G.inputs(batch)
    if D.B.D.archive(doc,G.__file__,seed)!=cfg:
        raise ValueError('wrong configuration')
    return dict(cfg,**extra),list(zip(jobs,doc['results']['rows'],strict=True)),seed


def restore(scene,name,k):
    fit,_,_,_ = G.U.restore(scene,name,k)
    e,h = scene[2:4]
    op,cov = fit['models']['Cubic']
    bank = fit['bank']
    blocks,info = A.split(cov,fit['within']['Cubic'],fit['variance'])
    return dict(mu=fit['mu'],template=bank[h]-op@bank[e],cov=cov,blocks=blocks,info=info)


def project(fits,base,signal):
    if set(fits)!={'C','I'}:
        raise ValueError('unmatched fits')
    parts = np.column_stack([base-fits['C']['mu'],base-fits['I']['mu'],signal])
    if not np.isfinite(parts).all():
        raise ValueError('invalid light')
    cells,conditions = {},{}
    for code in CODES:
        cov = sum(fits[c]['blocks'][i] for i,c in enumerate(code))
        if len(set(code))==1:
            P.R.P.S.close(cov,fits[code[0]]['cov'])
            cov = fits[code[0]]['cov']
        if not np.isfinite(cov).all():
            raise ValueError('nonfinite total')
        lower = np.linalg.cholesky(cov)
        P.R.P.S.close(lower@lower.T,cov)
        eig = np.linalg.eigvalsh(cov)
        if eig[0]<=0 or not np.isfinite(eig[-1]/eig[0]):
            raise ValueError('invalid spectrum')
        conditions[code] = float(eig[-1]/eig[0])
        y = solve_triangular(lower,parts,lower=True)
        for t,f in fits.items():
            template = f['template']
            wt = np.linalg.solve(cov,template)
            x = solve_triangular(lower,template,lower=True)
            q = (wt.T@parts).T
            energy = (x*x).sum(axis=0)
            if not np.isfinite(q).all() or not np.isfinite(energy).all() or (energy<=0).any():
                raise ValueError('invalid normalization')
            P.R.P.S.close(q,(x.T@y).T)
            P.R.P.S.close(energy,(wt*template).sum(axis=0))
            cells[t+code] = dict(q=q.tolist(),energy=energy.tolist())
    return cells,conditions


def measure(job):
    (ref,name,jobs),row = job
    prev, = row['records']
    data = [G.U.scene(j) for j in jobs]
    a,mean,e,h,*_ = data[0]
    b,inj,ei,hi,*_ = data[1]
    if (ref['site']!=prev['site'] or ref['site']!=f"{row['galaxy']}/{a['site']}"
            or any(a[k]!=b[k] for k in ('identity','smooth','image_id','site'))
            or any(a[k]!=ref[k] for k in ('identity','smooth'))):
        raise ValueError('wrong scene')
    for x,y in ((e,ei),(h,hi),(mean[:,1],inj[:,1])):
        np.testing.assert_array_equal(x,y)
    np.testing.assert_array_equal(mean[:,2],0.)
    out = []
    for k,(u,v,old) in enumerate(zip(a['streams'][name],b['streams'][name],
                                       prev['exposures'],strict=True)):
        if any(u[z]!=v[z] or u[z]!=old[z] for z in ('key','normals')):
            raise ValueError('incorrect draw')
        fits = {s:restore(d,name,k) for s,d in zip('CI',data,strict=True)}
        cells,conditions = project(fits,mean[h,1],inj[h,2])
        for t,w in G.CELLS:
            D.B.D.check(cells[t+w*3],old['cells'][t+w])
        delta = abs(fits['C']['blocks'][0]-fits['I']['blocks'][0]).max()
        P.R.close(delta,old['variance_max_difference'])
        out.append(dict(key=u['key'],normals=u['normals'],cells=cells,conditions=conditions,
                        checks={c:f['info'] for c,f in fits.items()}))
        print(prev['site'],name,k,'checked',flush=True)
    return dict(galaxy=row['galaxy'],records=[dict(site=prev['site'],exposures=out)])


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('batch',type=int)
    batch = parser.parse_args().batch
    dest = path(batch)
    if dest.exists():
        raise FileExistsError(dest)
    D.run(*inputs(batch),dest,__file__,measure,G.X.A.H.E.R.setup)
