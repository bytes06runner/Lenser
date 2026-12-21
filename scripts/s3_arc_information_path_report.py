"""D-380. Conditional distances and rankings through each measurement."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_information_path as H

D, M = H.D, H.M
J, R, W = M.J, M.R, M.W
PIN = '1e96ab87ea877ccded1a25ba6bdf184e92b7ab81'


def archived_grid(m, size):
    # D-377 stores an extra unranked center. Only the diagnostic direct
    # signal and noise columns are appended to the actual search.
    g, v = [M.grid_matrix(m[k],size) for k in ('gram','noise')]
    s,n = np.asarray(m['terms'])[1:,:size]
    return H.gram(np.column_stack((g,s,n)),v)


def distances(a,j):
    x = a[:-2,:-2]
    z = x[j,j]+np.diag(x)-2*x[j,:]
    if np.any(z < -1e-12*np.maximum(1.,x[j,j]+np.diag(x))):
        raise ValueError('negative squared distance')
    z = np.maximum(0.,z)
    z[j] = np.inf
    return z


def summary(a,d,j,tol):
    g = a[:-2,:-2]
    s,n = a[:-2,-2:].T
    pure = s-np.diag(g)/2
    if j is None:
        np.testing.assert_array_equal(s,np.zeros_like(s))
        return dict(peak=float(max(pure+n)))
    out = dict(rank=float(1+J.pairwise(pure,g,j).sum()), signal=float(np.sqrt(a[-2,-2])),
               pure=W.measure(pure,d,j,tol), observed=W.measure(pure+n,d,j,tol))
    return out


def read():
    plan, seed, pairs = M.inputs()
    old = D.read_results(M.PATH)
    if (not old['results']['complete'] or D.B.D.archive(old,M.__file__,seed)!=plan
            or D.file_sha256(M.PATH)!=D.B.D.committed_sha(PIN,str(M.PATH.relative_to(ROOT)))):
        raise ValueError('changed ranking parent')
    data = D.read_results(H.PATH)
    expected, jobs, s = H.inputs()
    if s!=seed or not data['results']['complete'] or D.B.D.archive(data,H.__file__,seed)!=expected:
        raise ValueError('invalid path archive')
    by_key = {}
    for row, (_,ref) in zip(data['results']['rows'],jobs,strict=True):
        z, = row['records']
        orig, = ref['records']
        if (any(row[k]!=ref[k] for k in ('galaxy','scene','stream','digest'))
                or z['site']!=orig['site'] or set(z['arms'])!=set(H.P.MATRICES)):
            raise ValueError('changed row')
        for name,packed in z['arms'].items():
            key = row['galaxy'],z['site'],row['stream'],row['scene'],H.P.MATRICES.index(name)
            if key in by_key:
                raise ValueError('duplicate row')
            by_key[key] = packed
    rows = []
    tol = plan['tolerance']
    for ((keys,physical,d,j,near),prior), ref in zip(pairs,old['results']['rows'],strict=True):
        if any(prior[k]!=ref[k] for k in ('bank','label','near','target','injected')):
            raise ValueError('changed ranking')
        mats = {k:R.unpack(v,len(d)+2) for k,v in by_key.pop(tuple(keys)).items()}
        H.check(mats)
        # The producer computed an independent grid replay from regenerated pixels.
        # Use the pinned archive for the reported grid after checking agreement.
        archived = archived_grid(physical,len(d))
        np.testing.assert_allclose(mats['grid'],archived,rtol=1e-7,atol=1e-8)
        mats['grid'] = archived
        H.check(mats)
        stats = {k:summary(m,d,ref['target'],tol) for k,m in mats.items()}
        grid = stats['grid']
        obs = ref['observed']['noise only']['weighted']
        if ref['injected']:
            D.B.D.check(grid['observed'],obs)
            D.B.D.check(grid['pure'],ref['observed']['neither']['weighted'])
            D.B.D.check(grid['rank'],ref['fresh']['without']['1']['weighted']['rank'])
            rival = ref['rivals'][0]['k']
            for name,a in mats.items():
                dist2 = distances(a,j)
                stats[name].update(pair=float(np.sqrt(dist2[rival])),hard=int(np.argmin(dist2)))
                if name=='grid':
                    for r in ref['rivals']:
                        D.B.D.check(float(np.sqrt(dist2[r['k']])),r['ideal'])
        else:
            rival = None
            D.B.D.check(grid,obs)
        rows.append(dict(label=ref['label'],bank=ref['bank'],near=near,j=ref['target'],k=rival,stats=stats))
    if by_key:
        raise ValueError('unjoined rows')
    return rows,tol


def report(rows,tol):
    line,fmt,count = W.line,W.fmt,W.count
    print('# D-380 · Spatial information before and after prediction\n')
    print('[Protocol](../research/P6_arc_information_path.md) · [Archive](../../results/p6/s3_arc_information_path_v1.json) · '
          '[Projected rule](P6_arc_grid_information.md)\n')
    print('Simulation diagnostics with known smooth light and noise variance. SGP also supplies '
          'the true source, rays and profile. Each pair uses the fixed hardest projected rival '
          'from D-379. Distances are noise standard deviations. Repeated views share galaxies.\n')
    W.title('Nearby trial separation')
    line('View','Bank','j','k','Crop','Held','Exterior','Union','Residual','Grid','Mask loss','Prediction loss','Compression loss')
    line('---','---',*(['---:']*11))
    inj = [r for r in rows if r['j'] is not None and r['near']]
    for r in inj:
        x = r['stats']
        power = np.array([x[k]['pair']**2 for k in H.STAGES])
        line(r['label'],r['bank'],r['j'],r['k'],*(fmt(x[k]['pair']) for k in
             ('crop','held','exterior','union','residual','grid')), *map(fmt,-np.diff(power)))
    print('\nLoss columns are successive differences in squared distance. Held and exterior '
          'are disjoint parts of the union. Residual subtracts the exterior prediction on held pixels. '
          'Grid further compresses residuals into the trial scores.\n')
    print('Mean share of original squared distance across nearby views. Each view has equal weight.\n')
    line('Bank','Mask loss','Prediction loss','Compression loss','Retained')
    line('---','---:','---:','---:','---:')
    for bank in H.P.MATRICES:
        power = np.array([[r['stats'][k]['pair']**2 for k in H.STAGES]
                          for r in inj if r['bank']==bank])
        relative = (power/power[:,[0]]).mean(axis=0)
        line(bank,*map(fmt,-np.diff(relative)),fmt(relative[-1]))
    W.title('Nearby off-grid injections and all control peaks')
    print(f'Unique winners. Radius {tol} arcsec. Direct noise uses the archived draw after removing '
          'the smooth term. Control maxima are uncalibrated.\n')
    line('Bank','Stage','Isolated nearest','Direct nearest','Direct inside','Median control max','Largest control max')
    line('---','---',*(['---:']*5))
    for bank in H.P.MATRICES:
        group = [r for r in inj if r['bank']==bank]
        for k in H.STAGES:
            peaks = [r['stats'][k]['peak'] for r in rows if r['j'] is None and r['bank']==bank]
            line(bank,k,*(count([r['stats'][k][mode]['winners']==[r['j']] for r in group])
                           for mode in ('pure','observed')),
                 count([r['stats'][k]['observed']['inside'] for r in group]),fmt(np.median(peaks)),fmt(max(peaks)))
    for near in (True,False):
        W.title(('Nearby' if near else 'Other')+' views by stage')
        print('Signal is the known injected change versus zero. Fresh rank is the analytic '
              'expected nearest rank under independent direct Gaussian noise at fixed fit. '
              'Hardest is the least separated ideal rival within that stage.\n')
        line('View','Bank','Stage','Hardest','Signal','Fresh rank','Isolated rank','Direct rank','Direct distance (arcsec)')
        line('---','---','---',*(['---:']*6))
        for r in rows:
            if r['near']==near and r['j'] is not None:
                for k in H.STAGES:
                    x = r['stats'][k]
                    line(r['label'],r['bank'],k,x['hard'],fmt(x['signal']),fmt(x['rank']),x['pure']['rank'],
                         x['observed']['rank'],fmt(x['observed']['distance']))
    print('\nThe fitted and supplied template banks imply different model contrasts. '
          'No blind performance, alarm rate or independent galaxy validation follows.')


if __name__=='__main__':
    report(*read())
