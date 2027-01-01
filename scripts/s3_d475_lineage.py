"""D-475 metadata-only ancestry, permission and environment inventory. No draws."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lenser import d471_render, registry
from scripts import s3_d471_lineage as previous

from scripts import s3_d474_lineage as old
from scripts.s3_d474_lineage import require, notices, sha, PARENT, SPEC, REG

BASE="32601cc9e57aa38a801538720072b986b120d322"
SPLIT=ROOT/"configs/p6_s3_d475_split_v1.yaml"
FILE=ROOT/"configs/p6_s3_d475_manifest_v1.json"
EXCLUDED=ROOT/"logs/private/d475_history.sha256"


def plan():
    split=yaml.safe_load(SPLIT.read_bytes())
    entry=split["entry"]
    registry.check_registry([*registry.load_registry(),entry])
    spec=yaml.safe_load((ROOT/SPEC).read_bytes())
    src=spec["sources"]
    src.update(master=entry["base_seed"],namespace=split["namespace"])
    before=json.loads(old.FILE.read_bytes())
    require(entry["role"]=="sanity" and entry["split"]=="fixture" and
            src["namespace"]!=before["namespace"] and src["master"]!=before["master"],
            "reused or scientific role")
    keys=previous.keys(spec)
    require(keys==[d471_render.stream_keys(spec,i) for i in range(src["fixture_groups"])],
            "key derivation")
    groups=[dict(id=sha(("fixture|"+k["lens"]+"|"+k["morphology"]).encode()),
                 members=["smooth","injected"],block=i) for i,k in enumerate(keys)]
    addresses={v for row in keys for v in row.values()}
    require(len(groups)==8 and len(addresses)==8*len(groups) and
            len(addresses|{g["id"] for g in groups})==9*len(groups),"group or stream alias")
    return dict(groups=groups,edges=before["edges"],namespace=src["namespace"],master=src["master"],
                fixture_keys=keys,entry=entry,registry=sha((ROOT/REG).read_bytes()),
                extension=sha(SPLIT.read_bytes()),previous=sha(old.FILE.read_bytes())),addresses


def inventory(info,keys):
    root=str(info["master"]).encode()
    literal=re.compile(rb"(?<![.a-zA-Z0-9_])"+root+rb"(?![.a-zA-Z0-9_])")
    names={}
    seen=set()
    # Resolve only eligible paths. No data trees, reserved split inventory or holdout manifests.
    allowed=previous.git("ls-files","--","configs","scripts","src/lenser","kaggle/jobs",
                         "results/p6/s3_*","results/kaggle/p6_s3*",
                         ":(exclude,icase)*holdout*",
                         ":(exclude,icase)*sealed*",
                         ":(exclude,icase)*ladder_v3*",
                         ":(exclude,icase)*d475*").decode().splitlines()
    allowed.extend(["configs/p6_s3_d475_start_v1.yaml","results/p6/s3_d475_start_v1.json",
                    *["scripts/s3_d475_"+k+".py" for k in ("env","worker","start","projection")]])
    permitted=[p for p in allowed if p.endswith((".py",".json",".yaml"))]
    for line in previous.git("ls-tree","-r",BASE,"--",*permitted).decode().splitlines():
        meta, name=line.split("\t",1)
        if not name.endswith((".py",".json",".yaml")) or re.search("sealed|holdout",name,re.I):
            continue
        if name.startswith("results/") and not name.startswith(("results/p6/s3_","results/kaggle/p6_s3")):
            continue
        blob=previous.git("show",BASE+":"+name) if name==REG else (ROOT/name).read_bytes()
        oid=meta.split()[-1]
        from hashlib import sha1
        require(sha1(b"blob "+str(len(blob)).encode()+b"\0"+blob).hexdigest()==oid,name)
        names[name]=oid
        if info["namespace"].encode() in blob or (root in blob and literal.search(blob)):
            raise ValueError("prior stream address in "+name)
        seen.update(m[0] for m in previous.HEX.finditer(blob))
    require(len(names)==len(permitted),"tree coverage")
    for required in (REG,"results/p6/s3_d474_review_v1.json",
                     "configs/p6_s3_d474_manifest_v1.json","results/p6/s3_d475_start_v1.json","results/p6/s3_arc_partner_wide_v1.failed_1797739057775985000.json",
                     "results/p6/s3_arc_fixed_v1.failed_1797741860826402000.json","configs/p6_s3_bank_v1.yaml","configs/p6_s3_bank_v2.yaml",
                     "configs/p6_s3_m7_v1.yaml","results/p6/s3_arc_scale_v1_01.json",
                     "results/kaggle/p6_s3_spatial/v1/spatial.json","results/p6/s3_d471_mac_fixture_v1.json",
                     "results/p6/s3_d471_readiness_v1.json","results/p6/s3_d473_cpu_v1.json"):
        require(required in names,"incomplete "+required)
    # The previous raw file is private. Its path-redacted archive is committed in the review.
    prior=json.loads((ROOT/"results/p6/s3_d474_review_v1.json").read_bytes())["results"]
    require(prior["receipts"]["archive"]["results"]["failure"]=="AstropyUserWarning"
            and prior["completed_pairs"]==0,"previous receipt")
    before,blocked=old.plan()
    seen.update(k.encode() for k in blocked)
    legacy=json.loads(old.FILE.read_bytes())
    require(all(legacy[k]==v for k,v in json.loads(json.dumps(before)).items()),"previous exclusions")
    require(seen.isdisjoint(k.encode() for k in keys|{g["id"] for g in info["groups"]}),"stream history")
    data=b"\n".join(sorted(seen))+b"\n"
    return dict(history_sha256=sha(data),history_count=len(seen),base=BASE,
                files=len(names),tree_sha256=sha(json.dumps(names,sort_keys=True).encode()),
                development_records=sum(n.startswith("results/") for n in names),
                reserved_prior_keys=len(blocked)),data


def freeze():
    scope,keys=plan()
    checked,data=inventory(scope,keys)
    scope.update(checked,dependencies=notices(yaml.safe_load((ROOT/PARENT).read_bytes())["runtime"]))
    return json.dumps(scope,sort_keys=True,indent=2)+"\n",data


if __name__=="__main__":
    payload,data=freeze()
    if sys.argv[1:]==["--prepare"]:
        with FILE.open("x") as out:
            out.write(payload)
        with EXCLUDED.open("xb") as out:
            out.write(data)
    elif sys.argv[1:]==["--verify"]:
        require(FILE.read_text()==payload and EXCLUDED.read_bytes()==data,"manifest mismatch")
    else:
        raise SystemExit("use --prepare or --verify")
    print(sha(payload.encode()),len(data))
