"""Stage-3 M7 training on the GPU-painted triplet stream (D-160, D-161, D-162).

  python scripts/s3_train.py --config configs/p6_s3_m7_v1.yaml --stage time    --data DATA --out OUT
  python scripts/s3_train.py --config configs/p6_s3_m7_v1.yaml --stage teacher --data DATA --out OUT
  python scripts/s3_train.py --config configs/p6_s3_m7_v1.yaml --stage student --data DATA --out OUT \
      --teacher OUT_TEACHER/teacher.pt [--n-lenses 15000] [--seed 0]

DATA holds (folders may be split across several machines; all copies are merged):
  bank/train/*/   triplet-bank folders of the training part (lenser.sim.bank), shards may be spread over folders
  fg/train/*/     their foreground banks (line of sight in front of the main lens)
  bank/val/*/, fg/val/*/   the same for the validation part
  sources/train_v1.npz, sources/val_v1.npz   packed COSMOS galaxies (scripts/s3_pack_sources.py); their SHA-256 must
                  match the committed records named in the config

Stages:
- time: seconds per step of the teacher and of the student (with its teacher), measured after a warm-up, so the
  GPU-hour projection for the planned runs is computed from a results file (rule 9).
- teacher: the privileged teacher (plain ResNet-18) on noiseless, unblurred views; then a temperature fitted on
  noiseless validation views and the ECE checked against the config's bound (D-160 change 5).
- student: M7. Model selection by the worst-group Brier on the fixed validation set (training-side data only). With
  --n-lenses the training bank is cut to its first n lenses (bank-size pilot); the "seen vs unseen" accuracy gap
  compares images painted from the training lenses used and from validation lenses, both with validation galaxies.

Every stage saves a checkpoint every `save_every` steps and on --max-seconds; re-running with the same arguments
resumes from it. Results are written with provenance at the end (rule 7). Nothing reads a sealed set.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

SAVE_EVERY = 500
MAX_BAD_STEPS = 50          # non-finite losses skipped before a run stops with an error
RESUME_SMOKE_PASSED = 4     # the Kaggle job requires this exit code from both smoke workers
LEGACY_PILOT_COMMIT = "89947c8d35d88fcdcc44a3730b12a35cfe4e7ef2"
LEGACY_TEACHER_TEMPERATURE = 1.0279439275106705
BANK_INPUTS = "data/manifests/s3_m7_bank_inputs_v1.json"

# D-160 ablations, applied on top of the config (student stage only). The fixed validation set follows the run's own
# training setting (the same whitening, prior and batch mix), because it selects the training step on training-side
# data; ablations are compared later on the same evaluation sets.
ABLATIONS = {
    "lens_groups": {"train": {"alpha": 0.0}, "teacher": False},
    "A": {"batch": {"known_noise": False}, "n_cond": 0},                     # no change 2: no condition information
    "B": {"batch": {"clean_share": 0.0, "paired_share": 0.0}, "train": {"alpha": 0.0}, "teacher": False},
    "C": {"prior": {"source_shares": {"real": 0.0, "clumpy": 0.0, "sersic": 1.0}}},  # Sersic-only sources
    "teacher_off": {"train": {"alpha": 0.0}, "teacher": False},                 # D-164: isolate distillation
}


def apply_ablation(cfg: dict, name: str | None) -> tuple[dict, int, bool]:
    """(config with the ablation's overrides, number of condition inputs, whether a teacher is used)."""
    if not name:
        return cfg, 6, True
    a = ABLATIONS[name]
    cfg = {**cfg}
    for sec in ("batch", "train", "prior"):
        if sec in a:
            cfg[sec] = {**cfg[sec], **a[sec]}
    return cfg, int(a.get("n_cond", 6)), bool(a.get("teacher", True))


# ----------------------------------------------------------------------------- data

def merge_bank_folders(folders: list[Path], dest: Path) -> Path:
    """Link every shard of `folders` (same spec, disjoint shards) into dest and write its manifest; refuses an
    incomplete or inconsistent set."""
    from lenser.sim import bank

    dest.mkdir(parents=True, exist_ok=True)
    spec_text = None
    expected_hashes = {}
    for f in folders:
        t = (f / "SPEC.json").read_text()
        if spec_text is None:
            spec_text = t
        elif t != spec_text:
            raise ValueError(f"{f} was built from another spec")
        manifest = json.loads((f / "BANK.json").read_text())
        if manifest["spec"] != json.loads(t):
            raise ValueError(f"{f} has a spec that differs from its manifest")
        if expected_hashes.keys() & manifest["files"].keys():
            raise ValueError(f"{f} inventories a shard already supplied by another folder")
        expected_hashes.update(manifest["files"])
        for p in f.glob("shard_*"):
            q = dest / p.name
            if q.exists() or q.is_symlink():
                if os.path.realpath(q) != os.path.realpath(p):
                    raise ValueError(f"shard {p.name} appears in two folders")
                continue
            q.symlink_to(p.resolve())
    if spec_text is None:
        raise ValueError("no bank folders found")
    (dest / "SPEC.json").write_text(spec_text)
    man = bank.write_manifest(dest)
    if man["files"] != expected_hashes:
        raise ValueError(f"merged bank shards in {dest} differ from their input manifests")
    if not man["complete"]:
        raise ValueError(f"merged bank in {dest} is incomplete: {man['n_shards']} shards")
    return dest


def bank_folders(data: Path, kind: str, part: str) -> list[Path]:
    """Folders under data/kind/part holding a SPEC.json. Walks with followlinks: the Kaggle job links the input
    folders in as symlinks, and Path.rglob does not descend into symlinked folders from Python 3.13 on."""
    root = data / kind / part
    out = []
    for dirpath, _dirs, files in os.walk(root, followlinks=True):
        if "SPEC.json" in files:
            out.append(Path(dirpath))
    return sorted(out)


def load_bank(data: Path, part: str, work: Path, limit: int | None = None, cache: Path | None = None):
    from lenser import s3_train as T

    tb = merge_bank_folders(bank_folders(data, "bank", part), work / f"bank_{part}")
    fgs = bank_folders(data, "fg", part)
    fb = merge_bank_folders(fgs, work / f"fg_{part}") if fgs else None
    return T.Bank.from_folder(tb, fg_folder=fb, limit=limit, cache=cache)


def load_pool(npz: Path, record: Path, device, half: bool | None = None) -> dict:
    """The packed galaxies on `device`, checked against their record. With half (default: on CUDA) the stamps are
    kept in float16 to halve GPU memory (the training pack is several GB in float32): each stamp is first divided by
    its own peak |value| so float16 keeps ~3 significant digits of every galaxy relative to its peak, and its
    flux_per_amp is divided by the same factor. The painter's amplitude is flux / flux_per_amp and the image is
    amplitude x stamp, so the factor cancels and the painted image is unchanged up to float16 rounding."""
    import torch

    from lenser.hashing import file_sha256

    rec = json.loads(record.read_text())["results"]
    if file_sha256(npz) != rec["npz_sha256"]:
        raise ValueError(f"{npz} does not match its record {record}")
    with np.load(npz) as z:
        pool = {k: z[k] for k in z.files}
    if half is None:
        half = torch.device(device).type == "cuda"
    stamps, fpa = pool["stamps"], np.asarray(pool["flux_per_amp"], dtype=np.float64)
    if half:
        peak = np.abs(stamps).reshape(len(stamps), -1).max(axis=1).astype(np.float64)
        peak[peak == 0] = 1.0
        out = np.empty(stamps.shape, dtype=np.float16)
        for j in range(len(stamps)):
            out[j] = stamps[j] / peak[j]
        stamps, fpa = out, fpa / peak
    return {"stamps": torch.as_tensor(stamps, device=device),
            "shape": torch.as_tensor(pool["shape"], device=device),
            "scale": torch.as_tensor(pool["scale"], device=device, dtype=torch.float64),
            "flux_per_amp": torch.as_tensor(fpa, device=device, dtype=torch.float64),
            "ident": pool["ident"]}


# ----------------------------------------------------------------------------- helpers

def sha_state(model) -> str:
    h = hashlib.sha256()
    for k, v in sorted(model.state_dict().items()):
        h.update(k.encode())
        h.update(v.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()


def atomic_save(obj, path: Path) -> None:
    import torch

    tmp = path.with_name(".tmp_" + path.name)
    torch.save(obj, tmp)
    os.replace(tmp, path)


def load_checkpoint(path: Path, fingerprint: dict, require_legacy: bool = False) -> dict:
    """Keep checkpoint state on CPU. The model and optimizer move their own state to the training device."""
    import torch

    from lenser.hashing import file_sha256

    record = json.loads((ROOT / BANK_INPUTS).read_text())
    known_digest = record["pilot_checkpoints"].get(str(fingerprint["n_lenses"]))
    if require_legacy and (known_digest is None or file_sha256(path) != known_digest):
        raise SystemExit(f"{path} does not match the original development checkpoint")
    checkpoint = torch.load(path, map_location="cpu", weights_only=False)
    saved = checkpoint.get("fingerprint")
    if saved == fingerprint and not require_legacy:
        return checkpoint
    # Only these two downloaded development checkpoints may cross the CUDA restore repair.
    legacy = dict(fingerprint, commit=LEGACY_PILOT_COMMIT)
    legacy.pop("bank_manifests", None)  # the original run did not record these
    legacy.pop("teacher_temperature", None)
    if saved == legacy and known_digest is not None and (require_legacy or file_sha256(path) == known_digest):
        if fingerprint.get("bank_manifests") != record["merged"] or \
                fingerprint.get("teacher_temperature") != LEGACY_TEACHER_TEMPERATURE:
            raise SystemExit("legacy pilot requires its original banks and teacher temperature")
        checkpoint["state"]["checkpoint_migrated_from_commit"] = LEGACY_PILOT_COMMIT
        return checkpoint
    raise SystemExit(f"{path} belongs to another run (commit, config, arguments or teacher differ): "
                     f"{saved} vs {fingerprint}")


def fixed_set(bank, pool, prior, recipe, spec, scaler, tier_cut, device, n_images: int, seed: int, lenses=None,
              teacher_views: bool = False) -> dict:
    """n_images painted once with a fixed seed (no condition jitter), kept on the device."""
    import torch

    from lenser import s3_train as T

    rng = np.random.default_rng(seed)
    gen = torch.Generator(device=device).manual_seed(seed)
    parts = []
    while sum(len(p["y"]) for p in parts) < n_images:
        b = T.make_batch(bank, rng, gen, prior, recipe, pool, spec, scaler, tier_cut, device, lenses=lenses,
                         train=False, want_teacher=teacher_views, paint_student=not teacher_views)
        parts.append({"x": b["xt"] if teacher_views else b["x"], "c": b["c"], "y": b["y"], "g": b["g"],
                      "clean": torch.as_tensor(b["clean"], device=device),
                      "tier": torch.as_tensor(b["tier"], device=device),
                      "family": torch.as_tensor(b["family"], device=device)})
    out = {k: torch.cat([p[k] for p in parts])[:n_images] for k in parts[0]}
    bad = ~torch.isfinite(out["x"].reshape(len(out["x"]), -1)).all(1)
    if bool(bad.any()):        # found at start-up, not after hours of training
        raise ValueError(f"fixed set: {int(bad.sum())} of {len(bad)} images are not finite "
                         f"(rows {torch.nonzero(bad).flatten().tolist()[:20]})")
    return out


def evaluate(model, s: dict, amp: bool) -> dict:
    from lenser import metrics
    from lenser import s3_train as T

    logits = T.predict(model, s["x"], s["c"], amp=amp)
    probs = metrics.softmax(logits)
    y, g = s["y"].cpu().numpy(), s["g"].cpu().numpy()
    clean = s["clean"].cpu().numpy()
    worst, per = T.worst_group_brier(probs, y, g)
    out = {"accuracy": metrics.accuracy(probs, y), "nll": metrics.nll(probs, y), "brier": metrics.brier(probs, y),
           "worst_group_brier": worst, "group_brier": per, "n": int(len(y))}
    if clean.any():
        pc, yc = probs[clean], y[clean]
        out["clean_accuracy"] = metrics.accuracy(pc, yc)
        out["clean_worst_class_brier"] = max(float(((pc[yc == k] - np.eye(3)[k]) ** 2).sum(1).mean())
                                             for k in range(3) if (yc == k).any())
    if (~clean).any():
        out["shifted_accuracy"] = metrics.accuracy(probs[~clean], y[~clean])
    return out, logits


# ----------------------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--stage", required=True, choices=["time", "teacher", "student"])
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--teacher", default=None)
    ap.add_argument("--n-lenses", type=int, default=None)
    ap.add_argument("--ablation", default=None, choices=sorted(ABLATIONS), help="D-160 ablation (student stage)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--steps", type=int, default=None, help="override the config's steps (smoke tests only)")
    ap.add_argument("--max-seconds", type=float, default=None)
    ap.add_argument("--resume-steps", type=int, help="stop after this many steps of a restored run for a smoke test")
    ap.add_argument("--require-legacy-resume", action="store_true", help="verify the original development checkpoint")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--allow-dirty", action="store_true", help="throwaway debug runs only")
    ap.add_argument("--work", default=None, help="scratch folder for the merged bank links (default OUT/work); "
                    "a Kaggle job puts it outside the saved output so the links are not copied")
    ap.add_argument("--bank-cache", default=None, help="folder for a shared memory-mapped copy of the banks "
                    "(two runs on one machine read one copy; D-162 'Two runs per session')")
    args = ap.parse_args(argv)
    t_start = time.time()

    import torch

    from lenser import metrics, provenance, uncertainty
    from lenser import s3_stream as S
    from lenser import s3_train as T
    from lenser.results_io import write_results
    from lenser.sim.deeplense_like import SimSettings
    from lenser.train import pick_device

    cfg_path = Path(args.config)
    cfg = yaml.safe_load(cfg_path.read_text())
    if args.ablation and args.stage != "student":
        raise SystemExit("--ablation applies to the student stage only")
    cfg, n_cond, use_teacher = apply_ablation(cfg, args.ablation)
    if args.stage == "student" and use_teacher and not args.teacher:
        raise SystemExit("--teacher is needed for the student stage")
    data, out = Path(args.data), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    res_path = out / "results.json"
    if res_path.exists():
        raise SystemExit(f"{res_path} exists: results are never overwritten")
    device = pick_device(args.device)
    torch.manual_seed(args.seed)
    work = Path(args.work) if args.work else out / "work"

    # --- data
    cache = Path(args.bank_cache) if args.bank_cache else None
    train_bank = load_bank(data, "train", work, limit=args.n_lenses, cache=cache)
    val_bank = load_bank(data, "val", work, cache=cache)
    bank_manifests = {kind: hashlib.sha256((work / kind / "BANK.json").read_bytes()).hexdigest()
                      for kind in ("bank_train", "bank_val", "fg_train", "fg_val")
                      if (work / kind / "BANK.json").is_file()}
    settings = SimSettings.from_dict(json.loads((work / "bank_train" / "SPEC.json").read_text())["settings"])
    recipe = S.Recipe.from_settings(settings)
    pool_tr = load_pool(data / "sources" / "train_v1.npz", ROOT / cfg["sources"]["train_record"], device)
    pool_va = load_pool(data / "sources" / "val_v1.npz", ROOT / cfg["sources"]["val_record"], device)
    prior = cfg["prior"]
    bspec = T.BatchSpec(**cfg["batch"])
    scaler = T.CondScaler.from_prior(prior, recipe)
    d0 = S.draw_paint(np.random.default_rng(1), np.zeros(20000, bool), prior, recipe, 1)
    tier_cut = float(np.median(T.degradation(d0, recipe)))
    vcfg = cfg["validation"]
    pretrained = bool(cfg.get("model", {}).get("pretrained", True))

    common = {"config": str(cfg_path), "stage": args.stage, "seed": args.seed, "n_lenses": len(train_bank),
              "n_val_lenses": len(val_bank), "device": str(device), "tier_cut": tier_cut,
              "cond_scaler": {"mean": scaler.mean, "std": scaler.std}, "n_galaxies_train": len(pool_tr["ident"]),
              "n_galaxies_val": len(pool_va["ident"]), "ablation": args.ablation}

    def finish(results: dict) -> int:
        prov = provenance.collect(seed=args.seed, config={"cfg": cfg, "args": vars(args)},
                                  dataset_version=f"s3 bank v2 + fg; sources {cfg['sources']}",
                                  entry_point=__file__, repo_root=ROOT)
        write_results(res_path, results={**common, **results}, provenance=prov, allow_dirty=args.allow_dirty)
        print(f"s3_train: wrote {res_path}", flush=True)
        return 0

    # --- timing
    if args.stage == "time":
        tc = cfg["timing"]
        student = T.FiLMResNet18(pretrained=pretrained).to(device)
        teacher = T.FiLMResNet18(n_cond=0, pretrained=pretrained).to(device)
        ts = T.TrainSpec(**{k: v for k, v in cfg["train"].items()}, batch=bspec)
        rng, gen = np.random.default_rng(args.seed), torch.Generator(device=device).manual_seed(args.seed)
        out_t = {}
        for name, model, tch in (("teacher", teacher, None), ("student", student, teacher)):
            opt = torch.optim.AdamW(model.parameters(), lr=1e-4, weight_decay=ts.weight_decay)
            amp = torch.amp.GradScaler("cuda", enabled=ts.amp and device.type == "cuda")
            dro = T.GroupDRO(eta=ts.dro_eta) if name == "student" else None
            paint_s, step_s = [], []
            for i in range(tc["steps"] + tc["warmup"]):
                if device.type == "cuda":
                    torch.cuda.synchronize()
                t0 = time.perf_counter()
                b = T.make_batch(train_bank, rng, gen, prior, recipe, pool_tr, bspec, scaler, tier_cut, device,
                                 want_teacher=True, paint_student=(name == "student"))
                if name == "teacher":
                    b["x"] = b["xt"]
                if device.type == "cuda":
                    torch.cuda.synchronize()
                t1 = time.perf_counter()
                T.train_step(model, opt, amp, b, dro, ts, teacher=tch)
                if device.type == "cuda":
                    torch.cuda.synchronize()
                t2 = time.perf_counter()
                if i >= tc["warmup"]:
                    paint_s.append(t1 - t0)
                    step_s.append(t2 - t0)
            out_t[name] = {"seconds_per_step": float(np.mean(step_s)), "paint_seconds_per_step": float(np.mean(paint_s)),
                           "steps_timed": len(step_s), "all_step_seconds": step_s}
        plan = cfg.get("plan", {})
        hours = {k: v["runs"] * v["steps"] * out_t[v["model"]]["seconds_per_step"] / 3600 for k, v in plan.items()}
        return finish({"timing": out_t, "gpu": torch.cuda.get_device_name(0) if device.type == "cuda" else str(device),
                       "plan_hours": hours, "plan_total_hours": float(sum(hours.values())),
                       "note": "projection = runs x steps x measured seconds per step; evaluation and data loading "
                               "at the start add a few minutes per run"})

    # --- training (teacher or student)
    is_teacher = args.stage == "teacher"
    tcfg = dict(cfg["teacher"] if is_teacher else cfg["train"])
    bound = tcfg.pop("ece_bound", None)
    if args.steps is not None:
        tcfg["steps"] = int(args.steps)
    ts = T.TrainSpec(**{k: v for k, v in tcfg.items()}, batch=bspec)
    if is_teacher:
        bspec_t = T.BatchSpec(**{**cfg["batch"], "clean_share": 0.0})
        model = T.FiLMResNet18(n_cond=0, pretrained=pretrained).to(device)
        teacher, temp = None, None
    else:
        bspec_t = bspec
        model = T.FiLMResNet18(n_cond=n_cond, pretrained=pretrained).to(device)
        teacher, temp = None, None
        if use_teacher:
            ck = torch.load(args.teacher, map_location=device, weights_only=False)
            teacher = T.FiLMResNet18(n_cond=0, pretrained=False).to(device)
            teacher.load_state_dict(ck["state"])
            temp = float(ck["temperature"])
            if sha_state(teacher) != ck["sha256"] or not np.isfinite(temp) or temp <= 0:
                raise ValueError("teacher weights or temperature failed the integrity check")
            teacher = TemperatureScaled(teacher, temp).to(device)
            common["teacher_sha256"] = ck["sha256"]
            common["teacher_temperature"] = temp

    val = fixed_set(val_bank, pool_va, prior, recipe, bspec_t, scaler, tier_cut, device, vcfg["n_images"],
                    vcfg["seed"], teacher_views=is_teacher)
    opt = torch.optim.AdamW(model.parameters(), lr=ts.lr, weight_decay=ts.weight_decay)
    amp = torch.amp.GradScaler("cuda", enabled=ts.amp and device.type == "cuda")
    split_lenses = args.ablation == "lens_groups"
    groups = T.N_LENS_GROUPS if split_lenses else T.N_GROUPS
    dro = None if is_teacher else T.GroupDRO(n_groups=groups, eta=ts.dro_eta)
    rng = np.random.default_rng([args.seed, 1 if is_teacher else 2])
    gen = torch.Generator(device=device).manual_seed(args.seed * 7919 + (1 if is_teacher else 2))
    fingerprint = {"commit": provenance.git_commit(ROOT), "config_sha256": hashlib.sha256(
                       json.dumps(cfg, sort_keys=True).encode()).hexdigest(),
                   "stage": args.stage, "seed": args.seed, "n_lenses": len(train_bank), "ablation": args.ablation,
                   "teacher_sha256": common.get("teacher_sha256"), "teacher_temperature": temp,
                   "bank_manifests": bank_manifests}
    ckpt = out / "checkpoint.pt"
    state = {"step": 0, "history": [], "best": {"score": float("inf"), "step": -1}, "best_state": None}
    if ckpt.exists():
        c = load_checkpoint(ckpt, fingerprint, require_legacy=args.require_legacy_resume)
        model.load_state_dict(c["model"])
        opt.load_state_dict(c["opt"])
        amp.load_state_dict(c["amp"])
        if dro is not None:
            dro.load_state_dict(c["dro"])
        rng.bit_generator.state = c["rng"]
        gen.set_state(c["gen"])
        state = c["state"]
        print(f"resumed at step {state['step']}", flush=True)
    elif args.require_legacy_resume:
        raise SystemExit("--require-legacy-resume requires a checkpoint")
    stop_step = None
    if args.resume_steps is not None:
        if not ckpt.exists() or args.resume_steps < 1 or state["step"] + args.resume_steps > ts.steps:
            raise SystemExit("--resume-steps requires a resumable checkpoint and a positive step count")
        stop_step = state["step"] + args.resume_steps

    def save():
        atomic_save({"model": model.state_dict(), "opt": opt.state_dict(), "amp": amp.state_dict(),
                     "dro": None if dro is None else dro.state_dict(), "rng": rng.bit_generator.state,
                     "gen": gen.get_state(), "state": state, "fingerprint": fingerprint}, ckpt)

    run_loss, run_acc, t_log = [], [], time.time()
    while state["step"] < ts.steps:
        if stop_step is not None and args.max_seconds is not None and time.time() - t_start > args.max_seconds:
            raise SystemExit("GPU resume check timed out")
        step = state["step"]
        for g in opt.param_groups:
            g["lr"] = T.lr_at(step, ts)
        b = T.make_batch(train_bank, rng, gen, prior, recipe, pool_tr, bspec_t, scaler, tier_cut, device,
                         want_teacher=(is_teacher or teacher is not None), paint_student=not is_teacher)
        if is_teacher:
            b["x"] = b["xt"]
        if split_lenses:
            b["g"] = T.lens_groups(b["g"], train_bank.r0[b["lens"]])
        scale_before = amp.get_scale() if stop_step is not None else None
        r = T.train_step(model, opt, amp, b, dro, ts, teacher=teacher)
        if stop_step is not None and (r["skipped"] or amp.get_scale() < scale_before):
            raise FloatingPointError("GPU resume check did not complete an optimizer update")
        if r["skipped"]:
            state["skipped_steps"] = state.get("skipped_steps", 0) + 1
            dg = r["diag"]
            imgs = sorted(set(dg["bad_input"]) | set(dg["bad_logits"]) | set(dg["bad_loss"]))
            info = {"step": step + 1, **dg,
                    "images": [{"lens_row": int(b["lens"][i]), "bank_index": int(train_bank.index[b["lens"][i]]),
                                "label": int(b["y"][i]), "family": int(b["family"][i]),
                                "pixel_scale": float(b["d"]["pixel_scale"][i]), "clean": bool(b["clean"][i])}
                               for i in imgs[:8]]}
            state.setdefault("bad_steps", []).append(info)
            print(f"step {step + 1}: non-finite loss, step skipped ({state['skipped_steps']} so far): "
                  f"{json.dumps(info)}", flush=True)
            if state["skipped_steps"] > MAX_BAD_STEPS:
                raise FloatingPointError(f"more than {MAX_BAD_STEPS} non-finite training losses")
        run_loss.append(r["loss"])
        run_acc.append(r["accuracy"])
        state["step"] = step + 1
        if state["step"] % 100 == 0:
            print(f"step {state['step']}: loss {np.nanmean(run_loss):.4f} acc {np.mean(run_acc):.3f} "
                  f"({(time.time() - t_log) / 100:.3f} s/step)", flush=True)
            run_loss, run_acc, t_log = [], [], time.time()
        if state["step"] % ts.eval_every == 0 or state["step"] == ts.steps:
            ev, _ = evaluate(model, val, ts.amp)
            ev["step"] = state["step"]
            if dro is not None:
                ev["dro_weights"] = dro.w.tolist()
            state["history"].append(ev)
            score = ev["worst_group_brier"]
            print(f"eval step {state['step']}: acc {ev['accuracy']:.4f} worst-group Brier {score:.4f}", flush=True)
            if score < state["best"]["score"]:
                state["best"] = {"score": score, "step": state["step"]}
                state["best_state"] = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        if state["step"] % SAVE_EVERY == 0:
            save()
        if state["step"] == stop_step:
            save()
            print(f"stopping at step {state['step']} (resume smoke limit)", flush=True)
            return RESUME_SMOKE_PASSED
        if state["step"] < ts.steps and args.max_seconds is not None and time.time() - t_start > args.max_seconds:
            save()
            print(f"stopping at step {state['step']} (time limit); re-run to resume", flush=True)
            return 3
    save()
    model.load_state_dict(state["best_state"])
    final, logits = evaluate(model, val, ts.amp)
    results = {"steps": ts.steps, "best_step": state["best"]["step"], "val_final": final,
               "history": state["history"], "train_spec": ts.to_dict(), "model_sha256": sha_state(model),
               "skipped_steps": int(state.get("skipped_steps", 0)), "bad_steps": state.get("bad_steps", [])[:200],
               "fingerprint": fingerprint}
    if "checkpoint_migrated_from_commit" in state:
        results["checkpoint_migrated_from_commit"] = state["checkpoint_migrated_from_commit"]
    if is_teacher:
        # temperature fitted on the even-numbered validation views, calibration measured on the odd-numbered ones,
        # so the registered ECE bound is checked on views the temperature did not see
        y = val["y"].cpu().numpy()
        fit, held = np.arange(len(y)) % 2 == 0, np.arange(len(y)) % 2 == 1
        t_fit = float(uncertainty.fit_temperature(logits[fit], y[fit]))
        p_t = metrics.softmax(logits[held] / t_fit)
        ece_after = float(uncertainty.ece(p_t, y[held]))
        results.update({"temperature": t_fit, "ece_before": float(uncertainty.ece(metrics.softmax(logits[held]),
                                                                                  y[held])),
                        "ece_after": ece_after, "ece_bound": bound, "passes_ece_bound": bool(ece_after < bound),
                        "ece_split": "temperature fitted on even-numbered validation views, ECE on odd-numbered"})
        atomic_save({"state": model.state_dict(), "temperature": t_fit, "sha256": results["model_sha256"]},
                    out / "teacher.pt")
    else:
        atomic_save({"state": model.state_dict(), "sha256": results["model_sha256"]}, out / "student.pt")
        # bank-size pilot: seen (training lenses) vs unseen (validation lenses), both with validation galaxies
        n_gap = cfg["pilot"]["n_gap_images"]
        seen = fixed_set(train_bank, pool_va, prior, recipe, bspec, scaler, tier_cut, device, n_gap, vcfg["seed"] + 1)
        unseen = fixed_set(val_bank, pool_va, prior, recipe, bspec, scaler, tier_cut, device, n_gap, vcfg["seed"] + 1)
        es, _ = evaluate(model, seen, ts.amp)
        eu, _ = evaluate(model, unseen, ts.amp)
        results["memorisation"] = {"seen_accuracy": es["accuracy"], "unseen_accuracy": eu["accuracy"],
                                   "gap": es["accuracy"] - eu["accuracy"], "bar": 0.01, "n_images": n_gap}
    return finish(results)


class TemperatureScaled:
    """A fixed network whose logits are divided by a temperature (the calibrated teacher)."""

    def __new__(cls, net, temperature: float):
        import torch.nn as nn

        class _T(nn.Module):
            def __init__(self):
                super().__init__()
                self.net = net
                self.t = float(temperature)

            def forward(self, x, c=None):
                return self.net(x) / self.t

        return _T()


if __name__ == "__main__":
    sys.exit(main())
