"""D-385. Attribute signed changes on the complete common grid."""
from itertools import combinations, permutations
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_anchor_effects as A

D, W, J = A.D, A.H.M.W, A.H.M.J
INDEX = tuple(range(len(A.FACTORS)))


def switch(i, path):
    return path[:i]+'B'+path[i+1:]


def allocation(scores):
    """Order-averaged marginal, also checked by a subset expansion."""
    sums = np.zeros((len(INDEX),len(scores['AAA'])))
    paths = list(permutations(INDEX))
    for order in paths:
        k = 'AAA'
        for i in order:
            key = switch(i,k)
            sums[i] += scores[key]-scores[k]
            k = key
    sums /= len(paths)
    terms = {}
    check = np.zeros_like(sums)
    for size in range(1,len(INDEX)+1):
        for indices in combinations(INDEX,size):
            key = ''.join('B' if i in indices else 'A' for i in INDEX)
            delta = scores[key]-scores['AAA']
            for prev,value in terms.items():
                if set(prev).issubset(indices):
                    delta = delta-value
            terms[indices] = delta
            for i in indices:
                check[i] += delta/size
    np.testing.assert_allclose(sums,check,rtol=1e-8,atol=1e-9)
    return sums


def contrasts(x):
    i,j = np.triu_indices(x.shape[-1],1)
    return x[...,i]-x[...,j]


def rms(x):
    return np.sqrt(np.mean(contrasts(x)**2,axis=-1))


def leading(x,names):
    return ','.join(names[k] for k in W.peaks(x,range(len(x))))


def marginals(values,i):
    return [values[switch(i,k)]-values[k] for k in A.ARMS if k[i]=='A']


def summarize(z,d,j,tol,scene):
    arms = z['arms']
    if set(arms)!=set(A.ARMS):
        raise ValueError('missing combination')
    scores = {k:np.asarray(v['scores']) for k,v in arms.items()}
    signed = {k:np.asarray(v['terms']) for k,v in arms.items()}
    for k,t in signed.items():
        if t.shape!=(len(A.TERMS),len(d)) or not np.isfinite(t).all() or np.any(t[-1]>0):
            raise ValueError('invalid components')
        np.testing.assert_allclose(t.sum(axis=0),scores[k],rtol=1e-7,atol=1e-7)
        if not scene:
            np.testing.assert_array_equal(t[1],np.zeros_like(d))
    factors = allocation(scores)
    reverse = allocation({k[::-1]:v for k,v in scores.items()})  # reverse the factor order
    np.testing.assert_allclose(reverse[::-1],factors,rtol=1e-8,atol=1e-9)
    rev = allocation({k.translate(str.maketrans('AB','BA')):v for k,v in scores.items()})
    np.testing.assert_allclose(-rev,factors,rtol=1e-8,atol=1e-9)
    terms = signed['BBB']-signed['AAA']
    delta = contrasts(scores['BBB']-scores['AAA'])
    for contrib in (terms,factors):
        np.testing.assert_allclose(contrasts(contrib).sum(axis=0),delta,rtol=1e-7,atol=1e-7)
    peaks = {k:W.peaks(v,range(len(d))) for k,v in scores.items()}
    cov = J.R.unpack(z['delta'],len(d))
    out = dict(factors=rms(factors),terms=rms(terms),peaks=peaks,
               change=float(rms(scores['BBB']-scores['AAA'])),gap=None)
    a,b = peaks['AAA'],peaks['BBB']
    if len(a)==len(b)==1 and a!=b:
        x,y = a[0],b[0]
        s = {k:v[y]-v[x] for k,v in scores.items()}
        var = cov[x,x]+cov[y,y]-2*cov[x,y]
        if var < -1e-9:
            raise ValueError('invalid change variance')
        out['gap'] = dict(values=s, factors=factors[:,y]-factors[:,x],
                          terms=terms[:,y]-terms[:,x],sd=float(np.sqrt(max(0.,var))))
    if scene:
        out['rank'] = {k:W.measure(v,d,j,tol) for k,v in scores.items()}
    else:
        out['maxima'] = [max(scores[k]) for k in ('AAA','BBB')]
    return out


def read():
    plan,jobs,seed = A.inputs()
    doc = D.read_results(A.PATH)
    if not doc['results']['complete'] or D.B.D.archive(doc,A.__file__,seed)!=plan:
        raise ValueError('invalid anchor archive')
    config,other_seed,prior = J.load()
    if seed!=other_seed:
        raise ValueError('incompatible seeds')
    coords = {tuple(key[:4]):(d,j,near) for key,m,d,j,near in prior if key[-1]==0}
    matched = {}
    for row,pair in zip(doc['results']['rows'],jobs,strict=True):
        z, = row['records']
        g,site,scene = key = row['galaxy'],z['site'],row['scene']
        if row['digests']!=[ref['digest'] for _,ref in pair]:
            raise ValueError('wrong anchor')
        for stream,(job,ref) in enumerate(pair):
            if A.B.A.key(job)!=(*key,stream):
                raise ValueError('wrong scene')
            task,_,records = job[0][0]
            grid = np.asarray(records[-1]['grid'])
            d,j,near = coords.pop((g,site,stream,scene))
            if A.digest(grid)!=z['identity']['grid']:
                raise ValueError('wrong grid')
            np.testing.assert_allclose(np.linalg.norm(grid-task[1]['position'],axis=1),d)
            endpoint = 'AB'[stream]*3
            m = z['arms'][endpoint]
            base = ref['records'][0]['scores']['full']
            np.testing.assert_allclose(m['scores'],base,rtol=1e-7,atol=1e-7)
            native = job[1]['records'][0]['arms']['native']
            for term,old in zip([0,1,3],[*native['terms'][:2],-.5*np.array(native['energy'])]):
                np.testing.assert_allclose(m['terms'][term],old[:-1],rtol=1e-7,atol=1e-7)
            if W.peaks(base,range(len(d)))!=W.peaks(m['scores'],range(len(d))):
                raise ValueError('changed winner')
            if scene:
                for field in ('rank','winners','rivals','inside'):
                    compare = [W.measure(np.asarray(v),d,j,config['tolerance'])[field]
                               for v in (base,m['scores'])]
                    if compare[0]!=compare[1]:
                        raise ValueError('changed ranking')
            if stream:
                np.testing.assert_array_equal(d,d0)
            d0 = d
        group = matched.setdefault((g,site),dict(identity=z['identity'],near=near,d=d,j=j))
        np.testing.assert_array_equal(group['d'],d)
        if scene in group or z['identity']!=group['identity'] or near!=group['near'] or j!=group['j']:
            raise ValueError('inconsistent grid or support')
        group[scene] = summarize(z,d,j,config['tolerance'],scene)
    if coords or not all(0 in r and 1 in r for r in matched.values()):
        raise ValueError('incomplete pairing')
    return matched,config['tolerance']


def report(pairs,tol):
    line,fmt,ids,count = W.line,W.fmt,W.ids,W.count
    rows = [(f'{g}/{site}',r) for (g,site),r in pairs.items()]
    near = [r for label,r in rows if r['near']]
    print('# D-385 · Same pixels, different fitted operators\n')
    print('[Design](../research/P6_arc_anchor_effects.md) · [Archive](../../results/p6/s3_arc_anchor_effects_v1.json) · '
          '[Mean image comparison](P6_arc_paired_regions.md)\n')
    print(f'{len(rows)} paired sites, {len(near)} nearby on {len(set(g for (g,s),r in pairs.items() if r["near"]))} '
          f'development galaxies. Radius {tol} arcsec. Every scene uses the identical mean '
          'image under fits A and B. Control and injection have separate images. '
          'O predicts held pixels from the exterior. C sets their weights. T is the raw halo pattern. '
          'Only AAA and BBB correspond to the original fitted operators.\n')
    print('## Nearby sites\n')
    line('Scene','Winner set changes','Unique reversals','O leads','C leads','T leads','Smooth leads','Signal leads','Noise leads','Penalty leads')
    line('---',*(['---:']*9))
    for index,title in enumerate(('Control','Injected')):
        group = [r[index] for r in near]
        line(title,count([x['peaks']['AAA']!=x['peaks']['BBB'] for x in group]),
             count([x['gap'] is not None for x in group]),
             *(count([leading(x[k],names)==f for x in group])
               for k,names in [('factors',A.FACTORS),('terms',A.TERMS)] for f in names))
    W.title('Endpoint comparisons')
    print('Gap is the strongest inside score minus the strongest outside. N/A means one region '
          'has no trial. Rank refers to the nearest grid trial. Control peaks are uncalibrated.\n')
    line('Site','Nearby','Nearest','A winner','B winner','A rank','B rank','A gap','B gap','Control A winner','Control B winner','Control A peak','Control B peak')
    line('---',*(['---:']*12))
    for label,r in rows:
        a,b = [r[1]['rank'][k] for k in ('AAA','BBB')]
        line(label,r['near'],r['j'],ids(a['winners']),ids(b['winners']),a['rank'],b['rank'],
             fmt(a['regional']),fmt(b['regional']),ids(r[0]['peaks']['AAA']),ids(r[0]['peaks']['BBB']),
             *map(fmt,r[0]['maxima']))
    W.title('All-pair score differences')
    print('Root mean square over every unordered trial pair. The first group allocates the change '
          'among fitted operators. The second splits signed score terms. Magnitudes do not add. '
          'Noise is the same realized noise weighted differently by each fit.\n')
    line('Site','Scene','Total','O','C','T','Smooth','Signal','Noise','Penalty')
    line('---','---',*(['---:']*8))
    for label,r in rows:
        for x,title in [(r[1],'Injected'),(r[0],'Control')]:
            line(label,title,fmt(x['change']),*map(fmt,x['factors']),*map(fmt,x['terms']))
    W.title('Signed switches for distinct unique winners')
    print('Freeze both endpoint winners and subtract the A winner score from the B winner score. '
          'Each decomposition adds to the change in that advantage. Positive contributions favor '
          'the B winner. SD is the conditional direct-noise standard deviation of the change including '
          'the shared draw. Winner pairs were selected after observing the maps. No significance test.\n')
    line('Site','Scene','B minus A winner on fit A','B minus A winner on fit B','O','C','T','Smooth','Signal','Noise','Penalty','SD')
    line('---','---',*(['---:']*10))
    for label,r in rows:
        for x,title in [(r[1],'Injected'),(r[0],'Control')]:
            v = x['gap']
            if v:
                line(label,title,fmt(v['values']['AAA']),fmt(v['values']['BBB']),
                     *map(fmt,v['factors']),*map(fmt,v['terms']),fmt(v['sd']))
    W.title('Nearby winner changes by switch context')
    print('For the same fixed winners, range of the signed change in B minus A winner advantage '
          'when switching each component alone from fit A to B, across all backgrounds. '
          'A range spanning zero indicates context dependence.\n')
    line('Site','Scene','O min','O max','C min','C max','T min','T max')
    line('---','---',*(['---:']*6))
    for label,r in rows:
        for x,title in [(r[1],'Injected'),(r[0],'Control')]:
            if r['near'] and x['gap']:
                line(label,title,*(fmt(fn(marginals(x['gap']['values'],i)))
                                   for i in INDEX for fn in (min,max)))
    W.title('Nearby inside versus outside shifts')
    print('Descriptive check of the change in the regional gap from fit A to fit B. '
          'Recompute both regional winners at every switch. Positive values favor the inside.\n')
    line('Site','B gap minus A gap','O','C','T')
    line('---',*(['---:']*4))
    for label,r in rows:
        if r['near']:
            values = {k:x['regional'] for k,x in r[1]['rank'].items()}
            if None in values.values():
                line(label,*(['N/A']*4))
                continue
            effects = allocation({k:np.array([v]) for k,v in values.items()})[:,0]
            diff = values['BBB']-values['AAA']
            np.testing.assert_allclose(effects.sum(),diff,rtol=1e-8,atol=1e-9)
            line(label,fmt(diff),*map(fmt,effects))
    W.title('Winners for every switch combination')
    print('Letters select anchors in O, C, T order. Ties list every winning index.\n')
    line('Site','Scene',*A.ARMS)
    line('---','---',*(['---:']*len(A.ARMS)))
    for label,r in rows:
        for x,title in [(r[1],'Injected'),(r[0],'Control')]:
            line(label,title,*(ids(x['peaks'][k]) for k in A.ARMS))
    print('\nRepeated development scenes only. No favored anchor, new detector, alarm calibration or holdout result.')


if __name__=='__main__':
    report(*read())
