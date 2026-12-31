"""One supervised private submission. Require the owner-approved Active Events control."""
import json
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import s3_d471_dw2_pack as pack
from lenser.d471_dw import require

OPS = ROOT/"logs/private/d471dw2"
CLI = ["uvx","--offline","--with","six","kaggle","kernels"]
TERMINAL = {"CANCEL_ACKNOWLEDGED","COMPLETE","ERROR","CANCELED","CANCELLED","CANCEL"}


def command(args, limit):
    p = subprocess.run(CLI+args, stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                       timeout=limit,text=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def main():
    require(sys.argv[1:] == ["--active-events-verified"],"live supervision required")
    OPS.mkdir(parents=True,exist_ok=True)
    with (OPS/"one-submission.lock").open("x") as marker:
        marker.write(pack.TAG+"\n")
    package = OPS/"upload"
    record = pack.build(package)
    issued = record["issued"]
    with (OPS/"pack.json").open("x") as handle:
        json.dump(record,handle)
    with (OPS/"events.jsonl").open("x") as log:
        def elapsed():
            return time.time()-issued

        def note(event):
            item = dict(time=time.time(), event=event)
            print(json.dumps(item),file=log,flush=True)
            print(round(elapsed(),1),event,flush=True)

        require(0 <= elapsed() < 10 and record["metadata"]["id"] == pack.SLUG,"launch window")
        note("SUBMIT")
        try:
            answer = command(["push","-p",str(package),"-t","900","--accelerator","NvidiaTeslaT4"],45)
        except (OSError, subprocess.TimeoutExpired):
            answer = ""
        with (OPS/"response.txt").open("x") as out:
            print(answer,file=out)
        if "version 1 " not in answer.lower():
            note("CHECK_ACTIVE_EVENTS_NOW")
        else:
            note("VERSION_1")
        queue_alert = runtime_alert = False
        previous = time.monotonic()
        while elapsed() < 890:
            tick = time.monotonic()
            try:
                status = command(["status",pack.SLUG+"/1"],8)
                match = re.search(r"KernelWorkerStatus\.([A-Z_]+)",status)
                event = match.group(1) if match else "UNKNOWN"
            except (OSError, subprocess.TimeoutExpired):
                event = "UNKNOWN"
            note(event)
            if event in TERMINAL:
                return
            if event != "RUNNING" and elapsed() >= 100 and not queue_alert:
                note("CANCEL_IN_ACTIVE_EVENTS")
                queue_alert = True
            if elapsed() >= 750 and not runtime_alert:
                note("RUNTIME_CANCEL_IN_ACTIVE_EVENTS")
                runtime_alert = True
            require(tick >= previous, "clock")
            previous = tick
            time.sleep(max(0,10-(time.monotonic()-tick)))
        note("TERMINAL_UNVERIFIED")


if __name__=="__main__":
    main()
