"""D-187. Post hoc matched detector-plane control for the D-185 development sample."""
import argparse
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_source_light as L
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

PARENT = ROOT/'results/p6/s3_source_light_v1.json'


def outcomes(features, coeffs):
    x = (features[1]-coeffs['mean'])/coeffs['scale']
    z = x @ np.asarray(coeffs['weight']).T + coeffs['bias']
    power = np.exp(z - z.max(-1, keepdims=True))
    p = power/power.sum(-1, keepdims=True)
    return dict(accuracy=(z.argmax(-1) == np.arange(3)).mean(-1),
                brier=np.square(p-np.eye(3)).sum(-1).mean(-1))


def comparison(features, meta, old, plan):
    z = np.asarray(old['features'])
    if (old['split_hashes'] != meta['split_hashes'] or old['hashes'] != meta['hashes']
            or old['unconverged'] or meta['unconverged']
            or not np.allclose(features[..., :5], z[..., :5], rtol=1.e-9, atol=1.e-10)):
        raise ValueError('expected identical images and converged common fits')
    control = L.assess(features, plan)
    original = outcomes(z, old['fitted']['source'])
    detector = outcomes(features, control['fitted']['source'])
    n = plan['groups']
    draws = np.random.default_rng(plan['seed']+1).integers(n, size=(plan['bootstrap'], n))
    effects = {}
    for key, x in original.items():
        delta = x - detector[key]
        effects[key] = {name: dict(mean=v.mean(), ci=np.quantile(v[draws].mean(1), [.025, .975]).tolist())
                        for name, v in zip(L.VIEWS, delta)}
    return dict(source_minus_detector=effects, detector=control['methods']['source'],
                fitted=control['fitted']['source'], features=features.tolist(),
                split_hashes=meta['split_hashes'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    parent = read_results(PARENT)
    cfg = parent['provenance']['config']
    plan = cfg['plan']
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=plan['seed'], config=dict(inherited=cfg, plane='detector',
                              parent=file_sha256(PARENT), fingerprint=stamp),
                              dataset_version='P6 matched D-185 detector control', entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or parent['provenance']['git_dirty'] or args.out.exists():
        parser.error('requires clean inputs and fresh output')
    x, meta = L.render(plan, cfg['base'], cfg['mix'], plane='detector')
    result = comparison(x, meta, parent['results'], plan)
    if stamp != provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out, results=result, provenance=prov)
    saved = read_results(args.out)['results']
    print('detector', saved['detector']['knots'])
    print('source minus detector', saved['source_minus_detector'])
