"""Owner-approved Mac execution of the same excluded D-471 fixtures, once only."""
import argparse
from importlib.metadata import version
import os
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from scripts import s3_d471_package as P, s3_d471_fixture as F, s3_d471_lineage as L

TAG = "d471-fixture-mac-v1"
UPDATE = "configs/p6_s3_d471_mac_v1.yaml"
DEST = ROOT / "logs/private/d471run/mac-v1"


def settings(ref):
    P.verify(ref)
    update = yaml.safe_load(P.get(ref, UPDATE))
    original = P.git("rev-parse", f"refs/tags/{P.TAG}^{{commit}}").decode().strip()
    if update["original"] != original:
        raise ValueError("registration changed")
    P.git("merge-base", "--is-ancestor", original, update["parent"])
    P.git("merge-base", "--is-ancestor", update["parent"], ref)
    # The wrapper changes compute backend and receipt paths. All numerical
    # implementations, the exclusion ledger and the proposal must be identical.
    for path in (*P.FILES, "configs/split_registry.yaml", "scripts/s3_d471_lineage.py"):
        if path != "scripts/s3_d471_fixture.py" and P.get(ref, path) != P.get(original, path):
            raise ValueError(f"changed fixture input {path}")
    return F.mac_policy(yaml.safe_load(P.get(ref, P.POLICY)), update)


def launch():
    started = time.monotonic()
    ref = P.git("rev-parse", f"refs/tags/{TAG}^{{commit}}").decode().strip()
    if (ref != P.git("rev-parse", "HEAD").decode().strip()
            or P.git("status", "--porcelain", "-uno")
            or P.git("ls-remote", "origin", f"refs/tags/{TAG}").split()[:1] != [ref.encode()]):
        raise ValueError("only run the pushed clean Mac registration")
    policy = settings(ref)
    runtime = policy["runtime"]
    if ((platform.system(), platform.machine()) != ("Darwin", "arm64")
            or not platform.python_version().startswith(runtime["python"]+".")
            or version("torch") != runtime["torch"]
            or any(version(k) != v for k, v in runtime["pins"].items())):
        raise ValueError("wrong Mac environment")
    P.check_lineage(policy, L.audit())
    if (ROOT/"results/p6/s3_d471_mac_fixture_v1.json").exists():
        raise FileExistsError("archived run")
    with TemporaryDirectory() as td:
        tmp = Path(td)
        source, _ = P.project(ref, tmp, extra=(UPDATE,))
        root = tmp/"project"
        # Never inherit an alternate package tree or an interactive numerical backend.
        env = dict(PATH=os.environ["PATH"], HOME=str(tmp), TMPDIR=str(tmp),
                   PYTHONPATH=str(root/"src"), PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1",
                   NUMBA_CACHE_DIR=str(tmp/"jit"), D471_OUT=str(DEST), D471_CARDS="0",
                   D471_TORCH=version("torch"), D471_MAIN=ref, D471_SOURCE=source,
                   D471_EXECUTION=TAG, MPLBACKEND="Agg", PYTHONUNBUFFERED="1")
        for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                    "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMBA_NUM_THREADS"):
            env[key] = str(runtime["numerical_workers"])
        elapsed = time.monotonic()-started
        if elapsed + runtime["compute_seconds"] + 15 > runtime["launch_timeout_seconds"]:
            raise TimeoutError("setup time")
        env["D471_SETUP"] = str(elapsed)
        DEST.mkdir(parents=True, exist_ok=False)
        print("Mac excluded fixtures", ref, source, flush=True)
        subprocess.run([sys.executable, "-B", str(root/"scripts/s3_d471_fixture.py")],
                       cwd=root, env=env, check=True, timeout=runtime["compute_seconds"]+15)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-registered-once", required=True, action="store_true")
    parser.parse_args()
    launch()
