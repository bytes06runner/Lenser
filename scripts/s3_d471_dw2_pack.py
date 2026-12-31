"""Build the separately authorised capsule. No submission or device execution here."""
from base64 import b64encode
from fractions import Fraction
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
from scripts import s3_d471_dw_pack as first, s3_d471_dw_report as closed
from lenser import results_io
from lenser.d471_dw import require

old = first.old
PARENT = "d8449c33377a3e7f588ec719aac186b3e6fceaa7"
TAG = "d471-dw-cost-v2"
SLUG = "srijeetbanerjee/lenser-d471-dw-cost-v2"
JOB = "kaggle/jobs/p6_s3_d471_dw2"
CONFIG = "configs/p6_s3_d471_dw_v2.yaml"
FILES = tuple(CONFIG if f == first.CONFIG else f for f in first.FILES)


def budget(cfg):
    """Debit both full reservations even when the service never started a device."""
    prior = closed.CFG
    gpu, cpu = first.budget(prior)
    plan = yaml.safe_load(old.get(PARENT, "configs/p6_s3_d471_transparent_plan_v1.yaml"))
    cards = prior["allocated_t4_max"]
    gpu -= cards * prior["timeout_seconds"]
    cpu -= prior["timeout_seconds"]
    wall = Fraction(gpu - plan["resource_planning"]["non_training_t4_hours"] * 3600, cards)
    expected = dict(prior, parent=PARENT, registration=TAG, protocol="docs/research/P6_D471_dw2.md",
                    training_wall_s=int(wall))
    require(0 < wall == int(wall) and cpu > 0 and
            json.dumps(cfg, sort_keys=True) == json.dumps(expected, sort_keys=True), "policy or budget")
    return gpu, cpu


def metadata(meta, cfg):
    require(meta["id"] == SLUG and meta["title"] == SLUG.split("/")[1], "private job identity")
    first.metadata(dict(meta, id=first.SLUG, title=first.SLUG.split("/")[1]), cfg)
    return meta


def blob(ref, name):
    """Keep the archived runner immutable. Change the policy path and confirm context at load."""
    require(name in FILES, "outside projection")
    data = old.get(ref, name)
    if name != CONFIG:
        require(data == old.get(closed.PIN, name), "base changed " + name)
    if name == first.RUNNER:
        for anchor, replacement in (
            (first.CONFIG, CONFIG),
            ("        kernel = load_driver(binary,result)",
             '        context_buffer = torch.empty(1, dtype=torch.uint8, device="cuda:0")\n'
             '        require(context_buffer.is_cuda, "context allocation")\n'
             '        kernel = load_driver(binary,result)'),
            ('    call(driver,"cuModuleLoadData",C.byref(module),C.c_char_p(binary))',
             '    context = PTR()\n'
             '    call(driver,"cuCtxGetCurrent",C.byref(context))\n'
             '    require(context.value, "no current CUDA context")\n'
             '    data["context_checked"] = True\n'
             '    call(driver,"cuModuleLoadData",C.byref(module),C.c_char_p(binary))'),
        ):
            require(data.count(anchor.encode()) == 1, "runner anchor")
            data = data.replace(anchor.encode(), replacement.encode())
        compile(data, name, "exec")
    return data


def verify(ref):
    old.git("merge-base", "--is-ancestor", PARENT, ref)
    prior_path = str(closed.OUT.relative_to(ROOT))
    require(old.get(ref, prior_path) == old.get(PARENT, prior_path) == closed.OUT.read_bytes(),
            "prior receipt changed")
    closed.check(results_io.read_results(closed.OUT)["results"])
    first.verify(closed.PIN)
    cfg = yaml.safe_load(old.get(ref, CONFIG))
    budget(cfg)
    require(old.get(ref, JOB+"/launch.py") ==
            old.get(closed.PIN, first.JOB+"/launch.py").replace(first.CONFIG.encode(), CONFIG.encode())
            .replace(first.TAG.encode(), TAG.encode()), "launcher change")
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
        path.write_bytes(blob(ref, f))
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
        require(git("show", "HEAD:"+f, repo=repo) == blob(ref, f), "projection blob "+f)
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
    require(not (ROOT/"results/p6/s3_d471_dw_v2.json").exists(), "already closed")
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
                          files={f: sha256(blob(ref, f)).hexdigest() for f in FILES})


if __name__ == "__main__":
    raise SystemExit("Use the registered supervisor only")
