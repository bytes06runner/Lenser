"""Read the D-411 cost pilot. Extrapolate before evaluating the roster."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_positive_pilot as U

PIN = '752e934b2066df81944ce7453361ccca07ab505c'


def main():
    d = U.D.read_results(U.PATH)
    if (not d['results']['complete'] or U.D.file_sha256(U.PATH) !=
            U.D.B.D.committed_sha(PIN, str(U.PATH.relative_to(ROOT)))):
        raise ValueError('invalid pilot')
    _, seed, _ = U.P.V.R.X.S.R.J.load()
    cfg = U.D.B.D.archive(d, U.__file__, seed)
    records = U.P.records()
    v = d['results']['rows'][0]['records'][0]
    spec = cfg['noise']
    fits = len(spec['repeats'])*spec['exposures_per_repeat']
    n = len(records)*len(U.P.Q.SCENES)
    steps = len(cfg['steps411'])
    worst = max(z['seconds'] for z in v['columns'])
    # Budget an additional physical direction even though it only runs on controls.
    per_fit = v['initial'] + worst*steps*(v['trials']+1)
    print('# D-411 · Cost pilot\n')
    print('[Archive](../../results/p6/s3_arc_positive_pilot_v1.json) · [Study plan](../research/P6_arc_positive_response.md)\n')
    print(f"First scene, site {v['site']}. Augmented design {v['design'][0]} × {v['design'][1]}. "
          f"Estimated normal-matrix condition in the one-norm {v['condition']:.5g}. "
          f"Active coefficients {v['active']}. Original gap {v['original_gap']:.5g}, polished gap {v['gap']:.5g}.\n")
    print(f"Measured {v['total']:.2f} s in the worker. Peak {v['memory_bytes']/2**30:.2f} GiB. "
          f"Slowest perturbation {worst:.4f} s. Pilot checked {len(v['columns'])} perturbations. "
          "Dense QR was skipped on the large design. Use it on small fixtures.\n")
    print(f"Budget {n} scenes × {fits} fits, {v['trials']} grid directions plus the physical diagnostic, "
          f"{steps} steps. With four workers and four equal batches, allow approximately "
          f"{per_fit*fits*n/16:.0f} s per batch plus parent loading. "
          "This projection includes repeated preparation and excludes factor reuse. "
          "It cannot predict extra iterations when more coefficients reach zero. GPU hours 0.")


if __name__=='__main__':
    main()
