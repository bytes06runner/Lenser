"""Frozen D-204 rules on Hubble COSMOS sources and matched smooth twins."""
import argparse
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_joint as J
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_joint_cosmos_v1.yaml'
PARENT = ROOT/'results/p6/s3_joint_v1.json'
MANIFEST = ROOT/'data/manifests/cosmos_23.5.sha256'
VIEWS = ('cosmos_twin','cosmos')


def verify_files(folder):
    for line in MANIFEST.read_text().splitlines():
        sha,size,name = line.split(maxsplit=2)
        path = folder/name
        if path.stat().st_size!=int(size) or file_sha256(path)!=sha:
            raise ValueError('changed COSMOS file '+name)


def check(truth, cfg):
    from lenser.sim.sources import pool_bucket
    if len(truth)!=2 or any(len(v)!=cfg['groups'] for v in truth):
        raise ValueError('missing groups')
    for pair in zip(*truth,strict=True):
        for k in ('id','macro','galaxy','rotation','position','concentration','truncation_over_Rs','exp_time','modes'):
            if pair[0][k]!=pair[1][k]:
                raise ValueError('changed twin '+k)
        if pair[0]['source']==pair[1]['source'] or set(pair[0]['images']) & set(pair[1]['images']):
            raise ValueError('duplicate images')
    ids = [g['galaxy'] for g in truth[0]]
    if len(set(ids))!=len(ids) or any(pool_bucket(i)!=cfg['bucket'] for i in ids):
        raise ValueError('bad COSMOS selection')


def evaluate(scores, truth, cfg, cuts):
    check(truth,cfg)
    out = {}
    for name,groups,rows in zip(VIEWS,scores,truth,strict=True):
        if len(groups)!=cfg['groups'] or any(len(g)!=3 for g in groups):
            raise ValueError('incomplete images')
        targets = np.asarray([r['position'] for r in rows])[:,None,:]
        table = {}
        for arm in J.ARMS:
            hit = np.array([[J.flags(s,arm,cuts) for s in g] for g in groups])
            pos = np.array([[s[arm]['position'] for s in g] for g in groups])
            near = np.linalg.norm(pos[:,1:]-targets,axis=2)<=cfg['localization']
            located = near & hit[:,1:]
            table[arm] = dict(false=int(hit[:,0].sum()),near=near.sum(0).tolist(),
                              flagged=hit[:,1:].sum(0).tolist(),located=located.sum(0).tolist(),
                              quiet=(located & ~hit[:,:1]).sum(0).tolist())
        out[name] = table
    return out


def run(cfg,parent):
    from scripts import s3_placement as A
    from lenser.joint_light import JointLight
    original = read_results(A.H.P.PARENT)
    old = original['provenance']['config']
    settings,cosmo,probe = A.H.P.B.instrument(old['plan'],old['inherited'])
    verify_files(ROOT/settings[0].cosmos_root)
    scan = A.H.HaloScan(probe.fit,cosmo,cfg)
    method = JointLight(scan,cfg)
    prior = A.H.P.prior_groups(original)+read_results(A.H.PROFILE)['results']['hashes']
    prior += read_results(A.C.STABILITY)['results']['hashes']
    for path in (A.C.I.SCAN,J.R.CONTROL):
        prior.extend(v for side in read_results(path)['results']['truth'] for v in side)
    for path in (J.R.PLACEMENT,J.M.SPENT,J.REFERENCE,PARENT):
        prior += read_results(path)['results']['truth']
    sims = [A.simulator.dl.DeepLenseLikeSimulator(replace(settings[0],source_model=k,
            cosmos_buckets=(cfg['bucket'],))) for k in VIEWS]
    truth,scores = [[],[]],[[],[]]
    used, skipped = set(), []
    for i in range(10*cfg['groups']):
        seed = A.simulator.dl.image_seed(cfg['seed'],1,0,i)
        t = sims[0].draw('no_sub',seed)
        gid = t.params['source_galaxy']
        if gid in used:
            skipped.append(i)
            continue
        used.add(gid)
        for j,sim in enumerate(sims):
            images,info = J.R.draw_pair(A,sim,cosmo,cfg,i,None)
            truth[j].append(info)
            scores[j].append([J.score_image(method,im,scan.measure(im,extended=True),cfg) for im in images])
        if len(used)%4==0:
            print('paired galaxies',len(used),flush=True)
        if len(used)==cfg['groups']:
            break
    A.D.check(truth,prior)
    return dict(truth=truth,scores=scores,skipped_duplicates=skipped,split_hash=A.simulator.digest(truth),
                evaluation=evaluate(scores,truth,cfg,parent['calibration']['cuts']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    parent = read_results(PARENT)
    overrides = yaml.safe_load(CONFIG.read_text())
    if set(overrides)!={'seed','groups','bucket'} or overrides['bucket']!=7:
        parser.error('only the development source pool is allowed')
    cfg = dict(parent['provenance']['config']['plan'],**overrides)
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'],config=dict(plan=cfg,fingerprint=stamp,
                  parent=file_sha256(PARENT),manifest=file_sha256(MANIFEST)),
                  dataset_version='P6 joint scan morphology transfer, GalSim COSMOS 23.5',
                  entry_point=__file__,repo_root=ROOT)
    if prov['git_dirty'] or parent['provenance']['git_dirty'] or args.out.exists():
        parser.error('requires clean code and new output')
    result = run(cfg,parent['results'])
    if stamp!=provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out,results=result,provenance=prov)
    print(read_results(args.out)['results']['evaluation'])
