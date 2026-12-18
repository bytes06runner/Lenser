"""D-241. Conditional arc prediction with and without shared source uncertainty."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_patch_report as B
from lenser import arc_prediction as A, provenance
from lenser.hashing import file_sha256
from lenser.results_io import write_results

P = B.P
PATH = ROOT/'results/p6/s3_arc_prediction_v1.json'


def plan():
    return dict(**P.plan(True), patch=file_sha256(P.REVISED))


def check(task):
    import torch
    from lenser.halo_scan import TNFW
    row, parent = task
    model = P.S.model
    f = model.f
    core, keep = P.P.masks(f, parent['position'], P.spec['widths_fwhm'])
    data = []
    P.V.verify_scene(row, data)
    pos = parent['position']
    field = np.array(TNFW().derivatives(f.x, f.y, center_x=pos[0], center_y=pos[1], **P.profile))
    result = []
    for index, fit in zip((0, P.S.CASES.index(P.spec['placement'])), parent['arms']['outside'], strict=True):
        image = data[index][1]
        x, peak, record = P.P.fit(model, image, keep, scale_mask=keep, normalize_mask=True)
        if record['final']['vector_sha256'] != fit['final']['vector_sha256'] or peak != fit['peak']:
            raise ValueError('changed exterior')
        z = P.P.lights(model, x, peak, field)
        size = f.n*f.sampling
        rays = torch.as_tensor(z.reshape(-1,size,size), dtype=P.blur.dtype, device=P.blur.device)
        gpu = ((P.blur@rays)@P.blur.T).flatten(1).cpu().numpy()
        predicted = (model.blur@z.T).T
        np.testing.assert_allclose(gpu, predicted, rtol=1.e-5, atol=1.e-4)
        np.testing.assert_allclose(predicted[:,core.ravel()], fit['predicted'])
        i,j = (np.asarray(image.shape)-f.n)//2
        out = A.predict(model, x, peak, core, keep, image[i:i+f.n,j:j+f.n], predicted)
        np.testing.assert_allclose(out['arms']['noise']['score'], fit['score'], atol=1.e-8)
        result.append(out)
    return dict(galaxy=parent['galaxy'], records=result)


def tasks():
    cfg, rows = B.replay(True)
    run = P.F.replay()[1]
    return list(zip(run['rows'][cfg['cal_groups']:], rows, strict=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    meta = plan()
    stamp = provenance.code_fingerprint(ROOT)
    prov = provenance.collect(seed=meta['config']['seed'], config=dict(meta, fingerprint=stamp),
        dataset_version='P6 conditional arc prediction on D-240 pairs', entry_point=__file__, repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('scipy','astropy','numba','scikit-learn'))
    if prov['git_dirty'] or args.out.exists():
        parser.error('requires clean code and fresh output')
    rows = []
    jobs = tasks()
    with ProcessPoolExecutor(3, initializer=P.setup, initargs=(meta,)) as pool:
        for result in pool.map(check, jobs):
            rows.append(result)
            if len(rows)%8 == 0:
                print('checked', len(rows), '/', len(jobs), flush=True)
    if stamp != provenance.code_fingerprint(ROOT) or plan() != meta:
        raise RuntimeError('changed inputs')
    write_results(args.out, results=dict(rows=rows), provenance=prov)


if __name__ == '__main__':
    main()
