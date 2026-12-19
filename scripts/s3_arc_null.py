"""D-259. Independent and shared-noise controls on existing development galaxies."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_wide_report as W
from lenser import arc_null,provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results,write_results

S = W.D.B.S
PARTS = W.D.PARTS


def path(i):
    return ROOT/f'results/p6/s3_arc_null_v1_part{i}.json'


def plan(i):
    return dict(config=W.D.plan(0)['config'],part=i,parts=PARTS,
                search=file_sha256(W.D.B.PATH),
                parents=[file_sha256(W.D.path(j)) for j in range(PARTS+1)],
                calibration=file_sha256(path(0)) if i else None)


def check(out,parent):
    if (parent['failed'] or out['digest']!=parent['initial']['vector_sha256']
            or out['continued']!=parent['continued']['vector_sha256']):
        raise ValueError('foreground mismatch')
    calc = arc_null.scores(out['terms'],out['rms'])
    for k in ('joint','direction'):
        np.testing.assert_allclose(calc[k],parent['maps'][k],rtol=1.e-7,atol=1.e-6)
    np.testing.assert_allclose(out['terms']['energy'],parent['energy'],rtol=1.e-7,atol=1.e-6)
    np.testing.assert_allclose(out['rms'],parent['rms'],rtol=1.e-10)


def measure(task):
    row,wide = task
    data = []
    W.D.B.P.V.verify_scene(row,data)
    images = [im for _,im in data[:2]]
    if len(images)==2:
        seed = np.random.SeedSequence(S.cfg['seed'],spawn_key=tuple(row['id']))
        sky = S.sim.s.background_rms*row['exp_time']
        def shared(light):
            return S.observe(light,sky,seed,S.cfg['noise_stream'])
        np.testing.assert_array_equal(shared(data[0][0]),images[0])
        images.append(shared(data[1][0]))
    fits = [arc_null.measure(S.model,im) for im in images]
    for observed,ref in zip(fits[:2],wide['fits'][:2],strict=True):
        check(observed,ref)
    return dict(galaxy=wide['galaxy'],images=[hashlib.sha256(im.tobytes()).hexdigest()
                for im in images],fits=fits)


def subset(run,i,cfg):
    return W.D.subset(run,cfg,i)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('part',type=int,choices=range(PARTS+1))
    i = parser.parse_args().part
    meta = plan(i)
    cfg = meta['config']
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'],config=dict(meta,fingerprint=stamp),
        dataset_version='D-249 fitted template controls with matched noise',entry_point=__file__,
        repo_root=ROOT,packages=provenance.DEFAULT_PACKAGES+('scipy','astropy','numba','scikit-learn'))
    if prov['git_dirty'] or path(i).exists():
        raise ValueError('requires clean code and new output')
    if i and read_results(path(0))['provenance']['config']!=dict(plan(0),fingerprint=stamp):
        raise ValueError('different calibration')
    _,run,_,wide = W.replay()
    jobs = list(zip(subset(run,i,cfg),subset(wide,i,cfg),strict=True))
    start = time.monotonic()
    rows = []
    with ProcessPoolExecutor(4,initializer=S.setup,initargs=(cfg,)) as pool:
        for row in pool.map(measure,jobs):
            rows.append(row)
            if len(rows)%4==0:
                print(i,len(rows),'/',len(jobs),round(time.monotonic()-start,1),flush=True)
    if stamp!=provenance.code_fingerprint(ROOT) or plan(i)!=meta:
        raise ValueError('changed code or data')
    write_results(path(i),results=dict(rows=rows,seconds=time.monotonic()-start),provenance=prov)


if __name__=='__main__':
    main()
