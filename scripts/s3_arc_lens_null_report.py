"""D-431. Check the projected filter against the unchanged D-429 screen."""
from itertools import product
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_lens_null as J
from scripts import s3_arc_lens_pool_report as B

D,R,M = B.D,B.R,B.M
line,table,ratio,fmt = B.line,B.table,B.ratio,B.fmt
PRODUCER = '5bfd7e3ecf800f778fdb6e1cf1a0a3e064d652eb'
PIN = '1c3f17acc55b5c719d6bc19776a329d93a544887'


def information(pair):
    a,b = [np.array([v[m]['energy'] for v in pair]) for m in J.MODES]
    if (a.ndim!=2 or a.shape[0]!=2 or b.shape!=a.shape or not np.isfinite([a,b]).all()
            or (a<=0).any() or (b<=np.finfo(float).eps*a).any() or (b>a*(1+1e-9)).any()):
        raise ValueError('inconsistent template energies')
    return (b/a).min(),b.sum(axis=0)/a.sum(axis=0)


def read():
    # B.read checks all D-429 pins, parent configs, native fits and draw order.
    old = B.read()
    result = {}
    spec = yaml.safe_load(M.X.CONFIG.read_text())
    for batch in range(2*spec['shards']):
        src = J.path(batch)
        if D.file_sha256(src)!=D.B.D.committed_sha(PIN,str(src.relative_to(ROOT))):
            raise ValueError('changed D-431 archive')
        doc = D.read_results(src)
        base = D.read_results(B.J.path(batch))
        seed = base['provenance']['seed']
        parent = D.B.D.archive(base,B.J.__file__,seed)
        cfg = J.config({k:v for k,v in parent.items() if k not in ('batch429','metric429','modes429')},batch)
        if (D.B.D.archive(doc,J.__file__,seed)!=cfg or doc['provenance']['git_commit']!=PRODUCER
                or not doc['results']['complete']):
            raise ValueError('changed provenance')
        for new,ref in zip(doc['results']['rows'],base['results']['rows'],strict=True):
            z, = new['records']
            a, = ref['records']
            if (new['scene']!=ref['scene'] or new['galaxy']!=ref['galaxy']
                    or z['site']!=a['site'] or set(z['pairs'])!=set(M.PAIRS)):
                raise ValueError('changed identity')
            for n,pair in z['pairs'].items():
                key = f"{new['galaxy']}/{z['site']}",n,new['scene']
                if key in result:
                    raise ValueError('duplicate draw pair')
                for item,v in zip(pair,a['pairs'][n],strict=True):
                    if item['draw']!=v['draw']:
                        raise ValueError('changed draw')
                    D.B.D.check(item['Native'],v['Native'])
                modes = {m:B.normalize([v[m] for v in pair]) for m in J.MODES}
                for value,target in zip(modes['Native'],old[key[:2]+('Native',key[2])],strict=True):
                    R.close(value,target)
                R.P.Q.check_order(old[key[:2]+('Native',key[2])][0],modes['Native'][0])
                if not new['scene']:
                    np.testing.assert_array_equal(modes['Null'][1][0],0.)
                result[key] = modes,information(pair)
    return result


def inputs():
    rows = B.X.records()
    B.F.G.locations(rows)
    maps = read()
    data = {}
    for r,n in product(rows,M.PAIRS):
        key = r['site'],n
        (ctrl,c),(inj,i) = [maps.pop((*key,s)) for s in (0,1)]
        d = data[key] = {}
        for m in J.MODES:
            d[m] = dict(B.evaluate(r,inj[m],ctrl[m]),j=r['j'])
        d['info'] = c[0],i[0],i[1][r['j']]
        d['delta'] = B.difference(d['Native'],d['Null'])
    if maps:
        raise ValueError('extra records')
    return rows,data


def for_screen(data):
    # D-429 calls its challenger slot Pool. Supply Null only to that slot.
    return {k:dict(Native=d['Native'],Pool=d['Null'],delta=d['delta']) for k,d in data.items()}


def report():
    rows,data = inputs()
    print('# D-431 · Ignore the difference between exterior predictions\n')
    print('[Protocol](../research/P6_arc_lens_null.md) · [Screen](P6_arc_lens_pool.md)\n')
    print('Native and Null use the same fitted covariance. Null removes one direction '
          'per exterior fit. A and B are dependent pairs with the same clean hidden light. '
          'Nearest means a unique positive peak at the closest trial. Regional uses the '
          'inherited radius. Clear also requires a nearest win above the control maximum.\n')
    table('Retained template energy','Minimum over all exposures and trials of each pair. '
          'Target uses the ratio of sums across the injected pair at the closest trial. '
          'Energy describes the model, while direct response uses the simulated injection.',
          ['Disk','Nearby','Pair','Control min','Injection min','Injection target'])
    for r,n in product(rows,M.PAIRS):
        line(r['site'],r['near'],n,*map(fmt,data[r['site'],n]['info']))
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
    table('Margin accounting','Null minus Native. Compare the target with the original '
          'best rival. Average exact ties. Subtract the reopening cost to recover the '
          'actual margin change. Fixed direct and fixed smooth are target-minus-rival '
          'changes. The remaining columns measure changes at the target or control peak.',
          ['Disk','Nearby','Pair','Direct','Lift','Peak','Gap','Target',
           'Fixed direct','Fixed smooth','Reopening cost'])
    for r,n in product(rows,M.PAIRS):
        line(r['site'],r['near'],n,*map(fmt,data[r['site'],n]['delta']))
    table('Location and transfer','Counts for each subset. Each pair is one comparison. '
          'Repeat needs both pairs. New repeat means both clear where Native lacked repeated nearest wins. Changes use the D-429 tolerances.',
          ['Group','Omit','Mode','Direct win','Nearest','Regional','Clear','Repeat clear',
           'Nearest lost','New repeat','Regional lost','Direct down','Lift down','Control up','Gap up'])
    screen = for_screen(data)
    changes,checks = [],[]
    for name,sub in R.P.Q.strata(rows):
        for omit in [None,*sorted({r['galaxy'] for r in sub})]:
            keep = [r for r in sub if r['galaxy']!=omit]
            pairs,seq,delta = B.group(keep,screen)
            key = name,omit if omit is not None else 'none'
            changes.append((*key,*map(fmt,delta)))
            for m,label in zip(B.J.MODES,J.MODES,strict=True):
                stats = [ratio(d[m][k] for d in seq) for k in ('direct_win','near','region','clear')]
                stats.append(ratio(B.repeat(p,m,'clear') for p in pairs))
                if label=='Null':
                    stats.append(ratio(B.lost(d,'near') for d in seq))
                    stats.append(ratio(B.gains(pair) for pair in pairs))
                    stats.append(ratio(B.lost(d,'region') for d in seq))
                    for k,sign in [('direct','-'),('lift','-'),('peak','+'),('gap','+')]:
                        stats.append(ratio(B.trend(d,k)==sign for d in seq))
                else:
                    stats.extend(['N/A']*7)
                line(*key,label,*stats)
            if name=='Nearby':
                checks.append(B.improves(keep,pairs,delta))
    table('Mean changes','Null minus Native. Average pairs within disks, disks within '
          'galaxies and galaxies equally. Omit removes the indicated galaxy.',
          ['Group','Omit','Direct','Lift','Peak','Gap','Target','Fixed direct',
           'Fixed smooth','Reopening cost'])
    for row in changes:
        line(*row)
    near = dict(R.P.Q.strata(rows))['Nearby']
    pairs,seq,_ = B.group(near,screen)
    rules = B.gates(pairs,seq,B.group(rows,screen)[1],checks)
    table('Screen','All requirements must pass to advance.',['Requirement','Pass'])
    for key,ok in rules.items():
        line(key,ok)
    line('Carry forward',all(rules.values()))


if __name__=='__main__':
    report()
