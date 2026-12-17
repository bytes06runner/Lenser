"""D-204. Joint source and lens refit on independent grouped halo injections."""
import argparse
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_matched_cuts as M
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

R = M.R
CONFIG = ROOT/'configs/p6_s3_joint_v1.yaml'
REFERENCE = ROOT/'results/p6/s3_matched_cuts_v1.json'
ARMS = ('reference','detector','host','source')


def lock(cal, reference, cfg):
    """Keep the original image-based bins. Match empirical flags in each."""
    cuts = {'reference': {k:reference[k] for k in ('low','high')}}
    budgets = {}
    for band in ('low','high'):
        rows = [s for view in cal for s in view if s['band']==band]
        k = sum(r['reference']['score'] > reference[band] for r in rows)
        budgets[band] = dict(n=len(rows), flags=k)
        for arm in ARMS[1:]:
            z = np.array([r[arm]['score'] for r in rows])
            if not np.isfinite(z).all() or not 0 < k < len(z):
                raise ValueError('invalid calibration')
            cut = np.sort(z)[-1-k]
            if (z>cut).sum() != k:
                raise ValueError('calibration ties')
            cuts.setdefault(arm,{})[band] = cut
    return dict(cuts=cuts, budgets=budgets)


def flags(row, arm, cuts):
    return row[arm]['score'] > cuts[arm][row['band']]


def evaluate(scores, truth, calibration, cfg):
    cuts = calibration['cuts']
    n = cfg['groups']
    if n%2 or len(scores)!=4:
        raise ValueError('missing views or unbalanced slope strata')
    rng = np.random.default_rng(cfg['seed']+1)
    draws = np.hstack([2*rng.integers(n//2,size=(cfg['bootstrap'],n//2))+j for j in (0,1)])
    views, events = {}, {k:[] for k in ARMS}
    for v,(name,groups,info) in enumerate(zip(R.VIEWS,scores,truth,strict=True)):
        if len(groups)!=n or len(info)!=n or any(len(g)!=3 for g in groups):
            raise ValueError('incomplete groups')
        if any(t['gamma'] != (cfg['slopes'][i%2] if v>=2 else None) for i,t in enumerate(info)):
            raise ValueError('slope pairing')
        target = np.array([r['position'] for r in info])[:,None]
        views[name] = {}
        for k in ARMS:
            hit = np.array([[flags(s,k,cuts) for s in g] for g in groups])
            pos = np.array([[s[k]['position'] for s in g] for g in groups])
            if not np.isfinite(pos).all():
                raise ValueError('invalid location')
            near = np.linalg.norm(pos[:,1:]-target,axis=2)<=cfg['localization']
            twin = np.linalg.norm(pos[:,:1]-target,axis=2)<=cfg['localization']
            found = near & hit[:,1:]
            events[k].append(np.stack([near,found],axis=2).astype(float))
            views[name][k] = dict(near=near.sum(0).tolist(), located=found.sum(0).tolist(),
                flagged=hit[:,1:].sum(0).tolist(), false=int(hit[:,0].sum()),
                quiet=(found & ~hit[:,:1]).sum(0).tolist(), twin=(twin & hit[:,1:]).sum(0).tolist(),
                false_by_slope=[int(hit[j::2,0].sum()) for j in (0,1)] if v>=2 else [])
    def diff(key, which):
        # Shape after averaging paired views is group x mass x event.
        change = (np.array(events['source'])-np.array(events[key]))[which].mean(0)
        return dict(gain=change.mean(0).tolist(),
                    ci=np.quantile(change[draws].mean(1),[.025,.975],axis=0).tolist())
    contrasts = {k:diff(k,[1,3]) for k in ARMS[:-1]}
    smooth = diff('reference',[0,2])
    flat = [s for groups in scores for g in groups for s in g]
    status = {}
    for key in ('source','detector'):
        status[key] = dict(capped=sum(min(s['start_status']+s[key+'_fit']['status'])<=0 for s in flat),
                           boundary=sum(s[key+'_fit']['boundary'] for s in flat))
    checks = dict(position=all(contrasts[k]['ci'][0][0][0]>0 for k in ('reference','detector')),
                  recovery=contrasts['reference']['ci'][0][0][1]>0,
                  smooth=smooth['gain'][1][1]>=-cfg['max_smooth_loss'],
                  false=max(v['source']['false'] for v in views.values())/n<=cfg['max_view_false'],
                  fits=max(p['capped'] for p in status.values())/len(flat)<=cfg['max_failed_fraction'])
    return dict(views=views, clumpy=contrasts, smooth=smooth, fits=status, checks=checks,
                passed=all(checks.values()))


def score_image(method, im, reference, cfg):
    _, scale = R.features(reference)
    out = method.measure(im)
    out.update(reference=reference['joint'], band='low' if scale<=cfg['scale_split'] else 'high',
               scale=scale, reference_capped=reference['capped'])
    return out


def run(cfg, spent, parent):
    from scripts import s3_placement as A
    from lenser.joint_light import JointLight
    original = read_results(A.H.P.PARENT)
    old = original['provenance']['config']
    settings, cosmo, probe = A.H.P.B.instrument(old['plan'],old['inherited'])
    scan = A.H.HaloScan(probe.fit,cosmo,cfg)
    method = JointLight(scan,cfg)
    prior = A.H.P.prior_groups(original)+read_results(A.H.PROFILE)['results']['hashes']
    prior += read_results(A.C.STABILITY)['results']['hashes']
    for path in (A.C.I.SCAN,R.CONTROL):
        prior.extend(v for side in read_results(path)['results']['truth'] for v in side)
    prior += read_results(R.PLACEMENT)['results']['truth']+spent['results']['truth']+parent['results']['truth']
    sims = [A.simulator.dl.DeepLenseLikeSimulator(s) for s in settings]
    cal = []
    for v,name in enumerate(R.VIEWS):
        view = []
        for i,info in enumerate(spent['results']['truth'][v]):
            ims,meta = A.draw(sims[v%2],cosmo,spent['provenance']['config']['plan'],i,info['gamma'])
            if meta['images'][0] != info['images'][0]:
                raise ValueError('calibration image hash mismatch')
            view.append(score_image(method,ims[0],spent['results']['scores'][v][i][0],cfg))
        cal.append(view)
        print('replayed negatives',name,flush=True)
    calibration = lock(cal,parent['results']['locked']['cuts'],cfg)
    print('locked',calibration,flush=True)
    scores, truth = [], []
    for v,name in enumerate(R.VIEWS):
        rows, infos = [], []
        for i in range(cfg['groups']):
            gamma = cfg['slopes'][i%2] if v>=2 else None
            ims,info = R.draw_pair(A,sims[v%2],cosmo,cfg,i,gamma)
            rows.append([score_image(method,im,scan.measure(im,extended=True),cfg) for im in ims])
            infos.append(info)
        scores.append(rows)
        truth.append(infos)
        print('evaluated',name,flush=True)
    A.D.check(truth,prior)
    for group in zip(*truth,strict=True):
        for key in ('position','concentration','truncation_over_Rs'):
            if any(r[key]!=group[0][key] for r in group):
                raise ValueError('unmatched halo')
    return dict(negatives=cal, calibration=calibration, scores=scores, truth=truth,
                split_hash=A.simulator.digest(truth), evaluation=evaluate(scores,truth,calibration,cfg))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    spent, parent = map(read_results,(M.SPENT,REFERENCE))
    hashes = [file_sha256(p) for p in (R.CONTROL,R.PLACEMENT,M.SPENT)]
    if parent['provenance']['config']['parents']!=hashes or any(d['provenance']['git_dirty'] for d in (spent,parent)):
        parser.error('invalid inputs')
    cfg = dict(parent['provenance']['config']['plan'],**yaml.safe_load(CONFIG.read_text()))
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'],config=dict(plan=cfg,fingerprint=stamp,
              parents=hashes+[file_sha256(REFERENCE)]),dataset_version='P6 joint light development',
              entry_point=__file__,repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean checkout and fresh output')
    result = run(cfg,spent,parent)
    if provenance.code_fingerprint(ROOT)!=stamp:
        raise RuntimeError('code changed during evaluation')
    write_results(args.out,results=result,provenance=prov)
    print(read_results(args.out)['results']['evaluation'])
