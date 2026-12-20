"""D-342. Cross-exposure agreement of center-relative terms from D-338."""
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_arc_fine_terms as T
from scripts.s3_arc_repeat_transfer import transfer

LABELS = ("Smooth mismatch", "Injection", "Direct noise", "Template cost", "Observed")


def agreement(delta):
    """Equal weight for the two views. Jointly zero maps have no defined agreement."""
    x = np.asarray(delta, dtype=float)
    if x.ndim != 2 or x.shape[0] != 2 or not x.shape[1] or not np.isfinite(x).all():
        raise ValueError("expected two finite offset maps")
    energy = (x * x).sum()
    rms = np.sqrt(energy / x.size)
    return rms, 2 * (x[0] @ x[1]) / energy if energy else None


def profiles(records, arm):
    grids = [item["grid"] for item in records]
    scores = np.array([item["arms"][arm]["scores"] for item in records])
    peaks, held, _, gains = transfer(grids, scores)
    parts = np.stack([T.interventions(item["diagnostics"][arm], s)[1]
                      for item, s in zip(records, scores, strict=True)])
    delta = parts - parts[:, :, :1]
    np.testing.assert_allclose(delta.sum(axis=1), gains, atol=1e-7, rtol=1e-7)
    return np.concatenate((delta, gains[:, None, :]), axis=1), peaks, held


def at_proposals(delta, peaks):
    # The first proposal came from A and must be evaluated on B.
    return np.stack([delta[1, :, peaks[0]], delta[0, :, peaks[1]]])


def collect(pairs, tol, arm):
    grouped = {}
    for (galaxy, stream, site), pair in pairs.items():
        grouped.setdefault((galaxy, site), {})[stream] = pair
    for key, streams in grouped.items():
        if set(streams) != {0, 1}:
            raise ValueError("missing or unexpected stream")
        control, injected = [[streams[s][scene][0] for s in (0, 1)] for scene in (0, 1)]
        for s in (0, 1):
            np.testing.assert_array_equal(control[s]["grid"], injected[s]["grid"])
        c, pc, hc = profiles(control, arm)
        np.testing.assert_allclose(at_proposals(c, pc)[:, -1], hc)
        yield "All controls", key, c, at_proposals(c, pc)
        d = streams[0][1][2]
        np.testing.assert_array_equal(d, streams[1][1][2])
        if d[0] <= tol:
            i, pi, hi = profiles(injected, arm)
            np.testing.assert_allclose(at_proposals(i, pi)[:, -1], hi)
            yield "Near injections", key, i, at_proposals(i, pi)
            yield "Paired controls", key, c, at_proposals(c, pi)


def describe(samples):
    for index, name in enumerate(LABELS):
        stats = [agreement(delta[:, index, 1:]) for delta, _ in samples]
        valid = [v for _, v in stats if v is not None]
        median = f"{np.median(valid):.5f}" if valid else "N/A"
        held = np.vstack([h for _, h in samples])
        positive = held[held[:, -1] > 0]
        count = len(positive)
        lost = "N/A"
        if count and name != "Observed":
            lost = f"{np.count_nonzero(positive[:, -1] - positive[:, index] <= 0)}/{count}"
        yield (f"{name} | {np.median([r for r, _ in stats]):.5f} | {median} | "
               f"{len(valid)}/{len(stats)} | {count}/{len(held)} | {lost}")


def main():
    pairs, tol = T.P.read()
    print("# Which parts of a local score repeat across noisy exposures?\n")
    print("D-342 · [Development maps](../../results/p6/s3_arc_fine_disk_v1.json) · "
          "[Method](../research/P6_arc_trace.md) · [Transfer test](P6_arc_repeat_transfer.md)\n")
    print("RMS and agreement are medians over sites before peak selection. RMS uses score units. "
          "Agreement compares the signed shapes and amplitudes relative to center. "
          "Zero energy in both exposures makes agreement undefined. Valid counts sites.\n")
    print("Positive counts directions where a proposed peak beats center in the opposite exposure. "
          "Paired controls use injection-selected offsets, with the sign checked on the control itself. "
          "Lost counts positive directions that cease to be positive after dropping only that term. "
          "Counts can overlap. Shared sites and directions are dependent. No alarm or detection rates.\n")
    print("Pixels | Sample | Term | RMS | Agreement | Valid | Positive | Lost")
    print("---|---|---|---:|---:|---:|---:|---:")
    for arm in T.P.F.ARMS:
        groups = {}
        for label, _, delta, held in collect(pairs, tol, arm):
            groups.setdefault(label, []).append((delta, held))
        for label, samples in groups.items():
            for row in describe(samples):
                print(f"{arm} | {label} | {row}")


if __name__ == "__main__":
    main()
