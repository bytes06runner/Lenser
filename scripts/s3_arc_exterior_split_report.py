"""D-381. Separate response transfer from propagated exterior measurement noise."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_exterior_split as X, s3_arc_information_path_report as T

M,D,P,W,TABLE = X.M,X.D,X.P,T.W,X.ARMS


def costs(mats, old, metric):
    q = {k:float(metric(mats[k])) for k in TABLE}
    a,b,interaction = X.split(q)
    ext = metric(old['exterior'])
    np.testing.assert_allclose(a+b+ext,metric(old['union'])-q['residual'],rtol=1e-7,atol=1e-8)
    return [q[k] for k in TABLE]+[float(ext),a,b,interaction]


def read():
    plan,jobs,seed = X.inputs()
    doc = D.read_results(X.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,X.__file__,seed)!=plan:
        raise ValueError('invalid split record')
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
        mats,orig = [{k:M.R.unpack(v,len(d)+2) for k,v in rec.items()} for rec in (arm,parent)]
        X.validate(mats)
        X.H.check(orig)
        for k in ('held','residual'):
            np.testing.assert_allclose(mats[k],orig[k],rtol=1e-7,atol=1e-8)
        summary = {k:T.summary(mats[k],d,ref['target'],plan['tolerance']) for k in TABLE}
        out = dict(label=ref['label'],bank=ref['bank'],near=near,j=ref['target'],stats=summary)
        if ref['injected']:
            k = ref['rivals'][0]['k']
            out['k'] = k
            out['pair'] = costs(mats,orig,lambda a:T.distances(a,j)[k])
            out['signal'] = costs(mats,orig,lambda a:a[-2,-2])
        results.append(out)
    if lookup:
        raise ValueError('missing rows')
    return results,plan['tolerance']


def report(rows,tol):
    line,fmt,count = W.line,W.fmt,W.count
    print('# D-381 · Predicting from the exterior\n')
    print('[Protocol](../research/P6_arc_exterior_split.md) · [Archive](../../results/p6/s3_arc_exterior_split_v1.json) · '
          '[Earlier measurements](P6_arc_information_path.md)\n')
    print('Same fixed development fits, known smooth light and noise model. '
          'SGP supplies simulated source, rays and profile. Held uses the patch alone. '
          'Response subtracts the exterior halo prediction. Noise imports exterior noise. '
          'Residual does both. Repeats share galaxies. The intermediate cases are simulations.\n')
    inj = [r for r in rows if r['near'] and r['j'] is not None]
    for metric,desc in [('pair','Fixed-rival separation'),('signal','Injected change against zero')]:
        W.title(desc+' on nearby views')
        print('Squared noise-normalized distances. Exterior is the separate information outside the patch '
              'in the D-380 union. Costs average over switch orders. Negative cost indicates a gain. '
              'Interaction is the difference of differences and is already allocated.\n')
        line('View','Bank','Held','Response','Noise','Residual','Exterior','Response cost','Noise cost','Interaction')
        line('---','---',*(['---:']*8))
        for r in inj:
            line(r['label'],r['bank'],*map(fmt,r[metric]))
        print('\nAverages divide each cost by the corresponding held squared distance before averaging.\n')
        line('Bank','Mean response cost share','Mean noise cost share','Noise cost larger','Response boosts separation with held noise')
        line('---','---:','---:','---:','---:')
        for bank in P.MATRICES:
            v = np.array([r[metric] for r in inj if r['bank']==bank])
            if np.any(v[:,0]<=0):
                raise ValueError('undefined cost fraction')
            line(bank,fmt(np.mean(v[:,5]/v[:,0])),fmt(np.mean(v[:,6]/v[:,0])),
                 count(list(v[:,6]>v[:,5])),count(list(v[:,1]>v[:,0])))
    W.title('Nearby injections and all controls')
    print(f'Unique winners. Radius {tol} arcsec. Direct uses the selected noise components. '
          'Controls have no location target. Maximum scores are uncalibrated.\n')
    line('Bank','Arm','Isolated nearest','Direct nearest','Direct inside','Median control peak','Largest control peak')
    line('---','---',*(['---:']*5))
    for bank in P.MATRICES:
        group = [r for r in inj if r['bank']==bank]
        for k in TABLE:
            peak = [r['stats'][k]['peak'] for r in rows if r['j'] is None and r['bank']==bank]
            line(bank,k,*(count([r['stats'][k][mode]['winners']==[r['j']] for r in group])
                          for mode in ('pure','observed')),
                 count([r['stats'][k]['observed']['inside'] for r in group]),fmt(np.median(peak)),fmt(max(peak)))
    W.title('Analytic expected ranks on all injected views')
    print('Lower values are better. Each arm draws fresh direct noise through its own frozen operator.\n')
    line('View','Bank','Nearby','j','k',*TABLE)
    line('---','---','---',*(['---:']*(len(TABLE)+2)))
    for r in rows:
        if r['j'] is not None:
            line(r['label'],r['bank'],r['near'],r['j'],r['k'],*(fmt(r['stats'][k]['rank']) for k in TABLE))
    W.title('Per-view checks')
    print('Each cell gives isolated winners / direct winners / direct radius success '
          'for injections, or direct peak score for controls. Ties list every index.\n')
    line('View','Bank','Scene',*TABLE)
    line('---','---','---',*(['---:']*len(TABLE)))
    for r in rows:
        labels = []
        for k in TABLE:
            x = r['stats'][k]
            if r['j'] is None:
                labels.append(fmt(x['peak']))
            else:
                labels.append(' / '.join([W.ids(x['pure']['winners']), W.ids(x['observed']['winners']),
                                          str(x['observed']['inside'])]))
        line(r['label'],r['bank'],'control' if r['j'] is None else 'injected',*labels)
    print('\nNo blind detection or refit performance is measured. The original noise still affected the fit.')


if __name__=='__main__':
    report(*read())
