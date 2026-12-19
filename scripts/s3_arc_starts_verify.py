"""Replay the initializer diagnostics omitted from the D-303 archive."""
import hashlib
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_starts as B


def main():
    plan, jobs = B.T.inputs()
    B.L.setup(plan['parent']['meta']['base']['config'])
    model = B.S.model
    for row, ref, _ in jobs:
        cfg = plan['parent']['meta']['base']['config']
        seed = np.random.SeedSequence(cfg['seed'], spawn_key=tuple(row['id']))
        parts = B.S.sim.draw('no_sub', seed)
        names = ['SIE', 'SHEAR', 'MULTIPOLE_ELL', 'MULTIPOLE_ELL']
        pars = parts.lens_kw[:2]+B.S.A.simulator.angular(parts, 'MULTIPOLE_ELL')
        base = B.S.sim.render(names, pars, parts.src_list, parts.src_kw, parts.exp_time)
        data = B.S.observe(base, model.f.sky, seed, cfg['noise_stream'])
        if [hashlib.sha256(data.tobytes()).hexdigest()] != ref['images']:
            raise ValueError('wrong control')
        image = B.T.A.crop(data, model.f.n)
        state = model.joint.measure(image)
        checks = state['start_status']+state['source_fit']['status']+state['detector_fit']['status']
        if min(checks) <= 0:
            raise ValueError((row['galaxy'], checks))
        _, _, _, first, end = model.fit_null(image, state['source_fit']['params'])
        if (first['status'] or end['status'] or first['vector_sha256'] != ref['fits'][0]['digest']
                or end['vector_sha256'] != ref['fits'][0]['continued']):
            raise ValueError('wrong original lens')
        print(row['galaxy'], 'matched both digests, initializer statuses', checks, flush=True)


if __name__ == '__main__':
    main()
