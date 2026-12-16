"""Replay the exploratory review and classification checks using only public result files."""
from pathlib import Path
import numpy as np

from lenser.hashing import file_sha256
from lenser.results_io import read_results

ROOT = Path(__file__).resolve().parents[1]/'results/p6'


def load(name):
    doc = read_results(ROOT/f's3_{name}_v1.json')
    if doc['provenance']['git_dirty']:
        raise ValueError('dirty result')
    return doc['results']


def replay(name):
    row = load(name)
    f = np.asarray(row['features'])[1]
    designs = {}
    if name == 'hst_readout':
        z = np.asarray(row['logits'])[1]
        views = ('nominal', 'knots', 'blur')
        designs.update(logits=z, strength=f[..., 1:2], fits=f, combined=np.concatenate([z, f], axis=-1))
        decision = dict(original=z.argmax(-1))
    else:
        views = ('nominal', 'knots', 'knots_coarse')
        designs.update(fits=f[..., :3], signed=f[..., :5], source=f)
        decision = {}
    for k, x in designs.items():
        w = row['fitted'][k]
        scaled = (x - w['mean']) / np.asarray(w.get('scale', w.get('std')))
        decision[k] = (scaled @ np.array(w['weight']).T + w['bias']).argmax(-1)
    for k, predictions in decision.items():
        for view, pred in zip(views, predictions, strict=True):
            confusion = np.array([np.bincount(c, minlength=3) for c in pred.T])
            recorded = row['methods'][k][view]
            if not np.array_equal(confusion, recorded['confusion']):
                raise ValueError(f'confusion mismatch for {name} {k} {view}')
            accuracy = np.trace(confusion)/confusion.sum()
            if abs(recorded['accuracy'] - accuracy) > 1.e-12:
                raise ValueError('accuracy mismatch')
    return views, decision


def main():
    gate = load('hst_gate')
    readout = load('hst_readout')
    if readout['pilot'] != file_sha256(ROOT/'s3_hst_gate_v1.json'):
        raise ValueError('pilot changed')
    print('Exploratory simulations only. Class order: smooth, point masses, vortex.')
    print('D-182. Angular review at equal accepted counts')
    for name in ('raw', 'combined'):
        v = gate['development']['angular']['methods'][name]['fixed']
        print(name, 'errors/accepted', f"{v['errors']}/{v['accepted']}",
              'accepted by class', [c['accepted'] for c in v['classes']])
    for name in ('hst_readout', 'source_light'):
        views, decision = replay(name)
        print(name, 'accuracy by condition', *views)
        for k, pred in decision.items():
            print(k, *(f'{v:.1%}' for v in (pred == np.arange(3)).mean((1, 2))))
        print('Development screens', load(name)['screens'])
    print('D-185 clumpy source recall', (decision['source'][1] == np.arange(3)).mean(0))


if __name__ == '__main__':
    main()
