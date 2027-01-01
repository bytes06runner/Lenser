"""Render D-476 from allowlisted historical summaries. No model, runner, or image imports."""
from fractions import Fraction as F
import json
from math import comb
from pathlib import Path
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
PARENT = "8e46c65ec651e496ccde98d83cbd798ced00d18a"
POLICY = ROOT / "configs/p6_s3_d476_design_v1.yaml"
NS = 10**9


def check(test, what):
    if not test:
        raise ValueError(what)


def frozen(path):
    data = (ROOT / path).read_bytes()
    check(data == subprocess.check_output(["git", "show", PARENT + ":" + path], cwd=ROOT),
          "changed historical input " + path)
    if path.endswith(".yaml"):
        return yaml.safe_load(data)
    rec = json.loads(data)
    check(rec["provenance"]["git_dirty"] is False, "dirty evidence")
    return rec["results"]


def design():
    p = yaml.safe_load(POLICY.read_bytes())
    check(p["parent"] == PARENT and p["executable"] is False and p["holdout"] == "sealed"
          and p["resources"]["authorized_extra_s"] == 0
          and p["localization"]["approval"] == "withheld", "release forbidden")
    check(p["classification"]["authorized_data"] == p["classification"]["eligible_weights"] == []
          and p["resources"]["conditional_extra_cpu_wall_s"] == 6*3600
          and p["resources"]["gpu_reserved_s"] == 3600, "unfunded design")
    sampler = p["localization"]["sampler"]
    check(len(set(sampler["seeds"])) == len(sampler["seeds"]) == 2
          and sampler["live_points"] == 400 and sampler["refinement_live_points"] == 800
          and sampler["likelihood_calls_cap_per_fit"] == 10**6
          and sampler["stop_dlogz"] == 0.1 and sampler["maximum_reported_logz_error"] == 0.25,
          "sampler limits")
    return p


def binom(n, prob, counts):
    p = F(prob)
    a, b = p.numerator, p.denominator
    return F(sum(comb(n, k)*a**k*(b-a)**(n-k) for k in counts), b**n)


def risk(d, law, extra):
    rules = law["decision"]
    learners = law["learning"]["methods"]
    original = learners + law["baseline"]["banks"]
    check(original == extra["core"] and extra["candidate"] == law["learning"]["candidate"]
          and extra["external"] == ["tsang_style_disk", "blind_grid_evidence"]
          and extra["external_lift_against_both"] is True
          and extra["upper_contrast"] == "paired_H_minus_swapped_H", "family changed")
    core = 3*len(original) + 2 + 4*(len(original)-1) + 2*(len(learners)-1)
    added = len(extra["external"])
    # Per challenger: one alarm, two discordance tails for each of J, nearest and lift.
    # Also the two reverse tails for an ordinary H/H comparison with Swapped.
    ranks, outcomes = 2*added, 7*added + 2
    c, cap = d["c"], rules["armwise_false_alarm_cap"]
    h = binom(c, cap, range(d["strict"]))
    l = binom(c, cap, range(d["loose"], c+1))
    a, b = F(extra["rank_tail"]), F(extra["extra_outcome_tail"])
    total = core*F(rules["tail"]) + ranks*a + outcomes*b
    check(core == d["tails"] and max(h, l) <= a and 0 < b <= F(rules["tail"])
          and total <= F(rules["family_error"]), "family risk or rank coverage")
    # For x alarms, U(x) <= cap iff the binomial CDF at cap is <= b.
    n = d["n"]
    limit = max(x for x in range(d["alarm"]+1) if binom(n, cap, range(x+1)) <= b)
    check(b < binom(n, cap, range(limit+2)), "alarm bound")
    return h, l, a, b, ranks, outcomes, total, limit


def budget(v, previous, schedule, d):
    b = v["ledger"]
    check(v["screen"] == v["physical_gate"] == "NO-GO" and v["parallel_complete"] == 0
          and v["effective_s"] is v["projection_s"] is v["recovery"] is None, "censoring changed")
    check(previous["left"] - sum(b[k] for k in ("debit", "earlier", "startup")) == b["left"]
          and b["gpu"] == previous["gpu"] and b["reserve"] == previous["reserve"]
          and b["learning"] == previous["learning"]
          and b["room"] + b["learning"] + b["reserve"] == b["left"], "funding")
    u = d["fits"] * schedule["replay"] * schedule["stress"]
    check(u == b["units"] and b["max_joint_ns"] == 2*b["room"]*NS//u
          and v["observed_ns"] == v["setup_ns"] + v["launch_ns"] + v["wait_ns"]
          and v["observed_ns"] > b["max_joint_ns"], "clock")
    calls = v["serial_call_ns"]
    overhead = v["serial_ns"] - sum(calls)
    check(overhead >= 0 and len(calls) == v["serial_jobs"] == 2*v["completed_pairs"]
          and min(calls) > 0, "serial history")
    check(u % 2 == 0, "incomplete joint unit")
    return (v["observed_ns"]*u//2, max(calls)*u, (max(calls)+overhead)*u), overhead


def seconds(ns):
    sign = "-" if ns < 0 else ""
    s, f = divmod(abs(ns), NS)
    return f"{sign}{s:,}.{f:09d}"


def ledger():
    policy = design()
    law = frozen("configs/p6_s3_d471_proposal_v1.yaml")
    d = frozen("results/p6/s3_d472_review_v1.json")["plan"]["design"]
    v = frozen("results/p6/s3_d475_review_v1.json")
    b, p = v["ledger"], policy["resources"]
    prev = frozen("results/p6/s3_d474_review_v1.json")["ledger"]
    earlier = frozen("results/p6/s3_d473_review_v1.json")["timing"]
    check(b["previous_ns"] == prev["previous_ns"] == max(earlier["batches_ns"])
          == earlier["worst_ns"] < b["max_joint_ns"], "inherited floor")
    cfg = frozen("configs/p6_s3_d475_v1.yaml")
    values, overhead = budget(v, prev, cfg["schedule"], d)
    h, l, a, e, ranks, outcomes, total, limit = risk(d, law, policy["localization"])
    reserve = b["learning"] + b["reserve"]
    extra = p["conditional_extra_cpu_wall_s"]
    check(d["images"] == 2*d["n"] + d["c"], "roster")
    integration = len(policy["localization"]["sampler"]["seeds"])
    maps = d["images"]
    no_refine = maps*(d["nodes"]+1)
    refined = no_refine + maps
    # Algebra only. The same net difference can have different precision.
    from scipy.stats import beta
    n, delta = d["n"], d["gain"]
    check((n-delta) % 2 == 0, "discordance extremes")
    def lower(loss):
        win = delta + loss
        return beta.ppf(float(e), win, n+1-win)-beta.isf(float(e), loss+1, n-loss)
    print(f"""# D-476 · Decision arithmetic

[Decision](../research/P6_D476.md) · [Design](../../configs/p6_s3_d476_design_v1.yaml) · [Reader](../../scripts/s3_d476.py)
· [D-475](P6_D475.md) · [D-472](P6_D472.md). Static accounting only.

## CPU wall seconds and GPU card seconds

CPU {prev['left']:,} − {b['earlier']} − {b['startup']} − {b['debit']} = **{b['left']:,}**.
Retain {b['learning']:,} learning/inference and {b['reserve']:,} common.
This leaves {b['room']:,} for {d['fits']:,} protected inputs × {cfg['schedule']['replay']} passes
× {cfg['schedule']['stress']} stress = {b['units']:,} units.
The joint ceiling is floor(2 × {b['room']:,} × 10⁹ / {b['units']:,}) = {b['max_joint_ns']:,} ns.
The censored poll was {v['observed_ns']:,} ns. No completed joint timing.
GPU {b['gpu']:,} includes {p['gpu_reserved_s']:,} reserved outside learning,
leaving at most {b['gpu']-p['gpu_reserved_s']:,} before other costs. No transfer.
Retain separate {cfg['runtime']['peak_bytes']:,} byte memory and {cfg['runtime']['disk_bytes']:,} byte disk limits.

|Accounting case|Protected s|With both envelopes s|Above current CPU s|
|---|---:|---:|---:|""")
    for name, val in zip(("Stopped rule · lower bound only", "Serial longest call · no overhead",
                          "Serial quote scenario · repeated overhead"), values):
        print(f"|{name}|{seconds(val)}|{seconds(val+reserve*NS)}|{seconds(val-b['room']*NS)}|")
    print(f"""
Core only. Serial sensitivity uses the slowest of {v['serial_jobs']} circular calls
({seconds(max(v['serial_call_ns']))} s). In the quote scenario charge the **entire**
serial interval outside calls ({seconds(overhead)} s) on every unit.
This deliberately repeats cold costs. It bounds neither unseen solver tails nor
unmeasured stages. A conditional additional {extra:,} CPU wall s would bring
the envelope to {b['left']+extra:,} s, leaving {seconds((b['room']+extra)*NS-values[-1])} s
in that scenario before any additional costs. Authorized increase {p['authorized_extra_s']} s.
External fits and training, classification, representative rendering, verification,
storage and sustained solver tails remain unpriced. Debit GPU session wall time
to CPU too. No overlap credit. No total runtime or minimum sufficient allocation is known.

## Blind comparison

|Core item|Frozen value|
|---|---:|
|Training pairs|{d['train']:,}|
|Calibration groups, descending H/L|{d['c']}, {d['strict']}/{d['loose']}|
|Evaluation pairs, sites per map|{d['n']}, {d['nodes']}|
|Core smooth alarms per arm at most|{d['alarm']}|
|Paired hits and positive lifts at least|{d['floor']}, {d['lift']}|
|Net wins per primary contrast at least|{d['gain']}|

[Decision rules](../research/P6_D476_localization.md). Counts alone are insufficient.
Keep {d['tails']} × {law['decision']['tail']} = {d['spend']} for the original family.
For each additional method exact binomial rank-tail risks are
{float(h):.12f} and {float(l):.12f} at the same H/L ranks.
Reserve {ranks} × {float(a):g} for those tails, {outcomes} × {float(e):.7f}
for additional outcome bounds. Total ≤ **{float(total):.5f}** by union bound.
The tighter external smooth limit permits at most **{limit}** alarms per challenger.
The core limit is unchanged. See the [pinned proposal](../../configs/p6_s3_d471_proposal_v1.yaml).

Design sensitivity only. At the minimum net advantage, holding all groups
in the denominator, the external adjusted lower bound is {lower(0):.5f}
with no reverse switches and {lower((n-delta)//2):.5f} if every group
switches. No outcomes were generated. The observed margin alone can fail.

Per integration, {maps:,} × ({d['nodes']} site fits + smooth) gives
{no_refine:,} fits, rising to {refined:,} if every image has a unique
winner to refine. With {integration} independent integrations reserve up to
{refined*integration:,} fits and {refined*integration*cfg['schedule']['replay']:,} with exact replay.
Including timing stress plan for {refined*integration*cfg['schedule']['stress']*cfg['schedule']['replay']:,}
fit units before fixtures or implementation checks. Stress is a reservation
factor. The learned challenger would
require {d['steps']:,} updates and {d['images']:,} blind maps before replay.
Work counts give no seconds per fit. None are charged as completed work.""")


def manuscript():
    design()
    first = frozen("results/p5/confirmatory_v1.json")["confirmatory"]
    desc = frozen("results/p5/descriptive_v1.json")
    s = frozen("results/p6/stage2_stats_confirm_v1.json")
    idx = frozen("results/p6/s3_d475_index_v1.json")
    names = ("resnet18_pt", "resnet18_scratch", "vit_tiny")
    key = "F5_pyhalo_0.025"
    gap = {r["model"]: r for r in first["tests"] if r["hypothesis"] == "P-1"}
    check(set(gap) == set(names) and all(t["supported"] for t in gap.values())
          and not any(t["supported"] for t in first["tests"] if t["hypothesis"] == "P-2"),
          "registered contrasts")
    controls = desc["blind_floor"]["rungs"]
    rep = s["m0_replication"]["per_unit"]
    counts = []
    for m in names:
        ids = set(controls) - {"R0"}
        below = sorted(k for k in ids if s["descriptive"]["M0/"+m][k]["brier"] < 2/3)
        check(below == sorted(rep[m]["rungs_below"]) and len(ids) == rep[m]["n_rungs"]
              and len(ids)-len(below) == rep[m]["n_at_or_above"], "replication")
        counts.append(f"{len(ids)-len(below)}/{len(ids)}")
    check(s["m0_replication"]["replicated"] and desc["blind_floor"]["converged"]
          and all(not v["yes"] for k in ("verdict_posthoc", "verdict_retraining")
                  for v in s[k].values()), "verdict")
    train = s["verdict_retraining"]["M5"]
    check(not train["r0_ok"] and not train["unseen_families_fixed"]
          and s["labels"]["M5/resnet18_pt"][key] == "helps", "M5")
    print(f"""# When confident lens classifications select the wrong sample

Anonymous ICML outline and IAU FM12 working abstract · Simulation study

## ICML abstract

In strong-lens simulations, a classifier can lose a physical class while assigning high confidence to its predictions. We test probability reliability across changes in the foreground lens, source population and observing conditions. With broader lens diversity, recall of simulated vortices fell and the confidence–precision gap among vortex predictions grew across all tested architectures. In a prespecified descriptive replication on fresh images, pretrained and scratch residual ensembles and a small vision transformer scored at least as poorly as uniform probabilities by mean Brier score on {counts[0]}, {counts[1]} and {counts[2]} shared shifts, respectively. None of the interventions met its overall registered criterion. We propose that survey simulation audits report which physical classes still receive answers alongside aggregate error.

## ICML main text

**Question and contribution.** Domain adaptation can improve classification across simulated lens populations (Alexander et al.). Temperature scaling addresses confidence on validation-like samples (Guo et al.). Shift benchmarks ask when uncertainty deteriorates (Ovadia et al.), and selective classification trades coverage for risk (Geifman & El-Yaniv). Here we connect predicted-class precision, true-class recall and the class composition of accepted cases under controlled lensing shifts. The replication tests whether a previously noticed probability failure recurs on fresh draws. This synthesis is retrospective. It makes no priority claim.

**Design.** Train on a reference distribution of smooth, cold dark matter (CDM) and vortex simulations. Freeze probability ensembles before varying optics, noise, foreground diversity, source morphology, subhalo populations and combined conditions. Retain paired lens identities when changing conditions. Separate the first evaluation from the fresh study. Previously defined shifts remain familiar even when pixels are new. Ensembles are fixed and repeated conditions are dependent. No interpretation as independent survey replications.

**Table A · Calibration and class loss in the initial study.** On the largest lens-diversity shift, define gap as mean maximum probability minus precision among vortex predictions. Recall conditions on true vortices. The joint test uses the larger one-sided p-value from paired McNemar recall loss and bootstrap gap growth, with Holm correction across {first['n_tests']} tests. Intervals describe gap growth only and are pointwise. The separate test for greater growth than the CDM gap lacked support.

|Ensemble|Recall reference → shift|Gap growth [95% interval]|Joint Holm p|
|---|---:|---:|---:|""")
    labels = ("Pretrained residual", "Scratch residual", "Small transformer")
    for name, m in zip(labels, names):
        row = gap[m]
        ac, ci = row["accuracy_part"], row["gap_part"]
        print(f"|{name}|{ac['accuracy_ref']:.4f} → {ac['accuracy_shift']:.4f}|"
              f"{ci['estimate']:.4f} [{ci['lo']:.4f}, {ci['hi']:.4f}]|{row['p_holm']:.4f}|")
    print("""
**Table B · What scalar image statistics explain.** The initial descriptive logistic control uses total brightness, quantiles, radial profile, ring radius and ellipticity after per-image scaling. It has no explicit lens model. A strictly flux-only result is unavailable. The control cannot establish what a network learned. Show all conditions in the supplement. Illustrative rows below use class-stratified lens bootstrap intervals for the control alone. Repeated sources can narrow them.

|Accuracy|Scalar control [95% interval]|Pretrained residual|Scratch residual|Transformer|
|---|---:|---:|---:|---:|""")
    for label, k in (("Reference", "R0"), ("Mild added noise", "F2_noise_x2")):
        row = controls[k]
        ci = row["accuracy_interval"]
        print(f"|{label}|{row['accuracy']:.4f} [{ci['low']:.4f}, {ci['high']:.4f}]|"
              + "|".join(f"{desc['model_accuracy'][m][k]:.4f}" for m in names) + "|")
    r0 = s["r0_noninferiority"]["M5/resnet18_pt"]
    print(f"""
**Fresh evaluation.** Multiclass Brier is the mean squared Euclidean distance between the probability vector and one-hot label. Uniform probabilities give 2/3. It reflects discrimination as well as calibration. The abstract counts only shared shifts. The original observation was exploratory. Its fresh descriptive replication was prespecified. No matched scalar control is available on these fresh images.

**Interventions.** Distinguish changes in confidence, last-layer uncertainty, calibration before pooling, selective answering and retraining under randomized conditions. Report the full families, Holm decisions, seed agreement and clean safeguards. For the pretrained residual model, randomized retraining helped but did not fix the fiducial subhalo-population shift. It fixed no unseen family under the prespecified rule. The clean one-sided 95% upper limits were {r0['accuracy_drop_upper95']:.4f} for accuracy loss and {r0['wcb_increase_upper95']:.4f} for worst-class Brier increase. The clean safeguard failed.

**Figure C · Which examples remain?** Feature-based abstention (M1) ranks class-relative distances using a frozen clean validation reference and acceptance threshold. It leaves probabilities unchanged. The table shows the fresh fiducial subhalo-population shift. The final columns are a separate post hoc audit of true CDM refusals with no new uncertainty estimates. The clean fractions are approximate. Missing class counts stay missing.

|Ensemble|All-case error before refusal|Answered|Error among answers|CDM refused on shift|CDM refused on clean|
|---|---:|---:|---:|---:|---:|""")
    for name, m in zip(labels, names):
        r = s["m1_fix"]["M1/"+m+"/"+key]
        a = idx["refusals_from_posthoc_audit"].get(m)
        refusal = (f"{a['refused']:,}/{a['total']:,}|about {a['clean_approx_pct']}%"
                   if a else "unavailable|unavailable")
        print(f"|{name}|{r['error_rate']:.4f}|{r['coverage']:.4f}|{r['selective_risk']:.5f}|{refusal}|")
    print(f"""
**Interpretation and supplement.** Low conditional error coexists with near-total exclusion of one true class in the residual ensembles. Competing explanations include weak information in the simulator, changed class mixtures and brightness sensitivity. Report gaps with predicted counts, class recall, risk–coverage curves where archived, and undefined cells wherever denominators vanish. Preserve failed contrasts and the exploratory within-class reversal of pooled rankings. Keep the initial signal-ranking subset explicit ({idx['p3_used']:,} lens-condition rows, {idx['p3_outside']:,} outside by design, {idx['p3_nonfinite']} nonfinite exclusions). Resample paired lenses within class and use source clusters where the fresh analysis specifies them. The auxiliary observed-source training and validation sets shared source identities. Its test sources were separate. Record the earlier export interruption, aggregate significance counts visible before deterministic repair, and unchanged aggregate counts afterward.

**Limitations and release.** Synthetic labels, idealized instrument models and reused shift definitions limit generalization. An observed background inside a simulated lens remains a simulation. This study measures neither blind localization nor an observed dark matter signal. An independent paired localization hypothesis remains untested. Verify simulator attribution, image licences, weight terms and anonymized supplement metadata before release. Withhold uncleared assets.

### Impact statement

A catalogue selected by confidence can preferentially omit an entire simulated population. Using such a catalogue to infer cosmic abundance without an independently measured selection function risks biased conclusions. Release aggregate diagnostics and simulation recipes where permitted. Avoid transferring operating thresholds to survey images.

### AI Disclosure Statement

Generative AI assisted with hypotheses, mathematical reasoning, experimental design, literature synthesis, code and test generation, analysis checks and drafting. Automated reviewers challenged calculations and interpretation. These checks do not constitute independent human replication or scientific peer review. Authors remain responsible for verifying claims, originality, permissions and citations.

## IAU FM12 draft

**When a strong-lens classifier loses a class under changing observing conditions**

For surveys such as Euclid and Rubin, confidence in a simulated lens label can be misleading when the foreground population changes. We compared residual networks and a vision transformer on simulated smooth lenses, cold dark matter substructure and vortices. We paired lenses across observational shifts, assessed calibration by predicted class, and measured recall by true class. We included a control based on scalar brightness and shape and examined the trade-off between error and the fraction of images retained. With broader lens diversity, vortex recall fell while confidence increasingly exceeded precision among vortex predictions. In a prespecified descriptive replication with fresh images, the ensembles scored no better than uniform probabilities by mean Brier score on most shared shifts. No intervention met its overall registered criterion. We recommend reporting class coverage alongside error when using simulations to design survey selection. This work does not estimate subhalo abundance or detect dark matter in survey data.

**Presenter note outside the abstract.** Show the descriptive control in Table B and post hoc refusal counts in Figure C with their original status. Retain the disclosure above in the submission materials.

## Primary references

- [Alexander et al., domain adaptation for simulated strong lenses](https://arxiv.org/abs/2112.12121)
- [Guo et al., calibration of modern neural networks](https://arxiv.org/abs/1706.04599)
- [Ovadia et al., predictive uncertainty under shift](https://arxiv.org/abs/1906.02530)
- [Geifman & El-Yaniv, selective classification](https://arxiv.org/abs/1705.08500)""")


def figure():
    """Figure C, aggregate fractions only. No heatmaps, scores, or individual records."""
    design()
    s = frozen("results/p6/stage2_stats_confirm_v1.json")["m1_fix"]
    refused = frozen("results/p6/s3_d475_index_v1.json")["refusals_from_posthoc_audit"]
    print('<svg xmlns="http://www.w3.org/2000/svg" width="960" height="317" viewBox="0 0 960 317" role="img" aria-labelledby="title desc">')
    print('<title id="title">Who gets an answer under a subhalo population shift?</title>')
    print('<desc id="desc">Errors and answer rates among all classes, followed by post hoc refusals within true CDM. Fractions printed beside each bar.</desc>')
    print('<rect width="960" height="317" fill="white"/><g font-family="sans-serif" fill="#162941">')
    def label(x, y, value, size=15, weight=400):
        print(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{value}</text>')
    label(20, 32, "Who gets an answer under a simulated subhalo population shift?", 23, 700)
    for j, heading in enumerate(("Original error", "Answered", "Error if answered", "True CDM refused")):
        label(210+185*j, 75, heading, 15, 700)
    for i, (m, name) in enumerate(zip(("resnet18_pt", "resnet18_scratch", "vit_tiny"),
                                      ("Pretrained residual", "Scratch residual", "Small transformer"))):
        r, a = s["M1/"+m+"/F5_pyhalo_0.025"], refused.get(m)
        y = 110 + i*50
        label(20, y, name)
        for j, v in enumerate((r["error_rate"], r["coverage"], r["selective_risk"],
                               a["refused"]/a["total"] if a else None)):
            x = 210+185*j
            if v is None:
                label(x, y, "Unavailable")
                continue
            check(0 <= v <= 1, "invalid fraction")
            color = ("#415771", "#147569", "#415771", "#ab4d1c")[j]
            print(f'<rect x="{x}" y="{y-11}" width="98" height="12" fill="#e3e9ef"/>')
            print(f'<rect x="{x}" y="{y-11}" width="{98*v:.4f}" height="12" fill="{color}"/>')
            label(x+104, y, f"{v:.5f}" if j == 2 else f"{v:.4f}", 14)
    label(20, 260, "Each bar spans 0 to 1. Original error and answer rate use all images. Conditional error uses answered images only.")
    label(20, 287, "The last column shows post hoc refusal within true CDM. The transformer breakdown is unavailable. Point estimates only.")
    print("</g></svg>")


if __name__ == "__main__":
    {"ledger": ledger, "manuscript": manuscript, "figure": figure}[sys.argv[1]]()
