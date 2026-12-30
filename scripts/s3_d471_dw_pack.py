"""Pack a registered, parentless dW-only job. No network execution or submission."""
from base64 import b64encode
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import time

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_d471_package as old
from fractions import Fraction
from scripts import s3_d471_plan_evidence as evidence
from lenser.d471_dw import commitments, require

JOB = "kaggle/jobs/p6_s3_d471_dw"
TAG = "d471-dw-cost-v1"
SLUG = "srijeetbanerjee/lenser-d471-dw-cost-v1"
CONFIG = "configs/p6_s3_d471_dw_v1.yaml"
RUNNER = "scripts/s3_d471_dw.py"
PARENT = "a06d091f12a3fc5b091a90b61cb67ccbd728d157"
FROZEN = ("LICENSE", "src/lenser/__init__.py", "src/lenser/results_io.py", "src/lenser/provenance.py")
FILES = (*FROZEN, CONFIG, RUNNER, "src/lenser/d471_tree.cu", "src/lenser/d471_tree_cpu.cpp",
         "src/lenser/d471_dw.py")


def metadata(meta, cfg):
    require(meta == dict(id=SLUG, title=SLUG.split("/")[1], code_file="launch.py",
            kernel_type="script", language="python", is_private=True, enable_gpu=True,
            enable_tpu=False, enable_internet=True, docker_image=cfg["image"],
            docker_image_pinning_type="original", dataset_sources=[], competition_sources=[],
            kernel_sources=[], model_sources=[]) and meta["is_private"] is True, "job metadata")
    return meta



def budget(cfg):
    plan = yaml.safe_load(old.get(PARENT,"configs/p6_s3_d471_transparent_plan_v1.yaml"))
    spec = yaml.safe_load(old.get(PARENT,plan["inherit"]))
    require(not plan["authorized"] and not spec["limits"]["authorized"] and
            spec["holdout"]=="sealed" and not plan["science"], "scope")
    design = evidence.design(spec)
    n = design["learned_steps"] + design["steps"] * len(plan["auxiliary_trajectories"]) * plan["extra_reverse_passes_each"]
    gpu = spec["limits"]["kaggle_single_gpu_hours"] * 3600
    cpu = spec["limits"]["kaggle_cpu_wall_hours_including_fixtures"] * 3600
    for job in ("readiness","backward"):
        record, policy = evidence.read_job(job)
        gpu -= record["cards"] * policy["timeout_seconds"]
        cpu -= policy["timeout_seconds"]
    cards = cfg["allocated_t4_max"]
    gpu -= cards*cfg["timeout_seconds"]
    cpu -= cfg["timeout_seconds"]
    train = Fraction(gpu - plan["resource_planning"]["non_training_t4_hours"]*3600,cards)
    require(cfg["training_wall_s"] == train > 0 and cfg["reverse_passes"] == n
            and cfg["scratch_bytes"] == spec["limits"]["disk_gb"]*10**9
            and cpu > 0, "budget")
    return gpu, cpu


def verify(ref):
    cfg = yaml.safe_load(old.get(ref, CONFIG))
    prior = yaml.safe_load(old.get(PARENT,"configs/p6_s3_d471_backward_v1.yaml"))
    require(all(cfg[k] == prior[k] for k in ("timeout_seconds","queue_seconds","setup_seconds",
            "allocated_t4_max","active_t4","workers","python","torch","torch_git","cuda","cudnn",
            "image","atol","rtol")), "policy change")
    require(cfg["registration"] == TAG and cfg["parent"] == PARENT and cfg["science"] is False
            and cfg["training"] is False and cfg["holdout"] == "sealed" and cfg["submit_once"] is True
            and cfg["retries"] == 0 and cfg["calls"] == 32 and cfg["shape"] == [32,48,16,56,56]
            and (cfg["stop_child_s"],cfg["supervise_s"]) == (710,760), "scope")
    budget(cfg)
    old.git("merge-base","--is-ancestor",PARENT,ref)
    for f in FROZEN:
        require(old.get(ref, f) == old.get(PARENT,f), "blob drift "+f)
    require(set(cfg["pins"]) == set(cfg["artifacts"]) ==
            {"numpy","pyyaml","nvidia-cuda-nvrtc","nvidia-cuda-nvdisasm"} and all(
        a["url"].startswith("https://files.pythonhosted.org/") and a["url"].endswith("/"+a["filename"])
        and ("-"+cfg["pins"][k]) in a["filename"] and len(a["sha256"]) == 64
        for k, a in cfg["artifacts"].items()), "dependency scope")
    require(commitments(cfg) == cfg["sha256"], "commitment drift")
    return metadata(json.loads(old.get(ref, JOB+"/kernel-metadata.json")), cfg)

def project(ref, tmp):
    """Copy tracked blobs directly. Git history and author contact stay outside the capsule."""
    git = old.git
    repo = tmp/"code"
    repo.mkdir()
    git("init", "-q", "-b", "dw", repo=repo)
    for f in FILES:
        path = repo/f
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(old.get(ref, f))
        path.chmod(0o644)
    git("-c", "core.autocrlf=false", "add", "-f", "--", *FILES, repo=repo)
    tree = git("write-tree", repo=repo).decode().strip()
    ts = git("show", "-s", "--format=%ct", ref).decode().strip()
    env = dict(os.environ)
    for who in ("AUTHOR", "COMMITTER"):
        env.update({f"GIT_{who}_NAME": "bytes06runner", f"GIT_{who}_EMAIL": "bytes06runner@users.noreply.github.com",
                    f"GIT_{who}_DATE": f"{ts} +0000"})
    commit = git("commit-tree", tree, "-m", "Private dw projection "+ref,
                 repo=repo, env=env).decode().strip()
    git("update-ref", "refs/heads/dw", commit, repo=repo)
    require(set(git("ls-tree", "-r", "--name-only", "HEAD", repo=repo).decode().splitlines()) == set(FILES)
            and git("rev-list", "--count", "HEAD", repo=repo).strip() == b"1", "projection history")
    for f in FILES:
        require(git("show", "HEAD:"+f, repo=repo) == old.get(ref, f), "projection blob "+f)
    bundle = tmp/"source.bundle"
    git("-c", "pack.threads=1", "bundle", "create", str(bundle), "--all", repo=repo)
    return commit, bundle.read_bytes()


def build(out):
    git = old.git
    ref = git("rev-parse", "--verify", "refs/tags/"+TAG+"^{commit}").decode().strip()
    require(ref == git("rev-parse", "HEAD").decode().strip() and not git("status", "--porcelain", "-uno")
            and not git("ls-files", "--others", "--exclude-standard", "--", "src", "scripts",
                        "kaggle", "configs", "notebooks"), "unclean registration")
    require(git("ls-remote", "origin", "refs/tags/"+TAG).split()[:1] == [ref.encode()], "remote tag")
    require(not (ROOT/"results/p6/s3_d471_dw_v1.json").exists(), "already closed")
    meta = verify(ref)
    with TemporaryDirectory() as tmp:
        source, bundle = project(ref, Path(tmp))
    payload = sha256(bundle).hexdigest()
    issued = time.time()
    capsule = (ref, source, payload, b64encode(bundle).decode(), issued)
    code = f"CAPSULE = {capsule!r}\n".encode()+old.get(ref, JOB+"/launch.py")
    compile(code, "launch.py", "exec")
    out.mkdir()
    (out/"kernel-metadata.json").write_bytes(old.get(ref, JOB+"/kernel-metadata.json"))
    (out/"launch.py").write_bytes(code)
    return dict(issued=issued, registration=ref, projection=source, bundle=payload,
                          launcher=sha256(code).hexdigest(), metadata=meta,
                          files={f: sha256(old.get(ref, f)).hexdigest() for f in FILES})


if __name__ == "__main__":
    raise SystemExit("Use the registered supervisor only")
