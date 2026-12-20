"""D-326. Post-hoc re-ranking on the D-325 signed products."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_preference as P

MODES = {'both':(0,1,2,3),'noise only':(1,2,3),'smooth only':(0,1,3),'neither':(1,3)}


def ranks(terms,dist,radius):
    terms = np.asarray(terms)
    if terms.shape!=(len(dist),4) or not np.isfinite(terms).all():
        raise ValueError('invalid terms')
    near = int(np.argmin(dist))
    out = {}
    for mode,indices in MODES.items():
        score = terms[:,indices].sum(axis=1)
        w = int(score.argmax())
        out[mode] = (w,w==near,bool(dist[w]<=radius),float(score[w]),
                     float(score[w]-score[near]))
    return out


def main():
    plan,items,seed = P.inputs()
    doc = P.D.read_results(P.PATH)
    if not doc['results']['complete'] or P.D.B.D.archive(doc,P.__file__,seed)!=plan:
        raise ValueError('invalid provenance')
    grid = np.array(plan['meta']['meta']['grid'])
    pairs = {}
    for (task,sites),row in zip(items,doc['results']['rows'],strict=True):
        _,src,j,s,digest,_ = task
        g = src['galaxy']
        if (g,j,s,digest)!=(row['galaxy'],row['scene'],row['stream'],row['digest']):
            raise ValueError('changed sample')
        for (p,old,_,_),r in zip(sites,row['records'],strict=True):
            ids = r['locations']
            if p!=r['site'] or ids!=old['locations']:
                raise ValueError('changed positions')
            terms = np.add(r['terms']['target'],r['terms']['exterior'])
            scores = np.array(old['arms']['base']['per_center']['joint_base'])[:,1]
            np.testing.assert_allclose(terms.sum(1),scores,atol=1.e-7,rtol=1.e-7)
            if not j:
                np.testing.assert_allclose(terms[:,1],0.)
            dist = np.linalg.norm(grid[ids]-src['position'],axis=1)
            pairs.setdefault((g,p,s),{})[j] = ids,ranks(terms,dist,plan['radius'])
    print('# What remains after subtracting known error terms?\n')
    print('D-326 · [Archive](../../results/p6/s3_arc_preference_v1.json). Previously selected disks. '
          'Labels name the error terms retained. Keep the simulated change and template cost throughout. '
          'Each exposure keeps its fitted operator. In the neither control only template cost remains. '
          'This is a simulation diagnostic, unavailable to the detector.\n')
    print('Errors kept | Nearest on injected | Within radius on injected | Within radius on control | Same winner')
    print('---|---:|---:|---:|---:')
    for mode in MODES:
        counts = []
        for pair in pairs.values():
            (ids,c),(other,i) = pair[0],pair[1]
            if ids!=other:
                raise ValueError('changed bank')
            counts.append((i[mode][1],i[mode][2],c[mode][2],i[mode][0]==c[mode][0]))
        print(mode+' | '+' | '.join(f'{n}/{len(pairs)}' for n in np.sum(counts,axis=0)))
    print('\nGalaxy | Site | Stream | Errors kept | Control winner | Injected winner | Control peak | Injected peak | Injected peak minus nearest')
    print('---|---:|---|---|---:|---:|---:|---:|---:')
    for (g,p,s),pair in pairs.items():
        for mode in MODES:
            (ids,c),(_,i) = pair[0],pair[1]
            a,b = c[mode],i[mode]
            print(f"{g} | {p} | {'AB'[s]} | {mode} | {ids[a[0]]} | {ids[b[0]]} | "
                  f"{a[3]:+.5f} | {b[3]:+.5f} | {b[4]:+.5f}")
    print('\nThe matched injection supplies the control reference coordinate. No alarm threshold or blind search.')


if __name__=='__main__':
    main()
