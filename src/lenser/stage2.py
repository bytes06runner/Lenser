"""Stage 2 (docs/preregistration_v2_draft.md, D-127 to D-134): the metric and the post-hoc methods M1-M4.

Every function works on numbers the frozen models already produce (logits, penultimate features), so the methods
need no GPU training. In plain words:

- worst-class Brier: the Brier score (squared distance between the predicted probabilities and the true one-hot
  answer) averaged within each true class, then the WORST class taken. A method cannot pass by softening one
  class's errors while another class stays wrong.
- M1 (feature-gated abstention): how unfamiliar an image looks inside the network. Class Gaussians with one shared
  covariance and a background Gaussian are fitted on training features; the score is the distance to the nearest
  class minus the distance to the background (relative Mahalanobis). High = unfamiliar = abstain.
- M2 (last-layer Laplace): treat the last layer's weights as uncertain, with a Gaussian posterior around the trained
  weights whose spread comes from the curvature of the training loss (generalised Gauss-Newton). Predictions are
  averaged over that uncertainty with the probit approximation, so confidence stays below 1 far from the data.
- M3 (guarded condition temperature): a temperature that can only grow with blur and noise above the training
  values, never fall below the R0-validation temperature.
- M4 (calibrate then pool): each member scaled by its own temperature, then the ensemble averaged.
"""

from __future__ import annotations

import math

import numpy as np

# ------------------------------------------------------------------ metrics


def _one_hot(y: np.ndarray, k: int) -> np.ndarray:
    out = np.zeros((len(y), k))
    out[np.arange(len(y)), y] = 1.0
    return out


def brier_per_image(probs, labels) -> np.ndarray:
    p = np.asarray(probs, np.float64)
    y = np.asarray(labels).astype(int)
    return ((p - _one_hot(y, p.shape[1])) ** 2).sum(axis=1)


def class_brier(probs, labels) -> dict[int, float]:
    """Mean Brier score within each true class."""
    b, y = brier_per_image(probs, labels), np.asarray(labels).astype(int)
    return {int(c): float(b[y == c].mean()) for c in np.unique(y)}


def worst_class_brier(probs, labels) -> float:
    """The largest class-mean Brier score over the true classes (stage-2 primary metric)."""
    return max(class_brier(probs, labels).values())


def softmax(z: np.ndarray) -> np.ndarray:
    z = np.asarray(z, np.float64)
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


# ------------------------------------------------------------------ M4 (and the stage-1 fix-1 temperatures)


def calibrate_then_pool(member_logits: list[np.ndarray], temperatures: list[float]) -> np.ndarray:
    """Mean over members of softmax(z_i / T_i)."""
    if len(member_logits) != len(temperatures) or not member_logits:
        raise ValueError("one temperature per member")
    return np.mean([softmax(np.asarray(z) / float(t)) for z, t in zip(member_logits, temperatures)], axis=0)


# ------------------------------------------------------------------ M3 (descriptive in stage 2)


def _softplus(x: float) -> float:
    return math.log1p(math.exp(-abs(x))) + max(x, 0.0)


def guarded_log_temperature(log_t_val: float, beta: float, gamma: float, psf: float, sigma: float,
                            psf0: float = 0.087, sigma0: float = 0.01) -> float:
    """log T = log T_val + softplus(beta) max(0, ln(psf/psf0)) + softplus(gamma) max(0, ln(sigma/sigma0)):
    equal to T_val at (or below) the training conditions, growing monotonically with blur and noise above them."""
    return float(log_t_val + _softplus(beta) * max(0.0, math.log(psf / psf0))
                 + _softplus(gamma) * max(0.0, math.log(sigma / sigma0)))


def fit_guarded_temperature(logits_by_condition: dict, labels_by_condition: dict, conditions: dict, log_t_val: float,
                            gtol: float = 1e-8, max_iter: int = 500) -> dict:
    """beta, gamma by L-BFGS-B from 0 on the mean NLL over conditions, each condition weighted equally."""
    from scipy.optimize import minimize

    names = sorted(logits_by_condition)

    def nll(theta):
        tot = 0.0
        for c in names:
            lt = guarded_log_temperature(log_t_val, theta[0], theta[1], *conditions[c])
            p = softmax(np.asarray(logits_by_condition[c]) * math.exp(-lt))
            y = np.asarray(labels_by_condition[c]).astype(int)
            tot += -np.mean(np.log(np.clip(p[np.arange(len(y)), y], 1e-300, None)))
        return tot / len(names)

    res = minimize(nll, np.zeros(2), method="L-BFGS-B", options={"gtol": gtol, "maxiter": max_iter})
    return {"beta": float(res.x[0]), "gamma": float(res.x[1]), "objective": float(res.fun),
            "converged": bool(res.success), "n_iterations": int(res.nit)}


# ------------------------------------------------------------------ M1


class RelativeMahalanobis:
    """Class Gaussians with one tied covariance plus one background Gaussian, fitted on features F with labels y.
    Ridge = ridge_scale * tr(Sigma) / d added to each covariance."""

    def __init__(self, F, y, ridge_scale: float = 1e-6):
        F = np.asarray(F, np.float64)
        y = np.asarray(y).astype(int)
        self.classes = np.unique(y)
        self.means = np.stack([F[y == c].mean(axis=0) for c in self.classes])
        R = F - self.means[np.searchsorted(self.classes, y)]
        cov = R.T @ R / len(F)
        d = cov.shape[0]
        self.prec = np.linalg.inv(cov + ridge_scale * np.trace(cov) / d * np.eye(d))
        self.mu0 = F.mean(axis=0)
        c0 = np.cov(F, rowvar=False, bias=True)
        self.prec0 = np.linalg.inv(c0 + ridge_scale * np.trace(c0) / d * np.eye(d))

    def class_distances(self, F) -> np.ndarray:
        D = np.asarray(F, np.float64)[:, None, :] - self.means[None]
        return np.einsum("nkd,de,nke->nk", D, self.prec, D)

    def score(self, F) -> np.ndarray:
        """min over classes of the class distance minus the background distance; higher = less familiar."""
        F = np.asarray(F, np.float64)
        d0 = F - self.mu0
        return self.class_distances(F).min(axis=1) - np.einsum("nd,de,ne->n", d0, self.prec0, d0)


def rank_against(scores, reference) -> np.ndarray:
    """Each score's position among the reference scores, in [0, 1] (share of reference scores strictly below it,
    plus half the ties): the scale on which the members' scores are averaged."""
    ref = np.sort(np.asarray(reference, np.float64))
    s = np.asarray(scores, np.float64)
    lo, hi = np.searchsorted(ref, s, side="left"), np.searchsorted(ref, s, side="right")
    return (lo + 0.5 * (hi - lo)) / len(ref)


def ensemble_unfamiliarity(member_scores: list[np.ndarray], member_reference: list[np.ndarray]) -> np.ndarray:
    """Mean over members of each member's score ranked against its own R0-validation scores."""
    return np.mean([rank_against(s, r) for s, r in zip(member_scores, member_reference)], axis=0)


def threshold_for_coverage(reference_scores, coverage: float) -> float:
    """The score below which a share `coverage` of the reference images fall (answer if score <= threshold)."""
    if not 0.0 < coverage <= 1.0:
        raise ValueError("coverage must be in (0, 1]")
    return float(np.quantile(np.asarray(reference_scores, np.float64), coverage))


def selective_risk(probs, labels, answer: np.ndarray) -> dict:
    """Error rate among the answered images, and the realised coverage. If nothing is answered (every image less
    familiar than the threshold, as on rungs that lie wholly outside the reference) the risk is undefined: None,
    which the results file can store (NaN is refused there; D-149)."""
    p, y, a = np.asarray(probs), np.asarray(labels).astype(int), np.asarray(answer, bool)
    return {"coverage": float(a.mean()),
            "selective_risk": float(np.mean(p[a].argmax(axis=1) != y[a])) if a.any() else None}


# ------------------------------------------------------------------ M2


class LastLayerLaplace:
    """Laplace approximation over the last linear layer (weights W (k, d), bias b (k)): the full generalised
    Gauss-Newton matrix of the softmax cross-entropy on training features, an isotropic Gaussian prior with
    precision tau, and the probit predictive approximation (the "probit" link of Laplace Redux, a lead to verify).

    Parameters are ordered class by class, each block being [w_k (d), b_k]. The GGN is
    H = sum_n Lambda_n kron (phi_n phi_n^T), phi_n = [f_n, 1], Lambda_n = diag(p_n) - p_n p_n^T."""

    def __init__(self, W, b, F_train):
        self.W, self.b = np.asarray(W, np.float64), np.asarray(b, np.float64)
        k, d = self.W.shape
        self.k, self.dp = k, d + 1
        F = np.asarray(F_train, np.float64)
        phi = np.c_[F, np.ones(len(F))]
        p = softmax(F @ self.W.T + self.b)
        H = np.zeros((k * self.dp, k * self.dp))
        for i in range(k):
            for j in range(i, k):
                lam = p[:, i] * (float(i == j) - p[:, j])                      # Lambda_n[i, j]
                blk = (phi * lam[:, None]).T @ phi
                H[i * self.dp:(i + 1) * self.dp, j * self.dp:(j + 1) * self.dp] = blk
                if i != j:
                    H[j * self.dp:(j + 1) * self.dp, i * self.dp:(i + 1) * self.dp] = blk.T
        self.H = H
        self.set_prior(1.0)

    def set_prior(self, tau: float) -> None:
        self.tau = float(tau)
        P = self.H + self.tau * np.eye(len(self.H))
        L = np.linalg.cholesky(P)
        Linv = np.linalg.solve(L, np.eye(len(P)))
        self.Sigma = Linv.T @ Linv

    def logit_moments(self, F) -> tuple[np.ndarray, np.ndarray]:
        """Mean logits (n, k) and the diagonal of their covariance (n, k)."""
        F = np.asarray(F, np.float64)
        phi = np.c_[F, np.ones(len(F))]
        mu = F @ self.W.T + self.b
        var = np.stack([np.einsum("nd,de,ne->n", phi,
                                  self.Sigma[i * self.dp:(i + 1) * self.dp, i * self.dp:(i + 1) * self.dp], phi)
                        for i in range(self.k)], axis=1)
        return mu, var

    def predict(self, F) -> np.ndarray:
        """Probit approximation: softmax(mu_k / sqrt(1 + pi/8 var_k))."""
        mu, var = self.logit_moments(F)
        return softmax(mu / np.sqrt(1.0 + math.pi / 8.0 * var))

    def select_prior(self, F_val, y_val, grid=None) -> dict:
        """The prior precision on `grid` (default 41 log-spaced values in [1e-4, 1e4]) with the lowest validation
        NLL; leaves that prior set."""
        grid = np.logspace(-4, 4, 41) if grid is None else np.asarray(grid, np.float64)
        y = np.asarray(y_val).astype(int)
        nlls = []
        for t in grid:
            self.set_prior(t)
            p = self.predict(F_val)
            nlls.append(float(-np.mean(np.log(np.clip(p[np.arange(len(y)), y], 1e-300, None)))))
        best = int(np.argmin(nlls))
        self.set_prior(grid[best])
        return {"tau": float(grid[best]), "grid": grid.tolist(), "val_nll": nlls}
