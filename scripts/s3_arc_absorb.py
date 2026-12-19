"""D-290. Change only the data used for reconstructing source brightness."""
import argparse
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_restore as R
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

A,D,L,S = R.A,R.D,R.L,R.S
CASES = ['smooth','injected','smooth_noise','observed']


def path(i):
    return ROOT/f'results/p6/s3_arc_absorb_v1_{i}.json'


def inputs():
    config,rows,_ = R.inputs()
    return dict(parent=config,restore=[file_sha256(R.path(i)) for i in range(len(rows))],
                cases=CASES),rows


def compare(response,signal,w):
    """Projection onto the injected change and residual energy at fixed weights."""
    s = w*signal
    q = w*response
    if not np.isfinite([s,q]).all() or not s@s>0:
        raise ValueError('bad signal')
    return dict(aligned=float(s@q/(s@s)),remaining=float((s-q)@(s-q)/(s@s)))


def run(config,row,i):
    meta = config['parent']['parent']['meta']
    cfg = meta['base']['config']
    old = read_results(R.path(i))
    if (D.archive(old,R.__file__,cfg['seed'])!=dict(config['parent'],index=i)
            or old['results']['images']!=row['images'][:2]):
        raise ValueError('different parent')
    ref = old['results']['small']
    L.setup(cfg)
    model = S.model
    image = A.replay(row)[1]
    bank = R.fields(meta)
    fit = model.joint.measure(image)
    obs,w,x,initial,continued = model.fit_null(image,fit['source_fit']['params'])
    D.check(dict(initial=initial,continued=continued),ref['full']['fit'])
    peak = image.max()
    seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id']))
    parts = S.sim.draw('no_sub',seed)
    coords,count,_ = L.rays(parts,model,x)
    base,mu,y = [A.crop(v,model.f.n).ravel() for v in D.R.exposures(row)]
    np.testing.assert_allclose(base,count,rtol=1.e-7,atol=1.e-7)
    np.testing.assert_array_equal(y,image.ravel())
    np.testing.assert_array_equal(obs,y/peak)
    noise = y-mu
    out = dict(galaxy=row['galaxy'],image=row['images'][1])
    for name,uv in [('given',coords['translated']),('full',coords['fitted'])]:
        rec,baseline = {},{}
        for key,v in zip(CASES,[base,mu,base+noise,y],strict=True):
            means,light = R.predict(model,uv,v/peak,w,peak,bank)
            scores = R.score(y,means,model.f.sky)
            baseline[key] = means[0].copy()
            rec[key] = dict(light=light,scores=scores.tolist())
        D.check(rec['observed']['scores'],ref[name]['scores'])
        D.check(rec['observed']['light'],ref[name]['light'])
        out[name] = dict(fits=rec,clean=compare(baseline['injected']-baseline['smooth'],mu-base,w),
                         noisy=compare(baseline['observed']-baseline['smooth_noise'],mu-base,w))
    return out


def report(config,rows):
    meta = config['parent']['parent']['meta']
    cfg = meta['base']['config']
    grid = np.array(meta['grid'])
    print('# How much of the injected change follows the fitted source?\n')
    print('D-290 · [Fitted searches](P6_arc_restore.md). All scores use the same noisy injection. '
          'Only the light fit changes. Both lens choices retain their original estimated translation, '
          'scale and weights. Given uses simulated deflections. Full uses estimated deflections.\n')
    print('COSMOS | Lens | Noise in light fit | Error without (″) | Error with (″) | Gap without | '
          'Gap with | Aligned | Residual energy ratio')
    print('---|---|---|---:|---:|---:|---:|---:|---:')
    for i,row in enumerate(rows):
        doc = read_results(path(i))
        z = doc['results']
        if (D.archive(doc,__file__,cfg['seed'])!=dict(config,index=i)
                or z['image']!=row['images'][1] or z['galaxy']!=row['galaxy']):
            raise ValueError('different record')
        d = np.linalg.norm(grid-row['position'],axis=1)
        near = d<=cfg['localization']
        for arm in ['given','full']:
            rec = z[arm]
            def metrics(key):
                a = np.asarray(rec['fits'][key]['scores']).reshape(2,len(grid)).max(0)
                return d[a.argmax()],a[near].max()-a[~near].max()
            for kind,a,b in [('clean','smooth','injected'),('noisy','smooth_noise','observed')]:
                e,g = metrics(a)
                f,h = metrics(b)
                print(f"[{z['galaxy']}](../../results/p6/{path(i).name}) | {arm} | {kind} | "
                      f"{e:.4f} | {f:.4f} | {g:+.4f} | {h:+.4f} | {rec[kind]['aligned']:.4f} | "
                      f"{rec[kind]['remaining']:.4f}")
    print('\nWithout and with refer to including the injection in the light fit. Noisy pairs share '
          'the injected exposure’s exact additive noise, including its shot term. Aligned projects the '
          'change in the predicted smooth image onto the injected change, divided by its squared length. '
          'Residual energy compares squared lengths after subtracting this response and before. '
          'Both use the same pixel weights. This intervention needs simulation truth.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--write',type=int)
    i = ap.parse_args().write
    config,rows = inputs()
    if i is None:
        return report(config,rows)
    if not 0<=i<len(rows) or path(i).exists():
        raise ValueError('requires existing development pair and new path')
    cfg = config['parent']['parent']['meta']['base']['config']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=cfg['seed'],config=dict(config,index=i,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-289 development interventions',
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
