"""D-217. Diagnostic of the maximum relative to the spread of each score map."""
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_positive_report as R


def peak(scores):
    z = np.asarray(scores, dtype=float)
    if z.ndim != 1 or len(z)<2 or not np.isfinite(z).all() or z.std() <= 0:
        raise ValueError('invalid position scores')
    return float((z.max()-z.mean())/z.std())


def report():
    run,cfg,cal = R.replay()
    k = cfg['calibration_flags']
    values = np.array([peak(x['ranking']) for x in cal])
    cut = np.sort(values)[-k-1]
    if sum(values > cut) != k:
        raise ValueError('tied calibration')
    lines = ['# Image-relative peak on spent search maps','',
             f"Post hoc replay by `scripts/s3_positive_relative.py`. The threshold {cut:.4f} flags "
             f"{k}/{len(cal)} earlier negative COSMOS images. Each view has {cfg['groups']} paired groups.",
             '', 'Subtract the map mean and divide by the population standard deviation of the map. '
             'The response is a relative contrast. The empirical cutoff applies to the maximum over the image.',
             '', '| View | Flags | Located | Quiet | False | Incomplete initial fits among located |',
             '|---|---:|---:|---:|---:|---:|']
    for v,label in [('cosmos','COSMOS'), ('cosmos_twin','Smooth copy')]:
        counts = np.zeros(5,dtype=int)
        for r in run['rows']:
            group = r[v]
            a,b = group['scores']
            neg, pos = [peak(s['ranking'])>cut for s in (a,b)]
            near = np.linalg.norm(np.array(b['screen']['position'])-group['scene']['position'])<=cfg['localization']
            hit = pos and near
            counts += [pos,hit,hit and not neg,neg,hit and bool(b['start_failed'] or b['initial']['status'])]
        lines.append('| '+label+' | '+' | '.join(map(str,counts))+' |')
    lines += ['', 'Quiet requires an unflagged negative companion. Failed fits are retained. '
              'This reuses the [development results](P6_positive.md) that motivated the rule.','']
    return '\n'.join(lines)


if __name__=='__main__':
    print(report(),end='')
