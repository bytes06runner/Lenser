#!/usr/bin/env python3
"""U11: HST cutouts of the SLACS targets from MAST HAPcut, with the target list read from VizieR (D-099).

Usage: python scripts/u11_fetch_hst.py configs/u11_fetch_hst_slacs_v1.yaml results/u11/fetch_hst_slacs_v1.json

For every target with a kept lens status the script asks HAPcut for a size x size pixel cutout centred on the SDSS
position and stores the returned zip unchanged. It records the catalogue rows, the zip's size and SHA-256, the FITS
members (name, size, SHA-256) and which have an ACS/WFC F814W image. Archives are untrusted data: members are hashed
from the zip, never extracted here. Resumable: an existing zip is re-hashed, not fetched again.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import yaml

from lenser import provenance
from lenser.results_io import write_results

USER_AGENT = "lenser-u11-fetch (research reproducibility script)"


def _get(url: str, timeout: int = 300) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def parse_tsv(text: str) -> list[dict]:
    """VizieR asu-tsv: '#' comment lines, then a header row, a units row and a dashes row, then the data rows."""
    lines = [l for l in text.splitlines() if l.strip() and not l.startswith("#")]
    if len(lines) < 3 or not set(lines[2].replace("\t", "")) <= {"-"}:
        raise ValueError("not a VizieR tab-separated table (header, units, dashes expected)")
    head = [h.strip() for h in lines[0].split("\t")]
    return [dict(zip(head, (c.strip() for c in l.split("\t")))) for l in lines[3:]]


def vizier(base: str, source: str, columns: list[str], tries: int = 6, pause: float = 3.0) -> list[dict]:
    """The mirror sometimes answers with an empty VOTable instead of the table: retry, then give up loudly."""
    q = urllib.parse.urlencode([("-source", source), ("-out.max", "9999")] + [("-out", c) for c in columns])
    for k in range(tries):
        try:
            return parse_tsv(_get(f"{base}?{q}").decode())
        except ValueError:
            if k == tries - 1:
                raise
            time.sleep(pause)


def targets(cfg: dict) -> list[dict]:
    c = cfg["catalogue"]
    rows = vizier(c["url"], c["targets"], ["Name", "_RA", "_DE", "Lens", "Mph", "zFG", "zBG"])
    theta = {r["Name"]: r["bSIE"] for r in vizier(c["url"], c["models"], ["Name", "bSIE"])}
    keep = [dict(r, bSIE=theta.get(r["Name"]) or None) for r in rows if r["Lens"] in c["keep_status"]]
    names = [r["Name"] for r in keep]
    if len(set(names)) != len(names):
        raise SystemExit("duplicate target names in the catalogue")
    return keep


def members(path: Path) -> list[dict]:
    out = []
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            data = z.read(info)
            out.append({"name": info.filename, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    return out


def run(cfg: dict, repo: Path, log=print) -> dict:
    rows = targets(cfg)
    dest = repo / cfg["dest"]
    dest.mkdir(parents=True, exist_ok=True)
    cut, out = cfg["cutout"], {}
    for i, r in enumerate(rows):
        path = dest / f"{r['Name']}.zip"
        if not path.exists():
            q = urllib.parse.urlencode({"ra": r["_RA"], "dec": r["_DE"], "x": cut["size_px"], "y": cut["size_px"],
                                        "units": "px"})
            data = _get(f"{cut['url']}?{q}")
            tmp = path.with_suffix(".zip.part")
            tmp.write_bytes(data)
            tmp.rename(path)
            time.sleep(float(cut["pause_s"]))
        try:
            mem = members(path)
        except zipfile.BadZipFile:
            mem = None
        f814 = [m["name"] for m in (mem or []) if m["name"].endswith("_acs_wfc_f814w.fits")]
        out[r["Name"]] = {**r, "zip_size": path.stat().st_size,
                          "zip_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                          "members": mem, "has_acs_f814w": bool(f814), "f814w_member": f814[0] if f814 else None}
        if (i + 1) % 10 == 0:
            log(f"{i + 1} of {len(rows)} targets")
    n = {s: sum(1 for v in out.values() if v["Lens"] == s) for s in cfg["catalogue"]["keep_status"]}
    n_f814 = {s: sum(1 for v in out.values() if v["Lens"] == s and v["has_acs_f814w"]) for s in n}
    return {"n_targets": n, "n_with_acs_f814w": n_f814, "targets": out}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    repo = Path(__file__).resolve().parents[1]
    cfg = yaml.safe_load(Path(args.config).read_text())
    prov = provenance.collect(seed=0, config=cfg, dataset_version="MAST HAPcut + VizieR J/ApJ/682/964",
                              entry_point=__file__)
    res = run(cfg, repo)
    write_results(args.out, results=res, provenance=prov, allow_dirty=args.allow_dirty)
    print(f"wrote {args.out}: targets {res['n_targets']}, with ACS F814W {res['n_with_acs_f814w']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
