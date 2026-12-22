"""D-407. Matched exterior refits with fixed clean targets and cross-swapped filters."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_covariance, s3_arc_exterior_repeat as X

Q, T, S, D = X.Q, X.T, X.S, X.D
V, R = Q.V, Q.R
line, fmt, ratio = R.line, R.fmt, R.ratio
PIN = 'fa05fd9aa5c7f29f840262fa29be050f3ccbb68d'
ENDS = ('NN', 'CC')
PAIRS = ('AB', 'OA', 'OB')
CELLS = tuple(p+f for p in X.SETS for f in X.SETS)


def archive(part, spec, seed):
    path = X.path(part)
    doc = D.read_results(path)
    if (not doc['results']['complete'] or
            D.file_sha256(path) != D.B.D.committed_sha(PIN, str(path.relative_to(ROOT)))):
        raise ValueError('changed shard')
    cfg = D.B.D.archive(doc, X.__file__, seed)
    if (cfg['registry'] != D.file_sha256(X.CONFIG) or cfg['noise'] != spec
            or cfg['repeat_parent'] != D.file_sha256(X.P.L.PATH) or cfg.pop('part') != part):
        raise ValueError('different registry or D-406')
    return doc['results']['rows'], cfg


def streams(z, spec, hashes, seen):
    if set(z['streams']) != set(spec['repeats']):
        raise ValueError('missing repeats')
    for k, rep in enumerate(spec['repeats']):
        inputs = z['streams'][rep]
        if len(inputs) != spec['exposures_per_repeat']:
            raise ValueError('missing exposure')
        for j, v in enumerate(inputs):
            key = (spec['namespace'], *z['image_id'], k, j)
            if tuple(v['key']) != key:
                raise ValueError('wrong key')
            digest = v['normals']
            if hashes.setdefault(key, digest) != digest or seen.setdefault(digest, key) != key:
                raise ValueError('noise keys do not match intended pairing')
            rng = np.random.default_rng(np.random.SeedSequence(spec['entropy'], spawn_key=key))
            if X.A.digest(rng.standard_normal((2, *z['shape']))) != digest:
                raise ValueError('Gaussian stream mismatch')


def records():
    _, seed, _ = V.R.X.S.R.J.load()
    spec = yaml.safe_load(X.CONFIG.read_text())
    old = V.R.X.S.pinned(X.P.L, X.P.PIN, seed)
    index, hashes, seen, galaxies, sites = {}, {}, {}, {}, {}
    frames = {}
    shards = [archive(i, spec, seed) for i in range(spec['shards'])]
    for i, (data, cfg) in enumerate(shards):
        if cfg != shards[0][1]:
            raise ValueError('different shard configuration')
        refs = []
        for row in old:
            site = row['galaxy'], row['records'][0]['site']
            if sites.setdefault(site, len(sites)) % len(shards) == i:
                refs.append(row)
        for row, ref in zip(data, refs, strict=True):
            z, = row['records']
            oldz, = ref['records']
            if (any(row[k] != ref[k] for k in ('galaxy', 'scene', 'digests'))
                    or any(z[k] != oldz[k] for k in ('site','smooth','identity','mean'))):
                raise ValueError('changed roster')
            key = (f"{row['galaxy']}/{z['site']}", row['scene'])
            if key in index or galaxies.setdefault(tuple(z['image_id']),row['galaxy']) != row['galaxy']:
                raise ValueError('duplicate scene or ambiguous identity')
            streams(z, spec, hashes, seen)
            identity = tuple(z['image_id']), row['scene']
            frame = z['light'], z['shape'], [v['image'] for k in spec['repeats'] for v in z['streams'][k]]
            if frames.setdefault(identity, frame) != frame:
                raise ValueError('different full frames across disks on one image')
            index[key] = z
    rows = Q.records()
    for r in rows:
        r['refits'] = {}
        for i, scene in enumerate(Q.SCENES):
            z = index.pop((r['site'], i))
            if not i:
                ref = z
            elif (any(z[k] != ref[k] for k in ('smooth', 'identity', 'image_id','shape'))
                  or z['light'] == ref['light']):
                raise ValueError('broken control match')
            if set(z['cells']) != set(ENDS):
                raise ValueError('wrong endpoints')
            r['refits'][scene] = {}
            for end in ENDS:
                cells = z['cells'][end]
                if set(cells) != set(CELLS):
                    raise ValueError('incomplete cross')
                vals = {k: T.components(cells[k]) for k in CELLS}
                for k, v in vals.items():
                    np.testing.assert_array_equal(v[2], 0.)
                    np.testing.assert_array_equal(v[1], vals['O'+k[1]][1])
                    if not i:
                        np.testing.assert_array_equal(v[1], 0.)
                Q.check_order(vals['OO'].sum(axis=0), r['maps'][scene][1, T.CELLS.index(end)])
                r['refits'][scene][end] = vals
    if index:
        raise ValueError('extra scenes')
    return rows


def matrix(row, scene, end, transition):
    u, v = transition
    vals = row['refits'][scene][end]
    return np.stack([vals[k].sum(axis=0) for k in (u+u, v+u, u+v, v+v)])


def status(x, y):
    a, b = V.positive_peaks(x), V.positive_peaks(y)
    if len(a)>1 or len(b)>1:
        return 'tie'
    if not a or not b:
        return 'lost' if a else 'new' if b else 'empty'
    return 'same' if a == b else 'moved'


def group_rms(rows, scene, end, transition):
    vals = {}
    for row in rows:
        rms = Q.pair_rms(matrix(row, scene, end, transition))
        vals.setdefault(row['galaxy'], []).append(rms**2)
    return np.sqrt(np.mean([np.mean(u, axis=0) for u in vals.values()], axis=0))


def winner(x, j):
    return V.positive_peaks(x) == [j]


def code(x):
    return R.ids(V.positive_peaks(x)) or 'none'


def csv_maps(rows):
    w = csv.writer(sys.stdout, lineterminator='\n')
    w.writerow(['site','scene','endpoint','prediction','filter','trial','smooth_error','signal','signed','profile'])
    for r in rows:
        for scene, ends in r['refits'].items():
            for end, cells in ends.items():
                for cell, parts in cells.items():
                    x = parts.sum(axis=0)
                    for j, (g, s, val, score) in enumerate(zip(*parts[:2], x, Q.score(x), strict=True)):
                        w.writerow([r['site'],scene,end,*cell,j,g,s,val,score])


def report(rows):
    print('# D-407 · Do false peaks repeat with new exterior noise?\n')
    print('[Protocol](../research/P6_arc_exterior_repeat.md) · [First batch](../../results/p6/s3_arc_exterior_repeat_v1_0.json) · '
          '[Second batch](../../results/p6/s3_arc_exterior_repeat_v1_1.json) · [Full grid](P6_arc_exterior_repeat.csv)\n')
    print('O is the original exposure pair. A and B are fresh independent pairs for the same '
          'selected simulations. Hidden light is clean throughout. For a cell like AO the '
          'first letter chooses the prediction, the second the filter including its pattern '
          'and covariance. NN and CC are the D-404 endpoint recipes.\n')
    print('The archive config inherits ancestor fields including D-406 draws and stream. '
          'Only the noise registry and per-record stream keys specify new realizations. '
          'These disks overlap on the same galaxies. A positive peak is not a calibrated detection.\n')
    R.table('Full refit repeatability', 'Same requires identical unique positive leaders. '
            'Lost and new count transitions to and from no positive peak. Empty means neither '
            'map had a positive peak. Order compares every pair of signed trial values before '
            'clipping. No trial counts are treated as independent observations.',
            ['Group','Scene','End','Change','Disks','Same','Moved','Lost','New','Empty','Tie','Positive order'])
    for group, subset in Q.strata(rows):
        for scene in Q.SCENES:
            for end in ENDS:
                for change in PAIRS:
                    pairs = [matrix(r, scene, end, change)[[0,3]] for r in subset]
                    sts = [status(*p) for p in pairs]
                    line(group, scene, end, change, len(pairs),
                         *[sts.count(k) for k in ('same','moved','lost','new','empty','tie')],
                         ratio(V.concordance(*p)>0 for p in pairs))
    R.table('Signal safeguards', 'The nearest injected trial must be positive and uniquely '
            'first for a win. Paired change is injection minus control at the same trial. '
            'Original control leaders are protected here only as diagnostic anchors. '
            'The last column counts positive control disks regardless of original status.',
            ['Group','End','Cell','Positive nearest','Nearest wins','Positive paired change',
             'Retained original control leader','Positive control disks'])
    for group, subset in Q.strata(rows):
        for end in ENDS:
            for cell in CELLS:
                data = [(r['j'], *(r['refits'][s][end][cell].sum(axis=0) for s in Q.SCENES),
                         V.positive_peaks(r['refits']['control'][end]['OO'].sum(axis=0))) for r in subset]
                line(group, end, cell, ratio(R.positive(v[j]) for j,u,v,p in data),
                     ratio(winner(v,j) for j,u,v,p in data), ratio(R.positive(v[j]-u[j]) for j,u,v,p in data),
                     ratio(V.positive_peaks(u)==p for j,u,v,p in data if len(p)==1),
                     ratio(bool(V.positive_peaks(u)) for j,u,v,p in data))
    R.table('Prediction versus filter', 'RMS of signed changes across trial pairs. '
            'Contributions average both switch orders before RMS. Aggregate disks within each '
            'galaxy and give each galaxy equal weight. Interaction is reported separately.',
            ['Group','Scene','End','Change','Galaxy selection','Prediction','Filter','Interaction','Lead'])
    for group, subset in Q.strata(rows):
        groups = [('All',subset)]
        for g in sorted({r['galaxy'] for r in subset}):
            for keep in (True,False):
                subs = [r for r in subset if (r['galaxy']==g)==keep]
                if subs:
                    groups.append((('Only ' if keep else 'Omit ')+g,subs))
        for scene in Q.SCENES:
            for end in ENDS:
                for change in PAIRS:
                    for name, sub in groups:
                        z = group_rms(sub,scene,end,change)
                        line(group,scene,end,change,name,fmt(z[5]),fmt(z[6]),fmt(z[4]),
                             {'+':'prediction','-':'filter','tie':'tie'}[V.compare(z[5],z[6])])
    R.table('Where did the peak move?', 'Each row compares the first and last diagonal '
            'maps in a change. All leader sets are given as trial indices.',
            ['Site','Nearby','Scene','End','Change','Before','New prediction','New filter','After',
             'Order','Prediction RMS','Filter RMS','Interaction RMS'])
    for r in rows:
        for scene in Q.SCENES:
            for end in ENDS:
                for change in PAIRS:
                    x = matrix(r,scene,end,change)
                    z = Q.pair_rms(x)
                    line(r['site'],r['near'],scene,end,change,*Q.winners(x),fmt(V.concordance(x[0],x[3])),
                         fmt(z[5]),fmt(z[6]),fmt(z[4]))
    R.table('Paired transfer', 'Changes in the residual against smooth light include response '
            'to the halo in the exterior fit and any filter movement. The signal column is '
            'only the direct held contribution. The paired signed change is their sum.',
            ['Site','Nearby','End','Cell','Trial','Control max score','Injected target',
             'Smooth change','Signal','Paired change'])
    for r in rows:
        j = r['j']
        for end in ENDS:
            for cell in CELLS:
                u,v = [r['refits'][s][end][cell] for s in Q.SCENES]
                g, signal, _ = (v-u)[:,j]
                delta = v[:,j].sum()-u[:,j].sum()
                S.close(g+signal, delta)
                line(r['site'],r['near'],end,cell,j,fmt(Q.score(u.sum(axis=0)).max()),
                     fmt(v[:,j].sum()),fmt(g),fmt(signal),fmt(delta))
    R.table('Original competitors and moving rivals',
            'Controls use each original OO positive leader. Injections use the nearest trial. '
            'Keep every tied original competitor separate. The free gap uses the strongest '
            'other trial in each cell. Missing positive control leaders have no target.',
            ['Site','Scene','End','Target','Cell','Signed target','Original rival','Fixed gap','Free rival','Free gap'])
    for r in rows:
        for scene in Q.SCENES:
            for end in ENDS:
                vals = r['refits'][scene][end]
                orig = vals['OO'].sum(axis=0)
                for j in [r['j']] if scene=='injected' else V.positive_peaks(orig):
                    rest = [i for i in range(len(orig)) if i!=j]
                    for k in V.W.peaks(orig, rest):
                        for cell in CELLS:
                            v = vals[cell].sum(axis=0)
                            line(r['site'],scene,end,j,cell,fmt(v[j]),k,fmt(v[j]-v[k]),
                                 R.ids(V.W.peaks(v,rest)),fmt(v[j]-max(v[rest])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--maps', action='store_true')
    (csv_maps if parser.parse_args().maps else report)(records())
