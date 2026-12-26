"""D-426. Test native control reference transfer between opposite exterior fits."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_response_report as P

T,U,R,W = P.T,P.U,P.R,P.W
line,table,fmt,ratio = T.line,T.table,T.fmt,T.ratio
MODES = ('F','HP','Same','Shift','Cross')
ORDERS = ('Mean','U first','V first')


def moments(z):
    """Mean square of distinct trial differences, then mean square against zero."""
    if z.ndim!=1 or len(z)<2 or not np.isfinite(z).all():
        raise ValueError('bad grid')
    a,b = np.triu_indices(len(z),1)
    contrast = 2*np.var(z,ddof=1)
    R.close(contrast,np.mean((z[a]-z[b])**2))
    return np.array([contrast,np.mean(z*z)])


def contrasts(full,m,ca,cb):
    if full.ndim!=1 or len(full)<2 or not np.isfinite([full,m,ca,cb]).all():
        raise ValueError('invalid projections')
    hp,u,v = full-m,m-ca,ca-cb
    same,cross,shift = full-ca,full-cb,hp+v
    R.close([hp+u,hp+u+v,shift+u],[same,cross,cross])
    err = np.stack([moments(z) for z in (m,u,u+v)])
    R.close(err[2],moments(m-cb))
    return dict(F=full,HP=hp,Same=same,Shift=shift,Cross=cross),v,err


def prepare():
    if len(T.PAIRS)!=2 or len(set(T.PAIRS))!=2:
        raise ValueError('expected opposite pairs')
    raw = U.archive()
    out = {}
    filters = tuple(product(('II','IC','CI','CC'),T.SUFFIX))
    for (site,n),cells in raw.items():
        other, = (p for p in T.PAIRS if p!=n)
        def native(source):
            q,e = source['CCC','J']
            return q[:,1].mean(axis=0)/np.sqrt(e.mean(axis=0))
        ca,cb = native(cells),native(raw[site,other])
        for c,k in filters:
            q,e = cells['I'+c,k]
            y,ec = cells['C'+c,k]
            np.testing.assert_array_equal(e,ec)
            np.testing.assert_array_equal(q[:,0],y[:,0])
            scale = np.sqrt(e.mean(axis=0))
            f = q.mean(axis=0).sum(axis=0)/scale
            m = y[:,1].mean(axis=0)/scale
            if c=='CC' and k=='J':
                R.close(m,ca)
            result = contrasts(f,m,ca,cb)
            reference = P.fixed_filter(cells['I'+c,k],cells['C'+c,k])
            for mode in ('F','HP'):
                R.P.Q.check_order(result[0][mode],reference[mode])
            out[site,n,c,k] = result
    for (site,n,c,k),(x,v,err) in out.items():
        other, = (p for p in T.PAIRS if p!=n)
        y,u,_ = out[site,other,c,k]
        R.close(u,-v)
        R.close(x['Same']+y['Same'],x['Cross']+y['Cross'])
    return out,filters


def evaluate(r,x,v,err):
    pos = {name:T.F.position(z,r) for name,z in x.items()}
    order = ('HP','Same','Shift','Cross')
    j = r['j']
    gaps = np.array([x[k][j]-max(0.,np.delete(x[k],j).max()) for k in order])
    R.close(gaps,[pos[k]['gap'] for k in order])
    effects = P.split(*gaps)
    ref = max(0.,v.max())
    clear = pos['Cross']['near'] and R.L.cmp(x['Cross'][j],ref)=='+'
    return dict(pos=pos,err=err,terms=effects,ref=ref,clear=clear)


def inputs():
    maps,filters = prepare()
    rows,prior,old_filters = P.inputs()
    if filters!=old_filters:
        raise ValueError('different filters')
    data = {}
    for r,n in product(rows,T.PAIRS):
        for c,k in filters:
            key = r['site'],n,c,k
            x,v,err = maps.pop(key)
            item = data[key] = evaluate(r,x,v,err)
            for mode in ('F','HP'):
                a,b = item['pos'][mode],prior[key]['pos'][mode]
                R.close(a['gap'],b['gap'])
                if any(a[i]!=b[i] for i in ('leader','near','rivals')):
                    raise ValueError('different D-425 winner or tie')
    if maps:
        raise ValueError('unused inputs')
    return rows,data,filters


def individual(rows,data,filters):
    table('Individual contrasts','The direction names the receiving pair. '
          'Columns show the winning trial and gap for each map. V max includes zero. '
          'Clear requires a Cross nearest win above that reference.',
          ['Disk','Nearby','Pair','Filter','Switch','j',*[name+s for name in MODES for s in (' peak',' gap')],
           'V max','Clear'])
    for (c,k),r,n in product(filters,rows,T.PAIRS):
        d = data[r['site'],n,c,k]
        v = d['pos']
        line(r['site'],r['near'],n,c,k,r['j'],
             *(a for m in MODES for a in (v[m]['leader'],fmt(v[m]['gap']))),fmt(d['ref']),d['clear'])


def pool(sub,data,c,k):
    pairs = [[data[r['site'],n,c,k] for n in T.PAIRS] for r in sub]
    def mean(fn):
        return R.pooled([(r['galaxy'],[fn(d) for d in pair])
                         for r,pair in zip(sub,pairs,strict=True)])
    rms = np.sqrt(mean(lambda d:d['err']))
    effects = mean(lambda d:np.stack([d['terms'],abs(d['terms'])]))
    return pairs,rms,effects


def summary(rows,data,filters):
    errors,locations,paths = [],[],[]
    for group,sub in R.P.Q.strata(rows):
        for c,k in filters:
            labels,records,checks = set(),[],[]
            for omit in [None,*sorted({r['galaxy'] for r in sub})]:
                subset = [r for r in sub if r['galaxy']!=omit]
                pairs,rms,effects = pool(subset,data,c,k)
                seq = [d for pair in pairs for d in pair]
                key = group,c,k,omit if omit is not None else 'none'
                better = [T.change_label(a,b)=='-' for a,b in zip(rms[0],rms[2],strict=True)]
                checks.append((*key,*map(fmt,rms.ravel()),*better))
                for m in MODES:
                    wins = [d['pos'][m]['near'] for d in seq]
                    baseline = [d['pos']['HP']['near'] for d in seq]
                    locations.append((*key,m,ratio(wins),
                        ratio(all(d['pos'][m]['near'] for d in pair) for pair in pairs),
                        ratio(a and not b for a,b in zip(baseline,wins,strict=True)),
                        ratio(b and not a for a,b in zip(baseline,wins,strict=True)),
                        ratio(d['clear'] for d in seq) if m=='Cross' else 'N/A',
                        ratio(all(d['clear'] for d in pair) for pair in pairs) if m=='Cross' else 'N/A'))
                for order,z in zip(ORDERS,effects.transpose(1,0,2),strict=True):
                    label = U.direction(*z[1],'UV')
                    labels.add(label)
                    records.append((*key,order,*map(fmt,z.ravel()),label))
            stable = all(a and b for *_,a,b in checks)
            errors.extend((*check,stable) for check in checks)
            paths.extend((*record,W.stable(labels)) for record in records)
    table('Prediction error','Contrast uses distinct trial differences. Raw includes '
          'offsets relative to zero. Average squares within pairs of directions, disks '
          'within galaxies and galaxies equally before rooting. Better compares Cross '
          'with predicting zero. Consistent requires both measures and all omissions.',
          ['Group','Filter','Switch','Omit','Zero contrast','Zero raw','Same contrast',
           'Same raw','Cross contrast','Cross raw','Contrast better','Raw better','Consistent'])
    for row in errors:
        line(*row)
    table('Location checks','Loss and gain are relative to HP. Repeat needs wins in both '
          'directions on a disk. Clear and repeat clear use the corresponding V maximum.',
          ['Group','Filter','Switch','Omit','Map','Win','Repeat','Lost','Gained','Clear','Repeat clear'])
    for row in locations:
        line(*row)
    table('Nearest gap attribution from HP to Cross','Take absolute effects per direction '
          'after each indicated order calculation. The stable mean magnitude lead must '
          'survive the paths, order mean and every galaxy omission.',
          ['Group','Filter','Switch','Omit','Order','U','V','Abs U','Abs V','Larger','Stable'])
    for row in paths:
        line(*row)


def gate(pair):
    def wins(mode):
        return [d['pos'][mode]['near'] for d in pair]
    hp,cross = wins('HP'),wins('Cross')
    preserve = all(not a or b for a,b in zip(hp,cross,strict=True))
    repeat = not all(hp) or all(cross)
    recovery = all(d['clear'] for d in pair) and not all(wins('F'))
    return preserve,repeat,recovery


def screen(rows,data,filters):
    sub = dict(R.P.Q.strata(rows))['Nearby']
    table('Follow-up screen on nearby disks','Keep requires preserving every HP win. '
          'Repeat requires preserving HP repeats. Recover means repeated Cross clearance '
          'on a disk without repeated F nearest wins. Screen requires both RMS checks '
          'through omissions, both preservation checks on every disk, and some recovery. '
          'Only II B is primary.',
          ['Filter','Switch','Disk','Keep','Repeat','Recover','Consistent RMS','Screen'])
    for c,k in filters:
        checks = []
        for omit in [None,*sorted({r['galaxy'] for r in sub})]:
            subset = [r for r in sub if r['galaxy']!=omit]
            pairs,rms,_ = pool(subset,data,c,k)
            checks.extend(T.change_label(a,b)=='-' for a,b in zip(rms[0],rms[2],strict=True))
            if omit is None:
                outcomes = [gate(pair) for pair in pairs]
        ok = all(checks) and all(a and b for a,b,_ in outcomes) and any(z for _,_,z in outcomes)
        for r,v in zip(sub,outcomes,strict=True):
            line(c,k,r['site'],*v,all(checks),ok)


def report():
    rows,data,filters = inputs()
    print('# D-426 · Can another exterior fit reproduce the misleading control score?\n')
    print('[Protocol](../research/P6_arc_lens_reference.md) · [D-425](P6_arc_lens_response.md)\n')
    print('Known simulation twins. Exposure pairs share clean hidden light. II B is '
          'the original injected filter. Letters select template and measurement from '
          'injected I or control C. S switches source uncertainty, L lens, J both. '
          'F is full, HP removes the control residual under the receiving filter. '
          'Same subtracts the native control from the same pair and Cross uses the '
          'opposite pair. U is the same-pair filter difference. V is native control '
          'variation. Shift adds only V to HP. These maps require a no-halo twin. '
          'The gap uses the best other trial or zero. No blind performance claim.\n')
    individual(rows,data,filters)
    summary(rows,data,filters)
    screen(rows,data,filters)


if __name__=='__main__':
    report()
