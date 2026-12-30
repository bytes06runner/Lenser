"""Private fixed-input D-471 device check. No science producer or weights on disk."""
import base64
from collections import Counter
from importlib.metadata import version
import os
from pathlib import Path
import platform
import resource
import time
import warnings

import numpy as np
import torch
import yaml

from lenser import provenance, results_io
from lenser.d471_readiness import probe, require

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path("/kaggle/working/d471/readiness.json")


def main():
    started = time.monotonic()
    cfg = yaml.safe_load((ROOT/"configs/p6_s3_d471_readiness_v1.yaml").read_text())
    spec = yaml.safe_load((ROOT/"configs/p6_s3_d471_proposal_v1.yaml").read_text())
    require(not OUTPUT.exists() and os.environ.get("D471_JOB") == cfg["registration"]
            and cfg["science"] is False and not spec["limits"]["authorized"], "scope")
    info = dict(policy=cfg, registration=os.environ["D471_MAIN"],
                projection=os.environ["D471_SOURCE"], payload=os.environ["D471_PAYLOAD"])
    prov = provenance.collect(seed=cfg["disposable_seed"], config=info, repo_root=ROOT,
                              dataset_version="D471 algebra readiness v1",
                              entry_point=__file__, packages=(*cfg["pins"], "torch"))
    require(not prov["git_dirty"] and prov["git_commit"] == info["projection"], "source")
    data = dict(stage="runtime", passed=False, cards=int(os.environ["D471_CARDS"]),
                setup_seconds=float(os.environ["D471_SETUP"]), torch=str(torch.__version__))
    try:
        require(0 < data["cards"] <= cfg["allocated_t4_max"] and
                platform.python_version() == cfg["python"] and str(torch.__version__) == cfg["torch"]
                and all(version(k) == v for k, v in cfg["pins"].items()), "runtime pins")
        torch.set_num_threads(cfg["workers"])
        torch.set_num_interop_threads(cfg["workers"])
        require(torch.cuda.is_available() and torch.cuda.device_count() == cfg["active_t4"]
                and "T4" in torch.cuda.get_device_name(0), "T4 allocation")
        data.update(device=torch.cuda.get_device_name(0), cuda=torch.version.cuda,
                    cudnn=torch.backends.cudnn.version(), cpu_threads=torch.get_num_threads())
        sites = np.frombuffer(base64.b64decode(os.environ["D471_GRID"], validate=True),
                              dtype="<f8").reshape(-1, 2).copy()
        with warnings.catch_warnings(record=True) as events:
            warnings.simplefilter("error")
            for category in (DeprecationWarning, PendingDeprecationWarning, FutureWarning, ResourceWarning):
                warnings.simplefilter("always", category)
            try:
                probe(spec, cfg, sites, data)
            finally:
                data["warnings"] = dict(Counter(e.category.__name__ for e in events))
                data["peak_cuda_bytes"] = torch.cuda.max_memory_allocated()
        data["passed"] = True
    except Exception as exc:
        data["failure"] = f"{type(exc).__name__} {exc}"[:400]
    data.update(process_seconds=time.monotonic()-started, cpu_seconds=time.process_time(),
                peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    results_io.write_results(OUTPUT, results=data, provenance=prov)
    print("Engineering only", data["stage"], data["passed"], data.get("failure"), flush=True)


if __name__ == "__main__":
    main()
