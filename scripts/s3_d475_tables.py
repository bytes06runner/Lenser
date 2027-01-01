"""Build the D-475 ledger and evidence key from audited, committed aggregates."""
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_d475_report as report
from scripts.s3_d475_report import a, git, require, NS

REVIEW="a5940066c18418bdf7686fa72815b65d8e923ef6"


def archive():
    require(report.OUT.read_bytes()==git("show",REVIEW+":"+str(report.OUT.relative_to(ROOT))),
            "uncommitted review")
    return report.verified()


def ledger():
    v=archive()
    r,cfg,_,_,info=report.archive()
    b=v["ledger"]
    cap=b["max_joint_ns"]
    u=v["shell"]["ack"]["usage"]
    cold=a.smoke()
    previous=b["left"]+b["debit"]+b["earlier"]+b["startup"]
    print(f"""# D-475 · Physical pipeline and CPU ledger

**{v['physical_gate']} for this schedule. Scientific screen {v['screen']}.**
[Startup receipt](../../results/p6/s3_d475_start_v1.json) ·
[Registered protocol](../research/P6_D475_cpu.md) ·
[Run](../../results/p6/s3_d475_cpu_v1.json) ·
[Review and clocks](../../results/p6/s3_d475_review_v1.json) ·
[Reader](../../scripts/s3_d475_report.py) · [Audit](../audits/P6_D475_review.md).

## Measured charges and reserved wall time

|Stage|Elapsed seconds|Debit seconds|
|---|---:|---:|
|Pre-registration checks including the failed path lookup|{v['offline_ns']/NS:.9f}|{b['earlier']}|
|Startup through receipt acknowledgement|{r['preliminary']['startup']['elapsed_ns']/NS:.9f}|{b['startup']}|
|Physical attempt including preflight through receipt acknowledgement|{v['wall_ns']/NS:.9f}|{b['debit']}|

Earlier checks by receipt, in seconds
{', '.join(k+' '+format(t['elapsed_ns']/NS,'.9f') for k,t in r['preliminary']['offline'].items())}.
The inventory exit was {r['preliminary']['offline']['inventory']['exit']}.
The corrected manifest and verification exited cleanly.
The negative control raised the expected configuration warning with
Astropy {info['dependencies']['astropy']['version']}. The corrected controller
and {len(cold['slots'])} children validated {cold['directories']} private
directories and {len(info['dependencies'])} installed package records.
Startup peak accounting was {cold['peak']:,} bytes.

The previous balance of {previous:,} s falls to {b['left']:,} s.
Keep {b['learning']:,} s for learning and {b['reserve']:,} s in common
reserve. Protected room is {b['room']:,} s for
{cfg['schedule']['protected_count']:,} exposures × {cfg['schedule']['replay']} passes
× {cfg['schedule']['stress']} timing stress = {b['units']:,} units.
The exact per-exposure ceiling is {b['room']}/{b['units']} s
(approximately {b['limit_s']:.12f} s). Unchanged GPU balance
{b['gpu']:,} s. No GPU use or transfer of credits.

## Why the run stopped

|Protected time component|Nanoseconds|
|---|---:|
|Controller and projection setup|{v['setup_ns']:,}|
|Concurrent startup and staging through dispatch|{v['launch_ns']:,}|
|Dispatch to the watchdog observation|{v['wait_ns']:,}|
|Charged when stopped|{v['observed_ns']:,}|
|Slowest prior protected batch floor|{b['previous_ns']:,}|
|Integer ceiling for two exposures|{cap:,}|
|Observed excess over that integer ceiling|{v['over_ns']:,}|

The exact rule is B × {b['units']:,} ≤ 2 × {b['room']:,} × 10⁹,
where B is the larger protected duration in nanoseconds. Even the incomplete
duration would require at least {v['observed_ns']*b['units']/(2*NS):,.9f} s
under this worst-batch rule. This is a lower bound on the rule's charge.
**No completed concurrent duration or full-screen runtime is available.**
The watchdog polls before reading outputs. The overrun is the excess
at that poll. It cannot tell us the speedup needed or the cause inside a worker.

|Other physical-attempt intervals, counted once|Seconds|
|---|---:|
|Physical imports, exclusions and optical controls|{v['init_ns']/NS:.9f}|
|Generation and anonymous staging|{v['stage_ns']/NS:.9f}|
|Serial reference including its startup and shutdown|{v['serial_ns']/NS:.9f}|
|Termination and receipt after timeout|{v['stop_ns']/NS:.9f}|

The physical attempt consumed {u['cpu']:.6f} aggregate CPU seconds.
The sampled peak across {u['samples']:,} checks was {u['rss_sample']:,} bytes.
The conservative process peak sum was {u['peak_sum']:,} bytes.
Sampled scratch of {u['disk']:,} bytes plus inherited storage of
{b['storage']:,} bytes totals {u['disk']+b['storage']:,} bytes.
Short transients can escape sampling. Terminated workers do not bound
the peak of a completed schedule.

## Coverage and limits

The history scan covered {info['files']:,} permitted files,
{info['history_count']:,} distinct hash strings including reserved keys,
and the [new excluded groups](../../configs/p6_s3_d475_manifest_v1.json).
No recording of unarchived external use is implied.

|Control|Evidence|
|---|---|
|Circular injected and smooth fixtures|{v['completed_pairs']}/{cfg['controls']['pair_count']} passed the recorded physical checks.|
|Signed deflection quadrature|Maximum relative discrepancy {v['max_deflection']:.9g}.|
|Unlensed unit flux|Maximum absolute discrepancy {v['max_flux']:.9g}.|
|Sampling convergence|Maximum clean relative change {v['max_clean']:.9g}, paired change {v['max_change']:.9g}.|
|Coordinate, PSF, count, ray, intensity and mixing checks|Largest absolute numerical residual over heterogeneous checks {v['algebra_max']:.9g}. All noise-moment and zero-mass flags passed.|
|Serial Guarded scores, both mass planes|{v['serial_jobs']} anonymous inputs, {v['attempts']} fit attempts, {v['warnings']} recorded warnings. Largest recorded scalar replay difference {v['replay_max']:.9g}.|
|Concurrent and swapped assignment|{v['parallel_complete']} protected batches accepted. Exchange unreached. Parity unknown.|
|Recovery and false alarms|Never measured. No training or unsealing.|

Serial calls ranged from {min(v['serial_call_ns'])/NS:.9f} to
{max(v['serial_call_ns'])/NS:.9f} s excluding dispatch and setup.
No extrapolation to noncircular sources, solver tails, full-stage
memory, scratch, sustained throughput or scientific results.""")


def evidence():
    """Read only committed aggregate analyses. Never load observations or predictions."""
    def source(name):
        path="results/"+name+"_v1.json"
        raw=(ROOT/path).read_bytes()
        require(raw==git("show","HEAD:"+path),"modified evidence")
        rec=json.loads(raw)
        require(not rec["provenance"]["git_dirty"],"dirty inputs")
        return rec["results"]
    from scripts import s3_d475_index as key
    idx=key.verified()
    require(idx==source("p6/s3_d475_index"),"index drift")
    c=source("p5/confirmatory")["confirmatory"]
    desc=source("p5/descriptive")
    s=source("p6/stage2_stats_confirm")
    units=sorted(desc["model_accuracy"])
    dim=desc["blind_floor"]["rungs"]
    require(desc["blind_floor"]["converged"] and set(units)==set(s["m0_replication"]["per_unit"]),"coverage")
    b=dim["R0"]["accuracy_interval"]
    print(f"""# Evidence for the anonymous draft · ICML and IAU working table

Internal source key only. Remove identifying links before anonymous circulation.
[Outline](../research/P6_D475_outline.md) · [Claim register](../claims.md)
· [P5 recheck](../audits/P5_recheck.md) · [P6 recheck](../audits/P6_recheck.md).

## A1 · Same images, different classifiers

[First evaluation](../../results/p5/descriptive_v1.json) · C017 · descriptive.
All numbers are fractions. The brightness-only logistic control used only
clean training statistics. Brackets give its {100*b['level']:g}% percentile interval
from {b['resamples']:,} true-class-stratified lens resamples. Network entries
are ensemble accuracy estimates. These intervals do not test the difference
between classifiers. Reused sources can narrow lens-level intervals.
No brightness control is inferred for the fresh evaluation.

|Condition|Brightness only [interval]|{"|".join(units)}|
|---|---:|---:|---:|---:|""")
    for name in ["R0"]+sorted(set(dim)-{"R0"}):
        row=dim[name]
        ci=row["accuracy_interval"]
        require((ci["level"],ci["resamples"],ci["undefined_resamples"])==(b["level"],b["resamples"],0),
                "brightness interval")
        values="|".join(f"{desc['model_accuracy'][u][name]:.4f}" for u in units)
        print(f"|{name}|{row['accuracy']:.4f} [{ci['low']:.4f}, {ci['high']:.4f}]|{values}|")
    print(f"""
### Calibration under the original shifts

[Registered hypotheses](../preregistration.md) · [complete results](../../results/p5/confirmatory_v1.json) · C015.
Gap is confidence minus precision **among predictions of the class**.
P-1 combines loss of true vortex recall with growth in the vortex gap
under F3-large. Its interval describes the gap component. P-2 compares
that growth to CDM gap growth. P-3 compares refit and oracle S/N for
ranking correct answers. P-4 measures the change in the predicted CDM gap
on F5-fiducial. P-5 measures the vortex gap after temperature scaling on
F3-large. P-6 compares prior-aware S/N and confidence for ranking correct
answers pooled over CDM and vortex images. C2 tests the share of CDM
images below the refit S/N cutoff.

{c['n_tests']} tests, Holm family level {c['alpha']}, {c['bootstrap_resamples']:,}
paired bootstrap resamples for applicable contrasts. Intervals are pointwise.
P-3 includes {idx['p3_used']:,} lens-condition rows. The planned F2 subset
excluded {idx['p3_outside']:,} rows. Nonfinite exclusions numbered {idx['p3_nonfinite']}.
[Secondary index](../../results/p6/s3_d475_index_v1.json) ·
[underflow and missingness audit](../audits/P5_audit.md#low).
Resample lenses within class and keep repeated conditions together for
pooled analyses. The seed column counts members with the specified effect.
A dash indicates an inapplicable measure or missing interval. C2 uses an exact upper bound on the adjusted binomial tail.
Supported model comparisons reached the bootstrap resolution floor.
Adjusted p-values are rounded for display.

|Hypothesis|Model|Estimate [95% interval]|Holm p|Seeds|Supported|Nonfinite exclusions|
|---|---|---:|---:|---:|---|---:|""")
    require(len(c["tests"])==c["n_tests"],"incomplete registered family")
    for row in c["tests"]:
        ci=row.get("gap_part",row)
        span=f" [{ci['lo']:.4f}, {ci['hi']:.4f}]" if 'lo' in ci else ""
        seeds=f"{row['seeds_with_effect']}/{row['n_seeds']}" if 'n_seeds' in row else "—"
        adj=(f"&lt; 1e{idx['c2_adjusted_p_below_power']}" if row["hypothesis"]=="C2"
             else f"{row['p_holm']:.3g}")
        missing=idx["p3_nonfinite"] if row["hypothesis"]=="P-3" else row.get("n_missing_information","—")
        print(f"|{row['hypothesis']}|{row['model'] or '—'}|{row['estimate']:.4f}{span}|{adj}|{seeds}|"
              f"{row['supported']}|{missing}|")
    print("""
## A2 · Fresh simulated evaluation

[C022–C024](../claims.md) · [registered replication](../../results/p6/stage2_stats_confirm_v1.json).
Lower multiclass Brier is better. The uniform forecast scores 2/3.
Count only conditions shared with the first evaluation. The original
pattern was post hoc. The fresh replication was prespecified and
descriptive. Conditions share examples and are not independent trials.

|Frozen ensemble|At or above uniform|Below uniform|
|---|---:|---|""")
    common=set(dim)-{"R0"}
    for unit in units:
        rep=s["m0_replication"]["per_unit"][unit]
        below=sorted(k for k in common if s["descriptive"]["M0/"+unit][k]["brier"]<2/3)
        require(len(common)==rep["n_rungs"] and sorted(rep["rungs_below"])==below
                and len(common)-len(below)==rep["n_at_or_above"],"replication aggregate")
        print(f"|{unit}|{rep['n_at_or_above']}/{len(common)}|{', '.join(below)}|")
    print(f"""
## A3 · Remedy decisions

[Predeclared rules](../preregistration_v2.md) · [all estimates and intervals](../../results/p6/stage2_stats_confirm_v1.json).
M0 is the fixed ensemble. M1 can decline an answer. M2 uses a last-layer
Laplace approximation. M4 calibrates before pooling. M5 randomizes training
conditions and M6 adds abstention to M5. Each tested remedy has
its own Holm family at 0.05/3 over matched comparisons.
Use {s['bootstrap_resamples']:,} paired resamples stratified by class,
clustered by source on F4 and R4. Models are fixed. Require agreement
in at least four of five seeds for directional labels. Family counts below
apply the additional fix criteria. M1 and M6 use area under the generalized risk–coverage curve.
M5 and M6 counts cover unseen families only. M6 inherits the M5 clean gate.
M1 leaves probabilities unchanged and has no clean non-inferiority test.

|Method|Families fixed by architecture or unseen count|Clean gate|Overall criterion|
|---|---|---|---|""")
    for section in ("verdict_posthoc","verdict_retraining"):
        for name,row in s[section].items():
            counts=(", ".join(f"{u} {row['families_fixed'][u]}" for u in units)
                    if "families_fixed" in row else str(row["unseen_families_fixed"]))
            gate="N/A" if name=="M1" else row["r0_ok"]
            print(f"|{name}|{counts}|{gate}|{row['yes']}|")
    print("""
M1 on F5-fiducial illustrates why conditional error needs coverage.
These are all-class summaries. Class composition is a separate
[post hoc audit, C023](../audits/P6_recheck.md), including clean CDM refusals.

|Model|Fraction answered|Error among answers|Error without abstention|
|---|---:|---:|---:|""")
    for unit in units:
        r=s["m1_fix"]["M1/"+unit+"/F5_pyhalo_0.025"]
        risk="undefined" if r["selective_risk"] is None else f"{r['selective_risk']:.5f}"
        print(f"|{unit}|{r['coverage']:.4f}|{risk}|{r['error_rate']:.4f}|")
    print("""
The following counts transcribe [the original audit, C023](../audits/P6_recheck.md)
via the [secondary index](../../scripts/s3_d475_index.py). They are
post hoc, without a new analysis of predictions. Clean percentages
are approximate. The audit lacks an equivalent transformer breakdown.

|M1 model|True CDM declined on F5-fiducial|Clean true CDM declined|
|---|---:|---:|""")
    for unit,rec in idx["refusals_from_posthoc_audit"].items():
        print(f"|{unit}|{rec['refused']:,} / {rec['total']:,}|about {rec['clean_approx_pct']}%|")
    print("""
## A4 · Can a pooled ranking hide different class behaviour?

[First evaluation post hoc breakdown](../../results/p5/posthoc_v1.json) · C016 and C018.
Each cell reports AUC for predicting a correct classification on F3-large,
**confidence / prior-aware signal-to-noise**. The registered P-6 contrast
above is pooled. The within-class interpretation is post hoc. True-class
membership and oracle signal estimates cannot serve as deployment inputs.

|Model|Pooled|True CDM|True vortex|
|---|---:|---:|---:|""")
    for row in c["tests"]:
        if row["hypothesis"]=="P-6":
            def pair(x):
                return f"{x['auc_confidence']:.4f} / {x['auc_information']:.4f}"
            print(f"|{row['model']}|{pair(row)}|{pair(row['per_class']['cdm'])}|{pair(row['per_class']['axion'])}|")
    print("""
P-4 tests a change in the gap among CDM predictions. The table below
examines their composition post hoc. All true CDM images on the fiducial
condition were assigned to the smooth class. Low signal after a flexible
refit coexisted with high oracle and approximate linear-Gaussian prior-aware
signal under the fixed lens. See the C2 context in the linked record.

|Model|Condition|Predicted CDM|True smooth|True CDM|True vortex|
|---|---|---:|---:|---:|---:|""")
    post=source("p5/posthoc")
    require(post["classes"]==["no_sub","cdm","axion"],"class order")
    for unit in units:
        for rung in ("R0","F5_pyhalo_0.025"):
            row=post["composition"][unit][rung]
            pred=row["predicted"]["1"]
            counts=pred["true_class_counts"]
            require(sum(counts)==pred["n"] and (rung=="R0" or
                    row["true"]["1"]["predicted_shares"][0]==1),"composition")
            print(f"|{unit}|{rung}|{pred['n']}|{'|'.join(map(str,counts))}|")
    print("""

## A5 · Calibration methods

[C019–C021](../claims.md) · [Pooled temperature and ensemble comparisons](../../results/p6/s5_fix1_fix2_v1.json)
· [order sensitivity](../../results/p6/posthoc_v1.json)
· [blur and noise temperature](../../results/p6/s5_fix5_v1.json).
Negative log loss can move substantially near the probability floor.
Pooling has a convexity advantage over the average individual loss.
Neither observation demonstrates recovery of physical information.

## A6 · Retraining and the limits of the apparent gains

[Pretrained residual model](../../results/p6/diagnosis_v1.json) · C027–C029.
Worst-class Brier change is M5 minus the frozen M0. Negative favours M5.
Intervals are pointwise paired bootstrap intervals, distinct from the
simultaneous decision rule. Training coverage is descriptive. A method
can improve a score and still miss the absolute or family criteria.

|Shift|Training coverage|M5 worst-class Brier|Change [95% interval]|Registered label|
|---|---|---:|---:|---|""")
    diagnosis=source("p6/diagnosis")
    rows={v["rung"]:v for v in diagnosis["rows"]}
    for item in s["families"]["M5"]:
        name=item["rung"]
        q=item["test"]
        lo,hi=q["ci95"]
        require(abs(item["value"]-s["descriptive"]["M0/"+item["unit"]][name]["worst_class_brier"]
                    -q["estimate"])<1e-12,"paired contrast")
        print(f"|{name}|{rows[name]['m5_coverage']}|{item['value']:.4f}|"
              f"{q['estimate']:+.4f} [{lo:+.4f}, {hi:+.4f}]|{item['label']}|")
    upper=s["r0_noninferiority"]["M5/resnet18_pt"]
    print(f"""
On clean images, the one-sided upper bounds for the M5 worst-class
Brier increase and accuracy drop were {upper['wcb_increase_upper95']:.4f}
and {upper['accuracy_drop_upper95']:.4f} respectively.
The clean safeguard failed. No matched new brightness-only comparison
was available for these fresh images. The instrument-grid and contrast
decisions are in the same confirmation record under `control_reading`.
The additional augmentation comparison did not meet its joint criterion.
On the optical survey simulation the pooled comparison was significant
but lacked agreement across seeds. See [C028](../audits/P6_recheck.md).

## A7 · Limits on generalization

[Within-condition and fixed-lens experiments](../../results/p6/stage2_checks_v1.json)
· C025 and C026 · [source and rights notes](../data_cards.md)
· [selection and serialization history](../audits/P6_recheck.md).
Repeated source identities across training and validation in the
observed-source auxiliary check affect checkpoint selection. Its test
galaxies were separate. The binary auxiliary experiment fixed the lens.

## A8 · Localization evidence kept separate
""")
    v=archive()
    print(f"""|Evidence|Measured result|Permitted inference|
|---|---|---|
|[Physical engineering](P6_D475.md)|{v['completed_pairs']} excluded circular pairs passed controls. {v['serial_jobs']} serial jobs, {v['parallel_complete']} protected batches accepted. Overall {v['physical_gate']}.|Configuration and serial evidence only.|
|Prospective blind detection on independent simulations|No training, no calibrated arms and no recovery estimate.|Paired-control hypothesis untested.|
|[Historical injections on observed source light](P6_D474_evidence.md#historical-comparison-on-the-same-development-galaxies)|Exploratory Guarded results and galaxy-bootstrap intervals only.|Previously examined sources and simulated lenses.|
|Fresh observed-source injections|Unrun.|Rights, identity, light attribution and independence remain mandatory.|
|Actual observations|No validated result.|No detection claim.|

The [earlier table](P6_D474_evidence.md) supplies the development
denominators and uncertainty. The [comparison inventory](../research/P6_D474_evidence.md)
specifies implementation and licensing limitations. No paired external
comparison has been run. [Prospective screen specification](../research/P6_D472_screen.md).
The calibration and shift findings in A1–A7 stand independently of this proposal.""")


if __name__=="__main__":
    if sys.argv[1:]==["ledger"]:
        ledger()
    elif sys.argv[1:]==["evidence"]:
        evidence()
    else:
        raise SystemExit("choose ledger or evidence")
