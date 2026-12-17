"""D-201. Recalibrate on spent elliptical negatives and evaluate new grouped draws."""
import argparse
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_residual_cuts as R
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_matched_cuts_v1.yaml'
SPENT = ROOT/'results/p6/s3_residual_cuts_v1.json'


def lock(spent, cfg):
    z, scale = np.asarray([[R.features(g[0]) for g in v] for v in spent['scores']]).transpose(2,0,1)
    low = scale <= cfg['scale_split']
    cuts = {'historical': spent['calibration']['cuts']['historical']}
    cells = {}
    for name, mask in [('low',low), ('high',~low)]:
        bounds = []
        for score, use in zip(z, mask, strict=True):
            sample = np.sort(score[use])
            if len(sample):
                bounds.append(sample[-1-int(len(sample)*cfg['guard_fraction'])])
        if not bounds:
            raise ValueError('empty calibration bin')
        cuts[name] = max(bounds)
        cells[name] = mask.sum(1).tolist()
    split = z > np.where(low, cuts['low'], cuts['high'])
    budget = int(split.sum())
    cuts['pooled'] = np.sort(z.ravel())[-1-budget]
    pooled = z > cuts['pooled']
    if pooled.sum() != budget:
        raise ValueError('pooled cutoff tie changed calibration budget')
    return dict(cuts=cuts, cells=cells, split=split.sum(1).tolist(), pooled=pooled.sum(1).tolist())


def compare(batch, locked, cfg):
    current = R.evaluate(batch['scores'], batch['truth'], locked['cuts'], cfg)
    baseline = batch['evaluation']
    key = 'smooth_slope'
    def false(e):
        return e['views'][key]['split']['false']
    return dict(current=current, fewer_false=false(current)<false(baseline),
                screen=current['screen'] and false(current)<false(baseline))


def check_overlap(truth, spent):
    from scripts.s3_placement import D
    D.check(truth, spent['truth'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    inputs = (R.CONTROL, R.PLACEMENT, SPENT)
    control, placement, spent = map(read_results, inputs)
    old = spent['provenance']['config']
    parents = [file_sha256(p) for p in inputs]
    if old['parents'] != parents[:2] or any(t['provenance']['git_dirty'] for t in (control, placement, spent)):
        parser.error('invalid parents')
    cfg = dict(old['plan'], **yaml.safe_load(CONFIG.read_text()))
    if cfg['seed'] in {t['provenance']['seed'] for t in (control, placement, spent)}:
        parser.error('old seed')
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(plan=cfg, fingerprint=stamp, parents=parents),
                              dataset_version='P6 matched negative calibration development',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean code and new output')
    locked = lock(spent['results'], cfg)
    print('locked before new draws', locked, flush=True)
    batch = R.run(control['results'], placement['results'], cfg)
    check_overlap(batch['truth'], spent['results'])
    batch['locked'] = locked
    batch['comparison'] = compare(batch, locked, cfg)
    if stamp != provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out, results=batch, provenance=prov)
    print(read_results(args.out)['results']['comparison'])
