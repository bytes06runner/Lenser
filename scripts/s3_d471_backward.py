"""Single-use fixed-input gradient experiment. Never a training or readiness entry."""
import base64
from collections import Counter
from importlib.metadata import version
import os
from pathlib import Path
import platform
import resource
import signal
import sys
import time
import warnings

import numpy as np
import torch
import yaml

from lenser import provenance, results_io
from lenser.d471_backward import probe, require

ROOT = Path(__file__).resolve().parents[1]
CFG = "configs/p6_s3_d471_backward_v1.yaml"
SPEC = "configs/p6_s3_d471_proposal_v1.yaml"


def main():
    started = time.monotonic()
    cfg = yaml.safe_load((ROOT/CFG).read_text())
    spec = yaml.safe_load((ROOT/SPEC).read_text())
    require(not cfg["science"] and not spec["limits"]["authorized"], "scope")
    local = sys.argv[1:] == ["--mac-once"]
    if local:
        sys.path.insert(0, str(ROOT))
        from scripts import s3_d471_back_pack as pack
        output = ROOT/"results/p6/s3_d471_backward_mac_v1.json"
        require(not output.exists(), "closed")
        ref = pack.old.git("rev-parse", "refs/tags/"+pack.TAG).decode().strip()
        require(ref == provenance.git_commit(ROOT), "registration")
        _, raw = pack.verify(ref)
        info = dict(registration=ref, policy=cfg, projection=ref)
        pins = cfg["mac_runtime"]["packages"]
        role = "mac"
        signal.alarm(270)
    else:
        output = Path("/kaggle/working/d471/backward.json")
        require(not output.exists() and len(sys.argv) == 1 and
                os.environ.get("D471_JOB") == cfg["registration"], "Kaggle deployment only")
        info = dict(policy=cfg, registration=os.environ["D471_MAIN"],
                    projection=os.environ["D471_SOURCE"], payload=os.environ["D471_PAYLOAD"])
        pins = cfg["pins"]
        role = "kaggle"
        raw = base64.b64decode(os.environ["D471_GRID"], validate=True)
    prov = provenance.collect(seed=cfg["controls"][role]["seed"], config=info, repo_root=ROOT,
                              dataset_version="D471 backward engineering "+role+" v1",
                              entry_point=__file__, packages=sorted(set(pins)|{"torch"}))
    require(not prov["git_dirty"] and prov["git_commit"] == info["projection"], "source")
    data = dict(stage="runtime", measured=False, torch=str(torch.__version__),
                torch_git=torch.version.git_version, cards=0, role=role)
    try:
        require(all(version(k)==v for k,v in pins.items()), "runtime pins")
        torch.set_num_threads(cfg["workers"])
        torch.set_num_interop_threads(cfg["workers"])
        data["cpu_threads"] = torch.get_num_threads()
        data["interop"] = torch.get_num_interop_threads()
        if local:
            require(platform.python_version() == cfg["mac_runtime"]["python"] and
                    platform.machine() == "arm64" and sys.platform == "darwin", "Mac pins")
        else:
            data.update(cards=int(os.environ["D471_CARDS"]),setup_seconds=float(os.environ["D471_SETUP"]),
                        cuda=torch.version.cuda, cudnn=torch.backends.cudnn.version())
            require(0 < data["cards"] <= cfg["allocated_t4_max"] and
                    platform.python_version() == cfg["python"] and
                    all(data[k] == cfg[k] for k in ("torch", "torch_git", "cuda", "cudnn")), "CUDA pins")
            require(torch.cuda.is_available() and torch.cuda.device_count() == cfg["active_t4"]
                    and "T4" in torch.cuda.get_device_name(0), "allocation")
            data.update(device=torch.cuda.get_device_name(0))
        sites = np.frombuffer(raw,dtype="<f8").reshape(-1,2).copy()
        with warnings.catch_warnings(record=True) as events:
            warnings.simplefilter("error")
            for category in (DeprecationWarning,PendingDeprecationWarning,FutureWarning,ResourceWarning):
                warnings.simplefilter("always", category)
            try:
                probe(spec,cfg,sites,role,data)
            finally:
                data["warnings"] = dict(Counter(e.category.__name__ for e in events))
                if not local:
                    data["peak_cuda_bytes"] = torch.cuda.max_memory_allocated()
        data["measured"] = data["stage"] == "complete"
    except Exception as exc:
        data["failure"] = f"{type(exc).__name__} {exc}"[:500]
    data.update(process_seconds=time.monotonic()-started,cpu_seconds=time.process_time(),
                peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if local else 1024))
    require(not output.exists(), "closed")
    results_io.write_results(output, results=data, provenance=prov)
    print("Measured only", data["stage"], data["measured"], data.get("failure"), flush=True)
    if local:
        signal.alarm(0)
        require(data["measured"], "Mac stop")


if __name__ == "__main__":
    main()
