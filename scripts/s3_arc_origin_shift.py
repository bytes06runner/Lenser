"""D-295. Repeat D-292 with fixed changes of source-grid origin only."""
import argparse
from pathlib import Path
import sys
from itertools import product
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_swap as W
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

A,D,L,S,R = W.A,W.D,W.L,W.S,W.R
OFFSETS = [list(t) for t in product([0.,.5],repeat=2)]


def path(i):
    return ROOT/f'results/p6/s3_arc_origin_shift_v1_{i}.json'


def inputs():
    parent,rows = W.inputs()
    return dict(meta=parent['parent']['parent']['parent']['parent']['parent']['meta'],
                old=parent['old'],offsets=OFFSETS),rows


def shift(x,offset,step):
    p = x.copy()
    p[:2] += step*np.array(offset)
    return p


def blind(model,image,bank):
    fit = model.joint.measure(image)
    obs,w,x,initial,continued = model.fit_null(image,fit['source_fit']['params'])
    if min(fit['start_status']+fit['source_fit']['status'])<=0 or initial['status'] or continued['status'] or x[12]!=0:
        raise ValueError('invalid fit')
    records = []
    for offset in OFFSETS:
        p = shift(x,offset,model.step)
        rec = W.fixed_columns(model,bank,obs,w,p,image.max(),initial['vector_sha256'])[0]
        records.append(rec)
    return records


def run(config,row,i):
    meta = config['meta']
    cfg = meta['base']['config']
    ref = read_results(W.U.path(i))
    if (D.archive(ref,W.U.__file__,cfg['seed'])!=dict(W.U.inputs()[0],index=i)
            or ref['results']['images']!=row['images'][:2]):
        raise ValueError('wrong reference')
    L.setup(cfg)
    bank = R.fields(meta)
    out = dict(galaxy=row['galaxy'],images=row['images'][:2])
    for key,image in zip(W.KEYS,A.replay(row),strict=True):
        records = blind(S.model,image,bank)
        D.check(records[0]['scores'],ref['results'][key]['adjusted'])
        D.check(records[0]['light'],ref['results'][key]['light'])
        out[key] = records
    return out


def report(config,rows):
    meta = config['meta']
    cfg = meta['base']['config']
    grid = np.asarray(meta['grid'])
    tol = cfg['localization']
    print('# Are the wrong peaks tied to the source grid?\n')
    print('D-295 · [Original search](P6_arc_suppress.md). Refit the light and recompute the '
          'candidate and lens responses at each source origin. Keep the estimated lens, pixel '
          'weights, source grid spacing and physical halo grid fixed. Coordinates give shifts '
          'in source node spacings. Mean averages common candidate scores before ranking.\n')
    print('COSMOS | Origin | Error (″) | Gap | Injection peak | Control peak | Control shift (″) | Near')
    print('---|---|---:|---:|---:|---:|---:|---:')
    for i,row in enumerate(rows):
        doc = read_results(path(i))
        z = doc['results']
        if (D.archive(doc,__file__,cfg['seed'])!=dict(config,index=i)
                or z['images']!=row['images'][:2] or z['galaxy']!=row['galaxy']):
            raise ValueError('wrong result')
        a = np.array([[q['scores'] for q in z[k]] for k in W.KEYS])
        if a.shape!=(2,len(OFFSETS),2*len(grid)) or not np.isfinite(a).all():
            raise ValueError('invalid maps')
        pos = np.tile(grid,(2,1))
        d = np.linalg.norm(pos-row['position'],axis=1)
        near = d<=tol
        first = pos[a[0,0].argmax()]
        maps = np.concatenate([a,a.mean(axis=1,keepdims=True)],axis=1)
        for label,(c,v) in zip([f'{x:g}, {y:g}' for x,y in OFFSETS]+['mean'],maps.transpose(1,0,2),strict=True):
            drift = np.linalg.norm(first-pos[c.argmax()])
            gap = v[near].max()-v[~near].max()
            print(f"[{z['galaxy']}](../../results/p6/{path(i).name}) | {label} | {d[v.argmax()]:.4f} | "
                  f"{gap:+.4f} | {v.max():+.4f} | {c.max():+.4f} | {drift:.4f} | "
                  f"{'yes' if near[v.argmax()] else 'no'}")
    print(f"\nTolerance {tol:g} arcsec. Control shift measures movement from the original control winner. "
          "Moving a finite grid also moves its boundary. No detection threshold.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--write',type=int)
    i = ap.parse_args().write
    config,rows = inputs()
    if i is None:
        return report(config,rows)
    if not 0<=i<len(rows) or path(i).exists():
        raise ValueError('requires existing development pair and new path')
    cfg = config['meta']['base']['config']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=cfg['seed'],config=dict(config,index=i,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-292 paired source origins',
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
