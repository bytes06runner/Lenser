"""D-434. Report correspondence and conditional error diagnostics."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_correspondence as J

R,D,C = J.R,J.D,J.C
line,table = R.line,R.table
PRODUCER = 'e6f48bf2c142a2d6bbd7d7fd6160c839d0b4b927'
PIN = 'f024bb3d79af6564f9467d147f545acb385debc3'


def read():
    cfg,old = R.read()
    rows = {}
    for batch in range(2*R.yaml.safe_load(J.X.CONFIG.read_text())['shards']):
        path = J.path(batch)
        if D.file_sha256(path)!=D.B.D.committed_sha(PIN,str(path.relative_to(ROOT))):
            raise ValueError('changed archive')
        doc = D.read_results(path)
        parent = D.read_results(R.J.path(batch))
        seed = parent['provenance']['seed']
        expected = dict(D.B.D.archive(parent,R.J.__file__,seed),
                        parent433=D.file_sha256(R.J.path(batch)),maps434=list(C.MAPS))
        if (not doc['results']['complete'] or doc['provenance']['git_commit']!=PRODUCER
                or D.B.D.archive(doc,J.__file__,seed)!=expected):
            raise ValueError('bad provenance')
        for row,p in zip(doc['results']['rows'],parent['results']['rows'],strict=True):
            z, = row['records']
            v, = p['records']
            key = row['galaxy'],z['site']
            scene = row['scene']
            if (key!=(p['galaxy'],v['site']) or scene!=p['scene'] or z['masks']!=v['masks']
                    or scene in rows.setdefault(key,{})):
                raise ValueError('changed scene')
            for a,b in zip(z['draws'],v['draws'],strict=True):
                if any(a[k]!=b[k] for k in ('identity','fit')):
                    raise ValueError('changed fit')
                for j,(x,y) in enumerate(zip(a['folds'],b['folds'],strict=True)):
                    if x['size']!=y['size'] or x['maps']['Fit']['covered']!=y['covered']:
                        raise ValueError('changed support')
                    check(x,a['folds'][1-j]['size'])
                    for m,risk in y['risk'].items():
                        r = x['errors'][m]
                        J.J.U.S.close([r['mse'],r['nll']],risk)
            rows[key][scene] = z
    if rows.keys()!=old.keys() or any(set(p)!={0,1} for p in rows.values()):
        raise ValueError('incomplete')
    return cfg,rows


def check(x,donor_size):
    a,b = [np.array(x[k]) for k in ('extended','smooth')]
    if not np.isfinite(x['distance_sum']) or x['distance_sum']<0:
        raise ValueError('invalid displacement')
    for name in C.MAPS:
        stats = x['maps'][name]
        if (not 0<=stats['unique']<=stats['covered']<=x['size']
                or not 0<=stats['mixed']<=x['size'] or not 0<=stats['lost']<=1
                or (name!='Fit' and stats['lost']>1.e-10)):
            raise ValueError('bad support')
    for ix,m in ((a,'Extended'),(b,'Smooth')):
        if ((ix < -1).any() or (ix>=donor_size).any()
                or x['maps'][m]['unique']!=(ix>=0).sum()):
            raise ValueError('invalid donor')
    both = (a>=0)&(b>=0)
    if (a.shape!=b.shape or len(a)!=x['size'] or both.sum()!=x['both']
            or ((a==b)&both).sum()!=x['same']
            or (a>=0).sum()!=x['both']+x['fit_only']
            or (b>=0).sum()!=x['both']+x['smooth_only']):
        raise ValueError('bad partner counts')
    for v in x['errors'].values():
        J.J.U.S.close([sum(v['mse_parts']),sum(v['Q_parts']),
                       .5*(v['L']+v['Q']+np.log(2*np.pi))],[v['mse'],v['Q'],v['nll']])


def folds(pair):
    return [v for i in (0,1) for d in pair[i]['draws'] for v in d['folds']]


def coverage(pair,cfg,name):
    proxy = {i:dict(draws=[dict(folds=[dict(size=x['size'],covered=x['maps'][name]['covered'])
                     for x in d['folds']]) for d in pair[i]['draws']]) for i in (0,1)}
    return R.coverage(proxy,cfg)


def values(x):
    def metrics(v):
        return [v['mse'],v['nll'],v['L'],v['Q'],*v['Q_parts'],*v['mse_parts']]
    geom = [x['maps'][name]['covered']/x['size'] for name in C.MAPS]
    geom += [x['maps']['Fit']['lost'],*[x['maps'][name]['mixed']/x['size']
            for name in ('Extended','Smooth')]]
    return np.array(geom),np.array([metrics(x['errors'][name]) for name in R.MODES])


def ratio(x,y):
    return x/y if y else 'N/A'


def partners(views):
    n,b,s,l,r,d = (sum(x[k] for x in views)
                   for k in ('size','both','same','fit_only','smooth_only','distance_sum'))
    return n,b,s,l,r,ratio(s,b),ratio(d,b-s)


def summary(rows):
    by_scene = {}
    for (g,s),p in rows.items():
        for i in (0,1):
            geo,score = zip(*(values(x) for d in p[i]['draws'] for x in d['folds']),strict=True)
            by_scene[g,s,i] = np.mean(geo,axis=0),np.mean(score,axis=0)
    for i,label in enumerate(('Control','Injection','Both')):
        ids = (i,) if i<2 else (0,1)
        ag = []
        for index in (0,1):
            disks = {k:np.mean([by_scene[(*k,j)][index] for j in ids],axis=0) for k in rows}
            gals,means = R.aggregate(disks)
            ag.append(means)
        for g in gals:
            yield str(g),label,*(x[gals.index(g)] for x in ag)
        for omit in [None,*gals]:
            use = [g!=omit for g in gals]
            yield ('All' if omit is None else f'Without {omit}'),label,*(x[use].mean(axis=0) for x in ag)


def report():
    cfg,rows = read()
    print('# D-434 · Are these the same regions of the galaxy?\n')
    print('[Protocol](../research/P6_arc_correspondence.md) · '
          '[Audit](../audits/P6_arc_correspondence_review.md)\n')
    print('Fixed development simulations. Fit is the original grid. Extended adds source '
          'grid support. Smooth uses the simulator’s no-halo deflection with the same '
          'extended grid. Only the original fitted model supplies predictions. Repeated evaluations are dependent. These sources are retired from method selection. Correspondence does not measure detection.\n')
    table('Paired coverage','Qualifying draws require both scenes and both directions. '
          'The pass rule is unchanged from D-433.',
          'Galaxy','Disk',*[f'{m} draws' for m in C.MAPS],*[f'{m} pass' for m in C.MAPS])
    tally = []
    for key,p in sorted(rows.items()):
        counts = [coverage(p,cfg,m) for m in C.MAPS]
        tally.append(counts)
        line(*key,*(f'{a}/{b}' for a,b,_,_ in counts),*(ok for *_,ok in counts))
    totals = list(zip(*tally,strict=True))
    line('All','All',*(f'{sum(c[0] for c in col)}/{sum(c[1] for c in col)}' for col in totals),
         *(f'{sum(c[3] for c in col)}/{len(col)}' for col in totals))
    table('Best donor agreement','Pooled validation pixel evaluations with repetitions. '
          'Require unique supported donors. Agreement divides exact matches by cases with '
          'both assignments. Mean displacement in detector pixels is conditional on a change.',
          'Galaxy','Disk','Evaluations','Both','Same','Extended only','Smooth only',
          'Agreement','Shift if different')
    for key,p in sorted(rows.items()):
        line(*key,*partners(folds(p)))
    all_views = [x for p in rows.values() for x in folds(p)]
    line('All','All',*partners(all_views))
    sums = list(summary(rows))
    labels = ['Fit','Extended','Smooth','Lost mass','Mixed fitted','Mixed smooth']
    errors = ['MSE','NLL','Log det','Q','Q clean','Q noise','Q cross','MSE clean','MSE noise','MSE cross']
    table('Source overlap','Mean supported fraction, lost grid mass and fraction with '
          'mixed parity. Equal directions, draws, scenes within disk, disks within galaxy '
          'and galaxies. Omission removes the named galaxy.','Group','Scene',*labels)
    for group,scene,geom,_ in sums:
        line(group,scene,*geom)
    table('Prediction error','Same hierarchy. All quantities per validation pixel. '
          'MSE in counts squared. NLL in nats. Q is whitened residual energy. '
          'Clean includes errors propagated from the donor. Noise is realized validation '
          'noise. Add the signed cross term to recover each total.',
          'Group','Scene','Method',*errors)
    for group,scene,_,scores in sums:
        for name,score in zip(R.MODES,scores,strict=True):
            line(group,scene,name,*score)
    table('Disk diagnostics','Equal weight for both scenes and directions. MSE, NLL and Q for each '
          'method follow the geometry columns. Donor indices in the archives are view-relative.',
          'Galaxy','Disk',*labels,*[m+' '+k for m in R.MODES for k in ('MSE','NLL','Q')])
    for key,p in sorted(rows.items()):
        geom,score = zip(*(values(x) for x in folds(p)),strict=True)
        line(*key,*np.mean(geom,axis=0),*np.mean(score,axis=0)[:,[0,1,3]].ravel())
    table('Exposure diagnostics','Each row averages reciprocal directions. Draws follow '
          'the D-407 ordering within the scene. Pixel lists and directional decompositions '
          'are in the pinned archives.', 'Galaxy','Disk','Scene','Draw',*C.MAPS,
          *[m+' '+k for m in R.MODES for k in ('MSE','NLL','Q')])
    for key,p in sorted(rows.items()):
        for i,scene in enumerate(('Control','Injection')):
            for j,d in enumerate(p[i]['draws']):
                geom,score = zip(*(values(x) for x in d['folds']),strict=True)
                line(*key,scene,j,*np.mean(geom,axis=0)[:3],*np.mean(score,axis=0)[:,[0,1,3]].ravel())


if __name__=='__main__':
    report()
