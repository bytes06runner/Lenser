"""D-249. Refit lens and source jointly on an extended source grid before scanning."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_search_report as R
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

B = R.B
PARTS = 3


def path(part):
    return ROOT/f'results/p6/s3_arc_wide_v1_part{part}.json'


def plan(part):
    meta = B.plan()
    cfg = meta['config']
    cfg['nodes'] = 2*cfg['nodes']-1
    return dict(**meta,part=part,parts=PARTS,parent=file_sha256(B.PATH),
                calibration=file_sha256(path(0)) if part else None)


def subset(run,cfg,part):
    c = cfg['cal_groups']
    return run['rows'][:c] if not part else run['rows'][c+part-1::PARTS]


def measure(row):
    data = []
    B.P.V.verify_scene(row,data)
    fits = [B.arc_search.scan(B.S.model,image,B.P.blur) for _,image in data]
    return dict(galaxy=row['galaxy'],images=row['images'],fits=fits)


def replay(part,run,grid):
    doc = read_results(path(part))
    p,result = doc['provenance'],doc['results']
    meta = plan(part)
    if p['git_dirty'] or not p['entry_point']['clean'] or any(
            p['config'][k]!=v for k,v in meta.items()):
        raise ValueError('bad provenance')
    rows = result['rows']
    for old,new in zip(subset(run,meta['config'],part),rows,strict=True):
        if any(old[k]!=new[k] for k in ('galaxy','images')) or len(old['fits'])!=len(new['fits']):
            raise ValueError('wrong exposure')
        for f in new['fits']:
            if (f['device']!=meta['settings']['device'] or not f['optical_rel']<1.e-5 or
                bool(min(f['statuses'])<=0 or f['initial']['status'] or f['continued']['status'])!=f['failed']):
                raise ValueError('invalid scan')
            g,h = np.array(f['dot']),np.array(f['energy'])
            if (g.shape!=(len(grid),) or h.shape!=g.shape or not np.all(h>0)
                    or not np.isfinite([g,h]).all() or not np.isfinite(f['rms']) or f['rms']<1.
                    or set(f['maps'])!=set(B.METHODS) or any(
                    np.shape(v)!=g.shape or not np.isfinite(v).all() for v in f['maps'].values())):
                raise ValueError('invalid search map')
            np.testing.assert_allclose((g-h/2)/f['rms']**2,f['maps']['joint'])
            np.testing.assert_allclose(g/np.sqrt(h)/f['rms'],f['maps']['direction'])
    if not part and B.lock(rows,meta['config'],grid)!=result['cuts']:
        raise ValueError('changed calibration')
    return result,p['config']['fingerprint']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('part',type=int,choices=range(PARTS+1))
    part = parser.parse_args().part
    meta = plan(part)
    cfg,run,grid = R.replay()
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'],config=dict(meta,fingerprint=stamp),
        dataset_version='D-242 source support replay',packages=provenance.DEFAULT_PACKAGES+
        ('numba','scipy','astropy','scikit-learn'),entry_point=__file__,repo_root=ROOT)
    if prov['git_dirty'] or path(part).exists():
        raise ValueError('requires clean code and new output')
    if part:
        cal, old = replay(0,run,grid)
        if old != stamp:
            raise ValueError('changed code since calibration')
        cuts = cal['cuts']
    jobs = subset(run,cfg,part)
    rows = []
    with ProcessPoolExecutor(4, initializer=B.P.setup, initargs=(meta,)) as pool:
        for row in pool.map(measure,jobs):
            rows.append(row)
            if len(rows)%4==0:
                print('part',part,len(rows),'/',len(jobs),flush=True)
    if not part:
        cuts = B.lock(rows,cfg,grid)
    if stamp!=provenance.code_fingerprint(ROOT) or plan(part)!=meta:
        raise RuntimeError('changed inputs')
    write_results(path(part),results=dict(rows=rows,cuts=cuts),provenance=prov)


if __name__=='__main__':
    main()
