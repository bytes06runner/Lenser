#!/usr/bin/env python3
"""U11: download the listed files of one Zenodo record, verify each against the MD5 the record publishes, and record
size, MD5, SHA-256, licence and record version in a results file (rule 7; D-098).

Usage: python scripts/u11_fetch_zenodo.py configs/u11_fetch_euclid_q1_v1.yaml results/u11/fetch_euclid_q1_v1.json

Resumable: a partly downloaded file is continued with an HTTP Range request; a finished file is re-verified, not
fetched again. Nothing is unpacked here (archives are untrusted data; they are inventoried by a separate script).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

import yaml

from lenser import provenance
from lenser.results_io import write_results

API = "https://zenodo.org/api/records/{rid}"
USER_AGENT = "lenser-u11-fetch (research reproducibility script)"


def _get(url: str, headers: dict | None = None):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    return urllib.request.urlopen(req, timeout=120)


def file_hashes(path: Path) -> tuple[str, str]:
    md5, sha = hashlib.md5(), hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            md5.update(block)
            sha.update(block)
    return md5.hexdigest(), sha.hexdigest()


def download(url: str, dest: Path, size: int, log=print) -> None:
    part = dest.with_suffix(dest.suffix + ".part")
    have = part.stat().st_size if part.exists() else 0
    if have > size:
        part.unlink()
        have = 0
    if have < size:
        with _get(url, {"Range": f"bytes={have}-"} if have else None) as r, part.open("ab" if have else "wb") as f:
            if have and r.status != 206:
                raise SystemExit(f"{url}: server ignored the resume request (status {r.status})")
            t0, done = time.time(), have
            for block in iter(lambda: r.read(1 << 20), b""):
                f.write(block)
                done += len(block)
                if done // (200 << 20) != (done - len(block)) // (200 << 20):
                    log(f"  {dest.name}: {done / 1e9:.2f} of {size / 1e9:.2f} GB ({(done - have) / (time.time() - t0 + 1e-9) / 1e6:.1f} MB/s)")
    if part.stat().st_size != size:
        raise SystemExit(f"{dest.name}: got {part.stat().st_size} bytes, record says {size}")
    part.rename(dest)


def run(cfg: dict, repo: Path, log=print) -> dict:
    rec = json.loads(_get(API.format(rid=cfg["record_id"])).read())
    meta = rec["metadata"]
    if meta.get("version") != cfg["expected_version"]:
        raise SystemExit(f"record version is {meta.get('version')!r}, config expects {cfg['expected_version']!r}")
    listed = {f["key"]: f for f in rec["files"]}
    dest = repo / cfg["dest"]
    dest.mkdir(parents=True, exist_ok=True)
    out = {}
    for name in cfg["files"]:
        if name not in listed:
            raise SystemExit(f"{name} is not in record {cfg['record_id']}")
        f = listed[name]
        algo, want = f["checksum"].split(":", 1)
        if algo != "md5":
            raise SystemExit(f"{name}: unexpected checksum type {algo}")
        path = dest / name
        if not path.exists():
            log(f"{name}: downloading {f['size'] / 1e6:.1f} MB")
            download(f["links"]["self"], path, int(f["size"]), log)
        md5, sha = file_hashes(path)
        if md5 != want:
            path.rename(path.with_suffix(path.suffix + ".bad"))
            raise SystemExit(f"{name}: MD5 {md5} differs from the record's {want} (file moved aside)")
        out[name] = {"size": int(f["size"]), "md5": md5, "sha256": sha, "path": str(path.relative_to(repo))}
        log(f"{name}: verified")
    return {"record_id": cfg["record_id"], "doi": rec.get("doi"), "version": meta.get("version"),
            "title": meta.get("title"), "license": (meta.get("license") or {}).get("id"),
            "access_right": meta.get("access_right"), "files": out}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(__file__).resolve().parents[1]
    cfg = yaml.safe_load(Path(args.config).read_text())
    prov = provenance.collect(seed=0, config=cfg, dataset_version=f"zenodo:{cfg['record_id']}", entry_point=__file__)
    res = run(cfg, repo)
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"wrote {args.out}: {len(res['files'])} files verified, licence {res['license']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
