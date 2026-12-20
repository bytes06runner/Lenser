"""Report the fixed D-337 site comparisons and diagnostic template alignment."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_joint_pixels as J
from scripts.s3_arc_sector_error_report import fmt
D = J.D


def read():
    plan,items,seed = J.inputs()
    doc = D.read_results(J.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,J.__file__,seed)!=plan:
        raise ValueError('changed study')
    meta = plan['meta']['meta']
    pairs = {}
    for ((((task,_),_),trace),prev),row in zip(items,doc['results']['rows'],strict=True):
        if any(row[k]!=prev[k] or row[k]!=trace[k] for k in ('galaxy','scene','stream','digest')):
            raise ValueError('unpaired')
        for p,r,b in zip(task[-1],row['records'],prev['records'],strict=True):
            if p!=r['site'] or p!=b['site'] or set(r['arms'])!=set(J.ARMS):
                raise ValueError('site')
            for k,z in r['arms'].items():
                q = r['diagnostics'][k]
                if z['count']!=b['arms'][k]['n']:
                    raise ValueError('changed count')
                np.testing.assert_allclose(np.subtract(z['scores'],z['increment']),b['arms']['none']['scores'],
                                           rtol=1.e-7,atol=1.e-7)
                np.testing.assert_allclose(np.sum(q['terms'],axis=0)-np.asarray(z['energy'])/2,
                                           z['scores'],rtol=1.e-7,atol=1.e-7)
                gram = np.array(q['gram'])
                if not np.isfinite(gram).all() or np.linalg.eigvalsh(gram).min() < -1.e-7:
                    raise ValueError('invalid Gram')
                np.testing.assert_allclose(gram[1,1],z['energy'][-1])
                if not row['scene'] and gram[0,0]!=0:
                    raise ValueError('nonzero control')
            d = np.linalg.norm(np.array(meta['grid'][p])-task[1]['position'])
            pair = pairs.setdefault((row['galaxy'],row['stream'],p,d),{})
            if row['scene'] in pair:
                raise ValueError('duplicate')
            pair[row['scene']] = r
    return pairs,meta['base']['config']['localization']


def cosine(gram,i):
    a = np.asarray(gram)
    d = np.sqrt(a[0,0]*a[i,i])
    return float(a[0,i]/d) if d>0 else None


def triple(pair,k):
    c,i = [pair[j]['arms'][k]['scores'][-1] for j in (0,1)]
    return np.array([c,i,i-c])


def main():
    pairs,tol = read()
    summary,details,terms,align = [],[],[],[]
    for (g,s,p,d),pair in pairs.items():
        label = f"{g} | {'AB'[s]} | {p} | {d:.5f}"
        peaks = {k:max(pair[0]['arms'][k]['scores']) for k in J.ARMS}
        trial = triple(pair,'high')
        summary.append(peaks['high']<=peaks['none'])
        for k in J.ARMS:
            z = pair[1]['arms'][k]
            details.append(label+f' | {k} | '+fmt([*triple(pair,k),peaks[k],z['increment'][-1]]))
        if d<=tol:
            align.append([*(trial[1:]>triple(pair,'none')[1:]),*(trial[1:]>triple(pair,'low')[1:])])
            for k in ('none','high'):
                z = pair[1]['arms'][k]
                q = pair[1]['diagnostics'][k]
                c = [cosine(q['gram'],j) for j in (1,2)]
                terms.append(label+f' | {k} | '+fmt([*np.array(q['terms'])[:,-1],-z['energy'][-1]/2,
                                                      z['scores'][-1]])+' | '+
                             ' | '.join('N/A' if x is None else f'{x:.7f}' for x in c))
    if not align:
        raise ValueError('no near exposures')
    print('# Does the second view add evidence for a small halo?\n')
    print(f'D-337 · [Archive](../../results/p6/{J.PATH.name}) · [Method](../research/P6_arc_trace.md). '
          f'Fixed-disk screen **{"pass" if np.all(align) and all(summary) else "fail"}**. '
          f'Near uses {tol:g} arcsec. Positions and exposures were already examined.\n')
    for label,n in zip(['Injected above context','Paired change above context',
                        'Injected above matched low','Paired change above matched low'],np.sum(align,axis=0)):
        print(f'- {label} on {n}/{len(align)} nearby small-template comparisons.')
    print(f'- Peak control score no higher than context on {sum(summary)}/{len(summary)} sampled disks.')
    print('\n## Known injection diagnostics only\n')
    print('The score is the sum of the mismatch, signal, noise and negative template cost terms. '
          'Cosines compare the propagated true simulated change with the trial and with the '
          'trial moved to the supplied center, holding the same disk, fit and pixels.\n')
    print('Galaxy | Stream | Site | Distance | Arm | Mismatch | Signal | Noise | Cost | Score | Trial cosine | Centered cosine')
    print('---|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:')
    print(*terms,sep='\n')
    print('\n## Per-site likelihood ratios on the log scale\n')
    print('Δ is injected minus control. Peak takes the larger control score across masses. '
          'Added is the conditional donor contribution on the injected image. '
          'Each score compares hypotheses on identical pixels within that arm.\n')
    print('Galaxy | Stream | Site | Distance | Arm | Control | Injected | Δ | Peak | Added')
    print('---|---|---|---:|---|---:|---:|---:|---:|---:')
    print(*details,sep='\n')


if __name__=='__main__':
    main()
