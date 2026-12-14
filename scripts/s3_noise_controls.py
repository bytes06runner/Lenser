"""D-173. Repeat the same validation scenes with independent detector noise and noiseless counts."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.s3_lens_views import CFG, T, S, train, SimSettings
from scripts.s3_operating_point import clusters
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

PRIMARY = ROOT / 'results/p6/s3_lens_groups_v1.json'
SEED = 2026121401
KINDS = ('plain', 'deeplensesim_point_masses', 'pyhalo_cdm')
N = 256


def verified_inputs(data, run, cfg):
    ref = read_results(PRIMARY)['results']['models']['teacher_off']
    if file_sha256(run / 'results.json') != ref['record']:
        raise ValueError('wrong control')
    doc = read_results(run / 'results.json')
    if doc['provenance']['git_dirty'] or train.apply_ablation(cfg, 'teacher_off')[0] != doc['provenance']['config']['cfg']:
        raise ValueError('unexpected control provenance')
    model = T.FiLMResNet18(pretrained=False)
    model.load_state_dict(torch.load(run / 'student.pt', map_location='cpu', weights_only=True)['state'])
    if train.sha_state(model) != ref['state']:
        raise ValueError('wrong student')
    b, fg = [data / k / 'val/source' for k in ('bank', 'fg')]
    manifests = doc['results']['fingerprint']['bank_manifests']
    for path, key in [(b, 'bank_val'), (fg, 'fg_val')]:
        if file_sha256(path / 'BANK.json') != manifests[key]:
            raise ValueError(key)
    bank = T.Bank.from_folder(b, fg_folder=fg, verify=True)
    recipe = S.Recipe.from_settings(SimSettings.from_dict(json.loads((b / 'SPEC.json').read_text())['settings']))
    pool = train.load_pool(data / 'sources/val_v1.npz', ROOT / cfg['sources']['val_record'], 'cpu')
    meta = {}
    for name, h in json.loads((b / 'BANK.json').read_text())['files'].items():
        if name.endswith('.json'):
            if file_sha256(b / name) != h:
                raise ValueError(name)
            for item in json.loads((b / name).read_text()):
                meta[item['index']] = item
    kinds = np.array([meta[i]['world'].get('substructure_model', 'plain') for i in bank.index])
    if not np.array_equal(kinds == 'plain', bank.r0):
        raise ValueError('lens flag mismatch')
    return model.eval(), bank, recipe, pool, kinds


@torch.no_grad()
def render(model, bank, recipe, pool, cfg, ids, seed):
    d = S.draw_paint(np.random.default_rng(seed), np.zeros(len(ids), bool), cfg['prior'], recipe, len(pool['ident']))
    scaler = T.CondScaler.from_prior(cfg['prior'], recipe)
    cond = scaler(S.condition_vector(d, recipe))
    streams = [torch.Generator().manual_seed(seed + j) for j in (1, 2)]
    features, logits = [], []
    replay_max = 0.
    for start in range(0, len(ids), 8):
        ix = slice(start, start + 8)
        rows = ids[ix]
        sub = {k: v[ix] for k, v in d.items()}
        sigma = T.background_sigma(sub, recipe, bank.num_pix)
        states = [g.get_state() for g in streams]
        images = []
        for label in range(3):
            beta, analytic = bank.maps(rows, np.full(len(rows), label), 'cpu')
            def paint(gen):
                return S.paint(beta, sub, pool, recipe, bank.num_pix, gen,
                               cfg['batch']['supersampling'], noise=gen is not None, analytic=analytic)
            for g, state in zip(streams, states):
                images.append(paint(g.set_state(state)))
            images.append(paint(None))
            if label == 0:
                duplicate = paint(torch.Generator().set_state(states[0]))
                if not torch.equal(duplicate, images[0]):
                    raise ValueError('same-seed smooth render mismatch')
        x = torch.cat([T.whiten(image, sigma) for image in images]).unsqueeze(1).float()
        c = torch.as_tensor(cond[ix]).repeat(len(images), 1)
        f = model.features(x, c)
        z = model.net.fc(f)
        if not torch.isfinite(f).all() or not torch.isfinite(z).all():
            raise ValueError('invalid features or logits')
        # Identical pixels at different inference batch sizes bound numerical sensitivity.
        replay_max = max(replay_max, (model(x[:len(rows)], c[:len(rows)]) - z[:len(rows)]).abs().max().item())
        for target, arr in ((features, f), (logits, z)):
            target.append(arr.reshape(3, 3, len(rows), -1).permute(2, 1, 0, 3).numpy())
    return dict(features=np.concatenate(features), logits=np.concatenate(logits), ids=bank.index[ids],
                keys=clusters(bank.index[ids], d['family'], d['galaxy']), double_poisson=d['double_poisson'],
                max_replay_logit=replay_max)


def wins(delta):
    return (delta > 0).astype(float) + .5 * (delta == 0)


def summarize(z, k, keys):
    m = z[..., k].astype(float) - z[..., 0]
    a, b = m[:, :, 0], m[:, :, k]
    paired = b[:, :2] - a[:, :2]
    cross = b[:, [1, 0]] - a[:, :2]
    null = a[:, 1] - a[:, 0]
    signal = b[:, 2] - a[:, 2]
    _, inv = np.unique(keys, return_inverse=True)
    sizes = np.bincount(inv)
    draws = np.random.default_rng(SEED + 100).integers(len(sizes), size=(2000, len(sizes)))

    def interval(values):
        sums = np.bincount(inv, weights=values)
        boot = sums[draws].sum(1) / sizes[draws].sum(1)
        return dict(mean=float(values.mean()), ci95=np.quantile(boot, [.025, .975]).tolist())

    return dict(n_lenses=len(keys), n_clusters=len(sizes),
                independent_minus_null=interval(wins(cross).mean(1) - wins(null)),
                shared=interval(wins(paired).mean(1)), independent=interval(wins(cross).mean(1)),
                shared_minus_independent=interval((wins(paired)-wins(cross)).mean(1)),
                smooth_null=interval(wins(null)), noiseless=interval(wins(signal)),
                median_shared=float(np.median(paired)), median_independent=float(np.median(cross)),
                median_noiseless=float(np.median(signal)),
                median_abs_null=float(np.median(abs(null))), median_abs_shared=float(np.median(abs(paired))),
                repeat_sign_agreement=interval((np.sign(paired[:, 0]) == np.sign(paired[:, 1])).astype(float)))


def run(data, control, folder, cfg):
    folder.mkdir(parents=True, exist_ok=False)
    model, bank, recipe, pool, kinds = verified_inputs(data, control, cfg)
    rng = np.random.default_rng(SEED)
    out = {}
    for i, kind in enumerate(KINDS):
        rows = rng.choice(np.flatnonzero(kinds == kind), N, replace=False)
        batch = render(model, bank, recipe, pool, cfg, rows, SEED + 10*(i+1))
        path = folder / (kind + '.npz')
        with path.open('xb') as f:
            np.savez(f, **batch)
        s = {name: summarize(batch['logits'], k, batch['keys']) for k, name in [(1, 'cdm'), (2, 'axion')]}
        strata = {}
        for flag in (False, True):
            mask = batch['double_poisson'] == flag
            if mask.any():
                strata[str(flag)] = {name: summarize(batch['logits'][mask], k, batch['keys'][mask])
                                     for k, name in [(1, 'cdm'), (2, 'axion')]}
        out[kind] = dict(summary=s, by_double_poisson=strata, ids=batch['ids'].tolist(), sha256=file_sha256(path),
                         max_replay_logit=batch['max_replay_logit'])
        print(kind, s['cdm']['independent'], flush=True)
    return dict(groups=out, primary_sha256=file_sha256(PRIMARY), source_sha256=file_sha256(data/'sources/val_v1.npz'),
                model_sha256=train.sha_state(model))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('data', 'control', 'folder', 'out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    cfg = yaml.safe_load((ROOT / CFG).read_text())
    prov = provenance.collect(seed=SEED, config=dict(cfg=cfg, n_per_kind=N, device='cpu'),
                              dataset_version='Stage 3 validation noise controls', entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh output')
    write_results(args.out, results=run(args.data, args.control, args.folder, cfg), provenance=prov)
