"""D-386. Allocate the D-385 weight effect across conditional covariance blocks."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_anchor_covariance as X, s3_arc_anchor_effects_report as R

A,D,W = X.A,X.D,R.W
BLOCKS = X.C.BLOCKS
CONTEXTS = X.CONTEXTS


def decompose(cells, parent):
    """Allocate signed changes first. Squared magnitudes never enter the allocation."""
    by_context = {}
    for k,v in cells.items():
        o,t = k
        for u in 'AB':
            np.testing.assert_allclose(v[u*3],parent[o+u+t],rtol=1e-7,atol=1e-7)
        f = R.allocation(v)
        rev = {code.translate(str.maketrans('AB','BA')):val for code,val in v.items()}
        np.testing.assert_allclose(-R.allocation(rev),f,rtol=1e-8,atol=1e-9)
        np.testing.assert_allclose(f.sum(axis=0),v['BBB']-v['AAA'],rtol=1e-8,atol=1e-9)
        by_context[k] = f
    nested = np.tensordot(X.WEIGHTS,np.stack([by_context[k] for k in CONTEXTS]),axes=1)
    original = R.allocation(parent)[A.FACTORS.index('C')]
    np.testing.assert_allclose(nested.sum(axis=0),original,rtol=1e-7,atol=2e-7)
    np.testing.assert_allclose(R.contrasts(nested).sum(axis=0),R.contrasts(original),rtol=1e-7,atol=4e-7)
    return nested,by_context


def analyze(z,ref,d,j,tol,scene):
    maps = z['maps']
    if set(maps)!=set(CONTEXTS) or any(set(v)!=set(A.ARMS) for v in maps.values()):
        raise ValueError('incomplete crossing')
    scores = {k:{c:np.asarray(m['scores']) for c,m in cells.items()} for k,cells in maps.items()}
    parent = {k:np.asarray(v['scores']) for k,v in ref['arms'].items()}
    for key,cells in maps.items():
        for code,m in cells.items():
            signed = np.asarray(m['terms'])
            if (signed.shape!=(len(A.TERMS),len(d)) or not np.isfinite(signed).all()
                    or np.any(signed[-1]>0) or not np.isfinite(m['scores']).all()):
                raise ValueError('invalid signed data')
            if not scene:
                np.testing.assert_array_equal(signed[1],np.zeros_like(d))
            np.testing.assert_allclose(signed.sum(axis=0),m['scores'],rtol=1e-7,atol=1e-7)
        for u in 'AB':
            old,new = parent[key[0]+u+key[1]],scores[key][u*3]
            if W.peaks(old,range(len(d)))!=W.peaks(new,range(len(d))):
                raise ValueError('changed winner')
            if scene:
                for field in ('winners','rank','rivals','inside'):
                    if W.measure(new,d,j,tol)[field]!=W.measure(old,d,j,tol)[field]:
                        raise ValueError('changed ranking')
    nested,local = decompose(scores,parent)
    signed = []
    for i in range(len(A.TERMS)):
        cells = {k:{c:np.asarray(m['terms'][i]) for c,m in v.items()} for k,v in maps.items()}
        baseline = {k:np.asarray(v['terms'][i]) for k,v in ref['arms'].items()}
        signed.append(decompose(cells,baseline)[0])
    np.testing.assert_allclose(np.sum(signed,axis=0),nested,rtol=1e-7,atol=1e-7)
    out = dict(nested=nested,local=local,signed=np.stack(signed),gap=None,region=None,
               scores=scores,condition=max(z['conditions'].values()),error=z['inverse_error'])
    a,b = [W.peaks(parent[u*3],range(len(d))) for u in 'AB']
    if len(a)==len(b)==1 and a!=b:
        x,y = a[0],b[0]
        out['gap'] = (x,y,nested[:,y]-nested[:,x],out['signed'][:,:,y]-out['signed'][:,:,x])
    if scene:
        keep = d<=tol
        if keep.any() and not keep.all():
            def regional(v):
                return np.array([max(v[keep])-max(v[~keep])])
            inside = {k:{c:regional(v) for c,v in vs.items()} for k,vs in scores.items()}
            base = {k:regional(v) for k,v in parent.items()}
            out['region'] = decompose(inside,base)[0][:,0]
    else:
        # Maxima can move between indices. Recompute the maximum in every cell.
        peaks = {k:{c:np.array([max(v)]) for c,v in vs.items()} for k,vs in scores.items()}
        out['peak'] = decompose(peaks,{k:np.array([max(v)]) for k,v in parent.items()})[0][:,0]
    return out


def read():
    plan,jobs,seed = X.inputs()
    doc = D.read_results(X.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,X.__file__,seed)!=plan:
        raise ValueError('invalid D-386 archive')
    cfg,other,prior = R.J.load()
    if seed!=other:
        raise ValueError('incompatible seeds')
    coords = {tuple(key[:4]):(d,j,near) for key,m,d,j,near in prior if key[-1]==0}
    tol = cfg['tolerance']
    pairs = {}
    for row,(pair,old) in zip(doc['results']['rows'],jobs,strict=True):
        z, = row['records']
        ref, = old['records']
        if (any(row[k]!=old[k] for k in ('galaxy','scene','digests'))
                or any(z[k]!=ref[k] for k in ('site','mean','identity'))
                or set(z['conditions'])!=set(A.ARMS) or len(z['blocks'])!=2):
            raise ValueError('identity or block metadata changed')
        g,site,scene = row['galaxy'],z['site'],row['scene']
        for u,(job,prior_row) in enumerate(pair):
            if A.B.A.key(job)!=(g,site,scene,u) or prior_row['digest']!=row['digests'][u]:
                raise ValueError('wrong anchor')
            d,j,near = coords.pop((g,site,u,scene))
            task,_,records = job[0][0]
            grid = np.asarray(records[-1]['grid'])
            if A.digest(grid)!=z['identity']['grid']:
                raise ValueError('changed grid')
            np.testing.assert_allclose(np.linalg.norm(grid-task[1]['position'],axis=1),d)
            if u:
                np.testing.assert_array_equal(d,d0)
            d0 = d
        group = pairs.setdefault((g,site),dict(near=near,identity=z['identity'],d=d))
        if z['identity']!=group['identity'] or near!=group['near'] or scene in group:
            raise ValueError('inconsistent control')
        np.testing.assert_array_equal(d,group['d'])
        group[scene] = analyze(z,ref,d,j,tol,scene)
    if coords or not all(0 in x and 1 in x for x in pairs.values()):
        raise ValueError('unmatched scene')
    return pairs,tol


def report(pairs,tol):
    line,fmt,count,ids = W.line,W.fmt,W.count,W.ids
    rows = [(f'{g}/{s}',r['near'],'Injected' if i else 'Control',r[i])
            for (g,s),r in pairs.items() for i in (1,0)]
    near = [x for x in rows if x[1]]
    def values(a):
        return [fmt(v) for v in a]

    print('# D-386 · Where do the differences in fitted weights come from?\n')
    print('[Protocol](../research/P6_arc_anchor_covariance.md) · [Archive](../../results/p6/s3_arc_anchor_covariance_v1.json) · '
          '[Parent](P6_arc_anchor_effects.md)\n')
    print(f'{len(pairs)} sites, {len(near)//2} nearby from {len(set(g for (g,s),r in pairs.items() if r["near"]))} '
          f'development galaxies. Radius {tol} arcsec. M is fitted held-pixel variance, S source-light '
          'uncertainty at fixed geometry, L the extra covariance from the lens correction. '
          'Each comparison fixes the mean image. Hybrid scores are numerical interventions.\n')
    print('## Nearby sites · largest contribution across all trial pairs\n')
    print('Nested allocates D-385’s weighting effect. AA and BB keep both the exterior predictor '
          'and the raw template at the named fit. A tie counts toward no single lead.\n')
    line('Scene','Context','M leads','S leads','L leads')
    line('---','---','---:','---:','---:')
    for kind in ('Injected','Control'):
        for code in ('Nested',*CONTEXTS):
            leads = [R.leading(R.rms(r['nested'] if code=='Nested' else r['local'][code]),BLOCKS)
                     for label,_,name,r in near if name==kind]
            line(kind,code,*(count([v==k for v in leads]) for k in BLOCKS))
    W.title('Signed contributions to changes of preferred location')
    print('For unique reversals, subtract A winner score from B winner score. '
          'Positive values favor B’s winner. C is the D-385 weighting part of the shift. '
          'Its signed M, S and L contributions sum to C. Smooth and signal columns isolate '
          'the indicated input term within each block. Noise and energy terms are also in C.\n')
    line('Site','Scene','A winner','B winner','C','M','S','L','Smooth M','Smooth S','Smooth L','Signal M','Signal S','Signal L')
    line('---','---',*(['---:']*12))
    for label,_,kind,r in rows:
        if r['gap'] is not None:
            x,y,v,signed = r['gap']
            line(label,kind,x,y,fmt(v.sum()),*values(v),*values(signed[0]),*values(signed[1]))
    W.title('Descriptive check · changing S alone from the A fit')
    print('Freeze A prediction and template. Compare the two original winners and separately '
          're-rank the whole grid. Gaps are B winner minus A winner. Only nearby injections '
          'with distinct unique winners enter this check.\n')
    line('Site','A winner','B winner','A gap','Gap after S swap','Full-grid winner after S swap')
    line('---',*(['---:']*5))
    for label,_,name,r in near:
        if name=='Injected' and r['gap'] is not None:
            x,y,_,_ = r['gap']
            base,swap = (r['scores']['AA'][k] for k in ('AAA','ABA'))
            line(label,x,y,fmt(base[y]-base[x]),fmt(swap[y]-swap[x]),ids(W.peaks(swap,range(len(swap)))))
    W.title('Regional gap and no-halo maximum')
    print('For injections use best inside minus best outside. Positive favors inside. '
          'N/A means a region has no trial. For controls use maximum score. '
          'Recompute winning indices in every switch. No alarm cutoff.\n')
    line('Site','Scene','C','M','S','L')
    line('---','---',*(['---:']*4))
    for label,_,kind,r in rows:
        v = r.get('peak',r['region'])
        if v is None:
            line(label,kind,*(['N/A']*4))
        else:
            line(label,kind,fmt(v.sum()),*values(v))
    W.title('All-pair magnitudes')
    print('Root mean square score contrasts over unordered trial pairs. '
          'Average signed effects over contexts before computing magnitudes. '
          'These magnitudes do not add. C is the magnitude of the summed effect.\n')
    line('Site','Nearby','Scene','C','M','S','L','AA M','AA S','AA L','BB M','BB S','BB L')
    line('---','---','---',*(['---:']*10))
    for label,nearby,kind,r in rows:
        line(label,nearby,kind,fmt(R.rms(r['nested'].sum(axis=0))),*values(R.rms(r['nested'])),
             *values(R.rms(r['local']['AA'])),*values(R.rms(r['local']['BB'])))
    W.title('Winners when switching each covariance block')
    print('OT fixes prediction and template. The three column letters indicate the origins of '
          'M, S and L. Read AA from left to right and BB from right to left to start from the original fits. '
          'Mixed OT contexts and all signed terms are in the archive. Ties list all indices.\n')
    line('Site','Scene','OT',*A.ARMS)
    line('---','---','---',*(['---:']*len(A.ARMS)))
    for label,_,kind,r in rows:
        for code in ('AA','BB'):
            cells = r['scores'][code]
            line(label,kind,code,*(ids(W.peaks(cells[k],range(len(cells[k])))) for k in A.ARMS))
    print(f'\nLargest total covariance condition number {fmt(max(r["condition"] for *_,r in rows))}. '
          f'Largest absolute inverse-identity discrepancy {fmt(max(r["error"] for *_,r in rows))}. '
          'Repeated views, controls and contexts share information. No blind detection test.')


if __name__=='__main__':
    report(*read())
