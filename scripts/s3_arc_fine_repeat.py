"""D-340. Does the mean score across repeat observations help?"""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_fine_disk_report as P
from scripts.s3_arc_sector_error_report import fmt


def repeat(grids,values):
    a,b = grids
    np.testing.assert_array_equal(a,b)
    x,y = np.array(values,dtype=float)
    if x.shape!=y.shape or x.shape!=(len(a),):
        raise ValueError('unaligned')
    mean = (x+y)/2
    e = P.F.evidence(mean)
    return mean[0],e['mixture'],e['winner'],np.array([x.argmax(),y.argmax()]),mean.max()


def assess(pair,k):
    out = []
    for j in (0,1):
        records = [pair[s][j][0] for s in (0,1)]
        out.append(repeat([r['grid'] for r in records],[r['arms'][k]['scores'] for r in records]))
    c,i = out
    d = pair[0][1][2]
    for a in pair.values():
        for r in a.values():
            np.testing.assert_array_equal(r[2],d)
    return np.array([d[0],d[i[2]],d[i[3]].mean(),c[0],c[1],c[4],i[0],i[1],i[1]-c[1]-(i[0]-c[0])])


def main():
    data,tol = P.read()
    sites = {}
    for (g,s,p),pair in data.items():
        sites.setdefault((g,p),{})[s] = pair
    print('# Repeated exposure check on the small-halo grid\n')
    print('D-340 · [Archive](../../results/p6/s3_arc_fine_disk_v1.json). '
          'Average observed score maps before maximization or log-mean-exp. '
          'Same simulated galaxies in separate noise streams. No independent sample.\n')
    print('Pixels | Closer than center | Closer than mean single distance | Higher injected mixture than center | '
          'Improved paired change | Control mixture no higher | Control peak no higher')
    print('---|---:|---:|---:|---:|---:|---:')
    details = []
    for k in P.F.ARMS:
        rows = []
        for (g,p),pair in sites.items():
            z = assess(pair,k)
            rows.append(z)
            details.append(f'{k} | {g} | {p} | '+fmt(z))
        x = np.array(rows)
        u = x[x[:,0]<=tol]
        if not len(u):
            raise ValueError('no nearby disks')
        tests = [u[:,1]<u[:,0],u[:,1]<u[:,2],u[:,7]>u[:,6],u[:,8]>0,x[:,4]<=x[:,3],x[:,5]<=x[:,3]]
        print(k+' | '+' | '.join(f'{w.sum()}/{len(w)}' for w in tests))
    print('\nThe first comparisons use nearby disks, then all sampled controls. '
          'Maxima include the center, so control peak cannot decrease. '
          'Distances in arcsec. ΔΔ = paired mixture change minus paired center change.\n')
    print('Pixels | Galaxy | Site | Center distance | Mean-map winner | Mean single distance | '
          'Control center | Mixture | Peak | Injected center | Mixture | ΔΔ')
    print('---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    print(*details,sep='\n')


if __name__=='__main__':
    main()
