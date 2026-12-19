"""D-307/308. Fixed candidate apertures and separate site-blind sectors."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path
import sys
import time
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_arc_starts_swap as U, s3_arc_ring as R
from lenser import arc_partner as P, arc_scale, provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

S, D, A = U.S, U.D, R.A
SPEC = ROOT/'configs/p6_s3_arc_partner_v1.yaml'
ARMS = ('context','low','high','all')


def path(kind):
    return ROOT/f'results/p6/s3_arc_partner_{kind}_v2.json'


def inputs(kind):
    spec = yaml.safe_load(SPEC.read_text())
    patch = ROOT/spec['target_widths']
    if spec['method'] != 'cut' or kind not in ('patch','ring'):
        raise ValueError('unknown method')
    config, jobs = U.inputs()
    meta = config['parent']['parent']['meta']
    seed = meta['base']['config']['seed']
    doc = read_results(U.PATH)
    if not doc['results']['complete'] or D.archive(doc,U.__file__,seed) != config:
        raise ValueError('wrong noise crossing')
    ring, original = R.inputs()
    if ring['meta']['grid'] != meta['grid'] or ring['meta']['base'] != meta['base']:
        raise ValueError('grid or mass mismatch')
    files = [SPEC, patch, U.PATH, U.P.PATH]
    tasks, panels = [], []
    for i, ((row, old, prev), swap, src) in enumerate(zip(jobs,doc['results']['rows'],original,strict=True)):
        ref = read_results(R.path(i))
        if (D.archive(ref,R.__file__,seed) != dict(ring,index=i) or row != src
                or ref['results']['images'] != row['images'][:2] or swap['galaxy'] != row['galaxy']):
            raise ValueError('changed galaxy or ring')
        files.append(R.path(i))
        bank_size = len(meta['grid'])
        sites = set()
        images = []
        for j, key in enumerate(U.W.KEYS):
            if swap[key]['stream'] != 1-j:
                raise ValueError('incorrect stream')
            for stream in (0,1):
                z = prev['exposures'][j] if stream == j else swap[key]
                U.checked(z,old[key][stream],config['parent']['starts'])
                for scores in z['maps'].values():
                    sites.add(int(np.argmax(scores)%bank_size))
                digest = row['images'][j] if j == stream else z['image']
                images.append((j,stream,digest))
        sites = sorted(sites) if kind == 'patch' else []
        panels.append(dict(galaxy=row['galaxy'],sites=sites,images=[v[-1] for v in images]))
        tasks.extend((i,row,j,s,digest,sites) for j,s,digest in images)
    hashes = {str(f.relative_to(ROOT)):file_sha256(f) for f in files}
    return dict(meta=meta, kind=kind, axes=ring['axes'], spec=spec, inputs=hashes,
                widths=yaml.safe_load(patch.read_text())['widths_fwhm'], panels=panels), tasks


def setup(plan):
    global settings, bank, grid, masks
    settings = plan
    meta = plan['meta']
    cfg = meta['base']['config']
    S.setup(cfg)
    grid = np.array(meta['grid'])
    bank = arc_scale.fields(S.model,S.S.cosmo,cfg['scan'],grid,meta['base']['fraction'])
    masks = R.ring.sectors(S.model,cfg['annulus_arcsec'],plan['axes'])


def blind(image, model, fields, regions, both, spec):
    """One image. Fixed masks and candidate fields only."""
    results = []
    for fold in regions:
        _, a, b = fold
        state = P.prepare(model,image,fold,fields)
        order = [(a,b),(b,a)] if both else [(a,b)]
        directions = [P.evaluate(state,image,model.f.radius.ravel(),t,d,spec) for t,d in order]
        results.append(dict(**state[0], directions=directions,
                            masks=[np.flatnonzero(z).tolist() for z in fold]))
    return results


def replay(records, prev, layout):
    if [r['masks'] for r in records] != layout:
        raise ValueError('changed masks')
    for current, saved in zip(records,prev,strict=True):
        D.check(current['fit'],saved['fit'])
        D.check(current['peak'],saved['peak'])
        for z, d in zip(current['directions'],saved['cut'],strict=True):
            for arm, key in [('context','context'),('all','matched')]:
                D.check({k:v for k,v in z['arms'][arm].items() if k!='energy'},d[key])


def measure(task):
    i,row,j,s,digest,sites = task
    base, mu, _ = D.R.exposures(row)
    cfg = settings['meta']['base']['config']
    seed = np.random.SeedSequence(cfg['seed'],spawn_key=tuple(row['id']))
    full = S.observe((base,mu)[j],S.model.f.sky,seed,cfg['noise_stream']+s)
    if hashlib.sha256(full.tobytes()).hexdigest() != digest:
        raise ValueError('wrong image')
    image = A.crop(full,S.model.f.n)
    if settings['kind'] == 'patch':
        out = []
        for site in sites:
            fold = P.aperture(S.model,grid[site],settings['widths'],settings['axes'])
            fields = bank[[site,site+len(grid)]]
            out.extend(blind(image,S.model,fields,[fold],False,settings['spec']))
    else:
        out = blind(image,S.model,bank,masks,True,settings['spec'])
        if j == s:
            ref = read_results(R.path(i))['results']
            replay(out,ref[U.W.KEYS[j]],ref['folds'])
    return dict(galaxy=row['galaxy'], scene=j, stream=s, digest=digest, records=out)


def guarded(task):
    try:
        return measure(task)
    except Exception as exc:
        i,row,j,s,digest,_ = task
        return dict(galaxy=row['galaxy'],scene=j,stream=s,digest=digest,
                    failure=type(exc).__name__,reason=str(exc))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('kind',choices=('patch','ring'))
    kind = parser.parse_args().kind
    dest = path(kind)
    if dest.exists():
        raise FileExistsError(dest)
    plan, tasks = inputs(kind)
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=plan['meta']['base']['config']['seed'],
        config=dict(plan,fingerprint=stamp), entry_point=__file__, dataset_version='D-306 design crossing',
        repo_root=ROOT, packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('dirty code')
    rows = []
    start = time.monotonic()
    with ProcessPoolExecutor(4,initializer=setup,initargs=(plan,)) as pool:
        for rec in pool.map(guarded,tasks):
            rows.append(rec)
            print(kind,len(rows),rec['galaxy'],rec.get('reason','checked'),round(time.monotonic()-start,1),flush=True)
    if (stamp != provenance.code_fingerprint(ROOT) or
            any(file_sha256(ROOT/k)!=v for k,v in plan['inputs'].items())):
        raise ValueError('changed inputs')
    ok = not any('failure' in r for r in rows)
    if not ok:
        dest = dest.with_suffix(f'.failed_{time.time_ns()}.json')
    write_results(dest,results=dict(rows=rows,complete=ok),provenance=p)
    if not ok:
        raise RuntimeError(dest)


if __name__=='__main__':
    main()
