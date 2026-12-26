"""D-420. Replay joint-filter endpoints and attribute location changes to M, S and L."""
from itertools import combinations, permutations
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_blocks as G

P,D = G.P,G.D
R,F,B = P.R,P.F,P.B
fmt,ratio,line,table = P.fmt,P.ratio,P.line,P.table
PIN = '88d3d45dcef05637e15ecef102eb8e6aa4d3bda3'
PRODUCER = '4fb48be2f14376f1ab4094c642fd206c1d14f463'
BLOCKS = ''.join(G.A.BLOCKS)
ORDERS = tuple(map(''.join,permutations(BLOCKS)))
CONTEXT = tuple(p+t for p in 'ICH' for t in 'IC')
FILTERS = tuple(t+b for t in 'IC' for b in G.CODES)
CODES = tuple(c+b for c in CONTEXT for b in G.CODES)


def maps(draws):
    if len(draws)!=2 or any(set(d['cells'])!=set(FILTERS) for d in draws):
        raise ValueError('incomplete grid')
    q,e = (np.array([[d['cells'][k][field] for k in FILTERS] for d in draws])
           for field in ('q','energy'))
    if (e.ndim!=3 or e.shape[-1]<2 or q.shape!=(*e.shape[:2],3,e.shape[-1])
            or not np.isfinite(q).all() or not np.isfinite(e).all() or (e<=0).any()):
        raise ValueError('invalid projection')
    def normalize(q,e):
        return q.mean(axis=0)/np.sqrt(e.mean(axis=0))[:,None,:]
    z = normalize(q,e)
    np.testing.assert_array_equal(z,normalize(q[::-1],e[::-1]))
    x,m = {},{}
    for key,(c,i,h) in zip(FILTERS,z,strict=True):
        x['H'+key] = h
        for p,v in [('C',c),('I',i)]:
            m[p+key] = v
            x[p+key] = h+v
    return x,m


def prepare():
    raw,conditions,errors = {},[],[]
    for batch in range(2*len(P.PAIRS)):
        src = G.path(batch)
        if D.file_sha256(src)!=D.B.D.committed_sha(PIN,str(src.relative_to(ROOT))):
            raise ValueError('changed archive')
        doc = D.read_results(src)
        parent,extra = G.parent(batch)
        seed = parent['provenance']['seed']
        cfg = D.B.D.archive(parent,G.G.__file__,seed)
        if (D.B.D.archive(doc,G.__file__,seed)!=dict(cfg,**extra)
                or not doc['results']['complete'] or doc['provenance']['git_commit']!=PRODUCER):
            raise ValueError('wrong producing run')
        for row,prev in zip(doc['results']['rows'],parent['results']['rows'],strict=True):
            a, = row['records']
            b, = prev['records']
            key = a['site'],cfg['pair414']
            if key in raw or a['site']!=b['site'] or row['galaxy']!=prev['galaxy']:
                raise ValueError('changed disk')
            for u,v in zip(a['exposures'],b['exposures'],strict=True):
                if (any(u[k]!=v[k] for k in ('key','normals'))
                        or set(u['conditions'])!=set(G.CODES) or set(u['checks'])!={'C','I'}):
                    raise ValueError('changed pairing')
                conditions.extend(u['conditions'].values())
                for check in u['checks'].values():
                    blocks = check['components']
                    if (tuple(d['block'] for d in blocks)!=G.A.BLOCKS or
                            any(min(d['minimum'],-d['asymmetry']) < -check['tolerance'] for d in blocks)):
                        raise ValueError('failed block checks')
                for t,w in G.G.CELLS:
                    for field in ('q','energy'):
                        left,right = u['cells'][t+w*3][field],v['cells'][t+w][field]
                        D.B.D.check(left,right)
                        errors.append(abs(np.asarray(left)-right).max())
            raw[key] = maps(a['exposures'])
    if not np.isfinite(conditions).all() or min(conditions)<1:
        raise ValueError('bad condition number')
    return raw,conditions,max(errors)


def inputs():
    raw,conditions,error = prepare()
    rows,old,_,_ = P.inputs()
    planes = {}
    for r in rows:
        r['grid'],r['pred'],r['loc'] = {},{},{}
        for n in P.PAIRS:
            site,j = r['site'],r['j']
            x,m = raw.pop((site,n))
            c = m['CCCCC']
            R.P.Q.check_order(c,r['terms'][n]['CCC'][2])
            r['grid'][n],r['pred'][n] = x,m
            loc = r['loc'][n] = {k:F.position(v,r) for k,v in x.items()}
            for code in CODES:
                endpoint = len(set(code[2:]))==1
                if endpoint:
                    R.P.Q.check_order(x[code],r['scores'][n][code[:3]])
                if code[0]=='H':
                    continue
                h = x['H'+code[1:]]
                for clear in (False,True):
                    a = list(B.constraints(h,m[code],c,j,clear,f'{site} {n}'))
                    planes[site,n,code,clear] = a
                    if endpoint and a!=old[site,n,code[:3],clear]:
                        raise ValueError('changed D-419 bounds')
                    for u,k in [(0,'H'+code[1:]),(1,code)]:
                        gap = loc[k]['gap']
                        if clear:
                            gap = min(gap,x[k][j]-u*c.max())
                        R.close(min(float(v+u*s) for v,s,_ in a),gap)
    if raw:
        raise ValueError('unused disk')
    return rows,planes,conditions,error

def effects(values):
    """Return rows in M/S/L order per path, then interactions at the I baseline."""
    if set(values)!=set(G.CODES) or not np.isfinite(list(values.values())).all():
        raise ValueError('invalid factorial')
    def get(sub):
        return np.asarray(values[''.join('C' if b in sub else 'I' for b in BLOCKS)],float)
    total = get(BLOCKS)-get('')
    paths = []
    for order in ORDERS:
        step = {b:get(order[:i+1])-get(order[:i]) for i,b in enumerate(order)}
        path = np.stack([step[b] for b in BLOCKS])
        R.close(path.sum(axis=0),total)
        paths.append(path)
    phi = np.mean(paths,axis=0)
    R.close(phi.sum(axis=0),total)
    diff = {}
    for n in range(1,len(BLOCKS)+1):
        for group in combinations(BLOCKS,n):
            key = ''.join(group)
            diff[key] = get(group)-get('')-sum(d for k,d in diff.items() if set(k)<=set(group))
    shared = [sum(d/len(k) for k,d in diff.items() if b in k) for b in BLOCKS]
    R.close(phi,shared)
    return np.stack([phi,*paths]),np.stack([d for k,d in diff.items() if len(k)>1])


def contrasts(v):
    i,j = np.triu_indices(v.shape[-1],1)
    d = v[...,i]-v[...,j]
    ss = (d*d).mean(axis=-1)
    R.close(ss,2*v.var(axis=-1,ddof=1))
    return ss


def metrics(r,n,c):
    grid = {b:r['grid'][n][c+b] for b in G.CODES}
    gaps = {b:r['loc'][n][c+b]['gap'] for b in G.CODES}
    v,d = effects(gaps)
    z,e = effects(grid)
    # Recompose D-419 weighting at the corresponding fixed template.
    for k,k0 in [(v,r['positions'][n]),(z,r['scores'][n])]:
        def value(w):
            a = k0[c+w]
            return a['gap'] if isinstance(a,dict) else a
        R.close(k[0].sum(axis=0),value('C')-value('I'))
    return np.hstack([v,abs(v),contrasts(z)]),np.stack([d,abs(d),contrasts(e)])


def pooled(rows,c):
    def mean(i):
        return R.pooled([(r['galaxy'],[r['changes'][n,c][i] for n in P.PAIRS]) for r in rows])
    v,u = mean(0),mean(1)
    v[:,6:] = np.sqrt(v[:,6:])
    u[2] = np.sqrt(u[2])
    return v,u


def leader(v):
    i,j = np.argsort(v)[-2:]
    return '?' if np.isclose(v[i],v[j],atol=1e-7,rtol=1e-7) else BLOCKS[j]


def stable(labels):
    return next(iter(labels)) if len(labels)==1 and '?' not in labels else 'mixed'


def attribution(rows):
    for r in rows:
        r['changes'] = {(n,c):metrics(r,n,c) for n in P.PAIRS for c in CONTEXT}
    headline,paths,interactions = [],[],[]
    for group,sub in R.P.Q.strata(rows):
        for c in CONTEXT:
            leads = [set(),set()]
            for omit in [None,*sorted({r['galaxy'] for r in sub})]:
                values,d = pooled([r for r in sub if r['galaxy']!=omit],c)
                for label,v in zip(('mean',*ORDERS),values,strict=True):
                    wins = [leader(v[3:6]),leader(v[6:])]
                    for s,k in zip(leads,wins):
                        s.add(k)
                    paths.append((group,'none' if omit is None else omit,c,label,*map(fmt,v),*wins))
                if omit is None:
                    main = values[0]
                    for k,z in zip(('MS','ML','SL','MSL'),d.T,strict=True):
                        interactions.append((group,c,k,*map(fmt,z)))
            headline.append((group,c,*map(fmt,main),*map(stable,leads)))
    h = ['M','S','L','Abs M','Abs S','Abs L','Grid M','Grid S','Grid L']
    table('Which term matters most?', 'Each context fixes prediction and template. '
          'Nearby II is the prespecified primary comparison. Signed effects measure '
          'changes in the nearest score minus the strongest alternative '
          'including zero. Positive helps. Average signed changes over switch orders '
          'before taking magnitudes. Grid RMS uses all distinct trial differences '
          'excluding zero. Average pairs within disks, disks within galaxies and '
          'galaxies equally, rooting last. A stable lead must survive every order, '
          'their average and every galaxy omission. Mixed includes unresolved ties.',
          ['Group','Context',*h,'Stable abs','Stable grid'])
    for row in headline:
        line(*row)
    table('Interactions','Pairwise differences hold the remaining block at I. '
          'MSL measures how the pairwise difference changes when that block switches. '
          'These are unallocated differences before sharing them among participants.',
          ['Group','Context','Term','Signed','Absolute','Grid RMS'])
    for row in interactions:
        line(*row)
    table('Per disk','Order-averaged contributions across exposure pairs.',
          ['Disk','Nearby','Context',*h])
    for r in rows:
        for c in CONTEXT:
            line(r['site'],r['near'],c,*map(fmt,pooled([r],c)[0][0]))
    table('Orders and omissions','Order lists blocks as they change from I to C. '
          'Columns always follow M, S, L. A question mark indicates an unresolved '
          'lead at replay tolerance.',
          ['Group','Drop','Context','Order',*h,'Abs lead','Grid lead'])
    for row in paths:
        line(*row)


def pair_detail(rows):
    table('Primary margins by pair','Descriptive detail for the original prediction '
          'and pattern. The original gap includes zero as a rival. Solo columns change '
          'just that block from I to C and report the signed gap change. Mean columns '
          'share interactions across all switch orders. A positive change can still '
          'leave a negative final margin. The fixed control includes zero.',
          ['Disk','Nearby','Pair','Nearest','Peak','Original gap','Solo M','Solo S',
           'Solo L','Mean M','Mean S','Mean L','Final gap','Control maximum'])
    for r in rows:
        for n in P.PAIRS:
            z = r['loc'][n]
            baseline = z['IIIII']['gap']
            solo = [z['II'+''.join('C' if b==k else 'I' for b in BLOCKS)]['gap']-baseline
                    for k in BLOCKS]
            phi = r['changes'][n,'II'][0][0,:3]
            line(r['site'],r['near'],n,r['j'],z['IIIII']['leader'],fmt(baseline),
                 *map(fmt,solo),*map(fmt,phi),fmt(z['IICCC']['gap']),
                 fmt(max(0.,r['pred'][n]['CCCCC'].max())))


def locations(rows):
    table('Unscaled locations','Nearest requires a unique positive peak. Repeat counts '
          'disks winning on both pairs. Clear also beats every original control trial and '
          'zero. Other counts refer to disk and pair combinations. No alarm threshold.',
          ['Group','Map','Nearest','Repeat','Regional','Clear','Positive ties','No peak','Mean gap'])
    for group,sub in R.P.Q.strata(rows):
        for k in CODES:
            data = [(r,n,r['loc'][n][k]) for r in sub for n in P.PAIRS]
            counts = [len(R.P.V.positive_peaks(r['grid'][n][k])) for r,n,_ in data]
            line(group,k,ratio(z['near'] for _,_,z in data),
                 ratio(all(r['loc'][n][k]['near'] for n in P.PAIRS) for r in sub),
                 ratio(z['region'] for _,_,z in data),
                 ratio(z['near'] and R.L.cmp(r['grid'][n][k][r['j']],
                       max(0.,r['pred'][n]['CCCCC'].max()))=='+' for r,n,z in data)
                 if k[0]!='H' else 'N/A',ratio(i>1 for i in counts),ratio(i==0 for i in counts),
                 fmt(R.pooled([(r['galaxy'],[r['loc'][n][k]['gap'] for n in P.PAIRS]) for r in sub])))


def limits(rows,planes):
    table('How much smooth residual could remain?', 'Scale the smooth score and fixed '
          'matched control together. All nearest inequalities are strict. Clear also '
          'requires beating the control. LP independently maximizes the minimum gap. '
          'Endpoints are rounded. Each common interval must work for every listed pair '
          'and disk. These are truth-assisted calculations.',
          ['Group','Pairs','Map','Nearest interval','LP','Gap','Clear interval','LP','Gap',
           'Clear lower source','Clear upper source','Constant blocker'])
    site = '135499/114'
    for label,sites,names in P.V.groups(rows):
        for k in CODES:
            if k[0]=='H':
                continue
            nearest,clear = [B.bound_row([v for s in sites for n in names
                             for v in planes[s,n,k,flag]]) for flag in (False,True)]
            line(label,''.join(names),k,*nearest[:3],*clear[:3],clear[4],clear[6],clear[7])
    table('Fixed competitors','Nearest minus competitor equals the direct gap plus '
          'the smooth gap times the retained fraction.',
          ['Disk','Pair','Target','Map','Rival','Direct','Smooth','Full','Peak','Control maximum'])
    r, = [r for r in rows if r['site']==site]
    j = r['j']
    for n in P.PAIRS:
        for k,m in r['pred'][n].items():
            h = r['grid'][n]['H'+k[1:]]
            for i in (29,23):
                a,b = h[j]-h[i],m[j]-m[i]
                line(site,n,j,k,i,fmt(a),fmt(b),fmt(a+b),r['loc'][n][k]['leader'],
                     fmt(max(0.,r['pred'][n]['CCCCC'].max())))


def report():
    rows,planes,conditions,error = inputs()
    print('# D-420 · What changes the pixel weights?\n')
    print('[Protocol](../research/P6_arc_lens_blocks.md) · [Parent](P6_arc_lens_factors.md)\n')
    print('Previously examined simulations, noisy exterior fits and clean hidden targets. '
          'I and C mean fits with and without the injection. Context gives prediction '
          'then transferred template. H omits the smooth residual. A map adds three '
          'letters for the fitted measurement diagonal (M), conditional source term (S) '
          'and lens increment including coupling (L). M uses sky variance and fitted '
          'brightness. It can differ from true shot variance and realized noise. '
          'All switches go from I to C. '
          'The no-halo reference is always the original control prediction and filter. '
          'The disks overlap and the pairs share clean light. No blind performance claim.\n')
    print(f'{len(rows)} disks from {len(set(r["galaxy"] for r in rows))} galaxies. '
          f'Checked {len(conditions)} covariance matrices. Condition numbers '
          f'{fmt(min(conditions))} to {fmt(max(conditions))}. Maximum absolute discrepancy '
          f'in endpoint projections and energies {error:.7g}.\n')
    attribution(rows)
    locations(rows)
    pair_detail(rows)
    limits(rows,planes)


if __name__=='__main__':
    report()
