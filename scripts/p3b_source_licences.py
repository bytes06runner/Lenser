#!/usr/bin/env python3
"""Record the licence, DOI, title and file sizes of candidate real-galaxy source datasets (U6, rule 11).

Reads the Zenodo REST API (https://zenodo.org/api/records/<id>) for each record in the config and writes the
metadata it returns into a results file with provenance. Nothing is downloaded except the JSON metadata.

Usage: python scripts/p3b_source_licences.py configs/p3b_source_licences_v1.yaml results/p3b/source_licences_v1.json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

import yaml

from lenser import provenance
from lenser.results_io import write_results


def fetch_record(record_id: str) -> dict:
    req = urllib.request.Request(f"https://zenodo.org/api/records/{record_id}",
                                 headers={"User-Agent": "lenser-p3b-source-licences"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def summarise(rec: dict) -> dict:
    m = rec.get("metadata", {})
    lic = m.get("license")
    return {"title": m.get("title"), "doi": rec.get("doi"), "license": lic.get("id") if isinstance(lic, dict) else lic,
            "publication_date": m.get("publication_date"),
            "creators": [c.get("name") for c in m.get("creators", [])],
            "files": [{"key": f.get("key"), "size": f.get("size"), "checksum": f.get("checksum")} for f in rec.get("files", [])]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("out")
    ap.add_argument("--allow-dirty", action="store_true")
    args = ap.parse_args(argv)
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; results files are never overwritten")
    cfg = yaml.safe_load(Path(args.config).read_text())
    records = {}
    for name, spec in cfg["records"].items():
        records[name] = {"zenodo_record": str(spec["zenodo_record"]), "role": spec["role"],
                         **summarise(fetch_record(str(spec["zenodo_record"])))}
        time.sleep(1.0)
    results = {"checked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "records": records}
    prov = provenance.collect(seed=0, config=cfg, dataset_version="zenodo-metadata", entry_point=__file__)
    write_results(args.out, results=results, provenance=prov, allow_dirty=args.allow_dirty)
    for n, r in records.items():
        print(f"{n}: {r['license']} doi:{r['doi']} files:{[f['key'] for f in r['files']]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
