"""Compare D-338 maps without ranking across different apertures."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_fine_disk as F
from scripts.s3_arc_sector_error_report import fmt
D = F.D


def read():
    plan,items,seed = F.inputs()
    doc = D.read_results(F.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,F.__file__,seed)!=plan:
        raise ValueError('wrong run')
    meta = plan['meta']['meta']
    tol = meta['base']['config']['localization']
    pairs = {}
    for (item,row) in zip(items,doc['results']['rows'],strict=True):
        ((((task,_),_),_),old),parent = item
        if any(row[k]!=parent[k] or old[k]!=row[k] for k in ('galaxy','scene','stream','digest')):
            raise ValueError('changed exposure')
        for site,p,z in zip(task[-1],parent['records'],row['records'],strict=True):
            if site!=z['site'] or site!=p['site']:
                raise ValueError('wrong site')
            grid = np.array(z['grid'])
            np.testing.assert_allclose(grid,F.offsets(z['step'],tol)+meta['grid'][site])
            pair = pairs.setdefault((row['galaxy'],row['stream'],site),{})
            if row['scene'] in pair:
                raise ValueError('duplicate')
            for k in F.ARMS:
                a = z['arms'][k]
                s = np.array(a['scores'])
                D.B.D.check(F.evidence(s),a)
                np.testing.assert_allclose(s[0],p['arms'][k]['scores'][-1],rtol=1.e-7,atol=1.e-7)
                q = z['diagnostics'][k]
                np.testing.assert_allclose(np.sum(q['terms'],axis=0)-.5*np.array(q['energy']),s,
                                           rtol=1.e-7,atol=1.e-7)
                if len(s)!=len(grid):
                    raise ValueError('incomplete grid')
            pair[row['scene']] = z,p,np.linalg.norm(grid-task[1]['position'],axis=1)
    return pairs,tol


def main():
    pairs,tol = read()
    checks,control,details,terms,peaks,guidance = [],[],[],[],[],[]
    for (g,s,site),pair in pairs.items():
        (c,parent,dist),(i,orig,d) = pair[0],pair[1]
        np.testing.assert_array_equal(c['grid'],i['grid'])
        np.testing.assert_array_equal(dist,d)
        label = f"{g} | {'AB'[s]} | {site}"
        def values(k,center=False):
            a,b = [v['arms'][k]['scores'][0] if center else v['arms'][k]['mixture'] for v in (c,i)]
            return np.array([a,b,b-a])
        refs = [values('high',True),values('none'),values('low')]
        trial = values('high')
        control.append([trial[0]<=refs[j][0] for j in (0,1)])
        original = parent['arms']['high']['scores']
        peaks.append(max(original[0],trial[0])<=max(original))
        win = i['arms']['high']['winner']
        nearest = int(d.argmin())
        details.append(label+' | '+fmt([*refs[0],*trial,d[0],d[win],d[nearest]]))
        if d[0]>tol:
            continue
        checks.append([*(trial[1:]>ref[1:] for ref in refs),[d[win]<d[0],d[win]<=tol]])
        q = i['diagnostics']['high']
        for name,j in [('center',0),('winner',win),('nearest',nearest)]:
            x = np.array(q['terms'])[:,j]
            energy = q['energy'][j]
            den = np.sqrt(energy*q['power'])
            cosine = f'{x[1]/den:.7f}' if den>0 else 'N/A'
            terms.append(label+f' | {name} | '+fmt([d[j],*x,-.5*energy,i['arms']['high']['scores'][j]])+' | '+cosine)
        high = np.asarray(orig['diagnostics']['high']['terms'])[:,-1]
        none = np.asarray(orig['diagnostics']['none']['terms'])[:,-1]
        guidance.append([high[1]>none[1],high[0]<none[0]])
    if not checks:
        raise ValueError('no comparisons')
    checks = np.asarray(checks)
    ok = checks[:,:3].all() and np.all(control)
    print('# Does finer sampling rescue the small halo?\n')
    print(f'D-338 · [Archive](../../results/p6/{F.PATH.name}) · [Method](../research/P6_arc_trace.md). '
          f'Fixed-site screen **{"pass" if ok else "fail"}**. Near uses {tol:g} arcsec. '
          'Center and mixture both use the expanded high donors unless indicated.\n')
    for k,(a,b) in zip(('center','context mixture','low mixture'),checks.sum(0)[:3]):
        print(f'- Against {k}, higher injected score in {a}/{len(checks)} and higher paired change in {b}/{len(checks)}.')
    for k,n in zip(('center','context mixture'),np.sum(control,axis=0)):
        print(f'- Small control score no higher than {k} in {n}/{len(control)}.')
    print(f'- Control peak including unchanged larger mass no higher in {sum(peaks)}/{len(peaks)}.')
    up,inside = checks.sum(0)[3]
    print(f'- Highest scoring local trial closer in {up}/{len(checks)}, within tolerance in {inside}/{len(checks)}.')
    a,b = np.sum(guidance,axis=0)
    print(f'- D-337 diagnostic at center, high vs context. Signal term rose in {a}/{len(checks)}, '
          f'smooth term fell in {b}/{len(checks)}.\n')
    print('## Nearby diagnostics on injections\n')
    print('Winner uses observed scores. Nearest uses the known position for diagnosis. '
          'Distances in arcsec. Score equals mismatch plus signal plus noise plus signed cost.\n')
    print('Galaxy | Stream | Disk | Point | Distance | Mismatch | Signal | Noise | Cost | Score | Cosine')
    print('---|---|---|---|---:|---:|---:|---:|---:|---:|---:')
    print(*terms,sep='\n')
    print('\n## All sampled sites\n')
    print('C and I are control and injected scores. Δ is I minus C. Distances refer to the injected image.\n')
    print('Galaxy | Stream | Disk | Center C | I | Δ | Mixture C | I | Δ | Center distance | Winner | Nearest')
    print('---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    print(*details,sep='\n')


if __name__=='__main__':
    main()
