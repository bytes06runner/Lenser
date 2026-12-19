"""D-294. Combine the D-293 maps of repeated exposures without refitting."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_swap as W


def pooled(maps):
    """Both exposures of one scene only, with no injection or companion input."""
    a = np.asarray(maps)
    if a.ndim!=2 or a.shape[0]!=2 or not np.isfinite(a).all():
        raise ValueError('need two corresponding exposure maps')
    return dict(mean=a.mean(0),lower=a.min(0))


def report():
    meta,rows,saved = W.read()
    cfg = meta['base']['config']
    grid = np.array(meta['grid'])
    print('# Do two noisy views support the same position?\n')
    print('D-294 · [Individual searches](P6_arc_swap.md). Same galaxy and halo, independent '
          'simulated noise on each view. Average each template score before ranking. '
          'Lower uses the weaker score of the two at each common mass and position.\n')
    print('COSMOS | Method | Error (″) | Gap | Injection peak | Control peak | Control at chosen site and mass | Near')
    print('---|---|---:|---:|---:|---:|---:|---:')
    for row,z in zip(rows,saved,strict=True):
        d = np.tile(np.linalg.norm(grid-row['position'],axis=1),2)
        near = d<=cfg['localization']
        data = {}
        for k in W.KEYS:
            a = np.array([r['scores'] for r in z[k]])
            if a.shape!=(2,len(d)):
                raise ValueError('changed search')
            for v,r in zip(a,z[k],strict=True):
                np.testing.assert_allclose(np.sum(r['terms'],axis=0),v,atol=1.e-7)
            data[k] = dict(A=a[0],B=a[1],**pooled(a))
        for method,v in data['small'].items():
            c = data['control'][method]
            j = v.argmax()
            gap = v[near].max()-v[~near].max()
            print(f"{z['galaxy']} | {method} | {d[j]:.4f} | {gap:+.4f} | {v.max():+.4f} | "
                  f"{c.max():+.4f} | {c[j]:+.4f} | {'yes' if near[j] else 'no'}")
    print(f"\nTolerance {cfg['localization']:g} arcsec. Separate no-halo maps enter only the report. "
          'They share noise streams with the corresponding injections. This is a repeated-exposure '
          'diagnostic on the same development galaxies, without an independent cutoff.')


if __name__=='__main__':
    report()
