"""D-302. Descriptive co-ranking of calibration maxima and null fit losses."""
from pathlib import Path
import sys
import numpy as np
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_tail_report as R


def ranks(loss, peaks, cut):
    loss, peaks = np.asarray(loss), np.asarray(peaks)
    if (loss.shape != peaks.shape or peaks.ndim != 1 or not np.isfinite([loss, peaks]).all()
            or (loss < 0.).any() or not np.isfinite(cut)):
        raise ValueError('invalid loss or peak')
    def rho(a, b):
        if len(a) < 2 or not np.ptp(a) or not np.ptp(b):
            return None
        return float(np.corrcoef(rankdata(a), rankdata(b))[0, 1])
    alarms = peaks > cut
    return dict(rank=rankdata(-loss, method='min'), alarms=alarms,
                full=rho(loss, peaks), others=rho(loss[~alarms], peaks[~alarms]))


def report():
    plan, tail = R.verified()
    data = R.T.read_results(R.T.M.path('cal'))['results']
    rows = data['rows']
    fit = [r['fits'][0] for r in rows]
    loss = np.array([f['fit']['loss'] for f in fit])
    print('# Which controls had the most costly smooth fits?\n')
    print('D-302 · [Calibration archive](../../results/p6/s3_arc_modes_v1_cal.json) · '
          '[Fixed peak checks](P6_arc_tail.md). Exploratory follow-up after inspecting the extremes. '
          'A higher objective can reflect residual error, source smoothing cost or both. '
          'Ranks run from the largest down, with equal losses sharing the best rank.\n')
    print('Method | Controls | Strict alarms | Alarm loss ranks | Spearman, all | Spearman, excluding alarms')
    print('---|---:|---:|---|---:|---:')
    def fmt(v):
        return 'undefined' if v is None else f'{v:+.4f}'
    for k, cut in plan['cuts'].items():
        z = ranks(loss, [max(f[k]) for f in fit], cut)
        flags = z['alarms']
        ids = {a['galaxy'] for a in tail if a['roles'].get(k) == 'alarm'}
        if {r['galaxy'] for r, flag in zip(rows, flags, strict=True) if flag} != ids:
            raise ValueError('inconsistent alarm set')
        order = ', '.join(map(str, sorted(z['rank'][flags])))
        print(f"{k} | {len(rows)} | {flags.sum()} | {order} | {fmt(z['full'])} | {fmt(z['others'])}")
    print('\nCorrelations compare the archived brightness-fit objective with each whole-search maximum. '
          'Both depend on the same pixels. Removing alarms is a descriptive sensitivity check. '
          'Every case remains in the primary comparison. No loss cutoff or change to the search was tested.')


if __name__ == '__main__':
    report()
