"""D-292. Local smooth-lens rejection and finite response checks after ranking."""
from pathlib import Path
import sys
import argparse
import numpy as np
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_transfer as T
from lenser import provenance
from lenser.arc_transfer import remaining,compare,lens_columns,suppress
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

A,D,L,S,R = T.A,T.D,T.L,T.S,T.R


def path(i):
    return ROOT/f'results/p6/s3_arc_suppress_v1_{i}.json'


def inputs():
    parent,rows = T.inputs()
    return dict(parent=parent,transfer=[file_sha256(T.path(i)) for i in range(len(rows))]),rows


def blind(model,image,bank):
    fit = model.joint.measure(image)
    obs,w,x,initial,continued = model.fit_null(image,fit['source_fit']['params'])
    if min(fit['start_status']+fit['source_fit']['status'])<=0 or initial['status'] or continued['status'] or x[12]!=0:
        raise ValueError('failed lens fit')
    f = L.O.padded
    uv = R.arc_isolate.fitted_rays(f,x)
    null,light,z = L.refit(model,uv,w,obs,return_light=True)
    n,step = model.n,model.step
    def change(a,b):
        return L.blur@T._sample(uv[0]-a,uv[1]-b,n,step,z,z,False)-null
    t = w[:,None]*np.stack([change(a,b) for a,b in bank]).T
    a = sparse.diags(w)@(L.blur@R.hats(*uv,n,step))
    p = T.precision(n,model.cfg['smooth_width'])
    j = lens_columns(f,L.blur,x,z,n,step,w)
    all_columns = remaining(a,p,z,np.column_stack([t,j]))
    q = all_columns[:,:len(bank)]
    r = w*(obs-null)
    original = compare(r,t,q)['transferred']
    adjusted,rank = suppress(r,q,all_columns[:,len(bank):])
    rec = dict(original=original.tolist(),adjusted=adjusted.tolist(),rank=rank,light=light)
    def finite(delta,approx):
        # Counterfactual source fit at this fixed lens and weight scale.
        new,info,_ = L.refit(model,uv,w,obs-delta/w,return_light=True)
        direct = delta-w*(null-new)
        denom = np.linalg.norm(direct)
        if not denom>0:
            raise ValueError('zero direct response')
        return dict(relative_error=float(np.linalg.norm(direct-approx)/denom),
                    cosine=float(direct@approx/(denom*np.linalg.norm(approx))),fit=info)
    rec['checks'] = {str(i):finite(t[:,i],q[:,i]) for i in sorted({int(original.argmax()),int(adjusted.argmax())})}
    def check_injection(signal):
        delta = w*signal/image.max()
        return finite(delta,remaining(a,p,z,delta[:,None])[:,0])
    return rec,check_injection


def run(config,row,i):
    meta = config['parent']['parent']['parent']['parent']['meta']
    cfg = meta['base']['config']
    ref = read_results(T.path(i))
    if (D.archive(ref,T.__file__,cfg['seed'])!=dict(config['parent'],index=i)
            or ref['results']['images']!=row['images'][:2]):
        raise ValueError('wrong archive')
    L.setup(cfg)
    bank = R.fields(meta)
    out = dict(galaxy=row['galaxy'],images=row['images'][:2])
    for key,y in zip(('control','small'),A.replay(row),strict=True):
        rec,verify = blind(S.model,y,bank)
        old = ref['results'][key]['full']
        D.check(rec['original'],old['transferred'])
        D.check(rec['light'],old['light'])
        if key=='small':
            base,truth,_ = D.R.exposures(row)
            rec['injection'] = verify(A.crop(truth-base,S.model.f.n).ravel())
        out[key] = rec
    return out


def report(config,rows):
    meta = config['parent']['parent']['parent']['parent']['meta']
    cfg = meta['base']['config']
    grid = np.array(meta['grid'])
    print('# Suppressing smooth-lens response directions\n')
    print('D-292 · [Source transfer](P6_arc_transfer.md). Estimated lens and source from each '
          'single exposure. Original uses the D-291 transferred pattern. Adjusted projects out '
          'smooth lens directions after the same transfer.\n')
    print('COSMOS | Method | Error (″) | Gap | Injection peak | Control peak | Near')
    print('---|---|---:|---:|---:|---:|---:')
    checks = []
    for i,row in enumerate(rows):
        doc = read_results(path(i))
        z = doc['results']
        if (D.archive(doc,__file__,cfg['seed'])!=dict(config,index=i)
                or z['images']!=row['images'][:2] or z['galaxy']!=row['galaxy']):
            raise ValueError('different record')
        d = np.linalg.norm(grid-row['position'],axis=1)
        near = d<=cfg['localization']
        for key in ['original','adjusted']:
            ctrl = max(z['control'][key])
            v = np.asarray(z['small'][key]).reshape(2,len(grid)).max(0)
            err = d[v.argmax()]
            gap = v[near].max()-v[~near].max()
            print(f"[{z['galaxy']}](../../results/p6/{path(i).name}) | {key} | {err:.4f} | "
                  f"{gap:+.4f} | {v.max():+.4f} | {ctrl:+.4f} | {'yes' if near[v.argmax()] else 'no'}")
        winners = [q for k in ['small','control'] for q in z[k]['checks'].values()]
        a = z['small']['injection']
        checks.append(f"{z['galaxy']} | {z['small']['rank']} | {a['relative_error']:.5f} | "
                      f"{a['cosine']:.6f} | {max(q['relative_error'] for q in winners):.5f} | "
                      f"{min(q['cosine'] for q in winners):.6f}")
    print(f"\nNear means within {cfg['localization']:g} arcsec. Gap is best nearby minus best distant. "
          "Locations are forced. No alarm calibration.\n\n## Direct source refits after scoring\n")
    print('COSMOS | Lens rank | Injection relative error | Cosine | Worst winner error | Minimum cosine')
    print('---|---:|---:|---:|---:|---:')
    print('\n'.join(checks))
    print('\nErrors compare the D-291 source transfer to a finite subtraction and new nonnegative '
          'source fit at fixed lens. Winners include both methods on both exposures. These checks '
          'do not validate finite changes of the lens.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--write',type=int)
    i = ap.parse_args().write
    config,rows = inputs()
    if i is None:
        return report(config,rows)
    if not 0<=i<len(rows) or path(i).exists():
        raise ValueError('requires existing development pair and new path')
    cfg = config['parent']['parent']['parent']['parent']['meta']['base']['config']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=cfg['seed'],config=dict(config,index=i,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-291 existing development scenes',
        repo_root=ROOT,packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('requires clean code')
    result = run(config,rows[i],i)
    if stamp!=provenance.code_fingerprint(ROOT) or config!=inputs()[0]:
        raise ValueError('changed inputs')
    write_results(path(i),results=result,provenance=p)
    print('saved',path(i))


if __name__=='__main__':
    main()
