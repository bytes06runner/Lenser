"""Private launcher. The registration packer appends a code-only Git bundle."""
import base64
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


def main(registration, source, bundle_hash, encoded):
    started = time.monotonic()
    def remaining():
        seconds = 1200 - (time.monotonic()-started)
        if seconds <= 0:
            raise TimeoutError("D-471 session cap")
        return seconds

    # The host may provide multiple GPUs. Record allocation before isolating one.
    cards = subprocess.check_output(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                                    text=True, timeout=remaining()).strip().splitlines()
    if not cards or len(cards) > 2:
        raise ValueError("unexpected GPU inventory")
    print("allocated", cards, flush=True)
    env = dict(os.environ, D471_CARDS=str(len(cards)), CUDA_VISIBLE_DEVICES="0", CUBLAS_WORKSPACE_CONFIG=":4096:8",
               PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", NUMBA_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    out = Path("/kaggle/working/d471")
    out.mkdir(exist_ok=False)
    with tempfile.TemporaryDirectory() as tmp:
        env.update(NUMBA_CACHE_DIR=str(Path(tmp)/"jit"))
        root = Path(tmp) / "fixture"
        bundle = Path(tmp) / "fixture.bundle"
        data = base64.b64decode(encoded, validate=True)
        if hashlib.sha256(data).hexdigest() != bundle_hash:
            raise ValueError("payload mismatch")
        bundle.write_bytes(data)
        subprocess.run(["git", "clone", "-q", "-b", "fixture", str(bundle), str(root)], check=True, timeout=remaining())
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True, timeout=remaining()).strip()
        if head != source:
            raise ValueError("source mismatch")
        print("D-471 fixture", registration, head, sys.version, flush=True)
        import yaml
        policy = yaml.safe_load((root/"configs/p6_s3_d471_fixture_v1.yaml").read_text())
        runtime = policy["runtime"]
        if runtime["launch_timeout_seconds"] != 1200:
            raise ValueError("session time mismatch")
        pins = [k+"=="+v for k, v in runtime["pins"].items()]
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
                        *pins], check=True, env=env, timeout=min(235, remaining()))
        # Bind the exact installed CUDA build in the environment before the runner starts.
        from importlib.metadata import version
        torch_pin = version("torch")
        env.update(PYTHONPATH=str(root/"src"), D471_TORCH=torch_pin, D471_MAIN=registration, D471_SOURCE=source,
                   D471_SETUP=str(time.monotonic()-started))
        subprocess.run([sys.executable, "-B", str(root/"scripts/s3_d471_fixture.py")],
                       cwd=root, env=env, check=True, timeout=min(runtime["compute_seconds"]+15,
                           runtime["launch_timeout_seconds"]-(time.monotonic()-started)))


if __name__ == "__main__":
    main(*CAPSULE)
