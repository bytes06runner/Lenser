"""D-273. Replay the first D-269 scene and test withheld-image prediction."""
import argparse
import hashlib
import subprocess
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_known as K, s3_arc_retention as R
from lenser import arc_donor as donor, provenance
from lenser.arc_prediction import parity, precision
from lenser.source_grid import hats
from lenser.hashing import file_sha256
from lenser.results_io import read_results, write_results

S = R.S
PATH = ROOT/'results/p6/s3_arc_donor_v1.json'
PANEL = ROOT/'logs/private/tmp/pdfs/pair.png'


def check(actual, expected):
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():
            raise ValueError('field mismatch')
        for k, item in expected.items():
            check(actual[k], item)
    elif isinstance(expected, list):
        for a, b in zip(actual, expected, strict=True):
            check(a, b)
    elif isinstance(expected, float):
        np.testing.assert_allclose(actual, expected, rtol=1e-7, atol=1e-8)
    elif actual != expected:
        raise ValueError('record mismatch')


def committed_sha(commit, path):
    if not provenance.COMMIT_RE.fullmatch(commit):
        raise ValueError('invalid producer commit')
    blob = subprocess.check_output(['git','show',f'{commit}:{path}'], cwd=ROOT)
    return hashlib.sha256(blob).hexdigest()


def archive(doc, script, seed):
    """Recreate clean ls-files -s records from the producing commit, even after code changes."""
    p = doc['provenance']
    commit = p['git_commit']
    path = 'scripts/'+Path(script).name
    digest = committed_sha(commit, path)
    if (p['git_dirty'] or p['seed'] != seed or
            p['entry_point'] != dict(clean=True, tracked=True, path=path, sha256=digest)):
        raise ValueError('unexpected producer')
    tree = subprocess.check_output(['git','ls-tree','-r',commit,'--',*provenance.CODE_DIRS], cwd=ROOT)
    lines = []
    for line in tree.splitlines():
        spec, name = line.split(b'\t', 1)
        mode, _, oid = spec.split()
        lines.append(mode+b' '+oid+b' 0\t'+name)
    fingerprint = hashlib.sha256(b'\n'.join(lines)).hexdigest()
    if p['config']['fingerprint'] != fingerprint:
        raise ValueError('producer tree differs')
    return {k:v for k,v in p['config'].items() if k!='fingerprint'}


def inputs():
    meta, grid, count, rows = R.plan()
    r = rows[0]
    # First evaluation batch in the archived order, after calibration.
    batch = next(i for i, (cal, _) in enumerate(R.D.cohorts(meta['base'])[2]) if not cal)
    files = [R.D.parent.path(1), R.D.path(batch), R.PATH]
    docs = [read_results(f) for f in files]
    seed = meta['base']['config']['seed']
    archive(docs[0], R.D.parent.__file__, seed)
    archive(docs[1], R.D.__file__, seed)
    if archive(docs[-1], R.__file__, seed) != meta:
        raise ValueError('changed D-269 inputs')
    scale = docs[1]['results']['rows'][0]
    costs = docs[-1]['results']['rows'][0]
    if (docs[0]['results']['rows'][0] != r or scale['images'] != r['images'] or
            scale['galaxy'] != r['galaxy'] or costs['galaxy'] != r['galaxy'] or
            costs['image'] != r['images'][1]):
        raise ValueError('mismatched scene')
    sources = {str(f.relative_to(ROOT)): dict(sha256=file_sha256(f),
               commit=d['provenance']['git_commit']) for f,d in zip(files,docs)}
    config = dict(sources=sources, choice=file_sha256(R.D.parent.CONFIG),
                  scale=file_sha256(R.D.CONFIG), selection='first evaluation record')
    return config, meta['base'], grid, count, r, np.array(scale['maps']['guarded']), costs


def geometry(parts):
    """No observation, halo or fitted reconstruction supplied to the mask builder."""
    f = K.O.padded
    names = ['SIE', 'SHEAR', 'MULTIPOLE_ELL', 'MULTIPOLE_ELL']
    lens = parts.lens_kw[:2]+S.A.simulator.angular(parts, 'MULTIPOLE_ELL')
    dx, dy = S.sim._lens_model(names, None).alpha(f.x, f.y, lens)
    u, v = f.x-dx, f.y-dy
    h = K.blur@hats(u, v, S.model.n, S.model.step)
    masks = donor.split(K.blur, h, parity(u, v, f.n*f.sampling))
    return h, masks


def run(base, grid, count, row, maps, archived):
    cfg = base['config']
    K.setup(cfg, grid[:count])
    seed = np.random.SeedSequence(cfg['seed'], spawn_key=tuple(row['id']))
    parts = S.sim.draw('no_sub', seed)
    h, (context, plus, minus) = geometry(parts)
    settings = S.sim.s
    sky = settings.background_rms*parts.exp_time
    prior = precision(S.model.n, S.model.cfg['smooth_width'])
    n = S.model.f.n
    def crop(a):
        k = (len(a)-n)//2
        return a[k:k+n, k:k+n].ravel()
    replay, views = R.D.parent.render_views(((row['id'][-1], row['galaxy']), False, base['fraction']))
    if replay != {k:v for k,v in row.items() if k != 'fits'}:
        raise ValueError('changed D-262 render')
    mu0, mu1, image = R.exposures(row)
    np.testing.assert_array_equal(views[1], image)
    check(R.measure((row, grid, count, maps[1], base['fraction'])), archived)
    delta = crop(mu1-mu0)
    trials = {}
    masks = dict(context=context, plus=plus, minus=minus)
    for name, target, partner in [('plus', plus, minus), ('minus', minus, plus)]:
        args = context, target, partner
        # Diagnostic energy is evaluated only at the injected exposure's weights.
        a = donor.compare(h, crop(views[0]), np.zeros_like(delta), args, sky, prior)
        b = donor.compare(h, crop(views[1]), delta, args, sky, prior)
        fixed = donor.compare(h, crop(views[1]), delta, args, sky, prior, smooth=crop(mu0))
        for key in ['context', 'with_donor']:
            del a[key]['energy']
        del a['energy_change']
        overlap = h[target]@(h[partner].sum(0).A1 > 0)
        trials[name] = dict(no_halo=a, small=b, smooth_noise=fixed, mean_shared=float(overlap.mean()),
                            min_shared=float(overlap.min()))
    record = dict(galaxy=row['galaxy'], spawn=row['id'], images=row['images'][:2],
        rotation=row['rotation'], position=row['position'], exposure=row['exp_time'],
        mass=cfg['masses'][0]*base['fraction'], noise_streams=[cfg['noise_stream']+i for i in range(2)],
        sky=sky, pixel=settings.pix_scale, psf=settings.psf_fwhm, sampling=settings.supersampling,
        crop=n, width=S.model.cfg['smooth_width'], step=S.model.step, nodes=S.model.n,
        original={k:archived[k] for k in ['power','lens','light','both']},
        blind_maxima=maps[:2].max(axis=(1,2)).tolist(),
        masks={k:np.flatnonzero(v).tolist() for k,v in masks.items()}, trials=trials)
    return record, np.stack([crop(a).reshape(n,n) for a in views[:2]])


def panel(images):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.colors import AsinhNorm
    PANEL.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(5.3, 2.2))
    fig.subplots_adjust(left=.02, right=.78, top=.86, bottom=.04, wspace=.06)
    norm = AsinhNorm(linear_width=np.std(images), vmin=images.min(), vmax=images.max())
    for ax, arr, title in zip(axes, images, ['No added halo', 'Small halo added']):
        im = ax.imshow(arr, norm=norm, cmap='inferno', origin='lower', interpolation='nearest')
        ax.set_axis_off()
        ax.set_title(title, fontsize=10, color='#18374b')
    cax = fig.add_axes([.81,.06,.026,.78])
    bar = fig.colorbar(im, cax=cax, ticks=np.linspace(images.min(), images.max(), 5), format='%.0f')
    bar.ax.tick_params(labelsize=8)
    bar.set_label('Counts / pixel', fontsize=9)
    fig.savefig(PANEL, dpi=210)
    plt.close(fig)


def report(d):
    print('# Predicting one distorted image from another\n')
    print('D-273 · [Saved diagnostic](../../results/p6/s3_arc_donor_v1.json) · '
          'Generated by `scripts/s3_arc_donor.py --report`.\n')
    print(f"First D-269 development scene, COSMOS {d['galaxy']}. Known smooth lens. "
          f"Shared context {len(d['masks']['context'])} pixels. No search or threshold.\n")
    print('Target | Pixels | Mean shared weight | Scene | Loss before → after | Whitened MSE before → after | Conditional energy before → after')
    print('---|---:|---:|---|---:|---:|---:')
    for name, trial in sorted(d['trials'].items()):
        for scene in ['no_halo','small','smooth_noise']:
            t = trial[scene]
            def pair(key):
                return ' → '.join(f'{t[arm][key]:.5f}' for arm in ['context','with_donor'])
            q = pair('energy') if scene!='no_halo' else 'N/A'
            print(f"{name} | {len(d['masks'][name])} | {trial['mean_shared']:.3f} | {scene} | "
                  f"{pair('loss')} | {pair('mse')} | {q}")
    print('\nBefore uses common context alone. After adds the opposite-parity region. '
          'Loss is conditional Gaussian negative log density per pixel, omitting the shared constant. '
          'Lower is better. Whitened mean square should be near unity under the working model. '
          'Energy uses the supplied noiseless injection and propagated source covariance. '
          'The smooth_noise rows repeat the injected case with shot variances from the true smooth image. '
          'It is a different diagnostic from D-269. The directions share data.')


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ('write','verify','report'):
        mode.add_argument('--'+name, action='store_true')
    args = parser.parse_args()
    config, *job = inputs()
    stamp = provenance.code_fingerprint(ROOT)
    if not args.write:
        old = read_results(PATH)
        if archive(old, __file__, job[0]['config']['seed']) != config:
            raise ValueError('unexpected archive')
        if args.report:
            return report(old['results'])
    else:
        p = provenance.collect(seed=job[0]['config']['seed'], config=dict(config, fingerprint=stamp),
            entry_point=__file__, dataset_version='First spent D-269 scene', repo_root=ROOT,
            packages=provenance.DEFAULT_PACKAGES+('numba','scipy','astropy'))
        if p['git_dirty'] or PATH.exists():
            raise ValueError('clean code and new result required')
    result, images = run(*job)
    if stamp != provenance.code_fingerprint(ROOT) or inputs()[0] != config:
        raise ValueError('inputs changed during run')
    if args.write:
        write_results(PATH, results=result, provenance=p)
    else:
        check(result, old['results'])
        panel(images)
    report(result)


if __name__ == '__main__':
    main()
