"""D-242. Fresh location search from one image at a time, blinded to injections."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_prediction as D
from lenser import arc_search, provenance
from lenser.hashing import file_sha256
from lenser.results_io import write_results

P = D.P
S = P.S
CONFIG = ROOT/'configs/p6_s3_arc_search_v1.yaml'
PATH = ROOT/'results/p6/s3_arc_search_v1.json'
METHODS = ('weighted', 'joint', 'direction')


def plan():
    meta = D.plan()
    override = yaml.safe_load(CONFIG.read_text())
    if override['seed'] in {S.read_results(path)['provenance']['config']['config']['seed']
                             for path in (P.F.PATH, S.PRIOR, S.SECOND, S.REPEATED, S.ARC_RESULT,
                                          ROOT/'results/p6/s3_arc_basis_v1.json')}:
        raise ValueError('reused seed')
    cfg = dict(meta['config'], **override, arc_search=True)
    cfg['calibration_flags'] = int(np.floor(cfg['calibration_fraction']*cfg['cal_groups']))
    return dict(meta, config=cfg, search_parents=[file_sha256(p) for p in (CONFIG,D.PATH)])


def lock(rows, cfg, grid):
    k = cfg['calibration_flags']
    if len(rows)!=cfg['cal_groups'] or any(len(r['fits'])!=1 for r in rows):
        raise ValueError('invalid calibration')
    cuts = {}
    for arm in METHODS:
        high = S.matrix(rows,arm,grid)[0][:,0]
        cut = np.sort(high)[-k-1]
        if (high>cut).sum()!=k:
            raise ValueError('ambiguous threshold')
        cuts[arm] = float(cut)
    return cuts


def measure(task):
    return S.measure(task, score=lambda m, image:arc_search.scan(m,image,P.blur))


def run(meta):
    cfg = meta['config']
    chosen, omitted = S.select(cfg)
    n = cfg['cal_groups']
    grid = np.array(S.S.P.load('grid')[0]['grid'])
    with ProcessPoolExecutor(3, initializer=P.setup, initargs=(meta,)) as pool:
        def batch(items, calibration):
            rows = []
            for row in pool.map(measure, [(i, calibration) for i in items]):
                rows.append(row)
                if len(rows)%4==0:
                    print('calibration' if calibration else 'evaluation',len(rows),'/',len(items),flush=True)
            return rows
        cal = batch(chosen[:n],True)
        cuts = lock(cal,cfg,grid)
        print('locked',cuts,flush=True)
        rows = cal+batch(chosen[n:],False)
    S.verify(rows,cfg,omitted)
    return dict(rows=rows, cuts=cuts, omitted=omitted, grid=grid.tolist())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    meta = plan()
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=meta['config']['seed'], config=dict(meta, fingerprint=stamp),
        dataset_version='P6 joint multiview COSMOS development search', entry_point=__file__, repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('scipy','astropy','numba','scikit-learn'))
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean code and fresh output')
    result = run(meta)
    if stamp != provenance.code_fingerprint(ROOT) or plan() != meta:
        raise RuntimeError('changed inputs')
    write_results(args.out, results=result, provenance=prov)


if __name__ == '__main__':
    main()
