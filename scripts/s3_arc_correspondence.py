"""D-434. Replay D-433 exterior predictions and audit ray correspondence."""
import argparse
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_detail_report as R
from lenser import arc_correspondence as C

J,D,X = R.J,R.D,R.X


def path(batch):
    return ROOT/f'results/p6/s3_arc_correspondence_v1_{batch}.json'


def inputs(batch):
    cfg,jobs,seed = J.inputs(batch)
    ref = J.path(batch)
    if D.file_sha256(ref)!=D.B.D.committed_sha(R.PIN,str(ref.relative_to(ROOT))):
        raise ValueError('changed D-433 archive')
    doc = D.read_results(ref)
    if (D.B.D.archive(doc,J.__file__,seed)!=cfg or not doc['results']['complete']
            or doc['provenance']['git_commit']!=R.PRODUCER):
        raise ValueError('invalid D-433 parent')
    return dict(cfg,parent433=D.file_sha256(ref),maps434=list(C.MAPS)),list(
        zip(jobs,doc['results']['rows'],strict=True)),seed


def reference(m,source):
    seed = np.random.SeedSequence(D.B.S.cfg['seed'],spawn_key=tuple(source['id']))
    sim = D.B.S.sim
    parts = sim.draw('no_sub',seed)
    if parts.params['source_galaxy']!=source['galaxy']:
        raise ValueError('wrong simulator source')
    names = ['SIE','SHEAR','MULTIPOLE_ELL','MULTIPOLE_ELL']
    params = parts.lens_kw[:2]+D.B.S.A.simulator.angular(parts,'MULTIPOLE_ELL')
    dx,dy = sim._lens_model(names,None).alpha(m.f.x,m.f.y,params)
    base = D.B.D.R.exposures(source)[0]
    return parts,m.f.x-dx,m.f.y-dy,D.B.A.crop(base,m.f.n).ravel()


def check_reference(m,x,parts,base,ids):
    from lenstronomy.LightModel.light_model import LightModel
    uv,render,_ = D.L.rays(parts,m,x)
    u,v = uv['translated']
    s = D.B.S.sim.s
    light = LightModel(parts.src_list).surface_brightness(u+x[0],v+x[1],parts.src_kw)
    translated = D.L.blur[ids]@light*s.pix_scale**2*parts.exp_time
    for image in (render[ids],translated):
        np.testing.assert_allclose(image,base[ids],rtol=1e-7,atol=1e-6)


def replay(m,image,f,ids,n,ref,cfg):
    counts = J.E.visible(image,f)
    mu,k,b,old,info = J.fit(m,counts,f,ids,n,cfg)
    D.B.D.check(info,{key:ref[key] for key in info})
    # Recreate exactly the masked lens parameters without changing the D-433 fit.
    shape = (m.f.n,m.f.n)
    masked = np.zeros(f.size)
    masked[f] = counts
    x,peak,diag = J.E.arc_context.patch_prediction.fit(
        m,masked.reshape(shape),f.reshape(shape),normalize_mask=True)
    if diag['failed'] or diag['final']['vector_sha256']!=ref['fit'] or peak!=ref['peak']:
        raise ValueError('lens fit changed')
    fitted = m.rays(x,np.zeros_like(m.fields[0]))[:2]
    r = image.ravel()[ids]-mu
    detail = b@b.T
    local = detail.copy()
    local[:n,n:] = local[n:,:n] = 0.
    arms = {'Native':k,'Unshared':k+local,'Shared':k+detail}
    for j,(order,split) in enumerate([(np.arange(len(ids)),n),(np.r_[n:len(ids),:n],len(ids)-n)]):
        risks,df = J.A.compare(k[np.ix_(order,order)],b[order],split,r[order])
        D.B.D.check(risks,ref['folds'][j]['risk'])
        D.B.D.check(df,ref['df'])
    return x,fitted,old,r,arms


def measure(task):
    work,parent = task
    m = D.B.S.model
    a,e,h,light,spec = J.restore(work,m)
    z, = parent['records']
    f,left,right,axis = J.A.layout(m,e,h,J.settings)
    ids = np.r_[np.flatnonzero(left),np.flatnonzero(right)]
    n = int(left.sum())
    if (axis!=z['axis'] or z['original']!=a['identity'] or z['site']!=a['site']
            or any(work[1][k]!=parent[k] for k in ('galaxy','scene'))
            or [X.A.digest(p) for p in (f,left,right)]!=z['masks']):
        raise ValueError('changed geometry')
    ((item,_),_),_,_ = work[0]
    pair = item[0][0][0]
    source = pair[0][0][0][0][0][1]
    clean = D.B.A.crop(light,m.f.n).ravel()[ids]
    draws = []
    for repeat,name in enumerate(spec['repeats']):
        for j in range(spec['exposures_per_repeat']):
            ref = z['draws'][len(draws)]
            image,ident = X.observation(light,m.f.sky,a['image_id'],spec,repeat,j)
            crop = D.B.A.crop(image,m.f.n)
            ident['exterior'] = X.A.digest(J.E.visible(crop,e))
            if ident!=ref['identity']:
                raise ValueError('different draw')
            x,fitted,old,r,arms = replay(m,crop,f,ids,n,ref,J.settings)
            # Simulator information is restricted to diagnostics after prediction.
            if not draws:
                parts,u,v,base = reference(m,source)
                if X.A.digest(base)!=a['smooth']:
                    raise ValueError('changed smooth image')
            check_reference(m,x,parts,base,ids)
            mapping = C.maps(m,ids,n,fitted,(u-x[0],v-x[1]),old)
            noise = crop.ravel()[ids]-clean
            folds = []
            for d,(order,split) in enumerate([(np.arange(len(ids)),n),(np.r_[n:len(ids),:n],len(ids)-n)]):
                fold = C.match(mapping,d,ids,n,m.f.n,J.settings)
                expected = ref['folds'][d]
                fit = fold['maps']['Fit']
                if fold['size']!=expected['size'] or fit['covered']!=expected['covered']:
                    raise ValueError('different coverage')
                J.U.S.close(fit['overlap'],expected['mean_overlap'])
                fold['errors'] = {key:C.check_score(mat[np.ix_(order,order)],r[order],split,
                                  noise[order[split:]],expected['risk'][key]) for key,mat in arms.items()}
                folds.append(fold)
            draws.append(dict(identity=ident,fit=ref['fit'],folds=folds))
        print(a['site'],name,'verified',flush=True)
    if len(draws)!=len(z['draws']):
        raise ValueError('wrong exposure count')
    return dict(galaxy=parent['galaxy'],scene=parent['scene'],
                records=[dict(site=z['site'],masks=z['masks'],draws=draws)])


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('batch',type=int)
    batch = parser.parse_args().batch
    dest = path(batch)
    if dest.exists():
        raise FileExistsError(dest)
    D.run(*inputs(batch),dest,__file__,measure,J.setup)
