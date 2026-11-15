"""Training and prediction for the P3 baselines (decision D-030).

Plain PyTorch, no framework, so every step can be read and explained:
- data stay in memory as float16 numpy arrays; each batch is converted to float32, standardised with the
  TRAINING set's mean and std, and (training only) given a random symmetry of the square: one of 8
  rotations by 90 degrees and reflections. Lensing images have no preferred orientation, so this is a
  standard, label-preserving augmentation (it is not one of the P6 "fixes", which target realism shifts);
- optimiser and learning-rate schedule are chosen in the config:
    optimizer "adamw" (decoupled weight decay) or "adam" (weight decay added to the gradient, "L2");
    schedule "warmup_cosine" (linear warm-up, then cosine decay) or "onecycle" (torch OneCycleLR with its
    default settings: the rate ramps up for the first 30% of training, then decays; Adam's beta1 is cycled
    too). "adam" + "onecycle" is the recipe of the upstream DeepLense domain-adaptation project;
  `decay_norm_and_bias: false` leaves normalisation weights and biases out of weight decay (decaying them
  only fights the normalisation layers); cross-entropy loss;
- mixed precision (AMP) on CUDA only;
- after every epoch the validation NLL is computed; the weights of the epoch with the lowest validation
  NLL are kept (model selection uses validation data only, never test data).
"""

from __future__ import annotations

import copy
import math
import time
from dataclasses import asdict, dataclass

import numpy as np


@dataclass(frozen=True)
class TrainConfig:
    epochs: int = 30
    batch_size: int = 128
    lr: float = 1e-3
    weight_decay: float = 0.05
    warmup_epochs: int = 1
    augment: bool = True
    amp: bool = True
    eval_batch_size: int = 512
    optimizer: str = "adamw"            # "adamw" | "adam"
    schedule: str = "warmup_cosine"     # "warmup_cosine" | "onecycle"
    decay_norm_and_bias: bool = True    # False: no weight decay on 1-D parameters (norm layers, biases)
    patience: int | None = None         # stop after this many epochs without a better validation NLL

    def __post_init__(self):
        if self.optimizer not in ("adamw", "adam"):
            raise ValueError(f"unknown optimizer {self.optimizer!r}")
        if self.schedule not in ("warmup_cosine", "onecycle"):
            raise ValueError(f"unknown schedule {self.schedule!r}")

    def to_dict(self) -> dict:
        return asdict(self)


def pick_device(prefer: str = "auto"):
    import torch

    if prefer != "auto":
        return torch.device(prefer)
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def dihedral(x, k: "torch.Tensor"):
    """Apply symmetry k in 0..7 to each image of a (B, 1, H, W) batch: rotate by 90*(k % 4), flip if k >= 4."""
    import torch

    out = x.clone()
    for g in range(8):
        m = k == g
        if m.any():
            y = torch.rot90(x[m], g % 4, dims=(2, 3))
            out[m] = torch.flip(y, dims=(3,)) if g >= 4 else y
    return out


def _batches(n: int, size: int, order=None):
    idx = np.arange(n) if order is None else order
    for s in range(0, n, size):
        yield idx[s:s + size]


def _to_tensor(X: np.ndarray, idx: np.ndarray, mean: float, std: float, device):
    import torch

    xb = torch.from_numpy(X[idx].astype(np.float32)).unsqueeze(1)
    return ((xb - mean) / std).to(device, non_blocking=True)


def predict_logits(model, X: np.ndarray, mean: float, std: float, device, batch_size: int = 512) -> np.ndarray:
    import torch

    model.eval()
    outs = []
    with torch.no_grad():
        for idx in _batches(len(X), batch_size):
            outs.append(model(_to_tensor(X, idx, mean, std, device)).float().cpu().numpy())
    return np.concatenate(outs) if outs else np.zeros((0, 3), dtype=np.float32)


def lr_at(step: int, total: int, warmup: int, base: float) -> float:
    if step < warmup:
        return base * (step + 1) / warmup
    progress = (step - warmup) / max(1, total - warmup)
    return base * 0.5 * (1.0 + math.cos(math.pi * min(1.0, progress)))


def param_groups(model, weight_decay: float, decay_norm_and_bias: bool) -> list[dict]:
    """Parameters split into a decayed and a non-decayed group. 1-D tensors are biases and the scale/shift
    of normalisation layers."""
    if decay_norm_and_bias:
        return [{"params": [p for p in model.parameters() if p.requires_grad], "weight_decay": weight_decay}]
    decay = [p for p in model.parameters() if p.requires_grad and p.ndim > 1]
    no_decay = [p for p in model.parameters() if p.requires_grad and p.ndim <= 1]
    return [{"params": decay, "weight_decay": weight_decay}, {"params": no_decay, "weight_decay": 0.0}]


def train_model(model, X_train, y_train, X_val, y_val, cfg: TrainConfig, seed: int, device, log=print) -> dict:
    """Train in place; on return the model holds the best-validation-NLL weights. Returns the history."""
    import torch
    import torch.nn.functional as F

    from lenser import metrics

    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    mean = float(X_train.astype(np.float32).mean())
    std = float(X_train.astype(np.float32).std()) or 1.0
    model.to(device)
    groups = param_groups(model, cfg.weight_decay, cfg.decay_norm_and_bias)
    opt = (torch.optim.AdamW if cfg.optimizer == "adamw" else torch.optim.Adam)(groups, lr=cfg.lr)
    use_amp = cfg.amp and device.type == "cuda"
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)
    steps_per_epoch = math.ceil(len(X_train) / cfg.batch_size)
    total, warm = cfg.epochs * steps_per_epoch, cfg.warmup_epochs * steps_per_epoch
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=cfg.lr, total_steps=total) if cfg.schedule == "onecycle" else None
    yt = torch.from_numpy(y_train)
    history, best = [], {"val_nll": float("inf"), "epoch": -1, "state": None}
    step = 0
    for epoch in range(cfg.epochs):
        model.train()
        t0, loss_sum, n_seen = time.time(), 0.0, 0
        for idx in _batches(len(X_train), cfg.batch_size, rng.permutation(len(X_train))):
            if sched is None:
                for g in opt.param_groups:
                    g["lr"] = lr_at(step, total, warm, cfg.lr)
            xb = _to_tensor(X_train, idx, mean, std, device)
            yb = yt[idx].to(device)
            if cfg.augment:
                xb = dihedral(xb, torch.from_numpy(rng.integers(0, 8, len(idx))).to(device))
            with torch.autocast(device_type="cuda", dtype=torch.float16, enabled=use_amp):
                loss = F.cross_entropy(model(xb), yb)
            opt.zero_grad(set_to_none=True)
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            if sched is not None:
                sched.step()
            loss_sum += float(loss.detach()) * len(idx)
            n_seen += len(idx)
            step += 1
        probs = metrics.softmax(predict_logits(model, X_val, mean, std, device, cfg.eval_batch_size))
        if not np.isfinite(loss_sum):
            raise FloatingPointError(f"training loss is not finite in epoch {epoch}")
        rec = {"epoch": epoch, "train_loss": loss_sum / max(n_seen, 1), "val_nll": metrics.nll(probs, y_val),
               "val_accuracy": metrics.accuracy(probs, y_val), "seconds": time.time() - t0}
        history.append(rec)
        log(f"epoch {epoch}: train_loss={rec['train_loss']:.4f} val_nll={rec['val_nll']:.4f} "
            f"val_acc={rec['val_accuracy']:.4f} ({rec['seconds']:.0f}s)")
        if rec["val_nll"] < best["val_nll"]:
            best = {"val_nll": rec["val_nll"], "epoch": epoch, "state": copy.deepcopy(model.state_dict())}
        elif cfg.patience is not None and epoch - best["epoch"] >= cfg.patience:
            log(f"no better validation NLL for {cfg.patience} epochs; stopping")
            break
    model.load_state_dict(best["state"])
    return {"history": history, "best_epoch": best["epoch"], "input_mean": mean, "input_std": std}
