"""Pack a registered, parentless readiness job. No network execution or submission."""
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
from lenser.d471_guard import grid
from lenser.d471_readiness import inputs, projection_digest, projection_inputs, require

JOB = "kaggle/jobs/p6_s3_d471_readiness"
TAG = "d471-readiness-v1"
SLUG = "srijeetbanerjee/lenser-d471-readiness-v1"
CONFIG = "configs/p6_s3_d471_readiness_v1.yaml"
RUNNER = "scripts/s3_d471_readiness.py"
PARENT = "4f681611f19821db49c0f8a5279489b26c1d7ed4"
FROZEN = ("LICENSE", old.SPEC) + tuple(f"src/lenser/{name}.py" for name in
          (*old.KERNELS, "__init__", "hashing", "provenance", "results_io", "d471_guard",
           "d471_spatial", "d471_safety"))
FILES = (*FROZEN, CONFIG, RUNNER, "src/lenser/d471_readiness.py")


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
    sites = grid(spec).astype("<f8").tobytes()
    hashes = {k: sha256(x.tobytes()).hexdigest() for k, x in inputs(spec).items()}
    hashes.update(grid=sha256(sites).hexdigest(), projection=projection_digest(projection_inputs(spec)))
    require(hashes == cfg["input_sha256"], "input hashes")
    return meta, sites


def project(ref, tmp):
    """Copy tracked blobs directly. Git history and author contact stay outside the capsule."""
    git = old.git
    repo = tmp/"code"
    repo.mkdir()
    git("init", "-q", "-b", "readiness", repo=repo)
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
    commit = git("commit-tree", tree, "-m", "Private readiness projection "+ref,
                 repo=repo, env=env).decode().strip()
    git("update-ref", "refs/heads/readiness", commit, repo=repo)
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
    meta, grid_bytes = verify(ref)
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
