"""D-325. Inspect the archived preference for the D-324 injected-image winner."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_preference as P
D = P.D


def main():
    plan,items,seed = P.inputs()
    doc = D.read_results(P.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,P.__file__,seed)!=plan:
        raise ValueError('invalid replay')
    grid = np.array(plan['meta']['meta']['grid'])
    pairs = {}
    for (task,sites),row in zip(items,doc['results']['rows'],strict=True):
        _,src,j,s,digest,_ = task
        g = src['galaxy']
        if (g,j,s,digest)!=(row['galaxy'],row['scene'],row['stream'],row['digest']):
            raise ValueError('incorrect exposure')
        for (p,old,_,_),r in zip(sites,row['records'],strict=True):
            ids = r['locations']
            if r['site']!=p or ids!=old['locations']:
                raise ValueError('incorrect grid')
            terms = np.stack([r['terms'][k] for k in ('target','exterior')])
            if not j:
                np.testing.assert_allclose(terms[:,:,1],0.)
            scores = np.array(old['arms']['base']['per_center']['joint_base'])[:,1]
            np.testing.assert_allclose(terms.sum(axis=(0,2)),scores,atol=1.e-7,rtol=1.e-7)
            near = int(np.argmin(np.linalg.norm(grid[ids]-src['position'],axis=1)))
            pairs.setdefault((g,p,s),{})[j] = ids,near,terms,scores
    print('# Where did the local preference come from?\n')
    print(f'D-325 · [Archive](../../results/p6/{P.PATH.name}) · [Method](../research/P6_arc_overlap.md). '
          'Use the D-324 small-template winner on the injected image for both exposures. '
          'Subtract the nearest grid score from its score. Positive values favour the winner. '
          'The paired row is the injection minus control, including the effects of refitting.\n')
    print('Galaxy | Site | Stream | Nearest | Winner | Exposure | Smooth | Signal | Noise | Signed cost | Total')
    print('---|---:|---|---:|---:|---|---:|---:|---:|---:|---:')
    separate = []
    for (g,p,s),pair in pairs.items():
        ids,near,_,values = pair[1]
        w = int(np.argmax(values))
        if pair[0][:2]!=(ids,near):
            raise ValueError('location change')
        rows = []
        for j in (0,1):
            _,_,mat,scores = pair[j]
            diff = mat[:,w]-mat[:,near]
            np.testing.assert_allclose(diff.sum(),scores[w]-scores[near],atol=1.e-7)
            rows.append(diff)
        prefix = f"{g} | {p} | {'AB'[s]} | {ids[near]} | {ids[w]} | "
        for label,v in [('control',rows[0]),('injected',rows[1]),('paired',rows[1]-rows[0])]:
            print(prefix+label+' | '+fmt([*v.sum(0),v.sum()]))
        for k,v in zip(('target','exterior'),rows[0],strict=True):
            separate.append(prefix+k+' | '+fmt([v[0],v[2],v[3],v.sum()]))
    print('\n## Control preference by region\n')
    print('Galaxy | Site | Stream | Nearest | Winner | Region | Smooth | Noise | Signed cost | Total')
    print('---|---:|---|---:|---:|---|---:|---:|---:|---:')
    print(*separate,sep='\n')
    print('\nSmooth includes all smooth prediction errors. Noise holds the fitted operators fixed. '
          'Cost is minus half the squared whitened template norm. The control signal is zero by construction. '
          'The components describe local scores, not a measured recovery probability.')


def fmt(values):
    return ' | '.join(f'{x:+.6f}' for x in values)


if __name__=='__main__':
    main()
