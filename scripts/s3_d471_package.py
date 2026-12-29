"""Build a private, tracked-code-only D-471 deployment. Never submit or draw here."""
from __future__ import annotations

import argparse
from base64 import b64encode
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import yaml

ROOT = Path(__file__).resolve().parents[1]
JOB = "kaggle/jobs/p6_s3_d471_fixture"
POLICY = "configs/p6_s3_d471_fixture_v1.yaml"
SPEC = "configs/p6_s3_d471_proposal_v1.yaml"
TAG = "d471-fixture-v1"
KERNELS = ("inference_gate", "halo_scan", "joint_light", "positive_refit", "source_grid",
           "local_sensitivity", "arc_prediction", "arc_null", "arc_scale", "refinement")
MODULES = KERNELS + ("__init__", "hashing", "provenance", "results_io",
                     "d471_guard", "d471_render", "d471_spatial")
FILES = ("LICENSE", POLICY, SPEC, "scripts/s3_d471_fixture.py") + tuple(
    f"src/lenser/{name}.py" for name in MODULES)


def git(*args, repo=ROOT, env=None, data=None):
    return subprocess.run(["git", *args], cwd=repo, env=env, input=data, check=True,
                          stdout=subprocess.PIPE).stdout


def get(ref, path):
    return git("show", f"{ref}:{path}")


def paths_at(ref):
    return {path: sha256(get(ref, path)).hexdigest() for path in FILES}


def metadata(raw):
    m = json.loads(raw)
    if (m["id"] != "srijeetbanerjee/lenser-d471-fixture-v1" or m["code_file"] != "launch.py"
            or m["is_private"] is not True or m["enable_gpu"] is not True
            or m["kernel_type"] != "script" or any(v for k, v in m.items() if k.endswith("_sources"))):
        raise ValueError("private, GPU, zero-input script required")
    return m


def project(ref, tmp, *, extra=()):
    """Rebuild an isolated Git root from exact source blobs, without any parent data."""
    repo = tmp / "project"
    repo.mkdir()
    git("init", "-q", "-b", "fixture", repo=repo)
    files = FILES + extra
    for path in files:
        p = repo/path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(get(ref, path))
        p.chmod(0o644)
    git("-c", "core.autocrlf=false", "add", "-f", "--", *files, repo=repo)
    tree = git("write-tree", repo=repo).decode().strip()
    # Use the registration's author and timestamp, no local hooks or arbitrary clock.
    name, email, seconds = git("show", "-s", "--format=%an%n%ae%n%ct", ref).decode().splitlines()
    env = dict(os.environ)
    for kind in ("AUTHOR", "COMMITTER"):
        env.update({f"GIT_{kind}_NAME": name, f"GIT_{kind}_EMAIL": email,
                    f"GIT_{kind}_DATE": f"{seconds} +0000"})
    source = git("commit-tree", tree, "-m", f"D-471 fixture projection of {ref}",
                 repo=repo, env=env).decode().strip()
    git("update-ref", "refs/heads/fixture", source, repo=repo)
    if any(get(ref, f) != git("show", f"HEAD:{f}", repo=repo) for f in files):
        raise ValueError("projection changed a blob")
    bundle = tmp/"source.bundle"
    git("bundle", "create", str(bundle), "refs/heads/fixture", repo=repo)
    return source, bundle.read_bytes()


def verify(ref):
    policy = yaml.safe_load(get(ref, POLICY))
    proposal = yaml.safe_load(get(ref, SPEC))
    if policy["registration"] != TAG or sha256(get(ref, SPEC)).hexdigest() != policy["proposal_sha256"]:
        raise ValueError("proposal or registration mismatch")
    git("merge-base", "--is-ancestor", policy["parent"], ref)
    for name in KERNELS:
        path = f"src/lenser/{name}.py"
        if get(ref, path) != get(proposal["baseline"]["commit"], path):
            raise ValueError(f"historical kernel changed: {name}")
    return metadata(get(ref, f"{JOB}/kernel-metadata.json"))


def check_lineage(policy, ledger):
    if any(ledger[k] != policy["lineage"][k] for k in ("base", "inventory", "addresses")):
        raise ValueError("unverified fixture ancestry")


def build(out):
    ref = git("rev-parse", "--verify", f"refs/tags/{TAG}^{{commit}}").decode().strip()
    if ref != git("rev-parse", "HEAD").decode().strip() or git("status", "--porcelain", "-uno"):
        raise ValueError("pack only at clean registration")
    if git("ls-remote", "origin", f"refs/tags/{TAG}").split()[:1] != [ref.encode()]:
        raise ValueError("registration must be pushed")
    meta = verify(ref)
    sys.path.insert(0, str(ROOT))
    from scripts import s3_d471_lineage
    check_lineage(yaml.safe_load(get(ref, POLICY)), s3_d471_lineage.audit())
    with TemporaryDirectory() as tmp:
        source, bundle = project(ref, Path(tmp))
    capsule = (ref, source, sha256(bundle).hexdigest(), b64encode(bundle).decode())
    launch = f"CAPSULE = {capsule!r}\n".encode() + get(ref, f"{JOB}/launch.py")
    compile(launch, "launch.py", "exec")
    out.mkdir()
    (out/"kernel-metadata.json").write_bytes(get(ref, f"{JOB}/kernel-metadata.json"))
    (out/meta["code_file"]).write_bytes(launch)
    print(json.dumps(dict(registration=ref, source=source, bundle_sha256=capsule[2],
                          launcher_sha256=sha256(launch).hexdigest(), files=paths_at(ref)), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("new_directory", type=Path)
    build(parser.parse_args().new_directory)
