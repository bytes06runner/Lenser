"""D-312. Refit the same fixed apertures with a wider excluded donor region."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_partner as B, s3_arc_partner_extent as E, s3_arc_partner_report as R
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

P = B.P
PATH = ROOT/'results/p6/s3_arc_partner_wide_v1.json'


def layout(model, position, widths, axes):
    _, a, b = P.aperture(model, position, widths, axes)
    wide = E.regions(model, position, a, b)['half_ring']
    footprint = model.blur[a | wide].sum(0).A1 > 0
    exterior = model.blur @ footprint.astype(float) == 0
    P.validate_masks(model.blur, exterior, a, wide)
    return exterior, a, b, wide


def select(state, radius, a, narrow, wide, spec):
    if (narrow & ~wide).any() or (a & wide).any():
        raise ValueError('non-nested masks')
    cap = int(spec['max_sector_fraction'] * narrow.sum())
    def selections(limit):
        return [P.direction(state, radius, a, region, spec, budget=limit)
                for region in (narrow, wide)]
    picks = selections(cap)
    sizes = [r['n'] for r in picks]
    if min(sizes) and min(sizes) != max(sizes):
        picks = selections(min(sizes))
        if any(r['n'] != min(sizes) for r in picks):
            raise ValueError('unequal budgets')
    return picks


def evaluate(model, image, position, fields, plan):
    e, a, b, w = layout(model, position, plan['widths'], plan['axes'])
    state = P.prepare(model, image, (e, a, w), fields, block=True)
    picks = select(state, model.f.radius.ravel(), a, b, w, plan['spec'])
    held = a | w
    ids = np.flatnonzero(held)
    def score(pixels):
        return P.score(*state[2], image.ravel()[held], a[held], np.isin(ids, pixels))
    out = dict(**state[0], masks=[np.flatnonzero(m).tolist() for m in (e, a, b, w)],
               context=score([]))
    for region, selection in zip(('narrow', 'wide'), picks, strict=True):
        arms = {k: score(selection[k]['ids']) for k in ('high','low')} if selection['n'] else {}
        out[region] = dict(selection=selection, arms=arms)
    return out


def measure(task):
    _, row, j, stream, digest, sites = task
    plan = B.settings
    cfg = plan['meta']['base']['config']
    model = B.S.model
    base, mu, _ = B.D.R.exposures(row)
    seed = np.random.SeedSequence(cfg['seed'], spawn_key=tuple(row['id']))
    full = B.S.observe((base, mu)[j], model.f.sky, seed, cfg['noise_stream']+stream)
    if hashlib.sha256(full.tobytes()).hexdigest() != digest:
        raise ValueError('image mismatch')
    image = B.A.crop(full, model.f.n)
    records = []
    for site in sites:
        try:
            fields = B.bank[[site, site+len(B.grid)]]
            records.append(dict(site=site, **evaluate(model, image, B.grid[site], fields, plan)))
        except Exception as exc:
            records.append(dict(site=site, failure=type(exc).__name__, reason=str(exc)))
    return dict(galaxy=row['galaxy'], scene=j, stream=stream, digest=digest, records=records)


def inputs():
    plan, tasks = B.inputs('patch')
    path = B.path('patch')
    old = read_results(path)
    seed = plan['meta']['base']['config']['seed']
    if not old['results']['complete'] or B.D.archive(old, B.__file__, seed) != plan:
        raise ValueError('wrong parent')
    return dict(parent=plan, archive=file_sha256(path), solver="source_then_qr"), tasks, old['results']['rows']


def run(plan, tasks, seed):
    if PATH.exists():
        raise FileExistsError(PATH)
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=seed, config=dict(plan, fingerprint=stamp),
                           entry_point=__file__, dataset_version='D-307 common half-ring exterior',
                           repo_root=ROOT, packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('dirty inputs')
    with ProcessPoolExecutor(4, initializer=B.setup, initargs=(plan['parent'],)) as pool:
        rows = list(pool.map(measure, tasks))
    if (provenance.code_fingerprint(ROOT) != stamp or
            plan['archive'] != file_sha256(B.path('patch')) or
            any(file_sha256(ROOT/k) != v for k,v in plan['parent']['inputs'].items())):
        raise ValueError('changed inputs')
    ok = all('failure' not in z for row in rows for z in row['records'])
    dest = PATH if ok else PATH.with_suffix(f'.failed_{time.time_ns()}.json')
    write_results(dest, results=dict(complete=ok, rows=rows), provenance=p)
    if not ok:
        raise RuntimeError(dest)


def report(plan, tasks, old, seed):
    doc = read_results(PATH)
    if not doc['results']['complete'] or B.D.archive(doc, __file__, seed) != plan:
        raise ValueError('invalid wide fit')
    spec = plan['parent']['spec']
    print('# Does a wider partner area improve patch prediction?\n')
    print('D-312 · [Archive](../../results/p6/s3_arc_partner_wide_v1.json) · '
          '[Previous patch](P6_arc_partner_patch.md). Common half-ring exclusion. '
          'Lower loss is better. Exterior change compares the new context with D-307. '
          'High and low columns give changes from the new context. '
          'The final column compares high-overlap selections only when both are available.\n')
    print('COSMOS | Site | Scene | Stream | Bound | Exterior change | Narrow n | High | Low | Wide n | High | Low | Wide − narrow')
    print('---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:')
    for task, ref, row in zip(tasks, old, doc['results']['rows'], strict=True):
        _, src, j, stream, digest, sites = task
        for item in (ref, row):
            if (item['galaxy'], item['scene'], item['stream'], item['digest']) != (src['galaxy'], j, stream, digest):
                raise ValueError('wrong exposure')
        for site, prior, rec in zip(sites, ref['records'], row['records'], strict=True):
            e,a,b,w = map(set, rec['masks'])
            if (rec['site'] != site or rec['fit']['failed'] or not b <= w or
                    e & (a|w) or a & w or rec['masks'][1:3] != prior['masks'][1:3]):
                raise ValueError('wrong patch')
            context = rec['context']['loss']
            change = context - prior['directions'][0]['arms']['context']['loss']
            fields = []
            sizes = []
            for k, mask in [('narrow', b), ('wide', w)]:
                d = rec[k]
                n = d['selection']['n']
                sizes.append(n)
                if n > len(b)*spec['max_sector_fraction'] or set(d['arms']) != ({'high','low'} if n else set()):
                    raise ValueError('bad arm budget')
                R.verify_selection(d, mask, spec, fallback=False)
                fields.append(str(n))
                fields.extend(f"{d['arms'][key]['loss']-context:+.6f}" if n else 'N/A'
                              for key in ('high','low'))
            delta = 'N/A'
            if min(sizes):
                if sizes[0] != sizes[1]:
                    raise ValueError('budget mismatch')
                delta = f"{rec['wide']['arms']['high']['loss']-rec['narrow']['arms']['high']['loss']:+.6f}"
            print(f"{src['galaxy']} | {site} | {B.U.W.KEYS[j]} | {'AB'[stream]} | "
                  f"{rec['fit']['final']['lens_bound']} | {change:+.6f} | "+' | '.join(fields+[delta]))
    print('\nPreviously selected sites on reused galaxies. No location ranking or alarm test.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', action='store_true')
    args = parser.parse_args()
    plan, tasks, old = inputs()
    seed = plan['parent']['meta']['base']['config']['seed']
    if args.report:
        report(plan, tasks, old, seed)
    else:
        run(plan, tasks, seed)
