"""D-382. Reconcile source-first exterior noise attribution on frozen views."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_noise_paths as N, s3_arc_information_path_report as T

M,D,P,W,TABLE = N.H.M,N.D,N.P,T.W,N.ARMS


def costs(mats,metric):
    q = [float(metric(mats[k][:-1,:-1])) for k in TABLE]
    a,b,i = N.X.split(dict(zip(N.X.ARMS,q,strict=True)))
    return [*q,a,b,i,float(metric(mats['independent']))]


def read():
    plan,jobs,seed = N.inputs()
    doc = D.read_results(N.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,N.__file__,seed)!=plan:
        raise ValueError('invalid paths record')
    lookup = {}
    for row,(_,ref) in zip(doc['results']['rows'],jobs,strict=True):
        z, = row['records']
        prior, = ref['records']
        if (any(row[k]!=ref[k] for k in ('galaxy','scene','stream','digest'))
                or z['site']!=prior['site'] or set(z['arms'])!=set(P.MATRICES)):
            raise ValueError('mismatched replay')
        for i,name in enumerate(P.MATRICES):
            key = row['galaxy'],z['site'],row['stream'],row['scene'],i
            if key in lookup:
                raise ValueError('duplicate key')
            lookup[key] = z['arms'][name],prior['arms'][name]
    plan,seed,pairs = M.inputs()
    old = D.read_results(M.PATH)
    if (not old['results']['complete'] or D.B.D.archive(old,M.__file__,seed)!=plan
            or D.file_sha256(M.PATH)!=D.B.D.committed_sha(T.PIN,str(M.PATH.relative_to(ROOT)))):
        raise ValueError('changed rivals')
    results = []
    for ((keys,_,d,j,near),prev),ref in zip(pairs,old['results']['rows'],strict=True):
        if any(prev[k]!=ref[k] for k in ('label','bank','near','target','injected')):
            raise ValueError('wrong ref')
        arm,parent = lookup.pop(tuple(keys))
        mats = {k:M.R.unpack(v,len(d)+2-int(k=='independent')) for k,v in arm.items()}
        N.check(mats)
        for k,name in [('local','response'),('joint','residual')]:
            np.testing.assert_allclose(arm[k],parent[name],rtol=1e-7,atol=1e-8)
        summary = {k:T.summary(mats[k],d,ref['target'],plan['tolerance']) for k in TABLE}
        out = dict(label=ref['label'],bank=ref['bank'],near=near,j=ref['target'],stats=summary)
        if ref['injected']:
            k = ref['rivals'][0]['k']
            out['k'] = k
            out['pair'] = costs(mats,lambda a:a[j,j]+a[k,k]-2*a[j,k])
            out['signal'] = costs(mats,lambda a:a[-1,-1])
        results.append(out)
    if lookup:
        raise ValueError('missing rows')
    shared = {}
    for r in results:
        if r['j'] is not None:
            shared.setdefault(r['label'],{})[r['bank']] = r['signal']
    for values in shared.values():
        if set(values)!=set(P.MATRICES):
            raise ValueError('unpaired signal')
        np.testing.assert_allclose(values['native'],values['SGP'],rtol=1e-7,atol=1e-8)
    return results,plan['tolerance']


def report(rows,tol):
    line,fmt,count = W.line,W.fmt,W.count
    print('# D-382 · Which prediction path carries the noise?\n')
    print('[Protocol](../research/P6_arc_noise_paths.md) · [Archive](../../results/p6/s3_arc_noise_paths_v1.json) · '
          '[Earlier comparison](P6_arc_exterior_split.md)\n')
    print('Fixed fit. Known smooth light and detector variance. SGP also supplies source, rays and profile. '
          'Local uses only the noise on held pixels. Source and lens add noise separately through '
          'the fixed-lens predictor or the incremental lens correction. Joint uses the same exterior '
          'draw through both paths. All arms retain the full response subtraction.\n')
    for metric,desc in [('pair','Fixed-rival separation'),('signal','Injected signal against zero')]:
        W.title(desc)
        print('Squared noise-normalized distances. Nearby injections only. Costs average switch orders. '
              'Interaction is already allocated. Independent shows the covariance-only alternative '
              'if the paths falsely used independent noise. Signal rows are shared across banks.\n')
        line('View','Bank','Local','Source','Lens','Joint','Source cost','Lens cost','Interaction','Independent')
        line('---','---',*(['---:']*8))
        for r in rows:
            if r['near'] and r['j'] is not None and (metric=='pair' or r['bank']==P.MATRICES[0]):
                line(r['label'],r['bank'] if metric=='pair' else 'shared',*map(fmt,r[metric]))
        print('\nCost shares divide by the local squared distance in each view before averaging.\n')
        line('Bank','Mean source share','Mean lens share','Source cost larger','Joint above independent')
        line('---','---:','---:','---:','---:')
        for bank in (P.MATRICES if metric=='pair' else P.MATRICES[:1]):
            v = np.array([r[metric] for r in rows if r['near'] and r['j'] is not None and r['bank']==bank])
            if np.any(v[:,0]<=0):
                raise ValueError('undefined cost fraction')
            line(bank if metric=='pair' else 'shared',fmt(np.mean(v[:,4]/v[:,0])),fmt(np.mean(v[:,5]/v[:,0])),
                 count(list(v[:,4]>v[:,5])),count(list(v[:,3]>v[:,7])))
    W.title('Nearby direct winners and control peaks')
    print(f'Radius {tol} arcsec. Unique winners. Control scores are uncalibrated and include all sites.\n')
    line('Bank','Path','Nearest','Inside','Median control peak','Largest control peak')
    line('---','---',*(['---:']*4))
    for bank in P.MATRICES:
        group = [r for r in rows if r['near'] and r['j'] is not None and r['bank']==bank]
        for k in TABLE:
            peak = [r['stats'][k]['peak'] for r in rows if r['j'] is None and r['bank']==bank]
            line(bank,k,count([r['stats'][k]['observed']['winners']==[r['j']] for r in group]),
                 count([r['stats'][k]['observed']['inside'] for r in group]),fmt(np.median(peak)),fmt(max(peak)))
    W.title('All views')
    print('Each injection cell gives analytic expected rank / archived direct winner / radius success. '
          'Control cells give peak score. Repeats share galaxies.\n')
    line('View','Bank','Nearest','Rival',*TABLE)
    line('---','---','---:','---:',*(['---:']*len(TABLE)))
    for r in rows:
        labels = []
        for k in TABLE:
            x = r['stats'][k]
            if r['j'] is None:
                labels.append(fmt(x['peak']))
            else:
                labels.append(' / '.join([fmt(x['rank']), W.ids(x['observed']['winners']),
                                          str(x['observed']['inside'])]))
        line(r['label'],r['bank'],r['j'] if r['j'] is not None else 'control',r.get('k','N/A'),*labels)
    print('\nThis attribution depends on solving for the source first. It describes propagated pixel '
          'noise at fixed fit. It cannot measure uncertainty from repeating a nonlinear lens fit.')


if __name__=='__main__':
    report(*read())
