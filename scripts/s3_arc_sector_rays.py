"""D-334. How much source coverage do opposite windows share?"""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_release as R

D,S,P = R.D,R.S,R.P
PATH = ROOT/'results/p6/s3_arc_sector_rays_v1.json'


def inputs():
    plan,pairs,seed = R.inputs()
    del plan['release'],plan['weights'],plan['reference']
    plan['overlap'] = 'per pair, nominal ray mass including off-grid loss'
    return plan,[pair[j] for pair in pairs for j in (0,1)],seed


def overlap(a,b):
    x,y = np.array([a,b],dtype=float)
    if (x.ndim!=2 or x.shape[0]!=2 or not np.isfinite([x,y]).all()
            or np.any(x<0) or np.any(y<0) or max(x.sum(),y.sum())>1+1.e-8):
        raise ValueError('invalid masses')
    def common(u,v):
        return float(min(1.,np.minimum(u,v).sum()))
    return dict(reverse=common(x,y[::-1]),same=common(x,y),
                any_parity=common(x.sum(0),y.sum(0)),support=[float(x.sum()),float(y.sum())])


def trace(m,image,p,z,ref):
    cfg = D.B.settings
    args = m,D.B.grid[p],cfg['widths'],cfg['axes']
    _,sectors,_ = S.layout(*args)
    e = D.P.aperture(*args)[0]
    if np.flatnonzero(e).tolist()!=ref['masks'][0]:
        raise ValueError('changed exterior')
    out = []
    for j,old in zip(range(2),z['restored'],strict=True):
        groups = sectors[j::2]
        keep = P.pair_layout(m,e,groups)
        mask = keep.reshape(image.shape)
        if old['kept']!=keep.sum() or [f['held'] for f in old['folds']]!=[np.flatnonzero(v).tolist() for v in groups]:
            raise ValueError('changed windows')
        x,peak,info = S.C.patch_prediction.fit(m,np.where(mask,image,0.),mask,normalize_mask=True)
        if info['failed'] or info!=old['fit']:
            raise ValueError('fit mismatch')
        plus,minus,_ = S.C.operators(m,x,peak)
        mass = [np.array([op[w].sum(axis=0).A1 for op in (plus,minus)])/(peak*w.sum()) for w in groups]
        out.append(dict(digest=info['final']['vector_sha256'],**overlap(*mass)))
    return out


def measure(job):
    task,ref,row = job
    image,_,_ = D.scene(task)
    records = []
    for p,z,base in zip(task[-1],row['records'],ref['records'],strict=True):
        try:
            groups = trace(D.B.S.model,image,p,z,base)
            records.append(dict(site=p,groups=groups))
        except Exception as exc:
            records.append(dict(site=p,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=row['galaxy'],scene=row['scene'],stream=row['stream'],digest=row['digest'],records=records)


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,P.M.setup)
