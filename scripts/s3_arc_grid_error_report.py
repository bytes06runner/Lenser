"""D-365. Validate and report the signed prediction and rank controls."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_grid_error as M

D = M.D


def check(z, scene, size):
    if not 0 < z['rank'] <= len(M.O.OFFSETS)-1 or z['rank'] >= z['dimension']:
        raise ValueError('invalid rank')
    expected = {'smooth', 'noise'}
    if scene:
        expected.update(['halo', 'gap'])
        v = np.asarray(z['fixed_change'])
        if v.shape != (size,) or not np.isfinite(v).all():
            raise ValueError('wrong grid')
    for k in (['observed'] if scene else ['observed', 'noiseless']):
        v = np.asarray(z[k])
        if v.shape != (2,) or not np.isfinite(v).all() or v[0] <= 0 or v[1] < 0:
            raise ValueError('invalid squared errors')
    for name in ('fraction', 'random_upper'):
        values = z[name]
        if set(values) != expected or any(not (-int(k == 'gap') <= x <= 1+1e-12)
                                          for k, x in values.items()):
            raise ValueError('invalid alignment')
    if scene:
        f = z['fraction']
        np.testing.assert_allclose(f['gap'], f['smooth']-f['halo'], atol=1e-14, rtol=0.)


def verify_masked(item):
    """Replay the forecast with missing values outside the exterior."""
    ((((task, site, records), _), old, seed), saved) = item
    image, cols, _ = D.scene(task)
    cfg = D.B.settings
    keep, _, _ = M.E.R.T.S.layout(D.B.S.model, D.B.grid[site], cfg['widths'], cfg['axes'])
    blank = np.where(keep.reshape(image.shape), image, np.nan)
    frozen = M.forecast(blank, site, records)
    out, replay, meta = frozen(cols, [seed, int(old['galaxy']), int(site)])
    ref, = old['records']
    D.B.D.check(dict(site=site, **out), saved['records'][0])
    D.B.D.check(replay, ref['maps']['wide_cubic'])
    D.B.D.check(meta, {k: ref[k] for k in meta})
    return True


def read(verify=False):
    plan, jobs, seed = M.inputs()
    doc = D.read_results(M.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc, M.__file__, seed) != plan:
        raise ValueError('invalid producer')
    tol = plan['meta']['meta']['base']['config']['localization']
    pairs = {}
    for ((((task, site, records), _), old, _), row) in zip(jobs, doc['results']['rows'], strict=True):
        z, = row['records']
        parent, = old['records']
        ident = (task[1]['galaxy'], *task[2:5])
        if (any(tuple(r[k] for k in ('galaxy','scene','stream','digest')) != ident for r in (row, old))
                or z['site'] != site or parent['site'] != site or z['dimension'] != parent['wide_pixels']):
            raise ValueError('changed archive')
        grid = np.asarray(records[-1]['grid'])
        xy = np.asarray(task[1]['position'])
        pair = pairs.setdefault((row['galaxy'], row['stream'], site), {})
        scene = row['scene']
        if scene in pair:
            raise ValueError('duplicate')
        check(z, scene, len(grid))
        pair[scene] = (z, grid, xy, parent['maps']['wide_cubic']['terms'][1])
    controls, near = {}, {}
    for key, pair in pairs.items():
        if set(pair) != {0,1}:
            raise ValueError('missing scene')
        (c, grid, xy, _), (i, other, pos, fixed) = pair[0], pair[1]
        np.testing.assert_array_equal(grid, other)
        np.testing.assert_array_equal(xy, pos)
        if c['dimension'] != i['dimension']:
            raise ValueError('changed dimension')
        controls[key] = c
        d = np.linalg.norm(grid-xy, axis=1)
        if d[0] <= tol:
            if (d == d.min()).sum() != 1:
                raise ValueError('ambiguous nearest')
            j = d.argmin()
            near[key] = (i, fixed[j], i['fixed_change'][j])
    if not near:
        raise ValueError('empty sample')
    if verify:
        with ProcessPoolExecutor(4, initializer=M.E.R.T.R.P.M.setup, initargs=(plan,)) as pool:
            checked = list(pool.map(verify_masked, zip(jobs, doc['results']['rows'], strict=True)))
        if not all(checked) or len(checked) != len(jobs):
            raise ValueError('incomplete masking audit')
        print(f'Masked forecast replay passed for {len(checked)} records', file=sys.stderr)
    return controls, near


def flags(controls, near):
    def aligned(x):
        return x['fraction']['smooth'] > x['random_upper']['smooth']
    def improves(v):
        return v[1] < v[0]
    return {
        'Control smooth above random': [aligned(c) for c in controls.values()],
        'Lower control error against noiseless light': [improves(c['noiseless']) for c in controls.values()],
        'Lower control error against observed light': [improves(c['observed']) for c in controls.values()],
        'Both control errors lower': [all(improves(c[k]) for k in ('noiseless','observed'))
                                      for c in controls.values()],
        'Nearby smooth above random': [aligned(i) for i,_,_ in near.values()],
        'Smooth above halo': [i['fraction']['gap'] > 0 for i,_,_ in near.values()],
        'Smooth above halo and paired random gap': [
            i['fraction']['gap'] > max(0., i['random_upper']['gap']) for i,_,_ in near.values()],
        'Fixed halo term preserved': [delta >= 0 for _,_,delta in near.values()]}


def repeat(rows, predicate):
    groups = {}
    for (galaxy, stream, site), row in rows.items():
        groups.setdefault((galaxy, site), {})[stream] = predicate(row)
    if not groups or any(set(x) != {0, 1} for x in groups.values()):
        raise ValueError('expected both noise streams')
    return sum(all(values.values()) for values in groups.values()), len(groups)


def descriptive(controls, near):
    def lower(c):
        return all(c[k][1] < c[k][0] for k in ('noiseless', 'observed'))

    def gap(row):
        i = row[0]
        return i['fraction']['gap'] > max(0., i['random_upper']['gap'])

    print('\n## Post hoc check across noise streams\n')
    print('Sites must meet each listed condition on both streams. '
          'These counts are descriptive and do not change the decision.\n')
    print('Condition | Sites passing twice\n---|---:')
    for label, rows, predicate in [
            ('Both control errors lower', controls, lower),
            ('Smooth above halo and paired random gap', near, gap),
            ('Fixed halo term preserved', near, lambda row: row[2] >= 0)]:
        count, total = repeat(rows, predicate)
        print(label, f'{count}/{total}', sep=' | ')
    if all(fixed > 0 for _, fixed, _ in near.values()):
        relative = [100*delta/fixed for _, fixed, delta in near.values()]
        print(f'\nChange relative to the positive fixed term ranges from {min(relative):+.4g}% '
              f'to {max(relative):+.4g}%. These are changes in a signed response, not probabilities.')
    for k in ('noiseless', 'observed'):
        pct = [100*(v[k][1]/v[k][0]-1) for v in controls.values()]
        print(f'\nMedian change in {k} control squared error {np.median(pct):+.4g}%.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify-masking', action='store_true')
    controls, near = read(parser.parse_args().verify_masking)
    tests = flags(controls, near)
    passed = all(all(v) for v in tests.values())
    print('# Can grid changes predict the error in a hidden region?\n')
    print('D-365 · [Archive](../../results/p6/'+M.PATH.name+') · [Parent](P6_arc_eligible.md) · '
          '[Design](../research/P6_arc_response.md#d-365--predict-grid-errors-from-the-rest-of-the-galaxy)\n')
    print(f"Diagnostic **{'pass' if passed else 'fail'}**. Controls cover {len({k[0] for k in controls})} "
          f"development galaxies. Nearby views reuse {len({k[0] for k in near})} galaxies. "
          "No candidate locations or presence decisions were changed.\n")
    print('Required check | Views passing\n---|---:')
    for name, v in tests.items():
        print(name, f'{sum(v)}/{len(v)}', sep=' | ')
    print(f'\nFractions are squared alignments. Random columns use the upper empirical 95th percentile '
          f'from {M.FRAMES} isotropic frames with the same rank. Expected fraction is rank / pixels. '
          'The random gap uses the same frame for smooth and halo. These are descriptive comparisons.\n')
    print('## No-halo controls\n')
    print('Error ratios are corrected / original squared whitened error. Below unity favors correction. '
          'The noiseless comparison keeps the actual noisy exterior.\n')
    print('Galaxy | Stream | Site | Rank / pixels | Expected | Smooth | Random | Noise | Noiseless ratio | Observed ratio')
    print('---|---|---:|---:|---:|---:|---:|---:|---:|---:')
    for (g,s,d), c in controls.items():
        ratios = [c[k][1]/c[k][0] for k in ('noiseless','observed')]
        numbers = [c['rank']/c['dimension'], c['fraction']['smooth'], c['random_upper']['smooth'],
                   c['fraction']['noise'], *ratios]
        print(g, 'AB'[s], d, f"{c['rank']} / {c['dimension']}", *(f'{x:.7g}' for x in numbers), sep=' | ')
    print('\n## Nearby injections\n')
    print('Last columns show the signed nearest template response at fixed fit and filter and its predicted '
          'change from propagating the exterior halo through the mean-grid adjustment. Negative means weaker.\n')
    print('Galaxy | Stream | Site | Rank / pixels | Expected | Smooth | Random | Halo | Noise | Gap | Random gap | Fixed | Change')
    print('---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for (g,s,d), (i, fixed, delta) in near.items():
        f, u = i['fraction'], i['random_upper']
        numbers = [i['rank']/i['dimension'], f['smooth'], u['smooth'], f['halo'], f['noise'],
                   f['gap'], u['gap'], fixed, delta]
        print(g, 'AB'[s], d, f"{i['rank']} / {i['dimension']}", *(f'{x:.7g}' for x in numbers), sep=' | ')
    descriptive(controls, near)


if __name__ == '__main__':
    main()
