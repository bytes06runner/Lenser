"""Audit development predictions and combine strata while preserving shared lens identities."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.s3_familiarity import CFG, REPEATS, SEED, SIZES
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import write_results

PIN = 'f26ad99239c601659f5376fed2ef51659d0d5642'
STRATA = ('clean', 'shifted_plain', 'shifted_random')


def combine(clean, plain, random, fraction):
    """Inputs per lens, already averaged over paints. Resample matched rows within lens type."""
    if clean.shape != plain.shape or not len(random) or not len(clean):
        raise ValueError('inconsistent strata')
    rng = np.random.default_rng(SEED)
    plain_share = len(plain) / (len(plain) + len(random))
    a = fraction * clean + (1 - fraction) * plain_share * plain
    b = (1 - fraction) * (1 - plain_share) * random
    boot = []
    for _ in range(2000):
        boot.append(a[rng.integers(len(a), size=len(a))].mean(0) +
                    b[rng.integers(len(b), size=len(b))].mean(0))
    return dict(gap=(a.mean(0) + b.mean(0)).tolist(), ci95=np.quantile(boot, [.025, .975], axis=0).tolist())


def gaps(p):
    # repeats x matched rows x models x bands x classes x probabilities
    correct = (p.argmax(-1) == np.arange(3)).mean(axis=(0, 4))
    delta = correct[:, :, :-1] - correct[:, :, -1:]
    weights = np.tril(np.tile(np.diff((0,) + SIZES), (3, 1))) / np.array(SIZES)[:, None]
    return (delta * weights).sum(-1), delta[:, :, 0]


def review(folder):
    src = folder / 'familiarity.json'
    doc = json.loads(src.read_text())
    prov, r = doc['provenance'], doc['results']
    cfg = yaml.safe_load((ROOT / CFG).read_text())
    if (prov['git_dirty'] or not prov['git_commit'].startswith(PIN) or prov['seed'] != SEED or
            prov['config'] != dict(cfg=cfg, sizes=list(SIZES), repeats=REPEATS)):
        raise ValueError('unexpected provenance')
    ref = json.loads((ROOT / 'results/p6/s3_bank_development_v1.json').read_text())['results']
    for m in ref['model_inputs'].values():
        if r['models'][str(m['n_lenses'])] != dict(record=m['training_sha256'], state=m['state_sha256']):
            raise ValueError('unexpected model')
    if r['manifests'] != ref['bank_manifests'] or r['source_sha256'] != ref['source_sha256']:
        raise ValueError('unexpected inputs')
    all_rows = np.asarray(r['rows'])
    if (all_rows.shape != (2000, 4) or not np.array_equal(all_rows[:, -1], np.arange(2000))
            or np.unique(all_rows[:, :3]).size != 6000 or (all_rows[:, :3] < [0, 5000, 15000]).any()
            or (all_rows[:, :3] >= SIZES).any()):
        raise ValueError('invalid assignments')
    assignments, parts, control = {}, [], {}
    for name in STRATA:
        path = folder / (name + '.npz')
        if file_sha256(path) != r[name]['predictions_sha256']:
            raise ValueError('bad digest')
        with np.load(path, allow_pickle=False) as f:
            p, rows = f['probabilities'], f['rows']
        if (p.shape != (REPEATS, r[name]['n_pairs'], 3, 4, 3, 3) or len(rows) != p.shape[1]
                or not np.array_equal(rows, all_rows[rows[:, -1]]) or (p < 0).any()
                or not np.allclose(p.sum(-1), 1, atol=2e-7, rtol=0)):
            raise ValueError('invalid predictions')
        assignments[name] = rows[:, -1]
        if name != 'shifted_random':
            control[name] = float(np.ptp(p[..., 0, :], axis=3).max())
        parts.append(gaps(p))
        for i, size in enumerate(SIZES):
            for j, field in enumerate(('training_minus_validation', 'shared_minus_validation')):
                if not np.isclose(parts[-1][j][:, i].mean(), r[name]['accuracy'][str(size)][field]['mean']):
                    raise ValueError('inconsistent accuracy')
    a, b, c = assignments.values()
    if not np.array_equal(a, b) or not np.array_equal(np.sort(np.r_[b, c]), np.arange(len(all_rows))):
        raise ValueError('stratum identity mismatch')
    batch = cfg['batch']
    fraction = round(batch['batch_size'] * batch['clean_share']) / batch['batch_size']
    return dict(sizes=SIZES, control_max_smooth_probability_spread=control,
                clean_weight=fraction, raw_sha256=file_sha256(src),
                full=combine(*(x[0] for x in parts), fraction),
                common=combine(*(x[1] for x in parts), fraction))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    prov = provenance.collect(seed=SEED, config={'pilot': PIN}, dataset_version='Stage 3 paired development',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires a clean checkout and fresh target')
    result = review(args.folder)
    write_results(args.out, results=result, provenance=prov)
    print(json.dumps(result, indent=2))
