"""D-312. Compare the QR replay with successful original fits and summarize patch losses."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_partner_wide as W


def summarize():
    failed, = W.PATH.parent.glob(W.PATH.stem+'.failed_*.json')
    old, new, patch = map(W.read_results, [failed,W.PATH,W.B.path('patch')])
    seed = new['provenance']['seed']
    configs = [W.B.D.archive(doc,W.__file__,seed) for doc in (old,new)]
    if (old['results']['complete'] or not new['results']['complete']
            or configs[1] != dict(configs[0], solver='source_then_qr')
            or configs[0]['archive'] != W.file_sha256(W.B.path('patch'))):
        raise ValueError('incompatible records')
    summaries,errors = {},[]
    same = total = bound = 0
    for before,after,parent in zip(*(d['results']['rows'] for d in (old,new,patch)), strict=True):
        for key in ['galaxy','digest','scene','stream']:
            if before[key] != after[key] or before[key] != parent[key]:
                raise ValueError('different exposure')
        group = summaries.setdefault((after['galaxy'],after['scene']),[])
        for x,y,r in zip(before['records'],after['records'],parent['records'],strict=True):
            total += 1
            if x['site'] != y['site'] or y['fit']['failed']:
                raise ValueError('invalid replay')
            bound += int(y['fit']['final']['lens_bound'])
            if 'failure' not in x:
                same += 1
                for key in ['fit','masks','peak']:
                    if x[key] != y[key]:
                        raise ValueError('exterior fit changed')
                def outputs(z):
                    yield z['context']
                    for k in ['narrow','wide']:
                        if x[k]['selection'] != y[k]['selection']:
                            raise ValueError('different partners')
                        yield from z[k]['arms'].values()
                for a,b in zip(outputs(x),outputs(y),strict=True):
                    for key in a:
                        diff = np.abs(np.array(a[key])-b[key])
                        errors.append((diff/(1+np.abs(a[key]))).max())
            n,w = (y[k]['selection']['n'] for k in ('narrow','wide'))
            if n and w and n != w:
                raise ValueError('unmatched budget')
            c = y['context']['loss']
            baseline = r['directions'][0]['arms']
            row = dict(exterior=c-baseline['context']['loss'], bound=int(y['fit']['final']['lens_bound']))
            if w:
                wide = y['wide']['arms']['high']['loss']
                row['total'] = wide-baseline['high']['loss']
                if n:
                    row['both'] = wide-y['narrow']['arms']['high']['loss']
                else:
                    row['only'] = wide-c
            group.append(row)
    print('# Does broader matching compensate for less lens information?\n')
    print(f'D-312 · [Replay](P6_arc_partner_wide.md) · [Incomplete attempt](../../results/p6/{failed.name}). '
          f'{total-same}/{total} original patches failed. All {same} completed originals reproduced '
          'the same fit records, masks and partner selections. Largest absolute change in '
          f'a score, energy or prediction summary divided by one plus its original magnitude '
          f'was {max(errors):.3g}. Lens bounds reached in {bound}/{total} replay fits.\n')
    print('Mean per-pixel loss differences. Negative favours the new comparison. Exterior is the '
          'new context minus D-307 context. Both compares wide with narrow at a common fit and budget. '
          'Wide only compares with context where narrow has no match. End to end compares wide with '
          'the old D-307 high arm including its fallbacks, so the fit and donor count can also change.\n')
    print('COSMOS | Scene | Patches | Bounds | Exterior | Both n | Both | Wide only n | Wide only | End to end n | End to end')
    print('---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    for (gal,j), rows in summaries.items():
        parts = [str(gal),W.B.U.W.KEYS[j],str(len(rows)),str(sum(r['bound'] for r in rows))]
        for k in ['exterior','both','only','total']:
            vals = [r[k] for r in rows if k in r]
            if k!='exterior':
                parts.append(str(len(vals)))
            parts.append(f'{np.mean(vals):+.6f}' if vals else 'N/A')
        print(' | '.join(parts))
    print('\nReused sites, control and injected means reported separately. No search rankings or rate estimates.')


if __name__=='__main__':
    summarize()
