"""D-291. Pass finite templates through the fitted source's local response."""
import argparse
from pathlib import Path
import sys

import numpy as np
from scipy import sparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_restore as R, s3_arc_absorb as B
from lenser import provenance
from lenser.arc_transfer import remaining,compare
from lenser.arc_prediction import precision
from lenser.positive_refit import _sample
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

A,D,L,S = R.A,R.D,R.L,R.S


def path(i):
    return ROOT/f'results/p6/s3_arc_transfer_v1_{i}.json'


def inputs():
    config,rows = B.inputs()
    return dict(parent=config,absorb=[file_sha256(B.path(i)) for i in range(len(rows))],
                primary='transferred',reference='raw'),rows


def evaluate(model,uv,obs,w,peak,bank):
    u,v = uv
    n,step = model.n,model.step
    null,record,z = L.refit(model,uv,w,obs,return_light=True)
    def render(a,b):
        return L.blur@_sample(u-a,v-b,n,step,z,z,False)
    np.testing.assert_allclose(render(0.,0.),null,atol=1.e-9)
    means = np.stack([null]+[render(a,b) for a,b in bank])
    score = R.score(obs*peak,means*peak,model.f.sky)
    a = sparse.diags(w)@(L.blur@R.hats(u,v,n,step))
    p = precision(n,model.cfg['smooth_width'])
    t = w[:,None]*(means[1:]-null).T
    q = remaining(a,p,z,t)
    r = (obs-null)*w
    stats = compare(r,t,q)
    return dict(light=record,reference=score.tolist(),free=int((z>0).sum()),
                **{k:v.tolist() for k,v in stats.items()}),(a,p,z)


def blind(image,model,bank):
    """The ordinary arm consumes only the single observed image and search setup."""
    fit = model.joint.measure(image)
    obs,w,x,initial,continued = model.fit_null(image,fit['source_fit']['params'])
    if min(fit['start_status']+fit['source_fit']['status'])<=0 or initial['status'] or continued['status'] or x[12]!=0:
        raise ValueError('failed smooth fit')
    uv = R.arc_isolate.fitted_rays(L.O.padded,x)
    result,matrices = evaluate(model,uv,obs,w,image.max(),bank)
    return result,(obs,w,x,matrices)


def diagnostic(matrices,signal,ref):
    """Check the linearization with the injected change only after scoring."""
    q = remaining(*matrices,signal[:,None])[:,0]
    response = B.compare(signal-q,signal,np.ones_like(signal))
    return dict(linear=response,finite=ref)


def run(config,row,i):
    meta = config['parent']['parent']['parent']['meta']
    cfg = meta['base']['config']
    old,check = read_results(R.path(i)),read_results(B.path(i))
    if (D.archive(old,R.__file__,cfg['seed'])!=dict(config['parent']['parent'],index=i)
            or D.archive(check,B.__file__,cfg['seed'])!=dict(config['parent'],index=i)
            or old['results']['images']!=row['images'][:2] or check['results']['image']!=row['images'][1]):
        raise ValueError('different archive')
    L.setup(cfg)
    bank = R.fields(meta)
    out = dict(galaxy=row['galaxy'],images=row['images'][:2])
    for scene,image in zip(('control','small'),A.replay(row),strict=True):
        full,(obs,w,x,matrices) = blind(image,S.model,bank)
        # Supplied geometry is isolated here. It cannot enter the full arm.
        seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id']))
        parts = S.sim.draw('no_sub',seed)
        uv = L.rays(parts,S.model,x)[0]['translated']
        given,other = evaluate(S.model,uv,obs,w,image.max(),bank)
        out[scene] = dict(full=full,given=given)
        for key,info in [('full',matrices),('given',other)]:
            result = out[scene][key]
            parent = old['results'][scene][key]
            D.check(result['light'],parent['light'])
            D.check(result['reference'],parent['scores'])
            if scene=='small':
                base,mu,_ = D.R.exposures(row)
                signal = w*A.crop(mu-base,S.model.f.n).ravel()/image.max()
                result['response'] = diagnostic(info,signal,check['results'][key]['noisy'])
    return out


def report(config,rows):
    meta = config['parent']['parent']['parent']['meta']
    cfg = meta['base']['config']
    grid = np.array(meta['grid'])
    print('# Does modelling the fitted source response help?\n')
    print('D-291 · [Source intervention](P6_arc_absorb.md) · Same scene pairs. '
          'Given uses simulated deflections. Full estimates the lens and source from one image. '
          'Raw and transferred use identical weights. Reference reproduces the D-289 likelihood.\n')
    print('COSMOS | Lens | Method | Error (″) | Gap | Injected peak | Control peak | Near')
    print('---|---|---|---:|---:|---:|---:|---:')
    checks = []
    for i,row in enumerate(rows):
        doc = read_results(path(i))
        z = doc['results']
        if (D.archive(doc,__file__,cfg['seed'])!=dict(config,index=i)
                or z['images']!=row['images'][:2] or z['galaxy']!=row['galaxy']):
            raise ValueError('different record')
        d = np.linalg.norm(grid-row['position'],axis=1)
        near = d<=cfg['localization']
        for arm in ['full','given']:
            for key in ['reference','raw','transferred']:
                control = max(z['control'][arm][key])
                a = np.asarray(z['small'][arm][key]).reshape(2,len(grid)).max(0)
                err = d[a.argmax()]
                gap = a[near].max()-a[~near].max()
                print(f"[{z['galaxy']}](../../results/p6/{path(i).name}) | {arm} | {key} | "
                      f"{err:.4f} | {gap:+.4f} | {a.max():+.4f} | {control:+.4f} | "
                      f"{'yes' if near[a.argmax()] else 'no'}")
            r = z['small'][arm]['response']
            checks.append(f"{z['galaxy']} | {arm} | "+' | '.join(
                f"{r[k][v]:.5f}" for v in ['aligned','remaining'] for k in ['linear','finite']))
    print(f"\nNear means within {cfg['localization']:g} arcsec. No alarm threshold. "
          "Scores use correlated residuals. Their scale has no significance interpretation.")
    print('\n## Known injection check after ranking\n')
    print('COSMOS | Lens | Predicted alignment | Measured alignment | Predicted remaining | Measured remaining')
    print('---|---|---:|---:|---:|---:')
    print('\n'.join(checks))
    print('\nAlignment is projected response along the true change. Remaining compares squared weighted '
          'residual lengths. Proximity of scalar summaries does not verify every candidate vector.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--write',type=int)
    i = ap.parse_args().write
    config,rows = inputs()
    if i is None:
        return report(config,rows)
    if not 0<=i<len(rows) or path(i).exists():
        raise ValueError('requires existing development pair and new path')
    cfg = config['parent']['parent']['parent']['meta']['base']['config']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=cfg['seed'],config=dict(config,index=i,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-289 fixed pairs',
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
