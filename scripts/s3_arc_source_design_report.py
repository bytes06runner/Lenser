"""Read D-387. Allocate the design and precision switches at the original sites."""
import argparse
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_source_design as Y, s3_arc_anchor_covariance_report as P

R, W, D, X = P.R, P.W, Y.D, Y.X
STATES = X.CONTEXTS
line, fmt, ids = W.line, W.fmt, W.ids


def split(v, order=None):
    """Four corners ordered AA AB BA BB. order=0 applies the left factor first."""
    a, right, left, b = v
    paths = np.array([[left-a, b-left], [b-right, right-a]])
    return paths.mean(axis=0) if order is None else paths[order]


def average(v):
    return np.tensordot(X.WEIGHTS, np.stack(v), axes=1)


def allocate(table, follow=False, order=None):
    contexts = {}
    for ot in STATES:
        rows = []
        for m, l in STATES:
            def value(g, p, w):
                return table[ot][m+g+p+w+l]
            if follow:
                # Design is applied either before or after the exterior W switch.
                effects = [split([value(g,p,w) for g,p in STATES], order=order) for w in 'AB']
                rows.append(np.mean(effects, axis=0))
            else:
                rows.append(split([value(g,g,w) for g,w in STATES], order=order))
        contexts[ot] = average(rows)
    return average(list(contexts.values())), contexts


def verify(table, expected, follow):
    effect, local = allocate(table, follow)
    design, contexts = allocate(table)
    np.testing.assert_allclose(design.sum(axis=0), expected, rtol=1e-7, atol=2e-7)
    for k in STATES:
        parent = {m+u+l: np.atleast_1d(table[k][m+u*3+l]) for m,u,l in Y.A.ARMS}
        np.testing.assert_allclose(contexts[k].sum(axis=0), R.allocation(parent)[1],
                                   rtol=1e-7, atol=2e-7)
        if follow:
            np.testing.assert_allclose(local[k].sum(axis=0), contexts[k][0], rtol=1e-7, atol=2e-7)
    target = design[0] if follow else expected
    np.testing.assert_allclose(effect.sum(axis=0), target, rtol=1e-7, atol=2e-7)
    if np.ndim(target):
        np.testing.assert_allclose(R.contrasts(effect).sum(axis=0), R.contrasts(target),
                                   rtol=1e-7, atol=4e-7)
    flip = str.maketrans('AB','BA')
    reverse = {k.translate(flip): {j.translate(flip):v for j,v in c.items()}
               for k,c in table.items()}
    np.testing.assert_allclose(allocate(reverse,follow)[0], -effect, rtol=1e-7, atol=1e-7)
    orders = [allocate(table, follow, i)[0] for i in range(2)]
    for part in orders:
        np.testing.assert_allclose(part.sum(axis=0), target, rtol=1e-7, atol=2e-7)
    return effect, local, orders


def analyze(z, parent, d, tol, scene, follow):
    cells = z['maps']
    if (set(cells)!=set(STATES) or any(set(v)!=set(Y.CODES) for v in cells.values())
            or set(z['conditions'])!=set(Y.CODES) or set(z['errors'])!=set(Y.A.ARMS)):
        raise ValueError('incomplete crossing')
    def transform(fn):
        return {k:{code:fn(rec) for code,rec in block.items()} for k,block in cells.items()}
    scores = transform(lambda rec: np.asarray(rec['scores']))
    for k, block in cells.items():
        for code, rec in block.items():
            v, terms = scores[k][code], np.asarray(rec['terms'])
            if (terms.shape!=(4,len(d)) or v.shape!=(len(d),) or not np.isfinite(terms).all()
                    or not np.isfinite(v).all() or np.any(terms[3]>0)):
                raise ValueError('bad data')
            np.testing.assert_allclose(terms.sum(axis=0), v, rtol=1e-7, atol=1e-7)
            if not scene:
                np.testing.assert_array_equal(terms[1], np.zeros_like(v))
            m,g,p,w,l = code
            if g==p==w:
                old = parent['scores'][k][m+g+l]
                np.testing.assert_allclose(v, old, rtol=1e-7, atol=1e-7)
                np.testing.assert_array_equal(np.argsort(v),np.argsort(old))
                if W.peaks(v,range(len(d))) != W.peaks(old,range(len(d))):
                    raise ValueError('winner set changed')
                if scene:
                    before,after = (W.measure(q,d,int(d.argmin()),tol) for q in (old,v))
                    if any(before[f]!=after[f] for f in ('winners','rank','rivals','inside')):
                        raise ValueError('location ranking changed')
    effect, local, orders = verify(scores, parent['nested'][1], follow)
    for k,v in allocate(scores)[1].items():
        np.testing.assert_allclose(v.sum(axis=0), parent['local'][k][1], rtol=1e-7, atol=2e-7)
    signed = np.stack([verify(transform(lambda r:np.array(r['terms'][i])),
                               parent['signed'][i,1],follow)[0] for i in range(4)])
    np.testing.assert_allclose(signed.sum(axis=0), effect, rtol=1e-7, atol=2e-7)
    keep = d <= tol
    region = None
    if not scene or (keep.any() and not keep.all()):
        def measurement(r):
            v = np.asarray(r['scores'])
            return v[keep].max()-v[~keep].max() if scene else v.max()
        expected = parent['region' if scene else 'peak'][1]
        region = verify(transform(measurement), expected, follow)[0]
    return dict(effect=effect, local=local, orders=orders, signed=signed, region=region,
                scores=scores, gap=parent['gap'], fits=z['fits'], error=max(z['errors'].values()),
                condition=max(z['conditions'].values()))


def eligible(rows):
    leads = [W.peaks(R.rms(rec['effect']),range(2)) for _,near,scene,rec in rows
             if near and scene=='Injected']
    return bool(leads) and all(v==[0] for v in leads)


def pinned(module, pin, seed):
    path = module.PATH
    doc = D.read_results(path)
    if (not doc['results']['complete'] or D.file_sha256(path) !=
            D.B.D.committed_sha(pin, str(path.relative_to(ROOT)))):
        raise ValueError('changed archive')
    D.B.D.archive(doc,module.__file__,seed)
    return doc['results']['rows']


def read(follow):
    # Reuse verified development coordinates without loading the original images.
    cfg, seed, prior = R.J.load()
    tol = cfg['tolerance']
    coords = {tuple(k[:4]):(d,j,near) for k,_,d,j,near in prior if k[-1]==0}
    latest = pinned(Y,'e883fbcf070657cd6922afc922df2666012a0106',seed)
    previous = pinned(X,Y.PIN,seed)
    base = pinned(Y.A,X.PIN,seed)
    rows, primary = [], []
    for row, old, original in zip(latest,previous,base,strict=True):
        z, = row['records']
        ref, = old['records']
        end, = original['records']
        if (any(row[k]!=old[k] or row[k]!=original[k] for k in ('galaxy','scene','digests'))
                or any(z[k]!=ref[k] or z[k]!=end[k] for k in ('site','mean','identity'))
                or z['fits'][0]['axes']!=z['fits'][1]['axes']):
            raise ValueError('identity mismatch')
        g,s,i = row['galaxy'],z['site'],row['scene']
        d,j,near = coords.pop((g,s,0,i))
        other,index,flag = coords.pop((g,s,1,i))
        np.testing.assert_array_equal(d,other)
        if index!=j or flag!=near:
            raise ValueError('different trial definitions')
        parent = P.analyze(ref,end,d,j,tol,i)
        rec = analyze(z,parent,d,tol,i,follow)
        if follow:
            primary.append((g,near,'Injected' if i else 'Control',
                            dict(effect=allocate(rec['scores'])[0])))
        rows.append((f'{g}/{s}',near,'Injected' if i else 'Control',rec))
    if coords:
        raise ValueError('unmatched development grid')
    if follow and not eligible(primary):
        raise ValueError('design did not lead consistently')
    return rows, tol


def report(rows,tol,follow):
    a,b = ('Geometry','Peak') if follow else ('Design','Precision')
    near = [r for r in rows if r[1]]
    if follow:
        print('# D-388 · Ray mapping or brightness scale?\n')
        print('Geometry changes both ray designs together, including fitted translations on the finite '
              'source lattice. Peak changes the exterior normalization at fixed geometry. '
              'Average within each design switch of [D-387](P6_arc_source_design.md).\n')
    else:
        print('# D-387 · Source design or exterior pixel precision?\n')
        print('Design moves the blurred source map and its peak scale together. Precision '
              'changes the fitted inverse variance of the exterior pixels. Together these '
              'allocate the [D-386](P6_arc_anchor_covariance.md) source term.\n')
    print('[Plan](../research/P6_arc_source_design.md) · [Scores](../../results/p6/s3_arc_source_design_v1.json)\n')
    print(f'{len(rows)//2} sites, {len(near)//2} nearby on {len(set(k.split("/")[0] for k,*_ in near))} '
          f'development galaxies. Matched control images have no injection. Radius {tol} arcsec. '
          'Repeated simulated measurements. No alarm test or detector selection.\n')
    print('## Nearby sites\n')
    print('Count the largest RMS effect on pairwise score differences. Average signed effects '
          'before taking magnitudes. The two orders refer to the innermost switch only. '
          'OT fixes the exterior predictor and raw trial pattern.\n')
    line('Scene','Comparison',a+' leads',b+' leads','Tied')
    line('---','---','---:','---:','---:')
    for kind in ('Injected','Control'):
        for name in ['Nested',a+' first',b+' first',*STATES]:
            leads = []
            for label,_,scene,r in near:
                if kind!=scene:
                    continue
                v = (r['effect'] if name=='Nested' else r['local'][name] if name in STATES
                     else r['orders'][int(name==b+' first')])
                leads.append(W.peaks(R.rms(v),range(2)))
            line(kind,name,*(W.count([k==x for k in leads]) for x in ([0],[1],[0,1])))
    W.title('All sites and moving extrema')
    print('RMS over trial pairs and over the injected signal term alone. Magnitudes do not add. '
          'Last columns give signed changes in best inside minus best outside for injections '
          'or maximum for controls. Undefined regions are N/A.\n')
    line('Site','Nearby','Scene',a,b,'Signal '+a,'Signal '+b,'Extremum '+a,'Extremum '+b)
    line('---','---','---',*(['---:']*6))
    for label,n,scene,r in rows:
        reg = [None,None] if r['region'] is None else r['region']
        line(label,n,scene,*map(fmt,[*R.rms(r['effect']),*R.rms(r['signed'][1]),*reg]))
    W.title('Sensitivity to switch order')
    line('Site','Scene',a+' first · '+a,a+' first · '+b,b+' first · '+a,b+' first · '+b)
    line('---','---',*(['---:']*4))
    for label,_,kind,r in rows:
        line(label,kind,*map(fmt,np.concatenate([R.rms(x) for x in r['orders']])))
    W.title('Fixed winner contrasts')
    print('Only distinct original winners. Positive favors B’s winner over A’s. '
          'Columns include the total signed effects and their smooth and injected terms.\n')
    line('Site','Scene','A','B',a,b,'Smooth '+a,'Smooth '+b,'Signal '+a,'Signal '+b)
    line('---','---',*(['---:']*8))
    for label,_,scene,r in rows:
        if r['gap'] is not None:
            i,j = r['gap'][:2]
            v = np.vstack([r['effect'],*r['signed'][:2]])
            line(label,scene,i,j,*map(fmt,v[:,j]-v[:,i]))
    W.title('Full-grid winners from each original fit')
    print('Keep O,T,M,L fixed at the starting fit. Each column exchanges only the named inputs '
          'inside source uncertainty with the opposite exposure. Ties list all grid indices.\n')
    line('Site','Scene','Start','Original',a,b,'Both')
    line('---','---','---',*(['---:']*4))
    for label,_,scene,r in rows:
        for start,end in ('AB','BA'):
            changes = [end+start*2,start+end+start,end*2+start] if follow else [end*2+start,start*2+end,end*3]
            values = [r['scores'][start*2][start+k+start] for k in [start*3,*changes]]
            line(label,scene,start,*(ids(W.peaks(v,range(len(v)))) for v in values))
    if follow:
        W.title('Exterior normalization')
        print('Peak in counts. Ratio of effective prior precisions B over A in count units.\n')
        line('Site','Scene','Peak A','Peak B','Prior ratio')
        line('---','---','---:','---:','---:')
        for label,_,scene,r in rows:
            x,y = [v['peak'] for v in r['fits']]
            line(label,scene,fmt(x),fmt(y),fmt((x/y)**2))
    print(f'\nMaximum count-coordinate covariance discrepancy {fmt(max(r["error"] for *_,r in rows))}. '
          f'Maximum total condition number {fmt(max(r["condition"] for *_,r in rows))}. '
          'All signed score terms and mixed contexts are retained in the archive.')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--split-design',action='store_true')
    follow = parser.parse_args().split_design
    report(*read(follow),follow)
