"""D-368. Report every fixed control and compare within each galaxy and anchor."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_supply as S
from scripts.s3_arc_fit_noise_report import line, METRICS

D, F = S.D, S.F


def metrics(record, ref, native):
    if (record['site'] != ref['site'] or record['digests'] != ref['digests']
            or len(record['anchors']) != 2):
        raise ValueError('wrong controls')
    values = []
    for i, arm in enumerate(record['anchors']):
        if len(arm['banks']) != 2:
            raise ValueError('incomplete bank')
        old = ref['anchors'][i]
        rows = []
        for j, (data, check) in enumerate(zip([arm['pixel'], *arm['banks']],
                                              [old, *old['banks']], strict=True)):
            v = np.asarray(data)
            n = native['pixels'] if not j else len(native['banks'][j-1]['cost'])
            if v.shape != (len(S.ARMS), n) or not n or not np.isfinite(v).all():
                raise ValueError('invalid residuals')
            F.close(v[0], check['bias'][i])
            F.close(v[6], (v[5]-v[4])-(v[2]-v[1]))
            rows.append(np.mean(v**2,axis=1))
        values.append(rows)
    return np.asarray(values)


def read():
    plan, jobs, seed = S.inputs()
    doc = D.read_results(S.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,S.__file__,seed) != plan:
        raise ValueError('bad substitution archive')
    sites = {}
    for (pair, native, ref), row in zip(jobs, doc['results']['rows'], strict=True):
        z, = row['records']
        key = row['galaxy'], z['site']
        if key in sites or key[0] != pair[0][0][0][1]['galaxy']:
            raise ValueError('galaxy mismatch')
        sites[key] = metrics(z,ref,native)
    return sites


def lower(a,b):
    tol = 100*np.finfo(float).eps*np.maximum(1.,np.maximum(a,b))
    return b-a > tol


def summarize(sites):
    if not sites:
        raise ValueError('empty controls')
    groups = {}
    for (g,_), v in sites.items():
        if (v.shape != (2,len(METRICS),len(S.ARMS)) or not np.isfinite(v).all()
                or np.any(v<0)):
            raise ValueError('incomplete or invalid metrics')
        groups.setdefault(g,[]).append(v)
    means = {(g,'all'): np.mean(values,axis=0) for g,values in groups.items()}
    stack = np.stack(list(means.values()))
    wins = lower(stack[...,2:5],stack[...,1:2])
    rays, light = wins[...,:2].all(), wins[...,2].all()
    route = 'both' if rays and light else 'rays' if rays else 'light' if light else 'neither'
    return means, route


def table(values):
    line('Galaxy','Disk','Anchor','Metric',*(k.title() for k in S.ARMS))
    line('---','---:','---','---',*(['---:']*len(S.ARMS)))
    for (g,d), rows in values.items():
        for label, block in zip('AB',rows,strict=True):
            for metric, vals in zip(METRICS,block,strict=True):
                line(g,d,label,metric,*vals)


def main():
    sites = read()
    means, route = summarize(sites)
    print('# D-368 · Which supplied ingredient reduces control error?\n')
    print('[Archive](../../results/p6/'+S.PATH.name+') · [Method](../research/P6_arc_fit_noise.md) · '
          '[Reference](P6_arc_anchor.md)\n')
    print(f'Consistent reduction across galaxy means, anchors and metrics **{route}**. '
          f'These {len(sites)} reused disks come from {len(means)} simulated galaxies. '
          'Anchors repeat disks. No injected halos or blind location decisions.\n')
    print('Each entry is a mean square. Pixels use the common shot and sky scale. '
          'Each bank uses every noncentral trial contrast. Compare within rows. '
          'Native is the original source-only mean-input fit. Padded is the baseline '
          'for the substitutions. Rays and Centered supply the true geometry under '
          'different grid origins. Light uses the true source with fitted rays. '
          'Both checks the simulator. Interaction squares the signed difference of '
          'differences using Rays.\n')
    print('## Reductions against Padded by galaxy and anchor\n')
    line('Metric','Rays','Centered','Light')
    line('---','---:','---:','---:')
    v = np.concatenate(list(means.values()))
    for k, label in enumerate(METRICS):
        line(label,*(f'{lower(v[:,k,j],v[:,k,1]).sum()}/{len(v)}' for j in (2,3,4)))
    print('\n## Galaxy means with equal weight per disk\n')
    table(means)
    print('\n## Individual disks\n')
    table(sites)


if __name__ == '__main__':
    main()
