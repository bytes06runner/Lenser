"""D-429. Screen a common covariance on the original development disks."""
from itertools import product
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_pool as J
from scripts import s3_arc_lens_refit_report as F

X,D,M,T,R = F.X,J.D,J.M,F.T,F.R
fmt,ratio,line,table = T.fmt,T.ratio,T.line,T.table
PRODUCER = '70cb3b8da4ecbf3c2bf459af89b1623d92370599'
PIN = 'bfc1127ca627728be500e98d8ddaf417f64b6db2'
FIELDS = ('direct','lift','peak','gap','target')


def normalize(cells):
    """Use the full observation for scoring and the split for checks only."""
    if len(cells)!=2:
        raise ValueError('wrong exposure count')
    q,e = (np.array([v[k] for v in cells]) for k in ('observed','energy'))
    if (q.ndim!=2 or q.shape!=e.shape or q.shape[1]<2 or not np.isfinite([q,e]).all()
            or (e<=0).any()):
        raise ValueError('invalid paired scores')
    full = q.mean(axis=0)/np.sqrt(e.mean(axis=0))
    R.close(full,q.sum(axis=0)/np.sqrt(len(q)*e.sum(axis=0)))
    smooth,signal,noise = X.T.components(cells)
    np.testing.assert_array_equal(noise,0.)
    R.close(full,signal+smooth)
    return full,np.stack([signal,smooth])


def read():
    out = {}
    spec = yaml.safe_load(M.X.CONFIG.read_text())
    for part in range(spec['shards']):
        for scene in (0,1):
            batch = part*2+scene
            src = J.path(batch)
            if D.file_sha256(src)!=D.B.D.committed_sha(PIN,str(src.relative_to(ROOT))):
                raise ValueError('changed D-429 results')
            doc = D.read_results(src)
            seed = doc['provenance']['seed']
            rows,cfg = X.archive(part,spec,seed)
            expected = dict(cfg,part=part,parent407=D.file_sha256(M.X.path(part)),
                            steps411=list(M.U.STEPS),batch429=batch,modes429=list(J.MODES),
                            metric429='mean covariance across exterior exposures within scene')
            if (D.B.D.archive(doc,J.__file__,seed)!=expected or not doc['results']['complete']
                    or doc['provenance']['git_commit']!=PRODUCER):
                raise ValueError('wrong producer or configuration')
            parent = [r for r in rows if r['scene']==scene]
            for new,old in zip(doc['results']['rows'],parent,strict=True):
                z, = new['records']
                a, = old['records']
                site = f"{old['galaxy']}/{a['site']}"
                if (new['galaxy']!=old['galaxy'] or z['site']!=a['site'] or new['scene']!=scene
                        or set(z['pairs'])!=set(M.PAIRS)):
                    raise ValueError('wrong scene')
                for n in M.PAIRS:
                    pair = z['pairs'][n]
                    for item,ref,fit in zip(pair,a['streams'][n],a['cells']['CC'][n+n],strict=True):
                        if item['draw']!={k:ref[k] for k in ('key','normals','fit')}:
                            raise ValueError('wrong fit')
                        D.B.D.check(item['Native'],fit)
                    for mode in J.MODES:
                        key = site,n,mode,scene
                        if key in out:
                            raise ValueError('duplicate scene')
                        out[key] = normalize([v[mode] for v in pair])
                        if not scene:
                            np.testing.assert_array_equal(out[key][1][0],0.)
    return out


def evaluate(r,inj,ctrl):
    full,parts = inj
    ref,_ = ctrl
    j = r['j']
    peak = max(0.,ref.max())
    direct = parts[0]
    v = T.F.position(full,r)
    v.update(peak=peak,clear=v['near'] and R.L.cmp(full[j],peak)=='+',
             target=full[j],lift=full[j]-ref[j],direct=direct[j],
             direct_win=T.F.position(direct,r)['near'],parts=parts,full=full)
    return v


def difference(a,b):
    if a['j']!=b['j'] or a['full'].shape!=b['full'].shape:
        raise ValueError('different grid')
    x,y = (np.r_[z['full'],0.] for z in (a,b))
    change = np.pad(b['parts']-a['parts'],((0,0),(0,1)))
    for j in range(len(x)-1):
        ids,top = T.exact_rivals(x,j)
        new,peak = T.exact_rivals(y,j)
        for state,expected in ((a,ids),(b,new)):
            components = np.r_[state['parts'].sum(axis=0),0.]
            np.testing.assert_array_equal(T.exact_rivals(components,j)[0],expected)
        actual = T.movement(a['parts'],b['parts'],j)
        fixed = change[:,j]-change[:,ids].mean(axis=1)
        R.close(actual,[*fixed,peak-y[ids].mean(),(y[j]-peak)-(x[j]-top)])
        if j==a['j']:
            v = actual
    d = np.array([b[k]-a[k] for k in FIELDS])
    R.close(v[-1],d[FIELDS.index('gap')])
    R.close(d[-1],(b['parts']-a['parts'])[:,a['j']].sum())
    return np.r_[d,v[:3]]


def inputs():
    maps = read()
    rows = X.records()
    F.G.locations(rows)
    data = {}
    for r,n in product(rows,M.PAIRS):
        item = data[r['site'],n] = {}
        for mode in J.MODES:
            vals = [maps.pop((r['site'],n,mode,i)) for i in (0,1)]
            if mode=='Native':
                for scene,(full,parts) in zip(X.Q.SCENES,vals,strict=True):
                    ref = r['refits'][scene]['CC'][n+n]
                    R.P.Q.check_order(ref.sum(axis=0),full)
                    R.close(parts,ref[[1,0]])
            item[mode] = dict(evaluate(r,vals[1],vals[0]),j=r['j'])
        item['delta'] = difference(*(item[mode] for mode in J.MODES))
    if maps:
        raise ValueError('unused scene')
    return rows,data


def trend(d,k):
    return T.change_label(d['Native'][k],d['Pool'][k])


def lost(d,k):
    return d['Native'][k] and not d['Pool'][k]


def repeat(pair,mode,k):
    return all(d[mode][k] for d in pair)


def gains(pair):
    return repeat(pair,'Pool','clear') and not repeat(pair,'Native','near')


def group(sub,data):
    pairs = [[data[r['site'],n] for n in M.PAIRS] for r in sub]
    seq = [d for pair in pairs for d in pair]
    mean = R.pooled([(r['galaxy'],[d['delta'] for d in pair])
                     for r,pair in zip(sub,pairs,strict=True)])
    R.close(mean[3],mean[5]+mean[6]-mean[7])
    return pairs,seq,mean


def improves(sub,pairs,delta):
    def margin(mode):
        return R.pooled([(r['galaxy'],[d[mode]['gap'] for d in pair])
                         for r,pair in zip(sub,pairs,strict=True)])
    a,b = map(margin,J.MODES)
    R.close(b-a,delta[3])
    return T.change_label(a,b)=='+'


def gates(pairs,near,whole,margin_checks):
    return {
        'New nearby repeated nearest above control':any(gains(p) for p in pairs),
        'Keep nearby nearest wins':not any(lost(d,'near') for d in near),
        'Keep nearby regional wins':not any(lost(d,'region') for d in near),
        'Protect nearby signed direct target':all(trend(d,'direct')!='-' for d in near),
        'Protect nearby paired lift':all(trend(d,'lift')!='-' for d in near),
        'No increased control maximum anywhere':all(trend(d,'peak')!='+' for d in whole),
        'Nearby mean margin improves including omissions':all(margin_checks)
    }



def report():
    rows,data = inputs()
    print('# D-429 · Pool the pixel covariance within each scene\n')
    print('[Protocol](../research/P6_arc_lens_pool.md) · [D-428](P6_arc_lens_metric.md)\n')
    print('Existing simulated development disks. Native uses each exterior fit’s own '
          'covariance. Pool uses the mean over all exterior fits on that scene and disk. '
          'Neither uses the matched twin to score. A and B share clean hidden light '
          'and Pool also shares fitted weights. These are dependent comparisons. '
          'A nearest win requires a unique positive peak at the closest trial. '
          'A regional win uses the inherited radius. Clear is a nearest win above '
          'the matched control maximum and zero.\n')
    table('Individual outcomes','Direct uses the known injection. Lift subtracts '
          'the control at the same target. Gap subtracts the strongest rival or zero '
          'from the full target. The control peak includes zero.',
          ['Disk','Nearby','Pair','Mode','Nearest','Leader','Rivals','Target','Gap',
           'Direct','Lift','Control peak','Direct win','Nearest win','Regional','Clear'])
    for r,n,mode in product(rows,M.PAIRS,J.MODES):
        z = data[r['site'],n][mode]
        line(r['site'],r['near'],n,mode,r['j'],z['leader'],z['rivals'],
             *[fmt(z[k]) for k in ('target','gap','direct','lift','peak')],
             z['direct_win'],z['near'],z['region'],z['clear'])
    table('Margin accounting','Pool minus Native. Compare the target with the original '
          'best rival. Average exact ties. Subtract the reopening cost to recover the '
          'actual margin change. Fixed direct and fixed smooth are target-minus-rival '
          'changes. The remaining columns measure changes at the target or control peak.',
          ['Disk','Nearby','Pair','Direct','Lift','Peak','Gap','Target',
           'Fixed direct','Fixed smooth','Reopening cost'])
    for r,n in product(rows,M.PAIRS):
        line(r['site'],r['near'],n,*map(fmt,data[r['site'],n]['delta']))
    table('Nearest and regional results','Repeat requires both pairs on the same disk. '
          'Losses and gains count individual pairs against Native.',
          ['Group','Omit','Mode','Direct win','Nearest','Regional','Clear',
           'Repeat nearest','Repeat clear','Nearest lost','Nearest gained','Regional lost','Regional gained'])
    means,checks,counts = [],[],[]
    for name,sub in R.P.Q.strata(rows):
        for omit in [None,*sorted({r['galaxy'] for r in sub})]:
            keep = [r for r in sub if r['galaxy']!=omit]
            pairs,seq,delta = group(keep,data)
            key = name,omit if omit is not None else 'none'
            for mode in J.MODES:
                line(*key,mode,*(ratio(d[mode][k] for d in seq)
                                for k in ('direct_win','near','region','clear')),
                     *(ratio(repeat(p,mode,k) for p in pairs) for k in ('near','clear')),
                     ratio(d['Native']['near'] and not d[mode]['near'] for d in seq),
                     ratio(d[mode]['near'] and not d['Native']['near'] for d in seq),
                     ratio(d['Native']['region'] and not d[mode]['region'] for d in seq),
                     ratio(d[mode]['region'] and not d['Native']['region'] for d in seq))
            means.append((*key,*map(fmt,delta)))
            counts.append((*key,ratio(trend(d,'direct')=='-' for d in seq),
                           ratio(trend(d,'lift')=='-' for d in seq),
                           ratio(trend(d,'peak')=='+' for d in seq),
                           ratio(trend(d,'gap')=='+' for d in seq),
                           ratio(gains(p) for p in pairs)))
            if name=='Nearby':
                checks.append(improves(keep,pairs,delta))
    table('Mean changes','Signed changes, averaging pairs per disk, disks per galaxy '
          'and galaxies equally. Same definitions as the individual margin accounting.',
          ['Group','Omit','Direct','Lift','Peak','Gap','Target',
           'Fixed direct','Fixed smooth','Reopening cost'])
    for v in means:
        line(*v)
    table('Response checks','Counts of changes beyond the inherited tolerance. '
          'New repeat requires a repeated nearest win above control where Native '
          'lacked a repeated nearest win.',
          ['Group','Omit','Direct down','Lift down','Control up','Gap up','New repeat'])
    for v in counts:
        line(*v)
    near = dict(R.P.Q.strata(rows))['Nearby']
    pairs,seq,_ = group(near,data)
    decisions = gates(pairs,seq,group(rows,data)[1],checks)
    table('Screen','Every requirement must pass before independent development testing.',
          ['Requirement','Pass'])
    for rule,value in decisions.items():
        line(rule,value)
    line('Carry forward',all(decisions.values()))


if __name__=='__main__':
    report()
