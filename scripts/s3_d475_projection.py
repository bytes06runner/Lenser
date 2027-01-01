"""Only settings and blind numerical code enter the D-475 worker tree."""
from pathlib import Path
import os

from lenser import d473 as d
from scripts.s3_d471_package import KERNELS
from scripts.s3_d473_account import ROOT, SPEC, hashing


def put(path,data):
    partial=path.with_suffix(".partial")
    d.require(not os.path.lexists(path),"existing file")
    with partial.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    partial.rename(path)


def contents(prev,pins):
    modules=(*KERNELS,"__init__","hashing","provenance","results_io","d471_guard","d471_safety","d473")
    names=["src/lenser/"+m+".py" for m in modules]+["scripts/s3_d475_worker.py","scripts/s3_d475_env.py",
                                                   "scripts/s3_d474_worker.py","LICENSE"]
    return {**{f:(ROOT/f).read_bytes() for f in names},"spec.yaml":SPEC.read_bytes(),
            "limits.json":d.canonical(dict(runtime=dict(backend=prev["runtime"]["backend"]),
                                           checks=prev["checks"])),"pins.json":d.canonical(pins)}


def project(base,prev,pins):
    tree=base/"projection"
    tree.mkdir(mode=0o700)
    manifest={}
    for name,blob in contents(prev,pins).items():
        path=tree/name
        path.parent.mkdir(exist_ok=True,parents=True)
        put(path,blob)
        manifest[name]=d.digest(blob)
        d.require(hashing.file_sha256(path)==manifest[name],"projection changed")
    return manifest
