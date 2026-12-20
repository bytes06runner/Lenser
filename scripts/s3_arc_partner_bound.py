"""D-313. Sensitivity to local lens increments at active bounds."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_partner_wide as W
from lenser import arc_block, provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

B,P = W.B,W.P
NAMES = ('source_x','source_y','theta','shear_1','shear_2',
         'm2a','m2b','m3a','m3b','m4a','m4b','slope')
PATH = ROOT/'results/p6/s3_arc_partner_bound_v1.json'


def active(model,x):
    a = x[:len(NAMES)]
    lo = a<=model.lo[:len(a)]+1.e-9
    hi = a>=model.hi[:len(a)]-1.e-9
    free = ~(lo|hi)
    return free,[name+('-' if low else '+') for name,low,on in zip(NAMES,lo,~free,strict=True) if on]


def evaluate(model,image,fields,plan,ref):
    e,a,b,w = W.layout(model,B.grid[ref['site']],plan['widths'],plan['axes'])
    if [np.flatnonzero(m).tolist() for m in (e,a,b,w)]!=ref['masks']:
        raise ValueError('changed layout')
    mask = e.reshape(image.shape)
    external = np.where(mask,image,0.)
    x,peak,fit = P.C.patch_prediction.fit(model,external,mask,normalize_mask=True)
    if fit!=ref['fit'] or peak!=ref['peak'] or fit['failed']:
        raise ValueError('changed fit')
    free,names = active(model,x)
    if bool(names)!=fit['final']['lens_bound'] or not free.any():
        raise ValueError('invalid active coordinates')
    plus,minus,j = P.operators(model,x,peak)
    src = (plus+minus).tocsr()
    pred = src@x[13:]
    variance = model.f.sky**2 + abs(pred)
    held = a|w
    prior = P.precision(model.n,model.cfg['smooth_width'])
    within_state = (dict(peak=peak),(plus,minus,pred),None)
    picks = W.select(within_state,model.f.radius.ravel(),a,b,w,plan['spec'])
    if picks != [ref[k]['selection'] for k in ('narrow','wide')]:
        raise ValueError('changed selection')
    sel = picks[1]
    donor = np.isin(np.flatnonzero(held),sel['high']['ids'])
    d = P.C.templates(model,x,peak,fields)
    def score(lens):
        mean,cov,op,within = arc_block.predict(src,lens,prior,e,held,external.ravel(),variance)
        delta = d[held]-op@d[e]
        return P.score(mean,cov,within,delta,image.ravel()[held],a[held],donor)
    original = score(j)
    B.D.check(original,ref['wide']['arms']['high'] if sel['n'] else ref['context'])
    fixed = score(j[:,free])
    if fixed['variance'] > original['variance']*(1.+1.e-7):
        raise ValueError('increased variance under linear restriction')
    return dict(active=names,fit=fit,original=original,fixed=fixed)


def image_for(task):
    _, row, j, stream, digest, _ = task
    cfg = B.settings['meta']['base']['config']
    seed = np.random.SeedSequence(cfg['seed'], spawn_key=tuple(row['id']))
    base,mu,_ = B.D.R.exposures(row)
    model = B.S.model
    full = B.S.observe((base,mu)[j],model.f.sky,seed,cfg['noise_stream']+stream)
    if hashlib.sha256(full.tobytes()).hexdigest()!=digest:
        raise ValueError('image mismatch')
    return B.A.crop(full,model.f.n)


def measure(job):
    task,ref = job
    image = image_for(task)
    out = []
    for site,z in zip(task[-1],ref['records'],strict=True):
        if site!=z['site']:
            raise ValueError('changed site')
        fields = B.bank[[site,site+len(B.grid)]]
        try:
            out.append(dict(site=site,**evaluate(B.S.model,image,fields,B.settings,z)))
        except Exception as exc:
            out.append(dict(site=site,failure=type(exc).__name__,reason=str(exc)))
    return dict(galaxy=ref['galaxy'],scene=ref['scene'],stream=ref['stream'],digest=task[4],records=out)


def inputs():
    prev,tasks,patch = W.inputs()
    doc = read_results(W.PATH)
    seed = prev['parent']['meta']['base']['config']['seed']
    if not doc['results']['complete'] or B.D.archive(doc,W.__file__,seed)!=prev:
        raise ValueError('changed wide archive')
    jobs = list(zip(tasks,doc['results']['rows'],strict=True))
    for (_,row,j,s,digest,_),r in jobs:
        if (row['galaxy'],j,s,digest)!=(r['galaxy'],r['scene'],r['stream'],r['digest']):
            raise ValueError('changed exposure')
    return dict(parent=prev,wide=file_sha256(W.PATH)),jobs,patch,seed


def run(plan,jobs,seed):
    if PATH.exists():
        raise FileExistsError(PATH)
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=seed,config=dict(plan,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-312 binding lens sensitivity',
        repo_root=ROOT,packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('dirty inputs')
    with ProcessPoolExecutor(4,initializer=B.setup,initargs=(plan['parent']['parent'],)) as pool:
        rows = list(pool.map(measure,jobs))
    if (stamp!=provenance.code_fingerprint(ROOT) or file_sha256(W.PATH)!=plan['wide']
            or file_sha256(B.path('patch'))!=plan['parent']['archive']):
        raise ValueError('changed inputs')
    ok = all('failure' not in z for r in rows for z in r['records'])
    dest = PATH if ok else PATH.with_suffix(f'.failed_{time.time_ns()}.json')
    write_results(dest,results=dict(complete=ok,rows=rows),provenance=p)
    if not ok:
        raise RuntimeError(dest)


def report(plan,jobs,patch,seed):
    doc = read_results(PATH)
    if not doc['results']['complete'] or B.D.archive(doc,__file__,seed)!=plan:
        raise ValueError('invalid record')
    print('# What happens if the binding lens parameters cannot vary?\n')
    print('D-313 · [Archive](../../results/p6/s3_arc_partner_bound_v1.json) · '
          '[Wide replay](P6_arc_partner_wide.md). Minus and plus indicate lower and upper bounds. '
          'Gradient is the optimizer’s maximum absolute projected gradient over all scaled coordinates. '
          'Loss differences below zero favour the fixed version. Variance ratio is fixed divided by unrestricted.\n')
    print('COSMOS | Site | Scene | Stream | Active | Gradient | Loss vs D-312 | Loss vs D-307 | Variance ratio')
    print('---|---:|---|---|---|---:|---:|---:|---:')
    for (_,prev),base,row in zip(jobs,patch,doc['results']['rows'],strict=True):
        if any(prev[k]!=row[k] or base[k]!=row[k] for k in ('galaxy','stream','scene','digest')):
            raise ValueError('wrong image')
        for ref,b,r in zip(prev['records'],base['records'],row['records'],strict=True):
            if ref['site']!=r['site'] or ref['fit']!=r['fit']:
                raise ValueError('wrong fit')
            ah = b['directions'][0]['arms']['high']
            old,new = r['original'],r['fixed']
            print(f"{row['galaxy']} | {r['site']} | {B.U.W.KEYS[row['scene']]} | {'AB'[row['stream']]} | "
                  f"{', '.join(r['active'])} | {r['fit']['final']['projected_inf']:.4g} | "
                  f"{new['loss']-old['loss']:+.6f} | {new['loss']-ah['loss']:+.6f} | "
                  f"{new['variance']/old['variance']:.5f}")
    print('\nFixed-coordinate sensitivity only. A boundary permits inward variation. No localization test.')


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--report',action='store_true')
    args = ap.parse_args()
    plan,jobs,patch,seed = inputs()
    if args.report:
        report(plan,jobs,patch,seed)
    else:
        run(plan,jobs,seed)
