"""D-413. Forecast changes at unchanged positions across exterior refits."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_positive_response_report as A

P, R, line, fmt, table, ratio = A.P, A.R, A.line, A.fmt, A.table, A.ratio
cmp = P.V.compare
PAIRS = ('A', 'B')
SCENES = ('Control', 'Injection')
METHODS = ('joint', 'signed')
MAPS = ('J', 'S', 'X')


def observed(pair, method):
    """No simulation split, scene label, or position enters a score."""
    terms = [v['terms'][method] for v in pair]
    x, e = (np.asarray([v[k] for v in terms]) for k in ('observed', 'energy'))
    if (x.ndim != 2 or x.shape[0] != 2 or x.shape[1] < 2 or e.shape != x.shape
            or not np.isfinite([x, e]).all() or (e <= 0).any()):
        raise ValueError('invalid projection or energy')
    return x.mean(axis=0) / np.sqrt(e.mean(axis=0))


def cross(x):
    """Input axes are pair, method, position. Transfer only the other change."""
    if x.ndim != 3 or x.shape[:2] != (2, 2) or x.shape[2] < 2 or not np.isfinite(x).all():
        raise ValueError('incompatible maps')
    other = (x[:, 1] - x[:, 0])[::-1]
    y = x[:, 0] + other
    np.testing.assert_allclose(y.sum(axis=0), x[:, 1].sum(axis=0), atol=1e-10, rtol=1e-10)
    return np.concatenate((x, y[:, None]), axis=1)


def select(x):
    return [P.V.positive_peaks(pair[0]) for pair in x]


def replay(fits):
    x = np.array([[observed(fits[p], m) for m in METHODS] for p in PAIRS])
    scores = cross(x)
    leaders = select(scores)
    # Only after selection, check the archived split and apply the identical
    # linear map to each term. Smooth includes the fitted residual.
    parts = np.array([[A.X.T.components([v['terms'][m] for v in fits[p]])
                       for m in METHODS] for p in PAIRS])
    np.testing.assert_array_equal(parts[:, :, 2], 0.)
    smooth, direct = (cross(parts[:, :, k]) for k in (0, 1))
    np.testing.assert_allclose(smooth + direct, scores, atol=1e-10, rtol=1e-10)
    return dict(scores=scores, smooth=smooth, direct=direct, leaders=leaders)


def delta(x):
    return x[:, 1] - x[:, 0]


def errors(y, forecast):
    # Null forecast, unselected spatial mean, fixed coordinate.
    return np.stack([abs(y), abs(y - forecast.mean()), abs(y - forecast)], axis=-1)


def losses(z, i, grid=False):
    """Mean losses over trials or the selected tie set. Never impute a location."""
    j = 1 - i
    ids = slice(None) if grid else z['leaders'][i]
    if not grid and not ids:
        return None
    d, smooth = delta(z['scores']), delta(z['smooth'])
    target, forecast = smooth[i], d[j]
    agree = np.array([cmp(a, 0.) == cmp(b, 0.) for a, b in zip(target, forecast, strict=True)])
    values = np.column_stack((errors(target, forecast), agree, errors(d[i], forecast),
                              errors(z['smooth'][i, 0], z['scores'][j, 0])))
    return values[ids].mean(axis=0)


def aggregate(items):
    """Each item is a galaxy ID and a sequence of optional directional losses."""
    groups = {}
    used = total = 0
    for galaxy, seq in items:
        group = groups.setdefault(galaxy, [])
        valid = [v for v in seq if v is not None]
        used += len(valid)
        total += len(seq)
        if valid:
            group.append(np.mean(valid, axis=0))
    means = [np.mean(v, axis=0) for v in groups.values() if v]
    return (np.mean(means, axis=0) if means else None, f'{used}/{total}',
            f'{len(means)}/{len(groups)}', len(means) == len(groups) and bool(means))


def forecast_table(rows, data):
    table('Prediction errors', 'Lower absolute error is better. Each triplet compares zero, '
          'the opposite map mean and the same trial on that map. Smooth D is primary. '
          'Agreement is the fraction matching its sign including zero. Total D includes '
          'the direct signal. Smooth J tests prediction of the underlying peak with opposite J. '
          'Leaders condition on positive J. Grid includes all trials. Average within ties, '
          'disks and galaxies in turn. Directions and galaxies show usable / eligible.',
          ['Group','Omit','Scene','Scope','Directions','Galaxies','Smooth D zero','Mean','Same',
           'Agreement','Total D zero','Mean','Same','Smooth J zero','Mean','Same','D passes'])
    passes = []
    for group, sub in P.Q.strata(rows):
        for omit in [None, *sorted({r['galaxy'] for r in sub})]:
            for scene in SCENES:
                for grid in (False, True):
                    items = [(r['galaxy'], [losses(data[r['site']][scene], i, grid)
                                             for i in range(2)]) for r in sub if r['galaxy'] != omit]
                    v, use, galaxies, complete = aggregate(items)
                    ok = complete and cmp(v[2], min(v[:2])) == '-'
                    if not grid:
                        passes.append(ok)
                    line(group, omit or 'None', scene, 'Grid' if grid else 'Leaders', use,
                         galaxies, *(fmt(x) for x in (v if v is not None else [None]*10)),
                         'check only' if grid else ok)
    print(f'\nLeader forecasts passing both comparisons with galaxy coverage: {ratio(passes)}.\n')
    return bool(passes) and all(passes)


def positions(rows, data):
    table('The original joint leaders', 'First pair selects the trial. Read the other pair '
          'at exactly that index even if it has no positive peak. N/A means zero won the '
          'first map. A tie gets a row for each location. Signs compare opposite D with '
          'first smooth D.',
          ['Site','Scene','First','Index','Other leaders','J','Other J','Smooth J',
           'D','Smooth D','Direct D','Other D','Other smooth D','Other direct D','Sign match'])
    for r in rows:
        for scene, z in data[r['site']].items():
            d, s, h = (delta(z[k]) for k in ('scores', 'smooth', 'direct'))
            for i, pair in enumerate(PAIRS):
                j = 1-i
                for k in z['leaders'][i] or [None]:
                    prefix = [r['site'], scene, pair, 'none' if k is None else k,
                              P.code(z['scores'][j, 0])]
                    if k is None:
                        line(*prefix, *(['N/A']*10))
                        continue
                    values = [z['scores'][i,0,k], z['scores'][j,0,k], z['smooth'][i,0,k],
                              d[i,k], s[i,k], h[i,k], d[j,k], s[j,k], h[j,k]]
                    line(*prefix, *(fmt(v) for v in values), cmp(s[i,k],0.) == cmp(d[j,k],0.))

def safety(r, data, i, *, paired=True):
    c, f = (data[k] for k in SCENES)
    np.testing.assert_array_equal(c['direct'], 0.)
    j = r['j']
    out = []
    for m, name in enumerate(MAPS):
        control, full = c['scores'][i,m], f['scores'][i,m]
        a = R.trial(dict(control=control, full=full), r['d'], r['inside'])
        measures = dict(direct=f['direct'][i,m,j], paired=full[j]-control[j],
                        gap=full[j]-max(0.,np.delete(full,j).max()),
                        control=max(0.,control.max()))
        if paired and name != 'X':
            ref = A.assess(r, PAIRS[i], METHODS[m])
            np.testing.assert_allclose(list(measures.values()), [ref[k] for k in measures],
                                       atol=1e-10, rtol=1e-10)
        peak = a['full']
        out.append(dict(**measures, peak=peak['peak'], offset=peak['offset'],
                        win=peak['win'], nearest=peak['nearest'], ctrl_peak=a['control']['peak'],
                        distinct=a['distinct']))
    return out


def protected(pairs):
    # p[0] is J, p[2] is X. The two counts concern the same nearby roster.
    for base, _, x in pairs:
        if (any(cmp(x[k],base[k])=='-' for k in ('paired','direct')) or
                cmp(x['control'],base['control'])=='+' or (base['win'] and not x['win'])):
            return False
    return sum(p[2]['nearest'] for p in pairs) > sum(p[0]['nearest'] for p in pairs)


def guard_table(rows, data):
    results = {r['site']:[safety(r, data[r['site']], i) for i in range(2)] for r in rows}
    table('Signal protection', 'Counts over directions, not independent observations. '
          'Compare the indicated map against J for losses in signed nearest direct score '
          'and paired lift, higher control peak, smaller margin, and lost regional wins. '
          'Distinct requires a regional win above the control maximum with a quiet control '
          'in that region. No alarm threshold is applied.',
          ['Group','Map','Direct down','Lift down','Control up','Gap down','Lost region',
           'Nearest','Region','Distinct'])
    for group, sub in P.Q.strata(rows):
        pairs = [p for r in sub for p in results[r['site']]]
        for m, name in enumerate(MAPS):
            line(group, name, *(ratio(cmp(p[m][k],p[0][k]) == sign for p in pairs)
                                for k, sign in [('direct','-'),('paired','-'),
                                                ('control','+'),('gap','-')]),
                 ratio(p[0]['win'] and not p[m]['win'] for p in pairs),
                 *(ratio(p[m][k] for p in pairs) for k in ('nearest','win','distinct')))
    nearby = [p for r in rows if r['near'] for p in results[r['site']]]
    table('Paired lift check', 'At the nearest trial, the change in paired lift equals '
          'the change in direct projection plus the change in the remaining paired score. '
          'The remainder includes differences in refits and filters. A reversal starts '
          'strictly positive and ends strictly negative. Counts are descriptive.',
          ['Group','Change','Remainder down','Positive to negative','Direct up but lift down'])
    for group, sub in P.Q.strata(rows):
        pairs = [p for r in sub for p in results[r['site']]]
        for m in (1,2):
            def rest(v):
                return v['paired']-v['direct']
            line(group, 'J to '+MAPS[m],
                 ratio(cmp(rest(p[m]),rest(p[0]))=='-' for p in pairs),
                 ratio(cmp(p[0]['paired'],0.)=='+' and cmp(p[m]['paired'],0.)=='-' for p in pairs),
                 ratio(cmp(p[m]['direct'],p[0]['direct'])=='+' and
                       cmp(p[m]['paired'],p[0]['paired'])=='-' for p in pairs))
    table('Whole-map replay', 'Direct is the projection of the injected light at the nearest '
          'trial with each filter fixed. Lift subtracts the matched control score there, '
          'including refit effects. Gap compares that trial against all rivals and zero. '
          'Offsets are in arcseconds. Peak IDs are zero-based. A control has no true location.',
          ['Site','Nearby','First','Map','Target','Direct','Lift','Gap','Leader','Offset',
           'Control leader','Control height'])
    for r in rows:
        for pair, values in zip(PAIRS, results[r['site']], strict=True):
            for name, v in zip(MAPS, values, strict=True):
                line(r['site'],r['near'],pair,name,r['j'],fmt(v['direct']),fmt(v['paired']),
                     fmt(v['gap']),v['peak'],fmt(v['offset']),v['ctrl_peak'],fmt(v['control']))
    return protected(nearby)


def report(rows):
    data = {r['site']:{scene:replay(fits) for scene, fits in zip(SCENES,r['fits'],strict=True)}
            for r in rows}
    print('# D-413 · Does the other fit predict a misleading peak?\n')
    print('[Protocol](../research/P6_arc_lens_repeat.md) · '
          '[Input](P6_arc_positive_response.md) · [Previous switch](P6_arc_lens_rivals.md)\n')
    print('Development simulations. A and B have independent exterior noise and share clean '
          'hidden light. J uses joint transfer, S drops lens transfer, D = S − J. '
          'X adds the other pair’s D to J. J and S have their own energy normalization. X has no new normalization. '
          'The average X map equals the average S map by construction. Only the directional '
          'comparisons test transfer. No holdout, threshold changes or new fits.\n')
    forecast = forecast_table(rows, data)
    guard = guard_table(rows, data)
    print('\n## Decision\n')
    print('Fixed-leader forecast across groups and omissions —', 'pass.' if forecast else 'fail.')
    print('Nearby signal protection and nearest improvement —', 'pass.' if guard else 'fail.')
    print('Further review required.' if forecast and guard else 'Keep the original joint detector.')
    print()
    positions(rows, data)


if __name__ == '__main__':
    report(A.records())
