"""Development only. Cross-score nested training bands against matched validation lenses."""
import argparse
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_train as train
sys.path.insert(0, str(ROOT / 'kaggle/jobs'))
from p6_s3_m7 import job
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import write_results

SEED = 2026121301
SIZES = (5000, 15000, 30000)
CFG = 'configs/p6_s3_m7_teacher_compare_v1.yaml'
REPEATS = 4


def matched_rows(flags, target, rng, sizes=SIZES):
    """One column per disjoint training band. Each row follows a validation lens."""
    rows = np.empty((len(target), len(sizes)), dtype=int)
    for col, (lo, hi) in enumerate(zip((0,) + sizes[:-1], sizes)):
        for kind in (True, False):
            ids = np.flatnonzero(flags[lo:hi] == kind) + lo
            rows[target == kind, col] = rng.choice(ids, (target == kind).sum(), replace=False)
    return rows


def summarize(values):
    """Axes: matched row, model, lens band (last is validation). Average paints before bootstrap."""
    rng = np.random.default_rng(SEED)
    out = {}
    for i, size in enumerate(SIZES):
        weights = np.diff((0,) + SIZES[:i+1]) / size
        delta = values[:, i, :-1] - values[:, i, -1:]
        familiar = delta[:, :i+1] @ weights
        fields = {'training_minus_validation': familiar, 'shared_minus_validation': delta[:, 0]}
        if i:
            fields['new_band_minus_validation_relative_to_smaller_model'] = (
                delta[:, i] - (values[:, i-1, i] - values[:, i-1, -1]))
        row = {'means_by_band_then_validation': values[:, i].mean(0).tolist()}
        for key, x in fields.items():
            boot = [x[rng.integers(len(x), size=(100, len(x)))].mean(1) for _ in range(20)]
            row[key] = dict(mean=float(x.mean()), ci95=np.quantile(np.concatenate(boot), [.025, .975]).tolist())
        out[str(size)] = row
    return out


def load_models(roots, device):
    import torch
    from lenser import s3_train as T
    models, refs = [], {}
    for n in SIZES:
        folder = f's3train/student_n{n}_s0_teacher_off'
        group = 'teacher' if n == 15000 else 'bank'
        record = ROOT / f'results/kaggle/p6_s3_m7_{group}_compare/v1' / folder / 'results.json'
        path = job.find_one(roots, folder + '/student.pt')
        if not path or file_sha256(path.parent / 'results.json') != file_sha256(record):
            raise ValueError(f'wrong run for {n}')
        r = json.loads(record.read_text())['results']
        model = T.FiLMResNet18(pretrained=False)
        model.load_state_dict(torch.load(path, map_location='cpu', weights_only=True)['state'])
        if train.sha_state(model) != r['model_sha256']:
            raise ValueError(f'wrong weights for {n}')
        refs[str(n)] = dict(state=r['model_sha256'], record=file_sha256(record))
        models.append(model.to(device).eval())
    return models, refs


def measure(banks, rows, models, pool, cfg, recipe, device, clean, repeats=REPEATS, dest=None, offset=0):
    import torch
    from lenser import s3_stream as S, s3_train as T
    rng = np.random.default_rng(SEED + int(clean) + offset)
    gen = torch.Generator(device=device).manual_seed(SEED + int(clean) + offset)
    scaler = T.CondScaler.from_prior(cfg['prior'], recipe)
    result = np.zeros((len(rows), len(models), len(banks), 3, 2))
    probabilities = np.empty((repeats, *result.shape[:-1], 3), dtype=np.float32)
    for rep in range(repeats):
        for start in range(0, len(rows), 48):
            ix = slice(start, start + 48)
            n = len(rows[ix])
            d = S.draw_paint(rng, np.full(n, clean), cfg['prior'], recipe, len(pool['ident']))
            cond = torch.as_tensor(scaler(S.condition_vector(d, recipe)), device=device)
            sigma = T.background_sigma(d, recipe, banks[0].num_pix)
            state = gen.get_state()
            for band, bank in enumerate(banks):
                for k in range(3):
                    gen.set_state(state)
                    beta, analytic = bank.maps(rows[ix, band], np.full(n, k), device)
                    counts = S.paint(beta, d, pool, recipe, bank.num_pix, gen,
                                     cfg['batch']['supersampling'], analytic=analytic)
                    x = T.whiten(counts, sigma).unsqueeze(1).float()
                    for m, model in enumerate(models):
                        logits = T.predict(model, x, cond, amp=True)
                        if not np.isfinite(logits).all():
                            raise ValueError('nonfinite prediction')
                        prob = torch.from_numpy(logits).double().softmax(1).numpy()
                        probabilities[rep, ix, m, band, k] = prob
                        result[ix, m, band, k, 0] += prob.argmax(1) == k
                        result[ix, m, band, k, 1] += ((prob - np.eye(3)[k]) ** 2).sum(1)
        print('clean', clean, 'completed repeat', rep + 1, flush=True)
    if dest is not None:
        with dest.open('xb') as f:
            np.savez_compressed(f, probabilities=probabilities, rows=rows)
    result /= repeats
    return {'n_pairs': len(rows), 'accuracy': summarize(result[..., 0].mean(-1)),
            'brier': summarize(result[..., 1].mean(-1)),
            'class_accuracy_model_band_class': result[..., 0].mean(0).tolist()}


def run(root, tmp, cfg, out_dir):
    from lenser.s3_stream import Recipe
    from lenser.sim.deeplense_like import SimSettings
    roots = [root] + job.unpack_archives([root], tmp / 'unpacked')
    data = tmp / 'data'
    job.verify_inputs(job.build_data(roots, data), ROOT / job.INPUT_MANIFEST)
    device = 'cuda'
    models, refs = load_models(roots, device)
    train_bank, val = [train.load_bank(data, part, tmp) for part in ('train', 'val')]
    manifests = json.loads((ROOT / job.INPUT_MANIFEST).read_text())['merged']
    for name, digest in manifests.items():
        if file_sha256(tmp / name / 'BANK.json') != digest:
            raise ValueError(name)
    if any(not np.array_equal(b.index, np.arange(n)) for b, n in [(train_bank, 30000), (val, 2000)]):
        raise ValueError('unexpected bank order')
    settings = json.loads((tmp / 'bank_train/SPEC.json').read_text())['settings']
    recipe = Recipe.from_settings(SimSettings.from_dict(settings))
    pool = train.load_pool(data / 'sources/val_v1.npz', ROOT / cfg['sources']['val_record'], device)
    rows = np.column_stack((matched_rows(train_bank.r0, val.r0, np.random.default_rng(SEED)), val.index))
    banks = [train_bank] * 3 + [val]
    out = dict(models=refs, manifests=manifests, rows=rows.tolist(),
               source_sha256=file_sha256(data / 'sources/val_v1.npz'))
    for name, clean, mask, offset in [('clean', True, val.r0, 0), ('shifted_plain', False, val.r0, 2),
                                      ('shifted_random', False, ~val.r0, 4)]:
        path = out_dir / (name + '.npz')
        out[name] = measure(banks, rows[mask], models, pool, cfg, recipe, device, clean, dest=path, offset=offset)
        out[name]['predictions_sha256'] = file_sha256(path)
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for arg in ('repo', 'out', 'restore-from'):
        p.add_argument('--' + arg, required=True, type=Path)
    args = p.parse_args()
    target = args.out / 'familiarity.json'
    if target.exists() or args.repo.resolve() != ROOT:
        p.error('existing result or unexpected repository')
    cfg = yaml.safe_load((ROOT / CFG).read_text())
    prov = provenance.collect(seed=SEED, config=dict(cfg=cfg, repeats=REPEATS, sizes=SIZES),
                              dataset_version='Stage 3 development bank v2, validation sources',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty']:
        p.error('dirty checkout')
    with TemporaryDirectory() as tmp:
        write_results(target, results=run(args.restore_from, Path(tmp), cfg, args.out), provenance=prov)
