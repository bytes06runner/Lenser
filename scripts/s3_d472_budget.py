"""Prospective ledger and necessary gates. No simulation, fitting or hidden data."""
import math

from scripts.s3_d471_design import design


def budget(spec, alt, cfg, prior, result, watch):
    d = design(spec)
    c = cfg["cost"]
    f, rt = cfg["panel"], cfg["runtime"]
    debit = rt["hard_seconds"]
    remaining = prior["cpu_s"]-debit
    if (not 0 <= watch["wall_s"] <= debit or prior["gpu_s"] != 3*3600
            or prior["cpu_s"] != 9*3600 or not prior["cpu_reserve"]==c["non_learning_cpu_s"]
            or alt["cpu_learning_envelope_s"]!=3600 or rt["gpu"] or f["passes"]!=2):
        raise ValueError("ledger mismatch")
    work = result.get("worker",{})
    cycles, guards = work.get("cycles",[]),work.get("protected",[])
    done = [r for r in guards if r.get("complete")]
    valid = (watch["complete"] and result["passed"] and work.get("passed") and
             work.get("stage")=="done" and len(cycles)==f["passes"] and
             len(done)==len(guards)==f["passes"]*f["protected"])
    mult = c["scale_factor"]*c["scoring_passes"]
    ceiling = alt["cpu_learning_envelope_s"]
    reserve = c["non_learning_cpu_s"]
    peak = result["peak_bytes"]+watch["supervisor_peak"]
    scratch = max(result["scratch_bytes"],watch["disk_bytes"])
    # Keep blinded per-pass scores, fitted payloads and one electron crop per input on disk.
    # Retain the larger full FP64 crop stream as the planning charge even if generated in blocks.
    crop = spec["physics"]["observation"]["crop"]
    crops = (2*d["train"] + d["fits"])*crop**2*8
    maps = d["fits"]*d["nodes"]*8*(d["arms"]+1)*c["scoring_passes"]
    dim = len(alt["scales_psf_sigma"])*alt["channels_per_scale"]
    possible = d["nodes"]*d["train"]
    # The common compressed pixel factor can be shared. Report logical rows too.
    plan = dict(remaining=remaining,gpu=prior["gpu_s"],debit=debit,design=d,reserve=reserve,
                peak=peak,scratch=scratch,images_bytes=crops,scores_bytes=maps,
                forecast_bytes=crops+maps+scratch+c["overhead_bytes"],
                channels=dim,pixel_rows=2*d["train"]*crop**2,contrast_max=possible*5,
                ridge_rows=len(spec["learning"]["methods"])*dim,
                transfer_scratch_allowance=c["overhead_bytes"],learning_ceiling=ceiling,
                unscaled_guard_room=(remaining-reserve-ceiling)/d["fits"],
                guard_room=(remaining-reserve-ceiling)/(mult*d["fits"]),
                checks_passed=bool(valid), guards_started=len(guards), guards_complete=len(done),
                attempted_guard_s=sum(row.get("seconds",0.) for row in guards))
    fit = [sum(run[k] for k in ("moments_s","qr_s","checks_s"))
           for run in cycles if "predictions" in run]
    predict = [run["predict_s"] for run in cycles if "predictions" in run]
    plan["blocks_factor"] = spec["sources"]["training_blocks"]/f["blocks"]
    plan["score_factor"] = d["fits"]/f["blind"]
    if fit:
        plan.update(fit_estimate_s=max(fit)*plan["blocks_factor"]*mult,
                    prediction_estimate_s=max(predict)*plan["score_factor"]*mult)
        plan["learning_s"] = plan["fit_estimate_s"]+plan["prediction_estimate_s"]
    if valid:
        plan["guard_s"] = max(r["seconds"] for r in done)*d["fits"]*mult
        plan["estimated_s"] = reserve+plan["learning_s"]+plan["guard_s"]
    failures = []
    if not valid:
        failures.append("incomplete or failed controls")
    if plan.get("learning_s",0.) > ceiling:
        failures.append("learning envelope")
    if plan.get("estimated_s",0.) > remaining:
        failures.append("CPU envelope")
    if plan["forecast_bytes"]>=rt["disk_bytes"] or peak>=rt["peak_bytes"]:
        failures.append("storage or memory")
    if not all(math.isfinite(x) and x>=0 for x in plan.values() if type(x) is float):
        raise ValueError("nonfinite accounting")
    plan["failures"] = failures
    return plan
