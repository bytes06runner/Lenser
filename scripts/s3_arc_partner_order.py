"""Compare both partner archive versions including the corrected tie rule."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_partner as B


def main():
    print('# Does stable high-overlap ordering change the results?\n')
    print('D-307 and D-308 · Original and corrected runs. A set change counts a different '
          'donor membership. An order change can leave the selected set unchanged.\n')
    print('Experiment | Directions | High order changes | High set changes | Low set changes | Max absolute score difference')
    print('---|---:|---:|---:|---:|---:')
    for kind in ('patch','ring'):
        path = B.path(kind)
        old = path.with_name(path.name.replace('_v2.json','_v1.json'))
        v1,v2 = map(B.read_results,(old,path))
        cfg = v2['provenance']['config']['meta']['base']['config']
        a,b = [B.D.archive(r,B.__file__,cfg['seed']) for r in (v1,v2)]
        if a!=b or not all(v['results']['complete'] for v in (v1,v2)):
            raise ValueError('different plans')
        changes = []
        for x,y in zip(v1['results']['rows'],v2['results']['rows'],strict=True):
            for k in ('galaxy','scene','stream','digest'):
                if x[k]!=y[k]:
                    raise ValueError('different control')
            for f,g in zip(x['records'],y['records'],strict=True):
                for k in ('masks','fit','peak'):
                    B.D.check(f[k],g[k])
                for u,v in zip(f['directions'],g['directions'],strict=True):
                    uh,ul,vh,vl = [r['selection'][key]['ids'] for r in (u,v) for key in ('high','low')]
                    error = max(np.max(np.abs(np.array(u['arms'][arm]['scores'])-v['arms'][arm]['scores']))
                                for arm in B.ARMS)
                    changes.append((uh!=vh,set(uh)!=set(vh),set(ul)!=set(vl),error))
        print(f"{kind} | {len(changes)} | "+' | '.join(str(int(x)) for x in np.sum(changes,axis=0)[:3])
              +f" | {max(x[-1] for x in changes):.6g}")
    print('\nUse the corrected run for every reported comparison.')


if __name__=='__main__':
    main()
