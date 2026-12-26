"""D-421. Distinguish nonadditive score response from competition for the peak."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_blocks_report as W

P,R,B,F = W.P,W.R,W.B,W.F
line,table,fmt,ratio = W.line,W.table,W.fmt,W.ratio
PAIRS = P.PAIRS
CTX = tuple(map(''.join,product('IC',repeat=3)))
SUFFIX = dict(B='II',S='CI',L='IC',J='CC')
MODES = ('B','S','L','A','H','M','J')
STEPS = ('BA','BJ','AJ')


def cross(x):
    """Do the algebra on normalized maps. No location information."""
    b,s,l,j = (x[k] for k in 'BSLJ')
    if not np.isfinite([b,s,l,j]).all():
        raise ValueError('invalid crossover')
    a = s+l-b
    R.close(j-a,(j-s)-(l-b))
    R.close(j-a,(j-l)-(s-b))
    return dict(x,A=a)


def assemble(grid,pred,c):
    """Each output holds direct and smooth vectors, in that order."""
    src = {k:c+v for k,v in SUFFIX.items()}
    h = cross({k:grid['H'+v[1:]] for k,v in src.items()})
    m = cross({k:pred[v] for k,v in src.items()})
    full = cross({k:grid[v] for k,v in src.items()})
    out = {}
    for k in full:
        R.close(full[k],h[k]+m[k])
        out[k] = np.stack([h[k],m[k]])
    out['H'] = np.stack([h['J'],m['A']])
    out['M'] = np.stack([h['A'],m['J']])
    R.close(out['J']-out['A'],(out['H']-out['A'])+(out['M']-out['A']))
    # The D-420 interaction at control M also contains the third difference.
    for fields,context in ((grid,c[:2]),(pred,c[:2]),(grid,'H'+c[1])):
        _,d = W.effects({b:fields[context+b] for b in W.G.CODES})
        z = full if fields is grid and context[0]!='H' else (m if fields is pred else h)
        R.close(z['J']-z['A'],d[2]+(d[3] if c[2]=='C' else 0))
    return out


def exact_rivals(z,j):
    other = np.arange(len(z))!=j
    top = z[other].max()
    return np.flatnonzero(other & (z==top)),top


def exact_label(z,j):
    indices,_ = exact_rivals(np.r_[z,0.],j)
    return F.B.labels(indices,len(z))


def movement(before,after,j):
    """Separate the fixed-competitor contributions from the cost of reopening."""
    if (before.ndim!=2 or before.shape!=after.shape or before.shape[0]!=2
            or not 0<=j<before.shape[1] or before.shape[1]<2
            or not np.isfinite([before,after]).all()):
        raise ValueError('invalid score components')
    a,b = np.pad(np.stack([before,after]),((0,0),(0,0),(0,1)))
    x,y = a.sum(axis=0),b.sum(axis=0)
    i,u = exact_rivals(x,j)
    k,v = exact_rivals(y,j)
    delta = b-a
    fixed = delta[:,j]-delta[:,i].mean(axis=1)
    reverse = delta[:,j]-delta[:,k].mean(axis=1)
    cost,back = v-y[i].mean(),u-x[k].mean()
    gap = (y[j]-v)-(x[j]-u)
    if min(cost,back)<-1e-10:
        raise ValueError('negative reopening cost')
    R.close([fixed.sum()-cost,reverse.sum()+back],gap)
    return np.array([*fixed,cost,gap])


def evaluate(parts,r,control):
    j = r['j']
    by_mode = {}
    for k,(h,m) in parts.items():
        x = h+m
        z = F.position(x,r)
        z.update(target=h[j],direct=F.position(h,r),full=x,
                 clear=z['near'] and R.L.cmp(x[j],max(0.,control.max()))=='+')
        by_mode[k] = z
    changes = {}
    for a,b in STEPS:
        va,vb = by_mode[a],by_mode[b]
        v = movement(parts[a],parts[b],j)
        direct = []
        for k in (a,b):
            h = parts[k][0]
            direct.append(np.stack([h,np.zeros_like(h)]))
        w = movement(*direct,j)
        R.close([v[-1],w[-1]],[vb['gap']-va['gap'],vb['direct']['gap']-va['direct']['gap']])
        changes[a+b] = np.r_[v,vb['target']-va['target'],w[0],w[2:]]
    gap = {k:z['gap'] for k,z in by_mode.items()}
    selection = gap['A']-gap['S']-gap['L']+gap['B']
    R.close(gap['J']-gap['S']-gap['L']+gap['B'],selection+changes['AJ'][3])
    R.close(changes['BJ'][[3,4,7]],(changes['BA']+changes['AJ'])[[3,4,7]])
    return dict(parts=parts,modes=by_mode,changes=changes,selection=selection,control=control)


def inputs():
    raw,_,_ = W.prepare()
    maps = {(site,n,c):(assemble(x,m,c),m['CCCCC'])
            for (site,n),(x,m) in raw.items() for c in CTX}
    rows,old,_,_ = W.inputs()
    data,index = {},{}
    for r in rows:
        site,j = r['site'],r['j']
        for n,c in product(PAIRS,CTX):
            key = site,n,c
            parts,ctrl = maps.pop(key)
            d = data[key] = evaluate(parts,r,ctrl)
            for k,(h,m) in parts.items():
                v = d['modes'][k]
                if k in SUFFIX:
                    code = c+SUFFIX[k]
                    R.P.Q.check_order(v['full'],r['grid'][n][code])
                    R.P.Q.check_order(h,r['grid'][n]['H'+code[1:]])
                    R.close(v['gap'],r['loc'][n][code]['gap'])
                for clear in (False,True):
                    a = list(B.constraints(h,m,ctrl,j,clear,f'{site} {n}'))
                    if k in SUFFIX and a!=old[site,n,code,clear]:
                        raise ValueError('changed D-420 planes')
                    for t,z in [(0,v['direct']),(1,v)]:
                        expected = z['gap']
                        if clear:
                            expected = min(expected,h[j]+t*m[j]-t*ctrl.max())
                        R.close(min(float(i+t*s) for i,s,_ in a),expected)
                    index[site,n,c,k,clear] = a
    if maps:
        raise ValueError('unused disk')
    return rows,data,index

def change_label(x,y):
    if np.isclose(x,y,atol=B.TOL,rtol=B.TOL):
        return '='
    return '+' if y>x else '-'


def summary(rows,data):
    table('Did the direct signal survive?', 'Count comparisons, except Repeat counts '
          'disks with a nearest win in both pairs. Clear also beats zero and the '
          'original control maximum. Direct uses only the injected light. Lost and '
          'gained direct wins compare to B. Ties and missing positive peaks refer to '
          'full maps. Scores average pairs within disks, disks within galaxies and '
          'galaxies equally. No calibrated alarm.',
          ['Group','Context','Map','Nearest','Repeat','Clear','Ties','Missing',
           'Direct wins','Lost','Gained','Direct target','Direct gap','Full gap'])
    for group,sub in R.P.Q.strata(rows):
        for c,k in product(CTX,MODES):
            disks = [[data[r['site'],n,c]['modes'] for n in PAIRS] for r in sub]
            flat = [z for disk in disks for z in disk]
            vals = [z[k] for z in flat]
            peaks = [len(R.P.V.positive_peaks(z['full'])) for z in vals]
            means = R.pooled([(r['galaxy'],[[z[k]['target'],z[k]['direct']['gap'],z[k]['gap']]
                              for z in disk]) for r,disk in zip(sub,disks,strict=True)])
            line(group,c,k,ratio(z['near'] for z in vals),
                 ratio(all(z[k]['near'] for z in disk) for disk in disks),
                 ratio(z['clear'] for z in vals),ratio(i>1 for i in peaks),ratio(i==0 for i in peaks),
                 ratio(z['direct']['near'] for z in vals),
                 *[ratio(z[a]['direct']['near'] and not z[b]['direct']['near'] for z in flat)
                   for a,b in [('B',k),(k,'B')]],*map(fmt,means))


def components(rows,data):
    table('Fixed and reopened margins','BA and BJ start at baseline. AJ adds the '
          'interaction to the additive map. Fixed h and m compare the target to the '
          'old strongest rival, averaging exact ties and including zero. Subtract '
          'reopening cost for the full change. Halo-only columns use their own rival. '
          'Down counts declines beyond replay tolerance. Drop omits one galaxy. '
          'Selection is gap(A) minus the additive combination of the separate gaps. '
          'It can be nonzero even if score maps add exactly.',
          ['Group','Drop','Context','Step','Fixed h','Fixed m','Cost','Full change',
           'Abs change','Cost positive','Direct target change','Direct fixed','Direct cost',
           'Direct gap change','Target down','Direct gap down','Direct wins lost',
           'Direct wins gained','Selection','Abs selection','Abs direct target change',
           'Abs direct gap change'])
    for group,sub in R.P.Q.strata(rows):
        for omit in [None,*sorted({r['galaxy'] for r in sub})]:
            keep = [r for r in sub if r['galaxy']!=omit]
            for c,step in product(CTX,STEPS):
                def stats(d):
                    a = d['changes'][step]
                    s = d['selection']
                    return np.r_[a,abs(a[3]),s,abs(s),abs(a[4]),abs(a[7])]
                v = R.pooled([(r['galaxy'],[stats(data[r['site'],n,c]) for n in PAIRS]) for r in keep])
                seq = [data[r['site'],n,c] for r in keep for n in PAIRS]
                pairs = [(d['modes'][step[0]],d['modes'][step[1]]) for d in seq]
                line(group,'none' if omit is None else omit,c,step,*map(fmt,v[:4]),fmt(v[8]),
                     ratio(d['changes'][step][2]>B.TOL for d in seq),*map(fmt,v[4:8]),
                     ratio(change_label(a['target'],b['target'])=='-' for a,b in pairs),
                     ratio(change_label(a['direct']['gap'],b['direct']['gap'])=='-' for a,b in pairs),
                     ratio(a['direct']['near'] and not b['direct']['near'] for a,b in pairs),
                     ratio(b['direct']['near'] and not a['direct']['near'] for a,b in pairs),
                     *map(fmt,v[9:]))


def details(rows,data):
    table('Primary comparison by pair','III keeps the original prediction, pattern '
          'and measurement variance. The change goes from additive A to joint J. '
          'A negative gap means the nearest candidate loses. Exact rival labels use '
          'the ties in the decomposition. Other labels use the earlier tolerance. '
          'The control uses the '
          'original no-halo filter and includes zero.',
          ['Disk','Nearby','Pair','Target','Exact A','Exact J','A rival','J rival',
           'B gap','A gap','J gap',
           'Fixed h','Fixed m','Cost','AJ change','Selection','Control maximum',
           'B direct target','A direct target','J direct target',
           'B direct gap','A direct gap','J direct gap'])
    for r in rows:
        for n in PAIRS:
            d = data[r['site'],n,'III']
            z = d['modes']
            line(r['site'],r['near'],n,r['j'],
                 *[exact_label(z[k]['full'],r['j']) for k in 'AJ'],
                 z['A']['rivals'],z['J']['rivals'],
                 *[fmt(z[k]['gap']) for k in 'BAJ'],*map(fmt,d['changes']['AJ'][:4]),
                 fmt(d['selection']),fmt(max(0.,d['control'].max())),
                 *[fmt(z[k]['target']) for k in 'BAJ'],
                 *[fmt(z[k]['direct']['gap']) for k in 'BAJ'])


def bounds(rows,data,index):
    table('Strict common residual intervals','Keep h fixed and multiply m and the '
          'original control by the same fraction. Every trial and zero compete. '
          'Clear also tests all control trials. LP independently maximizes the minimum '
          'gap. Intervals have rounded endpoints. Shared bounds require every listed '
          'pair and disk to pass. Omissions refer to the nearby group.',
          ['Group','Pairs','Context','Map','Nearest interval','LP','Best gap',
           'Clear interval','LP','Best gap','Clear lower source','Clear upper source','Blocker'])
    site = '135499/114'
    for group,sites,names in P.V.groups(rows):
        if '/' in group and group!=site:
            continue
        for c,k in product(CTX,MODES):
            a,b = [B.bound_row([v for s in sites for n in names for v in index[s,n,c,k,flag]])
                   for flag in (False,True)]
            line(group,''.join(names),c,k,*a[:3],*b[:3],b[4],b[6],b[7])
    table('Close competitors','The gap to a fixed competitor is direct plus the '
          'retained fraction times smooth. All trials enter the interval test above.',
          ['Disk','Pair','Context','Map','Target','Rival','Direct','Smooth','Full'])
    r, = [r for r in rows if r['site']==site]
    j = r['j']
    for n,c,k,i in product(PAIRS,CTX,MODES,(29,23)):
        x = data[site,n,c]['parts'][k]
        h,m = x[:,j]-x[:,i]
        line(site,n,c,k,j,i,fmt(h),fmt(m),fmt(h+m))


def primary(rows,data):
    table('Nearby, original context','The unscaled full margin must be positive for '
          'a unique nearest win. A decline compares the isolated halo response with B. '
          'Counts use both pairs on each nearby disk. Mean scores weight galaxies equally.',
          ['Map','Full gap','Full wins','Direct wins','Direct target down','Direct gap down'])
    nearby = [r for r in rows if r['near']]
    for k in MODES:
        disks = [[data[r['site'],n,'III']['modes'] for n in PAIRS] for r in nearby]
        pairs = [(x['B'],x[k]) for disk in disks for x in disk]
        mean = R.pooled([(r['galaxy'],[x[k]['gap'] for x in disk])
                         for r,disk in zip(nearby,disks,strict=True)])
        line(k,fmt(mean),ratio(z['near'] for _,z in pairs),ratio(z['direct']['near'] for _,z in pairs),
             ratio(change_label(b['target'],z['target'])=='-' for b,z in pairs),
             ratio(change_label(b['direct']['gap'],z['direct']['gap'])=='-' for b,z in pairs))


def report():
    rows,data,index = inputs()
    print('# D-421 · Do source and lens effects add up?\n')
    print('[Protocol](../research/P6_arc_lens_interaction.md) · '
          '[Parent](P6_arc_lens_blocks.md)\n')
    print('Previously examined simulations with clean hidden light and noisy exterior '
          'fits. Context letters set the prediction, halo template and measurement '
          'variance in order. I uses the injected fit and C the matched no-halo fit. '
          'III is primary. The comparisons share images. No blind search.\n')
    print('B starts with injected source and lens terms. S or L borrows just that '
          'uncertainty term from the control. J borrows both. A adds the separate '
          'score changes (S + L − B). H restores only the direct interaction to A. '
          'M restores only the smooth interaction to A. Direct means isolated halo '
          'score h. Full means h plus smooth residual m. A, H and M are artificial.\n')
    primary(rows,data)
    details(rows,data)
    summary(rows,data)
    components(rows,data)
    bounds(rows,data,index)


if __name__=='__main__':
    report()
