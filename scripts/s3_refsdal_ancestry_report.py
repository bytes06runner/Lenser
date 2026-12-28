"""D-466. Explain one documented field using only pinned D-464/465 results."""
from collections import defaultdict
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_identity_reference_report as prior


def lineage(field, matches, edges, links, programmes):
    """Follow every recorded exposure and observation bridge, irrespective of programme."""
    seeds = {m for m, hit in matches.items() if hit["field"] == field}
    if not seeds:
        raise ValueError("no archived field link")
    if not seeds <= edges.keys():
        raise ValueError("unlinked seed")
    if not (edges.keys() == links.keys() == programmes["muse"].keys()
            and programmes["hst"].keys() == set().union(*edges.values())):
        raise ValueError("missing endpoints")
    neighbors = defaultdict(set)
    for cube in edges:
        if not edges[cube] or not links[cube]:
            raise ValueError("incomplete observations")
        for kind, history in (("hst", edges), ("eso", links)):
            for key in history[cube]:
                neighbors[kind, key].add(cube)

    pending, cubes = [min(seeds)], set()
    while pending:
        cube = pending.pop()
        if cube in cubes:
            continue
        cubes.add(cube)
        for kind, history in (("hst", edges), ("eso", links)):
            for key in history[cube]:
                pending.extend(neighbors.pop((kind, key), ()))

    if not seeds <= cubes or {matches[m]["block"] for m in seeds} != {min(cubes)}:
        raise ValueError("expected a single consistent D-465 block")
    direct = set().union(*(edges[m] for m in seeds))
    all_hst = set().union(*(edges[m] for m in cubes))
    all_eso = set().union(*(links[m] for m in cubes))
    by_programme = defaultdict(list)
    for h in sorted(all_hst):
        for p in programmes["hst"][h]:
            by_programme[p].append(h)
    return seeds, cubes, direct, all_hst, all_eso, by_programme


def report():
    measured, _, _, _ = prior.verify()
    d = prior.D
    _, data = d.S.old.P.verified(d.S.OUT, d.L.G.RESULT)
    _, audit = d.S.old.P.verified(d.L.OUT, d.R.PIN)
    _, derived = d.S.old.P.verified(d.OUT, prior.PIN)
    edges, links, programmes = data["intersections"], audit["links"], derived["programmes"]
    seeds, cubes, direct, hst, eso, by_prog = lineage(
        "MACS1149", measured["matches"], edges, links, programmes)
    print("# D-466 · Refsdal field ancestry in the frozen graph\n")
    print("[Evidence review](../research/P6_D466.md) · [Audit](../audits/P6_D466_review.md) · "
          "[Observation graph](../../results/p6/s3_frame_v1.json) · "
          "[ESO links](../../results/p6/s3_frame_links_v1.json) · "
          "[Programme keys](../../results/p6/s3_identity_reference_v1.json)\n")
    print("Start from the exact MACS1149 MUSE product in the [D-465 match table]"
          "(P6_identity_reference.md#exact-muse-links). Follow shared ACS/WFC F814W exposure "
          "IDs and shared ESO observation IDs in separate namespaces. Keep every bridge.\n")
    print(f"Block `{min(cubes)}` contains {len(cubes)} cube products, {len(eso)} distinct "
          f"ESO observation IDs and {len(hst)} Hubble exposure IDs. Of the Hubble IDs, "
          f"{len(direct)} touch the starting product directly.\n")
    print("Hubble programme | Direct | Whole block")
    print("--- | ---: | ---:")
    for p, names in sorted(by_prog.items()):
        print(f"{p} | {len(direct.intersection(names))} | {len(names)}")
    print("\nMUSE product | Starting link | Programme tokens | ESO observation IDs")
    print("--- | --- | --- | ---")
    for m in sorted(cubes):
        print(f"{m} | {'yes' if m in seeds else '–'} | "
              f"{', '.join(programmes['muse'][m])} | {', '.join(links[m])}")
    print("\n## Hubble exposure IDs by programme\n")
    for p, names in sorted(by_prog.items()):
        print(f"- **{p}** " + ", ".join(names))
    print("\nThese are recorded links within a nominal footprint block. They do not establish "
          "which pixels cover the host or the exact inputs to a published reconstruction. "
          "WFC3/UVIS is outside the ACS-only selection. Exposure IDs cannot establish "
          "component identity, errors, or reuse rights.")


if __name__ == "__main__":
    report()
