"""D-235 blind factorial test. Only the renderer and scoring harness see truth."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_direction as D
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import write_results
from lenser.refinement import nested_grid

S = D.S
CONFIG = ROOT/'configs/p6_s3_refined_v1.yaml'
ARMS = ('old','corrected','old_fine','corrected_fine')


def plan():
    cfg = S.plan(basis=True)['config']
    settings = yaml.safe_load(CONFIG.read_text())
    if settings['seed'] in {cfg['seed'],S.plan()['config']['seed'],S.plan(local=True)['config']['seed'],
                            S.plan(repeat=True)['config']['seed'],S.plan(conjugate=True)['config']['seed']}:
        raise ValueError('used base seed')
    for k in ('seed','groups','cal_groups'):
        cfg[k] = settings.pop(k)
    cfg['refinement'] = settings
    cfg['calibration_flags'] = int(np.floor(cfg['cal_groups']*cfg['calibration_fraction']))
    return dict(config=cfg,parents=[file_sha256(p) for p in (CONFIG,ROOT/'results/p6/s3_arc_basis_v1.json',
                ROOT/'results/p6/s3_direction_v1.json',S.PRIOR,S.SECOND,S.REPEATED,S.ARC_RESULT,S.S.P.G.C.MANIFEST)])


def grid_for(cfg):
    return nested_grid(cfg['scan'],cfg['refinement']['subdivide'])


def matrices(rows,arm,cfg):
    fine = arm.endswith('_fine')
    key = arm.removesuffix('_fine')
    grid = grid_for(cfg)
    z = np.asarray([[f[key] for f in r['fits']] for r in rows])
    if z.shape[-1]!=len(grid) or not np.isfinite(z).all():
        raise ValueError('bad map')
    if not fine:
        z = z[:,:,:len(cfg['scan']['radii'])*cfg['scan']['angles']]
    return z.max(-1),grid[z.argmax(-1)]


def lock(rows,cfg):
    if len(rows)!=cfg['cal_groups'] or any(len(r['fits'])!=1 for r in rows):
        raise ValueError('invalid calibration groups')
    cuts = {}
    k = cfg['calibration_flags']
    for arm in ARMS:
        z = matrices(rows,arm,cfg)[0][:,0]
        cut = np.sort(z)[-k-1]
        if (z>cut).sum()!=k:
            raise ValueError('ambiguous cutoff')
        cuts[arm] = cut
    return cuts


def setup(cfg):
    from lenser.refinement import NestedSearch
    global search
    S.setup(cfg)
    search = NestedSearch(S.model,S.S.cosmo,cfg['refinement'])


def measure(task):
    return S.measure(task,score=search)


def run(cfg):
    selected,omitted = S.select(cfg)
    n = cfg['cal_groups']
    with ProcessPoolExecutor(3,initializer=setup,initargs=(cfg,)) as pool:
        def batch(items,calibration):
            rows = []
            for r in pool.map(measure,[(i,calibration) for i in items]):
                rows.append(r)
                if len(rows)%4==0:
                    print('calibration' if calibration else 'test',len(rows),'/',len(items),flush=True)
            return rows
        cal = batch(selected[:n],True)
        cuts = lock(cal,cfg)
        print('locked',cuts,flush=True)
        rows = cal+batch(selected[n:],False)
    S.verify(rows,cfg,omitted)
    return dict(cuts=cuts,grid=grid_for(cfg).tolist(),rows=rows,omitted=omitted)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    meta = plan()
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=meta['config']['seed'],config=dict(meta,fingerprint=stamp),
        dataset_version='P6 nested search COSMOS development',
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy','scikit-learn'),
        entry_point=__file__,repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('clean code and fresh output required')
    result = run(meta['config'])
    if stamp!=provenance.code_fingerprint(ROOT) or meta!=plan():
        raise RuntimeError('changed inputs')
    write_results(args.out,results=result,provenance=prov)
