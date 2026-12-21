"""D-377. Reproduce the baseline and compare physical substitutions."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_wide_physics as P, s3_arc_template_strength as T

D, I, W = P.D, T.I, T.W
line, fmt, count, ids = W.line, W.fmt, W.count, W.ids
PREVIOUS = ROOT/'docs/generated/P6_arc_template_strength.md'


def unpack(v, n):
    if len(v) != n*(n+1)//2 or not np.isfinite(v).all():
        raise ValueError('invalid lower triangle')
    x = np.zeros((n, n))
    x[np.tril_indices(n)] = v
    x += np.tril(x, -1).T
    if np.linalg.eigvalsh(x)[0] < -1e-9*max(1., np.linalg.norm(x)):
        raise ValueError('indefinite moment')
    return x


def contrast(a):
    return np.diag(a)[1:-1]+a[0, 0]-2*a[1:-1, 0]


def validate(m, power, injected, complete):
    v = np.asarray(m['scores'])
    e = np.asarray(m['energy'])
    b, q, n = np.asarray(m['terms'])
    if np.any(e < 0) or np.any(q*q > power*e*(1+1e-8)+1e-14):
        raise ValueError('inconsistent energy')
    I.B.F.close(v, b+q+n-e/2)
    if not injected:
        np.testing.assert_array_equal(q, np.zeros_like(q))
    if complete:
        g = unpack(m['gram'], len(e))
        a = unpack(m['noise'], len(e))
        I.B.F.close(np.diag(g), e)
        return g, a


def summarize(m, j, k, d, tol, power):
    e = np.asarray(m['energy'])
    q = np.asarray(m['terms'][1])
    obs = np.asarray(m['scores'])
    pure = q-e/2
    cosine = np.divide(q, np.sqrt(power*e), out=np.full_like(q, np.nan), where=power*e > 0)
    fit = np.divide(np.maximum(q, 0)**2, 2*e, out=np.zeros_like(q), where=e > 0)
    out = {name: W.measure(v[:-1], d, j, tol) for name, v in
           [('observed', obs), ('isolated', pure), ('profiled', fit)]}
    gap = cosine[j]-cosine[k] if k is not None else np.nan
    out.update(cos=cosine, gap=gap, center=pure[-1]-pure[:-1].max())
    return out


def read():
    old, tol = T.read()
    text = StringIO()
    with redirect_stdout(text):
        T.report(old, tol)
    if text.getvalue() != PREVIOUS.read_text():
        raise ValueError('changed D-376 report')
    plan, jobs, seed = P.inputs()
    doc = D.read_results(P.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc, P.__file__, seed) != plan:
        raise ValueError('invalid physical replay')
    risk = {}
    for row in D.read_results(I.B.T.PATH)['results']['rows']:
        z, = row['records']
        for stream, order in enumerate(z['orders']):
            risk[row['galaxy'], z['site'], stream] = (z['digests'][stream], order['values'])
    scenes = {}
    for ((job, parent), row) in zip(jobs, doc['results']['rows'], strict=True):
        task, site, records = job
        z, = row['records']
        base, = parent['records']
        key = row['galaxy'], z['site'], row['stream']
        scene = row['scene']
        if (key != (task[1]['galaxy'], site, task[3]) or scene != task[2]
                or row['digest'] != task[4] or z['wide'] != base['wide']
                or set(z['arms']) != set(P.ARMS) or (*key, scene) in scenes):
            raise ValueError('changed row')
        D.B.D.check(P.grid_only(z['arms']['native']), base['maps']['wide_cubic'])
        d = np.linalg.norm(np.asarray(records[-1]['grid']) - task[1]['position'], axis=1)
        for name, arm in z['arms'].items():
            if len(arm['energy']) != len(d)+1:
                raise ValueError('changed grid')
            moments = validate(arm, z['wide'], scene, name in P.MATRICES)
            if name == 'native' and not scene:
                digest, ref = risk.pop(key)
                if digest != row['digest']:
                    raise ValueError('wrong risk identity')
                I.B.F.close(contrast(moments[0]), ref['quoted'])
                I.B.F.close(contrast(moments[1]), np.add(ref['held_var'], ref['exterior_var']))
            if name == 'SGP' and scene:
                I.B.F.close(moments[0][-1], arm['terms'][1])
                I.B.F.close(arm['energy'][-1], z['wide'])
        scenes[(*key, scene)] = (z, d)
    result = []
    for prior in old:
        g, s, u = prior['label'].split('/')
        key = int(g), int(s), 'AB'.index(u)
        (c, d0), (i, d) = [scenes.pop((*key, t)) for t in (0, 1)]
        np.testing.assert_array_equal(d0, d)
        j = prior['j']
        if j != d.argmin() or prior['near'] != (d[0] <= tol):
            raise ValueError('changed location')
        competitors = prior['isolated']['fit']['rivals']
        k = competitors[0] if len(competitors) == 1 else None
        arms = {}
        for name in P.ARMS:
            v = summarize(i['arms'][name], j, k, d, tol, i['wide'])
            v['control'] = max(c['arms'][name]['scores'][:-1])
            v['matrices'] = (i['arms'][name], c['arms'][name])
            arms[name] = v
        for new, mode, arm in [('observed','observed','unit'), ('isolated','isolated','unit'),
                               ('profiled','isolated','fit')]:
            D.B.D.check(arms['native'][new], W.measure(prior[mode]['x']['fixed' if arm == 'unit' else 'fit'],d,j,tol))
        if arms['SGP']['center'] < -1e-7:
            raise ValueError('exact center inferior')
        result.append(dict(label=prior['label'], near=prior['near'], hard=prior['near'] and prior['shape'],
                           d=d, j=j, k=k, arms=arms, power=i['wide']))
    if scenes or risk or not any(r['hard'] for r in result):
        raise ValueError('changed sample')
    return result, tol


def name(factors):
    return ''.join(x for x in P.FACTORS if x in factors) or 'padded'


def effects(gaps):
    out = {}
    for n in range(1, len(P.FACTORS)+1):
        for subset in combinations(P.FACTORS, n):
            out[name(subset)] = sum((-1)**(n-i)*gaps[name(term)] for i in range(n+1)
                                    for term in combinations(subset, i))
    if np.isfinite(list(gaps.values())).all():
        I.B.F.close(sum(out.values()), gaps['SGP']-gaps['padded'])
    return out


def marginals(gaps, factor):
    return [(a, gaps[name(a+factor)]-gaps[a]) for a in P.CUBE if factor not in a]


def win(r, a, mode='profiled'):
    return r['arms'][a][mode]['winners'] == [r['j']]


def val(x):
    return fmt(x) if np.isfinite(x) else 'N/A'


def report(rows, tol):
    near = [r for r in rows if r['near']]
    hard = [r for r in rows if r['hard']]
    print('# D-377 · Which ingredient changes the predicted distortion?\n')
    print('[Method](../research/P6_arc_wide_physics.md) · [Archive](../../results/p6/'+P.PATH.name+') · '
          '[D-376](P6_arc_template_strength.md)\n')
    print(f'{len(rows)} control and injection pairs. {len(near)} nearby views from '
          f'{len({r["label"].split("/")[0] for r in near})} development galaxies. '
          f'{len(hard)} difficult views from {len({r["label"].rsplit("/",1)[0] for r in hard})} site(s). '
          'S supplies source light, G the smooth ray mapping, P the injected halo profile. '
          'Lettered arms use padded simulator sampling. The known center never competes.\n')
    print('Nearest counts use all nearby views unless marked difficult. Fit means isolated '
          'with a separately optimized strength per trial. Observed uses fixed strength '
          f'with both errors. Radius {tol:g} arcsec. No alarm threshold.\n')
    line('Arm','Isolated nearest','Fit nearest','Fit difficult','Lost native fit wins',
         'Observed nearest','Observed inside','Control no higher vs native (all)')
    print('---|---:|---:|---:|---:|---:|---:|---:')
    for a in P.ARMS:
        line(a,count([win(r,a,'isolated') for r in near]),count([win(r,a) for r in near]),
             count([win(r,a) for r in hard]),sum(win(r,'native') and not win(r,a) for r in near),
             count([win(r,a,'observed') for r in near]),count([r['arms'][a]['observed']['inside'] for r in near]),
             count([I.compare(r['arms'][a]['control'], r['arms']['native']['control']) in ('-','tie') for r in rows]))
    W.title('Difficult views')
    print('The fixed gap is nearest cosine minus D-376 rival cosine. Positive values favor the nearest. '
          'The last column compares the supplied center with the best grid score in isolation at unit strength.\n')
    line('Galaxy/site/stream','Arm','Nearest','Rival','Nearest cosine','Rival cosine','Fixed gap','Fit winner','Center gap')
    print('---|---|---:|---:|---:|---:|---:|---|---:')
    for r in hard:
        for a, v in r['arms'].items():
            line(r['label'],a,r['j'],r['k'],val(v['cos'][r['j']]),val(v['cos'][r['k']]) if r['k'] is not None else 'N/A',
                 val(v['gap']),ids(v['profiled']['winners']),fmt(v['center']))
    W.title('Changes in the fixed gap')
    print('Sampling and border are successive changes. Remaining columns are inclusion-exclusion '
          'effects from the padded baseline. Interactions concern this score only.\n')
    line('Galaxy/site/stream','Sampling','Border','S','G','P','SG','SP','GP','SGP')
    print('---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for r in near:
        g = {k:v['gap'] for k,v in r['arms'].items()}
        line(r['label'],val(g['fine']-g['native']),val(g['padded']-g['fine']),*map(val,effects(g).values()))
    print('\nChanges when adding each ingredient to every context on nearby views.\n')
    line('Galaxy/site/stream','Added','Base','Change')
    print('---|---|---|---:')
    for r in near:
        for factor in P.FACTORS:
            for a, v in marginals({k:r['arms'][k]['gap'] for k in P.CUBE},factor):
                line(r['label'],factor,a,val(v))
    W.title('All paired maps')
    print('Indices are zero-based. Unit and fit refer to isolated rankings. Observed distances '
          'are in arcsec. Signs compare nearest scores with zero. Ambiguous prior rivals are N/A. '
          'Control values are raw peaks. Off-region nearest points may be far from the halo.\n')
    line('Galaxy/site/stream','Nearby','Arm','Nearest','Prior rival','Unit winner','Unit distance','Fit winner',
         'Fit distance','Observed winner','Observed distance','Observed sign','Unit sign','Fit sign','Control peak')
    print('---|---|---|---:|---:|---|---:|---|---:|---|---:|---|---|---|---:')
    for r in rows:
        for a, v in r['arms'].items():
            f,o,s = [v[k] for k in ('profiled','observed','isolated')]
            line(r['label'],r['near'],a,r['j'],r['k'] if r['k'] is not None else 'N/A',ids(s['winners']),fmt(s['distance']),ids(f['winners']),fmt(f['distance']),
                 ids(o['winners']),fmt(o['distance']),I.compare(o['value'],0.),I.compare(s['value'],0.),I.compare(f['value'],0.),fmt(v['control']))


if __name__ == '__main__':
    report(*read())
