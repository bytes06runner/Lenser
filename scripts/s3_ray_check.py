"""Spot check D-173 CDM margins against direct subpixel ray shooting.

Keep the renderer, recipe, whitening and network fixed. Vary only where
subpixel rays land. This is a small numerical diagnostic on development data.
"""
import argparse
import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_noise_controls as N
from lenser import provenance, s3_stream as S
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results
from lenser.sim import bank, deeplense_like as dl, raymap

RECORD = ROOT / 'results/p6/s3_noise_controls_v1.json'
SEED = 2026121403
LIMIT = 2
MIN_SCALE = .1


def choose(draw):
    # Bound the CPU cost and avoid rate-dependent consumption of Poisson draws.
    return np.flatnonzero((draw['pixel_scale'] >= MIN_SCALE) & ~draw['double_poisson'])[:LIMIT]


def direct_rays(lens, kwargs, x, y, shift):
    """beta = theta - alpha(theta - shift), in the original source frame."""
    dx, dy = shift[0].double().numpy()
    xs = x.double().numpy().ravel() - dx
    ys = y.double().numpy().ravel() - dy
    bx, by = lens.ray_shooting(xs, ys, kwargs)
    return tuple(torch.as_tensor(v.reshape(1, *x.shape), dtype=x.dtype) for v in (bx + dx, by + dy))


def map_check(saved, direct, delta):
    # Smooth maps are float32. Injection differences are float16.
    tolerance = (1.e-6, 1.e-3) if delta else (1.e-6, 1.e-6)
    return dict(max_abs_arcsec=float(abs(saved - direct).max()),
                matches=bool(np.allclose(saved, direct, atol=tolerance[0], rtol=tolerance[1])))


def render_pair(b, i, label, world, parts, d, pool, recipe, ss, seed):
    beta, analytic = b.maps(np.array([i]), np.array([label]), 'cpu')
    lens = world._lens_model(parts.lens_list, parts.lens_redshifts)
    rays = []
    def exact(_beta, _pix, x, y, shift, _analytic):
        if not rays:
            rays.append(direct_rays(lens, parts.lens_kw, x, y, shift))
        return rays[0]

    def paint():
        return torch.cat([S.paint(beta, d, pool, recipe, b.num_pix,
                          torch.Generator().manual_seed(seed + j), ss, noise=j != 2, analytic=analytic)
                          for j in range(3)])
    stored = paint()
    # Scope the substitution to one lens, class and fixed observing geometry.
    with patch.object(S, 'interp_deflection', exact):
        reference = paint()
    if not rays:
        raise ValueError('direct path was not used')
    return torch.stack([stored, reference])


def compare(z):
    # [method, label, draw, output]
    margin = z[..., 1].astype(float) - z[..., 0]
    delta = margin[:, 1] - margin[:, 0]
    return dict(stored_change=delta[0].tolist(), direct_change=delta[1].tolist(),
                abs_difference=abs(delta[0] - delta[1]).tolist(),
                sign_changed=(np.sign(delta[0]) != np.sign(delta[1])).tolist())


@torch.no_grad()
def run(data, control, cfg):
    ref = read_results(RECORD)
    model, b, recipe, pool, kinds = N.verified_inputs(data, control, cfg)
    if ref['provenance']['git_dirty'] or N.train.sha_state(model) != ref['results']['model_sha256']:
        raise ValueError('unverified parent')
    if not np.array_equal(b.index, np.arange(len(b))):
        raise ValueError('unexpected index order')
    spec = json.loads((data / 'bank/val/source/SPEC.json').read_text())
    sim = dl.DeepLenseLikeSimulator(dl.SimSettings.from_dict(spec['settings']))
    rows = []
    for g, kind in enumerate(N.KINDS):
        ids = ref['results']['groups'][kind]['ids']
        draw = S.draw_paint(np.random.default_rng(N.SEED + 10*(g+1)), np.zeros(len(ids), bool),
                            cfg['prior'], recipe, len(pool['ident']))
        for j in choose(draw):
            i = ids[j]
            if kinds[i] != kind:
                raise ValueError('wrong simulation recipe')
            d = {name: values[j:j+1] for name, values in draw.items()}
            seed = bank.lens_seed(spec['base_seed'], spec['split_id'], i)
            world, parts, _, _ = bank.triplet_parts(sim, spec['world'], seed, spec['r0_share'])
            smooth, cdm = [raymap.ray_map(world, parts[name]) for name in ('no_sub', 'cdm')]
            row = dict(kind=kind, lens=i, pixel_scale=d['pixel_scale'][0],
                       smooth=map_check(b.beta[i].numpy(), smooth, False),
                       delta=map_check(b.delta[i, 0].numpy(), smooth-cdm, True))
            rows.append(row)
            if not (row['smooth']['matches'] and row['delta']['matches']):
                print(kind, i, 'regenerated center maps differ', flush=True)
                continue
            raw = torch.stack([render_pair(b, i, k, world, parts[name], d, pool, recipe,
                               cfg['batch']['supersampling'], SEED + 4*i)
                               for k, name in enumerate(('no_sub', 'cdm'))], dim=1)
            sigma = N.T.background_sigma(d, recipe, b.num_pix)
            x = N.T.whiten(raw.reshape(-1, b.num_pix, b.num_pix), sigma).unsqueeze(1).float()
            scale = N.T.CondScaler.from_prior(cfg['prior'], recipe)
            c = torch.as_tensor(scale(S.condition_vector(d, recipe))).repeat(len(x), 1)
            z = model(x, c).reshape(2, 2, 3, 3).numpy()
            if not np.isfinite(z).all():
                raise ValueError('nonfinite prediction')
            row.update(compare(z))
            print(kind, i, row['sign_changed'], flush=True)
    tested = [r for r in rows if 'sign_changed' in r]
    return dict(rows=rows, parent_sha256=file_sha256(RECORD), n_checked=len(tested),
                flips_by_draw=np.sum([r['sign_changed'] for r in tested], axis=0).tolist() if tested else None)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('data', 'control', 'out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    cfg = yaml.safe_load((ROOT / N.CFG).read_text())
    prov = provenance.collect(seed=SEED, config=dict(cfg=cfg, per_kind=LIMIT, min_scale=MIN_SCALE,
                              draws=['coupled_a', 'coupled_b', 'noiseless'], device='cpu'),
                              dataset_version='Stage 3 validation ray check', entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh output')
    write_results(args.out, results=run(args.data, args.control, cfg), provenance=prov)
