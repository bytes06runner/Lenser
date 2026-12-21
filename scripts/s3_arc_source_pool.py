"""D-391. Evaluate pooled precision on existing mean-image score maps."""
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_source_design_report as S

W, A, X = S.W,S.Y.A,S.X
line,fmt = W.line,W.fmt
EPS = 1e-7


def pool(native, other):
    """Measured scores only. No truth, labels, or selection by location."""
    if native.ndim!=1 or native.shape!=other.shape or not np.isfinite([native,other]).all():
        raise ValueError('invalid score maps')
    return (native+other)/2


def game(margins):
    """Maximize the worst rival margin. Independently minimize its upper bound."""
    if margins.ndim!=2 or not min(margins.shape) or not np.isfinite(margins).all():
        raise ValueError('invalid score contrasts')
    def primal(x):
        n,r = x.shape
        fit = linprog(np.r_[np.zeros(n),-1.], A_ub=np.column_stack([-x.T,np.ones(r)]),
                      b_ub=np.zeros(r), A_eq=np.r_[np.ones(n),0.][None,:], b_eq=[1.],
                      bounds=[(0,None)]*n+[(None,None)],method='highs',
                      options=dict(primal_feasibility_tolerance=1e-9,dual_feasibility_tolerance=1e-9))
        if not fit.success or fit.x[:-1].min() < -1e-9:
            raise ValueError('unverified mixture')
        w = fit.x[:-1]
        np.testing.assert_allclose(w.sum(),1.,rtol=0,atol=1e-9)
        return w
    alpha,beta = primal(margins),primal(-margins.T)
    lo = (alpha@margins).min()
    hi = (margins@beta).max()
    np.testing.assert_allclose(lo,hi,rtol=0,atol=EPS)
    return lo,hi


def bound(maps, j):
    v = np.stack(maps)
    rivals = np.delete(np.arange(v.shape[1]),j)
    m = v[:,[j]]-v[:,rivals]
    lo,hi = game(m)
    a,b = m
    i,k = np.triu_indices(len(a),1)
    slope = b-a
    diff = slope[i]-slope[k]
    keep = diff!=0
    crosses = (a[k]-a[i])[keep]/diff[keep]
    grid = np.r_[0.,1.,crosses[(crosses>0)&(crosses<1)]]
    envelope = (a+grid[:,None]*slope).min(axis=1).max()
    np.testing.assert_allclose([lo,hi],envelope,rtol=0,atol=EPS)
    shared = rivals[m.max(axis=0)<-EPS]
    return envelope,shared


def observations():
    cfg,seed,jobs = S.R.J.load()
    coords = {tuple(key[:4]):(d,j,n) for key,_,d,j,n in jobs if key[-1]==0}
    old = S.pinned(A.B,A.PIN,seed)
    archived = {(r['galaxy'],r['records'][0]['site'],r['stream'],r['scene']):r for r in old}
    if len(archived)!=len(old):
        raise ValueError('duplicate exposure')
    sites = {}
    for row in S.pinned(A,X.PIN,seed):
        rec, = row['records']
        g,s,i = row['galaxy'],rec['site'],row['scene']
        for u,(start,end) in enumerate(('AB','BA')):
            key = g,s,u,i
            d,j,near = coords.pop(key)
            original = archived.pop(key)
            ref, = original['records']
            if [original['digest'],ref['mate']]!=row['digests'][::1 if u==0 else -1]:
                raise ValueError('exposure mismatch')
            arms = [rec['arms'][start+k+start] for k in (start,end)]
            native,other = [np.array(a['scores']) for a in arms]
            np.testing.assert_allclose(native,ref['scores']['full'],rtol=1e-7,atol=1e-7)
            np.testing.assert_array_equal(np.argsort(native),np.argsort(ref['scores']['full']))
            mixed = pool(native,other)
            terms = np.array([a['terms'] for a in arms])
            np.testing.assert_allclose(terms.sum(axis=1),[native,other],rtol=1e-7,atol=1e-7)
            np.testing.assert_allclose(terms.mean(axis=0).sum(axis=0),mixed,rtol=1e-7,atol=1e-7)
            if not i:
                np.testing.assert_array_equal(terms[:,1],np.zeros_like(terms[:,1]))
            site = sites.setdefault((g,s,u),dict(label=f'{g}/{s}',start=start,near=near,
                                    identity=rec['identity'],j=j,d=d,tol=cfg['tolerance']))
            if i in site or site['identity']!=rec['identity'] or (site['near'],site['j'])!=(near,j):
                raise ValueError('mismatched control')
            np.testing.assert_array_equal(d,site['d'])
            site[i] = dict(scores=(native,mixed),signal=(terms[0,1],terms[:,1].mean(axis=0)),other=other)
    if coords or archived or not sites or any(0 not in site or 1 not in site for site in sites.values()):
        raise ValueError('incomplete pairing')
    return list(sites.values())


def evaluate(r):
    j,d,tol = r['j'],r['d'],r['tol']
    summaries = []
    for v,c,signal in zip(r[1]['scores'],r[0]['scores'],r[1]['signal'],strict=True):
        a = W.measure(v,d,j,tol)
        a.update(control=c.max(),direct=signal[j],paired=v[j]-c[j],nearest=a['winners']==[j])
        summaries.append(a)
    return dict(**{k:r[k] for k in ('label','start','near','j')},base=summaries[0],pool=summaries[1])


def screen(rows):
    near = [r for r in rows if r['near']]
    def wins(arm,key):
        return [r[arm][key] for r in near]
    lost = [r['base']['inside'] and not r['pool']['inside'] for r in near]
    raised = [W.I.compare(r['pool']['control'],r['base']['control'])=='+' for r in rows]
    weaker = [[W.I.compare(r['pool'][k],r['base'][k])=='-' for r in near] for k in ('direct','paired')]
    ok = sum(wins('pool','nearest'))>sum(wins('base','nearest')) and not any(map(any,[lost,raised,*weaker]))
    return [wins(a,k) for k in ('nearest','inside') for a in ('base','pool')]+[lost,raised,*weaker],ok


def report(sites):
    rows = list(map(evaluate,sites))
    counts,ok = screen(rows)
    print('# D-391 · Pooling the precision of paired reconstructions\n')
    print('[Protocol](../research/P6_arc_source_pool.md) · [Scores](../../results/p6/s3_arc_anchor_effects_v1.json) · '
          '[Earlier mean-image comparison](P6_arc_paired_regions.md)\n')
    print(f"Development screen **{'pass' if ok else 'fail'}**. Both starts reuse the same mean measurements. "
          f"Radius {sites[0]['tol']} arcsec. All control peaks are checked. Other counts use nearby "
          "injections only. Rank is best at one. This is a local ranking check without an alarm test.\n")
    line('Nearest base','Nearest pool','Inside base','Inside pool','Lost inside','Raised controls','Weaker direct','Weaker paired')
    line('---:',*(['---:']*7))
    line(*map(W.count,counts))
    W.title('All paired views')
    print('Base uses the starting fit. Pool gives equal weight to both complete precision matrices. '
          'The last columns are pool minus base at the nearest trial for the injected term '
          'and injected score minus separately fitted control score. Control change uses moving maxima.\n')
    line('Site','Near','Start','Nearest','Base peak','Pool peak','Base rank','Pool rank',
         'Base arcsec','Pool arcsec','Control change','Direct change','Paired change')
    line('---','---','---',*(['---:']*10))
    for r in rows:
        a,b = r['base'],r['pool']
        line(r['label'],r['near'],r['start'],r['j'],W.ids(a['winners']),W.ids(b['winners']),
             a['rank'],b['rank'],fmt(a['distance']),fmt(b['distance']),
             *[fmt(b[k]-a[k]) for k in ('control','direct','paired')])
    if not ok:
        W.title('Simulation-only upper limit over convex blends')
        print('Best possible minimum margin of the nearest trial against every rival, separately for '
              'each nearby view. Negative rules out a win. A shared rival beats it at both endpoints '
              f'and throughout. Numerical tolerance {EPS:g}. No fitted weight is used.\n')
        line('Site','Start','Best margin','Unique nearest possible','Shared rivals')
        line('---','---','---:','---','---:')
        for site in sites:
            if site['near']:
                best,shared = bound([site[1]['scores'][0],site[1]['other']],site['j'])
                line(site['label'],site['start'],fmt(best),'yes' if best>EPS else 'no' if best < -EPS else 'uncertain',
                     len(shared))


if __name__=='__main__':
    report(observations())
