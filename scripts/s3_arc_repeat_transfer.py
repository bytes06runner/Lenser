"""D-341. Select a small-template offset on one stream and check on the other."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_fine_disk_report as P
from scripts.s3_arc_sector_error_report import fmt


def transfer(grids,values):
    a,b = grids
    np.testing.assert_array_equal(a,b)
    scores = np.asarray(values,dtype=float)
    if scores.shape!=(2,len(a)) or not len(a) or not np.isfinite(scores).all():
        raise ValueError('invalid maps')
    peaks = scores.argmax(1)
    gains = scores-scores[:,:1]
    held = gains[[1,0],peaks]
    chosen = 0
    if (held>0).all():
        quality = gains[:,peaks].min(0)
        winners = np.unique(peaks[quality==quality.max()])
        if len(winners)==1:
            chosen = int(winners[0])
    return peaks,held,chosen,gains


def examine(pair,k):
    items = [[pair[s][j][0] for s in (0,1)] for j in (0,1)]
    np.testing.assert_array_equal(items[0][0]['grid'],items[1][0]['grid'])
    (p,h,c,x),(q,t,i,y) = [transfer([v['grid'] for v in recs],
                                    [v['arms'][k]['scores'] for v in recs]) for recs in items]
    d = pair[0][1][2]
    np.testing.assert_array_equal(d,pair[1][1][2])
    return np.r_[d[0],d[i],h,t,x[[1,0],q],x[:,c].mean(),y[:,i].mean(),c!=0,i!=0]


def main():
    data,tol = P.read()
    sites = {}
    for (g,s,p),pair in data.items():
        sites.setdefault((g,p),{})[s] = pair
    print('# Do small-halo peaks transfer between noisy views?\n')
    print('D-341 · [Archived scores](../../results/p6/s3_arc_fine_disk_v1.json) · '
          '[Method](../research/P6_arc_trace.md). Previously selected development sites. '
          'Directions share data. No blind search or alarm-rate estimate.\n')
    print('Pixels | Control transfers | Near injection transfers | Also up on paired control among transfers | '
          'Near moves | Closer | Control increases | Screen')
    print('---|---|---|---|---|---|---|---')
    details = []
    for k in P.F.ARMS:
        records = []
        for (g,p),pair in sites.items():
            z = examine(pair,k)
            records.append(z)
            details.append(f'{k} | {g} | {p} | '+fmt(z[:10]))
        x = np.array(records)
        u = x[x[:,0]<=tol]
        if not len(u):
            raise ValueError('no near cases')
        pos = u[:,4:6]>0
        shared = pos & (u[:,6:8]>0)
        closer = u[:,1]<u[:,0]
        alarm = x[:,8]>0
        agreement = f'{shared.sum()}/{pos.sum()}' if pos.any() else 'N/A'
        verdict = 'pass' if closer.all() and not alarm.any() else 'fail'
        print(f'{k} | {(x[:,2:4]>0).sum()}/{x[:,2:4].size} | {pos.sum()}/{pos.size} | {agreement} | '
              f'{int(u[:,11].sum())}/{len(u)} | {closer.sum()}/{len(u)} | {alarm.sum()}/{len(x)} | {verdict}')
    print('\nDistances are in arcsec. AB means choose on A and score on B, BA the reverse. '
          'All score changes subtract the center. C and I choose on controls and injections respectively. '
          'Paired C evaluates the injected choice on the corresponding control for diagnosis only. '
          'Final changes average both streams at the accepted location.\n')
    print('Pixels | Galaxy | Site | Start | Final | C AB | C BA | I AB | I BA | Paired C AB | Paired C BA | Final C | Final I')
    print('---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    print(*details,sep='\n')


if __name__=='__main__':
    main()
