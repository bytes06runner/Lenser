"""D-339. Frozen nuisance interventions on the D-338 small trial scores."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_fine_disk_report as P
from scripts.s3_arc_sector_error_report import fmt

CASES = ('observed','no direct noise','no smooth mismatch','signal and cost')


def interventions(q,scores):
    mismatch,signal,noise = np.asarray(q['terms'])
    cost = -.5*np.asarray(q['energy'])
    parts = np.vstack([mismatch,signal,noise,cost])
    if not np.isfinite(parts).all() or np.any(cost>0):
        raise ValueError('invalid terms')
    np.testing.assert_allclose(parts.sum(0),scores,atol=1.e-7,rtol=1.e-7)
    return np.array([scores,mismatch+signal+cost,signal+noise+cost,signal+cost]),parts


def main():
    pairs,tol = P.read()
    print('# Can a fine grid locate the simulated change if the nuisance terms are supplied?\n')
    print(f'D-339 · [Archive](../../results/p6/{P.F.PATH.name}) · [Method](../research/P6_arc_trace.md). '
          'Nearby injection disks only. Fits, masks, template costs and weights remain noise dependent. '
          'Only the observed scores are available to a search. No detection rate.\n')
    print('Pixels | Terms | Closer than center | Within tolerance | Nearest trial | Same winner across streams')
    print('---|---|---:|---:|---:|---:')
    details = []
    for arm in P.F.ARMS:
        rows = []
        choices = {}
        for (g,s,p),pair in pairs.items():
            i,_,d = pair[1]
            if d[0]>tol:
                continue
            scores = i['arms'][arm]
            maps,terms = interventions(i['diagnostics'][arm],scores['scores'])
            w = maps.argmax(1)
            if w[0]!=scores['winner']:
                raise ValueError('changed winner')
            nearest = d.argmin()
            gap = terms[:,w[0]]-terms[:,nearest]
            np.testing.assert_allclose(gap.sum(),maps[0,w[0]]-maps[0,nearest],atol=1.e-7)
            rows.append(np.array([d[w]<d[0],d[w]<=tol,w==nearest]))
            choices.setdefault((g,p),{})[s] = (w,i['grid'])
            details.append(f"{arm} | {g} | {'AB'[s]} | {p} | "+fmt([d[0],d[nearest],*d[w],*gap]))
        matches = []
        for pair in choices.values():
            (x,u),(y,v) = pair[0],pair[1]
            np.testing.assert_array_equal(u,v)
            matches.append(x==y)
        for key,counts,n in zip(CASES,np.sum(rows,axis=0).T,np.sum(matches,axis=0),strict=True):
            print(f'{arm} | {key} | '+' | '.join(f'{k}/{len(rows)}' for k in counts)+f' | {n}/{len(matches)}')
    print('\n## Distances and observed winner minus nearest score contributions\n')
    print('Distances in arcsec. Each gap compares fixed indices in the original score. '
          'Positive terms favor the observed winner. A winner inside the tolerance can still be farther from the halo.\n')
    print('Pixels | Galaxy | Stream | Site | Center | Nearest | Observed | No direct noise | No mismatch | Signal and cost | '
          'Mismatch gap | Signal gap | Noise gap | Cost gap')
    print('---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    print(*details,sep='\n')


if __name__=='__main__':
    main()
