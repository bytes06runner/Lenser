"""Exploratory shortcut audit on the Kaggle copy: can lensing-blind summary statistics separate the classes?"""
import numpy as np, time
from pathlib import Path
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
root = Path("data/raw/kaggle_lumijek_deeplense/extracted/dataset")
N_TR, N_TE = 2500, 1000
yy, xx = np.mgrid[:150, :150]; r = np.hypot(yy - 74.5, xx - 74.5); rb = np.minimum((r / 3).astype(int), 34)
def feats(a):
    a = np.squeeze(a).astype(np.float64)
    v = np.unique(a)
    step = np.diff(v).min() if len(v) > 1 else 0.0
    f = {}
    f["global"] = [a.mean(), a.std(), np.median(a), (a > 0.5).mean(), (a > 0.1).mean(), np.quantile(a, 0.99)]
    f["grey"] = [len(v), step, 1.0 / step if step > 0 else 0.0]
    prof = np.bincount(rb.ravel(), a.ravel(), 35) / np.bincount(rb.ravel(), minlength=35)
    f["radial"] = list(prof)
    w = a / a.sum(); rm = (w * r).sum()
    f["ring"] = [rm, np.sqrt((w * (r - rm) ** 2).sum()), r[np.unravel_index(a.argmax(), a.shape)]]
    return f
def load(split, n):
    out, y = [], []
    for k, c in enumerate(["no", "sphere", "vort"]):
        for p in sorted((root / split / c).glob("*.npy"))[:n]:
            out.append(feats(np.load(p, allow_pickle=False))); y.append(k)
    return out, np.array(y)
t = time.time(); Ftr, ytr = load("train", N_TR); Fte, yte = load("val", N_TE); print("loaded %.0fs" % (time.time() - t), flush=True)
def mat(F, groups): return np.array([[x for g in groups for x in f[g]] for f in F])
for groups in (["global"], ["grey"], ["ring"], ["radial"], ["global", "grey", "ring", "radial"]):
    Xtr, Xte = mat(Ftr, groups), mat(Fte, groups)
    lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(Xtr, ytr)
    gb = HistGradientBoostingClassifier(max_iter=300, random_state=0).fit(Xtr, ytr)
    pred = gb.predict(Xte)
    cm = np.array([[np.sum((yte == i) & (pred == j)) for j in range(3)] for i in range(3)])
    print("+".join(groups), "| n_feat", Xtr.shape[1], "| logistic acc %.3f | boosted trees acc %.3f | confusion (no,sphere,vort)" % (lr.score(Xte, yte), gb.score(Xte, yte)), cm.tolist(), flush=True)
G = mat(Ftr, ["grey"]); 
for k, c in enumerate(["no", "sphere", "vort"]):
    g = G[ytr == k]; print(c, "distinct grey levels: median %.0f (5-95%%: %.0f-%.0f); inferred peak count: median %.0f (5-95%%: %.0f-%.0f)" % (np.median(g[:,0]), *np.quantile(g[:,0], [.05,.95]), np.median(g[:,2]), *np.quantile(g[:,2], [.05,.95])))
