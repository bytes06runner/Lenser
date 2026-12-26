"""D-427. Separate control prediction and filter effects within D-426 variation."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_reference_report as L
from scripts import s3_arc_exterior_repeat_report as X
from scripts import s3_arc_refit_radius_report as G

P,T,U,R,W = L.P,L.T,L.U,L.R,L.W
fmt,ratio,line,table = T.fmt,T.ratio,T.line,T.table
STARTS = ('Same','HP')
FINISH = ('Cross','Shift')
MODES = ('Base','Prediction','Filter','Both')
ORDERS = ('Mean','P first','K first')


def changes(ctrl):
    """Rows are aa, ba, ab and bb in the receiving direction."""
    if ctrl.ndim!=2 or ctrl.shape[0]!=4 or ctrl.shape[1]<2 or not np.isfinite(ctrl).all():
        raise ValueError('bad cross')
    delta = ctrl[0]-ctrl
    effects = P.split(*delta)[0]
    R.close(effects,-P.split(*ctrl)[0])
    R.close(effects,P.split(*(ctrl[::-1]-ctrl[-1]))[0])
    rms = np.sqrt([L.moments(v)[0] for v in effects])
    X.Q.S.close(rms,X.Q.pair_rms(ctrl)[5:7])
    return delta


def nested(gaps,outer):
    """The first outer path adds U before V. The second adds V first."""
    if gaps.shape!=(2,4) or outer.shape!=(3,2) or not np.isfinite(gaps).all():
        raise ValueError('wrong margins')
    first,last = (P.split(*g) for g in gaps)
    result = np.stack([(first+last)/2,first,last])
    for paths,effect in zip(result,outer,strict=True):
        R.close(paths.sum(axis=1),np.full(len(paths),effect[1]))
    R.close(outer,P.split(gaps[1,0],gaps[0,0],gaps[1,-1],gaps[0,-1]))
    return result


def inputs():
    maps,filters = L.prepare()
    rows = X.records()
    G.locations(rows)
    prior,old,old_filters = L.inputs()
    if filters!=old_filters or [r['site'] for r in rows]!=[r['site'] for r in prior]:
        raise ValueError('roster mismatch')
    data = {}
    for r,ref in zip(rows,prior,strict=True):
        if any(r[key]!=ref[key] for key in ('site','j','near','galaxy')):
            raise ValueError('different targets')
        np.testing.assert_array_equal(r['d'],ref['d'])
        for a,b in (T.PAIRS,T.PAIRS[::-1]):
            ctrl = X.matrix(r,'control','CC',a+b)
            delta = changes(ctrl)
            # Both native control maps were formed before the location checks.
            native,_,_ = maps[r['site'],a,'CC','J']
            R.P.Q.check_order(native['F']-native['Same'],ctrl[0])
            R.P.Q.check_order(native['F']-native['Cross'],ctrl[-1])
            for c,k in filters:
                key = r['site'],a,c,k
                x,v,_ = maps[key]
                X.Q.S.close(delta[-1],v)
                cells = []
                for start,end in zip(STARTS,FINISH,strict=True):
                    bank = x[start]+delta
                    R.P.Q.check_order(bank[-1],x[end])
                    pos = [T.F.position(z,r) for z in bank]
                    for actual,label in ((pos[0],start),(pos[-1],end)):
                        expected = old[key]['pos'][label]
                        if any(actual[field]!=expected[field] for field in ('leader','near','rivals')):
                            raise ValueError('changed win')
                        X.Q.S.close(actual['gap'],expected['gap'])
                    cells.append(pos)
                gaps = np.array([[z['gap'] for z in branch] for branch in cells])
                terms = nested(gaps,old[key]['terms'])
                data[key] = dict(terms=terms,cells=cells)
    if set(data)!=set(maps) or set(data)!=set(old):
        raise ValueError('incomplete inputs')
    return rows,data,filters


def transitions(pairs,i,m):
    def win(d,j):
        return d['cells'][i][j]['near']
    before = [win(d,0) for pair in pairs for d in pair]
    after = [win(d,m) for pair in pairs for d in pair]
    return (ratio(after),ratio(all(win(d,m) for d in pair) for pair in pairs),
            ratio(a and not b for a,b in zip(before,after,strict=True)),
            ratio(b and not a for a,b in zip(before,after,strict=True)))


def report():
    rows,data,filters = inputs()
    print('# D-427 · What changes between the control fits?\n')
    print('[Protocol](../research/P6_arc_lens_refit.md) · [D-426](P6_arc_lens_reference.md)\n')
    print('Examined simulations. Primary II B uses the injected template, measurement '
          'and source and lens uncertainties. C selects a control template or measurement. '
          'S changes source uncertainty, L lens and J both. Only the control projection '
          'changes along each path. The prediction supplies the reconstructed light and '
          'the filter supplies the pattern and pixel weighting. These hybrid scores '
          'require a simulated control. No blind test.\n')
    table('Individual results','Pair is the receiving direction. Same subtracts the native '
          'same-pair control. HP removes the control residual in the receiving filter. '
          'Both ends at Cross from Same and Shift from HP. Gap includes the zero rival.',
          ['Disk','Nearby','Pair','Filter','Switch','Start','Nearest',
           *[name+s for name in MODES for s in (' leader',' gap')]])
    for (c,k),r,a in product(filters,rows,T.PAIRS):
        cells = data[r['site'],a,c,k]['cells']
        for start,branch in zip(STARTS,cells,strict=True):
            line(r['site'],r['near'],a,c,k,start,r['j'],
                 *(v for z in branch for v in (z['leader'],fmt(z['gap']))))
    effects,locations,grids = [],[],[]
    for group,sub in R.P.Q.strata(rows):
        for c,k in filters:
            labels,records = set(),[]
            for omit in [None,*sorted({r['galaxy'] for r in sub})]:
                keep = [r for r in sub if r['galaxy']!=omit]
                dropped = omit if omit is not None else 'none'
                key = group,c,k,dropped
                if (c,k)==('II','B'):
                    values = X.group_rms(keep,'control','CC','AB')[5:7]
                    grids.append((group,dropped,*map(fmt,values),U.direction(*values,'PK')))
                pairs = [[data[r['site'],n,c,k] for n in T.PAIRS] for r in keep]
                for i,start in enumerate(STARTS):
                    for m,mode in enumerate(MODES):
                        locations.append((*key,start,mode,*transitions(pairs,i,m)))
                def stack(d):
                    return np.stack([d['terms'],abs(d['terms'])],axis=2)
                avg = R.pooled([(r['galaxy'],[stack(d) for d in pair])
                                for r,pair in zip(keep,pairs,strict=True)])
                for i,start in enumerate(('Mean',*STARTS)):
                    for order,v in zip(ORDERS,avg[i],strict=True):
                        label = U.direction(*v[1],'PK')
                        labels.add(label)
                        records.append((*key,start,order,*map(fmt,v.ravel()),label))
            effects.extend((*rec,W.stable(labels)) for rec in records)
    table('Control grid','D-407 signed trial-contrast RMS on controls before combining '
          'with the injection. P is prediction and K the filter. This quantity is the '
          'same for every receiving context.', ['Group','Omit','P','K','Larger'])
    for row in grids:
        line(*row)
    table('Nearest wins','Lost and gained refer to each starting map. Repeat needs '
          'wins in both directions on a disk.',
          ['Group','Filter','Switch','Omit','Start','Change','Win','Repeat','Lost','Gained'])
    for row in locations:
        line(*row)
    table('Nearest margin effects','The first Mean averages starts and the second '
          'averages orders. Absolute values follow the indicated averages per direction. '
          'Average directions per disk, disks per galaxy and galaxies equally. Stable '
          'means the same magnitude lead across starts, orders, means and omissions.',
          ['Group','Filter','Switch','Omit','Start','Order','P','K','Abs P','Abs K','Larger','Stable'])
    for row in effects:
        line(*row)


if __name__=='__main__':
    report()
