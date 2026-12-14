"""Secondary development check at equal training steps, preserving the selected results."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_lens_eval as E
from scripts import s3_operating_point as O
from lenser import metrics, provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

PRIMARY = ROOT / 'results/p6/s3_lens_groups_v1.json'


def checkpoint(path, record):
    ck = torch.load(path, map_location='cpu', weights_only=True)
    r = record['results']
    s = ck['state']
    if (ck['fingerprint'] != r['fingerprint'] or s['step'] != r['steps'] or json.loads(json.dumps(s['history'])) != r['history']
            or s['best']['step'] != r['best_step']):
        raise ValueError('checkpoint schedule mismatch')
    model = E.T.FiLMResNet18(pretrained=False)
    model.load_state_dict(s['best_state'])
    if E.train.sha_state(model) != r['model_sha256']:
        raise ValueError('selected model digest mismatch')
    model.load_state_dict(ck['model'])
    state = E.train.sha_state(model)
    if r['best_step'] == r['steps'] and state != r['model_sha256']:
        raise ValueError('inconsistent final model')
    weights = np.asarray(s['history'][-1]['dro_weights'])
    return model.eval(), dict(final_state=state, file=file_sha256(path), selected=r['model_sha256'],
                              varied_weight=float(weights[27:].sum()),
                              clean_weight=float(weights[[6, 15, 24]].sum()))


def run(checkpoints, folder):
    primary = read_results(PRIMARY)
    views = read_results(E.VIEWS)
    if primary['provenance']['git_dirty'] or primary['results']['view_record'] != file_sha256(E.VIEWS):
        raise ValueError('invalid primary comparison')
    models, refs, groups = {}, {}, {}
    for arm in E.ARMS:
        name = f'student_n15000_s0_{arm}'
        record = ROOT / 'results/kaggle/p6_s3_m7_lens_groups/v1/s3train' / name / 'results.json'
        if file_sha256(record) != primary['results']['models'][arm]['record']:
            raise ValueError('training record mismatch')
        models[arm], refs[arm] = checkpoint(checkpoints / name / 'checkpoint.pt', read_results(record))
    predictions = {arm: [] for arm in E.ARMS}
    keys, plain = [], []
    for i, name in enumerate(E.STRATA):
        path = folder / (name + '.npz')
        if file_sha256(path) != views['results']['views'][name]['sha256']:
            raise ValueError('wrong views')
        with np.load(path) as f:
            x = torch.from_numpy(f['x']).flatten(0, 1).unsqueeze(1)
            c = torch.from_numpy(np.repeat(f['cond'], 3, axis=0))
            if i:
                keys.append(O.clusters(f['ids'], f['family'], f['galaxy']))
                plain.append(np.full(len(f['ids']), i == 1))
        pair = []
        for arm, model in models.items():
            z = E.T.predict(model, x, c, batch_size=64, amp=False)
            if not np.isfinite(z).all():
                raise ValueError('invalid prediction')
            p = metrics.softmax(z).reshape(-1, 3, 3)
            if i:
                predictions[arm].append(p)
            pair.append(p)
        comp = E.compare(*pair, E.BOOT_SEED + i)
        if comp['scores']['teacher_off'] != primary['results']['groups'][name]['scores']['teacher_off']:
            raise ValueError('control did not replay')
        groups[name] = comp
        print(name, comp['intervention_minus_control']['accuracy'], flush=True)
    operating = O.compare({k: np.concatenate(v) for k, v in predictions.items()},
                          np.concatenate(keys), np.concatenate(plain))
    return dict(primary_sha256=file_sha256(PRIMARY), models=refs, groups=groups, operating=operating)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for arg in ('checkpoints', 'folder', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    prov = provenance.collect(seed=E.BOOT_SEED, config=dict(operating_seed=O.SEED, pin=E.PIN),
                              dataset_version='D-169 matched final steps, post hoc', entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh output')
    write_results(args.out, results=run(args.checkpoints, args.folder), provenance=prov)
