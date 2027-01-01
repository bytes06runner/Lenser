"""Render the D-474 ledger and draft evidence table from committed records only."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_d474_report as report
from scripts.s3_d474_report import a, d, git, require, results_io

RECEIPT="4eecc3183210e39c3330503624d027aab390d5c0"


def archive():
    require(report.OUT.read_bytes()==git("show",RECEIPT+":"+str(report.OUT.relative_to(ROOT))),
            "uncommitted receipt")
    return report.verified()


def ledger():
    v=archive()
    h=v["receipts"]
    r=h["archive"]["results"]
    u=h["ack"]["usage"]
    b=v["ledger"]
    cfg,_,s,i=a.read()
    print(f"""# D-474 · Single CPU reservation

**Physical check {v['physical']}. Scientific screen {v['screen']}.**
[Registration](../research/P6_D474_cpu.md) `{report.REG}` ·
[Receipt and clock](../../results/p6/s3_d474_review_v1.json) ·
[Review](../audits/P6_D474_review.md) ·
[Reader](../../scripts/s3_d474_report.py)

The process exited {h['exit']} during field setup. The controller set
`XDG_CONFIG_HOME` to a directory it had not created. Astropy
{i['dependencies']['astropy']['version']} raised `{r['failure']}`.
The registered warning policy ended the attempt. Original receipt SHA-256
`{h['ack']['sha256']}`. The public copy replaces the local checkout prefix.

## Completion

|Check|Recorded evidence|
|---|---|
|Scope and ancestry|{i['files']:,} authorized files including {i['development_records']:,} development records, {i['history_count']:,} prior hash strings, {i['roles']['fixture']['keys']} reserved fixture addresses. No image-level disjointness measurement.|
|Static projection|{len(r['projection'])} files. No worker process tested the projection.|
|Supplemental algebra|Maximum absolute discrepancy {v['max_algebra_error']:.6g} across the tests below.|
|Physical pairs|{v['completed_pairs']}/{v['planned']} completed. No generation.|
|Anonymous scoring|{len(r['processes'])} workers and {len(r['batches'])} batches. Neither parity nor throughput measured.|
|Recovery, false alarms and comparative performance|Outside scope.|

Maximum absolute errors for the independent point-response controls follow.
Axis errors are in arcseconds. Kernel errors are in normalized detector counts.

|Subpixels per axis|Axis|Crop edge|Corner|
|---:|---:|---:|---:|""")
    for k,x in zip(cfg["controls"]["sampling"],r["controls"]["optics"],strict=True):
        print(f"|{k}|{x['axis']:.6g}|{x['outside']:.6g}|{x['corner']:.6g}|")
    c=r["controls"]
    print(f"""
The circular ray check gave {c['ray']:.6g} arcsec. Normalized intensity
error was {c['intensity']:.6g} per square arcsecond. AB conversion and
hand-set noise mixing errors were {c['count']:.6g} and {c['noise']:.6g}
electrons respectively. The hand-set example includes brighter-side
reversal, equality and negative counts. It gives no sampling evidence
on the planned pairs. Signed halo quadrature, full zero-mass equality,
integrated flux, clean and differential convergence and actual coupled
draws were never evaluated.

## Charged resources

|Quantity|Recorded value|
|---|---:|
|Setup through projection|{v['setup_ns']:,} ns|
|Initial checks through failure handling|{v['partial_check_ns']:,} ns|
|Serialization through flushed acknowledgement|{v['receipt_ns']:,} ns|
|Elapsed monotonic|{v['wall_ns']/a.NS:.9f} s|
|Elapsed civil clock|{h['post']['utc_elapsed_ns']/a.NS:.9f} s|
|Aggregate CPU through acknowledgement sampling|{u['cpu']:.6f} s|
|Controller peak plus preflight child peak|{u['parent_peak']:,} + {u['pre_peak']:,} = {u['peak_sum']:,} bytes|
|RSS polls|{u['samples']} (aggregate RSS unavailable)|
|Observed scratch through receipt|{u['disk']:,} bytes|
|Full CPU wall debit|{b['debit']:,} s|
|CPU wall remaining|{b['left']:,} s|
|GPU-card remaining, untouched|{b['gpu']:,} s|
|Preserved learning and common reserve|{b['learning']:,} + {b['reserve']:,} s|
|Protected envelope|{b['room']:,} s|
|Original exposures × replay × stress|{cfg['schedule']['protected_count']:,} × {cfg['schedule']['replay']} × {cfg['schedule']['stress']} = {b['units']:,}|
|Maximum joint batch by integer comparison|{b['max_joint_ns']:,} ns|
|Effective ceiling per exposure|{b['limit_s']!r} s|
|Worst D-473 batch on artificial inputs only|{b['previous_ns']:,} ns|
|Worst D-474 batch and combined effective time|N/A|

The [prior ledger](P6_D473.md) supplies the historical floor. Missing
batches cannot be set to zero or replaced with that floor. No full-model
projection is supported. The early peaks are partial measurements only.
Memory and disk caps are each {cfg['runtime']['disk_bytes']:,} bytes.

## Coverage of the prospective cost calculation

The [existing storage plan](P6_D472.md#frozen-budget-forecast) allocates
{b['storage']:,} bytes for crops, maps and transfer allowance. Sustained
private checkpoints, resident caches, worker peaks and solver histories
are unmeasured. The planning convention charges every smooth calibration
case as a full pair. For {s['sources']['training_blocks']*s['sources']['training_sources_per_block']:,}
training pairs, {s['sources']['calibration_groups']} calibration controls
and {s['sources']['evaluation_groups']} screen pairs, the entire common
reserve divided by {v['groups']:,} × {v['stress']} gives at most
{v['reserve_per_unit_s']:.9f} s per charged pair-equivalent before staging
and other common costs. This is a break-even calculation only. It supplies
no observed rendering rate. Noncircular light, sampler convergence, slow
solver attempts, repeated disk transfers and sustained scheduling have
no new bound. No scientific release.""")


def evidence():
    v=archive()
    _,_,s,_=a.read()
    spec=s["decision"]
    p=results_io.read_results(ROOT/"results/p6/s3_d472_review_v1.json")["results"]["plan"]
    prior=results_io.read_results(ROOT/"results/p6/s3_d473_review_v1.json")["results"]
    # Extract the independently audited, already generated historical comparison.
    # No fresh resampling, truth lookups or model execution.
    path=ROOT/"docs/generated/P6_arc_scale.md"
    require(d.digest(path.read_bytes())=="e0c8472c8d8f6f4d317ad01d267d30e5d13f44612ceda29e921afdd64dc286c1",
            "audited table drift")
    part=path.read_text().split("## Guarded\n")[1].split("## Joint\n")[0]
    rows=[[v.strip() for v in line.strip("|").split("|")] for line in part.splitlines() if line.startswith("|")]
    source=ROOT/s["baseline"]["config_record"]
    require(d.digest(source.read_bytes())==s["baseline"]["config_record_sha256"],"original scale config")
    old=results_io.read_results(source)["provenance"]["config"]
    settings=old["settings"]
    base=old["config"]
    mass=base["scan"]["mass"]*old["fraction"]
    n=base["groups"]
    ref,cand=settings["reference"],settings["primary"]
    def unique(key):
        selected=[r for r in rows if r[0]==key and (len(r)==5 or float(r[1])==mass)]
        require(len(selected)==1,"ambiguous historical evidence")
        return selected[0]
    delta=unique(cand+" minus "+ref)
    design=p["design"]
    print(f"""# Blind small-halo localization · Evidence for a manuscript

**Question.** Does matching the training control to the same source
improve the probability of an alarm at the right location in one unseen
noisy image, at a controlled smooth-image false-alarm rate?

|Evidence tier|Population and contrast|Supported result|Limit|
|---|---|---|---|
|Engineering · [D-472](P6_D472.md) and [D-473](P6_D473.md)|Algebra, then serial and concurrent schedules on the same artificial arrays|{p['channels']} feature channels passed the numerical check. Exact schedule parity, worst effective {prior['timing']['effective_s']:.9f} s per exposure.|No physical timing or recovery estimate.|
|Engineering · [D-474](P6_D474.md)|Excluded circular physical controls|{v['physical']}, {v['completed_pairs']}/{v['planned']} completed. Astropy configuration stopped startup.|No field or fit validation.|
|Prospective simulation recovery · [D-472](../research/P6_D472_screen.md)|Independent procedural source blocks, blind search|Unmeasured. No learner trained or calibrated.|No estimate for the candidate.|
|Observed-source injection · [D-267](P6_arc_scale.md#guarded)|Previously examined COSMOS light in simulated lenses. Hidden injected mass {mass:g} solar masses before truncation.|Paired change in located fraction {delta[2]}. Smooth alarm change {delta[4]}.|Development only. Historical masks, cohorts and cutoffs.|
|Independent observed-source injections|Rights-cleared unseen Hubble or Webb sources|Unrun.|Requires identity, attribution, independence and geometry gates.|
|Genuine observations|Independent real lens systems with separate supporting evidence|No validated result.|No dark-matter detection claim.|

## Historical comparison on the same development galaxies

|Guarded search|Nearby without a cut|Alarms on injections|Located among all injections|Smooth alarms|
|---|---:|---:|---:|---:|""")
    for key in (ref,"small_fine",cand):
        r=unique(key)
        print(f"|{key}|{r[4]}/{n}|{r[5]}/{n}|{r[6]}/{n}|{r[8]}/{n}|")
    print(f"""
The historical threshold used descending rank {base['calibration_flags']+1}
on {base['cal_groups']} separate smooth calibration images, floored at zero.
Located means a strict exceedance and position within {base['localization']} arcsec.
The intervals compare {cand} minus {ref} in fractions. Exploratory 95%
percentile intervals use {base['bootstrap']:,} whole-galaxy resamples
with calibration refitted separately, without multiplicity correction.
The rows share controls and cannot be pooled.
[Independent audit](../audits/P6_arc_scale_review.md) · [Original calculations](../../scripts/s3_arc_scale_report.py).

## Prespecified future contrast

[Paired](../research/P6_D472_proposal.md) must pass against both Guarded
banks, Disk, Rival and Swapped. All {design['arms']} arms use the same
anonymous crops. Reserve {design['c']} smooth calibration groups and
{design['n']} independent evaluation groups. The armwise upper bound
must respect {spec['armwise_false_alarm_cap']} at the frozen high cutoff.
Use the closed {spec['tolerance_arcsec']} arcsec radius, count all misses,
and report unique nearest-site gains separately. Preserve the adverse
high versus low cutoff comparison, absolute floor, lift and simultaneous
paired bounds. See the [full rules](../research/P6_D472_screen.md)
and [external benchmark definitions](../research/P6_D474_evidence.md).
No matched superiority test has been completed.""")


if __name__=="__main__":
    if sys.argv[1:]==["--evidence"]:
        evidence()
    elif sys.argv[1:]==[]:
        ledger()
    else:
        raise SystemExit("use --evidence for the manuscript table")
