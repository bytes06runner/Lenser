"""D-179. Compare aligned and relocated training supervision for local evidence heads."""
import argparse
import json
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import torch
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'kaggle/jobs'))
from p6_s3_m7 import job
from scripts import s3_train as train
from scripts.s3_lens_views import CFG
from scripts.s3_operating_point import clusters
from lenser import provenance, s3_train as T, s3_stream as S, s3_spatial as L
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results
from lenser.sim.deeplense_like import SimSettings

SEED = 2026121503
SETTINGS = dict(clean=1024, shifted=3072, batch=24, seeds=[11, 22, 33], weight=.25, epochs=8, batch_size=96)
PARENT = ROOT / 'results/p6/s3_lens_groups_v1.json'
FOLDER = 's3train/student_n15000_s0_teacher_off'
ARMS = ('unassisted', 'relocated', 'aligned')


def selection(plain, settings, seed):
    rng = np.random.default_rng(seed)
    allowed = np.arange(15000, 30000)
    clean = rng.choice(allowed[plain[allowed]], settings['clean'], replace=False)
    shifted = rng.choice(np.setdiff1d(allowed, clean), settings['shifted'], replace=False)
    rows = np.r_[clean, shifted]
    # Mix both types in each batch. Labels remain in contiguous triplets.
    order = rng.permutation(len(rows))
    return rows[order], (order < len(clean))


def encoder(roots, device):
    record = read_results(PARENT)
    ref = record['results']['models']['teacher_off']
    path = job.find_one(roots, FOLDER + '/student.pt')
    if record['provenance']['git_dirty'] or not path or file_sha256(path.parent/'results.json') != ref['record']:
        raise ValueError('D169 training record mismatch')
    model = T.FiLMResNet18(pretrained=False)
    model.load_state_dict(torch.load(path, map_location='cpu', weights_only=True)['state'])
    if train.sha_state(model) != ref['state']:
        raise ValueError('D169 weights mismatch')
    return model.eval().requires_grad_(False).to(device)


@torch.no_grad()
def stream(bank, rows, clean, pool, cfg, recipe, model, device, seed, training, batch):
    draw = S.draw_paint(np.random.default_rng(seed), clean, cfg['prior'], recipe, len(pool['ident']))
    gen = torch.Generator(device=device).manual_seed(seed+1)
    scale = T.CondScaler.from_prior(cfg['prior'], recipe)
    for start in range(0, len(rows), batch):
        ix = slice(start, start+batch)
        r = rows[ix]
        d = {k: v[ix] for k, v in draw.items()}
        sig = T.background_sigma(d, recipe, bank.num_pix)
        c = torch.as_tensor(scale(S.condition_vector(d, recipe)), device=device)
        images, templates = [], []
        for label in range(3):
            beta, an = bank.maps(r, np.full(len(r), label), device)
            args = (beta, d, pool, recipe, bank.num_pix)
            # Advance the generator independently between the three observed classes.
            counts = S.paint(*args, gen, cfg['batch']['supersampling'], analytic=an)
            images.append(T.whiten(counts, sig).float())
            if training:
                templates.append(S.paint(*args, None, cfg['batch']['supersampling'], noise=False, analytic=an))
        x = torch.stack(images, 1).flatten(0, 1).unsqueeze(1)
        h, z = L.encode(model, x, c.repeat_interleave(3, 0))
        target = None
        if training:
            expected = torch.stack(templates, 1)
            target = L.change_target(expected, torch.as_tensor(sig, device=device, dtype=expected.dtype),
                                     h.shape[-2:]).flatten(0, 1)
        keys = clusters(bank.index[r], d['family'], d['galaxy'])
        yield h.half(), z, target, keys


def train_heads(bank, pool, cfg, recipe, model, out, device):
    ids, clean = selection(bank.r0, SETTINGS, SEED)
    stream_args = (bank, ids, clean, pool, cfg, recipe, model, device, SEED+10, True, SETTINGS['batch'])
    offset = 0
    for h, z, t, _ in stream(*stream_args):
        if offset == 0:
            arrays = [a.new_empty((3*len(ids), *a.shape[1:])) for a in (h, z, t)]
        for a, part in zip(arrays, (h, z, t)):
            a[offset:offset+len(h)] = part
        offset += len(h)
        if offset % 4608 == 0:
            print('training images cached', offset, flush=True)
    if offset != 3*len(ids) or not all(torch.isfinite(a).all() for a in (arrays[1], arrays[2])):
        raise ValueError('invalid feature cache')
    heads, runs = {}, {}
    for seed in SETTINGS['seeds']:
        net, history = L.fit(*arrays, seed, SETTINGS['epochs'], SETTINGS['batch_size'], SETTINGS['weight'])
        path = out / f'heads_{seed}.pt'
        with path.open('xb') as f:
            torch.save({k: v.state_dict() for k, v in net.items()}, f)
        heads[seed] = net
        runs[str(seed)] = dict(history=history, sha256=file_sha256(path),
                               states={k: train.sha_state(v) for k, v in net.items()})
        print('finished seed', seed, flush=True)
    return heads, dict(runs=runs, lens_ids=ids.tolist(), clean=clean.tolist())


@torch.no_grad()
def predict(bank, pool, cfg, recipe, model, heads, device, out):
    record = {}
    for g, name in enumerate(('clean', 'shifted_plain', 'shifted_varied')):
        rows = np.flatnonzero(~bank.r0 if name == 'shifted_varied' else bank.r0)
        clean = np.full(len(rows), name == 'clean')
        labels = ['original'] + [f'{k}_{s}' for s in SETTINGS['seeds'] for k in ARMS]
        pieces, keys = [], []
        for h, z, target, key in stream(bank, rows, clean, pool, cfg, recipe, model, device,
                                        SEED+100+10*g, False, SETTINGS['batch']):
            if target is not None:
                raise ValueError('unexpected validation template')
            scores = [z] + [heads[s][k](h, z)[0] for s in SETTINGS['seeds'] for k in ARMS]
            pieces.append(torch.stack(scores).reshape(len(labels), -1, 3, 3).cpu().numpy())
            keys.append(key)
        logits = np.concatenate(pieces, 1)
        if not np.isfinite(logits).all():
            raise ValueError('invalid predictions')
        path = out / (name + '.npz')
        with path.open('xb') as f:
            np.savez_compressed(f, logits=logits, ids=rows, keys=np.concatenate(keys), names=labels)
        record[name] = dict(n=len(rows), sha256=file_sha256(path))
        print('scored', name, len(rows), flush=True)
    return record


def run(root, tmp, cfg, out):
    start = time.monotonic()
    roots = [root] + job.unpack_archives([root], tmp/'unpacked')
    data = tmp/'data'
    job.verify_inputs(job.build_data(roots, data), ROOT/job.INPUT_MANIFEST)
    manifests = json.loads((ROOT/job.INPUT_MANIFEST).read_text())['merged']
    device = 'cuda'
    model = encoder(roots, device)
    result = dict(parent=file_sha256(PARENT), state=train.sha_state(model), manifests=manifests)
    for part, size in [('train', 30000), ('val', 2000)]:
        bank = train.load_bank(data, part, tmp)
        for prefix in ('bank_', 'fg_'):
            key = prefix + part
            if file_sha256(tmp/key/'BANK.json') != manifests[key]:
                raise ValueError(key)
        if not np.array_equal(bank.index, np.arange(size)):
            raise ValueError('unexpected lens bank')
        spec = json.loads((tmp/('bank_'+part)/'SPEC.json').read_text())
        if spec['split_id'] != int(part == 'val'):
            raise ValueError('wrong split')
        recipe = S.Recipe.from_settings(SimSettings.from_dict(spec['settings']))
        pool = train.load_pool(data/f'sources/{part}_v1.npz', ROOT/cfg['sources'][part+'_record'], device)
        print('verified', part, size, flush=True)
        if part == 'train':
            train_ids = set(pool['ident'])
            heads, result['training'] = train_heads(bank, pool, cfg, recipe, model, out, device)
        else:
            if train_ids.intersection(pool['ident']):
                raise ValueError('source overlap')
            result['views'] = predict(bank, pool, cfg, recipe, model, heads, device, out)
        del bank, pool
        torch.cuda.empty_cache()
    result['seconds'] = time.monotonic()-start
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('repo', 'restore-from', 'out'):
        parser.add_argument('--'+key, type=Path, required=True)
    args = parser.parse_args()
    cfg = yaml.safe_load((ROOT/CFG).read_text())
    path = args.out/'spatial.json'
    prov = provenance.collect(seed=SEED, config=dict(cfg=cfg, settings=SETTINGS, arms=list(ARMS)),
                              dataset_version='Stage 3 matched spatial pilot, train and validation banks',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or path.exists() or args.repo.resolve() != ROOT:
        parser.error('requires clean pinned source and fresh output')
    with TemporaryDirectory() as tmp:
        write_results(path, results=run(args.restore_from, Path(tmp), cfg, args.out), provenance=prov)
