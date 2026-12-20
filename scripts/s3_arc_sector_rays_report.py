"""Validate D-334 replay and apply the overlap multiplier to D-331."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_sector_rays as M, s3_arc_sector_mix as B
D = M.D


def read():
    plan,jobs,seed = M.inputs()
    doc = D.read_results(M.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,M.__file__,seed)!=plan:
        raise ValueError('archive')
    data = {}
    for (_,_,old),r in zip(jobs,doc['results']['rows'],strict=True):
        if any(r[k]!=old[k] for k in ('galaxy','scene','stream','digest')):
            raise ValueError('wrong scene')
        sites = data.setdefault((r['galaxy'],r['stream']),{})
        for p,z in zip(old['records'],r['records'],strict=True):
            pair = sites.setdefault(p['site'],{})
            if z['site']!=p['site'] or r['scene'] in pair:
                raise ValueError('wrong site')
            folds = [None]*sum(len(t['folds']) for t in p['restored'])
            values = []
            for j,(q,h) in enumerate(zip(p['restored'],z['groups'],strict=True)):
                if q['fit']['final']['vector_sha256']!=h['digest']:
                    raise ValueError('different fit')
                if not 0<=h['reverse']<=h['any_parity']+1.e-12 or not 0<=h['same']<=h['any_parity']+1.e-12:
                    raise ValueError('invalid common mass')
                values.append([h[k] for k in ('reverse','same','any_parity')])
                for k,f in enumerate(q['folds']):
                    B.P.R.check(f)
                    folds[j+k*len(p['restored'])] = f
            if None in folds:
                raise ValueError('missing sector')
            pair[r['scene']] = (folds,np.array(values))
    return data


def apply(record):
    folds,values = record
    weights = np.tile(values[:,0],2)*B.rotate(folds)
    return [B.adjusted(q,w) for q,w in zip(folds,weights,strict=True)]


def group(sites):
    scores,signals,overlap,raw = [],[],[],[]
    for pair in sites.values():
        a,b = pair[0],pair[1]
        overlap.extend(a[1])
        per_site = []
        for c,i,(u,mse),(v,_) in zip(a[0],b[0],apply(a),apply(b),strict=True):
            if c['held']!=i['held']:
                raise ValueError('unmatched')
            t = np.array(i['direct'])
            signals.append([t@t,t@(v-u)])
            per_site.append([c['stats']['none']['mse'],c['stats']['self']['mse'],mse])
            raw.append(np.mean(u**2))
        scores.append(np.mean(per_site,axis=0))
    e,r = np.sum(signals,axis=0)
    if e<=0:
        raise ValueError('no projection')
    return np.mean(scores,axis=0),np.array(overlap),r/e,np.mean(raw)


def main():
    data = read()
    results = [group(v) for v in data.values()]
    m = np.array([v[0] for v in results])
    wins = (m[:,2]<m[:,:2].min(1)).sum(0)
    print('# Do opposite windows trace the same source?\n')
    print(f'D-334 · [Replay](../../results/p6/{M.PATH.name}) · [Method](../research/P6_arc_sector_release.md). '
          f'Transfer **{"pass" if B.P.R.transfer(m).all() else "fail"}**. Lower than both references on '
          f'{wins[0]}/{len(m)} observed and {wins[1]}/{len(m)} conditional groups.\n')
    print('Mean common ray mass on controls, normalized per window before overlap. '
          'Only the reverse-parity mass multiplies the D-331 weight, separately per exposure. '
          'Pairs share a fit. Counts of zeros refer to exact zeros on this grid.\n')
    print('Galaxy | Stream | Pairs | Zero reverse | Reverse | Same | Ignoring parity | Max reverse')
    print('---|---|---:|---:|---:|---:|---:|---:')
    for (g,s),(_,h,_,_) in zip(data,results,strict=True):
        print(f"{g} | {'AB'[s]} | {len(h)} | {sum(h[:,0]==0)} | "+B.fmt([*h.mean(0),h[:,0].max()]))
    print('\nControl MSE under common whitening, paired projection after refitting, raw control MSE in counts squared.\n')
    print('Galaxy | Stream | Observed none | Self | Gated | Conditional none | Self | Gated | Paired | Raw')
    print('---|---|---:|---:|---:|---:|---:|---:|---:|---:')
    for (g,s),(scores,_,r,x) in zip(data,results,strict=True):
        print(f"{g} | {'AB'[s]} | "+B.fmt([*scores[:,:2].T.ravel(),r,x]))


if __name__=='__main__':
    main()
