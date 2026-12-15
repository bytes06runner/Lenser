"""D-178. Joint source bootstrap for D-176 strength contrasts, excluding same-source AUC pairs."""
import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_template_distance as D
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

DIST = ROOT / 'results/p6/s3_template_distance_v1.json'
SEED = 2026121502


def contrast(m, keys, strength, seed, n_boot=D.N_BOOT):
    """m[lens, draw, label]. Each draw uses only disjoint-source positive/negative pairs."""
    if m.shape != (len(keys), 2, 2) or not np.isfinite(m).all() or not np.isfinite(strength).all():
        raise ValueError('invalid margins or distances')
    unique, inv = np.unique(keys, return_inverse=True)
    members = np.split(np.argsort(inv, kind='stable'), np.cumsum(np.bincount(inv))[:-1])
    paired = D.N.wins(m[:, ::-1, 1] - m[:, :, 0]).mean(1)
    wins = D.N.wins(m[:, None, :, 1] - m[None, :, :, 0]).mean(2)
    independent = keys[:, None] != keys[None, :]
    rng = np.random.default_rng(seed)

    def stats(rows):
        w = np.bincount(rows, minlength=len(keys))
        weights = w[:, None] * w[None, :] * independent
        if not weights.sum():
            raise ValueError('no distinct source pairs')
        return np.array([paired[rows].mean(), (weights*wins).sum()/weights.sum()])

    def halves(rows):
        high = strength[rows] > np.median(strength[rows])
        return stats(rows[high]), stats(rows[~high])

    high, low = halves(np.arange(len(keys)))
    boot = []
    for _ in range(n_boot):
        ix = np.concatenate([members[j] for j in rng.integers(len(unique), size=len(unique))])
        a, b = halves(ix)
        boot.append(a-b)
    ci = np.quantile(boot, [.025, .975], axis=0)
    return {name: dict(upper=high[i], lower=low[i], difference=high[i]-low[i], ci95=ci[:, i].tolist())
            for i, name in enumerate(('paired_win', 'distinct_source_auc'))}


def run(cache):
    original, distance = read_results(D.PARENT), read_results(DIST)
    if (original['provenance']['git_dirty'] or distance['provenance']['git_dirty']
            or distance['results']['parent_sha256'] != file_sha256(D.PARENT)
            or distance['results']['columns'] != ['raw', 'shift', 'affine']):
        raise ValueError('distance provenance mismatch')
    groups = {}
    for i, kind in enumerate(D.N.KINDS):
        path = cache / (kind + '.npz')
        if file_sha256(path) != original['results']['groups'][kind]['sha256']:
            raise ValueError('incorrect cache')
        part = distance['results']['groups'][kind]
        with np.load(path) as f:
            take = ~f['double_poisson']
            if f['ids'][take].tolist() != part['ids']:
                raise ValueError('lens order mismatch')
            z = f['logits'][take, :2, :2].astype(float)
            keys = f['keys'][take]
        m = z[..., 1] - z[..., 0]
        out = contrast(m, keys, np.array(part['distances'])[:, 2], SEED+i)
        for key in ('upper', 'lower'):
            if not np.isclose(out['paired_win'][key], part['scores'][key]['paired_win']):
                raise ValueError('paired response mismatch')
        groups[kind] = out
        print(kind, out, flush=True)
    return dict(groups=groups, distance_record=file_sha256(DIST), noise_record=file_sha256(D.PARENT))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('cache', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    prov = provenance.collect(seed=SEED, config=dict(n_boot=D.N_BOOT, recompute_median=True,
                              exclude_same_source=True), dataset_version='Stage 3 template strength contrast',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh output')
    write_results(args.out, results=run(args.cache), provenance=prov)
