"""D-464 audit sensitivity. Link shared obs_id tokens on the unchanged product graph."""
from collections import defaultdict
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_frame_report as G

S, F = G.S, G.S.F
OUT = ROOT/"results/p6/s3_frame_links_v1.json"


def tokens(rows, edges):
    links = {}
    for row in rows:
        cube = row["dp_id"]
        if cube not in edges:
            continue
        items = [v.strip() for v in row["obs_id"].split(",")]
        if any(not re.fullmatch(r"[0-9]+", v) for v in items):
            raise ValueError("unresolved observation ID")
        group = sorted(set(items))
        if links.setdefault(cube,group) != group:
            raise ValueError("inconsistent observation IDs")
    if links.keys() != edges.keys():
        raise ValueError("missing observation history")
    return links


def sensitivity(edges, links):
    if edges.keys() != links.keys() or not all(links.values()):
        raise ValueError("incomplete observation histories")
    # Find the original component of each cube, without merging labels yet.
    reverse = defaultdict(set)
    for m, hs in edges.items():
        for h in hs:
            reverse[h].add(m)
    labels = {}
    for start in sorted(edges):
        if start in labels:
            continue
        todo = [start]
        while todo:
            m = todo.pop()
            if m in labels:
                continue
            labels[m] = start
            for h in edges[m]:
                todo.extend(reverse.pop(h,set()))
    lineage = defaultdict(set)
    for m, obs in links.items():
        for v in obs:
            lineage[v].add(labels[m])
    cross = {v:ls for v,ls in lineage.items() if len(ls)>1}
    # Separate namespaces for Hubble products and ESO observation identifiers.
    full = {m:[("H",h) for h in hs]+[("M",o) for o in links[m]] for m,hs in edges.items()}
    updated = G.groups(full)
    initial = len(set(labels.values()))
    if updated > initial:
        raise ValueError("adding links split a block")
    return dict(original=initial, obs_ids=len(lineage), crossing=len(cross),
                touched=len(set().union(*cross.values())), linked=updated,
                multiple=sum(len(v)>1 for v in links.values()))


def archive():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    cfg, d, _, _ = G.check()
    frame = cfg["frame"]
    item, = [q for q in S.queries(frame) if q[:2] == ("muse","rows")]
    rows, receipt = G.T.part(frame,*item)
    if receipt != cfg["receipts"]["muse_rows.csv"]:
        raise ValueError("snapshot mismatch")
    edges = d["intersections"]
    links = tokens(rows, edges)
    counts = sensitivity(edges, links)
    if counts["original"] != d["graph"]["blocks"]:
        raise ValueError("original graph changed")
    parent = F.read_results(S.OUT)["provenance"]
    config = dict(snapshot=G.RESULT, sha256=F.digest(S.OUT), payload=receipt["sha256"],
                  policy="Shared comma-separated ESO obs_id tokens link intact product components")
    prov = F.collect(seed=parent["seed"], config=config, entry_point=__file__,
                     dataset_version=parent["dataset_version"],
                     packages=(*S.old.DEFAULT_PACKAGES, "scipy", "astropy"), repo_root=ROOT)
    if prov["git_dirty"] or before != F.code_fingerprint(ROOT):
        raise ValueError("dirty run")
    F.write_results(OUT, results=dict(links=links, counts=counts), provenance=prov)
    print(counts)


if __name__ == "__main__":
    archive()
