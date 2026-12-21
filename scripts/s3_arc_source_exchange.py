"""D-395. Test exchange symmetry of observed profiled location scores."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_source_alignment as A

S, W = A.S, A.W
line, fmt = W.line, W.fmt
FIELDS = 'OTMGpWL'
RULES = ('Unit', 'Separate', 'Common')


def flip(key):
    return key.translate(str.maketrans('AB','BA'))


def combine(scores, costs):
    """Only measured scores and negative half energies. The first axis indexes fits."""
    s, c = np.asarray(scores, float), np.asarray(costs, float)
    if s.ndim != 2 or len(s)!=2 or s.shape != c.shape or not s.shape[1]:
        raise ValueError('need two aligned maps')
    q, e = s-c, -2*c
    individual = A.profile(q,e)
    unit, separate = s.mean(axis=0), individual.mean(axis=0)
    common = A.profile(q.mean(axis=0),e.mean(axis=0))
    for low,high in ((unit,common),(common,separate)):
        np.testing.assert_allclose(np.maximum(low,high),high,rtol=1e-12,atol=1e-12)
    return individual, np.stack([unit,separate,common])


def evaluate(v,control,j):
    wins = W.peaks(v,range(len(v))) == [j]
    delta = v[j] - control.max()
    clear = wins and W.I.compare(v[j],0.)=='+' and W.I.compare(v[j],control.max())=='+'
    return wins,clear,delta


def maps(z):
    cells = {ot+c:cell for ot,block in z['maps'].items() for c,cell in block.items()}
    if set(cells)!={ot+c for ot in S.STATES for c in S.Y.CODES}:
        raise ValueError('incomplete grid')
    single, symmetric = {}, {}
    for key in sorted(cells):
        if key[0]!='A':
            continue
        pair = [cells[key],cells[flip(key)]]
        x = [v['scores'] for v in pair]
        c = [v['terms'][-1] for v in pair]
        fit,merged = combine(x,c)
        opposite,again = combine(x[::-1],c[::-1])
        np.testing.assert_array_equal(opposite,fit[::-1])
        np.testing.assert_array_equal(merged,again)
        for k,v,cell in zip((key,flip(key)),fit,pair,strict=True):
            reference = A.profile(np.array(cell['terms'][:3]).sum(axis=0),-2*np.array(cell['terms'][-1]))
            np.testing.assert_allclose(v,reference,rtol=1e-9,atol=1e-9)
            single[k] = v
        symmetric[key] = dict(zip(RULES,merged,strict=True))
    if set(single)!=set(cells) or 2*len(symmetric)!=len(single):
        raise ValueError('incomplete pairing')
    return single,symmetric


def records():
    old = {r['site']:r for r in A.records() if r['arm']=='Observed'}
    pairs = {}
    for row in S.D.read_results(S.Y.PATH)['results']['rows']:
        z, = row['records']
        label = f"{row['galaxy']}/{z['site']}"
        pair = pairs.setdefault(label,{})
        if row['scene'] in pair:
            raise ValueError('duplicate arm')
        pair[row['scene']] = maps(z)
    for label,r in old.items():
        j = r['j']
        pair = pairs.pop(label)
        (control,cavg),(injected,iavg) = pair[0], pair[1]
        single = {k:evaluate(v,control[k],j) for k,v in injected.items()}
        sym = {name:{k:evaluate(v[name],cavg[k][name],j) for k,v in iavg.items()} for name in RULES}
        if W.count([v[0] for v in single.values()])!=r['fit']:
            raise ValueError('changed D-394 nearest wins')
        yield dict(label=label,near=r['near'],single=single,sym=sym)
    if pairs:
        raise ValueError('unmatched data')


def report(rows):
    print('# D-395 · Do the same sites win after exchanging exposures?\n')
    print('[Plan](../research/P6_arc_source_exchange.md) · [Fitted strengths](P6_arc_source_alignment.md) · '
          '[Archive](../../results/p6/s3_arc_source_design_v1.json)\n')
    print('Each pair exchanges the exposure used for every fitted component. Both orders use '
          'the same measured mean. A win requires a unique nearest point. A clear win also '
          'beats zero and the matching no-halo maximum under that same rule. '
          'The control is used only for evaluation. Counts reuse the same pixels.\n')
    print('## Individual fits and exchange pairs\n')
    line('Site','Nearby','Wins','Clear','Either wins','Both win','Both clear','Native wins','Native clear')
    line('---','---',*(['---:']*7))
    native = 'A'*len(FIELDS)
    for r in rows:
        u = r['single']
        values = list(u.values())
        pairs = [(u[k],u[flip(k)]) for k in u if k[0]=='A']
        line(r['label'],r['near'],*[W.count([v[i] for v in values]) for i in (0,1)],
             W.count([x[0] or y[0] for x,y in pairs]),
             *[W.count([x[i] and y[i] for x,y in pairs]) for i in (0,1)],
             *[W.count([u[k][i] for k in (native,flip(native))]) for i in (0,1)])
    W.title('Symmetric rules')
    print('Unit averages original scores. Separate averages fitted scores. Common fits '
          'one strength to the average quadratic at each trial. Native pairs use '
          'internally consistent fits. All pairs include the native pair. Gap equals '
          'nearest injected score minus control maximum.\n')
    line('Site','Nearby','Rule','Wins','Clear','Native win','Native clear','Native gap','Best gap across all pairs')
    line('---','---','---',*(['---:']*6))
    for r in rows:
        for name,vs in r['sym'].items():
            a,b,g = vs[native]
            line(r['label'],r['near'],name,*[W.count([v[i] for v in vs.values()]) for i in (0,1)],
                 a,b,fmt(g),fmt(max(v[2] for v in vs.values())))
    W.title('Individual winning maps on nearby sites')
    print('Keys give the exposure for predictor O, template T, measurement variance M, '
          'source geometry G, peak p, exterior precision W and lens covariance L. '
          'The last column lists single changes that preserve a nearest win at this site.\n')
    line('Site',FIELDS,'Control gap','Winning flips')
    line('---','---','---:','---')
    for r in rows:
        if r['near']:
            for k,(win,clear,gap) in sorted(r['single'].items()):
                if win:
                    kept = [f for i,f in enumerate(FIELDS) if r['single'][k[:i]+flip(k[i])+k[i+1:]][0]]
                    line(r['label'],k,fmt(gap),','.join(kept) or 'none')


if __name__=='__main__':
    report(list(records()))
