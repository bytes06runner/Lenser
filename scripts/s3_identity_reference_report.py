"""Recompute D-465 offline from the archived programme keys and both D-464 graphs."""
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_identity_reference as D

PRODUCER = "8a948aa510f1bf23a5bf6644d5d120adc1904da0"
PIN = "6f59cd8d6a94afd213c08e652d4aa9bf3df9d2f0"


def verify(cache=False):
    cfg, data, links, total = D.parent()
    ref, archived = D.S.old.P.verified(D.OUT, PIN)
    if (D.F.read_results(D.OUT)["provenance"]["git_commit"] != PRODUCER
            or ref != D.config(cfg)):
        raise ValueError("changed producer or manifest")
    tables = archived["programmes"]
    if cache and tables != D.saved_programmes(cfg, data["intersections"], links):
        raise ValueError("programme history differs from cached metadata")
    if archived != D.compute(cfg, data, links, total, tables):
        raise ValueError("replay disagreement")
    m = archived["measurements"]
    if len(m["union"]) + len(m["outside"]) != total or not (
            set(m["paired"]) <= set(m["exact"]) <= set(m["union"])
            and set(m["stricter_union"]) <= set(m["union"])):
        raise ValueError("invalid partition")
    return m, total, archived["design"], yaml.safe_load(D.MANIFEST.read_text())


def report(cache=False):
    m, total, design, refs = verify(cache)
    exact, paired = len(m["exact"]), len(m["paired"])
    target, reached = design["geometry"], len(m["union"])
    hits = m["matches"]
    same = sum(bool(v["exposures"]) for v in hits.values())
    print("# D-465 · Which references link to the saved observations?\n")
    print("[Evidence and rights](../research/P6_D465.md) · [Independent review](../audits/P6_D465_review.md) · "
          "[Observation keys](../../data/manifests/d465_references_v1.yaml) · "
          "[Archive](../../results/p6/s3_identity_reference_v1.json)\n")
    print(f"The [linked graph](P6_frame_links.md) has **{total:,} blocks**. Geometry needs "
          f"**{target:,}** independently eligible groups. The distinct union of the listed keys "
          f"touches **{reached:,}** blocks. {len(m['outside']):,} have no hit on those keys. "
          "This is a screen of named references only. Broader catalogues have no assigned count.\n")
    print("Reference | Match to frozen metadata | Distinct blocks")
    print("--- | --- | ---:")
    mag = refs["publication"]
    print(f"[MAGNUS]({mag}#S2.T1) | {len(hits)} of {len(refs['magnus']['cubes'])} exact ESO cube IDs | {exact}")
    print(f"[MAGNUS subset]({mag}#S3.T2) | {same} of those cubes also touch a Hubble exposure "
          f"in a listed ACS/WFC F814W programme for the same named field | {paired}")
    for name, rule in refs["programmes"].items():
        reach = m["reach"][name]
        n = sum(bool(v) for v in reach["keys"].values())
        print(f"[{name}]({rule['source']}) | {n} of {len(reach['keys'])} "
              f"{rule['instrument'].upper()} programme keys | {len(reach['blocks'])}")
    print("\nThe programme rows include every intersecting product under each listed programme, "
          "even unrelated pointings. An adjacent Hubble programme match does not identify "
          "the exact Hubble input to a publication.\n")
    print(f"Programme rows alone touch {len(m['programme_union'])} distinct blocks. "
          f"Adding only the MAGNUS subset gives {len(m['stricter_union'])}. "
          f"Adding all exact MAGNUS cubes instead gives {reached}, "
          f"a shortfall of {max(0, target - reached)} even if each such block supplied a group. "
          "Every union counts a block once.\n")
    maximum = max(m["hst_counts"].values())
    leaders = sorted(k for k, v in m["hst_counts"].items() if v == maximum)
    print(f"Across {len(m['hst_counts'])} Hubble programmes the largest reach is "
          f"{maximum} blocks ({', '.join(leaders)}). No programme is an independent unit by itself.\n")
    print("## Exact MUSE links\n")
    print("Published field | ESO cube | Block representative | Adjacent Hubble exposures in listed programme")
    print("--- | --- | --- | ---:")
    for key, v in sorted(hits.items(), key=lambda item: (item[1]["field"], item[0])):
        print(f"{v['field']} | {key} | {v['block']} | {len(v['exposures'])}")
    print("\nThe representative is the smallest cube ID in the connected block. "
          "The last column counts exposure links for that row. Rows may share exposures. "
          "No galaxy membership, non-detection rate or localization score can be inferred.")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-cache", action="store_true")
    report(parser.parse_args().verify_cache)
