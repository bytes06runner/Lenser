"""D-464 only. Retrieve the locked observing metadata, no science files."""
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
import hashlib
from io import StringIO
import json
from pathlib import Path
import sys
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_frame as S


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def post(url, obj):
    try:
        build_opener(NoRedirect).open(url, urlencode(obj).encode(), timeout=100).close()
    except HTTPError as exc:
        if exc.code != 303:
            raise
        return exc.headers["Location"]


def get(url, cap):
    with urlopen(Request(url), timeout=110) as response:
        out = response.read(cap+1)
    if len(out) > cap:
        raise ValueError("metadata size limit")
    return out


def request(req, cap):
    endpoint, params = req["endpoint"], req["params"]
    if endpoint == S.old.TAP:
        return get(endpoint+"?"+urlencode(params), cap)
    job = post(endpoint, params)
    if not job or not job.startswith(endpoint+"/"):
        raise ValueError("unexpected async service")
    post(job+"/phase", {"PHASE":"RUN"})
    for _ in range(25):
        phase = get(job+"/phase", 256).decode().strip()
        if phase == "COMPLETED":
            return get(job+"/results/result", cap)
        if phase not in ("PENDING","QUEUED","EXECUTING"):
            raise RuntimeError(phase, get(job+"/error", 15000)[:500])
        time.sleep(3)
    raise TimeoutError("TAP job")


def spec(cfg, source, q):
    return dict(endpoint=cfg[source]["endpoint"],
                params=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv",
                            MAXREC=cfg["maxrec"], QUERY=q))


def parsed(blob, kind, source, cfg):
    if not blob.endswith(b"\n"):
        raise ValueError("incomplete CSV")
    reader = csv.DictReader(StringIO(blob.decode("utf-8-sig")))
    cols = (["nrows"] if kind == "count" else
            [k.split(".")[-1] for k in cfg[source]["columns"].split(",")])
    if reader.fieldnames != cols:
        raise ValueError("unexpected header", reader.fieldnames and reader.fieldnames[:10])
    rows = list(reader)
    if len(rows) >= cfg["maxrec"] or any(None in r or None in r.values() for r in rows):
        raise ValueError("truncated or invalid CSV")
    if kind == "count":
        if len(rows) != 1 or not rows[0]["nrows"].isdigit():
            raise ValueError("invalid count")
        return int(rows[0]["nrows"])
    return rows


def part(cfg, source, kind, q, fetch=False):
    path = S.RAW/f"{source}_{kind}.csv"
    receipt = path.with_suffix(".json")
    req = spec(cfg, source, q)
    if fetch and not path.exists() and not receipt.exists():
        data = request(req, cfg["max_bytes_per_response"])
        parsed(data,kind,source,cfg)
        meta = dict(request=req, sha256=hashlib.sha256(data).hexdigest(),
                    bytes=len(data), received_utc=datetime.now(timezone.utc).isoformat())
        with path.open("xb") as out:
            out.write(data)
        with receipt.open("x") as out:
            json.dump(meta, out, indent=2)
    meta = json.loads(receipt.read_text())
    blob = path.read_bytes()
    if (meta["request"] != req or meta["sha256"] != hashlib.sha256(blob).hexdigest()
            or meta["bytes"] != len(blob)):
        raise ValueError("changed request or payload")
    return parsed(blob, kind, source, cfg), meta


def inventory(cfg, fetch=False):
    def read(item):
        s, k, q = item
        x, rec = part(cfg, s, k, q, fetch)
        print(s, k, len(x) if k=="rows" else x, flush=True)
        return (s,k), (x,rec)

    with ThreadPoolExecutor(max_workers=3) as pool:
        items = dict(pool.map(read, S.queries(cfg)))
    tables = {}
    for source in ("hst","muse"):
        tables[source] = items[source,"rows"][0]
        if len(tables[source]) != items[source,"count"][0] or not tables[source]:
            raise ValueError("count mismatch or empty table")
    return tables, {f"{s}_{k}.csv":rec for (s,k),(_,rec) in items.items()}


if __name__ == "__main__":
    if sys.argv[1:] != ["--fetch"]:
        raise SystemExit("Use --fetch for the frozen public metadata only")
    S.RAW.mkdir(parents=True, exist_ok=True)
    inventory(S.yaml.safe_load(S.CONFIG.read_text()), fetch=True)
