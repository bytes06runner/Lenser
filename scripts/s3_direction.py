"""D-234 diagnostic on spent groups only. Never pass truth to the blind detector."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy import sparse
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_replay as A
from lenser import local_sensitivity as L, provenance
from lenser.hashing import file_sha256
from lenser.results_io import write_results

S, R = A.S, A.V.R
PARENT = S.ARC_RESULT
NAMES = ('nearest','exact','profile','finite','smooth','actual')


def diagnostic(model, image, fit, delta, sky, positions, profiles):
    """Negative fit for directional evidence. Repeat scores with injected fit separately."""
    from lenstronomy.LensModel.Profiles.tnfw import TNFW
    from lenser.halo_scan import halo
    cfg, f = model.cfg,model.f
    base = model.joint.measure(image)
    obs,w,x,status,_ = model.fit_null(image,base['source_fit']['params'])
    if status['vector_sha256']!=fit['initial']['vector_sha256']:
        raise ValueError('changed fitted model')
    u,v,scale,log = model.rays(x,np.zeros_like(model.fields[0]))
    light = x[13:]
    source = L.hats(u,v,model.n,model.step)@light
    pred = model.blur@source
    gx,gy = L.negative_gradient(u,v,model.n,model.step,light)
    radial = (gx*f.x+gy*f.y)*scale
    lens = gx[:,None]*model.dx+gy[:,None]*model.dy
    lens[:,2] = radial*(1+x[11])
    blur = sparse.diags(w)@model.blur
    lens = blur@np.column_stack([lens,-x[2]*radial*log])
    design = (blur@L.hats(u,v,cfg['grid_nodes'],cfg['step_arcsec']))*cfg['prior_fraction']
    sc = cfg['scan']
    nominal = halo(S.S.cosmo,sc['mass'],sc['concentration'],sc['truncation'])
    grid = model.joint.scan.grid
    smooth = gaussian_filter(light.reshape(model.n,model.n),1.).ravel()
    sx,sy = L.negative_gradient(u,v,model.n,model.step,smooth)
    peak = max(image[(len(image)-f.n)//2:(len(image)+f.n)//2,
                     (len(image)-f.n)//2:(len(image)+f.n)//2].ravel())
    resid = (obs-pred)*w
    bias = (sky/peak-pred)*w
    signal = delta*(w/peak)[:,None]
    rows, columns = [], []
    for k,((a,b),hp) in enumerate(zip(positions,profiles,strict=True)):
        dist = np.linalg.norm(grid-[a,b],axis=1)
        j = int(np.argmin(dist))
        dx,dy = TNFW().derivatives(f.x,f.y,center_x=a,center_y=b,**nominal)
        tx,ty = TNFW().derivatives(f.x,f.y,center_x=a,center_y=b,**hp)
        nx,ny = model.fields[j]
        finite = L.hats(u-tx,v-ty,model.n,model.step)@light-source
        columns.extend([blur@(gx*nx+gy*ny),blur@(gx*dx+gy*dy),blur@(gx*tx+gy*ty),
                        blur@finite,blur@(sx*dx+sy*dy),signal[:,k]])
        rows.append(dict(index=j,offset=float(dist[j])))
    templates = np.column_stack(columns)
    raw, adjusted, amp = L.filters(templates,lens,design)
    rms = max(1.,np.sqrt(np.mean(resid**2)))
    z = amp*(resid@adjusted-amp/2)/rms**2
    projected = A.project(signal,lens)
    for i,row in enumerate(rows):
        length = np.linalg.norm(projected[:,i])
        if not length>0:
            raise ValueError('empty signal')
        row['norm'] = length
        row['full'] = np.linalg.norm(signal[:,i])
        for j,name in enumerate(NAMES):
            col = i*len(NAMES)+j
            unit = adjusted[:,col]
            row[name] = dict(cosine=raw[:,col]@projected[:,i]/length,
                             response=unit@signal[:,i], error=unit@bias,
                             expected=amp[col], score=z[col])
        np.testing.assert_allclose(row['nearest']['score'],fit['maps']['weighted'][row['index']],
                                   atol=1.e-7,rtol=1.e-8)
    return rows


def audit(row):
    model = S.model
    data = []
    A.V.verify_scene(row,data)
    n = model.f.n
    start = (len(data[0][0])-n)//2
    def crop(m):
        return m[start:start+n,start:start+n].ravel()
    truth = crop(data[0][0])
    delta = np.column_stack([crop(mu)-truth for mu,_ in data[1:]])
    info = diagnostic(model,data[0][1],row['fits'][0],delta,truth,row['positions'],row['angular'])
    for k,record in enumerate(info):
        fit = row['fits'][k+1]
        injected = diagnostic(model,data[k+1][1],fit,delta[:,k:k+1],truth,
                              row['positions'][k:k+1],row['angular'][k:k+1])[0]
        record['injected'] = {key:injected[key]['score'] for key in NAMES}
        record['blind_max'] = max(fit['maps']['weighted'])
    return dict(galaxy=row['galaxy'],conditions=info)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    cfg,run,_ = R.replay(PARENT)
    stamp = provenance.code_fingerprint(ROOT)
    meta = dict(config=cfg,parent=file_sha256(PARENT),fingerprint=stamp)
    prov = provenance.collect(seed=cfg['seed'],config=meta,repo_root=ROOT,entry_point=__file__,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy','scikit-learn'),
        dataset_version='P6 location and template diagnostics on previous arc scenes')
    if args.out.exists() or prov['git_dirty']:
        parser.error('requires fresh output and committed code')
    rows = []
    with ProcessPoolExecutor(3,initializer=S.setup,initargs=(cfg,)) as pool:
        for r in pool.map(audit,run['rows'][cfg['cal_groups']:]):
            rows.append(r)
            if len(rows)%8==0:
                print('verified',len(rows),flush=True)
    if stamp!=provenance.code_fingerprint(ROOT) or meta['parent']!=file_sha256(PARENT):
        raise RuntimeError('changed inputs')
    write_results(args.out,results=dict(rows=rows,cut=run['cuts']['weighted']),provenance=prov)
