"""D-282. Factorial readout of the archived development injections."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_attribution as H
from lenser.arc_factor import ARMS, average, compare
from lenser.results_io import read_results

T,A,D,S = H.T,H.A,H.D,H.S


def inputs():
    config,meta,rows,saved = T.inputs()
    seed = meta['base']['config']['seed']
    archive = read_results(T.PATH)
    if D.archive(archive,T.__file__,seed)!=config:
        raise ValueError('wrong trace')
    parents,_ = H.inputs()
    records = archive['results']['records']
    for i,(row,rec,old) in enumerate(zip(rows,records,saved,strict=True)):
        ref = read_results(H.path(i))
        if (D.archive(ref,H.__file__,seed)!=dict(parents,index=i) or
                row['galaxy']!=ref['results']['galaxy'] or rec['galaxy']!=row['galaxy']):
            raise ValueError('changed scene or attribution')
        original = [d['matched']['scores'] for f in old['small'] for d in f['cut']]
        for z,v in zip(rec['folds'],original,strict=True):
            np.testing.assert_allclose(T.maps(z['matched'])['observed'],v,rtol=1.e-7,atol=1.e-7)
        rec['fixed'] = ref['results']['rectangles']
    return meta,rows,records


def checked(meta,row,rec):
    grid = np.asarray(meta['grid'])
    ref = rec['fixed']
    fixed = ref['near'],ref['far']
    out = compare(average(rec['folds']),grid,row['position'],meta['base']['config']['localization'],fixed)
    both = out['arms']['both']
    if fixed != (both['near'],both['far']):
        raise ValueError('winner mismatch')
    np.testing.assert_allclose(both['margin'],ref['margin'],atol=1.e-8)
    for arm,k in zip(ARMS,['signal_only','without_baseline','without_noise','observed'],strict=True):
        np.testing.assert_allclose(out['arms'][arm]['error'],ref['errors'][k],atol=1.e-9)
    return out


def report():
    meta,rows,records = inputs()
    results = [checked(meta,row,r) for row,r in zip(rows,records,strict=True)]
    tol = meta['base']['config']['localization']
    print('# Which errors move the peak?\n')
    print('D-282 · `scripts/s3_arc_factor.py` · [Saved components](../../results/p6/s3_arc_trace_v1.json) · '
          '[Original scores](P6_arc_context.md) · [Fixed candidates](P6_arc_attribution.md).\n')
    print(f'Previously examined simulations. The halo signal and template cost are always present. '
          f'Distance to the winning location in arcseconds. Within {tol:g} counts as nearby. '
          'The same D-277 matched cut, rectangles, covariance, two masses and grid are used throughout.\n')
    print('COSMOS | Signal alone | + noise only | + reconstruction only | + both')
    print('---|---:|---:|---:|---:')
    for row,r in zip(rows,results,strict=True):
        print(str(row['galaxy'])+' | '+' | '.join(f"{r['arms'][k]['error']:.4f}" for k in ARMS))
    print('Nearby | '+' | '.join(f"{sum(r['arms'][k]['inside'] for r in results)}/{len(rows)}" for k in ARMS))
    print('\nThe smooth-image residual includes errors in the inferred lens, optics, source and regularization. '
          'Noise is the realized shot plus sky term of the injected exposure. The operator was estimated on that '
          'noisy image, so removing a term does not undo its effect on the fit.\n')
    print('## Score gap, best nearby minus best distant\n')
    print('Positive favours nearby. Fixed compares D-280’s observed winners. Reranked reselects the best '
          'of each set independently. Interaction equals both minus each single-error gap plus the reference.\n')
    print('COSMOS | Comparison | Signal alone | Noise | Reconstruction | Both | Interaction')
    print('---|---|---:|---:|---:|---:|---:')
    for row,r in zip(rows,results,strict=True):
        for k,name in [('fixed','Fixed'),('margin','Reranked')]:
            vals = [r['arms'][arm][k] for arm in ARMS]+[r['interaction'][k]]
            print(f"{row['galaxy']} | {name} | "+' | '.join(f'{v:+.4f}' for v in vals))
    print('\nFixed scores add by construction. Reranking can produce a nonzero contrast without physical '
          'coupling. Only the both column is an actual blind score map. These are forced locations, not alarms.')


if __name__=='__main__':
    report()
