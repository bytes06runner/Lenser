"""Counterfactual triplet bank: the expensive, lens-only half of every stage-3 training image (D-159, D-160).

A bank entry is ONE lens (main lens with its multipoles, line-of-sight haloes, and per-lens world settings drawn
from the registered prior, lenser.sim.deeplense_like.draw_world) ray-shot three times:

  no_sub : the lens as it is (its "smooth" ray map)
  cdm    : the same lens plus subhaloes (pyHalo or point masses, as the world settings say)
  axion  : the same lens plus a vortex

The three share everything except the substructure, because the simulator draws every ingredient from its own
random stream (deeplense_like module docstring): drawing the three classes from one seed gives the same macro lens
and the same line of sight. The line of sight (the slow part) is drawn once and reused. Sources, PSF, pixel grid and
noise are NOT in the bank: the GPU painter draws them fresh at every use (lenser.s3_stream).

Ray maps are stored on the base grid (pixel centres). The painter interpolates the deflection theta - beta to finer
sub-pixel positions (supersampling 4, D-160).

Layout of a bank folder:
  shard_{start:07d}.npz    beta_smooth (n, 2, H, W) float32; delta_cdm, delta_axion (n, 2, H, W) float16 with
                           delta = beta_smooth - beta_class (the substructure's own deflection: small, so float16
                           keeps it to about 1e-3 of its size); index (n,)
  shard_{start:07d}.json   per-lens world settings, flags and drawn parameters
  SPEC.json, BANK.json     the build spec; per-file SHA-256 of every shard

A FOREGROUND bank (spec "kind": "foreground"; same seeds, world and r0 rule) stores, per lens, the displacement
theta - theta_L caused by line-of-sight haloes in front of the main lens (foreground_map): shards hold delta_fg
(n, 2, H, W) float16, has_los and index, without a json sidecar. It is a separate, cheaper pass, so a triplet bank
built before it existed stays valid (D-161 amendment 2).

Every lens is re-makeable from (base_seed, split_id, index) and the spec (rule 7). Seeds use the class slot
TRIPLET_STREAM, never used by any per-class image, and different split_ids never share a stream, so training and
validation banks are disjoint by construction (rule 4). A shard is written atomically; an interrupted build resumes by
skipping complete shards; `only` builds a subset of shards (several machines can share one build).
"""

from __future__ import annotations

import json
import os
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SPEC_KEYS = ("settings", "world", "base_seed", "split_id", "n_lenses", "shard_size", "r0_share")
TRIPLET_STREAM = 3          # class slot of image_seed used for bank lenses (classes use 0, 1, 2)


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


def shard_name(start: int) -> str:
    return f"shard_{start:07d}"


def lens_seed(base_seed: int, split_id: int, index: int):
    from lenser.sim.deeplense_like import image_seed

    return image_seed(base_seed, split_id, TRIPLET_STREAM, index)


def triplet_parts(sim, world_rule: dict, seed, r0_share: float):
    """(simulator with this lens's world, {class: Parts}, world, r0 flag) for one lens. The cdm Parts is drawn once;
    no_sub is its smooth lens; axion is built from the same macro and line of sight plus the vortex the simulator
    would draw for this seed (equal to draw("axion", seed), tested)."""
    from lenser.sim import deeplense_like as dl

    r0 = bool(r0_share > 0 and dl.component_rng(seed, "lens_r0").random() < r0_share)
    world = dl.draw_world(seed, world_rule, sim.s) if (world_rule and not r0) else {}
    w = dl.with_world(sim, **world) if world else sim
    cdm = w.draw("cdm", seed)
    k, n_los = cdm.n_macro, cdm.n_line_of_sight
    sl, sk, sz = cdm.smooth_lens()
    smooth = dl.DeepLenseLikeSimulator.Parts(sl, sk, cdm.src_list, cdm.src_kw, cdm.exp_time, {}, sz, n_los, k)
    ax_names, ax_kw, ax_par = w._axion(dl.component_rng(seed, "substructure"))
    los_l = cdm.lens_list[len(cdm.lens_list) - n_los:] if n_los else []
    los_k = cdm.lens_kw[len(cdm.lens_kw) - n_los:] if n_los else []
    z = None
    if cdm.lens_redshifts is not None and n_los:
        z = [w.s.z_lens] * (k + len(ax_names)) + list(cdm.lens_redshifts[len(cdm.lens_redshifts) - n_los:])
    axion = dl.DeepLenseLikeSimulator.Parts(cdm.lens_list[:k] + ax_names + los_l,
                                            [dict(x) for x in cdm.lens_kw[:k]] + ax_kw + [dict(x) for x in los_k],
                                            cdm.src_list, cdm.src_kw, cdm.exp_time, ax_par, z, n_los, k)
    return w, {"no_sub": smooth, "cdm": cdm, "axion": axion}, world, r0


ANALYTIC_MACRO = ("theta_E", "lens_e1", "lens_e2", "shear_gamma1", "shear_gamma2", "multipole_a3", "multipole_phi3",
                  "multipole_a4", "multipole_phi4")


def analytic_params(sim, world_rule: dict, seed, r0_share: float) -> dict:
    """Parameters of the lens components the GPU painter evaluates exactly (lenser.lens_alpha, D-161), recomputed from
    the lens seed without pyHalo: {"macro": (9,) in ANALYTIC_MACRO order (a_m = 0 without multipoles),
    "cdm": (K, 3), "axion": (V, 3)} with point masses as (x, y, theta_E). "cdm" is empty when the lens's subhaloes are
    pyHalo haloes (smooth on pixel scales, so they stay in the interpolated rest). Same streams as triplet_parts
    (equality tested)."""
    from lenser.sim import deeplense_like as dl

    r0 = bool(r0_share > 0 and dl.component_rng(seed, "lens_r0").random() < r0_share)
    world = dl.draw_world(seed, world_rule, sim.s) if (world_rule and not r0) else {}
    w = dl.with_world(sim, **world) if world else sim
    _, _, par = w._macro(dl.component_rng(seed, "macro"))
    if w.s.multipole_a3_sigma > 0 or w.s.multipole_a4_sigma > 0:
        par.update(w._multipoles(dl.component_rng(seed, "multipole"), par["theta_E"])[2])
    macro = np.array([float(par.get(k, 0.0)) for k in ANALYTIC_MACRO])

    def pm(kws):
        return np.array([[k["center_x"], k["center_y"], k["theta_E"]] for k in kws], dtype=float).reshape(-1, 3)

    cdm = np.zeros((0, 3))
    if w.s.substructure_model != "pyhalo_cdm":
        cdm = pm(w._cdm(dl.component_rng(seed, "substructure"))[1])
    axion = pm(w._axion(dl.component_rng(seed, "substructure"))[1])
    return {"macro": macro, "cdm": cdm, "axion": axion}


def analytic_from_parts(parts) -> dict:
    """{"macro": (9,), "pm": (K, 3)} read from a drawn Parts (main-plane SIE, shear, multipoles, point masses; line-
    of-sight haloes and pyHalo subhaloes stay in the interpolated rest). For tests and one-off renders; training uses
    analytic_table, which needs no pyHalo."""
    k = parts.n_macro
    names, kws = parts.lens_list, parts.lens_kw
    main = len(names) - parts.n_line_of_sight
    macro = [kws[0]["theta_E"], kws[0]["e1"], kws[0]["e2"], kws[1]["gamma1"], kws[1]["gamma2"]]
    mp = {d["m"]: d for n, d in zip(names[2:k], kws[2:k]) if n == "MULTIPOLE"}
    for m in (3, 4):
        macro += [mp[m]["a_m"], mp[m]["phi_m"]] if m in mp else [0.0, 0.0]
    pm = [[d["center_x"], d["center_y"], d["theta_E"]] for n, d in zip(names[k:main], kws[k:main]) if n == "POINT_MASS"]
    return {"macro": np.array(macro, dtype=float), "pm": np.array(pm, dtype=float).reshape(-1, 3)}


def analytic_table(spec: dict, indices) -> dict:
    """analytic_params for bank lenses `indices`, padded: {"macro": (N, 9), "cdm": (N, Kmax, 3), "axion": (N, V, 3)}
    (padding has theta_E = 0, which deflects nothing)."""
    from lenser.sim import deeplense_like as dl

    sim = dl.DeepLenseLikeSimulator(dl.SimSettings.from_dict(spec["settings"]))
    rows = [analytic_params(sim, spec["world"], lens_seed(spec["base_seed"], spec["split_id"], int(i)),
                            float(spec["r0_share"])) for i in indices]
    out = {"macro": np.stack([r["macro"] for r in rows])}
    for key in ("cdm", "axion"):
        k = max([r[key].shape[0] for r in rows] + [1])
        arr = np.zeros((len(rows), k, 3))
        for j, r in enumerate(rows):
            arr[j, :r[key].shape[0]] = r[key]
        out[key] = arr
    return out


def entry(sim, world_rule: dict, base_seed: int, split_id: int, index: int, r0_share: float = 0.0):
    """Ray maps {class: (2, H, W) float64} and metadata of one lens."""
    from lenser.sim import raymap

    seed = lens_seed(base_seed, split_id, index)
    w, parts, world, r0 = triplet_parts(sim, world_rule, seed, r0_share)
    maps = {c: raymap.ray_map(w, p) for c, p in parts.items()}
    keep = {k: v for k, v in parts["cdm"].params.items()
            if not isinstance(v, (list, np.ndarray)) or k == "seed_spawn_key"}
    keep.update({f"axion_{k}": v for k, v in parts["axion"].params.items()})
    return maps, {"world": world, "r0_lens": r0, "params": keep, "index": int(index),
                  "n_components": {c: len(p.lens_list) for c, p in parts.items()}}


def foreground_map(sim, world_rule: dict, seed, r0_share: float) -> np.ndarray | None:
    """theta - theta_L on the pixel grid (2, H, W), where theta_L is where each ray crosses the main-lens plane:
    the displacement caused by line-of-sight haloes IN FRONT of the main lens (redshift below z_lens). None when the
    lens has no line of sight. Draws only the macro lens (for theta_E) and the line of sight, from the same streams
    as triplet_parts, so it is cheap next to a triplet (no subhaloes). The painter evaluates the exact components at
    theta_L (D-161 amendment 2)."""
    from astropy.cosmology import FlatLambdaCDM
    from lenstronomy.LensModel.lens_model import LensModel

    from lenser.sim import deeplense_like as dl
    from lenser.sim import raymap

    r0 = bool(r0_share > 0 and dl.component_rng(seed, "lens_r0").random() < r0_share)
    world = dl.draw_world(seed, world_rule, sim.s) if (world_rule and not r0) else {}
    w = dl.with_world(sim, **world) if world else sim
    if w.s.pyhalo_los_normalization <= 0:
        return None
    _, _, par = w._macro(dl.component_rng(seed, "macro"))
    names, kws, _, zs = w._line_of_sight(dl.component_rng(seed, "line_of_sight"), par["theta_E"])
    keep = [i for i, z in enumerate(zs) if z < w.s.z_lens]
    x, y = raymap.pixel_grid(w)
    if not keep:
        return np.zeros((2,) + x.shape)
    cosmo = FlatLambdaCDM(H0=w.s.H0, Om0=w.s.Om0, Ob0=w.s.Ob0)
    lm = LensModel([names[i] for i in keep], z_source=w.s.z_lens, z_source_convention=w.s.z_source,
                   lens_redshift_list=[zs[i] for i in keep], multi_plane=True, cosmo=cosmo)
    bx, by = lm.ray_shooting(x.ravel(), y.ravel(), [kws[i] for i in keep])
    return np.stack([x - np.asarray(bx).reshape(x.shape), y - np.asarray(by).reshape(x.shape)]).astype(np.float64)


_W: dict = {}


def _init(spec: dict) -> None:
    from lenser.sim import deeplense_like as dl

    _W["sim"] = dl.DeepLenseLikeSimulator(dl.SimSettings.from_dict(spec["settings"]))
    _W["spec"] = spec


def _build(job: tuple[int, int, str]) -> str:
    start, stop, out = job
    spec, sim = _W["spec"], _W["sim"]
    if spec.get("kind", "triplet") == "foreground":
        return _build_foreground(start, stop, Path(out), spec, sim)
    smooth, d_cdm, d_ax, meta = [], [], [], []
    for i in range(start, stop):
        maps, m = entry(sim, spec["world"], spec["base_seed"], spec["split_id"], i, float(spec["r0_share"]))
        smooth.append(maps["no_sub"].astype(np.float32))
        d_cdm.append((maps["no_sub"] - maps["cdm"]).astype(np.float16))
        d_ax.append((maps["no_sub"] - maps["axion"]).astype(np.float16))
        meta.append(m)
    name = shard_name(start)
    out = Path(out)
    _atomic(out / f"{name}.json", json.dumps(_jsonable(meta), sort_keys=True).encode())
    buf = out / f".tmp_{name}.npz"
    np.savez(buf, beta_smooth=np.stack(smooth), delta_cdm=np.stack(d_cdm), delta_axion=np.stack(d_ax),
             index=np.arange(start, stop, dtype=np.int64))
    os.replace(buf, out / f"{name}.npz")      # the .npz appears last: its presence marks a complete shard
    return name


def _build_foreground(start: int, stop: int, out: Path, spec: dict, sim) -> str:
    maps, has = [], []
    for i in range(start, stop):
        m = foreground_map(sim, spec["world"], lens_seed(spec["base_seed"], spec["split_id"], i), float(spec["r0_share"]))
        has.append(m is not None)
        maps.append(np.zeros((2, sim.s.num_pix, sim.s.num_pix)) if m is None else m)
    name = shard_name(start)
    buf = out / f".tmp_{name}.npz"
    np.savez(buf, delta_fg=np.stack(maps).astype(np.float16), has_los=np.array(has), index=np.arange(start, stop))
    os.replace(buf, out / f"{name}.npz")
    return name


def _atomic(path: Path, data: bytes) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp_")
    with os.fdopen(fd, "wb") as fh:
        fh.write(data)
    os.replace(tmp, path)


def all_jobs(spec: dict) -> list[tuple[int, int]]:
    n, size = int(spec["n_lenses"]), int(spec["shard_size"])
    return [(s, min(s + size, n)) for s in range(0, n, size)]


def build(spec: dict, out: str | os.PathLike[str], workers: int = 1, only: tuple[int, int] | None = None,
          log=print) -> dict:
    """Build (or resume) a bank. `only` = (k, m): build only shards j with j % m == k (split one build across m
    machines; copy the folders together afterwards). Refuses to resume into a folder built from another spec."""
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
    todo = [(s, e, str(out)) for j, (s, e) in enumerate(all_jobs(spec))
            if (only is None or j % only[1] == only[0]) and not (out / f"{shard_name(s)}.npz").exists()]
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
    return write_manifest(out)


def write_manifest(out: str | os.PathLike[str]) -> dict:
    """BANK.json for whatever complete shards the folder holds (call after merging folders from several machines)."""
    from lenser.hashing import file_sha256

    out = Path(out)
    spec = json.loads((out / "SPEC.json").read_text())
    shards = sorted(p.stem for p in out.glob("shard_*.npz"))
    expected = [shard_name(s) for s, _ in all_jobs(spec)]
    manifest = {"spec": spec, "n_shards": len(shards), "complete": shards == expected,
                "files": {f"{s}{ext}": file_sha256(out / f"{s}{ext}") for s in shards
                          for ext in ((".npz",) if spec.get("kind") == "foreground" else (".npz", ".json"))}}
    _atomic(out / "BANK.json", json.dumps(manifest, sort_keys=True, indent=2).encode())
    return manifest


def load(folder: str | os.PathLike[str], verify: bool = True, require_complete: bool = True,
         limit: int | None = None, stack_deltas: bool = False) -> dict:
    """{"beta_smooth": (N, 2, H, W) float32, "delta_cdm", "delta_axion": float16, "index", "meta", "spec"}; for a
    foreground bank (spec kind "foreground") {"delta_fg": (N, 2, H, W) float16, "has_los", "index", "meta": [],
    "spec"}. With verify=True every file's SHA-256 is checked against BANK.json (all files, also with a limit).

    Arrays are filled into preallocated memory shard by shard (no list-then-concatenate copy, which would need
    twice the bank's size at once: several GB for a full training bank). With `limit`, only the shards holding the
    first `limit` lenses are read. With stack_deltas, a triplet bank's two subhalo maps are returned as one array
    "delta" (N, 2 = cdm/axion, 2, H, W) float16 instead of "delta_cdm" and "delta_axion" (no second copy later)."""
    from lenser.hashing import file_sha256

    folder = Path(folder)
    manifest = json.loads((folder / "BANK.json").read_text())
    if require_complete and not manifest["complete"]:
        raise ValueError(f"{folder} is an incomplete bank")
    if verify:
        bad = [f for f, h in manifest["files"].items() if file_sha256(folder / f) != h]
        if bad:
            raise ValueError(f"bank files do not match BANK.json: {bad[:5]}")
    names = sorted({f.rsplit(".", 1)[0] for f in manifest["files"] if f.endswith(".npz")})
    expected = {shard_name(s): (s, e) for s, e in all_jobs(manifest["spec"])}
    if require_complete and set(names) != set(expected):
        raise ValueError(f"{folder} does not list the expected shards")
    fgk = manifest["spec"].get("kind") == "foreground"
    keys = ("delta_fg", "has_los", "index") if fgk else ("beta_smooth", "delta_cdm", "delta_axion", "index")
    total = int(manifest["spec"]["n_lenses"]) if manifest["complete"] else None
    out: dict = {}
    meta: list = []
    pos = 0
    for n in names:
        if limit is not None and pos >= limit:
            break
        with np.load(folder / f"{n}.npz") as z:
            part = {k: z[k] for k in keys}
        if n not in expected or not np.array_equal(part["index"], np.arange(*expected[n])):
            raise ValueError(f"{folder / n} does not contain its expected lens indices")
        m = len(part["index"])
        if not out:
            cap = total if total is not None else m * len(names)
            if limit is not None:
                cap = min(cap, int(limit))
            stacked = stack_deltas and not fgk
            out = {k: np.empty((cap,) + v.shape[1:], dtype=v.dtype) for k, v in part.items()
                   if not (stacked and k in ("delta_cdm", "delta_axion"))}
            if stacked:
                v = part["delta_cdm"]
                out["delta"] = np.empty((cap, 2) + v.shape[1:], dtype=v.dtype)
        take = min(m, len(out["index"]) - pos)
        for k in keys:
            if "delta" in out and k in ("delta_cdm", "delta_axion"):
                out["delta"][pos:pos + take, 0 if k == "delta_cdm" else 1] = part[k][:take]
            else:
                out[k][pos:pos + take] = part[k][:take]
        if not fgk:
            meta.extend(json.loads((folder / f"{n}.json").read_text())[:take])
        pos += take
    if not out:
        raise ValueError(f"{folder} holds no shards")
    if pos < len(out["index"]):
        if total is not None and (limit is None or pos < min(limit, total)):
            raise ValueError(f"{folder}: {pos} lenses read, {len(out['index'])} expected")
        out = {k: v[:pos] for k, v in out.items()}
    out.update({"meta": meta, "spec": manifest["spec"]})
    return out


def class_map(bank: dict, i, label: int) -> np.ndarray:
    """beta of lens i (or an index array) for class label 0 (no_sub), 1 (cdm) or 2 (axion), as float32."""
    b = bank["beta_smooth"][i]
    if label == 0:
        return b
    d = bank["delta_cdm" if label == 1 else "delta_axion"][i].astype(np.float32)
    return b - d
