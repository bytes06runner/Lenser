"""D-423. Isolate normalized exposure response and relative energy weighting."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_scale_report as U

T,R,F = U.T,U.R,U.T.F
table,line,ratio,fmt = T.table,T.line,T.ratio,T.fmt
ORDERS = ('Mean','R first','W first')


def factors(pair):
    q,e = pair
    if (e.ndim!=2 or len(e)!=2 or q.shape!=(2,2,e.shape[1])
            or (e<=0).any() or not np.isfinite(e).all() or not np.isfinite(q).all()):
        raise ValueError('bad exposures')
    r = q/np.sqrt(e)[:,None,:]
    w = np.sqrt(e)/np.sqrt(len(e)*e.sum(axis=0))
    R.close((w*w).sum(axis=0),np.full(e.shape[1],1/len(e)))
    R.close(dot(r,w),q.mean(axis=0)/np.sqrt(e.mean(axis=0)))
    return r,w


def dot(r,w):
    return (r*w[:,None,:]).sum(axis=0)


def split(a,b):
    x,u = factors(a)
    y,v = factors(b)
    first = np.stack([dot(y-x,u),dot(y,v-u)])
    last = np.stack([dot(y-x,v),dot(x,v-u)])
    mean = np.stack([dot(y-x,(v+u)/2),dot((y+x)/2,v-u)])
    R.close(mean,(first+last)/2)
    out = np.stack([mean,first,last])
    for path in out:
        R.close(path.sum(axis=0),dot(y,v)-dot(x,u))
    return out


def paths(a,b):
    v = split(a,b)
    R.close(v,split((a[0]/2,a[1]/4),(b[0]*2,b[1]*4)))
    R.close(v,split(tuple(x[::-1] for x in a),tuple(x[::-1] for x in b)))
    return {1.:v}


def equal(pair):
    r,w = factors(pair)
    z = r.mean(axis=0)
    R.close(z,dot(r,np.full_like(w,1/len(w))))
    return z,r[:,0]


def controls():
    out = {}
    for batch in range(2*len(T.PAIRS)):
        src = U.W.G.path(batch)
        if U.W.D.file_sha256(src)!=U.W.D.B.D.committed_sha(U.W.PIN,str(src.relative_to(ROOT))):
            raise ValueError('changed archive')
        doc = U.W.D.read_results(src)
        n = doc['provenance']['config']['pair414']
        for row in doc['results']['rows']:
            rec, = row['records']
            ref = [item['cells']['CCCC'] for item in rec['exposures']]
            out[rec['site'],n] = np.mean([np.array(v['q'][0])/np.sqrt(v['energy'])
                                         for v in ref],axis=0)
    return out


def inputs():
    # Transform all pairs before the parent supplies any location labels.
    pairs = U.archive()
    independent = controls()
    flat = {key:{mode:equal(pair) for mode,pair in cells.items()} for key,cells in pairs.items()}
    rows,data = U.inputs(paths)
    for r,n in product(rows,T.PAIRS):
        cells = flat.pop((r['site'],n))
        # CCC + J = CCCCC, row 1 is smooth score with control prediction.
        ctrl = independent.pop((r['site'],n))
        for c in T.CTX:
            d = data[r['site'],n,c]
            out = d['equal'] = {}
            for k in T.SUFFIX:
                (h,m),direct = cells[c,k]
                full = h+m
                z = F.position(full,r)
                z.update(direct=F.position(h,r),target=h[r['j']],responses=direct[:,r['j']],
                         clear=z['near'] and R.L.cmp(full[r['j']],max(0.,ctrl.max()))=='+',
                         control=ctrl)
                out[k] = z
                if c=='CCC' and k=='J':
                    R.close(m,ctrl)
    if flat or independent:
        raise ValueError('unused pairs')
    return rows,data


def declines(a,b):
    return T.change_label(a,b)=='-'


def counts(seq,k):
    def weak(d,group):
        return declines(d[group]['B']['target'],d[group][k]['target'])
    changes = [(weak(d,'modes'),weak(d,'equal')) for d in seq]
    native = [d['modes'][k] for d in seq]
    alternative = [d['equal'][k] for d in seq]
    def wins(key):
        return [z['near'] if key=='full' else z['direct']['near']
                for z in native],[z['near'] if key=='full' else z['direct']['near'] for z in alternative]
    def gains(key):
        old,new = wins(key)
        return [ratio(old),ratio(new),ratio(a and not b for a,b in zip(old,new)),
                ratio(b and not a for a,b in zip(old,new))]
    return [ratio(a and b for a,b in changes),ratio(a and not b for a,b in changes),
            ratio(b and not a for a,b in changes),*gains('direct'),*gains('full'),
            ratio(z['clear'] for z in native),ratio(z['clear'] for z in alternative)]


def comparison(rows,data):
    table('What if exposures counted equally?', 'The first three columns of counts '
          'compare declines of the halo target relative to the respective baseline. '
          'Keep means the decline persists. Removed means only native declines. New '
          'means only equal declines. Loss and gain compare nearest wins under equal '
          'weighting against native for the listed map. Clear requires a full nearest '
          'win beating zero and the matched control using the corresponding weights.',
          ['Group','Drop','Context','Map','Keep','Removed','New','Direct','Equal direct',
           'Lost','Gained','Full','Equal full','Lost','Gained','Clear','Equal clear'])
    for group,sub in R.P.Q.strata(rows):
        for omit in [None,*sorted({r['galaxy'] for r in sub})]:
            for c in T.CTX:
                seq = [data[r['site'],n,c] for r in sub if r['galaxy']!=omit for n in T.PAIRS]
                for k in T.SUFFIX:
                    line(group,'none' if omit is None else omit,c,k,*counts(seq,k))
    table('Equal minus native','Mean signed score changes for a given map. Pairs '
          'are averaged within disks, disks within galaxies and galaxies equally. '
          'Down counts are before pooling.',
          ['Group','Context','Map','Direct target','Target down','Direct gap','Gap down',
           'Full gap','Control maximum'])
    for group,sub in R.P.Q.strata(rows):
        for c,k in product(T.CTX,T.SUFFIX):
            def change(d):
                a,b = d['modes'][k],d['equal'][k]
                return [b['target']-a['target'],b['direct']['gap']-a['direct']['gap'],
                        b['gap']-a['gap'],max(0.,b['control'].max())-max(0.,d['control'].max())]
            v = R.pooled([(r['galaxy'],[change(data[r['site'],n,c]) for n in T.PAIRS]) for r in sub])
            seq = [data[r['site'],n,c] for r in sub for n in T.PAIRS]
            pairs = [(d['modes'][k],d['equal'][k]) for d in seq]
            line(group,c,k,fmt(v[0]),ratio(declines(x['target'],y['target']) for x,y in pairs),
                 fmt(v[1]),ratio(declines(x['direct']['gap'],y['direct']['gap']) for x,y in pairs),
                 fmt(v[2]),fmt(v[3]))


def individual(rows,data):
    table('Each exposure at the target','Context III, B to J. R and W add up to '
          'native change. The individual changes refer to the isolated normalized '
          'halo response in archive order. Equal averages those responses.',
          ['Disk','Nearby','Pair','Exposure one','Exposure two','R','W','Native','Equal',
           'Native down','Equal down','Native direct gap J','Equal direct gap J'])
    for r,n in product(rows,T.PAIRS):
        d = data[r['site'],n,'III']
        a,b = d['equal']['B'],d['equal']['J']
        effect = d['trace']['J',1.]['target'][0]
        line(r['site'],r['near'],n,*map(fmt,b['responses']-a['responses']),*map(fmt,effect),
             fmt(effect.sum()),fmt(b['target']-a['target']),U.down(d,'J'),declines(a['target'],b['target']),
             fmt(d['modes']['J']['direct']['gap']),fmt(b['direct']['gap']))


def report():
    rows,data = inputs()
    print('# D-423 · Which part of pairing changes the halo score?\n')
    print('[Protocol](../research/P6_arc_lens_pairing.md) · [D-422](P6_arc_lens_scale.md)\n')
    print('Previously examined simulations, clean hidden target and noisy exterior fits. '
          'Each context fixes prediction, template and measurement term from the injected '
          'fit I or matched no-halo fit C. Primary III uses the original fit. From B, '
          'S changes source uncertainty, L lens uncertainty and J both to the control '
          'terms. R (first) changes the normalized response in each exposure. W (second) '
          'changes its weight. Scale is fixed to the archived units. Original endpoints '
          'are unchanged. Equal weighting is an artificial comparison.\n')
    individual(rows,data)
    comparison(rows,data)
    U.headline(rows,data,(1.,),ORDERS,'RW')
    U.margins(rows,data)
    U.margin_paths(rows,data,ORDERS)


if __name__=='__main__':
    report()
