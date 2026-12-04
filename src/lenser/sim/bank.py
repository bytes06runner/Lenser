"""Ray-map bank: the expensive, lens-only half of every stage-3 training image, computed once on CPUs (D-159).

A bank entry is one lens: its class, its world settings (lenser.sim.deeplense_like.draw_world), the ray map
beta(theta) on the base grid (lenser.sim.raymap) and, optionally, the ray map of the same lens without its
substructure (the counterfactual partner). Sources, PSF, pixel grid and noise are NOT in the bank: the GPU painter
(lenser.gpu_render) draws them fresh every time an entry is used, so one bank yields an unlimited number of
different training images.

Layout of a bank folder:
  shard_c{class}_{start:07d}.npz   beta (n, 2, H, W) float32, index (n,), class_id and, when smooth partners are
                                   built and the class has substructure, sub_delta = beta - beta_smooth as float16
                                   (the substructure's own deflection: small, so float16 keeps it to about 1e-3 of
                                   its size; no_sub lenses ARE their smooth partner and store nothing extra)
  shard_c{class}_{start:07d}.json  per-entry parameters (world settings and drawn lens parameters)
  BANK.json                        the build spec (settings, world rule, seeds, sizes) and per-shard SHA-256

Every entry is re-makeable from (base_seed, split_id, class_id, index) and the spec (rule 7). A shard is written
atomically, so an interrupted build resumes by skipping complete shards. Different split_ids never share a random
stream (image_seed), so banks for training and validation are disjoint by construction (rule 4).
"""

from __future__ import annotations

import json
import os
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SPEC_KEYS = ("settings", "world", "base_seed", "split_id", "n_per_class", "shard_size", "smooth")
OPTIONAL_KEYS = {"r0_share": 0.0}   # share of lenses drawn with the plain recipe (no world), from their own stream


def _jsonable(o):
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return o


def shard_name(class_id: int, start: int) -> str:
    return f"shard_c{class_id}_{start:07d}"


def entry(sim, world_rule: dict, base_seed: int, split_id: int, class_id: int, index: int, smooth: bool,
          r0_share: float = 0.0):
    """(beta, beta_smooth or None, params) of one bank entry. With probability r0_share (decided by the entry's own
    `lens_r0` stream, so other draws are unchanged) the lens is the plain recipe's: no world settings."""
    from lenser.sim import deeplense_like as dl
    from lenser.sim import raymap

    seed = dl.image_seed(base_seed, split_id, class_id, index)
    r0 = bool(r0_share > 0 and dl.component_rng(seed, "lens_r0").random() < r0_share)
    world = dl.draw_world(seed, world_rule, sim.s) if (world_rule and not r0) else {}
    w = dl.with_world(sim, **world) if world else sim
    parts = w.draw(dl.CLASSES[class_id], seed)
    beta = raymap.ray_map(w, parts)
    beta_s = raymap.ray_map(w, parts, smooth=True) if smooth else None
    keep = {k: v for k, v in parts.params.items() if not isinstance(v, (list, np.ndarray)) or k == "seed_spawn_key"}
    return beta, beta_s, {"world": world, "r0_lens": r0, "params": keep, "index": int(index),
                          "n_lens_components": len(parts.lens_list)}


_W: dict = {}


def _init(spec: dict) -> None:
    from lenser.sim import deeplense_like as dl

    _W["sim"] = dl.DeepLenseLikeSimulator(dl.SimSettings.from_dict(spec["settings"]))
    _W["spec"] = spec


def _build(job: tuple[int, int, int, str]) -> str:
    class_id, start, stop, out = job
    spec, sim = _W["spec"], _W["sim"]
    betas, smooths, meta = [], [], []
    for i in range(start, stop):
        b, bs, m = entry(sim, spec["world"], spec["base_seed"], spec["split_id"], class_id, i, spec["smooth"],
                         float(spec.get("r0_share", 0.0)))
        betas.append(b.astype(np.float32))
        if bs is not None and class_id != 0:
            smooths.append((b - bs).astype(np.float16))
        meta.append(m)
    arrays = {"beta": np.stack(betas), "index": np.arange(start, stop, dtype=np.int64),
              "class_id": np.full(stop - start, class_id, dtype=np.int64)}
    if smooths:
        arrays["sub_delta"] = np.stack(smooths)
    name = shard_name(class_id, start)
    out = Path(out)
    _atomic(out / f"{name}.json", json.dumps(_jsonable(meta), sort_keys=True).encode())
    buf = out / f".tmp_{name}.npz"
    np.savez(buf, **arrays)
    os.replace(buf, out / f"{name}.npz")      # the .npz appears last: its presence marks a complete shard
    return name


def _atomic(path: Path, data: bytes) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp_")
    with os.fdopen(fd, "wb") as fh:
        fh.write(data)
    os.replace(tmp, path)


def jobs(spec: dict, out: Path) -> list[tuple[int, int, int, str]]:
    from lenser.sim.deeplense_like import CLASSES

    n, size = int(spec["n_per_class"]), int(spec["shard_size"])
    todo = []
    for c in range(len(CLASSES)):
        for s in range(0, n, size):
            if not (out / f"{shard_name(c, s)}.npz").exists():
                todo.append((c, s, min(s + size, n), str(out)))
    return todo


def build(spec: dict, out: str | os.PathLike[str], workers: int = 1, log=print) -> dict:
    """Build (or resume) a bank. Refuses to resume into a folder built from a different spec."""
    from lenser.hashing import file_sha256

    missing = [k for k in SPEC_KEYS if k not in spec]
    if missing:
        raise ValueError(f"bank spec is missing {missing}")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    spec_path = out / "SPEC.json"
    text = json.dumps(_jsonable(spec), sort_keys=True, indent=2)
    if spec_path.exists() and spec_path.read_text() != text:
        raise ValueError(f"{out} holds a bank built from another spec; use a new folder")
    if not spec_path.exists():
        _atomic(spec_path, text.encode())
    todo = jobs(spec, out)
    log(f"bank {out}: {len(todo)} shard(s) to build")
    if todo:
        if workers <= 1:
            _init(spec)
            for j in todo:
                log(f"  wrote {_build(j)}")
        else:
            from lenser.parallel import prewarm_caches

            prewarm_caches()
            with ProcessPoolExecutor(max_workers=workers, initializer=_init, initargs=(spec,)) as ex:
                for name in ex.map(_build, todo):
                    log(f"  wrote {name}")
    shards = sorted(p.stem for p in out.glob("shard_*.npz"))
    manifest = {"spec": _jsonable(spec), "n_shards": len(shards),
                "files": {f"{s}{ext}": file_sha256(out / f"{s}{ext}") for s in shards for ext in (".npz", ".json")}}
    _atomic(out / "BANK.json", json.dumps(manifest, sort_keys=True, indent=2).encode())
    return manifest


def load(folder: str | os.PathLike[str], verify: bool = True) -> dict:
    """All entries of a bank: {"beta": (N, 2, H, W) float32, "beta_smooth" (if built), "label": (N,), "meta": list}.
    With verify=True every file's SHA-256 is checked against BANK.json."""
    from lenser.hashing import file_sha256

    folder = Path(folder)
    manifest = json.loads((folder / "BANK.json").read_text())
    if verify:
        bad = [f for f, h in manifest["files"].items() if file_sha256(folder / f) != h]
        if bad:
            raise ValueError(f"bank files do not match BANK.json: {bad[:5]}")
    names = sorted({f.rsplit(".", 1)[0] for f in manifest["files"]})
    betas, smooths, labels, meta = [], [], [], []
    for n in names:
        with np.load(folder / f"{n}.npz") as z:
            betas.append(z["beta"])
            labels.append(z["class_id"])
            if z["class_id"][0] != 0 and "sub_delta" in z:
                smooths.append(z["beta"] - z["sub_delta"].astype(np.float32))
            elif z["class_id"][0] == 0 and manifest["spec"].get("smooth"):
                smooths.append(z["beta"])
        meta.extend(json.loads((folder / f"{n}.json").read_text()))
    out = {"beta": np.concatenate(betas), "label": np.concatenate(labels), "meta": meta, "spec": manifest["spec"]}
    if smooths:
        out["beta_smooth"] = np.concatenate(smooths)
    return out
