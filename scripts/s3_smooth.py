"""Matched smooth-only development renders. Vary one macro block at a time."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.s3_familiarity import CFG, SIZES, load_models, train
from lenser import lens_alpha, provenance, s3_stream as S, s3_train as T, stats
from lenser.hashing import file_sha256
from lenser.results_io import write_results
from lenser.sim.deeplense_like import SimSettings

SEED = 2026121303
FIRST = ROOT / "results/p6/s3_smooth_v1.json"
N = 192
BLOCKS = {'radius': (0, 1), 'ellipticity': (1, 3), 'shear': (3, 5), 'multipoles': (5, 9)}


def variations(plain, actual):
    yield 'plain', plain
    for name, (start, stop) in BLOCKS.items():
        control = plain.clone()
        control[:, start:stop] = actual[:, start:stop]
        if name == 'multipoles':
            control[:, [5, 7]] *= plain[:, :1] / actual[:, :1]
        yield name, control
        held = actual.clone()
        held[:, start:stop] = plain[:, start:stop]
        if name == 'radius':
            held[:, [5, 7]] *= plain[:, :1] / actual[:, :1]
        yield 'fixed_' + name, held
    yield 'all', actual


def single_plane(macro, side, scale):
    x, y = S.raymap_theta(side, scale, dtype=macro.dtype)
    x, y = x.expand(len(macro), -1, -1), y.expand(len(macro), -1, -1)
    ax, ay = lens_alpha.alpha_macro(x, y, macro)
    return torch.stack([x - ax, y - ay], dim=1), {'macro': macro, 'pm': None}


def summarize(prob, los):
    def error(p):
        return (p.argmax(1) != 0).astype(float)

    def paired(delta):
        return stats.bootstrap_ci(lambda i: delta[i].mean(), len(delta), seed=SEED)

    out = {}
    for key, p in prob.items():
        out[key] = dict(false_alarm=float(error(p).mean()), mean_smooth=float(p[:, 0].mean()),
                        excess_vs_plain=paired(error(p) - error(prob['plain'])))
        if key.startswith('fixed_'):
            out[key]['all_minus_fixed'] = paired(error(prob['all']) - error(p))
    for name, mask in [('with_los', los), ('without_los_control', ~los)]:
        p, q = prob['stored'][mask], prob['all'][mask]
        out[name] = dict(n=int(mask.sum()), extra_false_alarms=paired(error(p) - error(q)),
                         mean_abs_smooth_change=float(np.abs(p[:, 0] - q[:, 0]).mean()))
    return out


@torch.no_grad()
def run(data, runs):
    cfg = yaml.safe_load((ROOT / CFG).read_text())
    models, refs = load_models([runs], 'cpu')
    pool = train.load_pool(data / 'sources/val_v1.npz', ROOT / cfg['sources']['val_record'], 'cpu')
    b, fg = [data / k / 'val/source' for k in ('bank', 'fg')]
    manifests = json.loads((ROOT / 'data/manifests/s3_m7_bank_inputs_v1.json').read_text())['merged']
    for path, key in [(b, 'bank_val'), (fg, 'fg_val')]:
        if file_sha256(path / 'BANK.json') != manifests[key]:
            raise ValueError(key)
    bank = T.Bank.from_folder(b, fg_folder=fg, verify=True)
    recipe = S.Recipe.from_settings(SimSettings.from_dict(json.loads((b / 'SPEC.json').read_text())['settings']))
    scaler = T.CondScaler.from_prior(cfg['prior'], recipe)
    meta = {m['index']: m for path in sorted(b.glob('shard_*.json')) for m in json.loads(path.read_text())}
    rng = np.random.default_rng(SEED)
    previous = json.loads(FIRST.read_text())['results']['ids']
    candidates = np.flatnonzero(~bank.r0 & ~np.isin(bank.index, previous))
    ids = rng.choice(candidates, N, replace=False)
    los = np.array([meta[int(bank.index[i])]['params'].get('n_los_halos', 0) > 0 for i in ids])
    if not los.any() or los.all():
        raise ValueError('missing control')
    plain = bank.macro[bank.r0]
    if not torch.equal(plain, plain[:1].expand_as(plain)):
        raise ValueError('nonconstant plain recipe')
    gen = torch.Generator().manual_seed(SEED)
    outputs = {str(n): {} for n in SIZES}
    residuals = []
    for start in range(0, N, 8):
        rows = ids[start:start+8]
        d = S.draw_paint(rng, np.zeros(len(rows), bool), cfg['prior'], recipe, len(pool['ident']))
        cond = torch.as_tensor(scaler(S.condition_vector(d, recipe)))
        sigma = T.background_sigma(d, recipe, bank.num_pix)
        state = gen.get_state()
        stored = bank.maps(rows, np.zeros(len(rows), int), 'cpu')
        planes = {k: single_plane(m, bank.num_pix, bank.base_pix)
                  for k, m in variations(plain[:1].expand(len(rows), -1), bank.macro[rows])}
        planes['stored'] = stored
        residuals.extend((stored[0] - planes['all'][0]).abs().flatten(1).amax(1).tolist())
        for key, (beta, analytic) in planes.items():
            gen.set_state(state)
            counts = S.paint(beta, d, pool, recipe, bank.num_pix, gen, cfg['batch']['supersampling'],
                             analytic=analytic)
            x = T.whiten(counts, sigma).unsqueeze(1).float()
            for name, model in zip(outputs, models):
                z = T.predict(model, x, cond, amp=False)
                if not np.isfinite(z).all():
                    raise ValueError('nonfinite logits')
                outputs[name].setdefault(key, []).append(torch.from_numpy(z).double().softmax(1).numpy())
    return dict(previous_sha256=file_sha256(FIRST), models=refs, manifests=manifests, source_sha256=file_sha256(data / 'sources/val_v1.npz'),
                ids=bank.index[ids].tolist(), los=los.tolist(),
                max_control_ray_error=float(np.max(np.array(residuals)[~los])),
                scores={n: summarize({k: np.concatenate(v) for k, v in parts.items()}, los)
                        for n, parts in outputs.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for arg in ['data', 'runs', 'out']:
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    prov = provenance.collect(seed=SEED, config=dict(n=N, blocks=BLOCKS, config_file=CFG, device='cpu'),
                              dataset_version='Stage 3 development bank v2', entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh destination')
    result = run(args.data, args.runs)
    write_results(args.out, results=result, provenance=prov)
    print(json.dumps(result['scores']['15000'], indent=2))
