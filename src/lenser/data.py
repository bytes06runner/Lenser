"""Datasets for P3 training (decision D-030).

Two sources, one array format: images as float16 arrays of shape (N, H, W) scaled per image to [0, 1]
(min-max), labels as int64 in the class order of lenser.sim.deeplense_like.CLASSES:
0 = no_sub, 1 = cdm (subhalos), 2 = axion (vortex).

- `load_folder_dataset`: a folder of `.npy` files laid out as <split>/<class folder>/*.npy (the Kaggle copy
  of the GSoC Common Test I data, folders `no`, `sphere`, `vort`). Files are loaded with allow_pickle=False.
- `generate_sim_split`: images from our simulator, made in parallel worker processes. Each worker builds
  its own simulator; image (split_id, class_id, index) is identical whichever worker makes it.

Per-image min-max scaling is what the Kaggle copy already has. Applying it to simulated images too makes
the two sources comparable, and removes absolute brightness as a cue (finding H5 in docs/research/P2_findings.md).
"""

from __future__ import annotations

import hashlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

KAGGLE_CLASS_FOLDERS: dict[str, int] = {"no": 0, "sphere": 1, "vort": 2}  # mapping inferred from folder names


def minmax(img: np.ndarray) -> np.ndarray:
    """Scale one image to [0, 1]; a constant image becomes all zeros."""
    img = np.asarray(img, dtype=np.float64)
    lo, hi = float(img.min()), float(img.max())
    if hi <= lo:
        return np.zeros_like(img, dtype=np.float32)
    return ((img - lo) / (hi - lo)).astype(np.float32)


def load_folder_dataset(root: str | Path, split: str, class_folders: dict[str, int] = KAGGLE_CLASS_FOLDERS,
                        limit_per_class: int | None = None) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """Load root/<split>/<class>/*.npy (sorted by name). Returns (X float16 N x H x W, y int64, relative paths)."""
    root = Path(root)
    xs, ys, names = [], [], []
    for folder, label in class_folders.items():
        files = sorted((root / split / folder).glob("*.npy"))
        if limit_per_class is not None:
            files = files[:limit_per_class]
        if not files:
            raise FileNotFoundError(f"no .npy files in {root / split / folder}")
        for f in files:
            a = np.load(f, allow_pickle=False)
            a = np.squeeze(a)
            if a.ndim != 2:
                raise ValueError(f"{f}: expected one 2-D image, got shape {a.shape}")
            xs.append(minmax(a).astype(np.float16))
            ys.append(label)
            names.append(f.relative_to(root).as_posix())
    return np.stack(xs), np.asarray(ys, dtype=np.int64), names


def stratified_split(labels: np.ndarray, val_fraction: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Deterministic per-class split of indices into (train, val)."""
    rng = np.random.default_rng(seed)
    tr, va = [], []
    for k in np.unique(labels):
        idx = np.flatnonzero(labels == k)
        idx = idx[rng.permutation(len(idx))]
        n_val = int(round(val_fraction * len(idx)))
        va.append(idx[:n_val])
        tr.append(idx[n_val:])
    return np.sort(np.concatenate(tr)), np.sort(np.concatenate(va))


# ------------------------------------------------------------------ simulated data

_WORKER_SIM = None
_WORKER_CONDITIONS = None


def _init_worker(settings_dict: dict, conditions: dict | None = None) -> None:
    global _WORKER_SIM, _WORKER_CONDITIONS
    from lenser.sim.deeplense_like import DeepLenseLikeSimulator, SimSettings

    _WORKER_SIM = DeepLenseLikeSimulator(SimSettings.from_dict(settings_dict))
    _WORKER_CONDITIONS = conditions


def _make_block(args: tuple[int, int, int, int, int]) -> tuple[int, int, np.ndarray, list[str]]:
    from lenser.hashing import array_sha256
    from lenser.sim.deeplense_like import CLASSES, image_seed

    from lenser.sim.deeplense_like import draw_conditions, with_conditions

    base_seed, split_id, class_id, start, stop = args
    imgs, hashes = [], []
    for i in range(start, stop):
        seed = image_seed(base_seed, split_id, class_id, i)
        sim = _WORKER_SIM
        if _WORKER_CONDITIONS:      # realism augmentation: this image's own observing conditions (D-078)
            sim = with_conditions(sim, **draw_conditions(seed, _WORKER_CONDITIONS, sim.s))
        img, _ = sim.simulate(CLASSES[class_id], seed)
        hashes.append(array_sha256(img))
        imgs.append(minmax(img).astype(np.float16))
    return class_id, start, np.stack(imgs), hashes


def generate_sim_split(settings_dict: dict, base_seed: int, split_id: int, n_per_class: int,
                       workers: int = 1, block: int = 250,
                       conditions: dict | None = None) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """Simulate n_per_class images per class. Returns (X float16, y int64, raw-image content hashes).

    Order is fixed (class 0 indices 0..n-1, then class 1, ...) whatever the number of workers. With `conditions`
    (a draw rule of lenser.sim.deeplense_like.draw_conditions), each image gets its own PSF/noise (D-078).
    """
    from lenser.sim.deeplense_like import CLASSES

    jobs = [(base_seed, split_id, c, s, min(s + block, n_per_class))
            for c in range(len(CLASSES)) for s in range(0, n_per_class, block)]
    results = []
    if workers <= 1:
        _init_worker(settings_dict, conditions)
        results = [_make_block(j) for j in jobs]
    else:
        from lenser.parallel import prewarm_caches

        prewarm_caches()   # colossus cache folders must exist before parallel workers start (D-045)
        with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker,
                                 initargs=(settings_dict, conditions)) as ex:
            results = list(ex.map(_make_block, jobs))
    results.sort(key=lambda r: (r[0], r[1]))
    X = np.concatenate([r[2] for r in results])
    y = np.concatenate([np.full(len(r[2]), r[0], dtype=np.int64) for r in results])
    hashes = [h for r in results for h in r[3]]
    return X, y, hashes


def iter_sim_split_blocks(settings_dict: dict, base_seed: int, split_id: int, n_per_class: int,
                          workers: int = 1, block: int = 250, conditions: dict | None = None):
    """The images of generate_sim_split, one block at a time in the same canonical order: yields
    (class_id, start, X float16, hashes). For splits too large to hold in memory (the 90,000 R0 training images of
    the lensing-blind floor, D-107); concatenating the hashes gives the same digest as generate_sim_split (with the
    same `conditions`, D-137)."""
    from lenser.sim.deeplense_like import CLASSES

    jobs = [(base_seed, split_id, c, s, min(s + block, n_per_class))
            for c in range(len(CLASSES)) for s in range(0, n_per_class, block)]
    if workers <= 1:
        _init_worker(settings_dict, conditions)
        for j in jobs:
            yield _make_block(j)
        return
    from lenser.parallel import prewarm_caches

    prewarm_caches()
    with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker, initargs=(settings_dict, conditions)) as ex:
        pending = {}
        nxt = 0
        for k in range(min(len(jobs), 2 * workers)):       # at most 2 blocks per worker in flight (bounded memory)
            pending[k] = ex.submit(_make_block, jobs[k])
        submitted = len(pending)
        while nxt < len(jobs):
            out = pending.pop(nxt).result()
            nxt += 1
            if submitted < len(jobs):
                pending[submitted] = ex.submit(_make_block, jobs[submitted])
                submitted += 1
            yield out


def digest(items: list[str]) -> str:
    return hashlib.sha256("\n".join(items).encode()).hexdigest()
