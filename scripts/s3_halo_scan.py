"""D-191. Calibrate the maximum blind response on negatives before measuring single-halo recovery."""
import argparse
import hashlib
from dataclasses import asdict
from pathlib import Path
import sys

import numpy as np
import yaml
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_profile as P
from lenser import provenance
from lenser.halo_scan import HaloScan, halo
from lenser.hashing import assert_disjoint, file_sha256
from lenser.results_io import read_results, write_results

CONFIG = ROOT/'configs/p6_s3_halo_scan_v1.yaml'
PROFILE = ROOT/'results/p6/s3_profile_v1.json'
G, H = P.G, P.H
VIEWS = ('smooth', 'knots')


def scenes(sim, cosmo, plan, side, i, *, gamma=None):
    s = sim.s
    seed = H.dl.image_seed(plan['seed'], side, 0, i)
    t = sim.draw('no_sub', seed)
    family = ['MULTIPOLE', 'MULTIPOLE_ELL'][side]
    names = t.lens_list[:2]+[family]*2
    kw = t.lens_kw[:2]+H.angular(t, family)
    fixed_macro = H.digest(kw[:2])
    if gamma is not None:
        names[0] = 'EPL'
        kw[0] = dict(kw[0], gamma=gamma)
    def draw(add):
        return sim.render(names+(['TNFW'] if add else []), kw+([add] if add else []),
                          t.src_list, t.src_kw, t.exp_time)
    base = draw(None)
    noise = np.random.default_rng(np.random.SeedSequence(seed.entropy,
                      spawn_key=seed.spawn_key+(101,))).standard_normal((2, *base.shape))
    def observed(mu):
        return mu+np.sqrt(np.abs(mu))*noise[0]+s.background_rms*t.exp_time*noise[1]
    obs = [observed(base)]
    params = []
    if side:
        rng = np.random.default_rng(np.random.SeedSequence(seed.entropy, spawn_key=seed.spawn_key+(100,)))
        phi = rng.uniform(0., 2*np.pi)
        offset = rng.uniform(*plan['offset'])
        concentration = rng.uniform(*plan['concentration'])
        truncation = rng.uniform(*plan['truncation'])
        # Same angle and distance from each view's own brightest pixel. These
        # truth values determine injection and scoring only.
        iy, ix = np.unravel_index(base.argmax(), base.shape)
        x, y = (np.array([ix, iy])-(s.num_pix-1)/2)*s.pix_scale
        for mass in plan['masses']:
            hp = dict(**halo(cosmo, mass, concentration, truncation),
                      center_x=x+offset*np.cos(phi), center_y=y+offset*np.sin(phi))
            obs.append(observed(draw(hp)))
            params.append(dict(profile='TNFW', parent_M200c_msun=mass, concentration=concentration,
                               truncation_over_Rs=truncation, z_l=s.z_lens, z_s=s.z_source,
                               offset=offset, angular=hp))
    return obs, dict(id=list(seed.spawn_key), source=H.digest(t.src_kw), macro=fixed_macro,
                     family=family, parameters=params, modes=kw[2:], exp_time=t.exp_time,
                     images=[hashlib.sha256(im.tobytes()).hexdigest() for im in obs])


def lock(rows, cfg):
    cuts = {}
    for name in ('standard', 'knots'):
        scores = np.asarray([group[0][name]['score'] for view in rows for group in view])
        if not np.isfinite(scores).all() or len(scores) != 2*cfg['groups']:
            raise ValueError('bad calibration')
        cut = np.sort(scores)[len(scores)-1-int(np.floor(cfg['false_alarm']*len(scores)))]
        cuts[name] = dict(cut=cut, calibration_rate=(scores > cut).mean())
    return cuts


def evaluate(rows, truth, cuts, cfg, grid):
    def wilson(events):
        return list(binomtest(int(events.sum()), len(events)).proportion_ci(method='wilson'))

    n = cfg['groups']
    draws = np.random.default_rng(cfg['seed']+1).integers(n, size=(cfg['bootstrap'], n))
    def interval(v):
        return dict(mean=np.mean(v), ci=np.quantile(v[draws].mean(1), [.025, .975]).tolist())
    report = {}
    for view, groups, records in zip(VIEWS, rows, truth, strict=True):
        row, flags = {}, {}
        for name, cut in cuts.items():
            scores = np.asarray([[v[name]['score'] for v in group] for group in groups])
            if scores.shape != (n, 1+len(cfg['masses'])) or not np.isfinite(scores).all():
                raise ValueError('incomplete evaluation')
            hit = scores > cut['cut']
            flags[name] = hit.astype(float)
            r = dict(false_flags=int(hit[:, 0].sum()), false_rate=hit[:, 0].mean(), false_ci=wilson(hit[:, 0]), masses={})
            for j, mass in enumerate(cfg['masses'], 1):
                errors, distances = [], []
                for group, info in zip(groups, records, strict=True):
                    hp = info['parameters'][j-1]['angular']
                    distances.append(np.linalg.norm(grid-[hp['center_x'], hp['center_y']], axis=1).min())
                    errors.append(np.linalg.norm(np.asarray(group[j][name]['position']) -
                                                 [hp['center_x'], hp['center_y']]))
                correct = np.array(errors) <= cfg['localization']
                gain = flags[name][:, j]-flags[name][:, 0]
                r['masses'][str(mass)] = dict(recovery=hit[:, j].mean(),
                    accessible=(np.array(distances) <= cfg['localization']).mean(),
                    localized_ci=wilson(hit[:, j] & correct), recovery_ci=wilson(hit[:, j]),
                    localized_recovery=(hit[:, j] & correct).mean(), net_flags=interval(gain),
                    gained=int((gain > 0).sum()), lost=int((gain < 0).sum()),
                    paired_win=(scores[:, j] > scores[:, 0]).mean())
            row[name] = r
        delta = flags['knots'] - flags['standard']
        row['change_in_net_flags'] = [interval(v) for v in (delta[:, 1:] - delta[:, :1]).T]
        report[view] = row
    return report


def run(cfg, parent):
    data = parent['provenance']['config']
    settings, cosmo, probe = P.B.instrument(data['plan'], data['inherited'])
    scan = HaloScan(probe.fit, cosmo, cfg)
    prior = P.prior_groups(parent)+read_results(PROFILE)['results']['hashes']
    scores, truth = [], []
    for side in range(2):
        batch, manifest = [], []
        for view, s in zip(VIEWS, settings):
            sim = H.dl.DeepLenseLikeSimulator(s)
            measurements, rows = [], []
            for i in range(cfg['groups']):
                obs, row = scenes(sim, cosmo, cfg, side, i)
                measurements.append([scan.measure(im) for im in obs])
                rows.append(row)
            print('measured', side, view, flush=True)
            batch.append(measurements)
            manifest.append(rows)
        P.D.check(manifest, prior)
        if side == 0:
            cuts = lock(batch, cfg)
        prior.extend(manifest)
        scores.append(batch)
        truth.append(manifest)
    result = evaluate(scores[1], truth[1], cuts, cfg, scan.grid)
    return dict(settings=[asdict(s) for s in settings], calibrated=cuts, truth=truth, scores=scores,
                grid=scan.grid.tolist(), split_hashes=[H.digest(v) for v in truth], evaluation=result,
                unconverged=sum(r['capped'] for batch in scores for view in batch for group in view for r in group))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    cfg = yaml.safe_load(CONFIG.read_text())
    parent = read_results(P.PARENT)
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(plan=cfg, parent=file_sha256(P.PARENT),
                              fingerprint=stamp), dataset_version='P6 binary TNFW development',
                              entry_point=__file__, repo_root=ROOT)
    if prov['git_dirty'] or parent['provenance']['git_dirty'] or args.out.exists():
        parser.error('requires clean reference, code and new output')
    result = run(cfg, parent)
    if stamp != provenance.code_fingerprint(ROOT):
        raise RuntimeError('code changed')
    write_results(args.out, results=result, provenance=prov)
    saved = read_results(args.out)['results']
    print(saved['calibrated'], saved['unconverged'])
    for name, row in saved['evaluation'].items():
        for k in ('standard', 'knots'):
            print(name, k, row[k]['false_rate'], [(m, r['recovery'], r['localized_recovery'],
                  r['net_flags']) for m,r in row[k]['masses'].items()])
