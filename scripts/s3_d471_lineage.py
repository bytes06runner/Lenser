"""Static pre-draw and post-receipt lineage check. No observation or split loading."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

import yaml

ROOT = Path(__file__).resolve().parents[1]
BASE = "5a2cd38a93f431f9c33bf8f6bc1c4caf339e58cf"
SPEC = "configs/p6_s3_d471_proposal_v1.yaml"
POLICY = "configs/p6_s3_d471_fixture_v1.yaml"
PRIOR = ("configs", "src/lenser", "scripts", "kaggle/jobs", "results/p6",
         "results/kaggle")
HEX = re.compile(rb"(?<![a-f0-9])[a-f0-9]{64}(?![a-f0-9])")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def keys(spec):
    """Independently enumerate fixture key addresses. No random-number generator."""
    s = spec["sources"]
    shared = ("lens", "centroid", "magnitude")
    names = shared + ("morphology", "injection", "shot-common", "shot-extra", "sky")
    rows = []
    for i in range(s["fixture_groups"]):
        def digest(name):
            raw = "|".join([s["namespace"], str(s["master"]), "fixture", str(i),
                            "shared" if name in shared else "0", name])
            return hashlib.sha256(raw.encode()).hexdigest()
        rows.append({k: digest(k) for k in names})
    return rows


def audit(extras=()):
    spec = yaml.safe_load((ROOT/SPEC).read_text())
    policy = yaml.safe_load((ROOT/POLICY).read_text())
    s = spec["sources"]
    from lenser.registry import check_registry
    entries = yaml.safe_load((ROOT/"configs/split_registry.yaml").read_text())["entries"]
    check_registry(entries)
    expected = dict(base_seed=s["master"], split_id=0, dataset="d471_procedural_v1",
                    split="fixture", role="sanity")
    if [x for x in entries if x["base_seed"] == s["master"]] != [expected]:
        raise ValueError("unregistered or reused fixture root")
    rows = keys(spec)
    ids = [v for row in rows for v in row.values()] + list(extras)
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate fixture identity")
    seeds = [s["master"], s["training_seed"], s["order_seed"], policy["split"]["network_check_seed"]]
    if len(set(seeds)) != len(seeds):
        raise ValueError("seed roles overlap")
    pattern = re.compile(rb'(?<![0-9])(?:' + b'|'.join(str(n).encode() for n in seeds)
                         + rb')(?![0-9])')
    sought = {v.encode() for v in ids}
    index = {}
    # Pin the pre-proposal tracked tree. Read only source text and public development
    # JSON for identifier matches. Do not load any images or enumerate sealed paths.
    for record in git("ls-tree", "-r", BASE, "--", *PRIOR).decode().splitlines():
        info, name = record.split("\t", 1)
        if not name.endswith((".yaml", ".py", ".json")) or re.search("holdout|sealed", name):
            continue
        if name.startswith("results/") and not name.startswith(("results/p6/s3_", "results/kaggle/p6_s3")):
            continue
        path = ROOT/name
        data = (git("show", f"{BASE}:{name}") if name == "configs/split_registry.yaml"
                else path.read_bytes())
        blob = hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
        if blob != info.split()[-1]:
            raise ValueError(f"pinned ancestry changed: {name}")
        index[name] = blob
        if s["namespace"].encode() in data or any(m[0] in sought for m in HEX.finditer(data)):
            raise ValueError(f"stream or fingerprint collision: {name}")
        # Compare integer seed tokens in code/config and numeric seed fields in records.
        lines = data.splitlines() if pattern.search(data) else ()
        for line in lines:
            if not pattern.search(line):
                continue
            if name.endswith(".json") and b"seed" not in line.lower():
                continue
            if re.search(rb'(?<![.a-zA-Z0-9_])(?:' + b'|'.join(str(n).encode() for n in seeds)
                         + rb')(?![.a-zA-Z0-9_])', line):
                raise ValueError(f"inspect seed collision: {name}")
    for required in ("configs/split_registry.yaml", "configs/p6_s3_bank_v1.yaml",
                     "configs/p6_s3_bank_v2.yaml", "configs/p6_s3_m7_v1.yaml",
                     "results/p6/s3_arc_scale_v1_01.json", "results/kaggle/p6_s3_spatial/v1/spatial.json"):
        if required not in index:
            raise ValueError(f"incomplete history: {required}")
    def canonical(o):
        return hashlib.sha256(json.dumps(o, sort_keys=True).encode()).hexdigest()
    return dict(base=BASE, inventory=canonical(index), files=len(index),
                development_records=sum(n.startswith("results/") for n in index),
                addresses=canonical(rows), fixture_keys=sum(map(len, rows)),
                extra_fingerprints=len(extras))


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True))
