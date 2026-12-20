"""D-336. Recount control errors and small-template changes at fixed disks."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_protected as M
from scripts.s3_arc_sector_error_report import fmt
D = M.D


def read():
    plan,items,seed = M.inputs()
    doc = D.read_results(M.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,M.__file__,seed)!=plan:
        raise ValueError('changed producer')
    groups = {}
    meta = plan['meta']['meta']
    grid = np.asarray(meta['grid'])
    config = meta['base']['config']
    for (((task,ref),_),trace),row in zip(items,doc['results']['rows'],strict=True):
        g,j,s = row['galaxy'],row['scene'],row['stream']
        if ((g,j,s,row['digest'])!=(task[1]['galaxy'],*task[2:5]) or
                any(row[k]!=trace[k] for k in ('galaxy','scene','stream','digest'))):
            raise ValueError('exposure')
        for p,r,base,z in zip(task[-1],row['records'],ref['records'],trace['records'],strict=True):
            if p!=r['site'] or p!=z['site'] or r['held']!=base['masks'][1]:
                raise ValueError('target')
            distance = np.linalg.norm(grid[p]-task[1]['position'])
            pair = groups.setdefault((g,s),{}).setdefault((p,distance),{})
            if j in pair or set(r['arms'])!=set(M.ARMS):
                raise ValueError('incomplete or duplicate')
            if len(r['direct'])!=len(r['held']):
                raise ValueError('reference')
            for arm,t in r['arms'].items():
                scope = 'original' if arm=='opposite' else 'all'
                n = 0 if arm in ('none','self') else z['disk'][scope]['n']
                gram = np.array(t['gram'])
                if (t['n']!=n or len(t['residual'])!=len(r['held']) or
                    not np.allclose(gram,gram.T) or np.linalg.eigvalsh(gram).min() < -1.e-7 or
                    not np.isfinite([*t['scores'],*t['energy'],*t['mse'],t['loss'],*t['residual']]).all()):
                    raise ValueError('invalid arm')
                if not j and (gram.any() or any(r['direct'])):
                    raise ValueError('nonzero control')
            pair[j] = r
    return groups,config['localization'],config['scan']['mass']*meta['base']['fraction']


def stats(sites,key):
    items = []
    for pair in sites.values():
        c,i = pair[0],pair[1]
        if c['held']!=i['held']:
            raise ValueError('unpaired')
        a,b = c['arms'][key],i['arms'][key]
        t = np.asarray(i['direct'])
        items.append([*a['mse'],a['loss'],*np.asarray(b['gram']).ravel(),t@t,
                      t@(np.asarray(b['residual'])-a['residual'])])
    v = np.mean(items,axis=0)
    if min(v[3],v[7])<=0:
        raise ValueError('undefined projection')
    return np.r_[v[:3],v[4]/v[3],v[6]/v[3],v[8]/v[7]]


def main():
    groups,tol,mass = read()
    print('# Can a matched donor protect a smaller halo pattern?\n')
    print(f'D-336 · [Archive](../../results/p6/{M.PATH.name}) · [Method](../research/P6_arc_trace.md). '
          f'Small trial mass {mass:g} solar masses. Near means within {tol:g} arcsec. '
          'Selected disks only. No blind detection rates.\n')
    print('Control mean squared errors use the common context covariance. Loss uses each method’s propagated '
          'covariance, per pixel. The last columns use the simulated change on the injected fit. '
          'Frozen projection and energy use common whitening. Paired projection uses raw counts after refitting. '
          'Reference is the change left after exterior propagation. Ratios can exceed unity.\n')
    print('Galaxy | Stream | Method | Observed | Conditional | Loss | Frozen | Energy ratio | Paired')
    print('---|---|---|---:|---:|---:|---:|---:|---:')
    tests,disks,near = [],[],[]
    details = []
    for (g,s),sites in groups.items():
        label = f"{g} | {'AB'[s]}"
        q = {k:stats(sites,k) for k in M.ARMS}
        for k,v in q.items():
            print(label+' | '+k+' | '+fmt(v))
        tests.append([*(q['safe_high'][:2]<np.minimum(q['none'],q['self'])[:2]),
                      q['safe_high'][2]<q['safe_low'][2]])
        for (p,d),pair in sites.items():
            c,i = [pair[j]['arms'] for j in (0,1)]
            ref,cand = [max(c[k]['scores']) for k in ('none','safe_high')]
            disks.append(cand<=ref)
            def fields(k):
                u,v = c[k]['scores'][-1],i[k]['scores'][-1]
                return np.array([u,v,v-u])
            if d<=tol:
                near.append((fields('safe_high')>fields('none'))[1:])
            for k in M.ARMS:
                details.append(f"{label} | {p} | {d:.5f} | {k} | {c[k]['n']} | {i[k]['n']} | "
                               +fmt([*fields(k),max(c[k]['scores']),c[k]['energy'][-1],i[k]['energy'][-1]]))
    if not near or not tests or not disks:
        raise ValueError('missing comparisons')
    passed = all(map(np.all,(tests,disks,near)))
    print(f'\n## Protected high screen — {"pass" if passed else "fail"}\n')
    for name,total in zip(['Observed below none and self','Conditional below none and self',
                           'Control loss below protected low'],np.sum(tests,axis=0)):
        print(f'- {name} in {total}/{len(tests)} groups.')
    print(f'- Control peak no higher than none on {sum(disks)}/{len(disks)} disk exposures.')
    for name,total in zip(['Higher injected small score','Larger paired small change'],np.sum(near,axis=0)):
        print(f'- {name} versus none on {total}/{len(near)} near exposures.')
    print('\n## Fixed-site scores\n')
    print('Δ = injection minus control. Peak takes the larger control score across masses. '
          'Template energies use the propagated covariance. Each observation is fitted separately.\n')
    print('Galaxy | Stream | Site | Distance | Method | Donors C | Donors I | Control | Injected | Δ | Peak | Energy C | Energy I')
    print('---|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:')
    print(*details,sep='\n')


if __name__=='__main__':
    main()
