"""Secondary index to the archived classification evidence. No new empirical results."""
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lenser import provenance, results_io

BASE="7d5244578fd5af4e535eefa5c4991f44211c5224"
OUT=ROOT/"results/p6/s3_d475_index_v1.json"
INPUTS=("docs/audits/P6_recheck.md","results/p5/confirmatory_v1.json")
SCOPE="D475 aggregate evidence index only"


def require(ok,message):
    if not ok:
        raise ValueError(message)


def index():
    raw=[subprocess.check_output(["git","show",BASE+":"+p],cwd=ROOT) for p in INPUTS]
    require(all(blob==(ROOT/p).read_bytes() for p,blob in zip(INPUTS,raw,strict=True)),"source drift")
    cfg=dict(commit=BASE,source_sha256={k:sha256(v).hexdigest() for k,v in zip(INPUTS,raw,strict=True)})
    # Quote the existing review's denominators verbatim, without accessing
    # per-image predictions. Do not infer the transformer's refusals.
    line,=[s for s in raw[0].decode().splitlines() if s.startswith("| C023 |")]
    matches=re.findall(r"([0-9,]+) of ([0-9,]+) \((pt|scratch)\)",line)
    clean=re.findall(r"(\d+)% \((pt|scratch)\)",line.split("already refuses about ")[-1])
    require("On F5_pyhalo_0.025, M1 refuses " in line and len(matches)==len(clean)==2,"review format")
    refusal={"resnet18_"+name:dict(refused=int(a.replace(",","")),total=int(b.replace(",","")),
              clean_approx_pct=int(dict((n,v) for v,n in clean)[name])) for a,b,name in matches}
    require(set(refusal)=={"resnet18_pt","resnet18_scratch"} and all(
        0<=r["refused"]<=r["total"] and 0<=r["clean_approx_pct"]<=100 for r in refusal.values()),"review rows")
    r=json.loads(raw[1])["results"]
    c=r["confirmatory"]
    c2,=[t for t in c["tests"] if t["hypothesis"]=="C2"]
    # Avoid the archived floating underflow. Bound the Holm result from above
    # by the Bonferroni adjustment of the exact upper binomial tail.
    n=c2["n"]
    k=round(n*c2["estimate"])
    require(k/n==c2["estimate"] and c2["n_missing_information"]==0,"C2 count")
    places=300
    require(sum(comb(n,j) for j in range(k,n+1))*c["n_tests"]*10**places < 2**n,"tail bound")
    counts=r["information_counts"]
    info={name:row for name,row in counts.items() if name.startswith(("R0/","F2_","F3_"))
          and name.endswith("/snr_refit")}
    require(info and all(v["non_finite"]==0 and
            counts[name.replace("snr_refit","snr_oracle")]==v for name,v in info.items()),"P-3 missingness")
    full=max(x["computed"] for x in info.values())
    used=sum(v["computed"] for v in info.values())
    outside=full*len(info)-used
    p3=[t for t in c["tests"] if t["hypothesis"]=="P-3"]
    require(p3 and all(t["n_rows"]==used and t["n_missing_information"]==outside for t in p3),"P-3 rows")
    return cfg,dict(secondary_only=True,refusals_from_posthoc_audit=refusal,
                    p3_outside=outside,p3_nonfinite=sum(x["non_finite"] for x in info.values()),
                    p3_used=used,c2_adjusted_p_below_power=-places)


def verified():
    cfg,x=index()
    doc=results_io.read_results(OUT)
    p=doc["provenance"]
    require(not p["git_dirty"] and p["config"]==cfg and p["dataset_version"]==SCOPE and
            p["entry_point"]["sha256"]==sha256(Path(__file__).read_bytes()).hexdigest()
            and x==doc["results"],"index mismatch")
    return x


if __name__=="__main__":
    if sys.argv[1:]==["--index"]:
        require(not OUT.exists(),"closed")
        cfg,x=index()
        stamp=provenance.collect(seed=0,config=cfg,dataset_version=SCOPE,
                                 entry_point=__file__,packages=(),repo_root=ROOT)
        results_io.write_results(OUT,results=x,provenance=stamp)
    elif sys.argv[1:]:
        raise SystemExit("read-only verification by default")
    print(verified())
