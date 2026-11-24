"""The sealed shift ladder (WP3 of docs/P4_build_plan.md; pre-registration §3; decision D-059).

A ladder config (configs/p4_ladder_v1.yaml) names the sealed R0 test lenses (base_seed, split_id, n_per_class) and
the rungs: each rung changes one factor (simulator settings and/or an observing instrument) and re-renders the SAME
lenses, because image i of class c on every rung uses the same seed (lenser.sim.deeplense_like.image_seed) and the
simulator's per-ingredient random streams keep everything else identical.

What is stored is what a model sees: the noisy image on the R0 grid (instrument rungs are rendered on the
instrument's grid over the R0 field of view and resampled, lenser.sim.resample), min-max scaled per image (as in
lenser.data), float16. Per image the store also keeps the content hash of the noisy image before scaling, on the R0
grid (for instrument rungs: AFTER resampling) - the same definition lenser.data.generate_sim_split uses for training
images on the R0 grid, so an exact duplicate would be caught by lenser.hashing; the real guarantee of disjointness is
the registry (distinct seeds) - and the image's scalar parameters (information limit, worst-group, paired analyses).

Each rung is its own sealed set: data/sealed/<ladder>__<rung>/ with images_<class>_<start>.npy, a block sidecar
block_<class>_<start>.json (hashes, parameters, stamp) and SEAL.json (lenser.seal).
"""

from __future__ import annotations

import dataclasses
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np

NAME_RE = re.compile(r"[A-Za-z0-9_.-]+")
REQUIRED = ("name", "preset", "base_seed", "split", "split_id", "n_per_class", "block", "rungs", "timing",
            "information", "budget")
RUNG_SPECIAL = ("instrument",)
SCALAR_TYPES = (int, float, str, bool)


@dataclass(frozen=True)
class Rung:
    name: str
    settings: object                 # SimSettings used to render (instrument grid for instrument rungs)
    instrument: str | None
    record: dict | None              # instrument provenance record (lenser.sim.deeplense_like.instrument_settings)
    target_num_pix: int              # the R0 grid the stored images are on
    target_pix_scale: float
    overrides: dict                  # the rung's own entries, as written in the config
    control: dict | None = None      # stage-2 control-rung processing (D-135), applied in to_model_input


CONTROL_KEYS = ("resample_via_pix_scale", "extra_noise_rms")


def set_name(ladder: dict, rung: str) -> str:
    """Name of a rung's sealed set (one top-level folder per rung under data/sealed, as .gitignore expects)."""
    return f"{ladder['name']}__{rung}"


def dataset_name(ladder: dict, rung: str) -> str:
    """Name of a rung in configs/split_registry.yaml."""
    return f"{ladder['name']}_{rung}"


def load_ladder(path, registry: list[dict] | None = None) -> dict:
    """Read and validate a ladder config: required keys, rung names, R0 present, every rung's settings buildable,
    and every rung registered with the ladder's seeds (R0 as a test split, the other rungs as test pairings)."""
    import yaml

    from lenser.registry import check_config_against_registry, check_registry, load_registry

    cfg = yaml.safe_load(Path(path).read_text())
    missing = [k for k in REQUIRED if k not in cfg]
    if missing:
        raise ValueError(f"ladder config misses {missing}")
    if "R0" not in cfg["rungs"]:
        raise ValueError("a ladder needs the reference rung R0")
    bad = [r for r in cfg["rungs"] if not NAME_RE.fullmatch(r)]
    if bad:
        raise ValueError(f"rung names must use letters, digits, _ . - only: {bad}")
    for k in ("n_per_class", "block", "base_seed", "split_id"):
        if not isinstance(cfg[k], int) or cfg[k] < (1 if k in ("n_per_class", "block") else 0):
            raise ValueError(f"{k} must be a positive integer")
    reg = load_registry() if registry is None else registry
    check_registry(reg)
    for r in cfg["rungs"]:
        rung(cfg, r)                                   # every rung's settings must build
        check_config_against_registry({"name": dataset_name(cfg, r), "base_seed": cfg["base_seed"],
                                       "splits": {cfg["split"]: {"split_id": cfg["split_id"]}}}, reg)
        entry = next(e for e in reg if e["dataset"] == dataset_name(cfg, r) and e["split"] == cfg["split"])
        if r == "R0" and ("pairs_with" in entry or entry["role"] != "test"):
            raise ValueError("R0 must be registered as a plain test split")
        if r != "R0" and entry.get("pairs_with") != f"{dataset_name(cfg, 'R0')}/{cfg['split']}":
            raise ValueError(f"rung {r} must be registered as a pairing of the R0 test split")
    t = cfg["timing"]
    check_config_against_registry({"name": f"{cfg['name']}_timing", "base_seed": cfg["base_seed"],
                                   "splits": {t["split"]: {"split_id": t["split_id"]}}}, reg)
    return cfg


def rung(cfg: dict, name: str) -> Rung:
    """Settings of one rung: config overrides + the rung's entries (+ the instrument, if any)."""
    from lenser.sim.deeplense_like import PRESETS, SimSettings, instrument_rung_settings

    if name not in cfg["rungs"]:
        raise ValueError(f"unknown rung {name!r}")
    own = dict(cfg["rungs"][name] or {})
    merged = {**(cfg.get("overrides") or {}), **own}
    instrument = merged.pop("instrument", None)
    control = merged.pop("control", None)
    if control is not None:
        bad = set(control) - set(CONTROL_KEYS)
        if bad or not control or any(float(v) <= 0 for v in control.values()):
            raise ValueError(f"rung {name}: control must set positive values of {CONTROL_KEYS}, got {control}")
        control = {k: float(v) for k, v in control.items()}
    base = SimSettings.from_dict(merged, base=PRESETS[cfg["preset"]])
    settings, record = (instrument_rung_settings(str(instrument), base) if instrument else (base, None))
    return Rung(name, settings, instrument, record, int(base.num_pix), float(base.pix_scale), own, control)


def to_model_input(img: np.ndarray, rung_: Rung, seed=None) -> np.ndarray:
    """The noisy image as the models see it: on the R0 grid (resampled for instrument rungs), still unscaled.

    Stage-2 control rungs (D-135) then apply, on the R0 grid: `resample_via_pix_scale` resamples the image onto a grid
    of that pixel scale over the same field and back (isolating the resampling step of the instrument rungs), and
    `extra_noise_rms` adds Gaussian noise of that rms from the image's own `control_noise` stream (`seed`, the
    image's SeedSequence, is then required)."""
    from lenser.sim.resample import fov_num_pix, resample_to_grid

    img = np.asarray(img, dtype=np.float64)
    if rung_.instrument:
        img = resample_to_grid(img, rung_.settings.pix_scale, rung_.target_num_pix, rung_.target_pix_scale)
    c = rung_.control or {}
    if "resample_via_pix_scale" in c:
        via = c["resample_via_pix_scale"]
        n_via = fov_num_pix(rung_.target_num_pix, rung_.target_pix_scale, via)
        mid = resample_to_grid(img, rung_.target_pix_scale, n_via, via)
        img = resample_to_grid(mid, via, rung_.target_num_pix, rung_.target_pix_scale)
    if "extra_noise_rms" in c:
        if seed is None:
            raise ValueError("extra_noise_rms needs the image's seed")
        from lenser.sim.deeplense_like import component_rng

        img = img + component_rng(seed, "control_noise").normal(0.0, c["extra_noise_rms"], img.shape)
    return img.astype(np.float32)


def scalar_params(params: dict) -> dict:
    """The image's scalar parameters (lists such as subhalo masses are left out)."""
    return {k: (float(v) if isinstance(v, (float, np.floating)) else v) for k, v in params.items()
            if isinstance(v, SCALAR_TYPES + (np.floating, np.integer)) and k != "seed_spawn_key"}


# ------------------------------------------------------------------ rendering blocks in worker processes

_WORKER: dict = {}


def worker_init(cfg: dict, rung_name: str) -> None:
    from lenser.sim.deeplense_like import DeepLenseLikeSimulator

    r = rung(cfg, rung_name)
    _WORKER.update(rung=r, sim=DeepLenseLikeSimulator(r.settings), cfg=cfg)


def render_block(args: tuple[int, int, int, int]) -> dict:
    """Images start..stop-1 of class `class_id` from split `split_id` of the ladder's base seed."""
    from lenser.data import minmax
    from lenser.hashing import array_sha256
    from lenser.sim.deeplense_like import CLASSES, image_seed

    split_id, class_id, start, stop = args
    w = _WORKER
    imgs, hashes, meta = [], [], []
    for i in range(start, stop):
        seed = image_seed(w["cfg"]["base_seed"], split_id, class_id, i)
        img, params = w["sim"].simulate(CLASSES[class_id], seed)
        x = to_model_input(img, w["rung"], seed)
        hashes.append(array_sha256(x))
        imgs.append(minmax(x).astype(np.float16))
        meta.append({"index": i, **scalar_params(params)})
    return {"class_id": class_id, "start": start, "images": np.stack(imgs), "hashes": hashes, "meta": meta}


def blocks(n_per_class: int, block: int, n_classes: int) -> list[tuple[int, int, int]]:
    return [(c, s, min(s + block, n_per_class)) for c in range(n_classes) for s in range(0, n_per_class, block)]


def rung_record(r: Rung) -> dict:
    """What identifies a rung's images in its results file."""
    return {"rung": r.name, "overrides": r.overrides, "instrument": r.instrument, "instrument_record": r.record,
            "settings": dataclasses.asdict(r.settings), "stored_grid": {"num_pix": r.target_num_pix,
                                                                         "pix_scale": r.target_pix_scale}}
