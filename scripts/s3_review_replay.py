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


def matched_control(source_decisions):
    path = ROOT/'s3_detector_control_v1.json'
    doc = read_results(path)
    row = doc['results']
    cfg = doc['provenance']['config']
    if (doc['provenance']['git_dirty'] or cfg['parent'] != file_sha256(ROOT/'s3_source_light_v1.json')
            or row['split_hashes'] != load('source_light')['split_hashes']):
        raise ValueError('unmatched detector record')
    w = row['fitted']
    x = (np.asarray(row['features'])[1]-w['mean'])/w['scale']
    pred = (x @ np.asarray(w['weight']).T + w['bias']).argmax(-1)
    plan = cfg['inherited']['plan']
    n = plan['groups']
    draws = np.random.default_rng(plan['seed']+1).integers(n, size=(plan['bootstrap'], n))
    for i, view in enumerate(('nominal', 'knots', 'knots_coarse')):
        truth = np.arange(3)
        detector = (pred[i] == truth).mean(1)
        delta = (source_decisions[i] == truth).mean(1) - detector
        interval = np.quantile(delta[draws].mean(1), [.025, .975])
        recorded = row['source_minus_detector']['accuracy'][view]
        if (not np.allclose(interval, recorded['ci'], rtol=0, atol=1.e-12)
                or abs(detector.mean()-row['detector'][view]['accuracy']) > 1.e-12
                or abs(delta.mean()-recorded['mean']) > 1.e-12):
            raise ValueError('paired accuracy mismatch')
        print('D-187', view, f'detector {detector.mean():.1%}',
              f'source gain {100*delta.mean():+.1f} pp',
              f'paired 95% interval [{100*interval[0]:+.1f}, {100*interval[1]:+.1f}] pp')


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
    matched_control(decision['source'])
    print('D-185 clumpy source recall', (decision['source'][1] == np.arange(3)).mean(0))


if __name__ == '__main__':
    main()
