"""Offline D-463 report from the pinned metadata and field-level dependency graph."""
from collections import defaultdict
import math
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_muse_fields as M

PRODUCER = "f510bc249250b742ab6f8538bffb334c8cde26b1"


def close(x, y):
    if not math.isclose(x, y, rel_tol=0, abs_tol=1e-12):
        raise ValueError("changed angular measurement")


def replay():
    cfg, data = M.P.verified(M.OUT, M.ARCHIVE)
    base, prior = M.P.verified(M.F.OUT, M.P.PIN)
    _, extra = M.P.verified(M.extra.S.OUT, M.extra.PIN)
    info = yaml.safe_load(M.INPUT.read_text())
    if (M.F.read_results(M.OUT)["provenance"]["git_commit"] != PRODUCER
            or cfg["literature"] != info or cfg["literature_sha256"] != M.F.digest(M.INPUT)
            or cfg["cluster_config_sha256"] != M.F.digest(M.MACS)
            or cfg["parent"] != M.P.PIN or cfg["parent_sha256"] != M.F.digest(M.F.OUT)
            or cfg["extra_pin"] != M.extra.PIN or cfg["extra_sha256"] != M.F.digest(M.extra.S.OUT)
            or not (cfg["previous"] == prior["metadata_sha256"] == extra["metadata_sha256"])
            or prior["design"] != M.F.design(base)):
        raise ValueError("changed inputs")
    fields, hits = data["fields"], data["hits"]
    centres = M.roster(info)
    older = [row["center_deg"] for row in extra["field_checks"].values()]
    older.extend([base["center_deg"], yaml.safe_load(M.MACS.read_text())["center_deg"]])
    radius = (info["side_arcmin"]/math.sqrt(2) + base["guard_arcmin"])/60
    records = M.receipts()
    requested = set()
    for idx, (name, xy) in enumerate(centres.items()):
        field = fields[name]
        close(field["radius"], radius)
        for a, b in zip(field["center"], xy, strict=True):
            close(a, b)
        close(field["other_margin"], M.F.minimum_separation(xy, older)
              - prior["candidate_radius_deg"] - radius)
        margins = [field["other_margin"]]
        for key, old in prior["fields"].items():
            limit = field["vetoes"][key]
            if limit["positions"] != old["positions"] or limit["veto_deg"] != old["veto_deg"]:
                raise ValueError("changed veto")
            if key == "COSMOS field":
                close(limit["min_deg"], M.F.minimum_separation(xy, [base["cosmos_center_deg"]]))
            close(limit["clearance_deg"], limit["min_deg"]-limit["veto_deg"]-radius)
            margins.append(limit["clearance_deg"])
        if field["clear"] != (min(margins) > 0):
            raise ValueError("incorrect field decision")
        if field["clear"]:
            for count in (False, True):
                path = Path(f"{idx:02d}_{'count' if count else 'rows'}.csv")
                M.verify_request(records, path, name, M.query(xy, info["cone_arcsec"], count))
                requested.add(path.name)
    if set(records) != requested:
        raise ValueError("unexpected request")
    pairs = M.pairwise({name: fields[name] for name in centres})
    if pairs.keys() != data["pairwise"].keys():
        raise ValueError("missing pair")
    for key, value in pairs.items():
        old = data["pairwise"][key]
        close(old, value)
        if (value > 0) != (old > 0):
            raise ValueError("changed mutual clearance")
    if M.bound(info, fields, hits, prior["design"]["geometry"]) != data["summary"]:
        raise ValueError("capacity mismatch")
    return cfg, data


def report():
    cfg, data = replay()
    lit, s, hits = cfg["literature"], data["summary"], data["hits"]
    records = cfg["receipts"]
    n = s["geometry"]
    print("# D-463 · Capacity of the MUSEQuBES parent survey\n")
    print("[Decision and design](../research/P6_D463.md) · [Audit](../audits/P6_D463_review.md) · "
          "[Directions](../../data/manifests/d463_fields_v1.yaml) · "
          "[Exposure IDs and receipts](../../results/p6/s3_muse_fields_v1.json) · "
          "[Geometry rule](P6_D459_geometry.md)\n")
    print(f"[Parent]({lit['parent_source']}) reports {lit['parent_galaxies']} foreground galaxies "
          f"in [{len(data['fields'])} fields]({lit['fields_source']}). "
          "This is the loose host ceiling. Exact eligible host count unknown. No host admitted. "
          "No additional credit for subsets, repeated sightlines or other surveys.\n")
    if s["minimum_gap"]:
        print(f"**BLOCKED.** Even granting every field outside the veto an eligible representative, "
              f"the shortfall is at least {s['minimum_gap']} independent groups.\n")
    print("Counting rule | Upper bound on independent representatives | Required | Shortfall at least")
    print("--- | ---: | ---: | ---:")
    for label, cap in (("All discovery fields, even before exclusions", len(data["fields"])),
                       ("Intact discovery cubes after prior vetoes", s["robust_cap"]),
                       ("Also keep entire intersecting Hubble stacks together", s["stack_cap"]),
                       ("Sensitivity only, ignore cubes and spend one exclusive ACS exposure per group",
                        s["distinct_exposures"])):
        print(f"{label} | {cap} | {n} | {max(0, n-cap)}")
    print("\nThese limits are alternatives. The last row applies only to the retrieved inventory. "
          "Each grants all unresolved identity, coverage, quality and rights checks in the survey’s favour. "
          "Any failures can only lower the corresponding capacity.\n")
    print(f"## Pointings and ACS/WFC F814W intersections\n\n"
          f"Guarded radius {next(iter(data['fields'].values()))['radius']:.6f}°. "
          f"Search cone {lit['cone_arcsec']}″. All margins in degrees. "
          "Other is the nearest extra centre screen. A nonpositive prior margin vetoes the pointing. "
          "An exposure intersection alone cannot certify a usable stamp.\n")
    print("Field | COSMOS | SLACS | Euclid | Other | Exposures | HST programs")
    print("--- | ---: | ---: | ---: | ---: | ---: | ---")
    for name in M.roster(lit):
        field = data["fields"][name]
        margins = [field["vetoes"][k]["clearance_deg"]
                   for k in ("COSMOS field", "SLACS targets", "Euclid Q1 catalogue")]
        cells = " | ".join(f"{x:.6f}" for x in margins+[field["other_margin"]])
        outcome = (f"{len(hits[name])} | " + ", ".join(sorted(set(hits[name].values())))
                   if field["clear"] else "veto | unqueried")
        print(f"{name} | {cells} | {outcome}")
    print(f"\n{len(records)} retained CSV responses, {sum(r['bytes'] for r in records.values()):,} "
          f"bytes of accepted payload. {s['fields_with_hits']} fields with intersections. "
          f"{2*s['intersections']} product rows pair into {s['intersections']} field–exposure "
          f"memberships and {s['distinct_exposures']} distinct exposures.\n")
    print("## Cross-field links\n")
    for pair, value in data["pairwise"].items():
        if value <= 0:
            print(f"- {pair} has a guarded margin of {value:.6f}°. Mutual clearance fails.")
    seen = defaultdict(list)
    for name, roots in hits.items():
        for root in roots:
            seen[root].append(name)
    for names in sorted(set(tuple(v) for v in seen.values() if len(v) > 1)):
        overlap = sorted(k for k, v in seen.items() if tuple(v) == names)
        print("- " + " / ".join(names) + " share " + ", ".join(f"`{k}`" for k in overlap) + ".")
    print("\nA shared exposure links observation histories. It cannot establish a host match. "
          "No ingest or geometry test took place.")


if __name__ == "__main__":
    report()
