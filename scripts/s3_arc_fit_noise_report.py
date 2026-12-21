"""D-366. Recheck archived controls, with an optional full two-mask refit."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_fit_noise as M

D,E,F = M.D,M.E,M.F
METRICS = ('pixel', 'bank A', 'bank B')


def verify_fit(item):
    (task,site,records), ref, old = item
    if task[2] != 0:
        raise ValueError('expected control')
    image, _, _ = D.scene(task)
    cfg = D.B.settings
    keep, _, _ = E.R.T.S.layout(D.B.S.model,D.B.grid[site],cfg['widths'],cfg['axes'])
    # Call through the independent inner reconstruction mask for both fills.
    states = [E.exterior(np.where(keep.reshape(image.shape),image,fill),site,records)
              for fill in (0., np.nan)]
    for a,b in zip(*states,strict=True):
        if hasattr(a, 'tocsr'):
            if (a!=b).nnz:
                raise ValueError('changed sparse state')
        elif not np.isfinite(a).all() or not np.array_equal(a,b):
            raise ValueError('changed exterior state')
    return task[4]


def measures(z, pair):
    cells = np.array(z['cells'])
    bias = np.array(z['bias'])
    if cells.shape != (4,z['pixels']) or bias.shape != (2,z['pixels']):
        raise ValueError('wrong pixel dimension')
    coef = F.effects(cells)
    F.close(coef,z['effects'])
    F.close(z['mean_shift'],np.mean((coef[0]-bias.mean(0))**2))
    repeated = np.repeat(bias,2,axis=0)
    noise = cells-repeated
    F.close(z['energy'],np.stack([np.mean(t,axis=1) for t in
                                 (repeated**2,noise**2,2*repeated*noise,cells**2)],axis=1))
    risk = np.array(z['risks'])
    if risk.shape!=(3,3) or not np.isfinite(risk).all() or (risk<0).any():
        raise ValueError('bad risk')
    F.close(risk[:,0],np.mean(np.vstack([bias,bias[0]-bias[1]])**2,axis=1))
    F.close(risk[:,2],risk[:,0]+risk[:,1])
    metrics = [np.mean(coef**2,axis=1)]
    for j,(bank,state,item) in enumerate(zip(z['banks'],z['states'],pair,strict=True)):
        (task,site,records), ref, old = item
        if (state['stream']!=j or state['digest']!=task[4] or state['fit']!=records[2]['digest']
                or z['site']!=site or old['dimension']!=z['pixels']
                or z['grid']!=M.digest(np.asarray(records[-1]['grid']))):
            raise ValueError('changed controls')
        F.close(state['native'],[old[k][0] for k in ('observed','noiseless')])
        scores = np.array(ref['maps']['wide_cubic']['scores'])
        q = np.array(bank['cells'])
        if q.shape!=(4,len(scores)-1):
            raise ValueError('incomplete offset bank')
        projected = F.effects(q)
        F.close(projected,bank['effects'])
        energy = np.array(ref['maps']['wide_cubic']['energy'])
        F.close(bank['cost'],.5*(energy[0]-energy[1:]))
        F.close(q[3*j]+bank['noise']+bank['cost'],scores[1:]-scores[0])
        metrics.append(np.sqrt(np.mean(projected**2,axis=1)))
    return np.array(metrics)


def read(verify=False):
    plan, jobs, seed = M.inputs()
    doc = D.read_results(M.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,M.__file__,seed)!=plan:
        raise ValueError('invalid fit-noise archive')
    sites = {}
    for pair,row in zip(jobs,doc['results']['rows'],strict=True):
        z, = row['records']
        key = row['galaxy'],z['site']
        if key in sites or key[0]!=pair[0][0][0][1]['galaxy']:
            raise ValueError('duplicate or wrong site')
        sites[key] = measures(z,pair),z
    if verify:
        with ProcessPoolExecutor(3, initializer=E.R.T.R.P.M.setup,initargs=(plan,)) as pool:
            items = [item for pair in jobs for item in pair]
            for item,digest in zip(items,pool.map(verify_fit,items),strict=True):
                if digest!=item[0][0][4]:
                    raise ValueError('missing check')
        print(f'Verified full state under both fills on {len(items)} control fits',file=sys.stderr)
    return sites


def aggregate(sites):
    groups = {}
    for (g,site),(values,_) in sites.items():
        if values.shape!=(len(METRICS),len(F.LABELS)):
            raise ValueError('incomplete metric table')
        groups.setdefault(g,[]).append(values)
    return {g:np.mean(v,axis=0) for g,v in groups.items()}


def line(*values):
    print(*(f'{x:.7g}' if isinstance(x,(float,np.floating)) else x for x in values),sep=' | ')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify-masks',action='store_true')
    sites = read(parser.parse_args().verify_masks)
    galaxies = aggregate(sites)
    print('# D-366 · What changes a control prediction?\n')
    print('[Archive](../../results/p6/'+M.PATH.name+') · [Design](../research/P6_D366_plan.md)\n')
    print(f'Route **{F.route(galaxies)}** across {len(galaxies)} galaxies and {len(sites)} reused '
          'development disks. No halos, blind searches or detection rates. The mean includes realized noise.\n')
    print('Pixel entries are squared effects per held pixel. Each bank gives RMS over all noncentral '
          'trial contrasts with the indicated reference fit. Compare columns within rows. '
          'Galaxy rows average sites equally.\n')
    for heading,rows in [('Galaxy means',[(g,"all",v) for g,v in galaxies.items()]),
                         ('Sites',[(g,d,v) for (g,d),(v,z) in sites.items()])]:
        print('## '+heading+'\n')
        print('Galaxy | Disk | Metric | Mean | Fit | Counts | Interaction | Leader')
        print('---|---|---|---:|---:|---:|---:|---')
        for g,d,values in rows:
            for name,v in zip(METRICS,values,strict=True):
                line(g,d,name,*v,F.leader(v))
        print()
    print('## Conditional risks per held pixel\n')
    print('A and B use independent fresh input and a noiseless target. J is disagreement for the same '
          'fresh input. Shift measures squared distance of the table mean from the average mean-input '
          'residual. Bank cost and held-noise RMS are separate from the effects.\n')
    print('Galaxy | Disk | State | Mean input | Variance | Total | Shift | Cost RMS | Held noise RMS')
    print('---|---:|---|---:|---:|---:|---:|---:|---:')
    for (g,d),(_,z) in sites.items():
        for j,risk in enumerate(z['risks']):
            extra = [np.sqrt(np.mean(np.square(z['banks'][j][k]))) for k in ('cost','noise')] if j<2 else ['—','—']
            line(g,d,'ABJ'[j],*risk,z['mean_shift'] if j==2 else '—',*extra)
    print('\n## Realized squared errors per held pixel\n')
    print('First letter identifies the fit. Second identifies the exterior counts. '
          'The signed cross term can cancel large contributions.\n')
    print('Galaxy | Disk | Cell | Mean input | Noise | Cross term | Total')
    print('---|---:|---|---:|---:|---:|---:')
    for (g,d),(_,z) in sites.items():
        for name,values in zip(('AA','AB','BA','BB'),z['energy'],strict=True):
            line(g,d,name,*values)


if __name__=='__main__':
    main()
