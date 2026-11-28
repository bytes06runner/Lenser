#!/usr/bin/env python3
"""Stage-2 confirmatory statistics (docs/preregistration_v2_draft.md §4-§5; configs/p6_stage2_v1.yaml; D-141).

Inputs: the per-member arrays written by scripts/p6_stage2_methods.py (each file re-hashed against its results file):
the stage-1 models (M0, M2, M4, M1) and, at the confirm stage, the M5 models (M5, M6).

Families (each with Holm at the config's alpha; B resamples, stratified by class, clustered by source galaxy on the
real-galaxy rungs; a verdict also needs the 4-of-5 seed rule):
- M1 vs M0 softmax (AUGRC), M2 vs M0 and M4 vs M0 (worst-class Brier): every shifted rung x 3 architectures;
- with M5: M5 vs M0 resnet18_pt and the head-to-head (worst-class Brier), M6 vs M5 softmax (AUGRC), 1 architecture;
- controls (v2 only): M0's worst-class Brier on C1 vs R0 and on C2 vs F7_euclid_vis, 3 architectures, Holm 0.05;
- head-to-head (configs/p6_stage2_tests_v1.yaml, D-146): every run records which of M2 and M4 has the lower mean
  worst-class Brier on resnet18_pt over the shifted rungs; the DEVELOPMENT run's pick is the registered one. With M5,
  `--pick <development statistics file>` gives it, and M5 is compared with that method (worst-class Brier);
- H-M5c (with `--fix3 <fix-3 methods file>`): M5 vs the stage-1 fix-3 ensemble on F7_euclid_vis and R4a.
Additions before the tag after the independent review (D-148; configs/p6_stage2_tests_v1.yaml): AUGRC ties resolved by
their expectation; M1/M6 "fixes" needs a minimum coverage and a bootstrap bound; N is N1 only for M5/M6; M6 inherits
M5's R0 result; the "which kind" rule; the control-family reading; M0's replication of C022; descriptive secondary
metrics. At the confirm stage the methods file must be on configs/p6_ladder_v2.yaml and `--pick` must be the file
committed at `prereg-v2`.
Per method: R0 non-inferiority. Per (method, architecture, rung): a label (fixes / helps / harms / no detectable
effect); per factor family: fixed or not; and the registered verdict.

Usage: python scripts/p6_stage2_stats.py --methods results/p6/stage2_<stage>_v1.json [--m5 <m5 methods file>] \
         --out results/p6/stage2_stats_<stage>_v1.json [--n-boot N (development runs only)]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import yaml

STAGE2 = Path("configs/p6_stage2_v1.yaml")
TESTS = Path("configs/p6_stage2_tests_v1.yaml")


CONFIRM_LADDER = "configs/p6_ladder_v2.yaml"


def committed_at_tag(path: Path, repo: Path) -> None:
    """The file exists at the `prereg-v2` tag, at the same repo path and with the same bytes (D-148): the registered
    head-to-head pick is the one committed before the tag, not a later re-run."""
    import hashlib
    import subprocess

    from lenser.hashing import file_sha256
    from lenser.seal import PREREG_V2_TAG

    rel = path.resolve().relative_to(repo.resolve()).as_posix()
    shown = subprocess.run(["git", "-C", str(repo), "show", f"refs/tags/{PREREG_V2_TAG}:{rel}"], capture_output=True)
    if shown.returncode != 0:
        raise SystemExit(f"{rel} is not in the {PREREG_V2_TAG} commit")
    if hashlib.sha256(shown.stdout).hexdigest() != file_sha256(path):
        raise SystemExit(f"{rel} differs from its copy at {PREREG_V2_TAG}")


def load_members(doc: dict, repo: Path) -> dict:
    from lenser.hashing import file_sha256

    out = {}
    for key, f in doc["results"]["files"].items():
        p = repo / f["path"]
        if file_sha256(p) != f["sha256"]:
            raise SystemExit(f"{p}: differs from its results file")
        with np.load(p) as z:
            out[key] = {k: z[k] for k in z.files}
    return out


def unit_members(members: dict, unit: str) -> list[dict]:
    ks = sorted(k for k in members if k.split("__s")[0] == unit)
    return [members[k] for k in ks]


def pooled(ms: list[dict], arr: str) -> np.ndarray:
    return np.mean([m[arr] for m in ms], axis=0)


def m1_scores(ms: list[dict], rung: str) -> np.ndarray:
    return np.mean([m[f"{rung}__rank"] for m in ms], axis=0)


def compare(kind: str, a_ms, b_ms, rung, y, cfg, seed, clusters, a_arr="p0", b_arr="p0") -> dict:
    """kind 'wcb': worst-class Brier of pooled a vs pooled b; 'augrc': M1 unfamiliarity (a) vs softmax max-prob (b)
    on the same (pooled b) probabilities. Returns the test, the member-level changes and the fix bound inputs."""
    from lenser import stage2_stats as T

    B = int(cfg["statistics"]["bootstrap_resamples"])
    n_mem = int(cfg["statistics"]["seed_rule"]["of"])
    if len(a_ms) != n_mem or len(b_ms) != n_mem:
        raise SystemExit(f"{rung}: expected {n_mem} members in each arm, found {len(a_ms)} and {len(b_ms)}")
    if kind == "wcb":
        pa, pb = pooled(a_ms, f"{rung}__{a_arr}"), pooled(b_ms, f"{rung}__{b_arr}")
        test = T.paired_bootstrap(T.wcb_change(pa, pb, y), B, y, seed, clusters)
        mem = [T.wcb_change(a[f"{rung}__{a_arr}"], b[f"{rung}__{b_arr}"], y)(np.arange(len(y)))
               for a, b in zip(a_ms, b_ms)]
        fix_boot = np.array([T.wcb_of(pa, y)(r) for r in _draws(y, B, seed + 7, clusters)])
        return {"test": test, "members": mem, "value": float(T.wcb_of(pa, y)(np.arange(len(y)))),
                "fix_upper": T.upper_bound(fix_boot, cfg["_alpha_fix"])}
    p = pooled(b_ms, f"{rung}__{b_arr}")
    unf = m1_scores(a_ms, rung)
    test = T.paired_bootstrap(T.augrc_change(p, y, -unf, p.max(1)), B, y, seed, clusters)
    mem = [T.augrc_change(b[f"{rung}__{b_arr}"], y, -a[f"{rung}__rank"], b[f"{rung}__{b_arr}"].max(1))(np.arange(len(y)))
           for a, b in zip(a_ms, b_ms)]
    return {"test": test, "members": mem, "value": float(T.augrc_tied(p, y, -unf)),
            "value_softmax": float(T.augrc_tied(p, y, p.max(1)))}


def _draws(y, n, seed, clusters):
    """The n bootstrap index arrays, one at a time (a list of 20,000 arrays would not fit the laptop's memory)."""
    from lenser import stage2_stats as T

    rng, rs = np.random.default_rng(seed), T.Resampler(y, clusters)
    for _ in range(n):
        yield rs.draw(rng)


def m1_fix(ms: list[dict], rung: str, y, thr: float, n_boot: int, seed: int, clusters, alpha: float, rule: dict) -> dict:
    """M1/M6 fix a rung (D-148) if (a) the realised coverage at the reference 80% threshold is at least
    rule['min_coverage'] and (b) the one-sided upper bound, at the family-wide level alpha, of (selective risk minus
    the overall error rate, i.e. minus the risk of an abstainer that drops images at random) lies below
    -rule['margin']."""
    from lenser import stage2_stats as T

    p = pooled(ms, f"{rung}__p0")
    wrong = (p.argmax(1) != y).astype(float)
    ans = m1_scores(ms, rung) <= thr

    def gap(rows):
        a = ans[rows]
        return wrong[rows][a].mean() - wrong[rows].mean() if a.any() else np.nan

    every = np.arange(len(y))
    vals = np.array([gap(r) for r in _draws(y, n_boot, seed + 11, clusters)])
    vals = vals[np.isfinite(vals)]
    cov = float(ans.mean())
    ub = T.upper_bound(vals, alpha) if len(vals) else None          # None: nothing answered in any resample (D-149)
    return {"coverage": cov, "selective_risk": float(wrong[ans].mean()) if ans.any() else None,
            "error_rate": float(wrong.mean()), "gap": float(gap(every)) if ans.any() else None, "gap_upper": ub,
            "n_resamples_answered": int(len(vals)),
            "fixed": bool(cov >= float(rule["min_coverage"]) and ub is not None and ub < -float(rule["margin"]))}


def descriptive(p: np.ndarray, y: np.ndarray, cfg: dict) -> dict:
    """Secondary metrics of one pooled ensemble on one rung, reported without tests (plan §3; D-148)."""
    from lenser import stage2 as S
    from lenser.uncertainty import ece

    p = np.asarray(p, np.float64)
    conf, hit = p.max(1), p.argmax(1) == y
    wrong = ~hit
    nll = -np.log(np.maximum(p[np.arange(len(y)), y], np.finfo(np.float32).tiny))
    return {"brier": float(S.brier_per_image(p, y).mean()), "worst_class_brier": float(S.worst_class_brier(p, y)),
            "nll": float(nll.mean()), "accuracy": float(hit.mean()),
            "confident_error_rate": float(np.mean(conf[wrong] > cfg["metrics"]["confident_error_threshold"])) if wrong.any() else 0.0,
            "ece_15_equal_mass": float(ece(p, y, n_bins=15, binning="equal_mass"))}


def collapse(ms: list[dict], rung: str) -> list[dict]:
    """Per member: the largest predicted-class share and the mean confidence (as stage 1's `collapse`)."""
    out = []
    for m in ms:
        q = m[f"{rung}__p0"]
        out.append({"max_predicted_share": float(np.bincount(q.argmax(1), minlength=3).max() / len(q)),
                    "mean_confidence": float(q.max(1).mean())})
    return out


def head_to_head_pick(stage1: dict, shifted: list[str], y, tests: dict) -> dict:
    """Mean worst-class Brier of each candidate's pooled ensemble on the head-to-head unit over the shifted rungs, and
    the method with the lower mean (tie: the config's tie_break)."""
    from lenser import stage2_stats as T

    h = tests["head_to_head"]
    ms = unit_members(stage1, h["unit"])
    every = np.arange(len(y))
    means = {meth: float(np.mean([T.wcb_of(pooled(ms, f"{r}__{arr}"), y)(every) for r in shifted]))
             for meth, arr in h["candidates"].items()}
    lo = min(means.values())
    tied = [m for m, v in means.items() if v == lo]
    return {"unit": h["unit"], "mean_worst_class_brier": means, "rungs": list(shifted),
            "pick": h["tie_break"] if len(tied) > 1 else tied[0]}


def _same_images(ref: dict, others: dict, what: str) -> None:
    """Every member of `others` holds the same labels, and (where stored) the same lens ids, in the same order."""
    for m in others.values():
        if not np.array_equal(m["labels"], ref["labels"]):
            raise SystemExit(f"the {what} labels differ in order from the stage-1 methods file's")
        if "lens" in m and "lens" in ref and not np.array_equal(m["lens"], ref["lens"]):
            raise SystemExit(f"the {what} lens ids differ from the stage-1 methods file's")


def which_kind(post: dict, ret: dict | None, h2h: dict | None) -> str:
    """D-148: the kind of repair the verdict names. Only one kind 'yes': that kind. Both: the head-to-head decides
    (more rungs where M5 is significantly better than worse: retraining; the reverse: post hoc; equal: no detectable
    difference). Neither: none."""
    p_yes = any(v["yes"] for v in post.values())
    r_yes = bool(ret) and any(v["yes"] for v in ret.values())
    if p_yes and r_yes:
        if not h2h:
            return "undecided (no head-to-head)"
        if h2h["m5_better"] > h2h["m5_worse"]:
            return "retraining"
        if h2h["m5_worse"] > h2h["m5_better"]:
            return "post hoc"
        return "no detectable difference"
    return "post hoc" if p_yes else ("retraining" if r_yes else "none")


def run(stage1: dict, cfg: dict, m5: dict | None, thresholds: dict, log=print, tests: dict | None = None,
        pick: str | None = None, fix3: dict | None = None) -> dict:
    from lenser import stage2_stats as T
    from lenser.confirmatory import derive_seed

    import copy

    cfg = copy.deepcopy(cfg)        # never change the caller's dict: its hash is in the provenance (D-149)
    if tests is None:
        tests = yaml.safe_load((Path(__file__).resolve().parents[1] / TESTS).read_text())
    fam_cfg, st = cfg["families"], cfg["statistics"]
    any_m = stage1[sorted(stage1)[0]]
    rungs_avail = {k.split("__")[0] for k in any_m if k.endswith("__p0")}
    shifted = [r for r in fam_cfg["shifted_rungs"] if r in rungs_avail]
    y = any_m["labels"].astype(int)
    units = sorted({k.split("__s")[0] for k in stage1})
    _same_images(any_m, stage1, "stage-1")
    B = int(st["bootstrap_resamples"])

    def clusters_of(r):
        if r not in st["cluster_by_galaxy_on"]:
            return None
        g = any_m.get(f"{r}__galaxy")
        if g is None:
            raise SystemExit(f"{r}: source-galaxy ids missing; this rung is resampled by galaxy")
        return g

    out = {"families": {}, "r0_noninferiority": {}, "labels": {}, "family_verdicts": {}, "rungs": shifted,
           "m1_fix": {}, "descriptive": {}}
    out["head_to_head_pick"] = head_to_head_pick(stage1, shifted, y, tests)
    m5_fams = {**fam_cfg["factor_families"], **tests["m5_family_rungs"]}       # N is N1 only for M5/M6 (D-148)
    plans = []          # (method, kind, array of a, units, a_of, b_of, array of b, Holm alpha, rungs, verdicts)
    for meth, kind, arr in (("M1", "augrc", None), ("M2", "wcb", "p2"), ("M4", "wcb", "p4")):
        plans.append((meth, kind, arr, units, lambda u: unit_members(stage1, u), lambda u: unit_members(stage1, u),
                      "p0", st["holm_alpha"]["posthoc_each"], shifted, True))
    if m5 is not None:
        _same_images(any_m, m5, "M5")
        plans.append(("M5", "wcb", "p0", ["resnet18_pt"], lambda u: unit_members(m5, "m5"),
                      lambda u: unit_members(stage1, "resnet18_pt"), "p0", st["holm_alpha"]["retraining_each"], shifted, True))
        plans.append(("M6", "augrc", None, ["resnet18_pt"], lambda u: unit_members(m5, "m5"),
                      lambda u: unit_members(m5, "m5"), "p0", st["holm_alpha"]["retraining_each"], shifted, True))
        if pick is not None:
            h = tests["head_to_head"]
            plans.append(("H2H", "wcb", "p0", [h["unit"]], lambda u: unit_members(m5, "m5"),
                          lambda u: unit_members(stage1, u), h["candidates"][pick], float(h["alpha"]), shifted, False))
        if fix3 is not None:
            hm = tests["h_m5c"]
            missing = [r for r in hm["rungs"] if r not in rungs_avail]
            if missing:
                raise SystemExit(f"H-M5c rungs missing from the methods files: {missing}")
            _same_images(any_m, fix3, "fix-3")
            plans.append(("H-M5c", "wcb", "p0", ["resnet18_pt"], lambda u: unit_members(m5, "m5"),
                          lambda u: unit_members(fix3, "fix3"), "p0", float(hm["alpha"]), list(hm["rungs"]), False))
    for meth, kind, arr, us, a_of, b_of, b_arr, alpha, rungs_m, verdicts in plans:
        cfg["_alpha_fix"] = alpha / (len(us) * len(rungs_m))      # one-sided "fixes" bound at the family-wide level
        rows = []
        for u in us:
            for r in rungs_m:
                seed = derive_seed("stage2", meth, u, r)
                c = compare(kind, a_of(u), b_of(u), r, y, cfg, seed, clusters_of(r), a_arr=arr or "p0", b_arr=b_arr)
                rows.append({"method": meth, "unit": u, "rung": r, "_seed": seed, **c})
        rej = T.holm([row["test"]["p_value"] for row in rows], alpha)
        for row, rj in zip(rows, rej):
            seed = row.pop("_seed")
            if kind == "wcb":
                fixed = row["fix_upper"] < float(cfg["metrics"]["fix_bar"])
            else:
                mf = m1_fix(a_of(row["unit"]), row["rung"], y, thresholds[row["unit"] if meth == "M1" else "m5"], B,
                            seed, clusters_of(row["rung"]), cfg["_alpha_fix"], tests["m1_fix"])
                out["m1_fix"][f"{meth}/{row['unit']}/{row['rung']}"] = mf
                fixed = mf["fixed"]
            row["holm_rejected"] = bool(rj)
            me = tests["min_effect"]
            row["min_effect"] = (float(me["worst_class_brier"]) if kind == "wcb"
                                 else float(me["augrc_relative"]) * row["value_softmax"])               # D-151
            row["label"] = T.label_row(row["test"], row["members"], rj, fixed, st["seed_rule"]["min_members_same_direction"],
                                       row["min_effect"])
            row["test"] = {k: v for k, v in row["test"].items() if k != "boot"}
        out["families"][meth] = rows
        for u in us:
            lab = {row["rung"]: row["label"] for row in rows if row["unit"] == u}
            out["labels"][f"{meth}/{u}"] = lab
            if not verdicts:            # the head-to-head and H-M5c have their own readings (below), no R0 test
                continue
            fams = m5_fams if meth in ("M5", "M6") else fam_cfg["factor_families"]
            out["family_verdicts"][f"{meth}/{u}"] = T.family_verdict(lab, fams)
            if kind == "wcb" and "R0" in rungs_avail:
                pa, pb = pooled(a_of(u), f"R0__{arr}"), pooled(b_of(u), "R0__p0")
                wa, wb = T.wcb_of(pa, y), T.wcb_of(pb, y)
                d_w, d_a = [], []
                for r in _draws(y, B, derive_seed("stage2-r0", meth, u), None):
                    d_w.append(wa(r) - wb(r))
                    d_a.append(np.mean(pa[r].argmax(1) == y[r]) - np.mean(pb[r].argmax(1) == y[r]))
                out["r0_noninferiority"][f"{meth}/{u}"] = T.r0_noninferior(
                    np.array(d_w), np.array(d_a), st["r0_noninferiority"]["max_worst_class_brier_increase"],
                    st["r0_noninferiority"]["max_accuracy_drop"])
        log(f"{meth}: {sum(r['holm_rejected'] for r in rows)} of {len(rows)} significant after Holm")
    if "M6/resnet18_pt" in out["family_verdicts"] and "M5/resnet18_pt" in out["r0_noninferiority"]:
        out["r0_noninferiority"]["M6/resnet18_pt"] = {**out["r0_noninferiority"]["M5/resnet18_pt"],
                                                      "inherited_from": "M5"}                      # D-148
    # ---- descriptive (no tests): secondary metrics per pooled ensemble, member collapse, M0's replication of C022
    sets = {f"M0/{u}": (unit_members(stage1, u), "p0") for u in units}
    sets.update({f"M2/{u}": (unit_members(stage1, u), "p2") for u in units})
    sets.update({f"M4/{u}": (unit_members(stage1, u), "p4") for u in units})
    if m5 is not None:
        sets["M5/resnet18_pt"] = (unit_members(m5, "m5"), "p0")
    if fix3 is not None:
        sets["fix3/resnet18_pt"] = (unit_members(fix3, "fix3"), "p0")
    for key, (ms, arr) in sets.items():
        rs = [r for r in ["R0", *shifted] if f"{r}__{arr}" in ms[0]]
        out["descriptive"][key] = {r: descriptive(pooled(ms, f"{r}__{arr}"), y, cfg) for r in rs}
        if key.startswith("M0/") or key.startswith("M5/"):
            out["descriptive"][key + "/collapse"] = {r: collapse(ms, r) for r in rs}
    rep = tests["m0_replication"]
    rr = [r for r in shifted if r in rep["rungs"]]
    m0rep = {}
    for u in units:
        at_or_above = [r for r in rr if out["descriptive"][f"M0/{u}"][r]["brier"] >= float(rep["reference"])]
        m0rep[u] = {"n_at_or_above": len(at_or_above), "n_rungs": len(rr), "rungs_below": [r for r in rr if r not in at_or_above],
                    "replicated": len(at_or_above) > len(rr) / 2}
    out["m0_replication"] = {"per_unit": m0rep, "replicated": bool(rr) and all(v["replicated"] for v in m0rep.values())}
    if {"C1_resample_euclid", "C2_euclid_contrast"} <= rungs_avail:
        rows = []
        for u in units:
            ms = unit_members(stage1, u)
            for ctl, ref in fam_cfg["controls"].items():
                pc, pr = pooled(ms, f"{ctl}__p0"), pooled(ms, f"{ref}__p0")
                test = T.paired_bootstrap(T.wcb_change(pc, pr, y), B, y, derive_seed("stage2-control", u, ctl), None)
                rows.append({"unit": u, "control": ctl, "reference": ref, "test": {k: v for k, v in test.items() if k != "boot"}})
        for row, rj in zip(rows, T.holm([r["test"]["p_value"] for r in rows], st["holm_alpha"]["controls"])):
            row["holm_rejected"] = bool(rj)
        out["controls"] = rows
        reading = {}
        for ctl, spec in tests["control_reading"].items():
            sign = -1 if spec["direction"] == "lower" else +1
            n = sum(r["holm_rejected"] and np.sign(r["test"]["estimate"]) == sign for r in rows if r["control"] == ctl)
            reading[ctl] = {"n_units_in_direction": int(n), "n_units": len(units), "meaning": spec["meaning"],
                            "supported": n >= int(spec["min_units"])}
        out["control_reading"] = reading
    vt = fam_cfg["verdict"]
    post = {}
    for meth in ("M1", "M2", "M4"):
        n_fixed = {u: sum(v["fixed"] for v in out["family_verdicts"][f"{meth}/{u}"].values()) for u in units}
        r0_ok = all(out["r0_noninferiority"].get(f"{meth}/{u}", {"noninferior": True})["noninferior"] for u in units)
        post[meth] = {"families_fixed": n_fixed, "r0_ok": r0_ok,
                      "yes": bool(r0_ok and n_fixed.get("resnet18_pt", 0) >= vt["posthoc"]["resnet18_pt_min_families"]
                                  and all(n >= vt["posthoc"]["other_architectures_min_families"]
                                          for u, n in n_fixed.items() if u != "resnet18_pt"))}
    out["verdict_posthoc"] = post
    ret = None
    if m5 is not None:
        unseen = fam_cfg["m5_unseen"]
        ret = {}
        for meth in ("M5", "M6"):
            fv = out["family_verdicts"][f"{meth}/resnet18_pt"]
            n = sum(fv[f]["fixed"] for f in unseen if f in fv)
            r0_ok = out["r0_noninferiority"]["M5/resnet18_pt"]["noninferior"] if "R0" in rungs_avail else None
            ret[meth] = {"unseen_families_fixed": n, "r0_ok": r0_ok, "yes": bool(r0_ok and n >= vt["retraining"]["min_unseen_families"])}
        out["verdict_retraining"] = ret
        if "H2H" in out["families"]:
            lab = out["labels"][f"H2H/{tests['head_to_head']['unit']}"]
            out["head_to_head"] = {"against": pick, "m5_better": sum(v in ("fixes", "helps") for v in lab.values()),
                                   "m5_worse": sum(v == "harms" for v in lab.values()), "n_rungs": len(lab)}
        if "H-M5c" in out["families"]:
            lab = out["labels"]["H-M5c/resnet18_pt"]
            out["h_m5c"] = {"labels": lab, "supported": all(v == "fixes" for v in lab.values())}
    out["which_kind"] = which_kind(post, ret, out.get("head_to_head"))
    return out


def main(argv: list[str] | None = None) -> int:
    from lenser import provenance
    from lenser.results_io import read_results, write_results

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--methods", required=True)
    ap.add_argument("--m5", default=None)
    ap.add_argument("--pick", default=None, help="with --m5: the clean DEVELOPMENT statistics file (head-to-head pick)")
    ap.add_argument("--fix3", default=None, help="with --m5: the fix-3 methods file (H-M5c)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-boot", type=int, default=None, help="development runs only; the confirm run uses the config")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo, out = Path(args.repo), Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: results are never overwritten")
    cfg = yaml.safe_load((repo / STAGE2).read_text())
    doc = read_results(Path(args.methods))
    if doc["provenance"].get("git_dirty"):
        raise SystemExit(f"{args.methods} is marked dirty")
    def on_confirm_ladder(d: dict, what: str) -> None:
        if d["results"]["stage"] == "confirm" and Path(d["results"].get("ladder", "")).as_posix() != CONFIRM_LADDER:
            raise SystemExit(f"{what}: the confirm run is on {CONFIRM_LADDER}, not {d['results'].get('ladder')}")

    on_confirm_ladder(doc, "--methods")
    if args.n_boot is not None:
        if doc["results"]["stage"] == "confirm":
            raise SystemExit("--n-boot may not change the registered resamples of the confirm run")
        cfg["statistics"]["bootstrap_resamples"] = int(args.n_boot)
    tests = yaml.safe_load((repo / TESTS).read_text())
    m5, pick, fix3 = None, None, None
    if (args.pick or args.fix3) and not args.m5:
        raise SystemExit("--pick and --fix3 go with --m5")
    if args.m5:
        if doc["results"]["stage"] == "confirm" and not (args.pick and args.fix3):
            raise SystemExit("the confirm run with M5 needs --pick (development statistics) and --fix3 (H-M5c)")
        if args.pick:
            dp = read_results(Path(args.pick))
            if dp["provenance"].get("git_dirty") or dp["results"]["stage"] != "dev":
                raise SystemExit("--pick must be a clean DEVELOPMENT statistics file")
            if doc["results"]["stage"] == "confirm":
                committed_at_tag(Path(args.pick), repo)
            pick = dp["results"]["head_to_head_pick"]["pick"]
        if args.fix3:
            d3 = read_results(Path(args.fix3))
            if d3["provenance"].get("git_dirty") or d3["results"]["stage"] != doc["results"]["stage"]:
                raise SystemExit("--fix3 must be a clean methods file of the same stage")
            on_confirm_ladder(d3, "--fix3")
            fix3 = load_members(d3, repo)
        d5 = read_results(Path(args.m5))
        if d5["provenance"].get("git_dirty"):
            raise SystemExit(f"{args.m5} is marked dirty")
        if d5["results"]["stage"] != doc["results"]["stage"]:
            raise SystemExit("--m5 must be a methods file of the same stage")
        on_confirm_ladder(d5, "--m5")
        m5 = load_members(d5, repo)
        thresholds = {**doc["results"]["m1_thresholds"], "m5": d5["results"]["m1_thresholds"]["m5"]}
    else:
        thresholds = doc["results"]["m1_thresholds"]
    prov = provenance.collect(seed=0, config={"stage2": cfg, "tests": tests, "methods": args.methods, "m5": args.m5,
                                              "pick": args.pick, "fix3": args.fix3},
                              dataset_version=f"stage-2 methods outputs ({doc['results']['stage']})",
                              entry_point=__file__, repo_root=repo)
    code_at_start = provenance.code_fingerprint(repo)
    res = {"stage": doc["results"]["stage"], "bootstrap_resamples": int(cfg["statistics"]["bootstrap_resamples"]),
           **run(load_members(doc, repo), cfg, m5, thresholds, tests=tests, pick=pick, fix3=fix3)}
    if provenance.code_fingerprint(repo) != code_at_start:
        prov["git_dirty"] = True
        print("WARNING: code changed during the run; the result is written but marked dirty")
    out.parent.mkdir(parents=True, exist_ok=True)
    write_results(out, results=res, provenance=prov, allow_dirty=args.allow_dirty or prov["git_dirty"])
    print(f"p6_stage2_stats: wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
