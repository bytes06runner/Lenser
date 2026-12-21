"""D-367. Read both anchor arms and report all effects and signed feedback budgets."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_anchor as A, s3_arc_fit_noise_report as R

D,F = A.D,A.F


def budget(source,joint):
    s = np.asarray(source)
    j = np.asarray(joint)
    if s.shape!=j.shape or s.ndim!=1 or not s.size or not np.isfinite([s,j]).all():
        raise ValueError('invalid contrast')
    change = j-s
    v = [float(np.mean(q)) for q in (s*s,change*change,2*s*change,j*j)]
    F.close(sum(v[:3]),v[3])
    return v


def summary(z,native):
    if len(z['anchors'])!=2 or z['site']!=native['site'] or z['digests']!=[v['digest'] for v in native['states']]:
        raise ValueError('wrong anchor pair')
    metrics,detail = [],[]
    for idx,arm in enumerate(z['anchors']):
        if len(arm['banks'])!=2:
            raise ValueError('missing bank')
        values,rows = [],[]
        for k,q in enumerate([arm,*arm['banks']]):
            size = native['pixels'] if k==0 else len(native['banks'][k-1]['cost'])
            cells = np.asarray(q['cells'])
            b = np.asarray(q['bias'])
            base = np.asarray(native['bias'] if k==0 else q['native_bias'])
            if cells.shape!=(4,size) or b.shape!=(2,size) or base.shape!=b.shape:
                raise ValueError('wrong vector dimensions')
            if k:
                F.close(base,z['anchors'][0]['banks'][k-1]['native_bias'])
            effects = F.effects(cells)
            F.close(effects,q['effects'])
            v = np.mean(effects**2,axis=1)
            values.append(np.sqrt(v) if k else v)
            m = b.mean(0)
            rows.append([*budget(b[idx],base[idx]), np.mean((b[0]-b[1])**2),
                         np.mean(m*m), np.mean((effects[0]-m)**2)])
        metrics.append(values)
        detail.append(rows)
    return np.asarray(metrics),np.asarray(detail)


def read():
    plan,jobs,seed = A.inputs()
    doc = D.read_results(A.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,A.__file__,seed)!=plan:
        raise ValueError('wrong anchor archive')
    sites = {}
    for (pair,ref),row in zip(jobs,doc['results']['rows'],strict=True):
        z, = row['records']
        key = row['galaxy'],z['site']
        if key in sites or key[0]!=pair[0][0][0][1]['galaxy']:
            raise ValueError('wrong galaxy or duplicate')
        sites[key] = summary(z,ref)
    return sites


def classify(sites):
    groups = {}
    for (g,d),(v,_) in sites.items():
        if v.shape!=(2,3,4):
            raise ValueError('incomplete metrics')
        for j,values in enumerate(v):
            groups.setdefault((g,j),[]).append(values)
    means = {k:np.mean(v,axis=0) for k,v in groups.items()}
    return means,F.route(means)


def main():
    sites = read()
    groups,route = classify(sites)
    print('# D-367 · Refit source light under each fixed geometry\n')
    print('[Archive](../../results/p6/'+A.PATH.name+') · [Method](../research/P6_arc_fit_noise.md) · '
          '[Joint reference](P6_arc_fit_noise.md)\n')
    print(f'Route **{route}**. Both sets of weights and peak scales are checked on the same '
          f'{len(sites)} development disks from {len(groups)//2} galaxies. '
          'No injected scenes or detection decisions. Fit here means the fitted geometry including grid origin.\n')
    print('Pixel effects are squared norms per held pixel. Bank effects are RMS over all offsets. '
          'Galaxy means give equal weight to each disk. Compare within rows only.\n')
    for title,rows in [('Galaxy means',[(g,"all",j,v) for (g,j),v in groups.items()]),
                       ('Sites',[(g,d,j,w) for (g,d),(v,_) in sites.items() for j,w in enumerate(v)])]:
        print('## '+title+'\n')
        print('Galaxy | Disk | Anchor | Metric | Mean | Fit | Counts | Interaction | Leader')
        print('---|---|---|---|---:|---:|---:|---:|---')
        for g,d,j,v in rows:
            for name,x in zip(R.METRICS,v,strict=True):
                R.line(g,d,'AB'[j],name,*x,F.leader(x))
        print()
    print('## Mean-input residuals and lens feedback\n')
    print('For each anchor, compare source only with joint at the matching geometry. '
          'Feedback is joint minus source. Source + feedback + signed cross term gives joint energy. '
          'Geometry gap compares the two source predictions at fixed weights. Mean input averages '
          'the source residual vectors over geometries before squaring. Shift is the squared distance '
          'between this average and the crossed mean. All columns here use mean squares, including banks.\n')
    print('Metric | Joint lower | Feedback larger than source | Cross term negative | Geometry gap below mean input')
    print('---|---:|---:|---:|---:')
    for k,name in enumerate(R.METRICS):
        x = np.vstack([detail[:,k,:] for _,detail in sites.values()])
        R.line(name,*(f'{int(sum(v))}/{len(v)}' for v in
                      (x[:,3]<x[:,0],x[:,1]>x[:,0],x[:,2]<0,x[:,4]<x[:,5])))
    print('\nThese counts reuse each site with both anchors. They are descriptive.\n')
    print('Galaxy | Disk | Anchor | Metric | Source | Feedback | Cross | Joint | Geometry gap | Mean input | Shift')
    print('---|---:|---|---|---:|---:|---:|---:|---:|---:|---:')
    for (g,d),(_,detail) in sites.items():
        for j,rows in enumerate(detail):
            for k,values in enumerate(rows):
                R.line(g,d,'AB'[j],R.METRICS[k],*values)


if __name__=='__main__':
    main()
