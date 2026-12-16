"""Recheck D-194 and D-196 locations and flags from public per-image predictions."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.s3_evidence import load, interval


def matched(rows, truth, cut, arm, j, location, radius):
    target = np.array([location(t) for t in truth])
    winner = np.array([r[j][arm]['position'] for r in rows])
    flagged = np.array([r[j][arm]['score'] > cut for r in rows])
    found = flagged & (np.linalg.norm(winner-target, axis=1) <= radius)
    return found, flagged, target


def report():
    scan, first, digest = load('scan_control')
    trial, current, _ = load('placement')
    plan = first['plan']
    cfg = current['plan']
    if current['parent'] != digest or any(plan[k] != cfg[k] for k in ('scan', 'masses', 'localization')):
        raise ValueError('changed search')
    lines = ['# Blind localisation of a simulated extended halo', '',
             'Generated from public per-image results by `scripts/s3_scan_evidence.py`. '
             'Every rate below counts whole images. Each lens has several matched versions. '
             'These are controlled simulated injections, not observed detections.', '',
             '## D-194 · Development screen', '',
             f"Parent masses before truncation are {min(plan['masses']):.0e} and {max(plan['masses']):.0e} solar masses. "
             f"An injection counts as located if it triggers a flag within {cfg['localization']} arcsec of the true position. "
             f"The search evaluates {len(scan['grid'])} locations without access to the injection label or position.", '',
             '| Source and lens | Adjustment | False flags | Located, lower mass | Located, upper mass |',
             '|---|---|---:|---:|---:|']
    views = ('smooth', 'knots', 'smooth_slope', 'knots_slope')
    titles = ('Smooth', 'Clumpy', 'Smooth, varied slope', 'Clumpy, varied slope')
    methods = dict(knots='Light fit', profile='Light + slope', scaled='Light + scale', joint='All three')
    for v, (name, title) in enumerate(zip(views, titles)):
        rows = scan['scores'][1][v]
        n = len(rows)
        for arm, label in methods.items():
            cal = np.array([g[0][arm]['score'] for view in scan['scores'][0] for g in view])
            threshold = np.sort(cal)[-1-int(np.floor(len(cal)*plan['false_alarm']))]
            np.testing.assert_equal(threshold, scan['cuts'][arm]['cut'])
            false = sum(r[0][arm]['score'] > threshold for r in rows)
            recorded = scan['rates'][arm][name]
            np.testing.assert_allclose(false/n, recorded['false_rate'])
            hits = []
            for j in (1, 2):
                def location(t):
                    kw = t['parameters'][j-1]['angular']
                    return [kw['center_x'], kw['center_y']]
                found, _, _ = matched(rows, scan['truth'][1][v], threshold, arm, j, location, cfg['localization'])
                np.testing.assert_allclose(found.mean(), recorded['localized'][j-1])
                hits.append(int(found.sum()))
            lines.append(f"| {title} | {label} | {false}/{n} | {hits[0]}/{n} | {hits[1]}/{n} |")
    lines += ['', '## D-196 · New groups with no changes to the thresholds', '',
              'Only the larger halo was tested. Peak cases were placed near a bright arc. '
              'Area cases were placed uniformly by area in the annulus. '
              'The brightness control uses the brightest observed pixel. The twin control uses the maximum '
              'from the matched negative. Both keep the same flag decision as the search. '
              'Located counts include all injections in the denominator.', '',
              '| Source and lens | Placement | False flags on matched negatives | Grid accessible | Flagged | Located | Brightest pixel | Negative twin |',
              '|---|---|---:|---:|---:|---:|---:|---:|']
    changes = []
    for v,(name, title) in enumerate(zip(views, titles)):
        rows = trial['scores'][v]
        n = len(rows)
        result = trial['evaluation'][name]
        for j, place in enumerate(('peak','area'), 1):
            arm = 'joint'
            cut = scan['cuts'][arm]['cut']
            found, flag, target = matched(rows, trial['truth'][v], cut, arm, j, lambda t:t['positions'][j-1], cfg['localization'])
            false = sum(r[0][arm]['score'] > cut for r in rows)
            np.testing.assert_equal(false, result['joint']['false']['hits'])
            grid = np.asarray(scan['grid'])
            access = np.linalg.norm(target[:,None]-grid, axis=2).min(1) <= cfg['localization']
            light = np.array([r[j]['peak'] for r in rows])
            twin = np.array([r[0][arm]['position'] for r in rows])
            values = dict(accessible=access, recovery=flag, located=found,
                          brightest=flag & (np.linalg.norm(light-target,axis=1) <= cfg['localization']),
                          negative_twin=flag & (np.linalg.norm(twin-target,axis=1) <= cfg['localization']))
            for k, mask in values.items():
                np.testing.assert_equal(mask.sum(), result['joint'][place][k]['hits'])
            values_text = ' | '.join(f'{mask.sum()}/{n}' for mask in values.values())
            lines.append(f"| {title} | {place} | {false}/{n} | {values_text} |")
        changes.append(f"| {title} | {interval(result['area_minus_peak'])} | "
                       f"{interval(result['joint']['area']['gain_vs_brightest'])} | "
                       f"{interval(result['joint']['area']['gain_vs_twin'])} |")
    lines += ['', '### Paired differences in localisation', '',
              'Percentage points with 95% intervals resampling independent groups within slope assignment. '
              'The same negative is reused for both placements. Intervals condition on the fixed thresholds.', '',
              '| Source and lens | Area minus peak | Area minus brightness | Area minus negative twin |',
              '|---|---:|---:|---:|', *changes, '',
              f"Fits at the iteration limit · D-194 {scan['unconverged']}, D-196 {trial['unconverged']}. "
              'All cases retained.', '', '[Methods and scope](../research/P6_bending.md)', '']
    return '\n'.join(lines)


if __name__ == '__main__':
    print(report(), end='')
