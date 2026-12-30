"""D-471 readiness receipt validation. Pure checks only, no submission or science."""
from __future__ import annotations

from math import isfinite


def positive(x):
    return isinstance(x, (int, float)) and isfinite(x) and x > 0


def accepted(cfg, pack, launch, doc):
    """A completed Kaggle process is insufficient. Missing checks veto the result."""
    try:
        from lenser.d471_readiness import decision
        r, p = doc["results"], doc["provenance"]
        if not (launch["success"] is True and "error" not in launch and r["passed"] is True
                and r["stage"] == "measured" and "failure" not in r and not p["git_dirty"]
                and p["git_commit"] == pack["projection"] == launch["source"]
                and p["config"]["registration"] == pack["registration"] == launch["registered"]
                and p["config"]["policy"] == cfg and p["config"]["payload"] == pack["bundle"] == launch["payload"]
                and p["seed"] == cfg["disposable_seed"] and r["inputs"] == cfg["input_sha256"]
                and p["python_version"] == cfg["python"] and r["torch"] == cfg["torch"]
                and all(p["packages"][k] == v for k, v in cfg["pins"].items())
                and launch["issued"] == pack["issued"] and 0 <= launch["started"]-pack["issued"] < cfg["queue_seconds"]
                and 0 < launch["wall_seconds"] < cfg["timeout_seconds"]-(launch["started"]-pack["issued"])
                and 0 < launch["peak_scratch"] < 4*10**9
                and 0 < len(launch["cards"]) == r["cards"] <= cfg["allocated_t4_max"]
                and all("T4" in card for card in launch["cards"]) and r["cpu_threads"] == cfg["workers"]
                and positive(r["projection_ratio"]) and positive(r["protected_seconds"])
                and r["operator_calls"] == 1 and r["null_completed"] and r["attempts"]
                and all(a["accepted"] is True for a in r["attempts"])):
            return False
        for arm in cfg["order"]:
            row = r["trials"][arm]
            needed = {"initial", "inputs", "grid", "truth", "logits", "samples", "pixels", "target",
                      "outside", "disk", "total", "gradients", "weights", "update", "exp_avg",
                      "exp_avg_sq", "step", "logit_gradient"}
            ref = {"samples", "outside", "target", "pixels", "disk", "total", "logit_gradient"}
            ref.update(prefix+key for key in ("paired", "swapped", "rival") for prefix in ("choice_", "loss_"))
            if arm in ("paired", "swapped"):
                needed.update({"aux_grad_difference", "aux_grad_paired", "aux_grad_swapped",
                               "aux_grad_disagreements"})
                if not all(positive(row["diagnostic"][d]) for d in ("cpu", "cuda")):
                    return False
            if row["failed"] or not needed | ref <= row["parity"].keys() or not decision(row["parity"]):
                return False
            for device in ("cpu", "cuda"):
                table = row["reference"][device]
                if not (ref <= table.keys() and decision(table) and positive(row["seconds"][device])
                        and positive(row["seconds"][device+"_transfer"])):
                    return False
            times = r["timings"][arm]
            if len(times) != cfg["timing_repeats"] or not all(
                    positive(x["cuda"]) and positive(x["cuda_transfer"]) for x in times):
                return False
        return True
    except (KeyError, ValueError, TypeError, AttributeError):
        return False
