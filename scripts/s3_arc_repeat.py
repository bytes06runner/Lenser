"""D-243. Targeted validation after the new blind search has been archived."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_search_report as R
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import write_results

B = R.B
P = B.P
PATH = ROOT/'results/p6/s3_arc_repeat_v1.json'


def plan():
    return dict(**B.plan(), blind=file_sha256(B.PATH))


def check(row):
    import torch
    from lenser.halo_scan import TNFW
    model = P.S.model
    f = model.f
    data = []
    P.V.verify_scene(row, data)
    j = P.S.CASES.index(P.spec['placement'])
    pos = row['positions'][j-1]
    core, keep = P.P.masks(f, pos, P.spec['widths_fwhm'])
    field = np.array(TNFW().derivatives(f.x, f.y, center_x=pos[0], center_y=pos[1], **P.profile))
    fits, result = [], []
    for index in (0, j):
        image = data[index][1]
        x, peak, record = P.P.fit(model, image, keep, scale_mask=keep, normalize_mask=True)
        z = P.P.lights(model, x, peak, field)
        size = f.n*f.sampling
        rays = torch.as_tensor(z.reshape(-1,size,size), dtype=P.blur.dtype, device=P.blur.device)
        gpu = ((P.blur@rays)@P.blur.T).flatten(1).cpu().numpy()
        predicted = (model.blur@z.T).T
        np.testing.assert_allclose(gpu, predicted, rtol=1.e-5, atol=1.e-4)
        i,k = (np.asarray(image.shape)-f.n)//2
        cropped = image[i:i+f.n,k:k+f.n]
        out = B.D.A.predict(model, x, peak, core, keep, cropped, predicted)
        patch = predicted[:,core.ravel()]
        reference = P.P.score(cropped[core],patch,f.sky)
        np.testing.assert_allclose(out['arms']['noise']['score'], reference['score'], atol=1.e-8)
        fits.append(dict(**record, **reference, peak=peak, observation=cropped[core].tolist(),
                         predicted=patch.tolist()))
        result.append(out)
    return dict(galaxy=row['galaxy'], position=pos, records=result, arms=dict(outside=fits))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    meta = plan()
    cfg, run, _ = R.replay()
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=cfg['seed'], config=dict(meta, fingerprint=stamp),
        dataset_version='P6 targeted repeat on blind search development pairs', entry_point=__file__, repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('scipy','astropy','numba','scikit-learn'))
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean code and fresh output')
    rows = []
    with ProcessPoolExecutor(3, initializer=P.setup, initargs=(meta,)) as pool:
        for z in pool.map(check, run['rows'][cfg['cal_groups']:]):
            rows.append(z)
            if len(rows)%8==0:
                print('checked',len(rows),'/',cfg['groups'],flush=True)
    if stamp != provenance.code_fingerprint(ROOT) or plan() != meta:
        raise RuntimeError('changed inputs')
    write_results(args.out, results=dict(rows=rows), provenance=prov)


if __name__ == '__main__':
    main()
