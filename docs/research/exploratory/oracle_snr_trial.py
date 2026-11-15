"""Exploratory: oracle detectability of substructure in our Model-I-recipe simulator (not a result)."""
import dataclasses, time, numpy as np
from lenser.sim.deeplense_like import PRESETS, DeepLenseLikeSimulator, image_seed
print("presets:", list(PRESETS))
name = [k for k in PRESETS if "model_i" in k.lower() or "I" in k][0]
s = PRESETS[name]; clean = DeepLenseLikeSimulator(dataclasses.replace(s, noise=False))
print("preset", name, "| bg rms", s.background_rms, "| double_poisson", s.double_poisson, "| n_sub", s.n_sub, "| slope", s.sub_slope, "| m range", s.sub_m_min, s.sub_m_max)
N = 150; t = time.time(); out = {"cdm": [], "axion": []}
for i in range(N):
    seed = image_seed(987654321, 99, 0, i)   # exploratory seed, not a registered split
    mu0, p0 = clean.simulate("no_sub", seed)
    T = p0["exp_time"]
    var = np.abs(mu0.astype(float)) + (T * s.background_rms) ** 2      # photon + background variance, in counts^2
    if s.double_poisson: var = var + np.clip(mu0, 0, None)             # second Poisson draw adds its own variance
    for lab in out:
        mu, _ = clean.simulate(lab, seed)
        out[lab].append(float(np.sqrt(((mu.astype(float) - mu0) ** 2 / var).sum())))
print("%.1f s for %d seeds" % (time.time() - t, N))
for lab, v in out.items():
    v = np.array(v); q = np.quantile(v, [.05, .25, .5, .75, .95])
    print(lab, "oracle S/N quantiles 5/25/50/75/95%%: %s | share below 1: %.2f, below 3: %.2f, below 5: %.2f" % (np.round(q, 1).tolist(), (v < 1).mean(), (v < 3).mean(), (v < 5).mean()))
