"""D-362. Separate constant disk increments from the conditional spatial margin."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_eligible_report as P


def increment(z,key):
    a,b = (z['maps'][k] for k in (key,'wide_'+key))
    score = np.subtract(b['scores'],a['scores'])
    power = z['wide']-z['power']
    energy = np.subtract(b['energy'],a['energy'])
    terms = np.vstack([np.subtract(b['terms'],a['terms']),-.5*energy])
    if (power < -1e-8 or np.any(energy < -1e-8) or
            np.any(terms[1]**2 > energy*power+1e-7*(1+abs(energy*power)))):
        raise ValueError('inconsistent conditional power')
    np.testing.assert_allclose(terms.sum(0),score,atol=1e-7,rtol=1e-7)
    return score,terms


def compare(pair,key,tol):
    (c,g,xy),(z,h,pos) = pair[0],pair[1]
    np.testing.assert_array_equal(g,h)
    np.testing.assert_array_equal(xy,pos)
    dist = np.linalg.norm(g-xy,axis=1)
    delta,_ = increment(c,key)
    wide = 'wide_'+key
    change = max(c['maps'][wide]['scores'])-max(c['maps'][key]['scores'])
    control = [change,delta.mean(),change-delta.mean()]
    score,terms = increment(z,key)
    if dist[0]>tol:
        return control,None
    if (dist==dist.min()).sum()!=1:
        raise ValueError('ambiguous nearest')
    j = dist.argmin()
    w = np.argmax(z['maps'][wide]['scores'])
    gap = terms[:,j]-terms[:,w]
    np.testing.assert_allclose(gap.sum(),score[j]-score[w],atol=1e-7)
    ref = z['maps'][key]['scores']
    base = ref[j]-ref[w]
    new = z['maps'][wide]['scores']
    np.testing.assert_allclose(base+gap.sum(),new[j]-new[w],atol=1e-7)
    ideal = terms[1]+terms[3]
    wins = ideal[j]>np.delete(ideal,j).max()
    mean = terms[1].mean()
    return control,[terms[1,j],mean,terms[1,j]-mean,base,*gap,gap.sum(),wins]


def count(q):
    return f'{int(q.sum())}/{len(q)}'


def main():
    pairs,tol = P.read()
    print('# Does the extra region distinguish positions?\n')
    print('D-362 · [D-361 archive](../../results/p6/s3_arc_eligible_v1.json) · '
          '[Method](../research/P6_arc_response.md)\n')
    print('All changes compare enlarged and target-only maps with the same basis. '
          'The mean is over positions in one disk. Centering subtracts that constant. '
          'It cannot move a peak. No detection threshold is applied.\n')
    print('Basis | Higher control maximum | Higher after centering | Positive nearest signal increment | '
          'Above disk mean | Increment helps nearest versus wide winner | Nearest wins on incremental signal and cost')
    print('---|---:|---:|---:|---:|---:|---:')
    details = []
    for key in ('original','cubic'):
        ctr,obs = [],[]
        for (galaxy,stream,site),pair in pairs.items():
            c,x = compare(pair,key,tol)
            ctr.append(c)
            if x is not None:
                obs.append(x)
                details.append((galaxy,'AB'[stream],site,key,*x[:-1]))
        ctr,obs = np.array(ctr),np.array(obs)
        flags = (ctr[:,0]>0,ctr[:,2]>0,obs[:,0]>0,obs[:,2]>0,obs[:,8]>0,obs[:,9])
        print(key,*map(count,flags),sep=' | ')
    print('\n## Nearby injections\n')
    print('First three scores split the incremental signal at the nearest trial. '
          'The remaining columns compare nearest minus the observed enlarged winner. '
          'Add the target gap and the total increment to obtain the enlarged gap. '
          'The selected winner is biased toward positive fluctuations.\n')
    print('Galaxy | Stream | Site | Basis | Nearest signal | Mean signal | Deviation | Target gap | Smooth | Signal | Noise | Cost | Total increment')
    print('---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for g,s,p,k,*v in details:
        print(g,s,p,k,*(f'{x:.6g}' for x in v),sep=' | ')


if __name__=='__main__':
    main()
