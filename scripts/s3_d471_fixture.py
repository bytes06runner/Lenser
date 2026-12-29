"""Registered D-471 excluded fixture job. No training, screening, inputs or score exports."""
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import platform
import re
import resource
import signal
import sys
import time

import numpy as np
import yaml

from lenser import d471_guard, d471_render, hashing, provenance, results_io

ROOT = Path(__file__).resolve().parents[1]
OUT = Path("/kaggle/working/d471")
SPEC = ROOT/"configs/p6_s3_d471_proposal_v1.yaml"
MAC = ROOT/"configs/p6_s3_d471_mac_v1.yaml"
POLICY = ROOT/"configs/p6_s3_d471_fixture_v1.yaml"


class BudgetExceeded(BaseException):
    """Bypass any numerical-error handlers, preserving the partial receipt."""


def expired(*_):
    raise BudgetExceeded()


def freeze(spec, policy):
    """Verify the registered split, arithmetic and stream addresses before RNG use."""
    if (policy["scope"] != "excluded_fixture_only" or spec["holdout"] != "sealed"
            or any(policy[key] is not False for key in ("training_allowed", "real_input_allowed",
                                                       "holdout_allowed", "performance_preview"))
            or policy["proposal_sha256"] != hashing.file_sha256(SPEC)
            or policy["split"]["role"] != "fixture" or policy["split"]["permitted_successors"]
            or policy["split"]["blocks"] != list(range(spec["sources"]["fixture_groups"]))
            or policy["split"]["indices"] != [0]):
        raise ValueError("invalid approval or allocation")
    keys = [d471_render.stream_keys(spec, i) for i in policy["split"]["blocks"]]
    digest = sha256(json.dumps(keys, sort_keys=True).encode()).hexdigest()
    if digest != policy["lineage"]["addresses"]:
        raise ValueError("stream ledger mismatch")
    unique([v for d in keys for v in d.values()])
    return keys


def unique(values):
    if len(values) != len(set(values)) or not all(re.fullmatch("[a-f0-9]{64}", v) for v in values):
        raise ValueError("reused or invalid fingerprint")


def anonymous(image):
    """A standalone byte stream has no path, label, alias to its pair, or truth."""
    buf = io.BytesIO()
    np.save(buf, image, allow_pickle=False)
    buf.seek(0)
    crop = np.load(buf, allow_pickle=False).copy(order="C")
    if (crop.dtype != np.float64 or crop.shape != (56, 56) or not np.isfinite(crop).all()
            or not crop.flags.owndata or hashing.array_sha256(image) != hashing.array_sha256(crop)):
        raise ValueError("invalid anonymous crop")
    crop.setflags(write=False)
    return crop


def identities(row):
    return [row["source_sha256"], row["lens_sha256"], *row["clean_sha256"], *row["image_sha256"]]


def verify_pair(row, keys, tests):
    if row["role"] != "fixture" or row["streams"] != keys:
        raise ValueError("undeclared draw")
    for key, size, bound in (("clean_relative", 2, "relative_clean"),
                             ("deflection_relative", 3, "relative_deflection"),
                             ("change_relative", 1, "relative_change")):
        x = np.atleast_1d(row[key])
        if x.shape != (size,) or not np.all((0 <= x) & (x <= tests[bound])):
            return False
    return (row["passed"] is True and not row["violations"] and bool(row["checks"])
            and all(flag is True for flag in row["checks"].values()))


def mac_policy(policy, update):
    """Only permit the predeclared platform substitution. No automatic fallback."""
    if (update["registration"] != "d471-fixture-mac-v1"
            or (update["system"], update["machine"]) != ("Darwin", "arm64")
            or (update["device"], update["devices"]) != ("cpu", 0)
            or update["torch"] != "2.15.0"):
        raise ValueError("unexpected Mac amendment")
    runtime = policy["runtime"] | {k: update[k] for k in ("devices", "device", "torch")}
    return policy | {"runtime": runtime, "execution_amendment": update}


def execute(spec, policy, keys, result):
    import torch
    from lenser import d471_spatial

    split = policy["split"]
    runtime = policy["runtime"]
    mac = policy.get("execution_amendment")
    if mac:
        if (platform.system() != mac["system"] or platform.machine() != mac["machine"]
                or torch.__version__ != mac["torch"] or result["allocated_cards"] != 0
                or runtime["device"] != "cpu" or torch.cuda.is_available()):
            raise RuntimeError("wrong Mac runtime")
    elif not torch.cuda.is_available() or torch.cuda.device_count() != runtime["devices"]:
        raise RuntimeError("missing GPU")
    if not torch.__version__.startswith("2.") or d471_spatial.FIXTURE_SEED != split["network_check_seed"]:
        raise RuntimeError("wrong runtime or model fixture seed")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    device = runtime["device"]
    if mac:
        result["processor"] = dict(system=platform.system(), machine=platform.machine(),
                                   threads=torch.get_num_threads(), interop=torch.get_num_interop_threads())
    else:
        result["gpu"] = dict(name=torch.cuda.get_device_name(0), cuda=torch.version.cuda,
                             cudnn=torch.backends.cudnn.version())
    start = time.monotonic()
    result["stage"] = "spatial"
    algebra = d471_spatial.check_spatial(spec, d471_guard.grid(spec), device)
    if not mac:
        torch.cuda.synchronize()
    result.update(spatial=algebra, spatial_seconds=time.monotonic()-start,
                  peak_cuda_bytes=0 if mac else torch.cuda.max_memory_allocated())
    if not algebra["passed"]:
        result["violations"].append("spatial")
        return
    print("Spatial algebra complete", flush=True)
    result["stage"] = "physics"
    crops, seen = {}, []
    for block in split["blocks"]:
        start = time.monotonic()
        pair, audit = d471_render.fixture(spec, block)
        audit["seconds"] = time.monotonic()-start
        result["render"].append(audit)
        if (audit["block"] != block or pair.shape != (2, 56, 56)
                or len(audit["image_sha256"]) != 2 or len(audit["clean_sha256"]) != 2):
            raise ValueError("changed pair")
        seen.extend(identities(audit))
        unique(seen)
        if not verify_pair(audit, keys[block], policy["tests"]):
            result["violations"].append(f"physics {block}")
            return
        for image, key in zip(pair, audit["image_sha256"], strict=True):
            crop = anonymous(image)
            if hashing.array_sha256(crop) != key:
                raise ValueError("serialization mismatch")
            crops[key] = crop
        print("Optics check", block, flush=True)
    del pair, image, audit
    if result["violations"]:
        return
    result["stage"] = "guarded"
    # Order by content. No pairing, source information, filenames or injection
    # labels passed into either score implementation. Recheck the bytes afterwards.
    pinned = {}
    for replay in (False, True):
        for key in sorted(crops, reverse=replay):
            crop = anonymous(crops[key])
            start = time.monotonic()
            check = d471_guard.check_guard(spec, crop, replay=replay)
            check.update(image_sha256=key, seconds=time.monotonic()-start, replay=replay)
            result["guard"].append(check)
            if hashing.array_sha256(crop) != key or not check["passed"]:
                result["violations"].append(f"guard {len(result['guard'])}")
                return
            marks = [check["checks"][f"{name}_sha256"] for name in ("fields", "output", "map")]
            if replay and marks != pinned[key]:
                result["violations"].append("reordered replay mismatch")
                return
            pinned[key] = marks
            print("Crop parity check", len(result["guard"]), flush=True)
    result["stage"] = "complete"


def protect_descriptors(result):
    """Keep actual draw settings local. Publish only parity evidence and fingerprints."""
    private = []
    for r in result["render"]:
        private.append({k: r.pop(k) for k in ("source", "lens", "injection", "tnfw_arcsec",
                                              "unlensed_electrons")})
    return private


def main():
    t0 = time.monotonic()
    spec, policy = yaml.safe_load(SPEC.read_text()), yaml.safe_load(POLICY.read_text())
    mac = os.environ.get("D471_EXECUTION") == "d471-fixture-mac-v1"
    if mac != MAC.exists():
        raise ValueError("execution scope mismatch")
    if mac:
        policy = mac_policy(policy, yaml.safe_load(MAC.read_text()))
    keys = freeze(spec, policy)
    runtime = policy["runtime"]
    reg, source = os.environ["D471_MAIN"], os.environ["D471_SOURCE"]
    path = (Path(os.environ["D471_OUT"]) if mac else OUT)/"receipt.json"
    if (not re.fullmatch("[a-f0-9]{40}", reg) or source != provenance.git_commit(ROOT)
            or path.exists() or not path.parent.is_dir() or len(sys.argv) != 1):
        raise ValueError("unexpected entry, environment or existing receipt")
    packages = tuple(runtime["pins"])+("torch", "llvmlite", "threadpoolctl", "pyerfa", "astropy-iers-data")
    cfg = dict(proposal=spec, policy=policy, registration_commit=reg,
               torch_build=os.environ["D471_TORCH"], source_fingerprint=provenance.code_fingerprint(ROOT))
    stamp = provenance.collect(seed=spec["sources"]["master"], config=cfg, packages=packages,
                               dataset_version="D471 excluded procedural check v1",
                               entry_point=__file__, repo_root=ROOT)
    if stamp["git_dirty"]:
        raise ValueError("unclean fixture source")
    result = dict(stage="environment", render=[], guard=[], violations=[], trained=False,
                  allocated_cards=int(os.environ["D471_CARDS"]), setup_seconds=float(os.environ["D471_SETUP"]),
                  platform=platform.platform())
    signal.signal(signal.SIGALRM, expired)
    signal.alarm(runtime["compute_seconds"])
    try:
        if (not platform.python_version().startswith(runtime["python"]+".") or
                stamp["packages"]["torch"] != cfg["torch_build"] or
                any(stamp["packages"][k] != v for k, v in runtime["pins"].items())):
            raise RuntimeError("runtime mismatch")
        execute(spec, policy, keys, result)
    except BudgetExceeded:
        result["violations"].append("timeout")
    except Exception as exc:
        import traceback
        traceback.print_exc()
        result["violations"].append(type(exc).__name__)
    finally:
        signal.alarm(0)
    result.update(seconds=time.monotonic()-t0, cpu_seconds=time.process_time(),
                  max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 if mac else 1))
    if result["seconds"] > runtime["compute_seconds"]:
        result["violations"].append("compute limit")
    if cfg["source_fingerprint"] != provenance.code_fingerprint(ROOT) or provenance.git_is_dirty(ROOT):
        raise RuntimeError("source drift")
    result["passed"] = result["stage"] == "complete" and not result["violations"]
    if path.exists():
        raise FileExistsError(path)
    if mac:
        private = path.with_name("draws-private.json")
        if private.exists():
            raise FileExistsError(private)
        results_io.write_results(private, results={"descriptors": protect_descriptors(result)},
                                 provenance=stamp)
        result["private_ledger_sha256"] = hashing.file_sha256(private)
    results_io.write_results(path, results=result, provenance=stamp)
    print("Fixture decision", result["passed"], "stage", result["stage"], flush=True)


if __name__ == "__main__":
    main()
