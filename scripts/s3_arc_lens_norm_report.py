"""D-424. Split direct score changes into metric length and weighted alignment."""
from pathlib import Path
from itertools import product
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_norm as N
from scripts import s3_arc_lens_pairing_report as E

U,T,R,W,D = E.U,E.T,E.R,N.W,N.D
fmt,ratio,line,table = T.fmt,T.ratio,T.line,T.table
PIN = '7d8ec0e8de624ce0cc44f222c671f4212e0f96f7'
PRODUCER = 'bd83e4cb04dc4d633b0d1fc12bb1dcacbfb7af39'
ORDERS = ('Mean','Length first','Angle first')
NAMES = ('Target','Within','Gap')


def read():
    out = {}
    for batch in range(2*len(T.PAIRS)):
        src = N.path(batch)
        if D.file_sha256(src)!=D.B.D.committed_sha(PIN,str(src.relative_to(ROOT))):
            raise ValueError('changed powers')
        parent,extra = N.parent(batch)
        doc = D.read_results(src)
        seed = parent['provenance']['seed']
        cfg = D.B.D.archive(parent,N.G.__file__,seed)
        if (D.B.D.archive(doc,N.__file__,seed)!=dict(cfg,**extra)
                or doc['provenance']['git_commit']!=PRODUCER or not doc['results']['complete']):
            raise ValueError('wrong replay')
        for new,old in zip(doc['results']['rows'],parent['results']['rows'],strict=True):
            a, = new['records']
            b, = old['records']
            key = a['site'],cfg['pair414']
            if key in out or new['galaxy']!=old['galaxy'] or a['site']!=b['site']:
                raise ValueError('wrong instance')
            values = []
            for v,w in zip(a['exposures'],b['exposures'],strict=True):
                if (any(v[k]!=w[k] for k in ('key','normals')) or set(v['power'])!=set(N.G.CODES)):
                    raise ValueError('wrong draw')
                values.append(v['power'])
            if len(values)!=2:
                raise ValueError('wrong pair size')
            out[key] = {s:np.array([v[s] for v in values]) for s in N.G.CODES}
    return out


def geometry(pair,d):
    q,e = pair
    r,w = E.factors(pair)
    if d.shape!=(len(e),) or not np.isfinite(d).all() or (d<=0).any():
        raise ValueError('undefined injection norm')
    length = np.sqrt(d)[:,None]
    cosine = q[:,0]/np.sqrt(e*d[:,None])
    norm = np.sqrt(d.mean())
    angle = q[:,0].mean(axis=0)/np.sqrt(e.mean(axis=0)*d.mean())
    if max(abs(cosine).max(),abs(angle).max())>1+1e-10:
        raise ValueError('invalid overlap')
    R.close(cosine*length,r[:,0])
    R.close(norm*angle,(w*r[:,0]).sum(axis=0))
    R.close(angle,(np.sqrt(e*d[:,None])*cosine).sum(axis=0)/np.sqrt(e.sum(axis=0)*d.sum()))
    return (length,cosine),(norm,angle),w


def split(a,b):
    l,c = a
    u,v = b
    first = np.stack([(u-l)*c,(v-c)*u])
    last = np.stack([(u-l)*v,(v-c)*l])
    avg = np.stack([(u-l)*(c+v)/2,(v-c)*(l+u)/2])
    R.close(avg,(first+last)/2)
    out = np.stack([avg,first,last])
    for z in out:
        R.close(z.sum(axis=0),u*v-l*c)
    return out


def components(a,b):
    x,p,v = a
    y,q,w = b
    individual = split(x,y)
    inside = (individual*((v+w)/2)).sum(axis=2)
    weight = ((w-v)*(x[0]*x[1]+y[0]*y[1])/2).sum(axis=0)
    stacked = split(p,q)
    for path,z in zip(inside,stacked,strict=True):
        R.close(path.sum(axis=0)+weight,z.sum(axis=0))
    return stacked,inside,individual,weight


def gap(geo,j):
    length,angle = geo
    z = np.r_[angle,0.]
    ids,top = T.exact_rivals(z,j)
    score = length*z
    others = np.arange(len(z))!=j
    R.close(score[j]-score[others].max(),length*(z[j]-top))
    R.close(score[ids],np.full(len(ids),score[others].max()))
    return angle[j]-top,ids


def inputs():
    power = read()
    raw = U.archive()
    maps = {}
    for key,cells in raw.items():
        d = power.pop(key)
        for c in T.CTX:
            out = {}
            for k,s in T.SUFFIX.items():
                draws = cells[c,k]
                signal = d[c[2]+s]
                v = geometry(draws,signal)
                inv = geometry(tuple(x[::-1] for x in draws),signal[::-1])
                R.close(v[1][1],inv[1][1])
                R.close(v[1][0],inv[1][0])
                out[k] = v
            maps[key+(c,)] = out
    if power:
        raise ValueError('unused power input')
    rows,data = U.inputs(E.paths)
    for r,n,c in product(rows,T.PAIRS,T.CTX):
        j = r['j']
        key = r['site'],n,c
        d = data[key]
        g = d['geometry'] = maps.pop(key)
        for k in T.SUFFIX:
            norm,cosine = g[k][1]
            ref = d['parts'][k][0]
            R.P.Q.check_order(ref,norm*cosine)
            R.close(d['modes'][k]['direct']['gap'],norm*gap(g[k][1],j)[0])
        changes = d['length'] = {}
        for k in U.SWITCH:
            stacked,inside,individual,weight = components(g['B'],g[k])
            raw_pair = raw[r['site'],n]
            response,weights = E.split(raw_pair[c,'B'],raw_pair[c,k])[0,:,0]
            R.close(inside[0].sum(axis=0),response)
            R.close(weight,weights)
            a,b = g['B'][1],g[k][1]
            da,db = gap(a,j)[0],gap(b,j)[0]
            margin = split((a[0],da),(b[0],db))
            v = d['trace'][k,1.]
            R.close(margin[0].sum(),v['direct_gap'])
            R.close(inside[0,:,j].sum(),v['target'][0,0])
            R.close(weight[j],v['target'][0,1])
            R.close(stacked[0,:,j].sum(),v['target'][0].sum())
            changes[k] = dict(Target=stacked[:,:,j],Within=inside[:,:,j],Gap=margin,
                              exposure=individual[:,:,:,j],weight=weight[j])
    if maps:
        raise ValueError('unused maps')
    return rows,data



def individual(rows,data):
    table('Which trial best matches the injection?', 'Original III context. '
          'Nearby is the inherited disk subset. The target is the nearest trial j. '
          'Exact cosine rivals exclude j and include zero. They can differ from score ties within tolerance. Cosines use the stacked metric. '
          'Wins and ties are evaluated in the original score units.',
          ['Disk','Nearby','Pair','Map','j','Length','Target cos','Rival','Rival cos',
           'Target','Direct gap','Direct win','Full win','Clear'])
    for r,n,k in product(rows,T.PAIRS,'BJ'):
        d = data[r['site'],n,'III']
        length,cos = d['geometry'][k][1]
        m = d['modes'][k]
        j = r['j']
        ids,best = T.exact_rivals(np.r_[cos,0.],j)
        line(r['site'],r['near'],n,k,j,fmt(length),fmt(cos[j]),T.F.B.labels(ids,len(cos)),
             fmt(best),fmt(m['target']),fmt(m['direct']['gap']),m['direct']['near'],
             m['near'],m['clear'])
    table('Individual changes from B to J', 'III. H is the length effect, A the '
          'cosine effect. Within adds to the D-423 response term. W accounts for '
          'the remaining change in exposure weights. Each row uses the order mean.',
          ['Disk','Nearby','Pair','Target H','Target A','Target change','Gap H','Gap A',
           'Gap change','Within H','Within A','W','First H','First A','Second H','Second A'])
    for r,n in product(rows,T.PAIRS):
        v = data[r['site'],n,'III']['length']['J']
        t,g = v['Target'][0],v['Gap'][0]
        line(r['site'],r['near'],n,*map(fmt,[*t,t.sum(),*g,g.sum(),*v['Within'][0],
             v['weight'],*v['exposure'][0].T.ravel()]))


def pooled(sub,data,c,k,name):
    def pair(r,n):
        v = data[r['site'],n,c]['length'][k][name]
        return np.stack([v,abs(v)])
    return R.pooled([(r['galaxy'],[pair(r,n) for n in T.PAIRS]) for r in sub])


def declined(d,k,name):
    if name=='Gap':
        return E.declines(d['modes']['B']['direct']['gap'],d['modes'][k]['direct']['gap'])
    return U.down(d,k)


def summary(rows,data):
    table('Signed and absolute contributions','Each map change starts at B. '
          'Average pairs within a disk, disks within galaxy, then galaxies equally. '
          'Absolute values are taken per pair after the indicated order calculation. '
          'Stable requires the same larger mean magnitude for both orders and their '
          'mean with and without each galaxy. H is length and A is alignment. '
          'Drops are individual target declines for Target and Within, direct gap '
          'declines for Gap. The last columns count the larger downward effect among '
          'these drops. A tie is undecided. A weight-only reversal is left unassigned.',
          ['Group','Context','To','Quantity','Order','H','A','Abs H','Abs A',
           'Larger','Stable','Drops','H leads','A leads','Tie','No fall in component'])
    omissions = []
    for group,sub in R.P.Q.strata(rows):
        for c,k,name in product(T.CTX,U.SWITCH,NAMES):
            args = data,c,k,name
            means = pooled(sub,*args)
            labels = set()
            for omit in [None,*sorted({r['galaxy'] for r in sub})]:
                vals = means if omit is None else pooled([r for r in sub if r['galaxy']!=omit],*args)
                for i,order in enumerate(ORDERS):
                    effect = vals[:,i,:]
                    tag = U.direction(*effect[1],'HA')
                    labels.add(tag)
                    if omit is not None:
                        omissions.append((group,omit,c,k,name,order,*map(fmt,effect.ravel()),tag))
            seq = [data[r['site'],n,c] for r in sub for n in T.PAIRS]
            drops = [d['length'][k][name] for d in seq if declined(d,k,name)]
            for i,order in enumerate(ORDERS):
                effect = means[:,i,:]
                drivers = [U.direction(*(-v[i]),'HA') if E.declines(0.,v[i].sum()) else '=' for v in drops]
                line(group,c,k,name,order,*map(fmt,effect.ravel()),U.direction(*effect[1],'HA'),
                     W.stable(labels),ratio(declined(d,k,name) for d in seq),
                     *(ratio(t==s for t in drivers) for s in 'HA?='))
    table('Galaxy omissions','Same averaging and contribution definitions after dropping one galaxy.',
          ['Group','Drop','Context','To','Quantity','Order','H','A','Abs H','Abs A','Larger'])
    for row in omissions:
        line(*row)


def wins(rows,data):
    table('Unchanged endpoints', 'Direct uses only the injected signal. Full includes '
          'the smooth reconstruction residual. Clear requires a full nearest win '
          'above zero and the matched control maximum. Pairs share development galaxies.',
          ['Group','Context','Map','Direct','Full','Clear'])
    for group,sub in R.P.Q.strata(rows):
        for c,k in product(T.CTX,T.SUFFIX):
            seq = [data[r['site'],n,c]['modes'][k] for r in sub for n in T.PAIRS]
            line(group,c,k,ratio(z['direct']['near'] for z in seq),
                 ratio(z['near'] for z in seq),ratio(z['clear'] for z in seq))


def report():
    rows,data = inputs()
    print('# D-424 · Weighted length and alignment of the known halo signal\n')
    print('[Protocol](../research/P6_arc_lens_norm.md) · [D-423](P6_arc_lens_pairing.md)\n')
    print('Previously examined simulations. Hidden targets are clean and the exterior fits '
          'use noise. Context selects prediction, template and measurement from injected I '
          'or matched no-halo C fits. B uses the injected source and lens uncertainties. '
          'S changes source, L lens and J both to their matched control terms. The primary '
          'comparison is nearby III from B to J. Length and cosine use the fitted pixel '
          'weighting. The halo and each physical pattern stay fixed within a switch. '
          'The gap compares the nearest trial with the best alternative including zero. '
          'These diagnostics use known injections and cannot measure blind detection.\n')
    individual(rows,data)
    wins(rows,data)
    summary(rows,data)


if __name__=='__main__':
    report()
