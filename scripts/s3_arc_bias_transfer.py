"""D-372. Signed mismatch between fits, with the projection bank held fixed."""
import argparse
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_directional_risk_report as R, s3_arc_anchor_report as A
from lenser import provenance
from lenser.results_io import write_results

D, F, T = R.D, R.F, R.T
PATH = ROOT/'results/p6/s3_arc_bias_transfer_v1.json'
PARENTS = (T.M, A.A, T)
FIELDS = ('native','other','product','shared','difference','remaining','wrong','noise',
          'same','opposite','tied')


def inputs():
    hashes = {p.PATH.name:D.file_sha256(p.PATH) for p in PARENTS}
    docs = [D.read_results(p.PATH) for p in PARENTS]
    seed = docs[0]['provenance']['seed']
    configs = []
    for doc,p in zip(docs,PARENTS,strict=True):
        if not doc['results']['complete']:
            raise ValueError('incomplete parent')
        configs.append(D.B.D.archive(doc,p.__file__,seed))
    # Pin the entire ordered roster to the D-366 file committed before D-367.
    frozen = D.B.D.committed_sha(docs[1]['provenance']['git_commit'],
                                 str(T.M.PATH.relative_to(ROOT)))
    if hashes[T.M.PATH.name]!=frozen:
        raise ValueError('changed D-366 roster or data')
    first, second, last = configs
    if (second['fit_noise_sha256']!=hashes[T.M.PATH.name]
            or last['anchor_sha256']!=hashes[A.A.PATH.name]
            or any(second[k]!=v for k,v in first.items())
            or any(last[k]!=v for k,v in second.items())
            or last['orders']!=list(T.ORDERS)):
        raise ValueError('incompatible parent chain')
    plan = dict(inputs=hashes,orders=list(T.ORDERS),fields=list(FIELDS),
                comparison='joint native_bias, fixed bank, unit transfer')
    stream = last['meta']['meta']['base']['config']['noise_stream']
    rows = list(zip(*(doc['results']['rows'] for doc in docs),strict=True))
    return plan,seed,stream,rows


def signed(v):
    return np.where(abs(v)<=100*np.finfo(float).eps*np.maximum(1.,abs(v)),0,np.sign(v))


def moments(x,y,n):
    if (x.ndim!=1 or not x.size or y.shape!=x.shape or n.shape!=x.shape
            or not np.isfinite([x,y,n]).all() or np.any(n<0)):
        raise ValueError('invalid projected residuals')
    m,d = (x+y)/2,(x-y)/2
    F.close(m+d,x)
    F.close(m-d,y)
    F.close((x*x+y*y)/2,m*m+d*d)
    F.close(x*y,m*m-d*d)
    remaining,wrong = (x-y)**2,(x+y)**2
    F.close(remaining,4*d*d)
    F.close(wrong,4*m*m)
    F.close(x*x-remaining,2*x*y-y*y)
    sign = signed(x)*signed(y)
    values = np.stack([x*x,y*y,x*y,m*m,d*d,remaining,wrong,n,sign>0,sign<0,sign==0])
    return values.mean(axis=1)


def extract(rows,stream):
    records = []
    for row in rows:
        r, = row['records']
        records.append(r)
    native,anchor,risk = records
    key = rows[0]['galaxy'],native['site']
    states = native['states']
    digests = [v['digest'] for v in states]
    k1,k2 = risk['keys']
    if (any((row['galaxy'],z['site'])!=key for row,z in zip(rows,records,strict=True))
            or any(z['digests']!=digests for z in (anchor,risk))
            or [v['stream'] for v in states]!=[0,1] or len(set(digests))!=2
            or k1[:-1]!=k2[:-1] or [k1[-1],k2[-1]]!=[stream,stream+1]
            or any(risk[k]!=native[k] for k in ('grid','support'))
            or len(native['banks'])!=2):
        raise ValueError('changed control identity')
    A.summary(anchor,native)
    banks = []
    for i,(order,arm) in enumerate(zip(T.ORDERS,risk['orders'],strict=True)):
        if arm['order']!=order:
            raise ValueError('changed exposure order')
        values = arm['values']
        R.metrics(values)
        T.replay(values,native,i)
        # The first index of native_bias selects the fit, not the bank.
        a,b = (np.asarray(z['banks'][i]['native_bias']) for z in anchor['anchors'])
        np.testing.assert_array_equal(a,b)
        x,y = a[i],a[1-i]
        F.close(x,values['bias'])
        n = np.add(values['held_var'],values['exterior_var'])
        stats = moments(x,y,n)
        banks.append(dict(bank='AB'[i],native=x.tolist(),other=y.tolist(),
                          noise=n.tolist(),moments=stats.tolist()))
    return dict(galaxy=key[0],site=key[1],support=native['support'],grid=native['grid'],
                digests=digests,banks=banks)


def compute(rows,stream):
    out = [extract(r,stream) for r in rows]
    keys = [(r['galaxy'],r['site']) for r in out]
    if not out or keys!=sorted(set(keys)):
        raise ValueError('empty or duplicate controls')
    return out


def run():
    if PATH.exists():
        raise FileExistsError(PATH)
    stamp = provenance.code_fingerprint(ROOT)
    plan,seed,stream,rows = inputs()
    p = provenance.collect(seed=seed,config=dict(plan,fingerprint=stamp),entry_point=__file__,
                           dataset_version='D-307 development controls, archived fits only',
                           repo_root=ROOT)
    if p['git_dirty']:
        raise ValueError('dirty inputs')
    result = compute(rows,stream)
    if (stamp!=provenance.code_fingerprint(ROOT)
            or any(D.file_sha256(parent.PATH)!=plan['inputs'][parent.PATH.name] for parent in PARENTS)):
        raise ValueError('changed inputs')
    write_results(PATH,results=dict(complete=True,rows=result),provenance=p)


def read():
    plan,seed,stream,rows = inputs()
    doc = D.read_results(PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,__file__,seed)!=plan:
        raise ValueError('invalid D-372')
    archive = doc['results']['rows']
    D.B.D.check(compute(rows,stream),archive)
    return {(row['galaxy'],row['site'],bank['bank']):np.asarray(bank['moments'])
            for row in archive for bank in row['banks']}


def summarize(v):
    x,y,xy,m,d,left,wrong,n,same,opposite,tied = v
    F.close(same+opposite+tied,1.)
    F.close(m+d,(x+y)/2)
    F.close(m-d,xy)
    F.close(x-left,2*xy-y)
    valid = x>0 and y>0
    cos = xy/np.sqrt(x*y) if valid else None
    ratio = np.sqrt(y/x) if x>0 else None
    direction = R.compare(xy,0.) if valid else 'undefined'
    gain = R.compare(x,left)
    return (direction,gain,cos,ratio,same,opposite,tied,x,y,xy,m,d,left,wrong,n,x+n,left+n,
            x-left,(left+n)/(x+n) if x+n>0 else None)


def group(sites):
    groups = {}
    for (g,d,a),v in sites.items():
        if (a not in ('A','B') or (g,d,'B' if a=='A' else 'A') not in sites
                or v.shape!=(len(FIELDS),) or not np.isfinite(v).all()):
            raise ValueError('incomplete disk')
        groups.setdefault((g,a),[]).append((d,v))
    full,omit = {},{}
    for (g,a),entries in groups.items():
        if len(entries)<2:
            raise ValueError('cannot omit sole disk')
        ids,values = zip(*entries,strict=True)
        full[g,'all',a] = np.mean(values,axis=0)
        for j,d in enumerate(ids):
            omit[g,d,a] = np.mean(values[:j]+values[j+1:],axis=0)
    if not full:
        raise ValueError('empty groups')
    return full,omit


def verdict(full,omit):
    labels = [summarize(v)[:2] for rows in (full,omit) for v in rows.values()]
    aligned = bool(labels) and all(x=='+' for x,_ in labels)
    return aligned, aligned and all(y=='+' for _,y in labels)


def table(rows,header):
    print('\n## '+header+'\n')
    line = R.line
    sections = (
        ('Direction and sign', ('Direction','Cosine','Magnitude ratio','Same','Opposite','Tied'),
         (0,2,3,4,5,6)),
        ('Bias decomposition', ('Native²','Other²','Product','Shared²','Difference²','Remaining²','Wrong²'),
         (7,8,9,10,11,12,13)),
        ('Conditional expected squared error', ('Noise','Before','After','Gain','Gain sign','After/before'),
         (14,15,16,17,1,18)))
    for name,columns,indices in sections:
        print('\n### '+name+'\n')
        line('Galaxy','Disk','Bank',*columns)
        line('---','---','---',*(['---:']*len(columns)))
        for key,v in rows.items():
            result = summarize(v)
            line(*key,*('N/A' if result[i] is None else result[i] for i in indices))


def report():
    sites = read()
    full,omit = group(sites)
    aligned,passed = verdict(full,omit)
    print('# D-372 · Does a signed error repeat across fits?\n')
    print('[Protocol](../research/P6_arc_bias_transfer.md) · [Archive](../../results/p6/'
          +PATH.name+') · [D-371](P6_arc_directional_risk.md)\n')
    print(f'{len(sites)//2} reused control disks in {len(full)//2} simulated galaxies. '
          'Both banks use the same disks. No new images, injected halos or detection decisions.\n')
    print('Consistent positive alignment **'+('yes' if aligned else 'no')+
          '**. Full subtraction criterion **'+('met' if passed else 'not met')+'**.\n')
    print('Both exposures helped select these regions. Subtraction uses simulator truth. '
          'It is not an image-only correction. A zero norm blocks the direction test '
          'even though the change in squared bias can still be calculated.\n')
    print('Rows | Comparisons | Positive product | Lower bias | Higher bias | Tied gain | Undefined direction')
    print('---|---:|---:|---:|---:|---:|---:')
    for name,rows in [('Galaxy',full),('Omission',omit),('Disk',sites)]:
        labels = [summarize(v)[:2] for v in rows.values()]
        R.line(name,len(labels),sum(x=='+' for x,_ in labels),
               *(sum(y==s for _,y in labels) for s in ('+','-','tie')),
               sum(x=='undefined' for x,_ in labels))
    print('\nEach bank keeps its native filter across fits. Cosine uses uncentered vectors. '
          'Magnitude ratio is other over native. Same, opposite and tied are fractions of '
          'signed offsets. All squares and products are means across offsets with equal '
          'disk weight. Difference uses the half difference. Remaining subtracts the other '
          'mismatch at full strength. Wrong adds it. Gain is native minus remaining squared '
          'bias. Risk includes the same fresh noise floor. Risk ratio is after over before. '
          'Omission rows name the removed disk. N/A indicates a zero denominator.')
    table(full,'Galaxy means')
    table(omit,'Single-disk omissions')
    table(sites,'Individual disks')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--report',action='store_true')
    if parser.parse_args().report:
        report()
    else:
        run()
