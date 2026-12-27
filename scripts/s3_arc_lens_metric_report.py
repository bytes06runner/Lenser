"""D-428. Split the reference filter effect by pattern and covariance."""
from itertools import product
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_metric as M
from scripts import s3_arc_lens_refit_report as F

P,U,T,R,W,D = F.P,F.U,F.T,F.R,F.W,M.D
fmt,ratio,line,table = T.fmt,T.ratio,T.line,T.table
PIN = '35f7646b7c62f9de7cabf945c31d6011eaf354bc'
PRODUCER = '7bc4c5811cc081f3ba07b941c15ba09fa9c87b94'
PRED = ('Opposite','Receiving')
ORDERS = ('Mean','T first','W first')
MODES = ('Start','Pattern','Weights','Both')


def scores(exposures):
    if len(exposures)!=2 or any(set(x['cells'])!=set(M.CODES) for x in exposures):
        raise ValueError('wrong exposure roster')
    out = {}
    for code in M.CODES:
        q,e = (np.array([x['cells'][code][k] for x in exposures]) for k in ('q','energy'))
        if (q.ndim!=2 or q.shape!=e.shape or q.shape[1]<2 or not np.isfinite([q,e]).all()
                or (e<=0).any()):
            raise ValueError('bad input')
        other = next(v for v in M.PAIRS if v!=code[0])+code[1:]
        np.testing.assert_array_equal(e,[x['cells'][other]['energy'] for x in exposures])
        out[code] = q.mean(axis=0)/np.sqrt(e.mean(axis=0))
        if not np.isfinite(out[code]).all() or out[code].shape!=out[M.CODES[0]].shape:
            raise ValueError('inconsistent normalized grids')
        R.close(out[code],q.sum(axis=0)/np.sqrt(len(q)*e.sum(axis=0)))
    return out


def read():
    result = {}
    spec = yaml.safe_load(M.X.CONFIG.read_text())
    for part in range(spec['shards']):
        src = M.path(part)
        if D.file_sha256(src)!=D.B.D.committed_sha(PIN,str(src.relative_to(ROOT))):
            raise ValueError('archive hash mismatch')
        doc = D.read_results(src)
        seed = doc['provenance']['seed']
        rows,cfg = F.X.archive(part,spec,seed)
        expected = dict(cfg,part=part,parent407=D.file_sha256(M.X.path(part)),
                        steps411=list(M.U.STEPS),codes428=list(M.CODES),
                        order428='control prediction pattern covariance')
        if (D.B.D.archive(doc,M.__file__,seed)!=expected or not doc['results']['complete']
                or doc['provenance']['git_commit']!=PRODUCER):
            raise ValueError('wrong replay')
        controls = [r for r in rows if r['scene']==0]
        for new,old in zip(doc['results']['rows'],controls,strict=True):
            z, = new['records']
            a, = old['records']
            key = f"{old['galaxy']}/{a['site']}"
            if z['site']!=a['site'] or new['galaxy']!=old['galaxy'] or key in result:
                raise ValueError('bad match')
            for i,v in enumerate(z['exposures']):
                for n,draw in zip(M.PAIRS,v['draws'],strict=True):
                    if draw!={k:a['streams'][n][i][k] for k in ('key','normals','fit')}:
                        raise ValueError('changed fit')
                M.check(v['cells'],a['cells']['CC'],i)
            result[key] = scores(z['exposures'])
    return result


def corners(controls,a,b):
    """Opposite prediction for prediction-first and receiving for filter-first."""
    base = controls[a*3]
    return np.array([[base-controls[p+t+w] for t,w in ((a,a),(b,a),(a,b),(b,b))]
                     for p in (b,a)])


def with_mean(values,axis):
    return np.concatenate([values.mean(axis=axis,keepdims=True),values],axis=axis)


def nested(gaps,ref):
    if gaps.shape!=(2,2,4) or ref.shape!=(3,3,2) or not np.isfinite(gaps).all():
        raise ValueError('bad margins')
    raw = np.array([[P.split(*path) for path in start] for start in gaps])
    terms = with_mean(with_mean(raw,0),1)
    for path in terms.transpose(2,0,1,3):
        R.close(path.sum(axis=-1),ref[:,:,1])
    return terms


def evaluate(r,maps,delta,old):
    cells = []
    for i,start in enumerate(F.STARTS):
        branches = []
        for d,ends in zip(delta,((1,3),(0,2)),strict=True):
            pos = [T.F.position(maps[start]+v,r) for v in d]
            for j,k in zip((0,3),ends,strict=True):
                prior = old['cells'][i][k]
                if any(pos[j][s]!=prior[s] for s in ('leader','near','rivals')):
                    raise ValueError('changed D-427 rank')
                R.close(pos[j]['gap'],prior['gap'])
            branches.append(pos)
        cells.append(branches)
    gaps = np.array([[[z['gap'] for z in branch] for branch in v] for v in cells])
    return dict(cells=cells,terms=nested(gaps,old['terms']))


def inputs():
    ctrl = read()
    maps,filters = F.L.prepare()
    rows,prior,previous = F.inputs()
    if previous!=filters or set(maps)!=set(prior):
        raise ValueError('incorrect roster')
    data = {}
    for r in rows:
        z = ctrl.pop(r['site'])
        for a,b in (M.PAIRS,M.PAIRS[::-1]):
            ref = F.X.matrix(r,'control','CC',a+b)
            for i,(p,t) in enumerate(((a,a),(b,a),(a,b),(b,b))):
                R.P.Q.check_order(ref[i],z[p+t+t])
            delta = corners(z,a,b)
            R.close(delta[:,[0,3]],F.changes(ref)[[[1,3],[0,2]]])
            for c,k in filters:
                key = r['site'],a,c,k
                data[key] = evaluate(r,maps[key][0],delta,prior[key])
    if ctrl or set(data)!=set(maps):
        raise ValueError('unused inputs')
    return rows,data,filters



def transitions(pairs,i,j,m):
    def win(d,index):
        return d['cells'][i][j][index]['near']
    before = [win(d,0) for pair in pairs for d in pair]
    after = [win(d,m) for pair in pairs for d in pair]
    return (ratio(after),ratio(all(win(d,m) for d in pair) for pair in pairs),
            ratio(a and not b for a,b in zip(before,after,strict=True)),
            ratio(b and not a for a,b in zip(before,after,strict=True)))


def individual(rows,data,filters):
    table('Individual results','The pair is the receiving direction. Prediction '
          'chooses the control prediction. Each path starts with the receiving '
          'control pattern and weights. Each gap uses the strongest rival including zero.',
          ['Disk','Nearby','Pair','Filter','Switch','Outer start','Prediction','Nearest',
           *[name+s for name in MODES for s in (' leader',' gap')]])
    for (c,k),r,a in product(filters,rows,M.PAIRS):
        cells = data[r['site'],a,c,k]['cells']
        for start,branches in zip(F.STARTS,cells,strict=True):
            for pred,branch in zip(PRED,branches,strict=True):
                line(r['site'],r['near'],a,c,k,start,pred,r['j'],
                     *(v for z in branch for v in (z['leader'],fmt(z['gap']))))


def aggregate(keep,pairs):
    def pair_terms(d):
        z = d['terms']
        return np.stack([z,abs(z)],axis=-2)
    return R.pooled([(r['galaxy'],[pair_terms(d) for d in pair])
                     for r,pair in zip(keep,pairs,strict=True)])


def summary(rows,data,filters):
    effects,locations = [],[]
    for group,sub in R.P.Q.strata(rows):
        for c,k in filters:
            labels,records = set(),[]
            for omit in [None,*sorted({r['galaxy'] for r in sub})]:
                keep = [r for r in sub if r['galaxy']!=omit]
                key = group,c,k,omit if omit is not None else 'none'
                pairs = [[data[r['site'],n,c,k] for n in M.PAIRS] for r in keep]
                for i,start in enumerate(F.STARTS):
                    for j,pred in enumerate(PRED):
                        for m,mode in enumerate(MODES):
                            locations.append((*key,start,pred,mode,*transitions(pairs,i,j,m)))
                avg = aggregate(keep,pairs)
                for i,start in enumerate(('Mean',*F.STARTS)):
                    for j,pred in enumerate(('Mean',*PRED)):
                        for order,v in zip(ORDERS,avg[i,j],strict=True):
                            label = U.direction(*v[1],'TW')
                            labels.add(label)
                            records.append((*key,start,pred,order,*map(fmt,v.ravel()),label))
            effects.extend((*rec,W.stable(labels)) for rec in records)
    table('Nearest wins','Lost and gained refer to Start within the same prediction. '
          'Repeat requires both directions on one disk.',
          ['Group','Filter','Switch','Omit','Outer start','Prediction','Change',
           'Win','Repeat','Lost','Gained'])
    for row in locations:
        line(*row)
    table('Nearest margin contributions','T changes the transferred pattern, W changes '
          'pixel weighting and its normalization. Mean averages over the specified '
          'dimension before absolute values. Average directions per disk, disks per '
          'galaxy and galaxies equally. Stable requires a consistent magnitude lead '
          'across starts, predictions, paths, means and omissions.',
          ['Group','Filter','Switch','Omit','Outer start','Prediction','Order',
           'T','W','Abs T','Abs W','Larger','Stable'])
    for row in effects:
        line(*row)


def report():
    rows,data,filters = inputs()
    print('# D-428 · Pattern and pixel weights in the control filter\n')
    print('[Protocol](../research/P6_arc_lens_metric.md) · [D-427](P6_arc_lens_refit.md)\n')
    print('Previously examined simulations with clean hidden targets. Primary Nearby '
          'II B holds the original injected filter fixed. I or C selects injected '
          'or control template and measurement. S switches source uncertainty, L lens, '
          'J both. Same starts from subtraction of the native matched control and HP '
          'removes the residual under the receiving filter. Opposite changes the '
          'control prediction before changing the filter. Receiving keeps that '
          'prediction fixed at the original pair. All comparisons require a twin.\n')
    individual(rows,data,filters)
    summary(rows,data,filters)


if __name__=='__main__':
    report()
