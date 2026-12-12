"""Development-only recheck of the seed-0 Stage 3 teacher on unused validation scenes.

Run with NumPy 2.1.3 and the simulation and ML extras. DATA uses the Stage 3
layout (bank/val, fg/val, sources/val_v1.npz). The CPU runner uses four threads
and renders four complete scenes at a time.

    python scripts/s3_teacher_recheck.py --data DATA --teacher teacher.pt --out recheck.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

PIN = "89947c8d35d88fcdcc44a3730b12a35cfe4e7ef2"
TEACHER_RECORD = (
    "978d5f45a92c1093bfcf5b41b55a232309625c74",
    "results/kaggle/p6_s3_m7_teacher/v1/s3train/teacher_s0/results.json",
)
BANK_RECORD = (
    "cd5fb5bf0e632502684f308c20bc6fc1d73f50a9",
    "data/manifests/s3_m7_bank_inputs_v1.json",
)
NUMPY_PIN = "2.1.3"
N_LENSES, N_COSMOS, N_VIEWS = 2000, 1353, 3072
USED_COUNTS = (1407, 666)
DRAW_SHA256 = "bbdf81f3218b28e6da9e150163dc81fe43bf36ea16103e51de4564db0dd8cbc8"
SEED = 20261212
FIT_SCENES, SCORE_SCENES = 200, 393
SCENES_PER_BATCH, TORCH_THREADS = 4, 4
N_BINS = 15
REAL = 0  # s3_stream.source_sb uses a COSMOS stamp only for family 0
LABELS = np.arange(3)


def committed_file(commit: str, path: str) -> bytes:
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def pinned_recipe(cfg):
    import yaml

    from lenser.s3_stream import Recipe
    from lenser.sim.deeplense_like import PRESETS, SimSettings

    # 89947c8 takes the recipe from the training bank's settings.
    bank_cfg = yaml.safe_load(committed_file(PIN, cfg["bank_config"]))
    return Recipe.from_settings(SimSettings.from_dict(bank_cfg["settings"], base=PRESETS[bank_cfg["preset"]]))


def validation_rows(cfg, recipe, n_lenses: int, n_cosmos: int) -> np.ndarray:
    """Replay (lens row, label, source family, candidate COSMOS index) for each view."""
    if np.__version__ != NUMPY_PIN:
        raise ValueError(f"validation replay requires NumPy {NUMPY_PIN}, found {np.__version__}")

    from lenser import s3_stream as S
    from lenser.s3_train import BatchSpec

    spec = BatchSpec(**{**cfg["batch"], "clean_share": 0.0})
    _, n_trip, n_single = spec.counts()
    vcfg = cfg["validation"]
    rng = np.random.default_rng(vcfg["seed"])
    allowed = np.arange(n_lenses)
    slots = n_single + n_trip
    expand = np.r_[np.arange(n_single), np.repeat(np.arange(n_single, slots), 3)]
    parts = []
    # make_batch(train=False) does not draw condition jitter. fixed_set trims after full batches.
    for _ in range(0, vcfg["n_images"], spec.batch_size):
        lenses = np.r_[rng.choice(allowed, n_single), np.repeat(rng.choice(allowed, n_trip), 3)]
        labels = np.r_[rng.integers(0, 3, n_single), np.tile(LABELS, n_trip)]
        paint = S.draw_paint(rng, np.zeros(slots, bool), cfg["prior"], recipe, n_cosmos)
        parts.append(np.column_stack((lenses, labels, paint["family"][expand], paint["galaxy"][expand])))
    return np.concatenate(parts)[:vcfg["n_images"]]


def used_ids(rows: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    return np.unique(rows[:, 0]), np.unique(rows[rows[:, 2] == REAL, 3])


def check_replay(rows: np.ndarray) -> str:
    digest = hashlib.sha256(rows.astype("<i8").tobytes()).hexdigest()
    counts = tuple(map(len, used_ids(rows)))
    if rows.shape != (N_VIEWS, 4) or counts != USED_COUNTS or digest != DRAW_SHA256:
        raise ValueError(f"89947c8 validation replay mismatch: shape={rows.shape}, used={counts}, sha256={digest}")
    return digest


def split_unused(rows, n_lenses: int, n_cosmos: int, rng, n_fit=FIT_SCENES, n_score=SCORE_SCENES):
    """Randomly pair unique unused bank rows and COSMOS indices, all without replacement."""
    used_lenses, used_cosmos = used_ids(rows)
    lenses = np.setdiff1d(np.arange(n_lenses), used_lenses)
    cosmos = np.setdiff1d(np.arange(n_cosmos), used_cosmos)
    total = n_fit + n_score
    if min(n_fit, n_score) < 1 or total > min(len(lenses), len(cosmos)):
        raise ValueError(f"cannot split {len(lenses)} unused lenses and {len(cosmos)} galaxies into {n_fit}+{n_score}")
    pairs = np.column_stack((rng.permutation(lenses)[:total], rng.permutation(cosmos)[:total]))
    return pairs[:n_fit], pairs[n_fit:]


def verified_bank_folder(data: Path, kind: str, expected: str) -> Path:
    from s3_train import bank_folders

    folders = bank_folders(data, kind, "val")
    if len(folders) != 1:
        raise ValueError(f"expected one complete {kind}/val folder under {data}; found {len(folders)}")
    path = folders[0] / "BANK.json"
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"validation input identity mismatch for {path}: got {actual}, expected {expected}")
    return folders[0]


def verified_teacher(path: Path, expected: str):
    import torch

    from lenser.s3_train import FiLMResNet18
    from s3_train import sha_state

    ckpt = torch.load(path, map_location="cpu", weights_only=True)
    model = FiLMResNet18(n_cond=0, pretrained=False)
    model.load_state_dict(ckpt["state"])
    actual = sha_state(model)
    if actual != expected:
        raise ValueError(f"teacher weight identity mismatch for {path}: got {actual}, expected {expected}")
    return model.eval()


def render_logits(model, bank, pool, recipe, prior, supersampling, scenes, rng) -> np.ndarray:
    import torch

    from lenser import s3_stream as S
    from lenser.s3_train import teacher_input, teacher_view

    paint = S.draw_paint(rng, np.zeros(len(scenes), bool), prior, recipe, len(pool["ident"]))
    paint["family"][:] = REAL
    paint["galaxy"] = scenes[:, 1]
    parts = []
    with torch.inference_mode():
        for start in range(0, len(scenes), SCENES_PER_BATCH):
            batch = slice(start, start + SCENES_PER_BATCH)
            rows = scenes[batch, 0]
            lens, y = np.repeat(rows, 3), np.tile(LABELS, len(rows))
            d = {key: np.repeat(value[batch], 3, axis=0) for key, value in paint.items()}
            beta, analytic = bank.maps(lens, y, "cpu")
            flux = teacher_view(beta, d, pool, recipe, bank.num_pix, analytic, supersampling)
            x = teacher_input(flux, recipe).unsqueeze(1)
            z = model(x)
            if not (torch.isfinite(x).all() and torch.isfinite(z).all()):
                raise ValueError(f"non-finite teacher input or logits for lens rows {rows.tolist()}")
            parts.append(z.numpy().reshape(len(rows), 3, 3))
    return np.concatenate(parts)


def nll(logits, labels, temperature: float) -> float:
    z = np.asarray(logits, dtype=np.float64) / temperature
    true_logits = z[np.arange(len(z)), labels]
    return float(np.mean(np.logaddexp.reduce(z - true_logits[:, None], axis=1)))


def score_metrics(scene_logits: np.ndarray, temperature: float) -> dict:
    from lenser import metrics, uncertainty

    n = len(scene_logits)
    z, y = scene_logits.reshape(-1, 3), np.tile(LABELS, n)
    p = uncertainty.apply_temperature(z, temperature)
    ece = uncertainty.ece(p, y, n_bins=N_BINS)
    bins = np.minimum((p.max(axis=1) * N_BINS).astype(int), N_BINS - 1)
    # ECE is the L1 norm of the mean scene vector (one signed residual per bin,
    # averaged over the three images). Each sign projection of a scene is in [-1, 1].
    # After conditioning on the fit and the score lenses, expose the galaxy assignment
    # without replacement and then independent paint draws. Coupling two choices of
    # the next galaxy by a swap changes at most two scenes (range 4/n). A paint draw
    # changes one scene (2/n). Hoeffding on those conditional ranges, union bounded
    # over all 2**N_BINS sign projections and both temperatures, bounds the L1 error.
    radius = np.sqrt(10.0 / n * (N_BINS * np.log(2.0) + np.log(2.0 / 0.05)))
    return {"ece": ece, "nll": nll(z, y, temperature), "brier": metrics.brier(p, y),
            "bin_counts": np.bincount(bins, minlength=N_BINS).tolist(),
            "ece_interval": [max(0.0, ece - radius), min(1.0, ece + radius)]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--teacher", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--allow-dirty", action="store_true", help="allow results marked as dirty development output")
    args = parser.parse_args(argv)
    if args.out.exists():
        parser.error(f"{args.out} already exists")

    import torch

    from lenser import provenance, uncertainty
    from lenser.results_io import write_results
    from lenser.s3_train import Bank
    from s3_train import load_pool

    teacher_ref = json.loads(committed_file(*TEACHER_RECORD))
    cfg = teacher_ref["provenance"]["config"]["cfg"]
    recipe = pinned_recipe(cfg)
    rows = validation_rows(cfg, recipe, N_LENSES, N_COSMOS)
    replay_digest = check_replay(rows)
    manifests = json.loads(committed_file(*BANK_RECORD))["merged"]
    bank_dir = verified_bank_folder(args.data, "bank", manifests["bank_val"])
    fg_dir = verified_bank_folder(args.data, "fg", manifests["fg_val"])
    source_record = cfg["sources"]["val_record"]
    source_bytes = committed_file(PIN, source_record)
    if (ROOT / source_record).read_bytes() != source_bytes:
        raise ValueError(f"{source_record} differs from the pinned COSMOS record")
    source_ref = json.loads(source_bytes)["results"]
    weight_digest = teacher_ref["results"]["model_sha256"]
    source_path = args.data / "sources/val_v1.npz"
    inputs = {
        "teacher": {"path": str(args.teacher), "state_sha256": weight_digest, "record": list(TEACHER_RECORD)},
        "bank": {"path": str(bank_dir), "manifest_sha256": manifests["bank_val"]},
        "foreground": {"path": str(fg_dir), "manifest_sha256": manifests["fg_val"]},
        "bank_record": list(BANK_RECORD),
        "cosmos": {"path": str(source_path), "npz_sha256": source_ref["npz_sha256"], "record": [PIN, source_record]},
    }
    prov = provenance.collect(seed=SEED, config={"teacher_config": cfg, "replay_commit": PIN, "inputs": inputs,
                                               "fit_and_score_scenes": [FIT_SCENES, SCORE_SCENES],
                                               "device": "cpu", "amp": False, "torch_threads": TORCH_THREADS,
                                               "scenes_per_batch": SCENES_PER_BATCH},
                              dataset_version="Stage 3 val bank v2 and COSMOS bucket 7 (development)",
                              entry_point=__file__, repo_root=ROOT)
    if prov["git_dirty"] and not args.allow_dirty:
        parser.error("dirty checkout; pass --allow-dirty for a marked development result")
    torch.set_num_threads(TORCH_THREADS)
    torch.set_num_interop_threads(1)
    model = verified_teacher(args.teacher, weight_digest)
    bank = Bank.from_folder(bank_dir, fg_folder=fg_dir, verify=True)
    pool = load_pool(source_path, ROOT / source_record, "cpu", half=False)
    cosmos_ids = np.asarray(pool["ident"])
    if not np.array_equal(bank.index, np.arange(N_LENSES)):
        raise ValueError("validation bank lens IDs or row ordering do not match the pinned replay")
    if not np.array_equal(cosmos_ids, source_ref["ident"]) or len(np.unique(cosmos_ids)) != N_COSMOS:
        raise ValueError("validation COSMOS IDs or pool ordering do not match the pinned record")

    draw_split, draw_fit, draw_score = map(np.random.default_rng, np.random.SeedSequence(SEED).spawn(3))
    fit, score = split_unused(rows, len(bank), len(cosmos_ids), draw_split)
    render_inputs = model, bank, pool, recipe, cfg["prior"], cfg["batch"]["supersampling"]
    z_fit = render_logits(*render_inputs, fit, draw_fit).reshape(-1, 3)
    y_fit = np.tile(LABELS, len(fit))
    temperature = uncertainty.fit_temperature(z_fit, y_fit)
    z_score = render_logits(*render_inputs, score, draw_score)
    used_lenses, used_cosmos = used_ids(rows)

    def ids(lenses, galaxies):
        return {"lens_ids": bank.index[lenses].tolist(), "cosmos_ids": cosmos_ids[galaxies].tolist()}

    results = {
        "scope": "development only, real COSMOS sources and noiseless teacher views",
        "class_order": ["no_sub", "cdm", "axion"],
        "validation_replay": {"n_views": len(rows), "draw_sha256": replay_digest,
                              "used_lenses": len(used_lenses), "used_cosmos": len(used_cosmos),
                              **ids(used_lenses, used_cosmos)},
        "fit": {**ids(*fit.T), "n_scenes": len(fit), "locked_temperature": temperature,
                "nll_unscaled": nll(z_fit, y_fit, 1.0), "nll_scaled": nll(z_fit, y_fit, temperature)},
        "score": {**ids(*score.T), "n_scenes": len(score), "bin_edges": np.linspace(0, 1, N_BINS + 1).tolist(),
                  "unscaled": score_metrics(z_score, 1.0), "scaled": score_metrics(z_score, temperature),
                  "ece_interval_note": "Conservative simultaneous 95% bounded-difference intervals for fixed-bin "
                                       "top-label ECE, conditional on the fit and score lenses. Accounts for galaxy "
                                       "assignment without replacement and fresh paint draws by whole triplet."},
    }
    write_results(args.out, results=results, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"s3_teacher_recheck: wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
