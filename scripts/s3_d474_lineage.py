"""D-474 metadata-only ancestry, permission and environment inventory. No draws."""
from hashlib import sha256
import importlib.metadata as metadata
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

BASE="0d63a80fad765efac22cab622585ab3c200a9adc"
FILE=ROOT/"configs/p6_s3_d474_manifest_v1.json"
EXCLUDED=ROOT/"logs/private/d474_history.sha256"
PARENT="configs/p6_s3_d472_cpu_v1.yaml"
SPEC="configs/p6_s3_d471_proposal_v1.yaml"
REG="configs/split_registry.yaml"
RESERVED={PARENT,"results/p6/s3_d472_cpu_v1.json","results/p6/s3_d472_wall_v1.json"}
PACKAGES=("astropy-iers-data","packaging","pyxdg","cloudpickle","narwhals","setuptools")
SHARED=("lens","centroid","magnitude")
SINGLE=("morphology","injection","shot-common","shot-extra","sky")


def require(ok,label):
    if not ok:
        raise ValueError(label)


def sha(blob):
    return sha256(blob).hexdigest()


def notices(runtime):
    out={}
    for name in sorted((*runtime["packages"],*PACKAGES)):
        lib=metadata.distribution(name)
        docs={str(path):sha(path.locate().read_bytes()) for path in lib.files
              if ".dist-info/" in str(path) and any(s in path.name.upper() for s in ("COPYING","LICENSE"))}
        require(docs and lib.version==runtime["packages"].get(name,lib.version),name)
        out[name]=dict(version=lib.version,notices=docs)
    return out


def plan():
    spec=yaml.safe_load((ROOT/SPEC).read_bytes())
    parent=yaml.safe_load((ROOT/PARENT).read_bytes())
    src=spec["sources"]
    src.update({k:parent["future"][k] for k in ("master","namespace")})
    entries=registry.load_registry()
    registry.check_registry(entries)
    expected=dict(base_seed=src["master"],split_id=0,dataset="d472_procedural_v1",
                  split="fixture",role="sanity")
    require([e for e in entries if e["base_seed"]==src["master"]]==[expected],"registry")
    keys=previous.keys(spec)
    require(keys==[d471_render.stream_keys(spec,i) for i in range(src["fixture_groups"])],
            "key derivation")
    # Future roles are reserved by address only. Do not initialize their streams.
    roles={}
    seen=set()
    for role,size in (("fixture",src["fixture_groups"]),("learn",src["training_blocks"]),
                      ("calibration",src["calibration_groups"]),("screen",src["evaluation_groups"])):
        if role=="learn":
            local=("morphology","injection","shot-smooth","shot-halo","sky-smooth","sky-halo")
        elif role=="calibration":
            local=("morphology","shot-smooth","sky-smooth")
        else:
            local=SINGLE
        count=src["training_sources_per_block"] if role=="learn" else 1
        rows=[]
        for block in range(size):
            for i,components in [("shared",SHARED)]+[(j,local) for j in range(count)]:
                for component in components:
                    key=sha(f"{src['namespace']}|{src['master']}|{role}|{block}|{i}|{component}".encode())
                    require(key not in seen,"overlapping stream")
                    seen.add(key)
                    rows.append(key)
        roles[role]=dict(authorized=role=="fixture",blocks=size,per_block=count,shared=SHARED,
                         individual=local,ordered_sha256=sha("".join(rows).encode()),keys=len(rows))
    # A group is the connected component of two exposures and all stochastic parents.
    groups=[dict(id=sha(("fixture|"+k["lens"]+"|"+k["morphology"]).encode()),
                 members=["smooth","injected"],block=i) for i,k in enumerate(keys)]
    require(len({g["id"] for g in groups})==len(groups),"group alias")
    edges=dict(shared=[*SHARED,"morphology","shot-common","sky"],
               injection="injected only",increment="shot-extra only at brighter pixel, neither on ties",
               cross_block="none",allowed_global="structural law and optics only")
    return dict(groups=groups,edges=edges,namespace=src["namespace"],master=src["master"],roles=roles,
                fixture_keys=keys,registry=sha((ROOT/REG).read_bytes())), seen


def inventory(info,keys):
    root=str(info["master"]).encode()
    literal=re.compile(rb"(?<![.a-zA-Z0-9_])"+root+rb"(?![.a-zA-Z0-9_])")
    names={}
    declarations=set()
    seen=set()
    # Resolve only eligible paths. No data trees, reserved split inventory or holdout manifests.
    allowed=previous.git("ls-files","--","configs","scripts","src/lenser","kaggle/jobs",
                         "results/p6/s3_*","results/kaggle/p6_s3*",
                         ":(exclude,icase)*holdout*",
                         ":(exclude,icase)*sealed*",
                         ":(exclude,icase)*ladder_v3*",
                         ":(exclude,icase)*d474*").decode().splitlines()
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
            require(name in RESERVED,"unreviewed master or namespace "+name)
            decl=yaml.safe_load(blob) if name==PARENT else json.loads(blob)["provenance"]["config"]
            require(decl==yaml.safe_load((ROOT/PARENT).read_bytes()) and
                    decl["future"]["registered"] is False and not decl["science"] and
                    decl["panel"]["namespace"]!=info["namespace"],"not a reservation")
            declarations.add(name)
        seen.update(m[0] for m in previous.HEX.finditer(blob))
    require(len(names)==len(permitted),"tree coverage")
    for required in (REG,"results/p6/s3_arc_partner_wide_v1.failed_1797739057775985000.json",
                     "results/p6/s3_arc_fixed_v1.failed_1797741860826402000.json","configs/p6_s3_bank_v1.yaml","configs/p6_s3_bank_v2.yaml",
                     "configs/p6_s3_m7_v1.yaml","results/p6/s3_arc_scale_v1_01.json",
                     "results/kaggle/p6_s3_spatial/v1/spatial.json","results/p6/s3_d471_mac_fixture_v1.json",
                     "results/p6/s3_d471_readiness_v1.json","results/p6/s3_d473_cpu_v1.json"):
        require(required in names,"incomplete "+required)
    require(declarations==RESERVED and seen.isdisjoint(k.encode() for k in keys|{g["id"] for g in info["groups"]}),"stream history")
    data=b"\n".join(sorted(seen))+b"\n"
    return dict(history_sha256=sha(data),history_count=len(seen),base=BASE,
                files=len(names),tree_sha256=sha(json.dumps(names,sort_keys=True).encode()),
                development_records=sum(n.startswith("results/") for n in names),
                prior_declarations=sorted(declarations)),data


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
