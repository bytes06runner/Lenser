"""D-267. Separate physical scale from blind grid spacing on D-262 exposures."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import time

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_choice as parent
from lenser import arc_null, arc_scale, provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_arc_scale_v1.yaml'
S = parent.S


def path(i):
    return ROOT/f'results/p6/s3_arc_scale_v1_{i:02d}.json'


def plan():
    spec = yaml.safe_load(CONFIG.read_text())
    source = parent.plan(-1)
    parts = range(-1, source['spec']['parts']+1)
    return dict(config=source['config'], settings=spec, fraction=source['spec']['mass_fraction'],
                parents=[file_sha256(parent.path(i)) for i in parts], protocol=file_sha256(CONFIG))


def cohorts(meta):
    cfg = meta['config']
    stamp = read_results(parent.path(-1))['provenance']['config']['fingerprint']
    source = parent.plan(-1)
    def checked(i):
        doc = read_results(parent.path(i))
        p = doc['provenance']
        expected = dict(source, part=i, fingerprint=stamp,
                        model=meta['parents'][0] if i >= 0 else None,
                        cal=meta['parents'][1] if i > 0 else None)
        if (p['git_dirty'] or not p['entry_point']['clean'] or p['config'] != expected
                or p['entry_point']['path'] != 'scripts/s3_arc_choice.py' or p['seed'] != cfg['seed']):
            raise ValueError('changed parent protocol')
        return doc['results']
    fit, cal = checked(-1), checked(0)
    n_parts = len(meta['parents'])-2
    trial = [None]*cfg['groups']
    for i in range(1, n_parts+1):
        part = checked(i)
        if part['cuts'] != cal['cuts']:
            raise ValueError('changed parent cuts')
        trial[i-1::n_parts] = part['rows']
    rows = cal['rows']+trial
    if (len(cal['rows']) != cfg['cal_groups'] or len({r['galaxy'] for r in rows}) != len(rows)
            or [[r['id'][-1],r['galaxy']] for r in rows] != cal['chosen']):
        raise ValueError('changed parent sample')
    grid, count = arc_scale.nested(cfg['scan'], meta['settings']['subdivide'])
    np.testing.assert_array_equal(grid[:count], fit['grid'])
    # Calibration negatives are cheaper than the evaluation triplets.
    batches = []
    for is_cal, sample, size in [(True, cal['rows'], 3), (False, trial, 1)]:
        step = size*meta['settings']['batch_groups']
        for j in range(0, len(sample), step):
            batches.append((is_cal, sample[j:j+step]))
    return grid, count, batches


def setup(meta, grid):
    global bank, fraction
    cfg = meta['config']
    fraction = meta['fraction']
    S.setup(cfg)
    bank = arc_scale.fields(S.model, S.S.cosmo, cfg['scan'], grid, fraction)


def compare(current, old):
    if any(current[k] != old[k] for k in ('digest', 'continued', 'rms')):
        raise ValueError('changed foreground fit')
    for key, previous in old['terms'].items():
        np.testing.assert_allclose(current['terms'][key][:len(previous)], previous,
                                   rtol=1.e-8, atol=1.e-9)


def measure(job):
    is_cal, row = job
    rendered, images = parent.render_views(((row['id'][-1], row['galaxy']), is_cal, fraction))
    if any(row[k] != v for k, v in rendered.items() if k != 'fits'):
        raise ValueError('parent image mismatch')
    maps = {'guarded': [], 'joint': []}
    for im, old in zip(images, row['fits'], strict=True):
        current = arc_null.measure(S.model, im, fields=bank)
        compare(current, old)
        scores = arc_null.scores(current['terms'], current['rms'])
        for key in maps:
            maps[key].append(scores[key].reshape(2,-1).tolist())
    return dict(galaxy=row['galaxy'], images=row['images'], maps=maps)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('part', type=int)
    parser.add_argument('--workers', type=int, choices=range(1,5), default=4)
    args = parser.parse_args()
    meta = plan()
    cfg = meta['config']
    grid, count, batches = cohorts(meta)
    i = args.part
    if i not in range(len(batches)) or path(i).exists():
        raise ValueError('invalid or completed batch')
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=cfg['seed'], config=dict(meta, part=i, fingerprint=stamp),
        dataset_version='D-262 exposures, nested scale search', entry_point=__file__,
        repo_root=ROOT, packages=provenance.DEFAULT_PACKAGES+('scipy','astropy','numba','scikit-learn'))
    if p['git_dirty']:
        raise ValueError('dirty run')
    is_cal, sample = batches[i]
    start = time.monotonic()
    rows = []
    with ProcessPoolExecutor(args.workers, initializer=setup, initargs=(meta, grid)) as pool:
        for row in pool.map(measure, [(is_cal, r) for r in sample]):
            rows.append(row)
            print(i, len(rows), '/', len(sample), round(time.monotonic()-start,1), flush=True)
    if stamp != provenance.code_fingerprint(ROOT) or plan() != meta:
        raise ValueError('changed inputs')
    write_results(path(i), results=dict(rows=rows, calibration=is_cal, grid=grid.tolist(),
                  count=count, seconds=time.monotonic()-start), provenance=p)


if __name__ == '__main__':
    main()
