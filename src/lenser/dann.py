"""P6 fix 4: domain-adversarial training (DANN, Ganin et al.), exactly as registered in configs/p6_fixes_v1.yaml
`dann` (D-078, D-084; job settings D-120).

The idea in plain words: besides the usual classifier, a small "domain head" tries to tell from the network's
features whether an image comes from the labelled training simulation (source) or from the unlabelled realistic
images (target). Between the features and the domain head sits a gradient-reversal layer: on the way forward it
does nothing, on the way back it flips the sign of the gradient (times lambda). So the domain head learns to tell
the domains apart while the feature extractor learns to make that impossible, i.e. to produce features that look
the same for both domains. The class labels of the target are never used.

Registered settings, one by one:
- model resnet18_pt (lenser.models), its final recipe: AdamW lr 3e-4, weight decay 0.05 without decay on 1-D
  parameters, 2 warm-up epochs then cosine, 50 epochs, AMP on CUDA, the 8 square symmetries on every batch;
- an epoch = one shuffled pass over the source training images, 128 per step; each step also takes 128 target
  images from a target order that is reshuffled whenever it is used up;
- source and target batches go through the feature extractor together (256 images; batch-norm statistics are
  computed on the mixed batch);
- domain head 512 -> 1024 -> 1024 -> 1 with ReLU, binary cross-entropy (source 0, target 1); its parameters join
  the model's AdamW groups (same learning rate, schedule and decay rule);
- loss = CE(source) + BCE(domain); lambda only scales the reversed gradient:
  lambda_p = 2 / (1 + exp(-gamma p)) - 1, gamma 10, p = step / total steps;
- kept weights: the epoch with the lowest R0-validation NLL among epochs that END at p >= 0.5;
- target images are standardised with the SOURCE training mean and std, the same numbers stored with the model
  and used at test time (per-domain standardisation would be a different fix).
"""

from __future__ import annotations

import copy
import math
import time
from dataclasses import asdict, dataclass

import numpy as np


@dataclass(frozen=True)
class DannConfig:
    epochs: int = 50
    batch_size: int = 128
    lr: float = 3.0e-4
    weight_decay: float = 0.05
    warmup_epochs: int = 2
    decay_norm_and_bias: bool = False
    augment: bool = True
    amp: bool = True
    eval_batch_size: int = 512
    head_layers: tuple = (512, 1024, 1024, 1)
    gamma: float = 10.0
    min_progress: float = 0.5

    def to_dict(self) -> dict:
        d = asdict(self)
        d["head_layers"] = list(self.head_layers)
        return d


def grl_lambda(p: float, gamma: float = 10.0) -> float:
    """Ganin's schedule: 0 at the start, rising smoothly towards 1."""
    return 2.0 / (1.0 + math.exp(-gamma * p)) - 1.0


_GRAD_REVERSE = None


def _grad_reverse():
    """The autograd Function, defined once (torch is imported lazily, so not at module import)."""
    global _GRAD_REVERSE
    if _GRAD_REVERSE is None:
        import torch

        class GradReverse(torch.autograd.Function):
            @staticmethod
            def forward(ctx, x, lam):
                ctx.lam = float(lam)
                return x.view_as(x)

            @staticmethod
            def backward(ctx, g):
                return -ctx.lam * g, None

        _GRAD_REVERSE = GradReverse
    return _GRAD_REVERSE


def grad_reverse(x, lam: float):
    """Identity forward; gradient times -lam backward."""
    return _grad_reverse().apply(x, lam)


def domain_head(layers=(512, 1024, 1024, 1)):
    import torch.nn as nn

    mods = []
    for i, (a, b) in enumerate(zip(layers[:-1], layers[1:])):
        mods.append(nn.Linear(a, b))
        if i < len(layers) - 2:
            mods.append(nn.ReLU())
    return nn.Sequential(*mods)


def resnet_features(model, x):
    """The 512-d pooled features of a torchvision ResNet (everything before `fc`)."""
    import torch

    m = model
    x = m.maxpool(m.relu(m.bn1(m.conv1(x))))
    x = m.layer4(m.layer3(m.layer2(m.layer1(x))))
    return torch.flatten(m.avgpool(x), 1)


def target_indices(n_per_class: int, n_classes: int, lo: int, hi: int) -> np.ndarray:
    """Rows of the canonical (class-major) target array with per-class index in [lo, hi). Selects by position only:
    the target's labels are never read."""
    return np.concatenate([c * n_per_class + np.arange(lo, hi) for c in range(n_classes)])


def train_dann(model, X_src, y_src, X_tgt, X_val, y_val, X_diag, cfg: DannConfig, seed: int, device,
               log=print) -> dict:
    """Train in place; on return the model holds the kept weights. Returns the history and the head's state."""
    import torch
    import torch.nn.functional as F

    from lenser import metrics
    from lenser.train import _batches, _to_tensor, dihedral, lr_at, param_groups, predict_logits

    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    rng_t = np.random.default_rng([seed, 1])          # the target order: its own stream
    mean = float(X_src.astype(np.float32).mean())
    std = float(X_src.astype(np.float32).std()) or 1.0
    model.to(device)
    head = domain_head(cfg.head_layers).to(device)
    groups = param_groups(model, cfg.weight_decay, cfg.decay_norm_and_bias)
    hg = param_groups(head, cfg.weight_decay, cfg.decay_norm_and_bias)
    for g, h in zip(groups, hg):                       # same decay rule; the head joins the model's groups
        g["params"] = list(g["params"]) + list(h["params"])
    opt = torch.optim.AdamW(groups, lr=cfg.lr)
    use_amp = cfg.amp and device.type == "cuda"
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)
    steps_per_epoch = math.ceil(len(X_src) / cfg.batch_size)
    total, warm = cfg.epochs * steps_per_epoch, cfg.warmup_epochs * steps_per_epoch
    yt = torch.from_numpy(y_src)
    t_order, t_pos = rng_t.permutation(len(X_tgt)), 0
    history, best = [], {"val_nll": float("inf"), "epoch": -1, "state": None}
    step = 0
    for epoch in range(cfg.epochs):
        model.train(); head.train()
        t0, sums, n_seen = time.time(), {"ce": 0.0, "dom": 0.0, "dom_acc": 0.0}, 0
        for idx in _batches(len(X_src), cfg.batch_size, rng.permutation(len(X_src))):
            for g in opt.param_groups:
                g["lr"] = lr_at(step, total, warm, cfg.lr)
            lam = grl_lambda(step / total, cfg.gamma)
            if t_pos + cfg.batch_size > len(t_order):     # used up (fewer than a batch left, dropped): reshuffle
                t_order, t_pos = rng_t.permutation(len(X_tgt)), 0
            tidx = t_order[t_pos:t_pos + cfg.batch_size]
            t_pos += cfg.batch_size
            xs, xt = _to_tensor(X_src, idx, mean, std, device), _to_tensor(X_tgt, tidx, mean, std, device)
            x = torch.cat([xs, xt])
            if cfg.augment:
                x = dihedral(x, torch.from_numpy(rng.integers(0, 8, len(x))).to(device))
            d = torch.cat([torch.zeros(len(idx)), torch.ones(len(tidx))]).to(device)
            with torch.autocast(device_type="cuda", dtype=torch.float16, enabled=use_amp):
                feat = resnet_features(model, x)
                ce = F.cross_entropy(model.fc(feat[:len(idx)]), yt[idx].to(device))
                dl = head(grad_reverse(feat, lam)).squeeze(1)
                dom = F.binary_cross_entropy_with_logits(dl.float(), d)
                loss = ce + dom
            opt.zero_grad(set_to_none=True)
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            n = len(idx)
            sums["ce"] += float(ce.detach()) * n
            sums["dom"] += float(dom.detach()) * n
            sums["dom_acc"] += float(((dl.detach() > 0).float() == d).float().mean()) * n
            n_seen += n
            step += 1
        if not all(np.isfinite(v) for v in sums.values()):
            raise FloatingPointError(f"DANN loss is not finite in epoch {epoch}")
        probs = metrics.softmax(predict_logits(model, X_val, mean, std, device, cfg.eval_batch_size))
        p_end = step / total
        rec = {"epoch": epoch, "progress_at_end": p_end, "lambda_at_end": grl_lambda(p_end, cfg.gamma),
               "train_ce": sums["ce"] / n_seen, "train_domain_bce": sums["dom"] / n_seen,
               "train_domain_accuracy": sums["dom_acc"] / n_seen,
               "val_nll": metrics.nll(probs, y_val), "val_accuracy": metrics.accuracy(probs, y_val),
               "diagnostic": label_free_diagnostic(model, head, X_val, X_diag, mean, std, device, cfg.eval_batch_size),
               "seconds": time.time() - t0}
        history.append(rec)
        if epoch == 0:
            log(f"projected training time for this seed: {rec['seconds'] * cfg.epochs / 3600:.2f} h")
        log(f"epoch {epoch}: ce={rec['train_ce']:.4f} dom={rec['train_domain_bce']:.4f} "
            f"dom_acc={rec['train_domain_accuracy']:.3f} val_nll={rec['val_nll']:.4f} "
            f"val_acc={rec['val_accuracy']:.4f} lam={rec['lambda_at_end']:.3f} ({rec['seconds']:.0f}s)")
        if p_end >= cfg.min_progress - 1e-12 and rec["val_nll"] < best["val_nll"]:
            best = {"val_nll": rec["val_nll"], "epoch": epoch, "state": copy.deepcopy(model.state_dict()),
                    "head": copy.deepcopy(head.state_dict())}
    if best["state"] is None:
        raise RuntimeError("no epoch reached the registered minimum progress")
    model.load_state_dict(best["state"])
    return {"history": history, "best_epoch": best["epoch"], "input_mean": mean, "input_std": std,
            "head_state": best["head"]}


def label_free_diagnostic(model, head, X_src_val, X_diag, mean, std, device, batch_size=512) -> dict:
    """On the held-out target images (no labels read): the share of each predicted class and the mean confidence,
    and how well the domain head separates them from the source validation images (accuracy at 0)."""
    import torch

    from lenser import metrics
    from lenser.train import _batches, _to_tensor, predict_logits

    pt = metrics.softmax(predict_logits(model, X_diag, mean, std, device, batch_size))
    model.eval(); head.eval()

    def dom(X):
        out = []
        with torch.no_grad():
            for idx in _batches(len(X), batch_size):
                out.append(head(resnet_features(model, _to_tensor(X, idx, mean, std, device))).float().squeeze(1).cpu().numpy())
        return np.concatenate(out)

    ds, dt = dom(X_src_val), dom(X_diag)
    return {"target_predicted_shares": np.bincount(pt.argmax(1), minlength=pt.shape[1]).astype(float).__truediv__(len(pt)).tolist(),
            "target_mean_confidence": float(pt.max(1).mean()),
            "domain_accuracy_val_vs_target": float(((ds <= 0).sum() + (dt > 0).sum()) / (len(ds) + len(dt)))}


# ------------------------------------------------------------------ the job (chunks = seeds; resumable)


def load_target(cfg: dict, repo, search_roots: list, log=print) -> dict:
    """Find the attached target file, check it against the committed render record (file SHA-256) and the hashes
    recorded before the tag, and return the training and diagnostic images. The labels in the file are not read."""
    from pathlib import Path

    from lenser.data import digest
    from lenser.hashing import file_sha256
    from lenser.results_io import read_results

    tc = cfg["target"]
    found = [p for r in search_roots if Path(r).exists() for p in Path(r).rglob(tc["file"])]
    if len(found) != 1:
        raise SystemExit(f"expected exactly one {tc['file']} under {search_roots}, found {[str(p) for p in found]}")
    path = found[0]
    rec = read_results(Path(repo) / tc["render_record"])["results"]["sets"][tc["set"]]
    sha = file_sha256(path)
    if sha != rec["sha256"]:
        raise SystemExit(f"{path}: SHA-256 {sha[:16]} differs from the render record {rec['sha256'][:16]}")
    recorded = read_results(Path(repo) / tc["expected_hashes"])["results"]["splits"][tc["set"]]
    with np.load(path) as z:
        hashes = [str(h) for h in z["hashes"]]
        if hashes != recorded["hashes"] or digest(hashes) != recorded["digest"]:
            raise SystemExit(f"{path}: image hashes differ from the record in {tc['expected_hashes']}")
        X = z["images"]
    n, k = int(tc["n_per_class"]), int(tc["n_classes"])
    if len(X) != n * k:
        raise SystemExit(f"{path}: {len(X)} images, expected {n * k}")
    tr = target_indices(n, k, 0, int(tc["train_n_per_class"]))
    dg = target_indices(n, k, int(tc["train_n_per_class"]), n)
    log(f"target {path.name}: verified ({sha[:16]}), {len(tr)} training and {len(dg)} diagnostic images")
    return {"train": X[tr], "diagnostic": X[dg], "hashes_train": [hashes[i] for i in tr],
            "hashes_diagnostic": [hashes[i] for i in dg], "sha256": sha, "path": str(path)}


def run_dann_job(config_path: str, repo, out, entry_point, target_roots: list, restore_from=None,
                 allow_dirty: bool = False, device: str = "auto", log=print, only: list[str] | None = None):
    """Train every seed of the config (one chunk each), then write <out>/results.json (as lenser.baselines.run_job)."""
    import platform
    from pathlib import Path

    import yaml

    from lenser import metrics, provenance
    from lenser.baselines import _restore, _timm_version, prepare_sim, time_left_for_chunk
    from lenser.checkpoint import ChunkCheckpoint, make_stamp
    from lenser.hashing import assert_disjoint, file_sha256
    from lenser.models import build_model, n_parameters, state_sha256
    from lenser.results_io import write_results
    from lenser.train import pick_device, predict_logits

    t_start = time.monotonic()
    repo, out = Path(repo), Path(out)
    cfg = yaml.safe_load((repo / config_path).read_text())
    src_cfg = yaml.safe_load((repo / cfg["source"]["config"]).read_text())
    out.mkdir(parents=True, exist_ok=True)
    sim_cfg = {"name": src_cfg["name"], "sim": {**src_cfg["sim"],
                                                "expected_hashes": str(repo / src_cfg["sim"]["expected_hashes"])}}
    tgt = load_target(cfg, repo, target_roots, log=log)
    data, info = prepare_sim(sim_cfg, log=log, keep_hashes=True)    # forks render workers: before torch is imported
    hashes = info.pop("hashes")
    import torch
    # registered leakage check dann_target_vs_val (and the training split too): no shared image content
    assert_disjoint({"source_train": hashes["train"], "source_val": hashes["val"],
                     "dann_target_train": tgt["hashes_train"], "dann_target_diagnostic": tgt["hashes_diagnostic"]})
    info.update({"target": {k: tgt[k] for k in ("sha256", "path")}, "target_n_train": len(tgt["train"]),
                 "target_n_diagnostic": len(tgt["diagnostic"]),
                 "leakage_dann_target_vs_val": "disjoint by content hash (source train, source val, target)"})
    dataset_version = f"{info['dataset_version']}+dann_target:{tgt['sha256'][:16]}"
    stamp = make_stamp(config_sha256=provenance.config_sha256(cfg), seed=int(cfg["seeds"][0]),
                       git_commit=provenance.git_commit(repo), worktree=provenance.worktree_fingerprint(repo),
                       dataset_version=dataset_version)
    ckpt = ChunkCheckpoint(out / "checkpoints", stamp)
    if restore_from is not None and Path(restore_from).exists():
        _restore(Path(restore_from), out, stamp, log=log)
    dev = pick_device(device)
    ids = [f"dann_{cfg['model']}__s{s}" for s in cfg["seeds"]]
    if only is not None and set(only) - set(ids):
        raise SystemExit(f"--only names chunks that are not in the config: {sorted(set(only) - set(ids))}")
    tc = DannConfig(**{**cfg["train"], "head_layers": tuple(cfg["train"]["head_layers"])})
    (Xtr, ytr), (Xva, yva) = data["train"], data["val"]
    chunk_seconds: list[float] = []
    for cid in [c for c in ckpt.pending(ids) if only is None or c in only]:
        if not time_left_for_chunk(time.monotonic() - t_start, chunk_seconds, float(cfg.get("max_seconds", 11 * 3600))):
            log("time budget reached; re-run with the previous output attached to resume")
            return None
        t_chunk = time.monotonic()
        seed = int(cid.split("__s")[1])
        log(f"--- {cfg['name']}: {cid} on {dev}")
        torch.manual_seed(seed)
        model = build_model(cfg["model"], pretrained=bool(cfg.get("pretrained", True)))
        init_hash = state_sha256(model)
        t0 = time.time()
        hist = train_dann(model, Xtr, ytr, tgt["train"], Xva, yva, tgt["diagnostic"], tc, seed, dev, log=log)
        train_seconds = time.time() - t0
        lv = predict_logits(model, Xva, hist["input_mean"], hist["input_std"], dev)
        ld = predict_logits(model, tgt["diagnostic"], hist["input_mean"], hist["input_std"], dev)
        (out / "logits").mkdir(parents=True, exist_ok=True)
        (out / "models").mkdir(parents=True, exist_ok=True)
        lp, mp = out / "logits" / f"{cid}.npz", out / "models" / f"{cid}.pt"
        np.savez_compressed(lp, val_logits=lv, val_labels=yva, target_diagnostic_logits=ld)
        torch.save({"state_dict": model.state_dict(), "model_name": cfg["model"], "input_mean": hist["input_mean"],
                    "input_std": hist["input_std"], "domain_head_state_dict": hist["head_state"]}, mp)
        ckpt.save(cid, {
            "model": cfg["model"], "fix": "fix4_dann", "seed": seed, "train_config": tc.to_dict(),
            "trained_on": {"device": str(dev), "platform": platform.platform(), "torch": torch.__version__,
                           "timm": _timm_version(),
                           **({"gpu": torch.cuda.get_device_name(0)} if dev.type == "cuda" else {})},
            "n_parameters": n_parameters(model), "init_state_sha256": init_hash,
            "final_state_sha256": state_sha256(model), "best_epoch": hist["best_epoch"], "history": hist["history"],
            "train_seconds": train_seconds, "input_mean": hist["input_mean"], "input_std": hist["input_std"],
            "val": metrics.summary(metrics.softmax(lv), yva),
            "files": {"logits": {"path": f"logits/{cid}.npz", "sha256": file_sha256(lp)},
                      "model": {"path": f"models/{cid}.pt", "sha256": file_sha256(mp)}}})
        chunk_seconds.append(time.monotonic() - t_chunk)
    missing = ckpt.pending(ids)
    if missing:
        log(f"session done; {len(missing)} chunk(s) still missing: {missing}; results.json not written")
        return None
    chunks = [ckpt.load(c) for c in ids]
    device_info = {"type": dev.type, "platform": platform.platform(),
                   **({"name": torch.cuda.get_device_name(0)} if dev.type == "cuda" else {})}
    prov = provenance.collect(seed=int(cfg["seeds"][0]), config=cfg, dataset_version=dataset_version,
                              entry_point=entry_point, repo_root=repo,
                              packages=(*provenance.DEFAULT_PACKAGES, "torchvision", "timm", "astropy"))
    path = write_results(out / "results.json", results={"data": info, "device": device_info, "chunks": chunks},
                         provenance=prov, allow_dirty=allow_dirty)
    log(f"wrote {path}")
    return path
