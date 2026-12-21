"""D-384. Evaluate the full measurement and expose both regional changes."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_paired_regions as B, s3_arc_paired_exterior_report as R

W,M,D = R.W,R.M,R.D


def gate(rows):
    full = R.screen(rows,'full')
    return full[-1] and sum(full[0])>sum(R.screen(rows,'exterior')[0])


def read():
    plan,jobs,seed = B.inputs()
    doc = D.read_results(B.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,B.__file__,seed)!=plan:
        raise ValueError('invalid replay')
    by_key = {}
    for row,((job,mate),ref) in zip(doc['results']['rows'],jobs,strict=True):
        z, = row['records']
        old, = ref['records']
        key = R.archive_key(job)
        if (any(row[k]!=ref[k] for k in ('galaxy','stream','scene','digest'))
                or z['site']!=old['site'] or z['mate']!=old['mate'] or z['mate']!=mate[4]
                or key in by_key or key!=(row['galaxy'],z['site'],row['stream'],row['scene'])):
            raise ValueError('changed exposure')
        scores = {name:np.asarray(z['scores'][name]) for name in B.ARMS}
        for k,name in [('exterior','joint'),('base','base')]:
            np.testing.assert_allclose(scores[k],old['scores'][name],rtol=1e-7,atol=1e-7)
        np.testing.assert_allclose(scores['full']+scores['base'],scores['exterior']+scores['held'],
                                   rtol=1e-7,atol=1e-7)
        by_key[key] = scores,old
    plan,seed,pairs = M.inputs()
    old = D.read_results(M.PATH)
    if (not old['results']['complete'] or D.B.D.archive(old,M.__file__,seed)!=plan
            or D.file_sha256(M.PATH)!=D.B.D.committed_sha(R.T.PIN,str(M.PATH.relative_to(ROOT)))):
        raise ValueError('changed ranking parent')
    results = []
    for ((keys,m,d,j,near),prev),ref in zip(pairs,old['results']['rows'],strict=True):
        if not prev['injected'] or prev['bank']!='native':
            continue
        if any(prev[k]!=ref[k] for k in ('label','bank','near','target','injected')):
            raise ValueError('wrong rival')
        key = tuple(keys[:3])
        (control,pc),(inj,pi) = [by_key.pop((*key,t)) for t in (0,1)]
        np.testing.assert_array_equal(pc['signal'],np.zeros_like(d))
        np.testing.assert_allclose(inj['base'],m['scores'][:-1],rtol=1e-7,atol=1e-7)
        k = ref['rivals'][0]['k']
        def contrast(v):
            return float(v[j,j]+v[k,k]-2*v[j,k])
        total = contrast(M.grid_matrix(m['noise'],len(d)))
        exterior = contrast(M.R.unpack(pi['exterior']['base'],len(d)))
        held = total-exterior
        if not min(held,exterior)>0:
            raise ValueError('invalid variance')
        out = dict(label=ref['label'],near=near,j=j,k=k)
        for name in B.ARMS:
            x = W.measure(inj[name],d,j,plan['tolerance'])
            if name=='base':
                D.B.D.check(x,prev['observed']['both'])
            if name=='exterior':
                D.B.D.check(x,W.measure(np.asarray(pi['scores']['joint']),d,j,plan['tolerance']))
            var = (held/2 if name in ('held','full') else held)
            var += exterior/2 if name in ('exterior','full') else exterior
            x.update(control=float(max(control[name])),variance=var)
            out[name] = x
        results.append(out)
    if by_key:
        raise ValueError('unpaired exposures')
    return results,plan['tolerance']


def report(rows,tol):
    line,fmt,count = W.line,W.fmt,W.count
    print('# D-384 · Two matched exposures, fixed reconstruction\n')
    print('[Protocol](../research/P6_arc_paired_regions.md) · [Archive](../../results/p6/s3_arc_paired_regions_v1.json) · '
          '[Exterior screen](P6_arc_paired_exterior.md)\n')
    nearby = [r for r in rows if r['near']]
    print(f'{len(rows)} site and anchor pairs. {len(nearby)} nearby views. Radius {tol} arcsec. '
          'The anchor fit sees exterior pixels only. The second exposure enters either region '
          'of the measurement or both. All cases use the original weights and templates.\n')
    line('Arm','Nearest','Inside','Lost radius wins','Control peaks up (all)','Mean direct variance decrease','Rank better','Rank worse')
    line('---',*(['---:']*7))
    for k in B.ARMS:
        wins,inside,lost,raised,_ = R.screen(rows,k)
        pct = np.mean([1-r[k]['variance']/r['base']['variance'] for r in nearby])
        line(k,count(wins),count(inside),count(lost),count(raised),fmt(pct),
             count([r[k]['rank']<r['base']['rank'] for r in nearby]),
             count([r[k]['rank']>r['base']['rank'] for r in nearby]))
    print('\nFull averaging development screen **'+('pass' if gate(rows) else 'fail')+'**. '
          'The variance reduction is a fraction for the fixed D-379 contrast under independent '
          'matched Gaussian noise, conditional on the original fit. It excludes smooth mismatch.\n')
    W.title('All paired views')
    print('Rival is the fixed D-379 index for variance. Margin compares the nearest trial '
          'against its strongest current competitor, which may change across arms.\n')
    line('View','Nearby','Arm','Nearest','Rival','Winner','Rank','Margin','Distance (arcsec)','Control peak','Direct variance')
    line('---','---','---',*(['---:']*8))
    for r in rows:
        for name in B.ARMS:
            x = r[name]
            line(r['label'],r['near'],name,r['j'],r['k'],W.ids(x['winners']),x['rank'],
                 fmt(x['margin']),fmt(x['distance']),fmt(x['control']),fmt(x['variance']))
    print('\nNo calibrated alarm threshold. The two anchor orders use the same images. '
          'Sites were examined previously. No new independent sample or refit.')


if __name__=='__main__':
    report(*read())
