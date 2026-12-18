"""Spent-map control with a strictly separate collection of null training maps."""
import argparse
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_refined_report as F
from lenser.map_background import predictor, apply
from lenser import provenance
from lenser.hashing import file_sha256, assert_disjoint
from lenser.results_io import read_results, write_results

S = F.R.S
PARENTS = (S.PRIOR, S.SECOND, S.REPEATED, S.ARC_RESULT, ROOT/'results/p6/s3_arc_basis_v1.json')
OUT = ROOT/'results/p6/s3_map_background_v1.json'


STRICT = ROOT/'results/p6/s3_map_background_v2.json'


def plan(strict=False):
    cfg = F.R.plan()['config']
    return dict(config=cfg, gap=cfg['localization'] + (1.e-12 if strict else 0.), parents={p.name:file_sha256(p) for p in (*PARENTS, F.PATH)})


def load(meta):
    cfg, run = F.replay()
    if meta not in (plan(), plan(True)) or cfg != meta['config']:
        raise ValueError('inputs changed')
    n = cfg['cal_groups']
    training, grid = [], None
    for path in PARENTS:
        doc = read_results(path)
        p, res = doc['provenance'], doc['results']
        parent = p['config']['config']
        if p['git_dirty'] or not p['entry_point']['clean'] or parent['scan'] != cfg['scan']:
            raise ValueError('invalid training parent')
        grid = np.array(res['grid'])
        np.testing.assert_allclose(grid, run['grid'][:len(grid)], atol=1.e-12)
        training.extend(res['rows'][:parent['cal_groups']])
    if any(len(r['fits']) != 1 for r in training):
        raise ValueError('training requires calibration negatives')
    cal, test = run['rows'][:n], run['rows'][n:]
    for key in ('galaxy', 'source', 'macro', 'images'):
        def keys(rows):
            k = [v for r in rows for v in (r[key] if key == 'images' else [r[key]])]
            if len(set(k)) != len(k):
                raise ValueError('duplicate '+key)
            return set(k)
        assert_disjoint(dict(train=keys(training), calibration=keys(cal), test=keys(test)))
    train = np.array([r['fits'][0]['maps']['weighted'] for r in training])
    def maps(rows):
        return np.array([[f['old'][:len(grid)] for f in r['fits']] for r in rows])
    return grid, train, maps(cal)[:, 0], maps(test), test, run['cuts']['old']


def evaluate(meta):
    grid, train, cal, test, rows, old = load(meta)
    mu, w, shrink = predictor(train, grid, meta['gap'])
    k = meta['config']['calibration_flags']
    cuts = {}
    for name, x in apply(cal, mu, w).items():
        high = x.max(-1)
        cuts[name] = float(np.sort(high)[-k-1])
        if (high > cuts[name]).sum() != k:
            raise ValueError('ambiguous cutoff')
    if cuts['original'] != old:
        raise ValueError('reference mismatch')
    return dict(training=len(train), center=mu.tolist(), weights=w.tolist(), shrink=shrink, cuts=cuts,
                ids=[r['galaxy'] for r in rows], maps={k:v.tolist() for k,v in apply(test, mu, w).items()})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    meta = plan(strict=True)
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=meta['config']['seed'], config=dict(meta, fingerprint=stamp),
        dataset_version='P6 distant position control on archived maps',
        packages=provenance.DEFAULT_PACKAGES+('scikit-learn',), entry_point=__file__, repo_root=ROOT)
    if args.out.exists() or prov['git_dirty']:
        parser.error('requires clean code and new output')
    result = evaluate(meta)
    if stamp != provenance.code_fingerprint(ROOT) or plan(strict=True) != meta:
        raise RuntimeError('changed inputs')
    write_results(args.out, results=result, provenance=prov)


if __name__ == '__main__':
    main()
