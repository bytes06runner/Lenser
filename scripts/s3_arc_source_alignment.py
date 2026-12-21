"""D-394. Separate template strength from directional mismatch on the D-387 maps."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_source_terms as T

H, S, W = T.H, T.S, T.W
line, fmt = W.line, W.fmt


def profile(q, e):
    q, e = np.asarray(q, float), np.asarray(e, float)
    if (e.shape != q.shape or not np.isfinite([q,e]).all()
            or (e < 0).any() or ((e == 0) & (q != 0)).any()):
        raise ValueError('invalid template')
    u = np.divide(q.clip(min=0), np.sqrt(e), out=np.zeros_like(q), where=e > 0)
    peak = u**2 / 2
    if not np.isfinite(peak).all() or (peak < 0).any():
        raise ValueError('invalid optimum')
    np.testing.assert_allclose(np.maximum(peak,q-e/2),peak,rtol=1e-12,atol=1e-12)
    return peak


def dominates(dq, dc):
    """Does the rival win for every common positive scale? Differences are j minus rival."""
    return (dq <= 0) & (dc <= 0) & ((dq < 0) | (dc < 0))


def arrays(cell, scene):
    fixed = T.components(cell,scene)[[0,-1]]
    smooth,signal,noise,cost = np.array(cell['terms'])
    q = np.stack([smooth+signal+noise,signal])
    penalty = np.broadcast_to(cost,q.shape)
    np.testing.assert_allclose(fixed,q+penalty,atol=1e-7,rtol=1e-7)
    return np.stack([fixed,profile(q,-2*penalty),q,penalty])


def records():
    index = {(r['site'],r['arm']):r for r in T.records()}
    pairs = {}
    keys = [(ot,c) for ot in S.STATES for c in S.Y.CODES]
    for row in S.D.read_results(S.Y.PATH)['results']['rows']:
        z, = row['records']
        label,scene = f"{row['galaxy']}/{z['site']}",row['scene']
        pair = pairs.setdefault(label,{})
        if scene in pair or scene not in (0,1):
            raise ValueError('invalid scene pair')
        pair[scene] = np.stack([arrays(z['maps'][ot][c],scene) for ot,c in keys])
    for label,pair in pairs.items():
        for i,arm in enumerate(('Observed','Isolated')):
            old = index[label,T.ARMS[0 if i==0 else -1]]
            j,near = old['j'],old['near']
            fixed,fit,q,cost = pair[1][:,:,i,:].transpose(1,0,2)
            controls = pair[0][:,:2,i,:].max(axis=-1)
            rises = [W.I.compare(b,a)=='+' for a,b in controls]
            cells = {ot:{} for ot in S.STATES}
            for (ot,c),v in zip(keys,fit,strict=True):
                cells[ot][c] = v
            unit = old['bounds']['Full']
            result = H.nested(cells,j)['Full']
            winners = [W.peaks(v,range(len(v))) for v in fit]
            rivals = []
            if near and i==1:
                for k in unit['shared']:
                    dq,dc,du,df = [v[:,j]-v[:,k] for v in (q,cost,fixed,fit)]
                    np.testing.assert_allclose(dq+dc,du,rtol=1e-10,atol=1e-10)
                    rivals.append((k,dq,dc,du,df))
            yield dict(site=label,near=near,j=j,arm=arm,unit=old['wins'],
                       fit=W.count([w==[j] for w in winners]),
                       ties=W.count([len(w)>1 for w in winners]),
                       controls=W.count(rises),bounds=result,rivals=rivals)


def report(rows):
    print('# D-394 · Fitting the halo strength on each trial\n')
    print('[Protocol](../research/P6_arc_source_alignment.md) · [Source maps](../../results/p6/s3_arc_source_design_v1.json) · '
          '[Unit bounds](P6_arc_source_terms.md) · [Separate exposures](P6_arc_template_strength.md)\n')
    print('Observed uses the mean image. Isolated retains only the simulation signal projection '
          'and template penalty at the noise-dependent fit. Maps reuse the same data. '
          'Wins require the unique nearest trial. Ties include any shared first place. '
          'Controls up compares matched maxima with their unit scores.\n')
    print('## Full family by site\n')
    print('Lower and upper bound the best nearest margin after profiling then blending '
          'with the supplied position. Shared lists fitted rivals ahead on every map. '
          'There is no search threshold or new detection count.\n')
    line('Site','Nearby','Map','Nearest','Unit wins','Fit wins','Fit ties','Controls up',
         'Best single','Lower','Upper','Shared')
    line('---','---','---',*(['---:']*8),'---')
    for r in rows:
        b = r['bounds']
        line(r['site'],r['near'],r['arm'],r['j'],r['unit'],r['fit'],r['ties'],r['controls'],
             *[fmt(b[k]) for k in ('best','lo','hi')], W.ids(b['shared']) or 'none')
    W.title('Persistent rivals under isolated unit scores at nearby sites')
    print('Ranges over maps are nearest minus rival. Negative values favor the rival. '
          'The last column counts maps where the rival wins at every shared positive '
          'strength. Extrema can come from different maps.\n')
    line('Site','Nearest','Rival','Projection','Penalty','Unit margin','Fit margin','Every strength')
    line('---',*(['---:']*7))
    for r in rows:
        for k,dq,dc,du,df in r['rivals']:
            line(r['site'],r['j'],k,*[f'{fmt(x.min())} to {fmt(x.max())}' for x in (dq,dc,du,df)],
                 W.count(dominates(dq,dc)))


if __name__=='__main__':
    report(list(records()))
