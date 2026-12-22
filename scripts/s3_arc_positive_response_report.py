"""D-411. Verify pinned perturbations, then unblind positions for the report."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_positive_response as F, s3_arc_refit_radius_report as R

P, X, D = F.U.P, F.X, F.D
line, fmt, ratio, table = R.line, R.fmt, R.ratio, R.table
PIN = 'dcb52b9b82315baed41562d7a8ceba928f49de2c'
TOL = 1e-7


def error(record):
    return np.array([d['steps'][0][-1] for d in record['diagnostics']])


def check_diagnostic(d, gap):
    slopes = np.asarray(d['slopes'])
    if slopes.shape != (5,) or not np.isfinite(slopes).all() or min(slopes)<0:
        raise ValueError('invalid step checks')
    for step,(v,n,changed,active,res,err) in zip(F.U.STEPS,d['steps'],strict=True):
        if not (0<=v<=1e-12 and 0<=gap<=1e-12 and 1<=n<=100 and min(changed,active,res)>=0):
            raise ValueError('invalid solve')
        np.testing.assert_allclose(err,(np.sqrt(2*gap)+np.sqrt(2*v))/abs(step),atol=0.,rtol=1e-12)


def records():
    rows = P.records()
    R.locations(rows)
    index = {}
    _,seed,_ = P.V.R.X.S.R.J.load()
    fingerprints = set()
    for batch in range(F.BATCHES):
        path = F.path(batch)
        doc = D.read_results(path)
        if not doc['results']['complete'] or D.file_sha256(path)!=D.B.D.committed_sha(
                PIN,str(path.relative_to(ROOT))):
            raise ValueError('changed batch')
        cfg = D.B.D.archive(doc,F.__file__,seed)
        fingerprints.add((doc['provenance']['git_commit'],doc['provenance']['config']['fingerprint']))
        if (len(fingerprints)!=1 or cfg['target411']!='D407 clean held, frozen Cubic covariance'
                or cfg['truth411']!='add clean signal to fixed control after scoring'):
            raise ValueError('different implementation or scoring mode')
        part = batch//2
        old,parent = P.archive(part,cfg['noise'],seed)
        if (cfg['batch411']!=batch or cfg['part']!=part or cfg['steps411']!=list(F.U.STEPS)
                or cfg['pilot411']!=D.file_sha256(F.U.PATH)
                or cfg['parent407']!=D.file_sha256(X.path(part))
                or cfg['methods411']!=list(F.METHODS)
                or any(cfg[k]!=v for k,v in parent.items())):
            raise ValueError('inconsistent archive parameters')
        sites, selected = {}, []
        for a in old:
            key = (a['galaxy'], a['records'][0]['site'])
            if sites.setdefault(key,len(sites))%2==batch%2:
                selected.append(a)
        for ref,row in zip(selected,doc['results']['rows'],strict=True):
            a, = ref['records']
            z, = row['records']
            scene = row['scene']
            key = (f"{row['galaxy']}/{z['site']}", scene)
            if (key in index or row['galaxy']!=ref['galaxy'] or scene!=ref['scene']
                    or a['identity']!=z['identity'] or z['site']!=a['site']
                    or set(z['repeats'])!=set(a['streams'])):
                raise ValueError('changed pairing')
            for name,pair in z['repeats'].items():
                for i,(rec,stream) in enumerate(zip(pair,a['streams'][name],strict=True)):
                    if (rec['normals']!=stream['normals'] or ('probe' in rec)!=(scene==0)
                            or set(rec['terms'])!=set(F.METHODS)):
                        raise ValueError('changed input')
                    D.B.D.check(rec['terms']['joint'],a['cells']['CC'][name*2][i])
                    if (not 0<=rec['observed_norm']<np.inf or
                            len(rec['diagnostics'])!=len(rec['terms']['joint']['energy']) or
                            any(not 0<=d['difference']<np.inf for d in rec['diagnostics'])):
                        raise ValueError('incomplete projection checks')
                    if not scene:
                        check_diagnostic(rec['probe']['diagnostics'],rec['baseline_gap'])
                    for d in rec['diagnostics']:
                        check_diagnostic(d,rec['baseline_gap'])
            index[key] = z['repeats']
    for r in rows:
        r['fits'] = [index.pop((r['site'], i)) for i in (0,1)]
        probes = [v for pair in r['fits'][0].values() for v in pair]
        if len({v['signal'] for v in probes})!=1:
            raise ValueError('changing simulated signal')
        for name in r['fits'][0]:
            for u,v in zip(*(fits[name] for fits in r['fits']), strict=True):
                if u['normals']!=v['normals']:
                    raise ValueError('mismatched exposure')
    if index:
        raise ValueError('extra rows')
    return rows


def physical(probes):
    raw = np.asarray([p['raw'] for p in probes])
    scale = np.linalg.norm(raw)
    if min(raw)<=0 or not np.isfinite(scale):
        raise ValueError('invalid scale')
    out = {}
    for method in F.METHODS:
        norm, aligned = np.asarray([p['terms'][method] for p in probes]).T
        if not np.isfinite([norm,aligned]).all() or np.any(abs(aligned)>norm+TOL):
            raise ValueError('inconsistent projection')
        out[method] = np.array([np.linalg.norm(norm)/scale, aligned@raw/scale**2])
    error = np.linalg.norm([p['diagnostics']['steps'][0][-1] for p in probes])
    out['tol'] = (error+TOL)/scale
    return out


def probes(r):
    return [v['probe'] for vs in r['fits'][0].values() for v in vs]


def classify(change,tol):
    return 'weaker' if change < -tol else 'stronger' if change > tol else 'unresolved'


def pooled(rows):
    groups = {}
    for r in rows:
        p = physical(probes(r))
        groups.setdefault(r['galaxy'],[]).append(
            np.r_[p['signed'],p['positive'],p['tol']])
    return np.mean([np.mean(v,axis=0) for v in groups.values()],axis=0)


def score(pair, method):
    terms = [v['terms'][method] for v in pair]
    x = X.T.components(terms)
    np.testing.assert_array_equal(x,X.T.components(terms[::-1]))
    np.testing.assert_array_equal(x[2],0.)
    z = x.sum(axis=0)
    if method!='positive':
        return z,x[1],np.zeros_like(z)
    denom = np.sqrt(np.mean([t['energy'] for t in terms],axis=0))
    eps = np.sqrt(np.mean([error(v)**2 for v in pair],axis=0))
    if denom.shape!=eps.shape or not np.all(denom>eps):
        raise ValueError('indeterminate normalization')
    data = np.sqrt(np.mean([v['observed_norm']**2 for v in pair]))
    return z,x[1],2*data*eps/denom


def stable(x,err):
    """Can any allowed template error change the positive winner or absence?"""
    winners = P.V.positive_peaks(x)
    if not winners:
        return max(x+err)<-TOL
    if len(winners)>1:
        return False
    j, = winners
    return x[j]-err[j] > max(0.,np.delete(x+err,j).max())+TOL


def assess(r,name,method):
    u,zero,eu = score(r['fits'][0][name],method)
    v,signal,ev = score(r['fits'][1][name],method)
    np.testing.assert_array_equal(zero,0.)
    if method=='joint':
        for s,arr in [('control',u),('injected',v)]:
            P.Q.check_order(arr, r['refits'][s]['CC'][name*2].sum(axis=0))
    j = r['j']
    a = R.trial(dict(control=u,full=v),r['d'],r['inside'])
    peak = a['full']
    gap = v[j]-max(0.,np.delete(v,j).max())
    err = ev[j]+max(np.delete(ev,j))
    ranking, control = stable(v,ev), stable(u,eu)
    height = abs(v.max()-max(0.,u.max())) > ev.max()+eu.max()+TOL
    return dict(ranking=ranking,ctrl_stable=control,height=height,
                lift_stable=abs(v[j]-u[j])>ev[j]+eu[j]+TOL,peak=peak,control=max(0.,u.max()),target=v[j],direct=signal[j],
                paired=v[j]-u[j],gap=gap,above=a['above'],distinct=a['distinct'],
                unresolved=abs(gap)<=err+TOL,err=err,ctrl_err=eu.max())
def report(rows):
    print('# D-411 · Brightness constraints and small halo response\n')
    print('[Protocol](../research/P6_arc_positive_response.md) · [Cost pilot](P6_arc_positive_cost.md) · '
          '[Previous spatial check](P6_arc_refit_radius.md)\n')
    print('Development only. The disks share parent galaxies. Joint is the D-407 Cubic '
          'signed source and lens filter. Signed allows source changes alone. Positive '
          'refits nonnegative source brightness alone. All use the same control covariance '
          'for the physical probe, and the respective scene’s unchanged covariance for ranking.\n')
    table('Known injection on frozen controls', 'Add only the true clean exterior signal to the '
          'control and subtract the predicted change in hidden light. Norm measures whitened '
          'signal magnitude relative to raw. Aligned measures the component in the original '
          'direction relative to raw. Unity is unchanged. Pool squared norms within disk, '
          'then average disks per galaxy and weight galaxies equally. Omission rows recompute '
          'those means. Changes are positive source minus signed source. No light loss or detection '
          'probability is estimated.',
          ['Group','Galaxy selection','Disks','Galaxies','Signed norm','Positive norm','Change',
           'Signed aligned','Positive aligned','Change aligned','Tolerance'])
    for group,sub in P.Q.strata(rows):
        galaxies = sorted(set(r['galaxy'] for r in sub))
        parts = [('All',sub)]
        for g in galaxies:
            parts.append(('Only '+g,[r for r in sub if r['galaxy']==g]))
            if len(galaxies)>1:
                parts.append(('Omit '+g,[r for r in sub if r['galaxy']!=g]))
        for title, rr in parts:
            sn,sa,pn,pa,t = pooled(rr)
            line(group,title,len(rr),len(set(r['galaxy'] for r in rr)),
                 *[fmt(x) for x in (sn,pn,pn-sn,sa,pa,pa-sa,t)])
    table('Direction by disk', 'A and B are independent exterior exposure pairs. '
          'Pooled is the norm of stacked whitened signals. Direction labels compare positive '
          'against signed with the calculated numerical tolerance.',
          ['Galaxy/disk','Nearby','Raw norm','Joint norm ratio','Signed norm ratio','Positive norm ratio',
           'Change','Norm verdict','Aligned verdict','A verdict','B verdict'])
    for r in rows:
        ps = probes(r)
        p = physical(ps)
        def verdict(z,k):
            return classify(z['positive'][k]-z['signed'][k],z['tol'])
        pair = [physical([v['probe'] for v in r['fits'][0][k]]) for k in ('A','B')]
        line(r['site'], r['near'], fmt(np.linalg.norm([v['raw'] for v in ps])),
             *(fmt(p[m][0]) for m in F.METHODS),fmt(p['positive'][0]-p['signed'][0]),
             verdict(p,0),verdict(p,1),*(verdict(z,0) for z in pair))
    table('Search on clean hidden light', 'Search the full inherited grid before using '
          'locations. A win requires a unique positive leader. Inside uses the D-409 radius. '
          'Distinct also requires beating the control peak with the control absent or uniquely '
          'outside. Control rises and target changes compare with the preceding method in '
          'joint → signed → positive order. Ties within uncertainty do not count as rises. '
          'A negative target gap means zero or a rival wins.',
          ['Group','Pair','Transfer','Nearest','Inside','Distinct','Unresolved gap','Paired lift',
           'Control rises','Gap improves','Gap worsens'])
    data = {(r['site'],name,m):assess(r,name,m) for r in rows for name in r['fits'][0]
            for m in F.METHODS}
    for group,sub in P.Q.strata(rows):
        for name in rows[0]['fits'][0]:
            prev = None
            for m in F.METHODS:
                a = [data[r['site'],name,m] for r in sub]
                diffs = [] if prev is None else list(zip(a,prev,strict=True))
                line(group,name,m,ratio(v['peak']['nearest'] for v in a),
                     ratio(v['peak']['win'] for v in a),ratio(v['distinct'] for v in a),
                     ratio(v['unresolved'] for v in a),ratio(P.R.positive(v['paired']) for v in a),
                     ratio(v['control']-w['control']>v['ctrl_err']+w['ctrl_err']+TOL for v,w in diffs),
                     ratio(v['gap']-w['gap']>v['err']+w['err']+TOL for v,w in diffs),
                     ratio(w['gap']-v['gap']>v['err']+w['err']+TOL for v,w in diffs))
                prev = a
    table('Which switch moves the search more?',
          'For every exposure pair compute the absolute change in the nearest margin, '
          'averaged first within a galaxy and then across galaxies. The lens column '
          'removes the lens part of template transfer at fixed geometry. The floor column '
          'then enforces nonnegative light. These are ordered switches. No lens is refitted. '
          'Changes in control maxima use the same aggregation.',
          ['Group','Galaxy selection','Lens gap shift','Floor gap shift','Lens control shift',
           'Floor control shift','Floor peak changes','Floor margin bound'])
    for group,sub in P.Q.strata(rows):
        groups = sorted({r['galaxy'] for r in sub})
        for omitted in [None]+groups:
            parts, flips = [], []
            for galaxy in groups:
                if galaxy==omitted:
                    continue
                items = []
                for r in sub:
                    if r['galaxy']!=galaxy:
                        continue
                    for name in r['fits'][0]:
                        u,v,w = [data[r['site'],name,m] for m in F.METHODS]
                        items.append([abs(v['gap']-u['gap']),abs(w['gap']-v['gap']),
                                      abs(v['control']-u['control']),abs(w['control']-v['control']),
                                      w['err']])
                        flips.append(v['peak']['peak']!=w['peak']['peak'])
                parts.append(np.mean(items,axis=0))
            if parts:
                vals = np.mean(parts,axis=0)
                line(group, 'All' if omitted is None else 'Omit '+omitted,
                     *(fmt(v) for v in vals[:4]),ratio(flips),fmt(vals[4]))
    table('Optimization checks', 'Search counts above are nominal. Stable inside and stable distinct '
          'count only wins that survive the optimization allowance. Uncertain columns count '
          'all unresolved comparisons including negative decisions. The height check compares '
          'the signed injected maximum to the clipped control maximum.',
          ['Group','Pair','Transfer','Stable nearest','Stable inside','Stable distinct',
           'Uncertain leader','Uncertain control','Uncertain height','Uncertain lift'])
    for group,sub in P.Q.strata(rows):
        for name in rows[0]['fits'][0]:
            for m in F.METHODS:
                a = [data[r['site'],name,m] for r in sub]
                line(group,name,m,ratio(v['peak']['nearest'] and not v['unresolved'] for v in a),
                     ratio(v['peak']['win'] and v['ranking'] for v in a),
                     ratio(v['distinct'] and v['ranking'] and v['ctrl_stable'] and v['height'] for v in a),
                     *(ratio(not v[k] for v in a) for k in ('ranking','ctrl_stable','height','lift_stable')))
    table('Search details', 'Offset is in arcseconds for a unique positive peak. Control is '
          'a nonnegative clipped signed maximum. Target splits into the direct signal and '
          'smooth residual. Paired lift is the injected target minus its separately fitted '
          'control at that location. Bounds cover optimization only, conditional on '
          'the original scoring residual and frozen designs.',
          ['Galaxy/disk','Pair','Transfer','Nearest trial','Leader','Offset','Control','Target',
           'Direct','Smooth','Paired lift','Gap','Gap error','Control error'])
    for (site,name,m),v in data.items():
        j = next(r['j'] for r in rows if r['site']==site)
        line(site,name,m,j,v['peak']['peak'],R.value(v['peak']['offset']),
             *(fmt(x) for x in (v['control'],v['target'],v['direct'],v['target']-v['direct'],
                                 v['paired'],v['gap'],v['err'],v['ctrl_err'])))
    table('Physical probe per exposure', 'Each fit uses the same frozen detector noise amplitude '
          'before and after perturbation. The positive fit is polished for differencing. '
          'The norm column for raw light is in whitened units. Other values are ratios.',
          ['Galaxy/disk','Pair','Exposure','Raw','Joint norm','Signed norm','Positive norm',
           'Joint aligned','Signed aligned','Positive aligned','Tolerance'])
    for r in rows:
        for name,pair in r['fits'][0].items():
            for i,v in enumerate(pair):
                p = physical([v['probe']])
                line(r['site'],name,i,fmt(v['probe']['raw']),
                     *(fmt(p[k][j]) for j in range(2) for k in F.METHODS),fmt(p['tol']))
    table('Step and solver checks', 'All trial directions include both scenes. The physical '
          'probe uses controls. Whitened slope differences compare opposite signs at full and '
          'half step, forward and backward halving, and the centered estimates. '
          'A change counts only beyond summed slope errors and numerical tolerance. '
          'Changed face counts directions with a change in any step. '
          'The projection remainder is in hidden count units.',
          ['Set','Directions','Changed face','Opposite full','Opposite half','Forward halving',
           'Backward halving','Centered halving','Max gap','Max slope error','Max remainder'])
    fits = [v for r in rows for f in r['fits'] for pair in f.values() for v in pair]
    for group,ds in [('Trials',[d for v in fits for d in v['diagnostics']]),
                     ('Probe',[v['probe']['diagnostics'] for v in fits if 'probe' in v])]:
        steps = np.asarray([d['steps'] for d in ds])
        a,b,c,d = steps[:,:,5].T
        errors = np.column_stack((a+b,c+d,a+c,b+d,(a+b+c+d)/2))
        changed = np.asarray([z['slopes'] for z in ds])>errors+TOL
        line(group,len(ds),ratio((steps[:,:,2]>0).any(axis=1)),
             *(ratio(v) for v in changed.T),fmt(steps[:,:,0].max()),
             fmt(steps[:,:,5].max()),fmt(steps[:,:,4].max()))
    print(f"\nReproduced {len(fits)} original fits. Largest polished baseline gap "
          f"{max(v['baseline_gap'] for v in fits):.6g}. "
          f"Positive transfer differs from signed beyond the optimization allowance in "
          f"{ratio(d['difference']>d['steps'][0][-1]+TOL for v in fits for d in v['diagnostics'])} "
          "unit trial directions. Trial counts are dependent.")


if __name__=='__main__':
    report(records())
