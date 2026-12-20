"""D-328. Learn from the opposite sector under identical and restored exteriors."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_error as M

S,D = M.S,M.D
PATH = ROOT/'results/p6/s3_arc_sector_pairs_v1.json'


def inputs():
    plan,jobs,seed = M.inputs()
    doc = D.read_results(M.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,M.__file__,seed)!=plan:
        raise ValueError('wrong parent')
    plan['four'] = D.file_sha256(M.PATH)
    plan['training'] = 'opposite only, shared or pair-specific exterior'
    return plan,list(zip(jobs,doc['results']['rows'],strict=True)),seed


def pair_layout(model,original,groups):
    mask = np.any(groups,axis=0)
    footprint = model.blur[mask].sum(axis=0).A1>0
    keep = original & (model.blur@footprint.astype(float)==0.)
    D.P.validate_masks(model.blur,keep,*groups)
    return keep


def subset(state,index):
    info,pred,cov,op,basis = state
    return info,pred[index],cov[np.ix_(index,index)],op[index],basis[index]


def compare(model,image,truth,site,old,ref):
    args = model,D.B.grid[site],D.B.settings['widths'],D.B.settings['axes']
    keep,regions,n = S.layout(*args)
    masks = D.P.aperture(*args)
    if [np.flatnonzero(z).tolist() for z in masks]!=ref['masks']:
        raise ValueError('changed D-307 masks')
    state = S.fit(model,image,keep,regions)
    replay = S.assess(state,image,truth,keep,regions,n)
    D.B.D.check(dict(site=site,**replay),old)
    output = dict(shared=[],restored=[])
    full = np.any(regions,axis=0)
    for i in range(2):
        groups = [regions[i],regions[i+2]]
        index = np.any(groups,axis=0)[full]
        small = subset(state,index)
        more = pair_layout(model,masks[0],groups)
        if (keep&~more).any() or more.sum()<=keep.sum():
            raise ValueError('expected nested contexts')
        restored = S.fit(model,image,more,groups)
        for name,fit,mask in [('shared',small,keep),('restored',restored,more)]:
            result = S.assess(fit,image,truth,mask,groups,n)
            for j,w in enumerate(result['folds']):
                original = replay['folds'][i+2*j]
                if w['held']!=original['held']:
                    raise ValueError('changed validation')
                if name=='shared':
                    for key in ('none','self'):
                        D.B.D.check(w['stats'][key],original['stats'][key])
            output[name].append(result)
    return dict(site=site,**output)


def measure(job):
    (task,ref),old = job
    image,cols,_ = D.scene(task)
    records = []
    if (old['galaxy'],old['scene'],old['stream'],old['digest'])!=(task[1]['galaxy'],*task[2:5]):
        raise ValueError('changed exposure')
    for p,prev,z in zip(task[-1],old['records'],ref['records'],strict=True):
        try:
            records.append(compare(D.B.S.model,image,cols[:,1:3],p,prev,z))
        except Exception as exc:
            records.append(dict(site=p,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=task[1]['galaxy'],scene=task[2],stream=task[3],digest=task[4],records=records)


if __name__=='__main__':
    D.run(*inputs(),PATH,__file__,measure,M.setup)
