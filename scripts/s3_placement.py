"""D-196. Locked high-mass search, paired peak and random-area placements."""
import argparse
import hashlib
from pathlib import Path
import sys

import numpy as np
import yaml
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_scan_control as C
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

H = C.H
D = H.P.D
simulator = H.H
CONFIG = ROOT/'configs/p6_s3_placement_v1.yaml'
PARENT = ROOT/'results/p6/s3_scan_control_v1.json'


def brightest(image, scale):
    ij = np.array(np.unravel_index(image.argmax(), image.shape))
    return ((ij[::-1]-(image.shape[0]-1)/2)*scale).tolist()


def draw(sim, cosmo, cfg, i, gamma):
    seed = simulator.dl.image_seed(cfg['seed'], 1, 0, i)
    s = sim.s
    t = sim.draw('no_sub', seed)
    kw = t.lens_kw[:2]+simulator.angular(t, 'MULTIPOLE_ELL')
    names = ['SIE', 'SHEAR', 'MULTIPOLE_ELL', 'MULTIPOLE_ELL']
    if gamma is not None:
        names[0] = 'EPL'
        kw[0] = dict(kw[0], gamma=gamma)
    def render(hp):
        return sim.render(names+(['TNFW'] if hp else []), kw+([hp] if hp else []),
                          t.src_list, t.src_kw, t.exp_time)
    base = render(None)
    def rng(index):
        return np.random.default_rng(np.random.SeedSequence(seed.entropy, spawn_key=seed.spawn_key+(index,)))
    shot, sky = rng(101).standard_normal((2, *base.shape))
    def observe(mu):
        return mu+np.sqrt(abs(mu))*shot + s.background_rms*t.exp_time*sky
    stream = rng(100)
    phi = stream.uniform(0., 2*np.pi)
    offset = stream.uniform(*cfg['offset'])
    c = stream.uniform(*cfg['concentration'])
    tau = stream.uniform(*cfg['truncation'])
    uniform = rng(102)
    angle = uniform.uniform(0., 2*np.pi)
    r = np.sqrt(uniform.uniform(*np.square(cfg['annulus_arcsec'])))
    locations = [np.array(brightest(base, s.pix_scale)) + offset*np.array([np.cos(phi), np.sin(phi)]),
                 r*np.array([np.cos(angle), np.sin(angle)])]
    mass = max(cfg['masses'])
    hp = H.halo(cosmo, mass, c, tau)
    images = [observe(base)] + [observe(render(dict(hp, center_x=x, center_y=y))) for x,y in locations]
    source = t.src_kw
    identity = {}
    if 'source_galaxy' in t.params:
        stamp = source[0]['image']
        source = [dict(source[0], image=dict(shape=stamp.shape, dtype=str(stamp.dtype),
                       sha256=hashlib.sha256(stamp.tobytes()).hexdigest()))]
        identity = dict(galaxy=t.params['source_galaxy'], rotation=t.params['source_rotation'])
    return images, dict(id=list(seed.spawn_key), gamma=gamma, macro=simulator.digest(t.lens_kw[:2]),
             modes=kw[2:], source=simulator.digest(source), **identity, exp_time=t.exp_time,
             images=[hashlib.sha256(im.tobytes()).hexdigest() for im in images],
             positions=np.array(locations).tolist(), profile='TNFW', parent_M200c_msun=mass,
             angular=hp, z_l=s.z_lens, z_s=s.z_source, concentration=c, truncation_over_Rs=tau)


def evaluate(scores, truth, cuts, cfg, grid):
    n = cfg['groups']
    rng = np.random.default_rng(cfg['seed']+1)
    if n%2:
        raise ValueError('need balanced slope counts')
    draws = np.concatenate([2*rng.integers(n//2, size=(cfg['bootstrap'], n//2))+j for j in range(2)], axis=1)
    def ci(d):
        return dict(mean=d.mean(), ci=np.quantile(d[draws].mean(1), [.025,.975]).tolist())
    def rate(events):
        k = int(events.sum())
        return dict(hits=k, total=n, rate=k/n, ci=list(binomtest(k,n).proportion_ci(method='wilson')))
    output = {}
    for v, name in enumerate(C.VIEWS):
        rows = scores[v]
        centres = np.array([r['positions'] for r in truth[v]])
        close = cfg['localization']
        def dist(x):
            return np.linalg.norm(x-centres, axis=-1) <= close
        reachable = np.linalg.norm(centres[:,:,None,:]-grid, axis=-1).min(axis=-1) <= close
        light = dist(np.array([[s['peak'] for s in group[1:]] for group in rows]))
        out, all_found = {}, {}
        for arm in C.METHODS:
            hit = np.array([[s[arm]['score'] for s in group] for group in rows]) > cuts[arm]['cut']
            predicted = np.array([[s[arm]['position'] for s in group[1:]] for group in rows])
            if predicted.shape != (n, 2, 2) or not np.isfinite(predicted).all():
                raise ValueError('bad predictions')
            found = hit[:,1:] & dist(predicted)
            # Same positive flags, but guess the position from the negative twin.
            # This is a simulation-only control, unavailable to a survey detector.
            null = np.array([group[0][arm]['position'] for group in rows])
            native = hit[:,1:] & dist(null[:, None, :])
            all_found[arm] = found.astype(float)
            out[arm] = dict(false=rate(hit[:,0]))
            for j, place in enumerate(('peak', 'area')):
                shortcut = light[:, j] & hit[:,j+1]
                out[arm][place] = dict(recovery=rate(hit[:,j+1]), located=rate(found[:,j]),
                    accessible=rate(reachable[:,j]), brightest=rate(shortcut),
                    located_given_access=float(found[reachable[:,j],j].mean()) if reachable[:,j].any() else None,
                    negative_twin=rate(native[:,j]), gain_vs_twin=ci(found[:,j].astype(float)-native[:,j]),
                    gain_vs_brightest=ci(found[:,j].astype(float)-shortcut),
                    net_flags=ci(hit[:,j+1].astype(float)-hit[:,0]))
        joint = all_found['joint']
        out['area_minus_peak'] = ci(joint[:,1]-joint[:,0])
        out['joint_minus_control'] = {key:ci(joint[:,1]-val[:,1]) for key,val in all_found.items() if key!='joint'}
        output[name] = out
    return output


def run(cfg, parent):
    original = read_results(H.P.PARENT)
    old = original['provenance']['config']
    settings, cosmo, probe = H.P.B.instrument(old['plan'], old['inherited'])
    scan = H.HaloScan(probe.fit, cosmo, cfg)
    if scan.grid.tolist() != parent['results']['grid']:
        raise ValueError('grid mismatch')
    cuts = parent['results']['cuts']
    prior = H.P.prior_groups(original) + read_results(H.PROFILE)['results']['hashes']
    prior += read_results(C.STABILITY)['results']['hashes']
    for doc in (read_results(C.I.SCAN), parent):
        prior.extend(v for s in doc['results']['truth'] for v in s)
    scores, truth = [], []
    for v, name in enumerate(C.VIEWS):
        sim = simulator.dl.DeepLenseLikeSimulator(settings[v%2])
        rows, infos = [], []
        for i in range(cfg['groups']):
            gamma = cfg['slopes'][i%2] if v>=2 else None
            images, info = draw(sim, cosmo, cfg, i, gamma)
            rows.append([dict(scan.measure(im, extended=True), peak=brightest(im, sim.s.pix_scale)) for im in images])
            infos.append(info)
        scores.append(rows)
        truth.append(infos)
        print('scanned', name, flush=True)
    D.check(truth, prior)
    for rows in zip(*truth):
        if any(len({simulator.digest(row[k]) for row in rows}) != 1 for k in ('angular', 'concentration','truncation_over_Rs')):
            raise ValueError('unmatched halo')
        if any(row['positions'][1] != rows[0]['positions'][1] for row in rows):
            raise ValueError('area sample changed')
    return dict(scores=scores, truth=truth, split_hash=simulator.digest(truth),
                unconverged=sum(s['capped'] for view in scores for row in view for s in row),
                evaluation=evaluate(scores, truth, cuts, cfg, scan.grid))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    parent = read_results(PARENT)
    cfg = dict(parent['provenance']['config']['plan'], **yaml.safe_load(CONFIG.read_text()))
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(plan=cfg, fingerprint=stamp, parent=file_sha256(PARENT)),
              dataset_version='P6 locked high-mass placement development', entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or parent['provenance']['git_dirty'] or args.out.exists():
        parser.error('requires clean reference, code and new output')
    result = run(cfg, parent)
    if stamp != provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out, results=result, provenance=prov)
    saved = read_results(args.out)['results']
    print('unconverged', saved['unconverged'])
    for v, row in saved['evaluation'].items():
        print(v, row['joint']['false']['rate'], [(k,row['joint'][k]['located']['hits'],
               row['joint'][k]['brightest']['hits']) for k in ('peak','area')],
               row['joint']['area']['gain_vs_brightest'], row['area_minus_peak'])
