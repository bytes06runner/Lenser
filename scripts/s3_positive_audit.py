"""D-218. Inspect the fitted amplitude ceiling and paired shortlist sensitivity."""
from pathlib import Path
import sys
import numpy as np
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_positive_positions as S
from scripts.s3_positive_report import incomplete, replay


def holm(p):
    p = np.asarray(p, dtype=float)
    if p.ndim != 1 or not np.isfinite(p).all() or np.any((p<0)|(p>1)):
        raise ValueError('invalid probability')
    order = np.argsort(p, kind='stable')
    out = np.zeros_like(p)
    out[order] = np.minimum(1., np.maximum.accumulate(p[order]*np.arange(len(p),0,-1)))
    return out


def report():
    run,cfg,_ = replay()
    cut = run['cuts']['refit']
    lines = ['# Calibration tail and paired shortlist checks','',
             'Post hoc audit by `scripts/s3_positive_audit.py`. The rows include the highest '
             'calibration scores through the cutoff, then every evaluation flag. '
             'The negative has no added halo. Strength is a multiplier of deflection, '
             'not a mass estimate. A flag requires a score strictly above the cutoff.',
             '', '| Group | Galaxy ID | Score | Strength | At ceiling | Lens bound | Incomplete | Offset (arcsec) |',
             '|---|---:|---:|---:|---|---|---|---:|']
    def row(g,j,name):
        s = g['scores'][j]
        best = min(s['trials'],key=lambda r:r['cost'])
        z = s['refit']['score']
        offset = np.linalg.norm(np.asarray(s['refit']['position'])-g['scene']['position'])
        dist = f'{offset:.3f}' if j else '—'
        lines.append(f"| {name} | {g['scene']['galaxy']} | {z:.4f} | {best['strength']:.4f} | "
                     f"{best['upper']} | {best['lens_bound']} | {incomplete(s)} | {dist} |")
    for g in sorted([r['cosmos'] for r in run['cal']],key=lambda g:-g['scores'][0]['refit']['score']):
        if g['scores'][0]['refit']['score'] >= cut:
            row(g,0,'Calibration')
    checks = []
    for key,label in [('cosmos','COSMOS'),('cosmos_twin','Smooth copy')]:
        for r in run['rows']:
            g = r[key]
            for j,s in enumerate(g['scores']):
                if s['refit']['score'] > cut:
                    row(g,j,label+(' injected' if j else ' negative'))
        for k,_,_,gain,loss,_ in S.positions(run,cfg,key)[1]:
            if k == len(run['grid']):
                continue
            p = binomtest(gain,gain+loss, .5, alternative='two-sided').pvalue if gain+loss else 1.
            checks.append((label,k,gain,loss,p))
    lines += ['', '## Are nearby proposals more common after injection?', '',
              'Exact two-sided tests on the discordant galaxy pairs at every inspected '
              'shortlist length except the full grid. Holm adjustment covers the rows '
              'below. This does not cover earlier experimentation or method selection.',
              '', '| View | Length | Gained | Lost | Raw p | Holm p |','|---|---:|---:|---:|---:|---:|']
    for (label,k,gain,loss,p), adjusted in zip(checks,holm([r[-1] for r in checks]),strict=True):
        lines.append(f'| {label} | {k} | {gain} | {loss} | {p:.5f} | {adjusted:.5f} |')
    lines += ['', '[Original comparison](P6_positive.md) · [Where positions were lost](P6_positive_positions.md)','']
    return '\n'.join(lines)


if __name__=='__main__':
    print(report(),end='')
