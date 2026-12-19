"""D-301. Audit and summarize the fixed-direction negative controls."""
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_tail as T


CAL_COMMIT = '262d202a6485726c9557977cdf021c8ae5104433'


def verified():
    plan, jobs = T.inputs()
    if plan['calibration'] != T.D.committed_sha(CAL_COMMIT, T.M.path('cal').relative_to(ROOT)):
        raise ValueError('calibration archive differs from locked version')
    seed = plan['parent']['meta']['base']['config']['seed']
    doc = T.read_results(T.PATH)
    if T.D.archive(doc, T.__file__, seed) != plan or not doc['results']['complete']:
        raise ValueError('wrong tail experiment')
    rows = doc['results']['rows']
    for r, (src, ref, roles) in zip(rows, jobs, strict=True):
        if r['galaxy'] != src['galaxy'] or [r['image']] != ref['images'] or r['roles'] != roles:
            raise ValueError('wrong scene or boundary status')
        maps = r['maps']
        for key in plan['cuts']:
            peak = r['peaks'][key]
            z = ref['fits'][0][key]
            if peak['index'] != np.argmax(z) or peak['score'] != max(z):
                raise ValueError('changed winner')
            terms = peak['terms']
            np.testing.assert_allclose(sum(terms.values()), max(z), atol=1.e-7)
            clean = [maps[k]['clean']['term'][key] for k in T.RAYS]
            noisy = maps['fitted']['base']['term'][key]
            np.testing.assert_allclose(np.diff([0., *reversed(clean), noisy]),
                [terms[k] for k in ('light', 'family', 'mapping', 'refit')], atol=1.e-7)
        for arm in maps.values():
            for name in (*T.GRIDS, 'clean'):
                fit = arm[name]['fit']
                if not 0 <= fit['gap'] <= 1.e-7*max(1.,fit['loss']):
                    raise ValueError('bad optimality bound')
            if not 0 <= arm['wide']['missing'] <= arm['base']['missing']+1.e-10 <= 1.+1.e-10:
                raise ValueError('widening reduced coverage')
        np.testing.assert_allclose(maps['exact']['continuous']['mse'], 0., atol=1.e-12)
    return plan, rows


def fmt(v):
    return ' | '.join(f'{x:+.4f}' for x in v)


def report():
    plan, rows = verified()
    print('# What drives the largest false peaks?\n')
    print('D-301 · [Calibration maps](../../results/p6/s3_arc_modes_v1_cal.json) · '
          '[Fixed directions](../../results/p6/s3_arc_tail_v1.json) · '
          '[Interpretation](../research/P6_arc_tail.md)\n')
    print('Previously examined no-halo simulations. Each method keeps its own selected site and mass. '
          'Only strict exceedances and ties at each locked cutoff appear in the score table. '
          'Boundary cases did not trigger. Terms are signed contributions to the archived score.\n')
    print('COSMOS | Method | Role | Index | Score | Noise | Light refit | Fit vs projection | Lens family | Light grid | Cost')
    print('---|---|---|---:|---:|---:|---:|---:|---:|---:|---:')
    for r in rows:
        for k, role in r['roles'].items():
            p = r['peaks'][k]
            t = p['terms']
            values = [p['score']]+[t[key] for key in ('noise','refit','mapping','family','light','cost')]
            print(f"{r['galaxy']} | {k} | {role} | {p['index']} | "+fmt(values))
    print('\n## Refit the same noisy light at each mapping\n')
    print('Signed smooth mismatch at the same directions. Base uses the original grid. Wide doubles '
          'the extent. Fine halves the spacing at the original extent. Continuous supplies simulator '
          'brightness at the mapped rays. Negative values oppose the template.\n')
    print('COSMOS | Method | Rays | Base | Wide | Fine | Continuous | Wide change vs exact¹ | Fine change vs exact¹')
    print('---|---|---|---:|---:|---:|---:|---:|---:')
    for r in rows:
        for k in r['roles']:
            def values(ray):
                return np.array([r['maps'][ray][name]['term'][k] for name in (*T.GRIDS,'continuous')])
            for ray in T.RAYS:
                v = values(ray)
                contrast = v-values('exact')
                print(f"{r['galaxy']} | {k} | {ray} | "+fmt([*v, *(contrast[1:3]-contrast[0])]))
    print('\n¹ Grid change from base at these rays minus the same change at exact rays.\n')
    print('## Whole crop and source coverage\n')
    print('MSE uses the weighted error against the noise-free image after fitting noisy data. '
          'Missing support weights the deficit of interpolation weights by positive true '
          'brightness and throughput. It is a geometry diagnostic. Outside marks a coefficient '
          'outside the box before bounded projection.\n')
    print('COSMOS | Outside | Rays | Base MSE | Wide MSE | Fine MSE | Base missing | Wide missing | Fine missing')
    print('---|---|---|---:|---:|---:|---:|---:|---:')
    for r in rows:
        for ray in T.RAYS:
            v = [r['maps'][ray][k][m] for m in ('mse','missing') for k in T.GRIDS]
            print(f"{r['galaxy']} | {r['projection_outside']} | {ray} | "+' | '.join(f'{x:.6g}' for x in v))
    print('\n## Strict alarms only\n')
    print('For each method count smaller absolute smooth mismatch versus its own base fitted-ray result. '
          'The projection and exact mapping retain the original grid. Wide and fine retain the fitted rays. '
          'The medians are absolute projections of the smooth error.\n')
    print('Method | Intervention | Smaller | Median magnitude | Median MSE')
    print('---|---|---:|---:|---:')
    for k in plan['cuts']:
        a = [r['maps'] for r in rows if r['roles'].get(k) == 'alarm']
        if not a:
            continue
        base = np.abs([r['fitted']['base']['term'][k] for r in a])
        for ray, grid in [('fitted',name) for name in T.GRIDS]+[('projected','base'),('exact','base')]:
            maps = [r[ray][grid] for r in a]
            terms = np.abs([m['term'][k] for m in maps])
            smaller = '—' if (ray, grid) == ('fitted', 'base') else f'{sum(terms<base)}/{len(a)}'
            mse = np.median([m['mse'] for m in maps])
            print(f'{k} | {ray} {grid} | {smaller} | {np.median(terms):.5f} | {mse:.6g}')
    print('\nAll comparisons condition on peaks chosen on these controls. No reranking, new alarms or detection estimates.')


if __name__ == '__main__':
    report()
