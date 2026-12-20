"""D-320. Check both archived endpoints before reporting geometric overlap."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_overlap as A
D,O = A.D,A.O


def rows():
    plan,jobs,seed,parents = A.inputs()
    doc = D.read_results(A.PATH)
    expected = {(r['galaxy'],u['site'],r['scene'],r['stream']):(u,v) for r,j in parents
                for u,v in zip(r['records'],j['records'],strict=True)}
    entries = list(A.L.R.records(plan,jobs,doc,A.__file__,seed))
    for key,group,z,old in entries:
        A.check(z['arms'],*expected.pop(key))
        for arm,values in z['arms'].items():
            if key[2]==0 and any(np.any(np.array(values[k])[2]) for k in ('target','exterior')):
                raise ValueError('nonzero simulated signal on control')
    if expected:
        raise ValueError('missing disks')
    return plan,jobs,seed,entries


def fmt(values):
    return ' | '.join('N/A' if x is None else f'{x:+.5f}' for x in values)


def main():
    plan,_,_,entries = rows()
    cfg = plan['meta']['meta']['base']
    mass = cfg['config']['scan']['mass']
    print('# Which parts of the halo and lens correction look alike?\n')
    print(f'D-320 · [Archive](../../results/p6/{A.PATH.name}) · [Design](../research/P6_arc_overlap.md). '
          f'Replayed {len(entries)} disks with both light priors. Template order {mass:g}, '
          f'{mass*cfg["fraction"]:g} solar masses. Display the smaller template. '
          'Use each prior’s original whitening. All positions are from earlier development searches.\n')
    print('## Target and exterior\n')
    print('Compare the simulated change on nearby injections and smooth error on recurring controls. '
          'G is the extra lens mode, T the template and X the indicated input. Norms and signed cosines '
          'use the target after partner conditioning. E marks exterior cosines after fitting the other modes.\n')
    print('Galaxy | Site | X | Stream | Prior | ‖G‖ | ‖T‖ | ‖X‖ | G,T | G,X | T,X | E G,T | E G,X | E T,X')
    print('---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    details = []
    for (g,site,j,s),group,z,_ in entries:
        if (group,j) not in [('repeat',0),('near',1)]:
            continue
        i = 2 if j else 1
        for arm,v in z['arms'].items():
            e,t = [np.array(v[k]) for k in ('exterior','target')]
            prefix = f"{g} | {site} | {'signal' if j else 'smooth'} | {'AB'[s]} | {arm} | "
            cos = [O.cosine(m,k,h) for m in (t,e) for k,h in ((6,5),(6,i),(5,i))]
            print(prefix+fmt([*np.sqrt(np.diag(t)[[6,5,i]]),*cos]))
            scale = 1./(1.+e[-1,-1])
            mid,end,_ = O.transform(e,t,scale)
            parallel = t[i,6]*t[5,6]/t[6,6] if t[6,6]>0 else 0.
            perp = t[i,5]-parallel
            updated_parallel = (t[i,6]-scale*e[6,i]*t[6,6])*(t[5,6]-scale*e[6,5]*t[6,6])
            if t[6,6]>0:
                updated_parallel /= t[6,6]*(1.+scale*t[6,6])
            np.testing.assert_allclose(perp+updated_parallel,end[i,5],atol=1.e-7)
            details.append(prefix+fmt([perp,parallel,t[i,5],mid[i,5],end[i,5],mid[i,5]-t[i,5],
                                       end[i,5]-mid[i,5],np.sqrt(end[i,i]),np.sqrt(end[5,5]),O.cosine(end,5,i)]))
    print('\n## Signed contribution to the smaller template\n')
    print('Split the original inner product along and across G. The perpendicular part is invariant. '
          'Apply exterior transfer first and covariance weighting second. The last columns use the updated metric.\n')
    print('Galaxy | Site | X | Stream | Prior | Perpendicular | Parallel | Original | Transfer only | Final | Δ transfer | Δ weighting | Final ‖X‖ | Final ‖T‖ | Final T,X')
    print('---|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    print(*details,sep='\n')
    print('\nFixed-operator components. No paired score or new localization result. Zero-norm cosines are undefined.')


if __name__=='__main__':
    main()
