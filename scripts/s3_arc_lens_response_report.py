"""D-425. Cross baseline reconstruction error with paired prediction response."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_scale_report as U

T,W,R = U.T,U.W,U.R
table,line,ratio,fmt = T.table,T.line,T.ratio,T.fmt
ORDERS = ('Mean','M first','P first')
MODES = ('H','HM','HP','F')


def split(h,hm,hp,f):
    a = np.stack([hm-h,f-hm])
    b = np.stack([f-hp,hp-h])
    avg = (a+b)/2
    for v in (a,b,avg):
        R.close(v.sum(axis=0),f-h)
    R.close(a[1]-b[1],b[0]-a[0])
    return np.stack([avg,a,b])


def fixed_filter(injected,control):
    (x,e),(y,v) = injected,control
    if (x.shape!=y.shape or x.shape!=(2,2,e.shape[-1]) or e.shape!=(2,x.shape[-1])
            or not np.isfinite([x,y]).all() or not np.isfinite(e).all() or (e<=0).any()):
        raise ValueError('bad projections')
    np.testing.assert_array_equal(e,v)
    np.testing.assert_array_equal(x[:,0],y[:,0])
    def z(arr):
        return arr.mean(axis=0)/np.sqrt(e.mean(axis=0))
    h,m,p = z(x[:,0]),z(y[:,1]),z(x[:,1]-y[:,1])
    hm,hp,f = z(x[:,0]+y[:,1]),z(x[:,0]+x[:,1]-y[:,1]),z(x[:,0]+x[:,1])
    R.close([hm,hp,f],[h+m,h+p,h+m+p])
    R.close(f-m,hp)
    return dict(H=h,HM=hm,HP=hp,F=f)


def evaluate(maps,r,d,k):
    j = r['j']
    pos = {}
    for mode in MODES:
        x = maps[mode]
        v = T.F.position(x,r)
        v['target'] = x[j]
        R.close(v['gap'],x[j]-max(0.,np.delete(x,j).max()))
        pos[mode] = v
    ref = d['modes'][k]
    R.close([pos['F']['gap'],pos['H']['gap']],[ref['gap'],ref['direct']['gap']])
    clear = pos['F']['near'] and R.L.cmp(maps['F'][j],max(0.,d['control'].max()))=='+'
    if clear!=ref['clear']:
        raise ValueError('changed control comparison')
    terms = {field:split(*(pos[m][field] for m in MODES)) for field in ('target','gap')}
    for key in ('target','gap'):
        x,y,z,w = (pos[m][key] for m in MODES)
        R.close(terms[key][0],[(y-x+w-z)/2,(z-x+w-y)/2])
    R.close(terms['target'][1],terms['target'][2])
    return dict(pos=pos,terms=terms,clear=clear)


def inputs():
    pairs = U.archive()
    filters = tuple(product(('II','IC','CI','CC'),T.SUFFIX))
    maps = {(site,n,c,k):fixed_filter(v['I'+c,k],v['C'+c,k])
            for (site,n),v in pairs.items() for c,k in filters}
    rows,data,_ = T.inputs()
    out = {}
    for r,n in product(rows,T.PAIRS):
        for c,k in filters:
            key = r['site'],n,c,k
            v = maps.pop(key)
            d = data[r['site'],n,'I'+c]
            ctrl = data[r['site'],n,'C'+c]
            R.P.Q.check_order(v['F'],d['modes'][k]['full'])
            R.P.Q.check_order(v['H'],d['parts'][k][0])
            R.P.Q.check_order(v['HM'],ctrl['modes'][k]['full'])
            R.close(v['HP'],d['modes'][k]['full']-ctrl['parts'][k][1])
            if c=='CC' and k=='J':
                R.close(v['HP'],v['F']-d['control'])
            out[key] = evaluate(v,r,d,k)
    if maps:
        raise ValueError('unused projections')
    return rows,out,filters


def individual(rows,data,filters):
    table('Every filter and switch', 'All disk pairs. H is direct, HM '
          'adds the control-fit residual, HP adds the prediction change instead, '
          'and F includes both. Leaders use the original tie rule. Control clearance '
          'applies only to the full map.',
          ['Disk','Nearby','Pair','Filter','Map','j','Mode','Leader','Rivals','Target','Gap','Win','Clear'])
    for (c,k),r,n in product(filters,rows,T.PAIRS):
        item = data[r['site'],n,c,k]
        for m,v in item['pos'].items():
            line(r['site'],r['near'],n,c,k,r['j'],m,v['leader'],v['rivals'],fmt(v['target']),
                 fmt(v['gap']),v['near'],item['clear'] if m=='F' else 'N/A')


def summary(rows,data,filters):
    table('Nearest wins','Each entry counts pairs, except Repeat which counts disks '
          'winning both times. Lost and gained are relative to H. Clear compares F '
          'against the actual matched control and zero.',
          ['Group','Filter','Switch','Omit','Mode','Win','Repeat','Lost','Gained','Clear'])
    for group,sub in R.P.Q.strata(rows):
        for (c,k),omit in product(filters,[None,*sorted({r['galaxy'] for r in sub})]):
            pairs = [[data[r['site'],n,c,k] for n in T.PAIRS] for r in sub if r['galaxy']!=omit]
            seq = [d for pair in pairs for d in pair]
            old = [d['pos']['H']['near'] for d in seq]
            for m in MODES:
                new = [d['pos'][m]['near'] for d in seq]
                line(group,c,k,omit if omit is not None else 'none',m,ratio(new),ratio(all(d['pos'][m]['near'] for d in pair) for pair in pairs),
                     ratio(a and not b for a,b in zip(old,new,strict=True)),
                     ratio(b and not a for a,b in zip(old,new,strict=True)),
                     ratio(d['clear'] for d in seq) if m=='F' else 'N/A')
    table('Contribution by addition order','The target score is additive. The gap can '
          'change rivals. Average pairs per disk, disks per galaxy and galaxies equally. '
          'Take absolute values per pair after each indicated order calculation. Stable '
          'requires the same magnitude lead over orders, their mean and all omissions.',
          ['Group','Filter','Switch','Quantity','Omit','Order','M','P','Abs M','Abs P',
           'Larger','Stable'])
    for group,sub in R.P.Q.strata(rows):
        for (c,k),field in product(filters,('target','gap')):
            labels,records = set(),[]
            for omit in [None,*sorted({r['galaxy'] for r in sub})]:
                def term(r,n):
                    v = data[r['site'],n,c,k]['terms'][field]
                    return np.stack([v,abs(v)])
                pool = R.pooled([(r['galaxy'],[term(r,n) for n in T.PAIRS])
                                 for r in sub if r['galaxy']!=omit])
                for order,v in zip(ORDERS,pool.transpose(1,0,2),strict=True):
                    label = U.direction(*v[1],'MP')
                    labels.add(label)
                    records.append((group,c,k,field,omit if omit is not None else 'none',
                                    order,*map(fmt,v.ravel()),label))
            for record in records:
                line(*record,W.stable(labels))


def report():
    rows,data,filters = inputs()
    print('# D-425 · Baseline error versus change of reconstruction\n')
    print('[Protocol](../research/P6_arc_lens_response.md) · [D-424](P6_arc_lens_norm.md)\n')
    print('Examined simulations, noisy exterior fits and a clean hidden target. '
          'Filter letters select template and measurement uncertainty from injected I '
          'or control C. B uses injected source and lens uncertainty, S switches source, '
          'L lens and J both to the control. Primary is Nearby II B. Each contrast uses '
          'one filter. M is the smooth residual of the control fit seen through it. '
          'P is the effect of changing the prediction from control to injected. '
          'The finite response HP requires the matched twin. It cannot be used as a '
          'blind search. The gap compares the nearest trial with the best rival or zero.\n')
    individual(rows,data,filters)
    summary(rows,data,filters)


if __name__=='__main__':
    report()
