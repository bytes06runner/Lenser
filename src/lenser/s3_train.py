"""Stage-3 training of M7 on the GPU-painted triplet stream (D-160, D-161, D-162).

Pieces, each tested in tests/test_s3_train.py:

- `Bank`: a counterfactual triplet bank (lenser.sim.bank) in memory with each lens's exact-component parameters
  (bank.analytic_table) and, with line-of-sight haloes, its foreground displacement maps (a foreground bank).
  `Bank.maps` gives ray maps and those parameters for any (lens, class) pairs.
- `make_batch`: one training batch. A share `clean_share` of the images is the plain R0 recipe on plain-recipe lenses
  (bank r0 lenses); a share `paired_share` is counterfactual triplets: one lens painted as no_sub, cdm and axion with
  the same source, conditions AND noise realisation, so the three images differ only in substructure; the rest are
  single (lens, class) draws. Sources, conditions, shift and D4 come from lenser.s3_stream.draw_paint.
- Inputs the network sees (D-160 change 2):
    * `whiten`: counts divided by the known background noise of the image on the base grid (the instrument's
      background sigma, carried through the resampling to the base grid), then a fixed arcsinh stretch;
    * the condition vector (lenser.s3_stream.condition_vector), standardised with fixed constants computed once from
      the prior, with small Gaussian errors added in training (the plan's change 4: the network must not rely on
      exact metadata).
- `FiLMResNet18`: ResNet-18 (ImageNet weights, one input channel, as M0 and M5) whose four stages are modulated by
  the condition vector (FiLM: per-channel scale and shift from a small MLP; initialised to the identity, so training
  starts from the plain ResNet-18).
- Loss (D-160 change 4): per-image cross-entropy + Brier score, weighted by group-DRO weights over
  class x source family x condition tier (27 groups); weights follow lambda_g <- lambda_g exp(eta * EMA(loss_g)),
  renormalised and clipped to [0.25/G, 4/G] so a group with no information cannot take over.
- Privileged teacher (D-160 change 5): `teacher_view` is the noiseless, unblurred render of the same image (same lens,
  source, shift and D4) on the base grid at supersampling 4. A teacher network trained on such views gives, for each
  non-clean training image, target probabilities; the student loss there is (1 - alpha) [CE + Brier] + alpha
  KL(teacher || student), with no gradient to the teacher. Clean images get the label loss only.

Nothing here reads a sealed set or a v3 rung.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from lenser import gpu_render as G
from lenser import s3_stream as S

N_CLASSES = 3
N_COND = 6
TIERS = ("clean", "moderate", "severe")
N_GROUPS = N_CLASSES * len(S.SOURCE_FAMILIES) * len(TIERS)


# ----------------------------------------------------------------------------- the bank in memory

class Bank:
    """A loaded triplet bank plus analytic parameters, on the CPU (tensors are moved to the device per batch)."""

    def __init__(self, beta_smooth: np.ndarray, delta_cdm: np.ndarray, delta_axion: np.ndarray | None, table: dict,
                 r0: np.ndarray, base_pix: float, index: np.ndarray | None = None, fg: np.ndarray | None = None):
        """delta_axion None: delta_cdm is already the stacked (N, 2, 2, H, W) array (bank.load(stack_deltas=True)),
        used as it is, so a large bank is not copied a second time."""
        self.beta = torch.from_numpy(np.ascontiguousarray(beta_smooth, dtype=np.float32))
        delta = delta_cdm if delta_axion is None else np.stack([delta_cdm, delta_axion], 1)
        self.delta = torch.from_numpy(np.ascontiguousarray(delta, dtype=np.float16))
        self.macro = torch.from_numpy(table["macro"].astype(np.float32))
        kc, ka = table["cdm"].shape[1], table["axion"].shape[1]
        k = max(kc, ka)
        pm = np.zeros((len(beta_smooth), 3, k, 3), dtype=np.float32)        # class x point mass x (x, y, theta_E)
        pm[:, 1, :kc] = table["cdm"]
        pm[:, 2, :ka] = table["axion"]
        self.pm = torch.from_numpy(pm)
        self.r0 = np.asarray(r0, dtype=bool)
        self.base_pix = float(base_pix)
        self.num_pix = int(beta_smooth.shape[-1])
        self.index = np.arange(len(beta_smooth)) if index is None else np.asarray(index)
        # foreground displacement (lenser.sim.bank.foreground_map), float16; None = no line of sight anywhere
        self.fg = None if fg is None else torch.from_numpy(np.ascontiguousarray(fg, dtype=np.float16))

    def __len__(self) -> int:
        return self.beta.shape[0]

    @classmethod
    def _from_cache(cls, folder, fg_folder, verify: bool, limit: int | None, cache) -> "Bank":
        import fcntl
        import hashlib
        import json
        import warnings
        from pathlib import Path

        def manifest(f):
            return None if f is None else json.loads((Path(f) / "BANK.json").read_text())["files"]

        key = hashlib.sha256(json.dumps({"bank": manifest(folder), "fg": manifest(fg_folder), "limit": limit},
                                        sort_keys=True).encode()).hexdigest()[:16]
        root = Path(cache)
        root.mkdir(parents=True, exist_ok=True)
        d = root / key
        with open(root / f"{key}.lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if not (d / "DONE.json").exists():
                b = cls.from_folder(folder, fg_folder=fg_folder, verify=verify, limit=limit)
                d.mkdir(parents=True, exist_ok=True)
                for name in cls.ARRAYS:
                    t = getattr(b, name)
                    if t is not None:
                        np.save(d / f"{name}.npy", t.numpy())
                np.save(d / "r0.npy", b.r0)
                np.save(d / "index.npy", b.index)
                (d / "DONE.json").write_text(json.dumps({"base_pix": b.base_pix, "n": len(b)}))
                del b
            fcntl.flock(lock, fcntl.LOCK_UN)
        out = cls.__new__(cls)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message=".*not writable.*")    # read-only by design: never written
            for name in cls.ARRAYS:
                f = d / f"{name}.npy"
                setattr(out, name, torch.from_numpy(np.load(f, mmap_mode="r")) if f.exists() else None)
        out.r0 = np.load(d / "r0.npy")
        out.index = np.load(d / "index.npy")
        out.base_pix = float(json.loads((d / "DONE.json").read_text())["base_pix"])
        out.num_pix = int(out.beta.shape[-1])
        return out

    ARRAYS = ("beta", "delta", "macro", "pm", "fg")

    @classmethod
    def from_folder(cls, folder, fg_folder=None, verify: bool = True, limit: int | None = None,
                    cache=None) -> "Bank":
        """A triplet bank and (if the lenses have line-of-sight haloes) its foreground bank, which must have been
        built from the same spec (checked) and cover the same lenses.

        cache (a folder): the loaded arrays are written there once as .npy files and opened memory-mapped, so two
        training processes on one machine (one per GPU, D-162 "Two runs per session") read one copy of the bank
        from the page cache instead of holding one copy each. The first process builds the copy under a file lock;
        the second waits and opens it. The copy's name is a hash of the bank manifests and the limit, so another
        bank or size never reuses it."""
        if cache is not None:
            return cls._from_cache(folder, fg_folder, verify, limit, cache)
        from lenser.sim import bank as B

        b = B.load(folder, verify=verify, limit=limit, stack_deltas=True)
        n = len(b["index"]) if limit is None else min(int(limit), len(b["index"]))
        table = B.analytic_table(b["spec"], b["index"][:n])
        r0 = np.array([m["r0_lens"] for m in b["meta"][:n]], dtype=bool)
        fg = None
        if fg_folder is not None:
            f = B.load(fg_folder, verify=verify, limit=limit)
            same = {k: v for k, v in f["spec"].items() if k != "kind"}
            if same != b["spec"] or f["spec"].get("kind") != "foreground":
                raise ValueError("the foreground bank was built from another spec")
            if not np.array_equal(f["index"][:n], b["index"][:n]):
                raise ValueError("the foreground bank covers other lenses")
            fg = f["delta_fg"][:n]
        elif b["spec"]["settings"].get("pyhalo_los_normalization", 0) > 0 or \
                "pyhalo_los_normalization" in b["spec"].get("world", {}):
            raise ValueError("this bank has line-of-sight haloes: pass its foreground bank (fg_folder)")
        return cls(b["beta_smooth"][:n], b["delta"][:n], None, table, r0,
                   b["spec"]["settings"]["pix_scale"], b["index"][:n], fg=fg)

    def maps(self, lens: np.ndarray, label: np.ndarray, device, dtype=torch.float32):
        """(beta (B, 2, N, N), analytic {"macro", "pm"}) for lenses `lens` (bank rows) and classes `label`."""
        li = torch.as_tensor(lens, dtype=torch.long)
        lab = torch.as_tensor(label, dtype=torch.long)
        beta = self.beta[li].to(device, dtype)
        sub = lab > 0
        if bool(sub.any()):
            d = self.delta[li[sub], lab[sub] - 1].to(device, dtype)
            beta[sub.to(device)] = beta[sub.to(device)] - d
        an = {"macro": self.macro[li].to(device, dtype), "pm": self.pm[li, lab].to(device, dtype)}
        if self.fg is not None:
            an["fg"] = self.fg[li].to(device, dtype)
        return beta, an


# ----------------------------------------------------------------------------- inputs

def background_sigma(d: dict, recipe: S.Recipe, base_num_pix: int) -> np.ndarray:
    """Standard deviation (counts) of the background noise per base-grid pixel for each image: the instrument's
    background_rms x exposure, times the effect of resampling the instrument grid to the base grid
    (out = (base/p)^2 R img R^T, so the mean variance factor is ((base/p)^2 mean_i sum_a R_ia^2)^2)."""
    from lenser.sim.resample import fov_num_pix

    out = d["background_rms"] * d["exp_time"]
    factor = np.ones(len(out))
    for p in np.unique(d["pixel_scale"]):
        n = fov_num_pix(base_num_pix, recipe.pix_scale, float(p))
        if n == base_num_pix and abs(p - recipe.pix_scale) < 1e-12:
            continue
        R = G.bilinear_matrix(n, float(p), base_num_pix, recipe.pix_scale)
        factor[d["pixel_scale"] == p] = (recipe.pix_scale / float(p)) ** 2 * float((R ** 2).sum(1).mean())
    return out * factor


def fixed_sigma(recipe: S.Recipe) -> float:
    """One noise level for every image (ablation A, no condition information): the recipe's background level at the
    middle of its exposure range, in counts."""
    return float(recipe.background_rms * 10 ** np.mean(recipe.log10_exp_time_range))


def whiten(counts: torch.Tensor, sigma) -> torch.Tensor:
    """arcsinh(counts / sigma): about linear within a few noise sigmas, logarithmic for bright arcs."""
    s = torch.as_tensor(np.asarray(sigma, dtype=np.float64), device=counts.device, dtype=counts.dtype)
    return torch.asinh(counts / s.reshape(-1, 1, 1))


@dataclass(frozen=True)
class CondScaler:
    mean: tuple
    std: tuple

    @classmethod
    def from_prior(cls, prior: dict, recipe: S.Recipe, n: int = 20000, seed: int = 0) -> "CondScaler":
        d = S.draw_paint(np.random.default_rng(seed), np.zeros(n, bool), prior, recipe, 1)
        c = S.condition_vector(d, recipe).astype(np.float64)
        sd = c.std(0)
        return cls(tuple(c.mean(0).tolist()), tuple(np.where(sd > 1e-8, sd, 1.0).tolist()))

    def __call__(self, cond: np.ndarray) -> np.ndarray:
        return ((cond - np.array(self.mean)) / np.array(self.std)).astype(np.float32)


def tier_of(d: dict, recipe: S.Recipe, cut: float) -> np.ndarray:
    """0 clean, 1 moderate, 2 severe. Non-clean images are severe when their degradation score is above `cut` (the
    prior's median, fixed once): log PSF FWHM + log noise per unit area - 0.5 log exposure (larger = less
    information)."""
    tier = np.where(degradation(d, recipe) > cut, 2, 1)
    return np.where(d["clean"], 0, tier)


def degradation(d: dict, recipe: S.Recipe) -> np.ndarray:
    return (np.log(d["psf_fwhm"] / recipe.psf_fwhm) + np.log(d["background_rms"] / recipe.background_rms)
            + np.log(recipe.pix_scale / d["pixel_scale"]) - 0.5 * np.log(d["exp_time"] / 10 ** 3.25))


def group_of(label: np.ndarray, family: np.ndarray, tier: np.ndarray) -> np.ndarray:
    return (label * len(S.SOURCE_FAMILIES) + family) * len(TIERS) + tier


# ----------------------------------------------------------------------------- teacher view

def teacher_view(beta: torch.Tensor, d: dict, pool: dict | None, recipe: S.Recipe, base_num_pix: int,
                 analytic: dict, supersampling: int = 4) -> torch.Tensor:
    """Noiseless, unblurred flux (per unit time) on the base grid at `supersampling`, with the image's own lens
    shift and D4 transform: the privileged view x_c of D-160 change 5. Every observing condition (PSF, pixel grid,
    noise) is a garbling of it."""
    x, y = S.subpixel_positions(base_num_pix, recipe.pix_scale, supersampling, beta.device, beta.dtype)
    shift = torch.as_tensor(d["shift"], device=beta.device, dtype=beta.dtype)
    bx, by = S.interp_deflection(beta, recipe.pix_scale, x, y, shift, analytic)
    idx = np.arange(beta.shape[0])
    sb = S.source_sb(bx, by, d, idx, pool) * (recipe.pix_scale / supersampling) ** 2
    f = F.avg_pool2d(sb.unsqueeze(1), supersampling)[:, 0] * supersampling ** 2
    return S.d4(f, d["d4"])


def teacher_input(flux: torch.Tensor, recipe: S.Recipe) -> torch.Tensor:
    """Fixed stretch for the teacher: arcsinh of flux in units of the recipe's background noise per pixel."""
    return torch.asinh(flux / recipe.background_rms)


# ----------------------------------------------------------------------------- batches

@dataclass(frozen=True)
class BatchSpec:
    batch_size: int = 128
    clean_share: float = 0.30
    paired_share: float = 0.36           # share of images that belong to triplets (rounded to a multiple of 3)
    supersampling: int = 4
    cond_jitter: float = 0.02            # Gaussian error (in standardised units) added to conditions in training
    known_noise: bool = True             # False (ablation A): divide by one fixed noise level, not each image's own

    def counts(self) -> tuple[int, int, int]:
        n_clean = int(round(self.clean_share * self.batch_size))
        n_trip = int(round(self.paired_share * self.batch_size / 3))
        n_single = self.batch_size - n_clean - 3 * n_trip
        if n_single < 0:
            raise ValueError("clean_share + paired_share exceed the batch")
        return n_clean, n_trip, n_single


def _take(d: dict, idx: np.ndarray) -> dict:
    return {k: v[idx] for k, v in d.items()}


def make_batch(bank: Bank, rng: np.random.Generator, gen: torch.Generator, prior: dict, recipe: S.Recipe,
               pool: dict | None, spec: BatchSpec, scaler: CondScaler, tier_cut: float, device,
               lenses: np.ndarray | None = None, train: bool = True, want_teacher: bool = False,
               paint_student: bool = True) -> dict:
    """One batch: inputs x (B, 1, N, N), conditions c (B, 6), labels y, groups g, flags; and, with want_teacher,
    the teacher inputs xt for the non-clean images (B, 1, N, N; zeros for clean ones). paint_student=False skips the
    observed images (x is then None): used to train the teacher.

    `lenses` restricts the bank rows used (bank-size pilot; validation subsets). Clean images use r0 lenses among
    them; the others use any of them."""
    allowed = np.arange(len(bank)) if lenses is None else np.asarray(lenses)
    r0_rows = allowed[bank.r0[allowed]]
    n_clean, n_trip, n_single = spec.counts()
    if len(r0_rows) == 0:
        n_single, n_clean = n_single + n_clean, 0
    lens = np.concatenate([rng.choice(r0_rows, n_clean) if n_clean else np.zeros(0, int),
                           rng.choice(allowed, n_single), np.repeat(rng.choice(allowed, n_trip), 3)])
    label = np.concatenate([rng.integers(0, N_CLASSES, n_clean + n_single), np.tile(np.arange(N_CLASSES), n_trip)])
    clean = np.zeros(len(lens), bool)
    clean[:n_clean] = True
    # paint-side draws: one per clean/single image and one per triplet, expanded to the triplet's three images
    slots = n_clean + n_single + n_trip
    slot_clean = np.zeros(slots, bool)
    slot_clean[:n_clean] = True
    ds = S.draw_paint(rng, slot_clean, prior, recipe, 0 if pool is None else len(pool["ident"]))
    expand = np.concatenate([np.arange(n_clean + n_single), np.repeat(np.arange(n_clean + n_single, slots), 3)])
    d = _take(ds, expand)
    N = bank.num_pix
    beta, an = bank.maps(lens, label, device)
    counts = torch.zeros((len(lens), N, N), device=device, dtype=beta.dtype)
    first = np.arange(n_clean + n_single)
    if paint_student and len(first):
        counts[first] = S.paint(beta[first], _take(d, first), pool, recipe, N, gen, spec.supersampling,
                                analytic={k: v[first] for k, v in an.items()})
    if paint_student and n_trip:
        state = gen.get_state()
        for c in range(N_CLASSES):
            ii = n_clean + n_single + 3 * np.arange(n_trip) + c
            gen.set_state(state)                                   # same noise realisation for the three classes
            counts[ii] = S.paint(beta[ii], _take(d, ii), pool, recipe, N, gen, spec.supersampling,
                                 analytic={k: v[ii] for k, v in an.items()})
    sigma = background_sigma(d, recipe, N) if spec.known_noise else np.full(len(lens), fixed_sigma(recipe))
    x = whiten(counts, sigma).unsqueeze(1)
    cond = scaler(S.condition_vector(d, recipe))
    if train and spec.cond_jitter > 0:
        cond = cond + rng.normal(0.0, spec.cond_jitter, cond.shape).astype(np.float32)
    tier = tier_of(d, recipe, tier_cut)
    out = {"x": x.float() if paint_student else None, "c": torch.as_tensor(cond, device=device), "y": torch.as_tensor(label, device=device),
           "g": torch.as_tensor(group_of(label, d["family"], tier), device=device), "clean": clean, "tier": tier,
           "family": d["family"], "lens": lens, "d": d}
    if want_teacher:
        xt = torch.zeros_like(x)
        nc = np.flatnonzero(~clean)
        if len(nc):
            ti = torch.as_tensor(nc, device=device)
            flux = teacher_view(beta[ti], _take(d, nc), pool, recipe, N, {k: v[ti] for k, v in an.items()},
                                spec.supersampling)
            xt[ti] = teacher_input(flux, recipe).unsqueeze(1)
        out["xt"] = xt.float()
    return out


# ----------------------------------------------------------------------------- networks

class FiLMResNet18(nn.Module):
    """ResNet-18 with FiLM conditioning after each of its four stages. n_cond = 0 gives the plain network (the
    teacher, and ablation A)."""

    def __init__(self, n_cond: int = N_COND, num_classes: int = N_CLASSES, pretrained: bool = True,
                 hidden: int = 64):
        super().__init__()
        from lenser.models import build_model

        self.net = build_model("resnet18_pt", num_classes=num_classes, pretrained=pretrained)
        self.n_cond = n_cond
        if n_cond:
            self.film = nn.ModuleList()
            for ch in (64, 128, 256, 512):
                mlp = nn.Sequential(nn.Linear(n_cond, hidden), nn.SiLU(), nn.Linear(hidden, 2 * ch))
                nn.init.zeros_(mlp[-1].weight)
                nn.init.zeros_(mlp[-1].bias)
                self.film.append(mlp)

    def features(self, x: torch.Tensor, c: torch.Tensor | None = None) -> torch.Tensor:
        n = self.net
        h = n.maxpool(n.relu(n.bn1(n.conv1(x))))
        for i, layer in enumerate((n.layer1, n.layer2, n.layer3, n.layer4)):
            h = layer(h)
            if self.n_cond:
                gamma, shift = self.film[i](c).chunk(2, dim=-1)
                h = h * (1 + gamma[..., None, None].to(h.dtype)) + shift[..., None, None].to(h.dtype)
        return torch.flatten(n.avgpool(h), 1)

    def forward(self, x: torch.Tensor, c: torch.Tensor | None = None) -> torch.Tensor:
        return self.net.fc(self.features(x, c))


# ----------------------------------------------------------------------------- losses

def label_loss(logits: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    """Per-image cross-entropy + Brier score (sum over classes of squared probability errors)."""
    logits = logits.float()
    p = logits.softmax(-1)
    brier = ((p - F.one_hot(y, logits.shape[-1]).float()) ** 2).sum(-1)
    return F.cross_entropy(logits, y, reduction="none") + brier


def distill_loss(logits: torch.Tensor, teacher_probs: torch.Tensor) -> torch.Tensor:
    """Per-image KL(teacher || student); the teacher is a fixed target (no gradient)."""
    t = teacher_probs.detach().float().clamp_min(1e-8)
    return (t * (t.log() - logits.float().log_softmax(-1))).sum(-1)


N_LENS_GROUPS = N_GROUPS + N_CLASSES * len(S.SOURCE_FAMILIES) * (len(TIERS) - 1)


def lens_groups(group: torch.Tensor, plain: np.ndarray) -> torch.Tensor:
    """Split shifted training groups by lens recipe. Keep all existing IDs for plain lenses."""
    mask = torch.as_tensor(plain, dtype=torch.bool, device=group.device)
    if mask.shape != group.shape:
        raise ValueError("expected a lens flag for each image")
    tier = group % len(TIERS)
    if ((~mask & (tier == 0)) | (group < 0) | (group >= N_GROUPS)).any():
        raise ValueError("invalid group or clean image on a varied lens")
    extra = N_GROUPS + (group // len(TIERS)) * (len(TIERS) - 1) + tier - 1
    return torch.where(mask, group, extra)


class GroupDRO:
    """Online group weights (Sagawa et al. style, exponentiated EMA of group losses), clipped to [lo/G, hi/G]."""

    def __init__(self, n_groups: int = N_GROUPS, eta: float = 0.01, ema: int = 50, lo: float = 0.25, hi: float = 4.0):
        self.G, self.eta, self.lo, self.hi = n_groups, eta, lo, hi
        self.decay = 1.0 - 1.0 / ema
        self.ema = torch.zeros(n_groups, dtype=torch.float64)
        self.seen = torch.zeros(n_groups, dtype=torch.bool)
        self.w = torch.full((n_groups,), 1.0 / n_groups, dtype=torch.float64)

    def weights_for(self, g: torch.Tensor) -> torch.Tensor:
        """Per-image weights for this batch: each present group gets its lambda, shared equally among its images,
        normalised over the present groups (so the loss is a lambda-weighted mean of group-mean losses)."""
        gi = g.cpu()
        present = torch.unique(gi)
        lam = self.w[present] / self.w[present].sum()
        per = torch.zeros(self.G, dtype=torch.float64)
        counts = torch.bincount(gi, minlength=self.G).double()
        per[present] = lam / counts[present]
        return per[gi].to(g.device, torch.float32)

    def update(self, per_image_loss: torch.Tensor, g: torch.Tensor) -> None:
        gi = g.detach().cpu()
        loss = per_image_loss.detach().double().cpu()
        sums = torch.zeros(self.G, dtype=torch.float64).index_add_(0, gi, loss)
        counts = torch.bincount(gi, minlength=self.G).double()
        present = counts > 0
        mean = torch.where(present, sums / counts.clamp_min(1), torch.zeros_like(sums))
        new = present & ~self.seen
        self.ema = torch.where(new, mean, torch.where(present, self.decay * self.ema + (1 - self.decay) * mean,
                                                      self.ema))
        self.seen |= present
        w = self.w * torch.exp(self.eta * self.ema * self.seen.double())   # absent groups keep their last estimate
        w = w / w.sum()
        for _ in range(10):                                         # clip, renormalise until stable
            w = w.clamp(self.lo / self.G, self.hi / self.G)
            w = w / w.sum()
        self.w = w

    def state_dict(self) -> dict:
        return {"ema": self.ema.clone(), "seen": self.seen.clone(), "w": self.w.clone()}

    def load_state_dict(self, s: dict) -> None:
        self.ema, self.seen, self.w = s["ema"].clone(), s["seen"].clone(), s["w"].clone()


# ----------------------------------------------------------------------------- training

@dataclass(frozen=True)
class TrainSpec:
    steps: int = 20000
    lr: float = 1e-3
    weight_decay: float = 1e-3
    warmup_steps: int = 500
    alpha: float = 0.5                   # weight of the distillation term on non-clean images
    dro_eta: float = 0.01
    eval_every: int = 1000
    amp: bool = True
    batch: BatchSpec = field(default_factory=BatchSpec)

    def to_dict(self) -> dict:
        return asdict(self)


def lr_at(step: int, spec: TrainSpec) -> float:
    if step < spec.warmup_steps:
        return spec.lr * (step + 1) / spec.warmup_steps
    p = (step - spec.warmup_steps) / max(1, spec.steps - spec.warmup_steps)
    return spec.lr * 0.5 * (1.0 + math.cos(math.pi * min(1.0, p)))


def train_step(model, opt, scaler_amp, batch: dict, dro: GroupDRO | None, spec: TrainSpec,
               teacher=None, device=None) -> dict:
    """One optimisation step of the student (or, with teacher=None and batch["x"] = teacher views, of a teacher).
    Returns per-batch diagnostics."""
    model.train()
    use_amp = spec.amp and batch["x"].device.type == "cuda"
    tp = None
    if teacher is not None and spec.alpha > 0:
        teacher.eval()
        with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16, enabled=use_amp):
            tp = teacher(batch["xt"]).float().softmax(-1)
    with torch.autocast("cuda", dtype=torch.float16, enabled=use_amp):
        logits = model(batch["x"], batch["c"] if getattr(model, "n_cond", 0) else None)
    per = label_loss(logits, batch["y"])
    if tp is not None:
        nc = torch.as_tensor(~batch["clean"], device=per.device)
        per = torch.where(nc, (1 - spec.alpha) * per + spec.alpha * distill_loss(logits, tp), per)
    if dro is not None:
        w = dro.weights_for(batch["g"])
        loss = (w * per).sum()
    else:
        loss = per.mean()
    opt.zero_grad(set_to_none=True)
    acc = (logits.argmax(-1) == batch["y"]).float().mean()
    if not torch.isfinite(loss):
        # a non-finite loss (e.g. one degenerate image) is skipped, not applied; train loops count these and stop
        # if they repeat (scripts/s3_train.py MAX_BAD_STEPS). Where it came from is reported for diagnosis.
        flat = lambda t: torch.isfinite(t.reshape(len(t), -1)).all(1).cpu().numpy()  # noqa: E731
        diag = {"bad_input": np.flatnonzero(~flat(batch["x"])).tolist(),
                "bad_logits": np.flatnonzero(~flat(logits.detach().float())).tolist(),
                "bad_loss": np.flatnonzero(~torch.isfinite(per.detach()).cpu().numpy()).tolist()}
        if batch.get("xt") is not None:
            diag["bad_teacher_input"] = np.flatnonzero(~flat(batch["xt"])).tolist()
        return {"loss": float("nan"), "accuracy": float(acc), "skipped": True, "diag": diag}
    scaler_amp.scale(loss).backward()
    scaler_amp.step(opt)
    scaler_amp.update()
    if dro is not None:
        dro.update(per, batch["g"])
    return {"loss": float(loss.detach()), "accuracy": float(acc), "skipped": False}


@torch.no_grad()
def predict(model, x: torch.Tensor, c: torch.Tensor | None, batch_size: int = 256, amp: bool = True) -> np.ndarray:
    model.eval()
    out = []
    use_amp = amp and x.device.type == "cuda"
    for s in range(0, x.shape[0], batch_size):
        with torch.autocast("cuda", dtype=torch.float16, enabled=use_amp):
            z = model(x[s:s + batch_size], None if c is None or not getattr(model, "n_cond", 0) else c[s:s + batch_size])
        out.append(z.float().cpu().numpy())
    return np.concatenate(out)


def worst_group_brier(probs: np.ndarray, y: np.ndarray, groups: np.ndarray) -> tuple[float, dict]:
    """Largest mean Brier over the groups present (and every group's mean), the early-stopping criterion."""
    onehot = np.eye(probs.shape[1])[y]
    b = ((probs - onehot) ** 2).sum(1)
    per = {int(g): float(b[groups == g].mean()) for g in np.unique(groups)}
    return max(per.values()), per
