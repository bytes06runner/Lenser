"""D-414. Symmetric attribution of the paired loss at the D-413 trial grid."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_cross as C, s3_arc_lens_repeat_report as L

A, D, P = C.A, C.D, L.P
fmt, line, table = L.fmt, L.line, L.table
PIN = '25fb6ca12f3c4b6376e84c394e3993fab11681fa'
PRODUCER = '27bd5a0f692794ded796ad63babc51d68ccf6a5c'
NAMES = ('J', 'S', 'D')


def close(x,y):
    np.testing.assert_allclose(x,y,rtol=1e-10,atol=1e-10,equal_nan=False)


def read():
    """Verify both parents, every row and every keyed projection before attribution."""
    rows = A.records()
    _, seed, _ = P.V.R.X.S.R.J.load()
    lookup = {r['site']:r for r in rows}
    for r in rows:
        r['cross'] = {}
    for batch in range(2*len(C.PAIRS)):
        path = C.path(batch)
        if D.file_sha256(path) != D.B.D.committed_sha(PIN,str(path.relative_to(ROOT))):
            raise ValueError('changed cross archive')
        doc = D.read_results(path)
        cfg = D.B.D.archive(doc,C.__file__,seed)
        part = batch//len(C.PAIRS)
        old,parent = P.archive(part,cfg['noise'],seed)
        parent.update(part=part,parent407=D.file_sha256(C.X.path(part)), steps411=list(C.U.STEPS))
        if (cfg!=dict(parent,**C.additions(batch)) or not doc['results']['complete']
                or doc['provenance']['git_commit']!=PRODUCER):
            raise ValueError('changed replay')
        name = cfg['pair414']
        controls = [a for a in old if a['scene']==0]
        for row,ref in zip(doc['results']['rows'],controls,strict=True):
            z, = row['records']
            ctrl, = ref['records']
            site = f"{ref['galaxy']}/{ctrl['site']}"
            r = lookup[site]
            if (name in r['cross'] or site != z['site'] or row['galaxy'] != ref['galaxy']
                    or any(z[k]!=ctrl[k] for k in ('identity','smooth'))):
                raise ValueError('wrong disk')
            for k,(record,stream) in enumerate(zip(z['exposures'],ctrl['streams'][name],strict=True)):
                if (any(record[v]!=stream[v] for v in ('key','normals'))
                        or len(record['filters'])!=len(r['fits'])):
                    raise ValueError('changed pairing')
                for i, cell in enumerate(record['filters']):
                    C.validate(cell,i,r['fits'][i][name][k])
            r['cross'][name] = z['exposures']
    if any(set(r['cross'])!=set(C.PAIRS) for r in rows):
        raise ValueError('missing pair')
    return rows


def split(m):
    """Rows supply prediction, columns supply the complete filter."""
    if m.shape[:2] != (2,2) or not np.isfinite(m).all():
        raise ValueError('invalid crossed matrix')
    cc, ci, ic, ii = m[0,0], m[0,1], m[1,0], m[1,1]
    p0,p1 = ic-cc, ii-ci
    f0,f1 = ci-cc, ii-ic
    p,f = (p0+p1)/2, (f0+f1)/2
    interaction = p1-p0
    for v in (p0+f1, f0+p1, p+f):
        close(v,ii-cc)
    close(interaction,f1-f0)
    return np.stack([p,f,interaction,p0,f1,f0,p1])


def average(records):
    """Return projections [method, prediction including direct light, filter, trial]."""
    def combine(seq):
        values = []
        for method in C.METHODS:
            filters = []
            for i in (0,1):
                cells = [v['filters'][i][method] for v in seq]
                q,e = (np.asarray([c[k] for c in cells]) for k in ('q','energy'))
                if (e.ndim!=2 or len(e)!=2 or q.shape!=(len(e),3,e.shape[1])
                        or (e<=0).any() or not np.isfinite(e).all() or not np.isfinite(q).all()):
                    raise ValueError('invalid normalization')
                filters.append(q.mean(axis=0)/np.sqrt(e.mean(axis=0)))
            values.append(np.stack(filters,axis=1))
        return np.stack(values)
    out = combine(records)
    np.testing.assert_array_equal(out,combine(records[::-1]))
    return np.stack([*out,out[1]-out[0]])


def replay(r):
    # D-413 X on the first pair takes its change from the opposite pair.
    old = [L.replay(fit) for fit in r['fits']]
    pairs = []
    for i,name in enumerate(C.PAIRS):
        values = average(r['cross'][name])
        smooth,direct = values[:,:2],values[:,2,1]
        control = smooth[:,0,0]
        full = smooth[:,1,1]+direct
        for m in (0,1):
            for new,ref in zip((control[m],full[m]),old,strict=True):
                P.Q.check_order(new,ref['scores'][i,m])
            P.S.close(direct[m],old[1]['direct'][i,m])
        components = np.stack([split(x) for x in smooth])
        close(components[1]-components[0],components[2])
        lift = full-control
        close(components[:,0]+components[:,1]+direct,lift)
        close(lift[1]-lift[0],lift[2])
        base,inject = (z['scores'][1-i] for z in old)
        P.S.close(lift[2],(inject[2]-base[2])-(inject[0]-base[0]))
        j = r['j']
        def gaps(v):
            return v[j]-max(0.,np.delete(v,j).max())
        checks = []
        for c,x in [(control[0],full[0]),(control[1],full[1]),
                    (base[0]+control[2],inject[0]+full[2])]:
            checks.append((P.code(c),max(0.,c.max()),P.code(x),gaps(x)))
        P.Q.check_order(base[0]+control[2],base[2])
        P.Q.check_order(inject[0]+full[2],inject[2])
        pairs.append(dict(terms=components,direct=direct,lift=lift,checks=checks))
    return pairs

def stats(pair, j, m):
    a = pair['terms'][m]
    p,f,h,p0,f1,f0,p1 = a[:,j]
    return np.r_[p,f,h,pair['direct'][m,j],pair['lift'][m,j],
                 abs(p),abs(f),abs(h),np.abs(a[:2]).mean(axis=1),
                 abs(p0),abs(f1),abs(p1),abs(f0)]


def pooled(items):
    groups = {}
    for galaxy,values in items:
        groups.setdefault(galaxy,[]).append(np.mean(values,axis=0))
    if not groups:
        raise ValueError('empty group')
    return np.mean([np.mean(v,axis=0) for v in groups.values()],axis=0)


def larger(p,f):
    if np.isclose(p,f,atol=1e-7,rtol=1e-7):
        return 'unresolved'
    return 'prediction' if p>f else 'filter'


def report(rows):
    data = {r['site']:replay(r) for r in rows}
    print('# D-414 · Why does the matched advantage change?\n')
    print('[Protocol](../research/P6_arc_lens_cross.md) · [D-413](P6_arc_lens_repeat.md) · '
          '[Input replay](../../scripts/s3_arc_lens_cross.py)\n')
    print('Selected development patches with common clean hidden light. J uses joint transfer. '
          'S drops lens transfer. D = S − J. Read D for the change in paired advantage. '
          'Pair A supplies the change used by X on B and vice versa. No threshold or new detector.\n')
    table('Nearest-trial attribution', 'Signed prediction P, filter F and direct halo H sum to '
          'the paired lift. Interaction is already shared between P and F. Absolute columns '
          'use magnitudes before averaging. Average pairs within disk, disks within galaxy '
          'and galaxies equally. Grid columns average absolute effects across all trials. '
          'Omissions drop an entire galaxy.',
          ['Group','Omit','Map','P','F','H','Lift','Interaction','Abs P','Abs F',
           'Abs interaction','Grid P','Grid F','Larger at nearest'])
    order = []
    decisions = []
    for group,sub in P.Q.strata(rows):
        for m,label in enumerate(NAMES):
            winners = []
            for omit in [None,*sorted({r['galaxy'] for r in sub})]:
                items = [(r['galaxy'],[stats(v,r['j'],m) for v in data[r['site']]])
                         for r in sub if r['galaxy']!=omit]
                x = pooled(items)
                winner = larger(x[5],x[6])
                winners.append(winner)
                line(group,omit or 'None',label,*(fmt(x[i]) for i in (0,1,3,4,2,5,6,7,8,9)),winner)
                if m==2:
                    order.append((group,omit or 'None',*x[10:]))
            if len(set(winners))==1 and winners[0]!='unresolved':
                verdict = winners[0]
            else:
                verdict = 'no consistent winner'
            decisions.append((group,label,verdict))
    table('Omission check', 'Larger mean magnitude at the nearest trial in every omission '
          'and in the group. This is descriptive and does not require every disk to agree.',
          ['Group','Map','Result'])
    for row in decisions:
        line(*row)
    table('Switch order for D', 'Mean absolute prediction contribution minus mean absolute '
          'filter contribution at the nearest trial, before averaging paths. Positive '
          'favours prediction. Negative favours filter. Values close to zero are unresolved.',
          ['Group','Omit','Prediction first','Larger','Filter first','Larger'])
    for group,omit,p0,f1,p1,f0 in order:
        line(group,omit,fmt(p0-f1),larger(p0,f1),fmt(p1-f0),larger(p1,f0))
    table('Each target', 'P then F and F then P are two paths between the same endpoints. '
          'Each path sums to the smooth part of lift. Direct uses the injected filter. '
          'Trial indices start at zero.',
          ['Site','Nearby','Pair','Trial','Map','P','F','Direct','Lift','Interaction',
           'P first','F second','F first','P second'])
    for r in rows:
        j = r['j']
        for name,v in zip(C.PAIRS,data[r['site']],strict=True):
            for m, label in enumerate(NAMES):
                p,f,h,*order_terms = v['terms'][m,:,j]
                line(r['site'],r['near'],name,j,label,
                     *(fmt(x) for x in (p,f,v['direct'][m,j],v['lift'][m,j],h,*order_terms)))
    table('Reconstructed endpoints', 'X uses the other pair’s change. Its label here is the '
          'receiving pair. The gap compares the nearest trial with the strongest competitor '
          'including zero. None means no positive leader. A control has no halo location.',
          ['Site','Pair','Map','Control leader','Control max','Injection leader','Nearest gap'])
    for r in rows:
        pairs = data[r['site']]
        for i,name in enumerate(C.PAIRS):
            for m,label in enumerate(L.MAPS):
                c,top,w,gap = pairs[1-i if m==2 else i]['checks'][m]
                line(r['site'],name,label,c,fmt(top),w,fmt(gap))


if __name__=='__main__':
    report(read())
