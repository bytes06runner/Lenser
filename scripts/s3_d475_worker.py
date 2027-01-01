"""Isolated parity worker. No truth, fixtures or renderer in this projection."""
import time
clock = time.monotonic_ns
START, UTC = clock(), time.time_ns()

import ctypes
import json
import os
from pathlib import Path
import resource
import signal
import sys
import warnings

# One absolute reservation. Even a blocked import or lost coordinator cannot
# leave workers running after the same deadline. Never catch the hard alarm.
if __name__ == "__main__":
    limit_ns = START+900_000_000_000
    if sys.argv[1:2] == ["--worker"]:
        limit_ns = min(limit_ns, int(os.environ.pop("D475_END_NS")))
    signal.signal(signal.SIGALRM, signal.SIG_DFL)
    signal.setitimer(signal.ITIMER_REAL, max(.000001,(limit_ns-clock())/1e9))

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/"src"))
if __name__=="__main__" and (Path.cwd()/".numba_config.yaml").exists():
    raise RuntimeError("numba override")
from lenser import d473 as d
from lenser.d473 import require, digest, wire, unpack
import numpy as np

THREADS = ("OMP_NUM_THREADS","NUMBA_NUM_THREADS","OPENBLAS_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS","BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS")


def put(path, data):
    """Publish only complete bytes. Every path belongs to one writer."""
    tmp = path.with_suffix(".partial")
    require(not os.path.lexists(path), "would overwrite")
    with tmp.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    tmp.rename(path)



from scripts import s3_d475_env as env
from scripts.s3_d474_worker import measure
require(Path(env.__file__).resolve().parent==ROOT/"scripts" and
        Path(measure.__code__.co_filename).resolve().parent==ROOT/"scripts","worker code origin")


def imports():
    for key,mod in tuple(sys.modules.items()):
        if key=="lenser" or key.startswith("lenser."):
            require(Path(mod.__file__).resolve().parent == ROOT/"src/lenser","foreign import")


def worker(slot):
    """Private interpreter, private scratch and cache. No sibling arrays."""
    from threadpoolctl import threadpool_info
    import numpy as np
    import numba
    root = ROOT.parent/slot
    require(slot in ("S","L","R") and root==Path.cwd() and
            os.getppid()==int(os.environ.pop("D475_PARENT")) and
            d.digest(os.environ.pop("D475_KEY").encode())==(root/"token").read_text()
            and sys.flags.isolated and sys.dont_write_bytecode, "supervised only")
    (root/"started").touch(exist_ok=False)
    require(numba.config.CACHE_DIR==str(root/"jit") and os.environ["TMPDIR"]==str(root/"tmp")
            and os.environ["CUDA_VISIBLE_DEVICES"]=="" and os.environ["NUMBA_DISABLE_CUDA"]=="1",
            "private runtime")
    import yaml
    spec = yaml.safe_load((ROOT/"spec.yaml").read_bytes())
    prev = json.loads((ROOT/"limits.json").read_bytes())
    blas = ctypes.CDLL("/System/Library/Frameworks/Accelerate.framework/Accelerate")
    require(blas.BLASSetThreading(1)==0,"BLAS mode")
    def single():
        require(blas.BLASGetThreading()==1 and numba.config.NUMBA_NUM_THREADS==1
                and all(os.environ.get(k)=="1" for k in THREADS)
                and np.__config__.CONFIG["Build Dependencies"]["blas"]["name"]==prev["runtime"]["backend"]
                and all(lib["num_threads"]==1 for lib in threadpool_info()), "thread or backend")
        imports()
        return True
    probe=env.validate(root,ROOT,json.loads((ROOT/"pins.json").read_bytes()))
    put(root/"environment.json",d.canonical(probe))
    from lenstronomy.Conf import config_loader
    require(config_loader.conf_file==config_loader.default_config_file,"external config")
    single()
    put(root/"ready",b"ready")
    for t in range(16):
        token=sys.stdin.buffer.read(1)
        if t==0 and token==b"!" and sys.stdin.buffer.read(1)==b"":
            put(root/"startup-only",b"no tasks")
            return
        require(token==bytes([t]),"missing dispatch")
        received = clock()
        image = (root/f"{t}.in").read_bytes()
        (root/f"{t}.in").unlink()
        start = clock()
        trace = {}
        try:
            measure(image,spec,prev["checks"],trace)
            end = clock()
            single()
            record = dict(start=start, end=end, received=received, pid=os.getpid(), slot=slot,
                          trace=trace,digest=d.digest(d.canonical(trace)))
            put(root/f"{t}.out", d.canonical(record))
        except Exception as e:
            put(root/"rejected",d.canonical(dict(stage=t,trace=trace,error=type(e).__name__,
                                                 reason=str(e)[:180])))
            raise
    put(root/"done", d.canonical(dict(single=single(),tasks=16,peak=usage().ru_maxrss)))


def usage():
    return resource.getrusage(resource.RUSAGE_SELF)


if __name__=="__main__":
    warnings.simplefilter("error")
    require(len(sys.argv)==3 and sys.argv[1]=="--worker","supervised only")
    worker(sys.argv[2])
