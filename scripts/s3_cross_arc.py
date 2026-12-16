"""D-188. Predict opposite-side light on fresh development templates without injected mass."""
import argparse
from dataclasses import asdict, replace
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_source_light as L
from lenser import cross_arc as C, provenance
from lenser.hashing import assert_disjoint, file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_cross_arc_v1.yaml'
PARENT = ROOT/'results/p6/s3_source_light_v1.json'
G = L.G


def previous():
    docs = [read_results(p) for p in (L.R.PILOT, L.READOUT, PARENT)]
    if any(d['provenance']['git_dirty'] for d in docs):
        raise ValueError('unverified scene archive')
    return docs[0]['results']['scenes'] + [v for d in docs[1:] for s in d['results']['hashes'] for v in s]


def check(groups, prior):
    for key in ('macro', 'source', 'images'):
        def values(batch):
            return {v for view in batch for row in view
                    for v in (row[key] if key == 'images' else [row[key]])}
        assert_disjoint(dict(current=values(groups), previous=values(prior)))
    for scene in zip(*groups, strict=True):
        if any(len({G.H.digest(g[k]) for g in scene}) != 1 for k in ('id', 'macro', 'exp_time', 'modes')):
            raise ValueError('unmatched source controls')
    for rows in groups:
        G.validate([rows])


def render(cfg, inherited):
    base = dict(inherited['base'], seed=cfg['seed'])
    sim, cosmo, _ = G.H.setup(base)
    plan = inherited['plan']
    s = replace(sim.s, psf_fwhm=plan['psf_arcsec'], supersampling=cfg['generation_sampling'])
    variants = L.R.conditions(s, inherited['mix'])[:2]
    rows, images = [], []
    for v in variants:
        gen = G.H.dl.DeepLenseLikeSimulator(v)
        draws = [G.H.draw_group(gen, cosmo, base, 1, i) for i in range(cfg['groups'])]
        images.append([im[1, 0] for im, _ in draws])
        rows.append([r for _, r in draws])
    check(rows, previous())
    fits = [G.AngularFit(s.pix_scale, s.psf_fwhm, s.background_rms*10**s.log10_exp_time_range[0],
                         cfg['fit_width'], cfg['max_nfev'], sampling=grid) for grid in cfg['fit_sampling']]
    results = {}
    for name, scenes in zip(('smooth', 'knots'), images):
        results[name] = []
        for fit in fits:
            results[name].append([[C.score(fit, im, cfg['gap_each_side'], direction,
                                           plan['peak_count'], plan['scales_arcsec'])
                                   for direction in (False, True)] for im in scenes])
            print('fit', name, fit.sampling, flush=True)
    return dict(settings=[asdict(s) for s in variants], records=results,
                hashes=[[{k: g[k] for k in ('id', 'macro', 'source', 'images')} for g in view] for view in rows],
                split_hash=G.H.digest(rows), **C.summary(results, cfg))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    plan = yaml.safe_load(CONFIG.read_text())
    old = read_results(PARENT)['provenance']['config']
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=plan['seed'], config=dict(plan=plan, inherited=old,
                              parent=file_sha256(PARENT), fingerprint=stamp),
                              dataset_version='P6 exploratory angular negatives across detector halves',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean code and new output')
    result = render(plan, old)
    if stamp != provenance.code_fingerprint(ROOT):
        raise RuntimeError('changed code')
    write_results(args.out, results=result, provenance=prov)
    saved = read_results(args.out)['results']
    print(saved['summary'], saved['screens'], saved['unconverged'])
