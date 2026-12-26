"""D-422. Split the change of normalized projections under each covariance switch."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_interaction_report as T

W,R,P = T.W,T.R,T.P
line,table,fmt,ratio = T.line,T.table,T.fmt,T.ratio
SWITCH = 'JSL'
ORDERS = ('Mean','Q first','N first')
SCALES = (1.,.5,2.)


def exposures(draws,code):
    """Keep the pre-normalization direct and selected smooth projections."""
    if len(draws)!=2 or code[0] not in 'CI' or code[1:] not in W.FILTERS:
        raise ValueError('invalid pair')
    q,e = (np.asarray([v['cells'][code[1:]][k] for v in draws],float)
           for k in ('q','energy'))
    if (e.ndim!=2 or e.shape[1]<2 or q.shape!=(2,3,e.shape[1])
            or not np.isfinite(e).all() or not np.isfinite(q).all() or (e<=0).any()):
        raise ValueError('invalid exposure')
    return q[:,[2,'CI'.index(code[0])]],e


def archive():
    # Verify every input through the parent before keeping the raw draws.
    raw,_,_ = W.prepare()
    pairs = {}
    for batch in range(2*len(T.PAIRS)):
        src = W.G.path(batch)
        if W.D.file_sha256(src)!=W.D.B.D.committed_sha(W.PIN,str(src.relative_to(ROOT))):
            raise ValueError('changed projections')
        doc = W.D.read_results(src)
        n = doc['provenance']['config']['pair414']
        for row in doc['results']['rows']:
            rec, = row['records']
            key = rec['site'],n
            x,m = raw.pop(key)
            cells = {}
            for c,k in product(T.CTX,T.SUFFIX):
                code = c+T.SUFFIX[k]
                q,e = exposures(rec['exposures'],code)
                z = q.mean(axis=0)/np.sqrt(e.mean(axis=0))
                R.close(z,[x['H'+code[1:]],m[code]])
                cells[c,k] = q,e
            pairs[key] = cells
    if raw:
        raise ValueError('unused projections')
    return pairs


def split(a,b,scale0=1.,scale1=1.):
    def prepare(pair,s):
        q,e = pair
        if not np.isfinite(s) or s<=0 or (e<=0).any():
            raise ValueError('invalid scale or energy')
        return (q*s).mean(axis=0),1/np.sqrt((e*s*s).mean(axis=0))
    x,u = prepare(a,scale0)
    y,v = prepare(b,scale1)
    first = np.stack([(y-x)*u,y*(v-u)])
    last = np.stack([(y-x)*v,x*(v-u)])
    mean = np.stack([(y-x)*(u+v)/2,(v-u)*(x+y)/2])
    R.close(mean,(first+last)/2)
    out = np.stack([mean,first,last])
    for delta in out:
        R.close(delta.sum(axis=0),y*v-x*u)
    return out


def paths(a,b):
    result = {s:split(a,b,scale1=s) for s in SCALES}
    R.close(result[1.],split(a,b,2.,2.))
    return result


def trace(before,after,effects,j):
    """Rows represent order, factor and component. Reopening is a separate cost."""
    if (before.shape!=after.shape or before.ndim!=2 or before.shape[0]!=2
            or not 0<=j<before.shape[1] or effects.shape!=(3,2,*before.shape)
            or not np.isfinite(effects).all()):
        raise ValueError('bad decomposition')
    for path in effects:
        R.close(path.sum(axis=0),after-before)
    add = np.pad(effects,((0,0),(0,0),(0,0),(0,1)))
    out = {'target':effects[:,:,0,j],'smooth':effects[:,:,1,j]}
    for key,mask in [('direct',np.array([[1],[0]])),('full',np.ones((2,1)))]:
        x,y = before*mask,after*mask
        ids,_ = T.exact_rivals(np.r_[x.sum(axis=0),0.],j)
        fixed = (add[:,:,:,j]-add[:,:,:,ids].mean(axis=-1))*mask.ravel()
        movement = T.movement(x,y,j)
        for path in fixed:
            R.close(path.sum(axis=0),movement[:2])
        out[key] = fixed.sum(axis=-1)
        if key=='full':
            out['fixed h'],out['fixed m'] = fixed.transpose(2,0,1)
        out[key+'_cost'],out[key+'_gap'] = movement[2:]
        R.close(out[key].sum(axis=1)-movement[2],np.full(3,movement[3]))
    return out


def inputs(decompose=paths):
    pairs = archive()
    prepared = {(site,n,c,k):decompose(v[c,'B'],v[c,k])
                for (site,n),v in pairs.items() for c,k in product(T.CTX,SWITCH)}
    rows,data,_ = T.inputs()
    for (site,n,c),d in data.items():
        r, = [v for v in rows if v['site']==site]
        j = r['j']
        d['trace'] = {}
        for k in T.SUFFIX:
            q,e = pairs[site,n][c,k]
            z = q.mean(axis=0)/np.sqrt(e.mean(axis=0))
            R.close(z,d['parts'][k])
            R.P.Q.check_order(z.sum(axis=0),d['modes'][k]['full'])
            R.P.Q.check_order(z[0],d['parts'][k][0])
            if k=='B':
                continue
            for s,effects in prepared.pop((site,n,c,k)).items():
                v = trace(d['parts']['B'],d['parts'][k],effects,j)
                for key,mode in [('direct','direct'),('full',None)]:
                    a,b = [d['modes'][i] for i in ('B',k)]
                    if mode:
                        a,b = a[mode],b[mode]
                    R.close(v[key+'_gap'],b['gap']-a['gap'])
                if k=='J':
                    ref = d['changes']['BJ']
                    R.close([v['full_gap'],v['target'][0].sum(),v['direct_gap']],ref[[3,4,7]])
                d['trace'][k,s] = v
    if prepared:
        raise ValueError('incomplete roster')
    return rows,data

def direction(x,y,labels='QN'):
    if np.isclose(x,y,atol=T.B.TOL,rtol=T.B.TOL):
        return '?'
    return labels[0] if x>y else labels[1]


def pool(rows,data,c,k,s):
    keys = ('target','smooth','direct','fixed h','fixed m','full')
    def values(d):
        v = d['trace'][k,s]
        a = np.stack([v[key] for key in keys])
        return np.concatenate([a,abs(a)],axis=2)
    def seq(r):
        return [data[r['site'],n,c] for n in T.PAIRS]
    avg = R.pooled([(r['galaxy'],[values(d) for d in seq(r)]) for r in rows])
    return dict(zip(keys,avg,strict=True)),[d for r in rows for d in seq(r)]


def down(d,k):
    return T.change_label(d['modes']['B']['target'],d['modes'][k]['target'])=='-'


def headline(rows,data,scales=SCALES,orders=ORDERS,labels='QN'):
    table('Direct halo target','III is primary. Compare each destination to B. '
          'Signed columns sum to the change. Absolute values follow order averaging '
          'within each comparison. Each code reads order mean, first factor first, '
          'second factor first. A stable lead requires all orders and all galaxy '
          'omissions at native scale. Counts use exposure pairs. Driver counts use '
          'only declining targets and the more negative mean contribution. '
          'A question mark denotes an unresolved tie.',
          ['Group','Context','Change','Scale','First','Second','Abs first','Abs second',
           'Leads','Stable','Down','First drives','Second drives','Tied','Clear'])
    details = []
    for group,sub in R.P.Q.strata(rows):
        for c,k in product(T.CTX,SWITCH):
            for scale in scales:
                leads = set()
                for omit in [None,*sorted({r['galaxy'] for r in sub})]:
                    keep = [r for r in sub if r['galaxy']!=omit]
                    stats,seq = pool(keep,data,c,k,scale)
                    target = stats['target']
                    codes = ''.join(direction(*v[2:],labels) for v in target)
                    leads.update(codes)
                    if omit is None:
                        main,lead = target[0],codes
                        declines = [d for d in seq if down(d,k)]
                        drivers = [direction(*(-d['trace'][k,scale]['target'][0]),labels) for d in declines]
                        counts = (ratio(down(d,k) for d in seq),*[drivers.count(v) for v in labels+'?'],
                                  ratio(d['modes'][k]['clear'] for d in seq))
                    if scale==1. or (c=='III' and k=='J'):
                        for name,v in zip(orders,target,strict=True):
                            details.append((group,'none' if omit is None else omit,c,k,scale,name,
                                            *map(fmt,v),direction(*v[2:],labels)))
                stable = W.stable(leads) if scale==1. else 'N/A'
                line(group,c,k,scale,*map(fmt,main),lead,stable,*counts)
    table('Orders and omissions','Drop omits one galaxy. Signed and absolute '
          'direct target effects at native scale, plus primary scale checks.',
          ['Group','Drop','Context','Change','Scale','Order','First','Second',
           'Abs first','Abs second','Lead'])
    for row in details:
        line(*row)


def margins(rows,data):
    table('Where the margin changes','Native scale, order means. Direct uses its '
          'own strongest baseline rival. Full uses one common full rival for halo '
          'and smooth terms. Subtract cost for moving rivals, including zero. '
          'Omissions apply to both groups.',
          ['Group','Drop','Context','Change','Direct first','Direct second','Direct cost',
           'Direct change','Smooth target first','Smooth target second','Full h first',
           'Full h second','Full m first','Full m second','Full cost','Full change'])
    for group,sub in R.P.Q.strata(rows):
        for omit in [None,*sorted({r['galaxy'] for r in sub})]:
            keep = [r for r in sub if r['galaxy']!=omit]
            for c,k in product(T.CTX,SWITCH):
                stats,_ = pool(keep,data,c,k,1.)
                def costs(key):
                    return R.pooled([(r['galaxy'],[[data[r['site'],n,c]['trace'][k,1.][key+a]
                                      for a in ('_cost','_gap')] for n in T.PAIRS]) for r in keep])
                fields = [*stats['direct'][0,:2],*costs('direct'),*stats['smooth'][0,:2],
                          *stats['fixed h'][0,:2],*stats['fixed m'][0,:2],*costs('full')]
                line(group,'none' if omit is None else omit,c,k,*map(fmt,fields))


def margin_paths(rows,data,orders=ORDERS):
    table('Order checks on margins','Native scale. The two effects compare to the '
          'fixed baseline rival. Net includes reopening cost. Down counts actual '
          'gap declines after reopening relative to B. Absolute values measure '
          'magnitude before pooling over pairs and galaxies.',
          ['Group','Context','Change','Map','Order','First','Second','Abs first',
           'Abs second','Net','Down'])
    for group,sub in R.P.Q.strata(rows):
        for c,k in product(T.CTX,SWITCH):
            stats,seq = pool(sub,data,c,k,1.)
            for mode in ('direct','full'):
                def gap(d,i):
                    v = d['modes'][i]
                    return (v if mode=='full' else v['direct'])['gap']
                down_count = ratio(T.change_label(gap(d,'B'),gap(d,k))=='-' for d in seq)
                net = R.pooled([(r['galaxy'],[data[r['site'],n,c]['trace'][k,1.][mode+'_gap']
                                              for n in T.PAIRS]) for r in sub])
                for name,v in zip(orders,stats[mode],strict=True):
                    line(group,c,k,mode,name,*map(fmt,v),fmt(net),down_count)


def details(rows,data):
    table('Original context by pair','Native scale. Target and direct gap use only '
          'halo light. Full gap adds the smooth reconstruction residual. Clear requires '
          'the nearest trial to win and beat the matched no-halo maximum including zero.',
          ['Disk','Nearby','Pair','Change','Target B','Target new','First','Second',
           'Down','Direct gap B','Direct gap new','Full gap B','Full gap new',
           'Control','Clear B','Clear new'])
    for r,n,k in product(rows,T.PAIRS,SWITCH):
        d = data[r['site'],n,'III']
        a,b = d['modes']['B'],d['modes'][k]
        line(r['site'],r['near'],n,k,fmt(a['target']),fmt(b['target']),
             *map(fmt,d['trace'][k,1.]['target'][0]),down(d,k),
             fmt(a['direct']['gap']),fmt(b['direct']['gap']),fmt(a['gap']),fmt(b['gap']),
             fmt(max(0.,d['control'].max())),a['clear'],b['clear'])


def report():
    rows,data = inputs()
    print('# D-422 · Projection or normalization?\n')
    print('[Protocol](../research/P6_arc_lens_scale.md) · [D-421](P6_arc_lens_interaction.md)\n')
    print('Examined development simulations with clean hidden targets. Context gives '
          'prediction, template and measurement term. I uses the injected fit and C '
          'the no-halo fit. From baseline B, S switches the conditional source, L '
          'the lens increment and J both to C. Q (first) is the weighted projection. '
          'N (second) is inverse template norm. Scale multiplies the destination '
          'template across both exposures. Only unit scale is native. Scores are '
          'unchanged by these checks. Average pairs per disk, disks per galaxy and '
          'galaxies equally. Clear requires a nearest win above zero and control.\n')
    details(rows,data)
    headline(rows,data)
    margins(rows,data)
    margin_paths(rows,data)


if __name__=='__main__':
    report()
