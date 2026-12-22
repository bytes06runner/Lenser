"""D-415. Account for moving rivals and isolate a conditional prediction change."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_cross_report as R, s3_arc_lens_rivals_report as B

L, A, P = R.L, R.A, R.P
table, line, fmt, ratio = L.table, L.line, L.fmt, L.ratio
MAPS = ('J','S','S fixed','X','X fixed')


def construct(values):
    """For one donor, rows of D give alternate predictions, columns give filters."""
    R.close(values[1]-values[0],values[2])
    d = values[2]
    terms = R.split(d[:2])
    pieces = np.stack([d[0,0],terms[0],terms[1],d[2,1]])
    change = d[1,1]+d[2,1]
    fixed = d[0,1]+d[2,1]
    R.close(pieces.sum(axis=0),change)
    R.close(change-fixed,terms[6])
    R.close(change-fixed,terms[0]+terms[2]/2)
    return pieces,change,fixed


def account(base, new, pieces, j):
    if (base.ndim!=1 or len(base)<2 or new.shape!=base.shape or
            pieces.shape!=(4,len(base)) or not np.isfinite(pieces).all() or
            not np.isfinite([base,new]).all() or not 0<=j<len(base)):
        raise ValueError('invalid trial grid')
    R.close(pieces.sum(axis=0),new-base)
    n = len(base)
    x,y = np.pad(np.stack([base,new]),((0,0),(0,1)))
    z = np.pad(pieces,((0,0),(0,1)))
    first,u = B.rivals(x,j)
    last,v = B.rivals(y,j)
    penalty = v-y[first].mean()
    reverse = u-x[last].mean()
    if min(penalty,reverse)<-1e-10:
        raise ValueError('negative switching cost')
    change = (y[j]-v)-(x[j]-u)
    at,old = z[:,j],z[:,first].mean(axis=1)
    R.close((at-old).sum()-penalty+(u-x[first].mean()),change)
    R.close((at-z[:,last].mean(axis=1)).sum()+reverse-(v-y[last].mean()),change)
    R.close((at-old).sum()-penalty,change)
    return dict(before=B.labels(first,n),after=B.labels(last,n),at=at,old=old,
                effect=at-old,penalty=penalty,move=change)


def outcome(control,full,r):
    j = r['j']
    t = A.R.trial(dict(control=control,full=full),r['d'],r['inside'])
    v = t['full']
    return dict(peak=v['peak'], nearest=v['nearest'], win=v['win'], distinct=t['distinct'],
                ctrl=max(0.,max(control)),lift=full[j]-control[j],
                gap=full[j]-max(0.,np.delete(full,j).max()))


def replay(r):
    old = [L.replay(fit) for fit in r['fits']]
    donors = [construct(R.average(r['cross'][name])) for name in L.PAIRS]
    results = []
    for i,name in enumerate(L.PAIRS):
        ctrl, full = (v['scores'][i] for v in old)
        base = full[0]
        maps = {'J':(ctrl[0],base)}
        pieces = {}
        for label,m,b in [('S',1,i),('X',2,1-i)]:
            parts,change,fixed = donors[b]
            P.Q.check_order(base+change,full[m])
            P.Q.check_order(ctrl[0]+parts[0],ctrl[m])
            maps[label] = (ctrl[m],base+change)
            maps[label+' fixed'] = (ctrl[m],base+fixed)
            pieces[label] = parts
        # Use the known nearest trial only after defining the entire comparison.
        outcome_by_map = {k:outcome(c,x,r) for k,(c,x) in maps.items()}
        detail = {}
        for label in pieces:
            z = account(base,maps[label][1],pieces[label],r['j'])
            z['fixed'] = B.labels(B.rivals(np.r_[maps[label+' fixed'][1],0.],r['j'])[0],len(base))
            R.close(z['move'],outcome_by_map[label]['gap']-outcome_by_map['J']['gap'])
            if label=='S':
                prev = B.replay(r,name)
                P.S.close([z['move'],z['penalty']],[prev['move'],prev['penalty']])
                if (z['before'],z['after'])!=(prev['old'],prev['new']):
                    raise ValueError('D-412 competitor changed')
            detail[label] = z
        safety = L.safety(r,dict(zip(L.SCENES,old,strict=True)),i)
        for m,label in enumerate(L.MAPS):
            prev = safety[m]
            v = outcome_by_map[label]
            P.S.close([v['gap'],v['lift'],v['ctrl']],[prev['gap'],prev['paired'],prev['control']])
            if any(v[k]!=prev[k] for k in ('peak','nearest','win','distinct')):
                raise ValueError('D-413 winner changed')
        results.append((outcome_by_map,detail))
    return results


def measures(result,label):
    maps,detail = result
    z = detail[label]
    fixed = maps[label+' fixed']
    return np.r_[z['effect'],z['penalty'],z['move'],abs(z['effect']),
                 fixed['gap']-maps[label]['gap'],fixed['gap']-maps['J']['gap'],
                 fixed['lift']-maps[label]['lift']]

def rises(x,y):
    return x>y and not np.isclose(x,y,atol=1e-7,rtol=1e-7)


def transitions(disks, fixed, parent):
    def gain(v, k, a, b):
        return v[a][k] and not v[b][k]
    counts = [ratio(gain(v,k,a,b) for disk in disks for v in disk)
              for k in ('nearest','win','distinct') for a,b in ((fixed,parent),(parent,fixed))]
    counts.append(ratio(all(gain(v,'nearest',fixed,parent) for v in disk) for disk in disks))
    return counts


def report(rows):
    # Recheck D-414 identities and all pair labels before building the summary.
    for r in rows:
        R.replay(r)
    data = {r['site']:replay(r) for r in rows}
    print('# D-415 · From a paired score to a winning location\n')
    print('[Protocol](../research/P6_arc_lens_margin.md) · [Crossed inputs](P6_arc_lens_cross.md)\n')
    print('Development diagnostics with shared clean hidden light. S adds the same pair’s '
          'change to J. X adds the other pair’s change. Fixed uses the matched control '
          'prediction only in that change. It requires simulation information.\n')
    table('Nearest margin accounting', 'C is control movement, P prediction, F filter and H '
          'direct halo. Each is target minus original rival. Their sum less the switch cost '
          'is the change in margin vs J. Absolute columns take magnitudes before averaging. '
          'Average pairs per disk, disks per galaxy and galaxies equally. Recovery compares '
          'fixed with its unfixed map. Lift is injected minus control at the nearest trial.',
          ['Group','Omit','Map','C','P','F','H','Cost','Margin vs J','Abs C','Abs P','Abs F',
           'Abs H','Margin recovery','Fixed margin vs J','Lift recovery'])
    for group,sub in P.Q.strata(rows):
        for omit in [None,*sorted({r['galaxy'] for r in sub})]:
            for label in ('S','X'):
                v = R.pooled([(r['galaxy'],[measures(x,label) for x in data[r['site']]])
                              for r in sub if r['galaxy']!=omit])
                line(group,omit or 'None',label,*(fmt(x) for x in v))
    table('Location checks','Raw dependent directions. Repeat counts disks winning nearest '
          'on both pairs. Distinct requires a regional win above the control maximum and a '
          'quiet control there. Gains and losses compare fixed against its unfixed map. '
          'Each regional gain or loss refers to an individual direction.',
          ['Group','Map','Nearest','Repeat','Regional','Distinct','Nearest gain','Nearest loss','Region gain',
           'Region loss','Distinct gain','Distinct loss','Repeat nearest gain',
           'Lift up','Lift down','Margin up','Margin down'])
    for group,sub in P.Q.strata(rows):
        disks = [[z[0] for z in data[r['site']]] for r in sub]
        all_maps = [v for disk in disks for v in disk]
        for k in MAPS:
            other = k.removesuffix(' fixed')
            changes = ['N/A']*11
            if other!=k:
                changes = transitions(disks,k,other)
                changes.extend(ratio(rises(v[a][metric],v[b][metric]) for v in all_maps)
                               for metric in ('lift','gap') for a,b in ((k,other),(other,k)))
            line(group,k,ratio(v[k]['nearest'] for v in all_maps),
                 ratio(all(v[k]['nearest'] for v in disk) for disk in disks),
                 ratio(v[k]['win'] for v in all_maps),ratio(v[k]['distinct'] for v in all_maps),
                 *changes)
    table('Where the change occurs','Rivals exclude the nearest trial and include zero. '
          'The last rival uses the fixed prediction. Tied original rivals share equal weight. '
          'A and B label the receiving pair.',
          ['Site','Pair','Map','J rival','New rival','Fixed rival',
           'Target C','P','F','H','Original rival C','P','F','H','Cost','Margin vs J'])
    for site,pairs in data.items():
        for name,(_,detail) in zip(L.PAIRS,pairs,strict=True):
            for label,z in detail.items():
                line(site,name,label,z['before'],z['after'],z['fixed'],
                     *(fmt(x) for x in (*z['at'],*z['old'],z['penalty'],z['move'])))
    table('Every grid','Nearest margin compares the target with all rivals and zero. '
          'None means no positive leader. Control maxima include zero. The regional '
          'test uses the inherited radius. A unique positive peak is required.',
          ['Site','Nearby','Pair','Target','Map','Leader','Lift','Margin','Control max',
           'Nearest','Regional','Distinct'])
    for r in rows:
        for name,(maps,_) in zip(L.PAIRS,data[r['site']],strict=True):
            for label in MAPS:
                v = maps[label]
                line(r['site'],r['near'],name,r['j'],label,v['peak'],fmt(v['lift']),
                     fmt(v['gap']),fmt(v['ctrl']),v['nearest'],v['win'],v['distinct'])


if __name__=='__main__':
    report(R.read())
