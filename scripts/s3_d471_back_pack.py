"""Pack a registered, parentless backward job. No network execution or submission."""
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
import base64
import numpy as np
from lenser.d471_backward import algebra, require, checks

JOB = "kaggle/jobs/p6_s3_d471_backward"
TAG = "d471-backward-v1"
SLUG = "srijeetbanerjee/lenser-d471-backward-v1"
CONFIG = "configs/p6_s3_d471_backward_v1.yaml"
RUNNER = "scripts/s3_d471_backward.py"
PARENT = "78b01a16c818fbf7f13e346808ae1004d008febe"
FROZEN = ("LICENSE", old.SPEC) + tuple(f"src/lenser/{name}.py" for name in
          (*old.KERNELS, "__init__", "hashing", "provenance", "results_io", "d471_guard",
           "d471_spatial", "d471_safety", "d471_readiness"))
FILES = (*FROZEN, CONFIG, RUNNER, "src/lenser/d471_adjoint.py", "src/lenser/d471_backward.py")


def metadata(meta, cfg):
    require(meta == dict(id=SLUG, title=SLUG.split("/")[1], code_file="launch.py",
            kernel_type="script", language="python", is_private=True, enable_gpu=True,
            enable_tpu=False, enable_internet=True, docker_image=cfg["image"],
            docker_image_pinning_type="original", dataset_sources=[], competition_sources=[],
            kernel_sources=[], model_sources=[]) and meta["is_private"] is True, "job metadata")
    return meta


def verify(ref):
    cfg = yaml.safe_load(old.get(ref, CONFIG))
    proposal = old.get(ref, old.SPEC)
    spec = yaml.safe_load(proposal)
    old.git("merge-base", "--is-ancestor", PARENT, ref)
    require(cfg["parent"] == PARENT and cfg["registration"] == TAG and not cfg["science"]
            and not spec["limits"]["authorized"] and spec["holdout"] == "sealed"
            and cfg["proposal_sha256"] == sha256(proposal).hexdigest(), "registration")
    require((cfg["timeout_seconds"], cfg["queue_seconds"], cfg["workers"],
             cfg["active_t4"], cfg["allocated_t4_max"]) == (900, 300, 1, 1, 2), "limits")
    require(cfg["timeout_seconds"] <= 60*spec["limits"]["fixture_cpu_minutes"], "wall budget")
    for f in FROZEN:
        hist = spec["baseline"]["commit"] if Path(f).stem in old.KERNELS else PARENT
        require(old.get(ref, f) == old.get(hist, f), "blob drift "+f)
    require(set(cfg["pins"]) == set(cfg["artifacts"]) and all(
        a["url"].startswith("https://files.pythonhosted.org/") and a["url"].endswith("/"+a["filename"])
        and ("-"+cfg["pins"][k]) in a["filename"] and len(a["sha256"]) == 64
        for k, a in cfg["artifacts"].items()), "dependency scope")
    meta = metadata(json.loads(old.get(ref, JOB+"/kernel-metadata.json")), cfg)
    sites = base64.b64decode(old.get(PARENT, "tests/fixtures/d471_ready_sites.b64").strip(), validate=True)
    old_cfg = yaml.safe_load(old.get(PARENT, "configs/p6_s3_d471_readiness_v1.yaml"))
    require(all(cfg[k] == old_cfg[k] for k in ("image","pins","artifacts","rtol","atol","torch",
                                                "python","setup_seconds")), "inherited limits")
    old_hashes = set(old_cfg["input_sha256"].values())
    for role in ("mac","kaggle"):
        opts = cfg["controls"][role]
        coords = np.frombuffer(sites,dtype="<f8").reshape(-1,2).copy()
        hashes = algebra(spec, coords, opts["seed"], opts["pairs"])[-1]
        require(hashes == opts["sha256"] and hashes["sites"] == old_cfg["input_sha256"]["grid"]
                and set(hashes.values()) & old_hashes == {hashes["sites"]}, "fresh algebra hashes")
    return meta, sites


def project(ref, tmp):
    """Copy tracked blobs directly. Git history and author contact stay outside the capsule."""
    git = old.git
    repo = tmp/"code"
    repo.mkdir()
    git("init", "-q", "-b", "backward", repo=repo)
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
    commit = git("commit-tree", tree, "-m", "Private backward projection "+ref,
                 repo=repo, env=env).decode().strip()
    git("update-ref", "refs/heads/backward", commit, repo=repo)
    require(set(git("ls-tree", "-r", "--name-only", "HEAD", repo=repo).decode().splitlines()) == set(FILES)
            and git("rev-list", "--count", "HEAD", repo=repo).strip() == b"1", "projection history")
    for f in FILES:
        require(git("show", "HEAD:"+f, repo=repo) == old.get(ref, f), "projection blob "+f)
    bundle = tmp/"source.bundle"
    git("-c", "pack.threads=1", "bundle", "create", str(bundle), "--all", repo=repo)
    return commit, bundle.read_bytes()


def mac_clearance(local, ref, cfg):
    p, r = local["provenance"], local["results"]
    names = {"changed_common_adam", "changed_choices", "changed_switches", "conditional_excess",
             "copy_failures", "reference_failures", "objective_pair"}
    require(p["git_dirty"] is False and p["git_commit"] == ref
            and p["config"] == dict(projection=ref, registration=ref, policy=cfg)
            and p["seed"] == cfg["controls"]["mac"]["seed"]
            and p["entry_point"]["sha256"] == sha256(old.get(ref, RUNNER)).hexdigest()
            and p["packages"] == cfg["mac_runtime"]["packages"]
            and p["python_version"] == cfg["mac_runtime"]["python"]
            and r["inputs"] == cfg["controls"]["mac"]["sha256"]
            and r["measured"] is True and "failure" not in r and r["role"] == "mac"
            and r["stage"] == "complete" and r["plan"] and r["layers"] and r["adam"]
            and set(r["checks"]) == names and r["checks"] == checks(r) and not any(r["checks"].values()),
            "local control missing or inconclusive")


def build(out):
    git = old.git
    ref = git("rev-parse", "--verify", "refs/tags/"+TAG+"^{commit}").decode().strip()
    require(ref == git("rev-parse", "HEAD").decode().strip() and not git("status", "--porcelain", "-uno")
            and not git("ls-files", "--others", "--exclude-standard", "--", "src", "scripts",
                        "kaggle", "configs", "notebooks"), "unclean registration")
    require(git("ls-remote", "origin", "refs/tags/"+TAG).split()[:1] == [ref.encode()], "remote tag")
    meta, grid_bytes = verify(ref)
    from lenser.results_io import read_results
    local = read_results(ROOT/"results/p6/s3_d471_backward_mac_v1.json")
    mac_clearance(local, ref, yaml.safe_load(old.get(ref,CONFIG)))
    with TemporaryDirectory() as tmp:
        source, bundle = project(ref, Path(tmp))
    payload = sha256(bundle).hexdigest()
    issued = time.time()
    capsule = (ref, source, payload, b64encode(bundle).decode(), b64encode(grid_bytes).decode(), issued)
    code = f"CAPSULE = {capsule!r}\n".encode()+old.get(ref, JOB+"/launch.py")
    compile(code, "launch.py", "exec")
    out.mkdir()
    (out/"kernel-metadata.json").write_bytes(old.get(ref, JOB+"/kernel-metadata.json"))
    (out/"launch.py").write_bytes(code)
    print(json.dumps(dict(issued=issued, registration=ref, projection=source, bundle=payload,
                          launcher=sha256(code).hexdigest(), metadata=meta,
                          files={f: sha256(old.get(ref, f)).hexdigest() for f in FILES})))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
