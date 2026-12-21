"""D-383. Replay both anchor orders, conditional variance and paired controls."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_paired_exterior as A, s3_arc_information_path_report as T

M,D,W = A.H.M,A.D,T.W


def screen(rows,arm):
    near = [r for r in rows if r['near']]
    def wins(k):
        return [r[k]['winners']==[r['j']] for r in near]
    def inside(k):
        return [r[k]['inside'] for r in near]
    lost = [x and not y for x,y in zip(inside('base'),inside(arm),strict=True)]
    raised = [W.I.compare(r[arm]['control'],r['base']['control'])=='+' for r in rows]
    return wins(arm),inside(arm),lost,raised,(
        sum(wins(arm))>sum(wins('base')) and not any(lost) and not any(raised))


def archive_key(job):
    galaxy,site,scene,stream = A.key(job)
    return galaxy,site,stream,scene


def read():
    plan,jobs,seed = A.inputs()
    doc = D.read_results(A.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,A.__file__,seed)!=plan:
        raise ValueError('invalid replay')
    by_key = {}
    for row,(job,mate) in zip(doc['results']['rows'],jobs,strict=True):
        prior = job[1]
        z, = row['records']
        old, = prior['records']
        k = archive_key(job)
        if (any(row[key]!=prior[key] for key in ('galaxy','stream','scene','digest'))
                or z['mate']!=mate[4] or z['site']!=old['site'] or k in by_key):
            raise ValueError('mismatched scene')
        ref = old['arms']['native']
        for x,y in [(z['scores']['base'],ref['scores']),(z['signal'],ref['terms'][1]),
                    (z['smooth'],ref['terms'][0])]:
            np.testing.assert_allclose(x,y[:-1],rtol=1e-7,atol=1e-7)
        base,source,lens,joint = [np.array(z['scores'][name]) for name in A.ARMS]
        np.testing.assert_allclose(source+lens,joint+base,rtol=1e-7,atol=1e-7)
        for v in z['exterior'].values():
            M.R.unpack(v,len(base))
        np.testing.assert_allclose(z['exterior']['joint'],np.asarray(z['exterior']['base'])/2)
        by_key[k] = z
    plan,seed,pairs = M.inputs()
    old = D.read_results(M.PATH)
    if (not old['results']['complete'] or D.B.D.archive(old,M.__file__,seed)!=plan
            or D.file_sha256(M.PATH)!=D.B.D.committed_sha(T.PIN,str(M.PATH.relative_to(ROOT)))):
        raise ValueError('changed ranking parent')
    results = []
    for ((keys,m,d,j,near),prev),ref in zip(pairs,old['results']['rows'],strict=True):
        if not prev['injected'] or prev['bank']!='native':
            continue
        if any(prev[k]!=ref[k] for k in ('label','bank','near','target','injected')):
            raise ValueError('wrong rival')
        key = tuple(keys[:3])
        c,i = [by_key.pop((*key,t)) for t in (0,1)]
        np.testing.assert_allclose(i['scores']['base'],m['scores'][:-1],rtol=1e-7,atol=1e-7)
        np.testing.assert_array_equal(c['signal'],np.zeros_like(d))
        k = ref['rivals'][0]['k']
        out = dict(label=ref['label'],near=near,j=j,k=k)
        for name in A.ARMS:
            x = W.measure(np.array(i['scores'][name]),d,j,plan['tolerance'])
            v = M.R.unpack(i['exterior'][name],len(d))
            x.update(control=max(c['scores'][name]),variance=float(v[j,j]+v[k,k]-2*v[j,k]))
            out[name] = x
        D.B.D.check(W.measure(np.array(i['scores']['base']),d,j,plan['tolerance']),prev['observed']['both'])
        total = M.grid_matrix(m['noise'],len(d))
        held = total[j,j]+total[k,k]-2*total[j,k]-out['base']['variance']
        if held<0 or out['base']['variance']<=0:
            raise ValueError('invalid variance partition')
        for name in A.ARMS:
            out[name]['total'] = float(held+out[name]['variance'])
        results.append(out)
    if by_key:
        raise ValueError('extra exposure')
    return results,plan['tolerance']


def report(rows,tol):
    line,fmt,count = W.line,W.fmt,W.count
    print('# D-383 · A second measurement outside the tested region\n')
    print('[Protocol](../research/P6_arc_paired_exterior.md) · [Paired archive](../../results/p6/s3_arc_paired_exterior_v1.json)\n')
    print(f'{len(rows)} development site and anchor pairs. Each anchor keeps its own held pixels, '
          f'fit, templates and weights. The mate supplies exterior counts only. Radius {tol} arcsec. '
          'Source averaging is the candidate. Lens and joint averaging are diagnostics. '
          'Transfer was checked at fixed fit for a perturbation common to both images.\n')
    line('Arm','Nearby nearest','Nearby inside','Lost radius wins','Controls rising (all)','Lower exterior variance (nearby)','Screen')
    line('---','---:','---:','---:','---:','---:','---')
    for k in A.ARMS:
        wins,inside,lost,raised,ok = screen(rows,k)
        lower = [W.I.compare(r[k]['variance'],r['base']['variance'])=='-' for r in rows if r['near']]
        line(k,count(wins),count(inside),count(lost),count(raised),count(lower),
             ('pass' if ok else 'fail') if k=='source' else 'reference')
    W.title('Post hoc · How much of the direct variance moved?')
    print('Mean fractional decrease per nearby view for the same fixed rival score difference. '
          'Total adds back the unchanged held-pixel noise from D-377. '
          'This excludes nonlinear refit variability and smooth reconstruction error.\n')
    line('Arm','Exterior decrease','Total decrease','Rank improved','Rank worsened')
    line('---','---:','---:','---:','---:')
    sub = [r for r in rows if r['near']]
    for name in A.ARMS[1:]:
        line(name,*(fmt(np.mean([1-r[name][k]/r['base'][k] for r in sub])) for k in ('variance','total')),
             count([r[name]['rank']<r['base']['rank'] for r in sub]),
             count([r[name]['rank']>r['base']['rank'] for r in sub]))
    W.title('All paired views')
    print('Distance in arcsec. Exterior variance is for the nearest minus fixed D-379 rival contrast '
          'on the injected map. The variance uses simulator inputs only for diagnosis. '
          'The control peak has no calibrated alarm threshold.\n')
    line('View','Nearby','Arm','Target','Rival','Winner','Rank','Margin','Distance','Control peak','Exterior variance')
    line('---','---','---',*(['---:']*8))
    for r in rows:
        for name in A.ARMS:
            x = r[name]
            line(r['label'],r['near'],name,r['j'],r['k'],W.ids(x['winners']),x['rank'],
                 fmt(x['margin']),fmt(x['distance']),fmt(x['control']),fmt(x['variance']))
    print('\nBoth orders reuse the same exposures. These sites were previously examined. '
          'Anchor selection and nonlinear refit sensitivity remain outside this comparison.')


if __name__=='__main__':
    report(*read())
