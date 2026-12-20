"""D-354. Paired template mismatch on unchanged diagnostic masks."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_response as R


def read():
    plan,jobs,seed = R.inputs()
    doc = R.D.read_results(R.PATH)
    if not doc['results']['complete'] or R.D.B.D.archive(doc,R.__file__,seed)!=plan:
        raise ValueError('wrong response archive')
    rows = {}
    for (task,site,records,i),row in zip(jobs,doc['results']['rows'],strict=True):
        z, = row['records']
        key = (task[1]['galaxy'],task[3],site)
        if key in rows or (*key,i,task[4])!=(row['galaxy'],row['stream'],z['site'],z['index'],row['digest']):
            raise ValueError('wrong exposure or site')
        for mask in plan['masks']:
            group = z['arms'][mask]
            raw = group['raw']
            for stage in plan['stages']:
                q = group[stage]
                e = np.array(q['energy'])
                dot = np.array(q['signal'])
                power = q['power']
                if e.shape!=(len(R.LABELS),) or not (power>0 and (e>0).all()):
                    raise ValueError('invalid terms')
                np.testing.assert_allclose(q['relative_power'],power/raw['power'])
                np.testing.assert_allclose(q['error'],1+(e-2*dot)/power,atol=1e-10)
                np.testing.assert_allclose(q['cosine'],dot/np.sqrt(e*power))
                np.testing.assert_allclose(q['amplitude'],np.sqrt(e/power))
                np.testing.assert_allclose(np.multiply(q['error'],power),
                    np.multiply(raw['error'],raw['power'])+q['exterior']+np.array(q['cross']),atol=1e-7)
            d = records[-1]['diagnostics'][mask]
            v = group['joint']
            np.testing.assert_allclose([v['power'],v['energy'][0],v['signal'][0]],
                [d['power'],d['energy'][i],d['terms'][1][i]],atol=1e-7,rtol=1e-7)
        rows[key] = z['arms']
    return rows


def fmt(x):
    return f'{x:.5g}'


def count(v):
    return f'{sum(v)}/{len(v)}'


def main():
    rows = read()
    print('# Where the predicted halo pattern changes\n')
    print('D-354 · [Archive](../../results/p6/'+R.PATH.name+') · [Design and limitations](../research/P6_arc_response.md)\n')
    print(f'{len(rows)} reused injection views across {len(set(g for g,s,p in rows))} galaxies. '
          'These are paired diagnostics at known locations. Template rows report medians over views. '
          'Error is squared mismatch divided by simulated signal power at that stage. '
          'Cosine measures shape alignment. Amplitude is predicted norm divided by true norm. '
          'The last row checks rendering closure.\n')
    for mask,label in [('none','Target only (primary)'),('high','Target with high-overlap partners')]:
        print('## '+label+'\n')
        arms = [z[mask] for z in rows.values()]
        def series(stage,key):
            return np.array([z[stage][key] for z in arms])
        raw,source,joint = (series(s,'error') for s in ('raw','source','joint'))
        print('Template | Raw error | Source error | Joint error | Raw cosine | Joint cosine | Raw amplitude | Joint amplitude | Joint error below raw')
        print('---|---:|---:|---:|---:|---:|---:|---:|---:')
        for i,name in enumerate(R.LABELS):
            values = [raw,source,joint]+[series(s,k) for k in ('cosine','amplitude') for s in ('raw','joint')]
            print(name,*(fmt(np.median(v[:,i])) for v in values),count(joint[:,i]<raw[:,i]) if i<len(R.LABELS)-1 else '—',sep=' | ')
        print('\nChange | Lower raw error | Lower joint error | Raw exceptions | Joint exceptions')
        print('---|---:|---:|---|---')
        def exceptions(flag):
            return ', '.join(f"{g}/{'AB'[s]}/{p}" for (g,s,p),ok in zip(rows,flag,strict=True)
                             if not ok) or '—'
        for a,b in [('nearest','center'),('center','profile'),('profile','fit_grid'),
                    ('fit_grid','fit_refit'),('fit_grid','true_grid'),('fit_grid','fit_true'),
                    ('fit_refit','true_refit'),('true_grid','true_refit'),('fit_refit','fit_true')]:
            i,j = map(R.LABELS.index,(a,b))
            flags = [q[:,j]<q[:,i] for q in (raw,joint)]
            print(a+' → '+b,*map(count,flags),*map(exceptions,flags),sep=' | ')
        print('\nGalaxy | Stream | Site | Source power / raw | Joint power / raw | Nearest raw error | Nearest joint error | Exact profile raw error | Exact profile joint error')
        print('---|---|---:|---:|---:|---:|---:|---:|---:')
        for (g,s,p),z in zip(rows,arms,strict=True):
            print(g,'AB'[s],p,*(fmt(z[k]['relative_power']) for k in ('source','joint')),
                  *(fmt(z[k]['error'][i]) for i in (0,2) for k in ('raw','joint')),sep=' | ')
        if mask == 'none':
            print()


if __name__=='__main__':
    main()
