"""Private dw entry. A registered code-only capsule is appended at packaging."""
import base64
from hashlib import sha256
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time


def scratch(*roots):
    total = 0
    for root in roots:
        for directory, _, files in os.walk(root):
            for name in files:
                try:
                    total += os.lstat(os.path.join(directory, name)).st_size
                except FileNotFoundError:
                    continue  # installer temporary files
    return total


def launch(registration, source, payload, encoded, issued):
    started = time.monotonic()
    waiting = time.time()-issued
    if not 0 <= waiting < 300:
        raise TimeoutError("launch window expired")
    out = Path("/kaggle/working/d471")
    out.mkdir(exist_ok=False)
    result = {"registered": registration, "source": source, "payload": payload,
              "issued": issued, "started": time.time(), "success": False, "peak_scratch": 0}
    try:
        cards = subprocess.check_output(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                                        text=True, timeout=10).strip().splitlines()
        result["cards"] = cards
        if not 1 <= len(cards) <= 2 or any("T4" not in name for name in cards):
            raise ValueError("T4 inventory")
        env = dict(os.environ, D471_CARDS=str(len(cards)), CUDA_VISIBLE_DEVICES="0",
                   CUBLAS_WORKSPACE_CONFIG=":4096:8", PYTHONDONTWRITEBYTECODE="1",
                   OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                   NUMBA_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            root = work/"source"
            bundle = work/"source.bundle"
            data = base64.b64decode(encoded, validate=True)
            if sha256(data).hexdigest() != payload:
                raise ValueError("payload drift")
            bundle.write_bytes(data)
            subprocess.run(["git", "clone", "-q", str(bundle), str(root)], timeout=15, check=True)
            head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root,
                                           timeout=5, text=True).strip()
            if head != source:
                raise ValueError("projection drift")
            import yaml
            cfg = yaml.safe_load((root/"configs/p6_s3_d471_dw_v2.yaml").read_text())
            if not (cfg["registration"]=="d471-dw-cost-v2" and not cfg["science"] and not cfg["training"]):
                raise ValueError("scope")
            env.update(TMPDIR=tmp, CUDA_CACHE_DISABLE="1", HOME=str(work), D471_MAIN=registration,
                       D471_SOURCE=source, D471_PAYLOAD=payload,
                       D471_JOB=cfg["registration"], PYTHONPATH=str(root/"src"))

            def run(cmd, limit):
                end = min(started+cfg["stop_child_s"]-waiting, time.monotonic()+limit)
                proc = subprocess.Popen(cmd, cwd=root, env=env, start_new_session=True)
                try:
                    while True:
                        size = scratch(work, out)
                        result["peak_scratch"] = max(size, result["peak_scratch"])
                        if size >= cfg["scratch_bytes"]:
                            raise RuntimeError("scratch cap")
                        if time.monotonic() >= end:
                            raise TimeoutError("wall cap")
                        if proc.poll() is not None:
                            if proc.returncode:
                                raise RuntimeError("child exit "+str(proc.returncode))
                            return
                        time.sleep(0.5)
                finally:
                    if proc.poll() is None:
                        os.killpg(proc.pid, signal.SIGKILL)
                        proc.wait()

            result["stage"] = "dependencies"
            requirements = work/"fixed.txt"
            requirements.write_text("".join(
                f"{a['url']} --hash=sha256:{a['sha256']}\n" for a in cfg["artifacts"].values()))
            run([sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
                 "--no-cache-dir", "--no-index", "--no-deps", "--no-build-isolation",
                 "--require-hashes", "--target", str(work/"pinned"), "-r", str(requirements)],
                cfg["setup_seconds"])
            result["stage"] = "probe"
            if time.monotonic()-started >= cfg["setup_seconds"]:
                raise TimeoutError("setup")
            env["PYTHONPATH"] += os.pathsep + str(work/"pinned")
            lib = list((work/"pinned").rglob("libnvrtc.so.13"))
            if len(lib) != 1:
                raise RuntimeError("missing pinned compiler")
            env["LD_LIBRARY_PATH"] = str(lib[0].parent)+os.pathsep+env.get("LD_LIBRARY_PATH","")
            env["D471_START"] = str(started)
            run([sys.executable, "-B", str(root/"scripts/s3_d471_dw.py")],
                cfg["timeout_seconds"])
            result["success"] = json.loads((out/"dw.json").read_text())["results"]["measured"]
    except Exception as exc:
        result["error"] = f"{type(exc).__name__} {exc}"[:320]
    result["wall_seconds"] = time.monotonic()-started
    with (out/"execution.json").open("x") as f:
        json.dump(result, f, allow_nan=False)
    print(result, flush=True)


if __name__ == "__main__":
    launch(*CAPSULE)
