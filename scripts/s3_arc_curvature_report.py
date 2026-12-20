"""Report the paired D-318 screens. No model selection on injections."""
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_curvature as M, s3_arc_fixed_report as R

D = M.D


def summarize(pairs, arm):
    loss = {}
    response, peak = [], []
    for (gal, site, s), (label, control, injected) in pairs.items():
        c, i = control['arms'], injected['arms']
        loss.setdefault(gal, []).append(c[arm]['loss']-c['base']['loss'])
        if label == 'repeat':
            peak.append(max(c[arm]['scores'])-max(c['base']['scores']))
        if label == 'near':
            def contrast(k):
                return i[k]['scores'][1]-c[k]['scores'][1]
            response.append(contrast(arm)-contrast('base'))
    if not peak or not response:
        raise ValueError('missing required comparison')
    avg = {k: float(np.mean(v)) for k, v in loss.items()}
    if not np.isfinite(peak+response+list(avg.values())).all():
        raise ValueError('invalid changes')
    passed = max(peak)<0 and min(response)>=0 and max(avg.values())<=0
    return peak, response, avg, passed


def main():
    plan, jobs, seed = M.inputs()
    doc = D.read_results(M.PATH)
    rows = {}
    for (gal, site, j, s), group, z, old in R.records(plan, jobs, doc, M.__file__, seed):
        if set(z['arms']) != set(plan['arms']) or j not in (0, 1):
            raise ValueError('missing comparison')
        D.B.D.check(z['arms']['base'], old['directions'][0]['arms']['high'])
        if z['partners'] != len(old['directions'][0]['selection']['high']['ids']):
            raise ValueError('partner count')
        key = gal, site, s
        pair = rows.setdefault(key, [group, None, None])
        if group != pair[0] or pair[1+j] is not None:
            raise ValueError('changed pairing')
        pair[1+j] = z
    arms = plan['arms']
    checks = {arm: summarize(rows, arm) for arm in arms[1:]}
    peaks, responses, losses, passed = checks['both']
    fmt = lambda a: ' / '.join(f'{v:+.6f}' for v in a)
    print('# Paired screen for changes to lens shape and galaxy reconstruction\n')
    print(f'D-318 · [Archive](../../results/p6/{M.PATH.name}) · [Design](../research/P6_arc_fixed.md). '
          f'{len(rows)} pairs on {len(losses)} previously studied galaxies. '
          f'{sum(z["fit"]["final"]["lens_bound"] for _, c, i in rows.values() for z in (c,i))} '
          'original fits reached a lens bound. Fit records and selected partners are unchanged within each exposure.\n')
    print('## Development decision\n')
    print(f'Combined screen **{"pass" if passed else "fail"}**. Changes from base. '
          f'Lower peak in {sum(x<0 for x in peaks)}/{len(peaks)} recurring controls. '
          f'Preserved paired response in {sum(x>=0 for x in responses)}/{len(responses)} nearby pairs. '
          f'Mean predictive loss no higher on {sum(x<=0 for x in losses.values())}/{len(losses)} galaxies. '
          'Only the combined arm was eligible. The decision uses unrounded values.\n')
    print('Change | Recurrent peak differences | Worst nearby response difference | Mean control loss changes '
          + ' / '.join(map(str, losses)))
    print('---|---|---:|---')
    for arm, (p, r, m, ok) in checks.items():
        print(f'{arm} | {fmt(p)} | {min(r):+.6f} | {fmt(m.values())}')
    base = plan['meta']['meta']['base']
    mass = base['config']['scan']['mass']
    print(f'\n## Matched exposures\n\nScores use {mass:g} and {mass*base["fraction"]:g} solar mass templates. '
          'Peak is the larger control score at this site only. Response is injected minus control score at the '
          'smaller template. Energy is its squared whitened norm on the injection. Alignment is the small score plus half its energy. '
          'Loss, count RMSE and mean variance in squared counts refer to the control target. '
          'Donors are control / injected. Each arm uses its own predictive covariance.\n')
    print('Galaxy | Site | Stream | Group | Donors | Arm | Peak | Small control | Small injected | Response | Energy | Control alignment | Injected alignment | Loss | RMSE | Variance')
    print('---|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for (gal, site, s), (label, c, i) in rows.items():
        for arm in arms:
            a, b = c['arms'][arm], i['arms'][arm]
            ac, bi = a['scores'][1], b['scores'][1]
            vals = [max(a['scores']), ac, bi, bi-ac, b['energy'][1], ac+.5*a['energy'][1], bi+.5*b['energy'][1], a['loss'], a['rmse'], a['variance']]
            print(f"{gal} | {site} | {'AB'[s]} | {label} | {c['partners']} / {i['partners']} | {arm} | "
                  + ' | '.join(f'{v:.6f}' for v in vals))
    print('\nRepeated streams and overlapping patches are dependent. No blind localization, false-positive rate or new validation.')


if __name__ == '__main__':
    main()
