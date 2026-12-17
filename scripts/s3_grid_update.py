"""D-212. Freeze the linearised nuisance space and vary the halo gradient only."""
import argparse
from pathlib import Path
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_grid as G
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_grid_update_v1.yaml'
GRID = ROOT/'results/p6/s3_grid_v1.json'


def verify(old,prior):
    expected = [file_sha256(p) for p in (G.S.TRANSFER,G.STRESS,G.C.MANIFEST)]
    if prior['provenance']['config']['parents']!=expected or any(d['provenance']['git_dirty'] for d in (prior,old)):
        raise ValueError('invalid input')
    return expected+[file_sha256(GRID)]


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    old,prior = map(read_results,(G.S.TRANSFER,GRID))
    parents = verify(old,prior)
    overrides = yaml.safe_load(CONFIG.read_text())
    if set(overrides)!={'seed','groups','update_gradient'} or overrides['update_gradient'] is not True:
        parser.error('changed reference settings')
    cfg = dict(prior['provenance']['config']['plan'],**overrides)
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'],config=dict(plan=cfg,fingerprint=stamp,parents=parents),
                dataset_version='P6 grid gradient development',entry_point=__file__,repo_root=ROOT)
    if cfg['bucket']!=7 or prov['git_dirty'] or args.out.exists():
        parser.error('requires development pool, clean code and new output')
    result = G.run(cfg,old,exclude=prior['results'])
    if any(abs(result['cuts'][k]-v)>1.e-7 for k,v in prior['results']['cuts'].items()):
        raise ValueError('changed comparator cutoff')
    if stamp!=provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out,results=result,provenance=prov)
    print(read_results(args.out)['results']['evaluation'])
