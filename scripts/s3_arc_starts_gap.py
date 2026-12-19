"""D-305. Matched near-minus-distant score terms on D-304 injections."""
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_starts_pairs as P
from lenser import provenance
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

M, T, S = P.M, P.T, P.S
PATH = ROOT/'results/p6/s3_arc_starts_gap_v1.json'


def inputs():
    plan, jobs = P.inputs()
    doc = read_results(P.PATH)
    seed = plan['parent']['meta']['base']['config']['seed']
    if not doc['results']['complete'] or T.D.archive(doc, P.__file__, seed) != plan:
        raise ValueError('invalid D-304 archive')
    work = []
    for (row, ref), rec in zip(jobs, doc['results']['rows'], strict=True):
        if rec['galaxy'] != row['galaxy'] or rec['images'] != ref['images']:
            raise ValueError('wrong scene')
        injection = rec['exposures'][1]
        P.verify(injection, ref['fits'][1])
        if P.B.choose({k:injection['fits'][k] for k in plan['starts']}) != injection['selected']:
            raise ValueError('incorrect choice')
        work.append((row, injection))
    return dict(parent=plan, record=file_sha256(P.PATH)), work


def pick(scores, near):
    y = np.asarray(scores)
    if (y.shape != near.shape or y.ndim != 1 or near.dtype != bool or
            not np.isfinite(y).all() or not near.any() or near.all()):
        raise ValueError('invalid map')
    return [int(np.argmax(np.where(mask, y, -np.inf))) for mask in (near, ~near)]


def pairs(meta, row, rec):
    dist = np.linalg.norm(np.array(meta['grid'])-row['position'], axis=1)
    near = np.tile(dist <= meta['base']['config']['localization'], 2)
    return [pick(rec['maps'][key], near) for key in ('original', rec['selected'])]


def measure(meta, row, rec):
    sites = pairs(meta, row, rec)
    indices = np.ravel(sites)
    bank = [M.bank[j] for j in indices]
    base, mu, image = T.D.R.exposures(row)
    base, mu, image = [T.A.crop(a, S.model.f.n) for a in (base, mu, image)]
    peak = image.max()
    obs = image.ravel()/peak
    w = peak/np.sqrt(S.model.f.sky**2+np.maximum(gaussian_filter(image, 1.), 0.)).ravel()
    terms = {}
    for name, data in rec['maps'].items():
        state = rec['fits'][name]
        x = np.r_[state['params'], 0.]
        fixed, h, weight, mean = M.W.fixed_columns(
            S.model, bank, obs, w, x, peak, state['initial']['vector_sha256'])
        T.D.check(fixed['light'], state['padded'])
        values = np.asarray(data)[indices]
        np.testing.assert_allclose(fixed['scores'], values, atol=1.e-7)
        pieces = M.W.split(h, weight, base.ravel(), mu.ravel(), image.ravel(), mean)
        np.testing.assert_allclose(pieces.sum(0), values, atol=1.e-7)
        terms[name] = pieces.reshape(4, 2, 2).tolist()
    return dict(galaxy=row['galaxy'], sites=sites, terms=terms)


def report(plan, work):
    doc = read_results(PATH)
    meta = plan['parent']['parent']['meta']
    if T.D.archive(doc, __file__, meta['base']['config']['seed']) != plan:
        raise ValueError('wrong gap experiment')
    print('# Which terms decide the location after a restart?\n')
    print('D-305 · [Paired search](P6_arc_starts_pairs.md) · [Term archive](../../results/p6/s3_arc_starts_gap_v1.json). '
          'Each row compares a nearby and a distant template. Positive terms favour nearby. '
          'The grid indices select both position and mass. Each candidate pair stays fixed across the two fits.\n')
    print('COSMOS | Near index | Distant index | Fit | Smooth error | Injection | Noise | Cost | Gap')
    print('---|---:|---:|---|---:|---:|---:|---:|---:')
    for (row, rec), data in zip(work, doc['results']['rows'], strict=True):
        sites = pairs(meta, row, rec)
        if row['galaxy'] != data['galaxy'] or sites != data['sites']:
            raise ValueError('wrong candidates')
        for k, (i, j) in enumerate(sites):
            if k and sites[0] == sites[1]:
                continue
            for label, name in [('original', 'original'), ('restart', rec['selected'])]:
                vals = np.array(data['terms'][name])[:, k, :]
                np.testing.assert_allclose(vals.sum(0), np.array(rec['maps'][name])[[i, j]], atol=1.e-7)
                gap = vals[:, 0]-vals[:, 1]
                print(f"{row['galaxy']} | {i} | {j} | {label} | "+' | '.join(f'{v:+.5f}' for v in [*gap, gap.sum()]))
    print('\nShow the original pair first and the restart pair if different. Smooth error includes the '
          'effect of fitting the galaxy to the injection. Noise is only the direct term. '
          'These terms condition on the noisy fit and winner selection. No terms were removed for detection.')


def main():
    plan, work = inputs()
    if sys.argv[1:] == ['--report']:
        return report(plan, work)
    if sys.argv[1:] or PATH.exists():
        raise ValueError('expected new output and no arguments')
    parent = plan['parent']['parent']
    stamp = provenance.code_fingerprint(ROOT)
    p = provenance.collect(seed=parent['meta']['base']['config']['seed'],
        config=dict(plan, fingerprint=stamp), entry_point=__file__,
        dataset_version='D-304 selected candidate contrasts', repo_root=ROOT,
        packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
    if p['git_dirty']:
        raise ValueError('dirty code')
    M.setup(parent)
    rows = [measure(parent['meta'], row, rec) for row, rec in work]
    if stamp != provenance.code_fingerprint(ROOT) or inputs()[0] != plan:
        raise ValueError('changed inputs')
    write_results(PATH, results=dict(rows=rows), provenance=p)


if __name__ == '__main__':
    main()
