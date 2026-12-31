"""Receipt-only audit. Does not invoke an estimator, guard, panel or screen."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lenser import results_io, provenance
from scripts.s3_d472_budget import budget

REG = "e0a1df126d72a31a4e3a199fb3589a7dada82019"
MEASURED = "ceeb09d05f713e71940901d39fa2953e2913072d"
# Conditional proposal only. No job, no credit, no change to the D-472 forecast.
PROPOSAL = dict(workers=2, reservation_s=300, approved=False)
PLAN = ROOT/"configs/p6_s3_d472_cpu_v1.yaml"
WALL = ROOT/"results/p6/s3_d472_wall_v1.json"
CPU = ROOT/"results/p6/s3_d472_cpu_v1.json"
OUT = ROOT/"results/p6/s3_d472_review_v1.json"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def pin(path,commit=REG):
    archive = subprocess.check_output(["git","show",commit+":"+str(path.relative_to(ROOT))],cwd=ROOT)
    check(path.read_bytes()==archive,"source drift "+path.name)
    return archive


def clocks(ack, wall, raw, cfg):
    check(ack["exit"]==ack["post"]["exit_code"]==wall["code"]==raw["returncode"]==0
          and ack["post"]["receipt"]==sha(WALL) and wall["receipt"]==sha(CPU)
          and 0 < raw["wall_s"] <= wall["wall_s"] <= ack["post"]["wall_with_receipts"]
          <cfg["runtime"]["hard_seconds"] and wall["complete"] and not wall["timed_out"]
          and raw["passed"] and not raw["stderr_bytes"] and "stop" not in raw, "clock chain")


def verify(w,cfg,spec):
    f = cfg["panel"]
    lim = cfg["checks"]
    check(w["passed"] and w["stage"]=="done" and not w["warnings"] and
          w["backend"]==cfg["runtime"]["backend"], "completion")
    n = f["blocks"]*2
    check(len(w["inputs"])==len(set(w["inputs"].values()))==n*2+f["blocks"]+f["blind"]+f["protected"],
          "input manifest")
    identities = w["identities"]
    check(len(set(identities["vetoes"]))==6 and len(identities["masks"])>1
          and max(identities["errors"].values())<=1,"diagnostics")
    # Independent normal equations for the rational toy, with unpenalized intercept.
    b,v = map(Fraction,identities["exact"])
    check(b+v==Fraction(-1,2) and b+Fraction(45,8)*v==-2 and b*v!=0,"exact coefficients")
    for row in identities["solutions"]:
        check(max(abs(float(k)-x) for k,x in zip((b,v),row,strict=True))<lim["analytic_limit"],"solve")
    s = identities["swaps"]
    check(s["common"][:2]==s["common_swap"][:2] and s["common"][2:]!=s["common_swap"][2:]
          and s["different"][1]!=s["different_swap"][1], "swaps")
    cycles = w["cycles"]
    check(len(cycles)==f["passes"] and all(cycles[0][k]==cycles[1][k] for k in
          ("fit","predictions","qr_digests")),"repeat")
    a = cycles[0]["fit"]
    counts = a["counts"]
    check(len(a["geometry"])==n and counts["pos"]==sum(g[1] for g in a["geometry"]) and
          counts["pos"]+counts["neg"]==2*n*spec["physics"]["observation"]["crop"]**2 and
          all(counts[k]==sum(g[2] for g in a["geometry"]) for k in ("rival","paired","swapped")),
          "row counts")
    check(a["rank"]==24 and min(a["raw_ratio"],a["qr_raw"],a["qr_scaled"])>lim["rank_rtol"]
          and max(a["pooled"].values())<=1,"rank or means")
    methods = spec["learning"]["methods"]
    check(sorted(a["arms"])==sorted(methods) and len(cycles[0]["qr_digests"])==len(methods),
          "arm omissions")
    for method,row in a["arms"].items():
        check(max(row["condition"],row["qr_condition"])<lim["condition"]
              and max(row["stationarity"],row["qr_residual"])<lim["residual"]
              and max(row["errors"].values())<=1,"numerical gate")
        if method in ("paired","swapped"):
            check(row["separation"]>lim["separation"],"no separation")
    pred = cycles[0]["predictions"]
    check(len(pred["scores"])==len(methods)*f["blind"] and pred["largest_ratio"]<=1,"scores")
    first = {}
    for fit in w["protected"]:
        check(fit["complete"] and fit["operators"]==1 and fit["seconds"]>0 and
              all(z["accepted"] and z["success"] for z in fit["attempts"]), "guard")
        j = fit["panel"]
        record = {k:v for k,v in fit.items() if k not in ("seconds","cycle")}
        if fit["cycle"]==0:
            first[j] = record
        else:
            check(first[j]==record,"protected replay")
    order = list(range(f["protected"]))
    check([g["panel"] for g in w["protected"]]==order+order[::-1] and
          [g["cycle"] for g in w["protected"]]==[0]*len(order)+[1]*len(order),"panel order")


def audit(ack):
    cfg = yaml.safe_load(pin(PLAN))
    tag = subprocess.check_output(["git","rev-parse","refs/tags/"+cfg["registration"]+"^{commit}"],
                                  cwd=ROOT).decode().strip()
    check(tag==REG,"tag")
    for path in ("scripts/s3_d472_budget.py","src/lenser/d472.py","src/lenser/d472_reference.py",
                 "src/lenser/d472_checks.py","src/lenser/d472_decision.py","scripts/s3_d471_design.py"):
        pin(ROOT/path)
    spec = yaml.safe_load(pin(ROOT/"configs/p6_s3_d471_proposal_v1.yaml"))
    alt = yaml.safe_load(pin(ROOT/"configs/p6_s3_d471_close_v1.yaml"))["alternative"]
    for path,key in cfg["inherit"].items():
        check(sha(ROOT/path)==key,"config")
    subprocess.run(["git","merge-base","--is-ancestor",REG,MEASURED],cwd=ROOT,check=True)
    for artifact,script in ((CPU,"cpu"),(WALL,"watch")):
        pin(artifact,MEASURED)
        p = results_io.read_results(artifact)["provenance"]
        source = ROOT/f"scripts/s3_d472_{script}.py"
        pin(source)
        check(p["git_commit"]==REG and p["entry_point"]["sha256"]==sha(source)
              and p["entry_point"]["path"]==str(source.relative_to(ROOT))
              and p["config"]==cfg and p["config_sha256"]==provenance.config_sha256(cfg)
              and p["packages"]==cfg["runtime"]["packages"] and p["seed"]==cfg["panel"]["seed"]
              and not p["git_dirty"] and p["entry_point"]["clean"],"provenance")
    wall = results_io.read_results(WALL)["results"]
    raw = results_io.read_results(CPU)["results"]
    clocks(ack,wall,raw,cfg)
    verify(raw["worker"],cfg,spec)
    old = json.loads(pin(ROOT/cfg["cost"]["parent_receipt"],cfg["parent"]))["results"]["cost"]
    b = budget(spec,alt,cfg,old,raw,wall)
    cap = b["remaining"]-b["reserve"]-b["learning_s"]
    factor = cfg["cost"]["scale_factor"]*cfg["cost"]["scoring_passes"]
    check(b["checks_passed"] and cap>0,"missing charge")
    check(b["peak"]<cfg["runtime"]["peak_bytes"] and b["scratch"]<cfg["runtime"]["disk_bytes"],
          "combined resources")
    room = b["remaining"]-PROPOSAL["reservation_s"]-b["reserve"]-b["learning_ceiling"]
    proposal = dict(PROPOSAL, guard_room_s=room, seconds_per_image=room/(factor*b["design"]["fits"]),
                    required_speedup=b["guard_s"]/room,
                    naive_peak_bytes=b["peak"]+(PROPOSAL["workers"]-1)*raw["worker_peak_bytes"])
    return dict(ack=ack, plan=b, cpu=sha(CPU), clock=sha(WALL), proposal=proposal,
                guard_limit_s=cap/(factor*b["design"]["fits"]),
                required_guard_speedup=b["guard_s"]/cap,
                margin_s=b["remaining"]-b["estimated_s"],
                decision="NO-GO" if b["failures"] else "REVIEW_REQUIRED")


def save():
    check(not OUT.exists(),"closed")
    folder = ROOT/"logs/private"
    ack = dict(exit=int((folder/"d472_exit.txt").read_text()),
               post=json.loads((folder/"d472_stdout.txt").read_text().splitlines()[-1]))
    record = audit(ack)
    stamp = provenance.collect(seed=0, config=dict(tag=REG, policy=sha(PLAN)),
                               dataset_version="D472 closed CPU and post-write receipts",
                               entry_point=__file__,repo_root=ROOT)
    check(not stamp["git_dirty"],"uncommitted reader")
    results_io.write_results(OUT,results=record,provenance=stamp)


def report():
    doc = results_io.read_results(OUT)
    p,r = doc["provenance"],doc["results"]
    check(not p["git_dirty"] and p["entry_point"]["sha256"]==sha(Path(__file__))
          and p["config"]==dict(tag=REG,policy=sha(PLAN)) and audit(r["ack"])==r,"audit mismatch")
    b = r["plan"]
    cfg = yaml.safe_load(PLAN.read_bytes())
    lim = cfg["checks"]
    raw = results_io.read_results(CPU)["results"]
    w = raw["worker"]
    ids = w["identities"]
    fits = w["cycles"][0]["fit"]
    print("# D-472 · Fixed CPU evidence\n")
    print(f"**Engineering PASS. Full screen {r['decision']}.** Artificial arrays only. "
          f"Registration `{REG}`. [Protocol](../research/P6_D472_cpu.md) · "
          "[Worker](../../results/p6/s3_d472_cpu_v1.json) · [Clock](../../results/p6/s3_d472_wall_v1.json) · "
          "[Review record](../../results/p6/s3_d472_review_v1.json) · [Independent audit](../audits/P6_D472_review.md)\n")
    print(f"{cfg['runtime']['cpu']}, {cfg['runtime']['workers']} numerical worker, "
          f"FP64, {w['backend']}. Shell exit {r['ack']['exit']}. "
          f"Wall through receipt hashes {r['ack']['post']['wall_with_receipts']:.6f} s "
          f"of {b['debit']} s. Worker startup through panel preparation {w['startup_s']:.4f} s. "
          f"Supervisor and child CPU {raw['supervisor_cpu_s']+raw['worker_cpu_s']:.4f} s. "
          f"Worker peak {raw['worker_peak_bytes']:,} bytes. Sum of peak RSS bounds {b['peak']:,} bytes. "
          f"Sampled scratch incl. worker receipt {b['scratch']:,} bytes. "
          f"Warnings {sum(w['warnings'].values())}. Distinct input hashes {len(w['inputs'])}.\n")
    print("## Mathematical checks\n")
    print(f"Gaussian scales in pixels {', '.join(f'{x:.7f}' for x in ids['scales'])}. "
          f"Sky RMS {ids['sky']:.6f} electrons. Exact intercept and slope {', '.join(ids['exact'])}. "
          f"Expected rejections {', '.join(ids['vetoes'])}. Outside sites range from "
          f"{min(ids['masks'])} to {max(ids['masks'])}.\n")
    print(f"Full centred channel rank {fits['rank']}. Independent smallest/largest singular ratios "
          f"{fits['qr_raw']:.6g} raw and {fits['qr_scaled']:.6g} standardized. "
          f"Rank cutoff {lim['rank_rtol']:.1g}. Actual positive/negative pixel counts "
          f"{fits['counts']['pos']:,}/{fits['counts']['neg']:,}. "
          f"Rows per contrast term {fits['counts']['paired']:,}.\n")
    print("Errors are fractions of the elementwise allowance "
          f"{lim['atol']:.0e} + {lim['rtol']:.0e} × |reference|. "
          f"Largest feature or geometry fraction {max(ids['errors'].values()):.4g}. "
          f"Largest pooled-statistic fraction {max(fits['pooled'].values()):.4g}. "
          f"Largest blind score fraction {w['cycles'][0]['predictions']['largest_ratio']:.4g}. "
          "Separation divides the cross-fit gradient difference by the summed allowances. "
          f"Required above {lim['separation']}.\n")
    print("|Arm|QR condition|QR residual|Moment residual|Coefficient error|Largest error incl. derivatives|Separation|")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for k,x in fits["arms"].items():
        sep = f"{x['separation']:.1f}" if "separation" in x else "—"
        print(f"|{k}|{x['qr_condition']:.5f}|{x['qr_residual']:.3g}|{x['stationarity']:.3g}|"
              f"{x['errors']['theta']:.3g}|{max(x['errors'].values()):.3g}|{sep}|")
    print("\n|Exact scalar check|Mean m²|Mean s²|Mean −2ms|Mean (1−m+s)²|\n|---|---:|---:|---:|---:|")
    for k,v in ids["swaps"].items():
        print(f"|{k}|"+"|".join(map(str,v))+"|")
    print("\n## Runtime uncertainty\n")
    print("|Pass|Moments s|QR and independent derivatives s|Checks s|Blind verification s|\n|---|---:|---:|---:|---:|")
    for i,x in enumerate(w["cycles"],1):
        print(f"|{i}|{x['moments_s']:.6f}|{x['qr_s']:.6f}|{x['checks_s']:.6f}|{x['predict_s']:.6f}|")
    print("\n|Operator panel|Pass index|Attempts incl. discards|Rejected|Shared fit and banks s|\n|---|---:|---:|---:|---:|")
    for z in w["protected"]:
        print(f"|{z['panel']}|{z['cycle']}|{len(z['attempts'])}|"
              f"{sum(not x['accepted'] for x in z['attempts'])}|{z['seconds']:.6f}|")
    attempts = [attempt for row in w["protected"] for attempt in row["attempts"]]
    worst = max(x for arm in fits["arms"].values() for x in arm["errors"].values())
    print(f"\n{len(w['inputs'])} input hashes including training coordinates. "
          f"{len(attempts)} protected optimizer attempts, {sum(a['accepted'] for a in attempts)} accepted "
          f"across {cfg['panel']['protected']} different operator arrays. "
          f"Largest normalized error across fitted-arm comparisons {worst*100:.6f}% of allowance.")
    print("\nRepeat fingerprints, statuses and predictions matched. Repeated timings share inputs. "
          "The ranges describe this run only. They provide no independent sample of galaxy latency.\n")
    d = b["design"]
    print("## Frozen budget forecast\n")
    print(f"Remaining after charging the full check {b['remaining']:,} CPU wall s "
          f"({b['remaining']/3600:.2f} h) and {b['gpu']/3600:g} GPU-card h. GPU use 0. "
          f"{d['train']:,} training pairs, {b['pixel_rows']:,} pooled pixel rows, "
          f"at most {b['contrast_max']:,} contrast rows across learners and {b['ridge_rows']} ridge rows. "
          f"{d['fits']:,} protected exposures including excluded physical controls. "
          f"Full replay and ×{cfg['cost']['scale_factor']} timing stress included.\n")
    print("|Charge|Wall s|\n|---|---:|")
    for name,k in [("Setup, generation, staging and checks reserve","reserve"),
                   ("Moments, streaming QR, derivatives and checks","fit_estimate_s"),
                   ("Learned scoring and serialization","prediction_estimate_s"),
                   ("Guarded shared fits and both banks","guard_s"),("Total","estimated_s")]:
        print(f"|{name}|{b[k]:,.2f}|")
    print(f"\nLearning and scoring {b['learning_s']:.2f} s of the {b['learning_ceiling']:,} s envelope. "
          f"Total {b['estimated_s']/3600:.3f} h. Remaining minus estimated {r['margin_s']:+,.2f} s. "
          f"Break-even Guarded s/exposure {r['guard_limit_s']:.4f} using estimated learning, "
          f"{b['guard_room']:.4f} reserving its full envelope. "
          f"Required Guarded throughput ratio at estimated learning {r['required_guard_speedup']:.4f}×.\n")
    print(f"Full FP64 crop storage {b['images_bytes']:,} bytes. Replayed score storage "
          f"{b['scores_bytes']:,} bytes. Total planned with buffers {b['forecast_bytes']:,} bytes "
          f"of {cfg['runtime']['disk_bytes']:,}. Disk sampling can miss short-lived files. "
          "Setup, data generation, failures beyond the stop point, storage and transfer assumptions "
          "have no end-to-end scientific measurement. No retries allowed.\n")
    print("## Alternative scheduling hypothesis only\n")
    prop = r["proposal"]
    print(f"No additional authorization. For {prop['workers']} isolated workers after a separate "
          f"{prop['reservation_s']} s reservation, retain the full learning envelope and reserve. "
          f"Protected room {prop['guard_room_s']:,} s, equivalent to at most "
          f"{prop['seconds_per_image']:.4f} effective wall s per exposure with stress and replay. "
          f"Required throughput {prop['required_speedup']:.4f}× relative to the measured slowest call. "
          f"Illustrative combined peak {prop['naive_peak_bytes']:,} bytes by adding the measured "
          "worker peak. Parallel speed, shared memory effects and overhead remain unknown.\n")
    print("## Preserved decision requirements\n")
    target = yaml.safe_load((ROOT/"configs/p6_s3_d471_proposal_v1.yaml").read_bytes())["decision"]
    print(f"Armwise alarm cap {target['armwise_false_alarm_cap']}, "
          f"closed radius {target['tolerance_arcsec']} arcsec. "
          f"{d['arms']} arms, {d['c']} independent smooth calibration groups, descending ranks "
          f"{d['strict']}/{d['loose']}, {d['n']} new screen groups. "
          f"Smooth alarms ≤{d['alarm']} per arm, Paired located ≥{d['floor']}, lifts ≥{d['lift']}, "
          f"net wins ≥{d['gain']} on each required gain. {d['tails']} one-sided tails, "
          f"total risk ≤{d['spend']:.3f}. All [decision rules](../research/P6_D472_screen.md) "
          "remain mandatory. No detection or localization results.")


if __name__=="__main__":
    if sys.argv[1:]==["--archive"]:
        save()
    elif len(sys.argv)==1:
        report()
    else:
        raise SystemExit("report or archive only")
