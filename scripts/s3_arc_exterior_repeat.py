"""D-407. Fresh exterior-only fits crossed on the same clean held light."""
import argparse
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_covariance, s3_arc_shared_repeat_report as P

Q, S, T, D = P.Q, P.S, P.T, P.D
E, A = S.E, S.A
CONFIG = ROOT/'configs/p6_s3_arc_exterior_repeat_v1.yaml'
SETS = ('O', 'A', 'B')


def path(part):
    return ROOT/f'results/p6/s3_arc_exterior_repeat_v1_{part}.json'


def inputs(part):
    cfg, jobs, seed = P.L.inputs()
    rows = Q.V.R.X.S.pinned(P.L, P.PIN, seed)
    if D.B.D.archive(D.read_results(P.L.PATH), P.L.__file__, seed) != cfg:
        raise ValueError('wrong D-406 config')
    spec = yaml.safe_load(CONFIG.read_text())
    if (spec['entropy'] == seed or spec['repeats'] != list(SETS[1:])
            or spec['exposures_per_repeat'] != 2 or spec['generator'] != 'PCG64'
            or not 0 <= part < spec['shards']):
        raise ValueError('invalid draw plan')
    selected, sites = [], {}
    for job, row in zip(jobs, rows, strict=True):
        z, = row['records']
        key = row['galaxy'], z['site']
        if sites.setdefault(key, len(sites)) % spec['shards'] == part:
            selected.append((job, row, spec))
    plan = dict(cfg, repeat_parent=D.file_sha256(P.L.PATH), registry=D.file_sha256(CONFIG),
                noise=spec, part=part, crossed='positive prediction then whole filter')
    return plan, selected, seed


def observation(light, sky, identity, spec, repeat, index):
    key = tuple(map(int, (spec['namespace'], *identity, repeat, index)))
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(spec['entropy'], spawn_key=key)))
    draws = rng.standard_normal((2, *light.shape))
    image = light+np.sqrt(np.abs(light))*draws[0]+sky*draws[1]
    return image, dict(key=list(key), normals=A.digest(draws), image=A.digest(image))


def fresh(row, light, e, h, fields, spec):
    model = D.B.S.model
    fits, streams = {}, {}
    for repeat, name in enumerate(spec['repeats']):
        fits[name], streams[name] = [], []
        for i in range(spec['exposures_per_repeat']):
            im, record = observation(light, model.f.sky, row['id'], spec, repeat, i)
            crop = D.B.A.crop(im, model.f.n)
            counts = E.visible(crop, e)
            blank = np.where(e.reshape(crop.shape), crop, np.nan)
            np.testing.assert_array_equal(E.visible(blank, e), counts)
            fit = E.reconstruct(model, counts, e, h, fields)
            record.update(exterior=A.digest(counts), fit=fit['digest'], refit=fit['fit'])
            fits[name].append(fit)
            streams[name].append(record)
    return fits, streams


def products(fits, held, e, h, name):
    """Average exposure-paired projections, never the filters before prediction."""
    out = {}
    for filt, pair in fits.items():
        for i, fit in enumerate(pair):
            op, cov = fit['models'][name]
            t = fit['bank'][h]-op @ fit['bank'][e]
            for pred, other in fits.items():
                mu = other[i]['mu']
                v = np.column_stack((held[:, 1]-mu, held[:, 2], np.zeros_like(mu)))
                terms = T.solve(t, cov, held[:, 1]+held[:, 2]-mu, v)
                for k in (0, 1):
                    q, en = E.project(t, cov, v[:, k])
                    S.close(q, terms['q'][k])
                    S.close(en, terms['energy'])
                out.setdefault(pred+filt, []).append(terms)
    for code, pair in out.items():
        vals = T.components(pair)
        np.testing.assert_array_equal(vals, T.components(pair[::-1]))
        np.testing.assert_array_equal(vals[1], T.components(out['O'+code[1]])[1])
    return out


def measure(job):
    ((item, _), transfer), ref, spec = job
    parent, z, _, _, old, mean, h, e, fields = S.prepare(item, include_fields=True)
    for record in (transfer, ref):
        p, = record['records']
        if (any(record[k] != parent[k] for k in ('galaxy', 'scene', 'digests')) or
                any(z[k] != p[k] for k in ('site','identity','mean')) or
                A.digest(mean[:, 1]) != p['smooth']):
            raise ValueError('reference mismatch')
    pair = item[0][0][0]
    row = pair[0][0][0][0][0][1]
    if row != pair[1][0][0][0][0][1] or row['galaxy'] != parent['galaxy']:
        raise ValueError('different simulator identity')
    base, small, _ = D.B.D.R.exposures(row)
    light = (base, small)[parent['scene']]
    S.close(D.B.A.crop(light, D.B.S.model.f.n).ravel(), mean[:, 1]+mean[:, 2])
    if bool(np.any(mean[:, 2])) != bool(parent['scene']):
        raise ValueError('broken control')
    fresh_fits, streams = fresh(row, light, e, h, fields, spec)
    fits = dict(O=old, **fresh_fits)
    cells = {}
    for k, name in T.BASES.items():
        cells[k+k] = products(fits, mean[h], e, h, name)
        oo = T.components(cells[k+k]['OO'])
        prev = T.components(transfer['records'][0]['cells'][k+k])
        S.close(oo[:2], prev[:2])
        Q.check_order(oo.sum(axis=0), np.asarray(ref['records'][0]['laws'][k+k]['center']))
    result = dict(site=z['site'], identity=z['identity'], mean=z['mean'], smooth=A.digest(mean[:, 1]),
                  light=A.digest(light), shape=list(light.shape), image_id=row['id'],
                  streams=streams, cells=cells)
    return dict(galaxy=ref['galaxy'], scene=ref['scene'], digests=ref['digests'], records=[result])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('part', type=int)
    part = parser.parse_args().part
    D.run(*inputs(part), path(part), __file__, measure, A.H.E.R.setup)
