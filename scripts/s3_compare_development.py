"""Compare the short M7 pair and seed-0 M0/M5 on common real-source development triplets.

Requires NumPy 2.1.3 to replay the historical validation draws. This reads
only the verified development bank and model artifacts.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lenser import metrics, provenance, seal, stats
from lenser.data import minmax
from lenser.hashing import file_sha256
from lenser.results_io import write_results

import s3_teacher_recheck as teacher
import s3_train as train

SEED = 20261213
PAIR_COMMIT = "c9b89f493850f8a86cd880901d8e2c93e08614f9"
PAIR_CONFIG = "configs/p6_s3_m7_teacher_compare_v1.yaml"
M0 = "models/p4_final_v1/models/resnet18_pt__s0.pt"
M5 = "models/p6_stage2/p6_m5_v1/models/resnet18_pt__s0.pt"


def student_selection(cfg, recipe, bank, n_sources: int, seed: int, n_images: int):
    """Replay lens and source IDs from s3_train.fixed_set, without painting."""
    from lenser import s3_stream as S, s3_train as T

    rng = np.random.default_rng(seed)
    batch = T.BatchSpec(**cfg["batch"])
    n_clean, n_trip, n_single = batch.counts()
    allowed = np.arange(len(bank))
    r0_rows = allowed[bank.r0]
    if not len(r0_rows):
        n_single, n_clean = n_single + n_clean, 0
    n_direct = n_clean + n_single
    n_slots = n_direct + n_trip
    expand = np.r_[np.arange(n_direct), np.repeat(np.arange(n_direct, n_slots), 3)]
    chunks = []
    for _ in range(0, n_images, batch.batch_size):
        clean = np.arange(n_slots) < n_clean
        lenses = np.r_[rng.choice(r0_rows, n_clean) if n_clean else np.zeros(0, int),
                       rng.choice(allowed, n_single), np.repeat(rng.choice(allowed, n_trip), 3)]
        labels = np.r_[rng.integers(0, 3, n_direct), np.tile(teacher.LABELS, n_trip)]
        paint = S.draw_paint(rng, clean, cfg["prior"], recipe, n_sources)
        chunks.append(np.column_stack((lenses, labels, paint["family"][expand], paint["galaxy"][expand])))
    return np.concatenate(chunks)[:n_images]


def recovery_at_half_sensitivity(smooth, injected):
    """Empirical ROC operating point, accounting for tied scores at the threshold."""
    from sklearn.metrics import roc_curve

    positive = np.r_[np.zeros(len(smooth), dtype=bool), np.ones(len(injected), dtype=bool)]
    scores = np.r_[smooth, injected]
    fpr, tpr, _ = roc_curve(positive, scores, drop_intermediate=False)
    threshold_index = np.flatnonzero(tpr >= 0.5)[0]
    return {"auroc": metrics.binary_auc(scores, positive),
            "false_positive_rate": float(fpr[threshold_index]),
            "recovery_rate": float(tpr[threshold_index])}


def score(prob, tiers):
    labels = teacher.LABELS
    errors = ((prob - np.eye(len(labels))) ** 2).sum(-1)
    accuracy = prob.argmax(-1) == labels
    by_tier = {
        name: {"n_scenes": int(mask.sum()), "accuracy": float(accuracy[mask].mean()),
               "class_brier": errors[mask].mean(0).tolist()}
        for k, name in ((1, "moderate"), (2, "severe"))
        if (mask := tiers == k).any()
    }
    return {
        "accuracy": float(accuracy.mean()),
        "brier": float(errors.mean()),
        "nll": metrics.nll(prob.reshape(-1, len(labels)), np.tile(labels, len(prob))),
        "worst_class_brier": float(errors.mean(0).max()),
        "by_tier": by_tier,
        "injection_response": {
            name: float((prob[:, k, k] - prob[:, 0, k]).mean())
            for k, name in ((1, "cdm"), (2, "axion"))
        },
        "smooth_false_positive_rate": float((prob[:, 0, :].argmax(1) != 0).mean()),
        "roc_at_half_recovery": {
            "any_substructure": recovery_at_half_sensitivity(1 - prob[:, 0, 0], (1 - prob[:, 1:, 0]).ravel()),
            "cdm": recovery_at_half_sensitivity(prob[:, 0, 1], prob[:, 1, 1]),
            "axion": recovery_at_half_sensitivity(prob[:, 0, 2], prob[:, 2, 2]),
        },
    }, errors, accuracy


def changed_paint(paint, prior, key):
    """Double one instrument parameter up to the training ceiling."""
    upper = prior[key + "_log_uniform"][1]
    return {**paint, key: np.minimum(2 * paint[key], upper)}


def compare(data: Path, pair: Path, banks: Path | None = None):
    import torch
    import yaml

    from lenser import s3_stream as S, s3_train as T
    from lenser.train import predict_logits
    from p5_predict import load_frozen

    cfg = yaml.safe_load(teacher.committed_file(PAIR_COMMIT, PAIR_CONFIG))
    recipe = teacher.pinned_recipe(cfg)
    manifests = json.loads(teacher.committed_file(*teacher.BANK_RECORD))["merged"]
    bank_dir = teacher.verified_bank_folder(data, "bank", manifests["bank_val"])
    fg_dir = teacher.verified_bank_folder(data, "fg", manifests["fg_val"])
    bank = T.Bank.from_folder(bank_dir, fg_folder=fg_dir, verify=True)
    if len(bank) != teacher.N_LENSES or not np.array_equal(bank.index, np.arange(len(bank))):
        raise ValueError("validation bank row order differs from historical selection")
    source_record = cfg["sources"]["val_record"]
    source_bytes = teacher.committed_file(PAIR_COMMIT, source_record)
    if (ROOT / source_record).read_bytes() != source_bytes:
        raise ValueError("validation source record differs from run")
    source_ref = json.loads(source_bytes)["results"]
    pool = train.load_pool(data / "sources/val_v1.npz", ROOT / source_record, "cpu", half=False)
    source_ids = np.asarray(pool["ident"])
    if len(source_ids) != teacher.N_COSMOS or not np.array_equal(source_ids, source_ref["ident"]):
        raise ValueError("validation source order differs from historical selection")

    teacher_rows = teacher.validation_rows(cfg, recipe, len(bank), len(source_ids))
    teacher.check_replay(teacher_rows)
    validation = cfg["validation"]
    selected = student_selection(cfg, recipe, bank, len(source_ids), validation["seed"], validation["n_images"])
    gap_rows = student_selection(cfg, recipe, bank, len(source_ids), validation["seed"] + 1,
                                 cfg["pilot"]["n_gap_images"])
    used_lenses, used_sources = teacher.used_ids(np.concatenate([teacher_rows, selected, gap_rows]))
    rng = np.random.default_rng(SEED)
    lenses = rng.permutation(np.setdiff1d(bank.index, used_lenses))
    sources = rng.permutation(np.setdiff1d(np.arange(len(source_ids)), used_sources))
    if not len(lenses) or len(sources) < len(lenses):
        raise ValueError("insufficient unused validation lens/source pairs")
    sources = sources[:len(lenses)]

    scaler = T.CondScaler.from_prior(cfg["prior"], recipe)
    threshold_views = S.draw_paint(np.random.default_rng(1), np.zeros(20000, bool), cfg["prior"], recipe, 1)
    tier_cut = float(np.median(T.degradation(threshold_views, recipe)))
    students, references = {}, {}
    candidates = {"teacher_off": (pair, 15000), "teacher_on": (pair, 15000)}
    if banks is not None:
        candidates = {"teacher_off": (pair, 15000), "small": (banks, 5000), "large": (banks, 30000)}
    for arm, (parent, size) in candidates.items():
        treatment = "teacher_on" if arm == "teacher_on" else "teacher_off"
        folder = parent / f"student_n{size}_s0_{treatment}"
        record_path = folder / "results.json"
        doc = json.loads(record_path.read_text())
        record = doc["results"]
        expected_cfg, _, _ = train.apply_ablation(cfg, "teacher_off" if treatment == "teacher_off" else None)
        prov = doc["provenance"]
        if (prov["git_dirty"] or prov["git_commit"] != PAIR_COMMIT or prov["config"]["cfg"] != expected_cfg
                or record["steps"] != cfg["train"]["steps"] or record["seed"] != 0 or record["n_lenses"] != size
                or record["history"][-1]["step"] != record["steps"] or record["bad_steps"]
                or record["skipped_steps"] or record["stage"] != "student"
                or record["fingerprint"]["bank_manifests"] != manifests
                or not np.allclose(record["cond_scaler"]["mean"], scaler.mean, atol=1e-12, rtol=0)
                or not np.allclose(record["cond_scaler"]["std"], scaler.std, atol=1e-12, rtol=0)
                or not np.isclose(record["tier_cut"], tier_cut, atol=1e-12, rtol=0)):
            raise ValueError(f"unexpected training provenance for {arm}")
        model = T.FiLMResNet18(pretrained=False)
        model.load_state_dict(torch.load(folder / "student.pt", map_location="cpu", weights_only=True)["state"])
        if train.sha_state(model) != record["model_sha256"]:
            raise ValueError(f"model digest mismatch for {arm}")
        students[arm] = model.eval()
        references[arm] = {"training_sha256": file_sha256(record_path), "state_sha256": record["model_sha256"],
                           "best_step": record["best_step"]}

        if banks is not None:
            gap = record["memorisation"]
            observed = gap["seen_accuracy"] - gap["unseen_accuracy"]
            if observed != gap["gap"] or gap["bar"] != 0.01 or record["ablation"] != treatment:
                raise ValueError("invalid pilot diagnostic")
            references[arm].update(n_lenses=size, memorisation=gap, passes_gap=observed <= gap["bar"],
                                   validation=record["val_final"])

    frozen = seal.require_stage2(ROOT)
    baseline_paths = {
        "m0": seal.frozen_model_path(M0, {"frozen_models": frozen["stage1"]}, ROOT),
        "m5": seal.stage2_model_path(M5, {"stage2_models": frozen["stage2"]}, ROOT),
    }
    baselines = {}
    for name, path in (baseline_paths.items() if banks is None else []):
        model, mean, std, _ = load_frozen(path, "cpu")
        baselines[name] = model, mean, std
        references[name] = {"path": path.relative_to(ROOT).as_posix(), "sha256": file_sha256(path)}

    paint = S.draw_paint(rng, np.zeros(len(lenses), bool), cfg["prior"], recipe, len(source_ids))
    paint["family"][:] = teacher.REAL
    paint["galaxy"] = sources
    tiers = T.tier_of(paint, recipe, tier_cut)
    def render(view):
        outputs = {name: [] for name in (*students, *baselines)}
        noise = torch.Generator(device="cpu").manual_seed(SEED)
        for start in range(0, len(lenses), teacher.SCENES_PER_BATCH):
            idx = slice(start, start + teacher.SCENES_PER_BATCH)
            rows = lenses[idx]
            conditions = {key: value[idx] for key, value in view.items()}
            same_noise = noise.get_state()
            imgs = []
            for k in teacher.LABELS:
                noise.set_state(same_noise)
                beta, analytic = bank.maps(rows, np.full(len(rows), k), "cpu")
                imgs.append(S.paint(beta, conditions, pool, recipe, bank.num_pix, noise,
                                    cfg["batch"]["supersampling"], analytic=analytic))
            counts = torch.stack(imgs, dim=1).flatten(0, 1)
            sigma = T.background_sigma(conditions, recipe, bank.num_pix)
            x = T.whiten(counts, np.repeat(sigma, 3)).unsqueeze(1).float()
            cond = torch.as_tensor(np.repeat(scaler(S.condition_vector(conditions, recipe)), 3, axis=0))
            if baselines:
                legacy_x = np.asarray([minmax(image) for image in counts.numpy()], dtype=np.float16)
            if not torch.isfinite(x).all():
                raise ValueError(f"nonfinite painted development batch at {start}")
            for name, model in students.items():
                z = T.predict(model, x, cond, amp=False)
                outputs[name].append(metrics.softmax(z).reshape(len(rows), 3, 3))
            for name, (model, mean, std) in baselines.items():
                z = predict_logits(model, legacy_x, mean, std, "cpu")
                outputs[name].append(metrics.softmax(z).reshape(len(rows), 3, 3))

        return {name: np.concatenate(parts) for name, parts in outputs.items()}

    outputs = render(paint)
    changes = {}
    if banks is not None:
        for key in ("psf_fwhm", "background_rms"):
            view = changed_paint(paint, cfg["prior"], key)
            changed = render(view)
            changes[key] = {}
            for name, prob in changed.items():
                delta = prob - outputs[name]
                changes[key][name] = {
                    "mean_total_variation": float(np.abs(delta).sum(-1).mean() / 2),
                    "class_flip_rate": float((prob.argmax(-1) != outputs[name].argmax(-1)).mean()),
                    "scores_original_tiers": score(prob, tiers)[0],
                }
    summary, losses, correct = {}, {}, {}
    for name, parts in outputs.items():
        summary[name], losses[name], correct[name] = score(parts, tiers)
    paired = {}
    for name in sorted(set(outputs) - {"teacher_off"}):
        error_delta = (losses["teacher_off"] - losses[name]).mean(1)
        accuracy_delta = (correct["teacher_off"].astype(float) - correct[name]).mean(1)
        paired[name] = {key: stats.bootstrap_ci(lambda idx: delta[idx].mean(), len(lenses), seed=SEED)
                        for key, delta in (("brier", error_delta), ("accuracy", accuracy_delta))}
    return {"scope": "development only, real COSMOS stamps, shifted simulated triplets, one seed per model",
            "model_inputs": references, "bank_manifests": manifests, "source_sha256": source_ref["npz_sha256"],
            "scene_lens_ids": lenses.tolist(), "scene_cosmos_ids": source_ids[sources].tolist(),
            "instrument_changes": changes, "scene_tiers": tiers.tolist(), "scores": summary, "teacher_off_minus_comparator": paired}


def main():
    import torch

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--pair", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--banks", type=Path, help="compare small and large teacher-off banks against medium")
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f"{args.out} already exists")
    prov = provenance.collect(seed=SEED, config={"bank_comparison": args.banks is not None, "pair_commit": PAIR_COMMIT, "pair_config": PAIR_CONFIG,
                              "device": "cpu", "torch_threads": teacher.TORCH_THREADS},
                              dataset_version="Stage 3 val bank v2 and COSMOS bucket 7 (development)",
                              entry_point=__file__, repo_root=ROOT)
    if prov["git_dirty"]:
        parser.error("use a clean checkout")
    torch.set_num_threads(teacher.TORCH_THREADS)
    torch.set_num_interop_threads(1)
    write_results(args.out, results=compare(args.data, args.pair, args.banks), provenance=prov)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
