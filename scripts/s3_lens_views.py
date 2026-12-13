"""Prepare fresh matched validation triplets for D-169 without reading either model."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_train as train
from lenser import provenance, s3_stream as S, s3_train as T
from lenser.hashing import file_sha256
from lenser.results_io import write_results
from lenser.sim.deeplense_like import SimSettings

SEED = 2026121304
CFG = 'configs/p6_s3_m7_teacher_compare_v1.yaml'
STRATA = ('clean', 'shifted_plain', 'shifted_varied')


@torch.no_grad()
def render(bank, rows, pool, cfg, recipe, clean, seed):
    rng = np.random.default_rng(seed)
    gen = torch.Generator().manual_seed(seed)
    scaler = T.CondScaler.from_prior(cfg['prior'], recipe)
    paint = S.draw_paint(rng, np.full(len(rows), clean), cfg['prior'], recipe, len(pool['ident']))
    x = np.empty((len(rows), 3, bank.num_pix, bank.num_pix), dtype=np.float32)
    for start in range(0, len(rows), 8):
        ix = slice(start, start + 8)
        d = {k: v[ix] for k, v in paint.items()}
        sigma = T.background_sigma(d, recipe, bank.num_pix)
        state = gen.get_state()
        for k in range(3):
            gen.set_state(state)
            beta, analytic = bank.maps(rows[ix], np.full(len(rows[ix]), k), 'cpu')
            counts = S.paint(beta, d, pool, recipe, bank.num_pix, gen,
                             cfg['batch']['supersampling'], analytic=analytic)
            x[ix, k] = T.whiten(counts, sigma).float().numpy()
    cond = scaler(S.condition_vector(paint, recipe))
    if not np.isfinite(x).all() or not np.isfinite(cond).all():
        raise ValueError('invalid render')
    return dict(x=x, cond=cond, family=paint['family'], galaxy=paint['galaxy'], ids=bank.index[rows])


def prepare(data, folder, cfg):
    folder.mkdir(parents=True, exist_ok=False)
    manifests = json.loads((ROOT / train.BANK_INPUTS).read_text())['merged']
    b, fg = [data / k / 'val/source' for k in ('bank', 'fg')]
    for path, key in [(b, 'bank_val'), (fg, 'fg_val')]:
        if file_sha256(path / 'BANK.json') != manifests[key]:
            raise ValueError(key)
    bank = T.Bank.from_folder(b, fg_folder=fg, verify=True)
    if not np.array_equal(bank.index, np.arange(2000)):
        raise ValueError('unexpected validation bank')
    recipe = S.Recipe.from_settings(SimSettings.from_dict(json.loads((b / 'SPEC.json').read_text())['settings']))
    pool = train.load_pool(data / 'sources/val_v1.npz', ROOT / cfg['sources']['val_record'], 'cpu')
    result = dict(manifests=manifests, source_sha256=file_sha256(data / 'sources/val_v1.npz'), views={})
    for i, name in enumerate(STRATA):
        rows = np.flatnonzero(~bank.r0 if i == 2 else bank.r0)
        arrays = render(bank, rows, pool, cfg, recipe, i == 0, SEED + i)
        path = folder / (name + '.npz')
        with path.open('xb') as f:
            np.savez(f, **arrays)
        result['views'][name] = dict(n=len(rows), sha256=file_sha256(path), seed=SEED + i)
        print(name, len(rows), flush=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('data', 'folder', 'out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    cfg = yaml.safe_load((ROOT / CFG).read_text())
    prov = provenance.collect(seed=SEED, config=dict(cfg=cfg, device='cpu', batch=8),
                              dataset_version='Stage 3 validation, D-169', entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires a clean checkout and fresh output')
    write_results(args.out, results=prepare(args.data, args.folder, cfg), provenance=prov)
