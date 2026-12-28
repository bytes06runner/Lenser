"""Offline D-464 graph audit. No observations, local caches or network required."""
from collections import defaultdict, deque
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_frame_tap as T

S = T.S
RESULT = "d21518066a66504030bfa961332b791d84dc8d8d"
PRODUCER = "124fd11e99f61e238d505bc7ec5961a62148222f"
LOCK = "516666be6625a3b39b979be0e4459b8f8e8754be"


def certificate(edges):
    """Augment one cube at a time. Certify optimality by an equal vertex cover."""
    used = {}
    for start in sorted(edges):
        prev, queue = {}, deque([start])
        found = False
        while queue and not found:
            m = queue.popleft()
            for h in edges[m]:
                if h in prev:
                    continue
                prev[h] = m
                if h in used:
                    queue.append(used[h])
                    continue
                # Flip the alternating path until reaching the new cube.
                paired = {cube: exp for exp, cube in used.items()}
                while True:
                    used[h] = prev[h]
                    if used[h] == start:
                        break
                    h = paired[used[h]]
                found = True
                break
    if len(set(used.values())) != len(used) or any(h not in edges[m] for h,m in used.items()):
        raise ValueError("invalid matching")
    # All unmatched left vertices are roots. Any reachable right vertex
    # must be matched, or an augmenting path still exists.
    reachable = set(edges)-set(used.values())
    seen = set()
    queue = deque(reachable)
    while queue:
        for h in edges[queue.popleft()]:
            if h not in used:
                raise ValueError("augmenting path remains")
            seen.add(h)
            if used[h] not in reachable:
                reachable.add(used[h])
                queue.append(used[h])
    cover = set(edges)-reachable
    if (len(cover)+len(seen) != len(used)
            or any(m not in cover and h not in seen for m,hh in edges.items() for h in hh)):
        raise ValueError("invalid upper certificate")
    return len(used), len(cover), len(seen)


def groups(edges):
    reverse = defaultdict(set)
    for m, hh in edges.items():
        for h in hh:
            reverse[h].add(m)
    left, n = set(edges), 0
    while left:
        todo = [left.pop()]
        n += 1
        while todo:
            for h in edges[todo.pop()]:
                near = reverse.pop(h, set()) & left
                todo.extend(near)
                left -= near
    return n


def check():
    cfg, d = S.old.P.verified(S.OUT, RESULT)
    source = S.F.read_results(S.OUT)["provenance"]
    parent, _ = S.old.P.verified(S.old.OUT, S.old.ARCHIVE)
    base, prior = S.old.P.verified(S.F.OUT, S.old.P.PIN)
    frame = yaml.safe_load(S.CONFIG.read_text())
    if (cfg["frame"] != frame or cfg["lock"] != LOCK or source["git_commit"] != PRODUCER
            or cfg["parent"] != S.old.ARCHIVE or cfg["parent_digest"] != S.F.digest(S.old.OUT)
            or cfg["previous"] != parent["previous"] or cfg["additional"] != parent["extra_sha256"]
            or cfg["cluster"] != S.F.digest(S.old.MACS)
            or not d["design"] == prior["design"] == S.F.design(base)):
        raise ValueError("changed inputs")
    required = {f"{s}_{k}.csv": T.spec(frame,s,q) for s,k,q in S.queries(frame)}
    if required != {k:r["request"] for k,r in cfg["receipts"].items()}:
        raise ValueError("request binding")
    for row in d["screen"].values():
        if row["rows"] != row["retained"] + sum(row["rejected"].values()):
            raise ValueError("screen imbalance")
    edges = d["intersections"]
    match, cubes, exposures = certificate(edges)
    if (S.graph(edges) != d["graph"] or match != d["graph"]["matching"]
            or groups(edges) != d["graph"]["blocks"]):
        raise ValueError("graph disagreement")
    return cfg,d,cubes,exposures


def report():
    cfg,d,cubes,exposures = check()
    g, target = d["graph"], d["design"]
    print("# D-464 · Where do the public observations overlap?\n")
    print("[Decision](../research/P6_D464.md) · [Frozen plan](../research/P6_D464_plan.md) · "
          "[Exposure graph and receipts](../../results/p6/s3_frame_v1.json) · "
          "[Independent audit](../audits/P6_D464_review.md)\n")
    print("**Eligibility blocked.** These are nominal intersections. Physical host identities, "
          "usable stamp coverage and independent component validation remain unverified. "
          "No host or geometry group admitted.\n")
    print(f"Public release cutoff before {cfg['frame']['released_before']} UTC. "
          f"Accepted metadata payload {sum(r['bytes'] for r in cfg['receipts'].values()):,} bytes "
          "across both row and count responses, excluding schema checks and transport overhead.\n")
    print("Inventory | Returned | Retained | Intersecting products")
    print("--- | ---: | ---: | ---:")
    for key, name, count in (("hst","Hubble calibrated exposure",g["exposures"]),
                             ("muse","MUSE reduced cube",g["cubes"])):
        s = d["screen"][key]
        print(f"{name} | {s['rows']:,} | {s['retained']:,} | {count:,}")
    print(f"\n{g['edges']:,} positive-area exposure–cube pairs above the numerical floor. "
          f"{d['subfloor']:,} positive intersections at or below it.\n")
    print("Question | Count | Scope")
    print("--- | ---: | ---")
    print(f"Maximum disjoint product pairs | {g['matching']:,} | Every product used at most once, shared histories unresolved")
    print(f"Whole graph components | {g['blocks']:,} | Keep all overlapping product chains intact")
    print(f"Geometry requirement | {target['geometry']:,} | Independently qualified groups")
    print(f"Separate evaluation requirement | {target['evaluation']:,} | Additional disjoint groups")
    print(f"Combined requirement | {target['required']:,} | Before training, calibration or any pilot\n")
    print(f"The matching has a certificate. A set of {cubes:,} cubes and {exposures:,} exposures "
          f"touches every edge, so no matching can exceed {cubes+exposures:,} pairs. "
          "This limit applies only to the archived graph.\n")
    gap = target["required"]-g["blocks"]
    if gap > 0:
        print(f"Even one qualified representative from every intact component would leave "
              f"a shortfall of {gap:,} for geometry plus evaluation in this frame. "
              "The number that would qualify for geometry alone is unknown.\n")
    print("## Exclusions by first applicable reason\n")
    print("Screen | Hubble exposures | MUSE cubes")
    print("--- | ---: | ---:")
    h,m = (d["screen"][k]["rejected"] for k in ("hst","muse"))
    for k in sorted(set(h)|set(m)):
        print(f"`{k}` | {h.get(k,0):,} | {m.get(k,0):,}")
    print("\nUnsupported polygons remain outside the frozen frame. A released product "
          "may contain shared observations or unusable pixels. Repeated observations "
          "and derived products confer no extra host credit.")


if __name__ == "__main__":
    report()
