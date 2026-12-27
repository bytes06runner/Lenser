"""D-441. Generate the exposure and visit audit from pinned records."""
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_visit_check as V

PIN = "b7bb610e77c443de109c70e037e6b50da7fe74d2"


def report():
    E = V.E
    verify = V.T.P.S.R.verified
    c, data = verify(E.OUT, V.PARENT)
    v, follow = verify(V.OUT, PIN)
    _, prior = verify(V.A.OUT, E.J.A.PIN)
    if (v["parent"] != V.PARENT or c["parent"] != E.R.PIN
            or c["protocol"] != V.F.digest(E.CONFIG) or c["manifest"] != V.F.digest(E.META)
            or v["manifest"] != V.F.digest(V.MANIFEST) or c["roster"] != V.F.digest(V.A.OUT)
            or data["qualified_ids"] or follow["qualified_ids"] or data["required"] != prior["required"]):
        raise ValueError("scope changed")
    fields, checks = data["fields"], follow["fields"]
    if set(fields) != set(checks) or set(fields) != set(prior["fields"]):
        raise ValueError("changed fields")
    for k,r in fields.items():
        p = r["primary"]
        if not (checks[k]["verified"] <= p["same_band"] <= p["repeated"] <= p["covered"]
                <= r["all_dates"]["covered"] <= r["roster"] == prior["fields"][k]["bright"]
                and p["exposures"] == len({x["root"] for x in r["ledger"]}) == len(r["ledger"])):
            raise ValueError("inconsistent coverage")
    needed = data["required"]
    n = sum(r["verified"] for r in checks.values())
    print("# D-441 · Independent exposure opportunities\n")
    print("[Method](../research/P6_field_exposures.md) · [Independent check](../audits/P6_field_exposures_review.md)"
          " · [Exposure IDs](../../results/p6/s3_field_exposures_v1.json)"
          " · [Visit windows](../../results/p6/s3_field_visit_check_v1.json)\n")
    print(f"{n:,} candidate centres fall in separate archived visits through the same filter. "
          f"Even one usable group per such centre would leave {needed-n:,} short of {needed:,}. "
          "No galaxy has been qualified. These are footprint checks only.\n")
    year = c["selection"]["publication_year"] + 1
    print(f"## Screen from January {year} onward\n")
    print("Field | Bright rows | Exposures | Observation sets | Covered | Multiple sets | Same band | Visit confirmed")
    print("---|---:|---:|---:|---:|---:|---:|---:")
    rows = {}
    for k,r in fields.items():
        rows[k] = [r["roster"], *[r["primary"][j] for j in
                   ("exposures","sets","covered","repeated","same_band")], checks[k]["verified"]]
    for k,line in rows.items():
        print(k,*line,sep=" | ")
    print("Total",*map(sum,zip(*rows.values())),sep=" | ")
    print("\nExposure counts include off-roster pointings in the search cones. Coverage counts distinct "
          "catalogue centres within each field. All selected exposures have paired raw and calibrated records.\n")
    print("## Archived same-band visit pairs\n")
    print("Field | Filter | Programme / visit | Programme / visit | Centres")
    print("---|---|---|---|---:")
    for k,r in checks.items():
        for pair in r["pairs"]:
            print(k,pair["band"],*(str(pair[t][0])+" / "+pair[t][1] for t in ("a","b")),pair["centres"],sep=" | ")
    print("\nCentres can recur across bands and pairs. Do not add those rows.\n")
    for k,r in checks.items():
        for prog,value in r["without_program"].items():
            print(f"- {k} without GO-{prog} leaves {value} verified same-band repeats.")
        print(f"- {k} has {len(r['outside_check'])} centre-covering exposures outside verified windows "
              "or outside the programmes checked. These contribute no verified pairs.")
    print("\n## Input accounting and sensitivity\n")
    for k,r in fields.items():
        print(f"- {k} · {r['records']} archive records, {r['unique']} distinct exposure roots across all bands, "
              f"{r['parent_veto']} vetoed in the detection bands. Exposure counts by screened programme "
              + ", ".join(f"GO-{p} ({m})" for p,m in sorted(Counter(e["program"] for e in r["ledger"]).items()))+".")
    print("\nOnly the date condition is removed in this supplementary check. "
          "The following are possible overlaps, without visit verification.\n")
    print("Field | Exposures | Sets | Covered | Multiple sets | Same band")
    print("---|---:|---:|---:|---:|---:")
    for k,r in fields.items():
        print(k,*(r["all_dates"][j] for j in ("exposures","sets","covered","repeated","same_band")),sep=" | ")
    size = data["transfer_bytes"]+follow["transfer_bytes"]
    print(f"\nMetadata response bodies including schema, sample and counts · {size:,} bytes ({size/1e9:.9f} GB).")
    print("\n## Exposure ledger by visit with same-band repeats\n")
    print("Only individual roots with a candidate centre in the indicated visit and filter are listed. "
          "Individual roots need not cover every centre in the pair. See the full exposure record for all screened roots.\n")
    for k,r in checks.items():
        used = {(tuple(pair[side]),pair["band"]) for pair in r["pairs"] for side in ("a","b")}
        for (prog,visit),band in sorted(used):
            roots = [e["root"] for e in fields[k]["ledger"] if e["centres"] and e["program"] == prog
                     and e["root"][4:6] == visit and e["band"] == band and e["root"] not in r["outside_check"]]
            print(f"- {k} GO-{prog} / {visit} {band} · "+", ".join(roots))


if __name__ == "__main__":
    report()
