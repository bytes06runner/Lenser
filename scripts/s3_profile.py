"""D-190. Fresh paired stress test of the fixed D-189 decision rules."""
import argparse
from dataclasses import replace
import hashlib
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_bending as B
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

D, G = B.D, B.G
H = G.H
PARENT = ROOT/'results/p6/s3_bending_v1.json'
CONFIG = ROOT/'configs/p6_s3_profile_v1.yaml'
VIEWS = ('repeat', 'galaxy', 'slope', 'both')


def change_source(s, rng, cfg):
    radius = rng.uniform(*cfg['source_radius'])
    e = rng.uniform(0., cfg['ellipticity_max'])
    phi = rng.uniform(0., 2*np.pi)
    total = s.source_amp*s.source_r_sersic**2 + s.source_knot_amp*s.source_knots*s.source_knot_r_sersic**2
    n = int(rng.integers(cfg['knot_counts'][0], cfg['knot_counts'][1]+1))
    share = rng.uniform(*cfg['knot_fraction'])
    return replace(s, source_r_sersic=radius, source_e1=e*np.cos(phi), source_e2=e*np.sin(phi),
                   source_amp=total*(1-share)/radius**2, source_knots=n,
                   source_knot_amp=total*share/(n*s.source_knot_r_sersic**2))


def prior_groups(parent):
    previous = D.previous()+read_results(ROOT/'results/p6/s3_cross_arc_v1.json')['results']['hashes']
    return previous+[v for side in parent['results']['hashes'] for v in side]


def triplet(s, seed, gamma, noise):
    sim = H.dl.DeepLenseLikeSimulator(s)
    images, populations = [], []
    for label in ('no_sub', 'cdm', 'axion'):
        t = sim.draw(label, seed)
        modes = H.angular(t, 'MULTIPOLE_ELL')
        names = t.lens_list[:2]+['MULTIPOLE_ELL']*2+t.lens_list[4:]
        kw = t.lens_kw[:2]+modes+t.lens_kw[4:]
        if gamma is not None:
            names[0] = 'EPL'
            kw[0] = dict(kw[0], gamma=gamma)
        if label == 'no_sub':
            phi = np.linspace(0, 2*np.pi, 180, endpoint=False)
            radii = np.array([.1, .5, 1., 2., 3.])[:, None]*kw[0]['theta_E']
            convergence = sim._lens_model(names, None).kappa((radii*np.cos(phi)).ravel(),
                                                              (radii*np.sin(phi)).ravel(), kw)
            if not np.all(np.isfinite(convergence) & (convergence > 0)):
                raise ValueError('invalid sampled density')
            source, macro = H.digest(t.src_kw), H.digest(t.lens_kw[:2])
        if H.digest(t.src_kw) != source or H.digest(t.lens_kw[:2]) != macro:
            raise ValueError('unmatched triplet')
        populations.append(t.lens_kw[4:])
        mu = sim.render(names, kw, t.src_list, t.src_kw, t.exp_time)
        images.append(mu + np.sqrt(np.abs(mu))*noise[0] + s.background_rms*t.exp_time*noise[1])
    return images, dict(id=list(seed.spawn_key), macro=macro, modes=modes, exp_time=t.exp_time,
                        source=source, gamma=gamma, population=H.digest(populations),
                        images=[hashlib.sha256(x.tobytes()).hexdigest() for x in images])


def render(cfg, parent):
    old = parent['provenance']['config']
    (_, s), _, probe = B.instrument(old['plan'], old['inherited'])
    records, states, features = [[] for _ in VIEWS], [], []
    for i in range(cfg['groups']):
        seed = H.dl.image_seed(cfg['seed'], 1, 0, i)
        rng = np.random.default_rng(np.random.SeedSequence(seed.entropy, spawn_key=seed.spawn_key+(100,)))
        changed = change_source(s, rng, cfg)
        slope = cfg['slopes'][i % 2]
        noise = np.random.default_rng(np.random.SeedSequence(seed.entropy,
                    spawn_key=seed.spawn_key+(101,))).standard_normal((2, s.num_pix, s.num_pix))
        data = []
        for j, (setting, g) in enumerate(((s, None), (changed, None), (s, slope), (changed, slope))):
            ims, row = triplet(setting, seed, g, noise)
            records[j].append(row)
            block = []
            for image in ims:
                v, status = probe.measure(image, old['inherited']['plan'])
                states.append(status)
                block.append(v)
            data.append(block)
        features.append(data)
        if (i+1) % 10 == 0:
            print('groups', i+1, flush=True)
    D.check(records, prior_groups(parent))
    for rows in zip(*records):
        if (len({r['population'] for r in rows}) != 1 or
                any(rows[i]['source'] != rows[i+2]['source'] for i in (0, 1))):
            raise ValueError('changed populations or source')
    return np.swapaxes(features, 0, 1), dict(hashes=records, split_hash=H.digest(records), fits=states,
                                  unconverged=sum(min(t['rigid'], t['flexible']) <= 0 for t in states))


def evaluate(x, fitted, cfg):
    n = cfg['groups']
    if x.shape[:3] != (4, n, 3) or not np.isfinite(x).all():
        raise ValueError('invalid array')
    prob = B.predict(x, fitted)
    draws = np.random.default_rng(cfg['seed']+1).integers(n, size=(cfg['bootstrap'], n))
    def interval(d):
        return dict(mean=d.mean(), ci=np.quantile(d[draws].mean(1), [.025, .975]).tolist())
    scores, counts = {}, {}
    for k, p in prob.items():
        pred = p.argmax(-1)
        correct = pred == np.arange(3)
        brier = np.square(p-np.eye(3)).sum(-1)
        scores[k] = dict(accuracy=correct.mean(-1), brier=brier.mean(-1))
        counts[k] = {}
        for j, name in enumerate(VIEWS):
            counts[k][name] = dict(accuracy=correct[j].mean(), recall=correct[j].mean(0).tolist(),
                                    brier=brier[j].mean(), false_rate=1-correct[j, :, 0].mean(),
                                    confusion=[np.bincount(col, minlength=3).tolist() for col in pred[j].T])
            if j >= 2:
                counts[k][name]['by_slope'] = {str(g): dict(accuracy=correct[j, i::2].mean(),
                           recall=correct[j, i::2].mean(0).tolist()) for i,g in enumerate(cfg['slopes'])}
    changes, screens = {}, {}
    for k in ('bending', 'radial', 'rotated'):
        changes[k] = {}
        for metric in ('accuracy', 'brier'):
            d = scores[k][metric]-scores['source'][metric]
            changes[k][metric] = {v: interval(a) for v, a in zip(VIEWS, d)}
        screens[k] = {v: dict(gain=changes[k]['accuracy'][v]['mean'] >= cfg['min_gain'] and
                              changes[k]['accuracy'][v]['ci'][0] > 0,
                              probability=changes[k]['brier'][v]['ci'][1] < 0,
                              recall=min(counts[k][v]['recall']) >= cfg['min_recall'])
                      for v in VIEWS}
    return dict(methods=counts, changes=changes, screens=screens)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    cfg = yaml.safe_load(CONFIG.read_text())
    parent = read_results(PARENT)
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(plan=cfg, parent=file_sha256(PARENT),
                              fingerprint=stamp), dataset_version='P6 fixed readout profile stress',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or parent['provenance']['git_dirty'] or args.out.exists():
        parser.error('requires clean code, clean reference and new output')
    x, meta = render(cfg, parent)
    result = evaluate(x, parent['results']['fitted'], cfg)
    if stamp != provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out, results=dict(**meta, **result, features=x.tolist()), provenance=prov)
    saved = read_results(args.out)['results']
    for k, views in saved['methods'].items():
        print(k, [(name, row['accuracy'], row['recall']) for name, row in views.items()])
    print(saved['screens'], saved['unconverged'])
