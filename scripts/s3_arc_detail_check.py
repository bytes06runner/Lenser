"""D-433. Refit the first archived example twice with every non-fit count replaced."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_detail_report as R

J = R.J


def check():
    cfg,jobs,_ = J.inputs(0)
    J.setup(cfg)
    m = J.D.B.S.model
    a,e,h,light,spec = J.restore(jobs[0],m)
    f,left,right,axis = J.A.layout(m,e,h,cfg['detail433'])
    image,ident = J.X.observation(light,m.f.sky,a['image_id'],spec,0,0)
    crop = J.D.B.A.crop(image,m.f.n).ravel()
    ref = J.D.read_results(J.path(0))['results']['rows'][0]['records'][0]
    sample = ref['draws'][0]
    if ref['axis']!=axis or any(sample['identity'][k]!=v for k,v in ident.items()):
        raise ValueError('wrong draw')
    ids = np.r_[np.flatnonzero(left),np.flatnonzero(right)]
    n = int(left.sum())
    def run(array):
        return J.fit(m,J.E.visible(array,f),f,ids,n,cfg['detail433'])
    first = run(crop)
    second = run(np.where(f,crop,np.nan))
    for x,y in zip(first[:-1],second[:-1],strict=True):
        np.testing.assert_array_equal(x,y)
    if first[-1]!=second[-1] or first[-1]['fit']!=sample['fit']:
        raise ValueError('changed fit')
    mu,k,b,hits,_ = first
    r = crop[ids]-mu
    cov = b@b.T
    block = cov.copy()
    block[:n,n:] = 0
    block[n:,:n] = 0
    def deviance(w,v):
        spectrum = np.linalg.eigvalsh(w)
        if not np.isfinite(spectrum).all() or spectrum.min()<=0:
            raise ValueError('bad spectrum')
        logdet = np.log(spectrum).sum()
        diag = np.abs(np.diag(np.linalg.qr(w,mode='r')))
        if not np.isfinite(diag).all() or diag.min()<=0:
            raise ValueError('bad QR')
        np.testing.assert_allclose(logdet,np.log(diag).sum(),rtol=1e-9,atol=1e-8)
        return v@np.linalg.solve(w,v)+logdet+len(v)*np.log(2*np.pi)
    for name,w in [('Shared',k+cov),('Unshared',k+block),('Native',k)]:
        prec = np.linalg.inv(w)
        for i,(t,v) in enumerate([(slice(None,n),slice(n,None)),(slice(n,None),slice(None,n))]):
            predicted = -np.linalg.solve(prec[v,v],prec[v,t]@r[t])
            mse = np.mean((r[v]-predicted)**2)
            nll = (deviance(w,r)-deviance(w[t,t],r[t]))/(2*len(r[v]))
            if not np.isfinite([mse,nll]).all():
                raise ValueError('nonfinite score')
            np.testing.assert_allclose([mse,nll],sample['folds'][i]['risk'][name],rtol=1e-7,atol=1e-7)
    print('Masked refits identical. Independent conditional scores match.')


if __name__=='__main__':
    R.read()
    check()
