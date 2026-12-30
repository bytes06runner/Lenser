"""Paper budget from committed receipts only. No tensors, kernels or benchmarks."""
from fractions import Fraction
from pathlib import Path
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_d471_plan_evidence as evidence

SNAPSHOT = "78e6f991f8dd95c64e0f71a98836ae30c172c30f"
POLICY = "configs/p6_s3_d471_transparent_plan_v1.yaml"


def report():
    raw = subprocess.check_output(["git", "show", SNAPSHOT + ":" + POLICY], cwd=ROOT)
    evidence.require(raw == (ROOT / POLICY).read_bytes(), "transparent policy drift")
    plan = yaml.safe_load(raw)
    evidence.require(plan["parent"] == evidence.BASE and not plan["authorized"]
                     and not plan["science"] and plan["holdout"] == "sealed", "scope")
    spec = yaml.safe_load(evidence.archived(plan["inherit"]))
    ledger = [evidence.read_job(k) for k in ("readiness", "backward")]
    record, policy = ledger[-1]
    evidence.require(not ledger[0][0]["passed"] and record["measured"]
                     and record["stage"] == "complete", "closed evidence required")
    limits, learn = spec["limits"], spec["learning"]
    remaining_gpu = Fraction(limits["kaggle_single_gpu_hours"])
    remaining_cpu = Fraction(limits["kaggle_cpu_wall_hours_including_fixtures"])
    for job, cfg in ledger:
        debit = Fraction(cfg["timeout_seconds"], 3600)
        remaining_gpu -= debit * job["cards"]
        remaining_cpu -= debit
    cap = Fraction(policy["timeout_seconds"], 3600)
    cards = policy["allocated_t4_max"]
    evidence.require(policy["active_t4"] == 1 and cards == 2, "allocation")
    gpu, cpu = remaining_gpu - cap * cards, remaining_cpu - cap
    overhead = plan["resource_planning"]
    fixed_gpu = overhead["non_training_t4_hours"]
    fixed_cpu = overhead["non_guarded_cpu_wall_hours"]
    model = evidence.design(spec)
    steps, images = model["learned_steps"], model["images"]
    passes = steps + (model["steps"] * len(plan["auxiliary_trajectories"])
                      * plan["extra_reverse_passes_each"])
    channels = learn["channels"]
    batch = 2 * learn["blocks_per_update"] * spec["sources"]["training_sources_per_block"]
    side = spec["physics"]["observation"]["crop"]
    terms = batch * side**2
    key = f"decoder_{len(channels)-2}_0"
    outputs = record["seeded"][key + ".weight"]["cpu"]["size"]
    evidence.require(outputs == channels[0] * sum(channels[:2]) * 9
                     and record["values"][key]["cpu"]["size"] == terms * channels[0]
                     and batch == 2 * policy["controls"]["kaggle"]["pairs"], "shape")
    fwd, reverse = evidence.traffic(spec, batch)
    total = steps * fwd + passes * reverse
    padded = 1 << (terms - 1).bit_length()

    print("# D-471 · Joint cost of the transparent design\n")
    print("[Reader](../../scripts/s3_d471_budget_report.py) · [Archive](P6_D471_execution.md) · "
          "[Review and assumptions](../research/P6_D471_capture.md)\n")
    print(f"Design `{SNAPSHOT}`. Closed receipts at `{evidence.BASE}`. "
          "All proposed timings below are assumptions or ceilings. No new measurement.\n")
    print("## Existing optimizer evidence\n")
    print("|Identical supplied gradients|Update coordinates outside tolerance|Of which encoder_0_0.weight|")
    print("|---|---:|---:|")
    for device, label in (("cpu", "CPU vs ideal"), ("cuda", "CUDA vs ideal"), ("pair", "CUDA vs CPU")):
        failures = {k: v["common"]["update"][device]["outside"] for k, v in record["adam"].items()}
        print(f"|{label}|{sum(failures.values())}|{failures['encoder_0_0.weight']}|")
    print(f"\n[Saved AdamW comparisons](../../results/kaggle/p6_s3_d471_backward/v1/results.json) "
          "use the CPU gradient on both devices. Counts across columns overlap.\n")
    print("## Reservations and workload\n")
    print(f"Remaining now {float(remaining_gpu):.2f} T4-hours and {float(remaining_cpu):.2f} CPU wall hours. "
          f"A hypothetical {policy['timeout_seconds']} s test at maximum allocation costs "
          f"{float(cards*cap):.2f} T4-hours and {float(cap):.2f} CPU wall hours. "
          f"After that charge {float(gpu):.2f} and {float(cpu):.2f} remain. "
          f"Within those amounts allow {fixed_gpu} T4-hour outside learning plus "
          f"{fixed_cpu} CPU wall hours outside Guarded and GPU sessions.\n")
    print(f"{model['arms']} decision arms, {steps:,} updates, {passes:,} reverse passes, "
          f"{total:,} direct convolution products before tree padding. "
          f"{images:,} Guarded images and {model['trials']:,} mass-position scores before repeats.\n")
    print(f"Proposed cost screen for `{key}` dW alone · {outputs:,} destinations × "
          f"{terms:,} products ({padded:,} padded leaves per destination). "
          f"{outputs*terms:,} products per call. Its share of direct products is "
          f"{100*outputs*terms*passes/total:.2f}%. This share need not equal its time share. "
          f"A fully materialized padded FP32 array would take {4*outputs*padded/1e9:.3f} GB of device memory.\n")
    print("## Conditional ceilings after the hypothetical charge\n")
    print("|Subsequent cards allocated|Passes of both workloads|ms/update|ms for dW alone if all else free within training|Joint wall s/Guarded image|")
    print("|---:|---:|---:|---:|---:|")
    for count in range(1, cards + 1):
        for copies in (1, 2):
            millis = (gpu - fixed_gpu) * 3_600_000 / (count * copies)
            seconds = (cpu - fixed_cpu - gpu/count) * 3600 / (images * copies)
            print(f"|{count}|{copies}|{float(millis/steps):.5f}|{float(millis/passes):.5f}|{float(seconds):.4f}|")
    print("\nCharge the full GPU allocation against CPU wall time in this table. "
          "Only one GPU is active. The second pass is a sensitivity case.\n")
    print("## Illustrative joint costs after the hypothetical charge\n")
    print("|Allocated cards|ms/update|Wall s/image|Passes|T4-hours|CPU wall hours|Within both balances on assumptions alone|")
    print("|---:|---:|---:|---:|---:|---:|---|")
    for count in range(1, cards + 1):
        for ms, sec, copies in ((100, 10, 1), (150, 10, 1), (100, 15, 1), (100, 10, 2)):
            wall = Fraction(steps * copies * ms, 3_600_000)
            debit_gpu = fixed_gpu + count * wall
            debit_cpu = fixed_cpu + debit_gpu/count + Fraction(images * copies * sec, 3600)
            fits = "Yes" if debit_gpu <= gpu and debit_cpu <= cpu else "No"
            print(f"|{count}|{ms}|{sec}|{copies}|{float(debit_gpu):.3f}|{float(debit_cpu):.3f}|{fits}|")
    print("\nEach row is a separate paper scenario. Fixed allowances are charged once. "
          "Extra setup, repeated scoring, unused reservation and review beyond the allowances "
          "would raise costs. No row qualifies an execution.")


if __name__ == "__main__":
    report()
