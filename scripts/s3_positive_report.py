"""Verify public low-mass results and display calibration and optimiser diagnostics."""
from pathlib import Path
import ast
import sys

import numpy as np
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_positive as P
from lenser.results_io import read_results

NAMES = dict(source='Earlier grid', screen='Positive grid screen', refit='Nonlinear refit')
PATH = ROOT/'results/p6/s3_positive_v1.json'


def verify_score(s, grid, cfg, *, require_source=True):
    ranks = np.asarray(s['ranking'])
    if ranks.shape != (len(grid),) or not np.isfinite(ranks).all() or not np.isfinite(s['rms']):
        raise ValueError('bad rank vector')
    top = np.argsort(-ranks, kind='stable')[:cfg['shortlist']]
    if [r['index'] for r in s['trials']] != top.tolist():
        raise ValueError('changed shortlist')
    best = min(s['trials'], key=lambda r: r['cost'])
    base = min(s[k]['cost'] for k in ('initial','null','retry'))
    for k in ('initial','null','retry'):
        if s[k]['strength'] != 0:
            raise ValueError('nonzero null')
    for r in [s['initial'],s['null'],s['retry'],*s['trials']]:
        if not 0 <= r['strength'] <= cfg['max_strength']+1.e-12 or not np.isfinite(r['cost']):
            raise ValueError('invalid trial')
    scale = max(1., s['rms'])
    z = np.sqrt(2*max(base-best['cost'],0.))/scale if best['strength']>0 else 0.
    for k, index, score in [('refit',best['index'],z), ('screen',top[0],ranks[top[0]]/scale)]:
        np.testing.assert_allclose(s[k]['position'],grid[index],rtol=0.,atol=1.e-12)
        np.testing.assert_allclose(s[k]['score'],score,rtol=1.e-12,atol=1.e-12)
    if require_source and np.linalg.norm(grid-s['source']['position'],axis=1).min() > 1.e-12:
        raise ValueError('off-grid baseline')


def replay(path=PATH):
    doc = read_results(path)
    p, run = doc['provenance'], doc['results']
    launcher = ROOT/'kaggle/jobs/p6_s3_positive/launch.py'
    pin = next(ast.literal_eval(line.split('=',1)[1].strip()) for line in
               launcher.read_text().splitlines() if line.startswith('PINNED_COMMIT ='))
    if p['git_commit'] != pin or p['git_dirty'] or not p['entry_point']['clean']:
        raise ValueError('unverified run')
    meta = P.plan()
    if any(p['config'][k] != value for k,value in meta.items()):
        raise ValueError('unexpected settings')
    cfg, grid = meta['plan'], np.array(run['grid'])
    np.testing.assert_array_equal(grid,P.load('grid')[0]['grid'])
    P.check(run['cal'],run['rows'],cfg)
    for block in run['cal']+run['rows']:
        for group in block.values():
            for s in group['scores']:
                verify_score(s,grid,cfg)
    cal = [r['cosmos']['scores'][0] for r in run['cal']]
    cuts = P.lock(cal,cfg)
    if cuts != run['cuts'] or P.evaluate(run['rows'],cfg,cuts,grid) != run['evaluation']:
        raise ValueError('changed evaluation')
    return run, cfg, cal


def sensitivity(rows, cal, cfg, name):
    z = np.array([r[name]['score'] for r in cal])
    # Keep the same empirical alarm count when dropping one calibration galaxy.
    cuts = np.sort(np.array([np.delete(z,i) for i in range(len(z))]),axis=1)[:,-cfg['calibration_flags']-1]
    data = [r['cosmos'] for r in rows]
    values = np.array([[s[name]['score'] for s in r['scores']] for r in data])
    near = np.array([np.linalg.norm(np.asarray(r['scores'][1][name]['position'])-r['scene']['position'])
                     <= cfg['localization'] for r in data])
    count = (values[None,:,:]>cuts[:,None,None]) & np.column_stack([np.ones(len(rows),bool),near])
    counts = count.sum(axis=1)
    return [f'{x.min()}–{x.max()}' for x in counts.T]


def incomplete(s):
    return s['start_failed'] or any(t['status'] != 0 for t in
                   (s['initial'], s['null'], s['retry'], *s['trials']))


def reliability(run, cfg):
    """Additional audit. Preserve the original outcome and the full denominators."""
    def failures(group):
        return sum(bool(incomplete(s)) for s in group)
    count = {'Calibration': failures([r['cosmos']['scores'][0] for r in run['cal']])}
    strict = {}
    for view in P.VIEWS:
        scenes = [r[view] for r in run['rows']]
        for j, label in enumerate(('negative','injected')):
            count[view+' '+label] = failures([r['scores'][j] for r in scenes])
        loc, quiet, false, zero, near = 0, 0, 0, 0, 0
        for g in scenes:
            neg, pos = g['scores']
            z = pos['refit']['score']
            eligible = z > 0 and not incomplete(pos)
            zero += int(z == 0.)
            close = np.linalg.norm(np.asarray(pos['refit']['position'])-g['scene']['position']) <= cfg['localization']
            near += int(eligible and close)
            alarm = neg['refit']['score'] > run['cuts']['refit']
            false += int(alarm and not incomplete(neg))
            hit = eligible and close and z > run['cuts']['refit']
            loc += int(hit)
            quiet += int(hit and not alarm and not incomplete(neg))
        strict[view] = dict(located=loc, quiet=quiet, false=false, zero=zero, near=near)
    ok = all(x <= cfg['max_failed_fraction']*(cfg['cal_groups'] if k=='Calibration' else cfg['groups'])
             for k,x in count.items())
    return count, strict, ok


def report(path=PATH):
    run, cfg, cal = replay(path)
    n = cfg['groups']
    ev = run['evaluation']
    lines = ['# Looking for small halos in structured galaxy light','',
             'Generated by `scripts/s3_positive_report.py` from the [Kaggle record](../../results/p6/s3_positive_v1.json).',
             '', f"Parent mass {cfg['masses'][0]:.0e} solar masses before truncation. "
             f"Each method flags {cfg['calibration_flags']} of {len(cal)} earlier COSMOS negatives. "
             f"Each view uses the same {n} new galaxies. The lens, halo and noise are simulated.",
             '', f"Near means within {cfg['localization']} arcsec. Located requires a flag too. Quiet also requires "
             "an unflagged negative companion. All injections count. Intervals are marginal 95% Wilson intervals.",
             '', '| View | Method | Near | Flags | Located | Quiet | False alarms |',
             '|---|---|---:|---:|---:|---:|---:|']
    def rate(x):
        lo,hi = binomtest(x,n).proportion_ci(method='wilson')
        return f'{x}/{n} [{lo:.1%}, {hi:.1%}]'
    views = [('cosmos','COSMOS'),('cosmos_twin','Smooth copy')]
    for key,label in views:
        for k,title in NAMES.items():
            a = ev['views'][key]['arms'][k]
            lines.append(f"| {label} | {title} | {a['near']} | {a['flags']} | {rate(a['located'])} | "
                         f"{a['quiet']} | {rate(a['false'])} |")
    lines += ['', '## Paired differences in flagged locations', '',
              'Refit minus comparator in percentage points. Bootstrap intervals resample galaxy IDs and '
              'condition on calibration. All-zero differences cannot establish equivalence.',
              '', '| View | Comparator | Difference | 95% interval |','|---|---|---:|---:|']
    for key,label in views:
        for arm,v in ev['views'][key]['paired'].items():
            a,b = v['ci']
            lines.append(f"| {label} | {NAMES[arm]} | {v['delta']*100:+.1f} | [{a*100:+.1f}, {b*100:+.1f}] |")
    lines += ['', '## Calibration sensitivity on COSMOS', '',
              'Omit each calibration image once and keep the same alarm count. Ranges are counts, not uncertainty intervals.',
              '', '| Method | Original cut | False range | Located range |','|---|---:|---:|---:|']
    for arm,title in NAMES.items():
        false,located = sensitivity(run['rows'],cal,cfg,arm)
        lines.append(f"| {title} | {run['cuts'][arm]:.4f} | {false} | {located} |")
    lines += ['', '## Search and optimisation', '',
              f"Rank {len(run['grid'])} positions and refit {cfg['shortlist']}. "
              "The shortlist column counts injections with any nearby candidate. Other columns show "
              "counts on negative / injected images. Incomplete includes any nonzero solver status "
              "in the positive fit or any continuation. Joint refers to the earlier initialiser.",
              '', '| View | Shortlist | Incomplete | Joint incomplete | Lens bound at winner | Strength limit | Retry lowered null |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for key,label in views:
        v = ev['views'][key]
        counts = [' / '.join(map(str,v['diagnostics'][k])) for k in
                  ('incomplete','joint_incomplete','best_bound','strength_bound','retry_lower')]
        lines.append(f"| {label} | {v['shortlist']}/{n} | "+' | '.join(counts)+' |')
    lines += ['', '### Development criteria','']
    for k,name in [('gain','Positive paired lower bounds on COSMOS'),
                   ('false',f"Observed false alarms at most {cfg['max_false_rate']:.0%} in each view"),
                   ('numerical',f"Incomplete refits at most {cfg['max_failed_fraction']:.0%} in each group")]:
        lines.append(f"- {name} — {'pass' if ev['checks'][k] else 'fail'}")
    count, strict, ok = reliability(run, cfg)
    lines += ['', '## Additional numerical audit', '',
              'The original solver check omits the initial joint fit and calibration. The additional '
              'guard counts any incomplete step per image in each group, including calibration. '
              'A solver success code alone cannot guarantee stability.', '',
              '| Group | Incomplete | Total |', '|---|---:|---:|']
    for label,x in count.items():
        lines.append(f"| {label} | {x} | {len(cal) if label=='Calibration' else n} |")
    lines += ['', f"Additional guard — {'pass' if ok else 'fail'}.",
              '', 'Keep the original cutoff and count incomplete fits as abstentions. '
              'Quiet requires a completed negative. Exclude nonpositive gains from position counts. '
              'All denominators remain unchanged. This is a sensitivity check with no recalibration.',
              '', '| View | Zero gain | Eligible near | Located | Quiet | False |','|---|---:|---:|---:|---:|---:|']
    for key,label in views:
        a = strict[key]
        lines.append(f"| {label} | {a['zero']} | {a['near']} | {a['located']} | {a['quiet']} | {a['false']} |")
    lines += ['', '[Scope, assumptions and checks](../research/P6_positive.md)','']
    return '\n'.join(lines)


if __name__=='__main__':
    print(report(),end='')
