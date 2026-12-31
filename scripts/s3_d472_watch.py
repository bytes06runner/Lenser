"""External wall-clock limit for the one registered CPU process group."""
from time import monotonic
START = monotonic()

import os
import json
import resource
import signal
import subprocess
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.s3_d472_cpu import (ROOT, OUT, policy, prereqs, results_io,
                          require, disk_use, fingerprint)

RECEIPT = OUT.with_name("s3_d472_wall_v1.json")


def supervise():
    cfg = policy()
    rt = cfg["runtime"]
    stamp = prereqs(cfg,__file__)
    require(not os.path.lexists(RECEIPT),"spent")
    limit = rt["hard_seconds"]
    # Kill the supervisor and all descendants, even during import or output.
    def abort(signum, frame):
        raise InterruptedError(signum)

    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP,signal.SIGALRM):
        signal.signal(sig,abort)
    signal.setitimer(signal.ITIMER_REAL,max(.001,limit-(monotonic()-START)))
    child = subprocess.Popen([sys.executable,"-I","-B",str(ROOT/"scripts/s3_d472_cpu.py"),"--once"],
                             cwd=ROOT, start_new_session=True,
                             env=dict(os.environ,D472_WATCH_PID=str(os.getpid())))
    try:
        code = child.wait(timeout=max(0,limit-5-(monotonic()-START)))
    except (subprocess.TimeoutExpired,InterruptedError):
        code = -9
    finally:
        # An early supervisor exit can leave its worker in this private group.
        try:
            os.killpg(child.pid,signal.SIGKILL)
        except ProcessLookupError:
            pass
        child.wait()
    wall = monotonic()-START
    data = dict(wall_s=wall, code=code, timed_out=code==-9,
                receipt=fingerprint(OUT) if OUT.is_file() else None,
                disk_bytes=disk_use(), supervisor_peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    data["complete"] = code==0 and wall<limit and OUT.is_file() and data["disk_bytes"]<rt["disk_bytes"]
    results_io.write_results(RECEIPT,results=data,provenance=stamp)
    # Neither JSON can certify its own completed write. Require this post-write
    # acknowledgement, the clock and the shell exit status in the independent reader.
    ack = dict(exit_code=code,receipt=fingerprint(RECEIPT),wall_with_receipts=monotonic()-START)
    require(ack["wall_with_receipts"]<limit,"late write")
    print(json.dumps(ack,sort_keys=True),flush=True)
    if not data["complete"]:
        raise SystemExit(1)


if __name__ == "__main__":
    require(sys.argv[1:]==["--once"],"explicit one-use authorization")
    supervise()
