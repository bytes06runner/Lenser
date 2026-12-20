"""D-360. Decompose squared full-crop contrast without changing any masks."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_projection_gap as B

D,R,G,S = B.D,B.R,B.G,B.S
PATH = ROOT/'results/p6/s3_arc_footprint_v1.json'


def inputs():
    plan,jobs,seed = B.inputs()
    doc = D.read_results(B.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,B.__file__,seed)!=plan:
        raise ValueError('changed budget')
    plan.update(budget_sha256=D.file_sha256(B.PATH),partition='squared contrast, optical footprints')
    return plan,jobs,seed


def partition(blur,target,keep,opposite,sides):
    def neighbors(mask):
        footprint = np.asarray(blur[mask].sum(axis=0)).ravel()>0
        return (blur@footprint.astype(float))>0
    regions = dict(target=target,exterior=keep,opposite=opposite,sides=sides)
    used = np.stack(list(regions.values())).sum(0)
    if np.any(used>1):
        raise ValueError('overlap')
    guards = used==0
    overlap = {k:neighbors(regions[k]) for k in ('target','opposite','sides')}
    count = np.stack(list(overlap.values())).sum(0)
    if np.any(guards&(count==0)) or np.any(keep&(count>0)):
        raise ValueError('guard layout')
    for k,m in overlap.items():
        regions[k+'_guard'] = guards & m & (count==1)
    regions['shared_guard'] = guards & (count>1)
    np.testing.assert_array_equal(np.stack(list(regions.values())).sum(0),np.ones(len(used)))
    free = ~neighbors(keep)
    if np.any((target|opposite|sides)&~free):
        raise ValueError('exterior optical overlap')
    return regions,free


def measure(item):
    (((job,_),_),old) = item
    task,site,records,index = job
    z, = old['records']
    if (old['galaxy'],old['stream'],old['digest'],z['site'],z['index'])!=(
            task[1]['galaxy'],task[3],task[4],site,index):
        raise ValueError('view')
    image,cols,parts = D.scene(task)
    state,keep,windows,(a,b),x,_ = R.T.reconstruct(image,site,*records[:2])
    m = D.B.S.model
    regions,free = partition(m.blur,a,keep,b,np.any(windows,axis=0))
    grid = np.vstack([records[-1]['grid'],task[1]['position']])
    v = next(v for k,v in G.banks(m,x,state[0]['peak'],parts,grid,task[1],cols[:,1]) if k=='true_profile')
    np.testing.assert_allclose(v[:,-1],cols[:,2],atol=1e-6,rtol=1e-7)
    delta = np.column_stack([v[:,[-1]]-v[:,:-1],v[:,-1]])
    power = delta**2/(m.f.sky**2+abs(cols[:,1]+cols[:,2]))[:,None]
    sums = {k:power[mask].sum(0) for k,mask in regions.items()}
    for k,row in [('crop',sum(sums.values())),('target',sums['target']),
                  ('support',sums['target']+sums['exterior'])]:
        np.testing.assert_allclose(row,np.square(z['values'][k]),atol=1e-9,rtol=1e-8)
    out = {k:dict(count=int(mask.sum()),eligible=int((mask&free).sum()),total=sums[k].tolist(),
                  available=power[mask&free].sum(0).tolist()) for k,mask in regions.items()}
    return dict(galaxy=old['galaxy'],stream=old['stream'],digest=old['digest'],
                records=[dict(site=site,index=index,regions=out)])


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,R.setup)
