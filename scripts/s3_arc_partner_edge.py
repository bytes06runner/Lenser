"""D-315. Complete half-ring coverage for unmatched fixed patches only."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_partner_side as S
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

W,P,B = S.W,S.P,S.B
PATH = ROOT/'results/p6/s3_arc_partner_edge_v1.json'


def masks(model,pos,widths,axes):
    _,a,b,w = W.layout(model,pos,widths,axes)
    covered = b.copy()
    for turn in (-1,1):
        _,target,v = S.shifted(model,pos,widths,axes,turn)
        if not np.array_equal(a,target) or (covered&v).any() or (v&~w).any():
            raise ValueError('invalid side sector')
        covered |= v
    f = model.f
    cross = (pos[0]*f.y-pos[1]*f.x).reshape(f.n,f.sampling,f.n,f.sampling).mean((1,3)).ravel()
    out = []
    for side in (cross<0, cross>=0):
        d = w & ~covered & side
        guard = model.blur[a|d].sum(0).A1>0
        e = model.blur@guard.astype(float)==0.
        P.validate_masks(model.blur,e,a,d)
        out.append((e,a,d))
    left,right = [z[2] for z in out]
    if (left&right).any() or not np.array_equal(covered|left|right,w):
        raise ValueError('incomplete coverage')
    return out


def inputs():
    plan,jobs = S.inputs()
    wide = read_results(W.PATH)
    side = read_results(S.PATH)
    seed = plan['meta']['meta']['base']['config']['seed']
    for doc,path,expected in [(side,S.__file__,plan),(wide,W.__file__,
            dict(parent=plan['meta'],archive=plan['patch'],solver='source_then_qr'))]:
        if not doc['results']['complete'] or B.D.archive(doc,path,seed)!=expected:
            raise ValueError('changed archive')
    cases = []
    for (task,base),r,w in zip(jobs,side['results']['rows'],wide['results']['rows'],strict=True):
        for k in ['galaxy','scene','stream','digest']:
            if r[k]!=base[k] or w[k]!=base[k]:
                raise ValueError('wrong image')
        for site,x,y,z in zip(task[-1],base['records'],r['records'],w['records'],strict=True):
            if y['site']!=site or z['site']!=site:
                raise ValueError('wrong site')
            B.D.check(S.combine(x,y['views']),y['combined'])
            if not any(d['selection']['n'] for d in [x['directions'][0],*[t['direction'] for t in y['views']]]):
                cases.append((task,site,x,y,z))
    if not cases:
        raise ValueError('no unmatched patches')
    return dict(parent=plan,wide=file_sha256(W.PATH),side=file_sha256(S.PATH)),cases,seed


def measure(case):
    task,site = case
    image = S.A.image_for(task)
    m = B.S.model
    try:
        fields = B.bank[[site,site+len(B.grid)]]
        views = []
        for fold in masks(m,B.grid[site],B.settings['widths'],B.settings['axes']):
            _,a,d = fold
            state = P.prepare(m,image,fold,fields,block=True)
            result = P.evaluate(state,image,m.f.radius.ravel(),a,d,B.settings['spec'])
            views.append(dict(**state[0],direction=result,masks=[np.flatnonzero(k).tolist() for k in fold]))
        scores = {k:S.mixture([v['direction']['arms'][k] for v in views],int(a.sum())) for k in B.ARMS}
        return dict(site=site,digest=task[4],views=views,combined=scores)
    except Exception as exc:
        return dict(site=site,digest=task[4],failure=type(exc).__name__,reason=str(exc))


def run(plan,cases,seed):
    if PATH.exists():
        raise FileExistsError(PATH)
    stamp = provenance.code_fingerprint(ROOT)
    meta = plan['parent']['meta']
    p = provenance.collect(seed=seed,config=dict(plan,fingerprint=stamp),
        entry_point=__file__,dataset_version='D-314 unmatched geometry',
        repo_root=ROOT,packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('dirty code')
    with ProcessPoolExecutor(min(len(cases),4),initializer=B.setup,initargs=(meta,)) as pool:
        rows = list(pool.map(measure,[(t,site) for t,site,*_ in cases]))
    if (stamp!=provenance.code_fingerprint(ROOT) or file_sha256(W.PATH)!=plan['wide']
            or file_sha256(S.PATH)!=plan['side'] or file_sha256(B.path('patch'))!=plan['parent']['patch']
            or any(file_sha256(ROOT/k)!=v for k,v in meta['inputs'].items())):
        raise ValueError('changed inputs')
    ok = all('failure' not in r for r in rows)
    dest = PATH if ok else PATH.with_suffix(f'.failed_{time.time_ns()}.json')
    write_results(dest,results=dict(complete=ok,rows=rows),provenance=p)
    if not ok:
        raise RuntimeError(dest)


def report(plan,cases,seed):
    doc = read_results(PATH)
    if not doc['results']['complete'] or B.D.archive(doc,__file__,seed)!=plan:
        raise ValueError('invalid record')
    print('# What happened outside the adjacent narrow windows?\n')
    print('D-315 · [Archive](../../results/p6/s3_arc_partner_edge_v1.json) · [Adjacent windows](P6_arc_partner_side.md). '
          'Only patches without any qualifying D-314 match. Each edge fit hides the target and its '
          'own donor area. Outside counts D-312 high partners in the uncovered area. '
          'Edge context and edge high mix the same edge fits without and with matching. '
          'Loss is per pixel. Peak is the larger score over both masses at this fixed site.\n')
    print('COSMOS | Site | Stream | Scene | Outside | Edge counts | Bound fits | Loss centre | Loss D-314 | Loss context | Loss high | Peak centre | Peak D-314 | Peak context | Peak high')
    print('---|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:')
    pairs = {}
    for (task,site,x,y,z),row in zip(cases,doc['results']['rows'],strict=True):
        _,src,j,s,digest,_ = task
        if (row['site'],row['digest'])!=(site,digest) or len(row['views'])!=2:
            raise ValueError('wrong case')
        seen = set(x['masks'][2])
        for v in y['views']:
            seen.update(v['masks'][2])
        outside = set(z['wide']['selection']['high']['ids'])-seen
        sizes = []
        for v in row['views']:
            e,a,d = map(set,v['masks'])
            if (v['fit']['failed'] or v['masks'][1]!=x['masks'][1] or e&(a|d) or d&(seen|a)):
                raise ValueError('invalid fold')
            seen.update(d)
            W.R.verify_selection(v['direction'],d,plan['parent']['meta']['spec'])
            sizes.append(v['direction']['selection']['n'])
        if seen!=set(z['masks'][3]):
            raise ValueError('missing pixels')
        for k in B.ARMS:
            B.D.check(row['combined'][k],S.mixture([v['direction']['arms'][k] for v in row['views']],len(a)))
        arms = [x['directions'][0]['arms']['high'],y['combined']['high'],
                row['combined']['context'],row['combined']['high']]
        nums = [u['loss'] for u in arms]+[max(u['scores']) for u in arms]
        bound = sum(v['fit']['final']['lens_bound'] for v in row['views'])
        pairs.setdefault((src['galaxy'],site,s),{})[j] = np.array([u['scores'] for u in arms])
        print(f"{src['galaxy']} | {site} | {'AB'[s]} | {B.U.W.KEYS[j]} | "
              f"{len(outside)}/{z['wide']['selection']['n']} | {sizes[0]}/{sizes[1]} | {bound} | "
              +' | '.join(f'{q:.6f}' for q in nums))
    print('\nInjected minus paired control score after refitting. An unmatched exposure has no paired change.\n')
    print('COSMOS | Site | Stream | Mass | Centre | D-314 | Edge context | Edge high')
    print('---|---:|---|---:|---:|---:|---:|---:')
    base = plan['parent']['meta']['meta']['base']
    for (gal,site,s),r in sorted(pairs.items()):
        for i,f in enumerate((1.,base['fraction'])):
            val = ' | '.join(f'{q:+.6f}' for q in (r[1]-r[0])[:,i]) if len(r)==2 else 'N/A | N/A | N/A | N/A'
            print(f"{gal} | {site} | {'AB'[s]} | {f*base['config']['scan']['mass']:g} | {val}")
    print('\nPost hoc geometry check at prior winners only. No detector selection, independent validation or location search.')


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--report',action='store_true')
    args = ap.parse_args()
    plan,cases,seed = inputs()
    if args.report:
        report(plan,cases,seed)
    else:
        run(plan,cases,seed)
