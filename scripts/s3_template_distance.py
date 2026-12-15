"""D-176. Does a large native-pixel perturbation predict single-image CDM ranking?

This validation diagnostic knows both noiseless templates. It is never a feature
for the network, a detection threshold, or a fit to an observed lens.
"""
import argparse
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_noise_controls as N
from scripts.s3_lens_eval import auc
from lenser import provenance, s3_stream as S
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

PARENT = ROOT / 'results/p6/s3_noise_controls_v1.json'
SEED = 2026121501
N_BOOT = 2000


def distances(smooth, injected, background_counts):
    """Template distances in a fixed diagonal metric under the smooth hypothesis."""
    a, b = (np.asarray(img, dtype=float) for img in (smooth, injected))
    if a.shape != b.shape or a.ndim != 2 or not np.isfinite(background_counts) or background_counts <= 0:
        raise ValueError('invalid templates or noise')
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError('nonfinite template')
    # Single Gaussian photon approximation plus independent Gaussian background.
    scale = np.sqrt(np.abs(a) + background_counts**2)
    delta = ((b-a)/scale).ravel()
    gy, gx = np.gradient(a)
    y, x = np.meshgrid(*(np.linspace(-1, 1, n) for n in a.shape), indexing='ij')
    directions = [np.ones_like(a), a, gx, gy, x*gx, y*gx, x*gy, y*gy]
    design = np.column_stack([(d/scale).ravel() for d in directions])
    norms = np.linalg.norm(design, axis=0)
    design /= np.where(norms > 0, norms, 1.)
    def residual(matrix):
        coef = np.linalg.lstsq(matrix, delta, rcond=1.e-9)[0]
        return np.linalg.norm(delta - matrix @ coef)
    raw, shift, affine = np.linalg.norm(delta), residual(design[:, :4]), residual(design)
    if affine > shift + 1.e-7*(1+raw) or shift > raw + 1.e-7*(1+raw):
        raise ValueError('projection increased residual')
    return raw, shift, affine


def native(b, rows, label, d, pool, recipe, ss):
    """Capture the instrument counts before resampling mixes detector pixels."""
    if d['double_poisson'].any() or d['clean'].any():
        raise ValueError('shifted single-noise recipe required')
    beta, analytic = b.maps(rows, np.full(len(rows), label), 'cpu')
    out = [None]*len(rows)
    original = S._noise

    def capture(flux, draw, indices, generator):
        if generator != 'expected':
            raise ValueError('noisy templates')
        counts = original(flux, draw, indices, generator)
        for idx, image in zip(indices, counts):
            if out[idx] is not None:
                raise ValueError('duplicate native image')
            out[idx] = image.numpy().copy()
        return counts

    with patch.object(S, '_noise', capture):
        rendered = S.paint(beta, d, pool, recipe, b.num_pix, None, ss, noise=False, analytic=analytic)
    if any(v is None for v in out):
        raise ValueError('missing instrument image')
    return out, rendered


def ranking(m, keys, seed, n_boot=N_BOOT):
    """Paired wins and across-scene AUC from the same CDM-minus-smooth margin."""
    unique, inv = np.unique(keys, return_inverse=True)
    members = np.split(np.argsort(inv, kind='stable'), np.cumsum(np.bincount(inv))[:-1])
    crossed = N.wins(m[:, ::-1, 1] - m[:, :, 0]).mean(1)
    def sample(ix):
        scores = m[ix]
        return (crossed[ix].mean(),
                np.mean([auc(scores[:, j, 0], scores[:, j, 1]) for j in (0, 1)]))
    obs = sample(slice(None))
    rng = np.random.default_rng(seed)
    boot = np.array([sample(np.concatenate([members[j] for j in
                    rng.integers(len(unique), size=len(unique))])) for _ in range(n_boot)])
    return dict(n=len(keys), clusters=len(unique), paired_win=obs[0], auc=obs[1],
                paired_ci=np.quantile(boot[:, 0], [.025, .975]).tolist(),
                auc_ci=np.quantile(boot[:, 1], [.025, .975]).tolist())


def summarize(dists, z, keys, seed, n_boot=N_BOOT):
    m = z[:, :2, :2, 1].astype(float) - z[:, :2, :2, 0]
    if not np.isfinite(m).all() or not np.isfinite(dists).all():
        raise ValueError('invalid scores')
    cut = np.median(dists[:, 2])
    low = dists[:, 2] <= cut
    masks = {'all': np.ones(len(low), bool), 'lower': low, 'upper': ~low}
    result = {}
    for j, (name, mask) in enumerate(masks.items()):
        if not np.any(mask):
            raise ValueError('empty distance group')
        result[name] = ranking(m[mask], keys[mask], seed + j, n_boot)
        result[name]['median_distances'] = np.median(dists[mask], axis=0).tolist()
    return result


@torch.no_grad()
def run(data, control, cache, cfg):
    doc = read_results(PARENT)
    src = doc['results']
    model, b, recipe, pool, kinds = N.verified_inputs(data, control, cfg)
    if (doc['provenance']['git_dirty'] or src['model_sha256'] != N.train.sha_state(model)
            or src['primary_sha256'] != file_sha256(N.PRIMARY)
            or src['source_sha256'] != file_sha256(data/'sources/val_v1.npz')
            or not np.array_equal(b.index, np.arange(len(b)))):
        raise ValueError('noise record mismatch')
    groups = {}
    for g, kind in enumerate(N.KINDS):
        rec = src['groups'][kind]
        p = cache / (kind + '.npz')
        if file_sha256(p) != rec['sha256']:
            raise ValueError('cache mismatch')
        with np.load(p) as f:
            ids, keys, z, dp = [f[k] for k in ('ids', 'keys', 'logits', 'double_poisson')]
        draw = S.draw_paint(np.random.default_rng(N.SEED + 10*(g+1)), np.zeros(len(ids), bool),
                            cfg['prior'], recipe, len(pool['ident']))
        if (ids.tolist() != rec['ids'] or not np.all(kinds[ids] == kind)
                or not np.array_equal(dp, draw['double_poisson'])
                or not np.array_equal(keys, N.clusters(ids, draw['family'], draw['galaxy']))):
            raise ValueError('scene mismatch')
        ix = np.flatnonzero(~dp)
        dist = []
        max_discrepancy = 0.
        scaler = N.T.CondScaler.from_prior(cfg['prior'], recipe)
        for start in range(0, len(ix), 8):
            rows = ix[start:start+8]
            d = {k: v[rows] for k, v in draw.items()}
            (a, a_view), (b1, b_view) = [native(b, ids[rows], label, d, pool, recipe, cfg['batch']['supersampling'])
                     for label in (0, 1)]
            # Verify reconstructed, resampled noiseless views against the original logits.
            sigma = N.T.background_sigma(d, recipe, b.num_pix)
            cond = torch.as_tensor(scaler(S.condition_vector(d, recipe)))
            x = torch.stack([N.T.whiten(v, sigma) for v in (a_view, b_view)], dim=1)
            logits = model(x.flatten(0, 1).unsqueeze(1).float(), cond.repeat_interleave(2, 0))
            error = np.abs(logits.numpy().reshape(-1, 2, 3) - z[rows, 2, :2]).max()
            if not np.isfinite(error) or error > 5.e-4:
                raise ValueError(f'noiseless scene replay failed: {error}')
            max_discrepancy = max(max_discrepancy, float(error))
            dist.extend(distances(s, u, noise) for s, u, noise in
                        zip(a, b1, d['background_rms'] * d['exp_time']))
        result = summarize(np.asarray(dist), z[ix], keys[ix], SEED + g*10)
        groups[kind] = dict(ids=ids[ix].tolist(), max_replay_error=max_discrepancy,
                            distances=np.asarray(dist).tolist(), scores=result)
        print(kind, [(k, r['n'], r['median_distances'][-1], r['paired_win'], r['auc'])
                     for k, r in result.items()], flush=True)
    return dict(groups=groups, parent_sha256=file_sha256(PARENT), columns=['raw', 'shift', 'affine'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('data', 'control', 'cache', 'out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(3)
    torch.set_num_interop_threads(1)
    cfg = yaml.safe_load((ROOT / N.CFG).read_text())
    prov = provenance.collect(seed=SEED, config=dict(cfg=cfg, exclude_double_poisson=True, n_boot=N_BOOT,
                              device='cpu', split='within-recipe median affine distance'),
                              dataset_version='Stage 3 validation template distance',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh output')
    write_results(args.out, results=run(args.data, args.control, args.cache, cfg), provenance=prov)
