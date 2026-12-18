"""D-238. Withhold target pixels from a nonlinear lens and source reconstruction."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_refined_report as F, s3_sensitivity_pixels as V
from lenser import patch_prediction as P, provenance
from lenser.hashing import file_sha256
from lenser.results_io import write_results

S = V.S
CONFIG = ROOT/'configs/p6_s3_patch_v1.yaml'
OUT = ROOT/'results/p6/s3_patch_v1.json'


REVISED = ROOT/'results/p6/s3_patch_v2.json'


def plan(revised=False):
    path = CONFIG.with_name('p6_s3_patch_v2.yaml') if revised else CONFIG
    return dict(config=F.R.plan()['config'], settings=yaml.safe_load(path.read_text()),
                parents=[file_sha256(p) for p in (path, F.PATH)])


def setup(meta):
    import torch
    from scipy.ndimage import gaussian_filter1d
    from lenser.halo_scan import halo
    global spec, profile, blur
    cfg, spec = meta['config'], meta['settings']
    S.setup(cfg)
    f = S.model.f
    scan = cfg['scan']
    profile = halo(S.S.cosmo, scan['mass'], scan['concentration'], scan['truncation'])
    kernel = gaussian_filter1d(np.eye(f.n), f.sigma, axis=0, mode='constant', truncate=3.)
    blur = torch.as_tensor(np.repeat(kernel/f.sampling, f.sampling, axis=1),
                           device=spec['device'], dtype=torch.float32)


def check(row):
    import torch
    from lenser.halo_scan import TNFW
    data = []
    V.verify_scene(row, data)
    j = S.CASES.index(spec['placement'])
    if j == 0:
        raise ValueError('requires an injection')
    xy = row['positions'][j-1]
    model, f = S.model, S.model.f
    core, keep = P.masks(f, xy, spec['widths_fwhm'])
    field = np.asarray(TNFW().derivatives(f.x, f.y, center_x=xy[0], center_y=xy[1], **profile))
    size = f.n*f.sampling
    def crop(z):
        i, k = (np.asarray(z.shape)-f.n)//2
        return z[i:i+f.n, k:k+f.n][core]
    truth = crop(data[j][0])-crop(data[0][0])
    arms = {}
    for arm, mask in [('all', np.ones_like(keep)), ('outside', keep)]:
        fits = []
        for k in (0, j):
            image = data[k][1]
            x, peak, record = P.fit(model, image, mask, normalize_mask=spec.get('normalize_mask', False),
                                    scale_mask=keep if spec.get('matched_scale') else None)
            record['peak'] = float(peak)
            z = P.lights(model, x, peak, field)
            rays = torch.as_tensor(z.reshape(-1, size, size), device=blur.device, dtype=blur.dtype)
            projected = ((blur @ rays) @ blur.T).cpu().numpy()[:, core].astype(float)
            ref = (model.blur @ z.T).T[:, core.ravel()]
            np.testing.assert_allclose(projected, ref, atol=1.e-4, rtol=1.e-5)
            # Archive double-precision scores to avoid cancellation for faint changes.
            score = P.score(crop(image), ref, f.sky)
            score.update(record, rel=float(np.linalg.norm(ref-projected)/max(1., np.linalg.norm(ref))),
                         observation=crop(image).tolist(), predicted=ref.tolist())
            fits.append(score)
        arms[arm] = fits
    return dict(galaxy=row['galaxy'], position=xy, pixels=int(core.sum()), keep=int(keep.sum()),
                true_change=truth.tolist(), sky=f.sky, arms=arms)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    meta = plan(True)
    cfg, run = F.replay()
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(meta, fingerprint=stamp),
        dataset_version='P6 masked aperture on D-235 scenes', entry_point=__file__, repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('scipy','astropy','numba','scikit-learn'))
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean code and fresh output')
    rows = []
    with ProcessPoolExecutor(3, initializer=setup, initargs=(meta,)) as pool:
        for result in pool.map(check, run['rows'][cfg['cal_groups']:]):
            rows.append(result)
            if len(rows)%8 == 0:
                print('verified', len(rows), '/', cfg['groups'], flush=True)
    if stamp != provenance.code_fingerprint(ROOT) or plan(True) != meta:
        raise RuntimeError('changed inputs')
    write_results(args.out, results=dict(rows=rows), provenance=prov)


if __name__ == '__main__':
    main()
