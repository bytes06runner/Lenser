"""D-465. Trace published observation keys, without admitting any sources."""
from collections import defaultdict
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_frame_links_report as R

L, S, F = R.L, R.L.S, R.L.F
OUT = ROOT / "results/p6/s3_identity_reference_v1.json"
MANIFEST = ROOT / "data/manifests/d465_references_v1.yaml"


def parent():
    cfg, data, _, _ = L.G.check()
    ref, audit = S.old.P.verified(L.OUT, R.PIN)
    edges, links = data["intersections"], audit["links"]
    counts = L.sensitivity(edges, links)
    if (F.read_results(L.OUT)["provenance"]["git_commit"] != R.PRODUCER
            or ref["snapshot"] != L.G.RESULT or ref["sha256"] != F.digest(S.OUT)
            or ref["payload"] != cfg["receipts"]["muse_rows.csv"]["sha256"]
            or audit["counts"] != counts or counts["original"] != data["graph"]["blocks"]):
        raise ValueError("changed parent")
    return cfg, data, links, counts["linked"]


def groups(edges, links):
    """Label each intact component by its lexicographically smallest cube."""
    if edges.keys() != links.keys() or not all(edges.values()) or not all(links.values()):
        raise ValueError("incomplete block history")
    parent = {m: m for m in edges}

    def root(m):
        while parent[m] != m:
            parent[m] = parent[parent[m]]
            m = parent[m]
        return m

    for adjacency in (edges, links):
        seen = {}  # separate exposure and ESO observation namespaces
        for m, ids in adjacency.items():
            for key in ids:
                a, b = root(m), root(seen.setdefault(key, m))
                parent[max(a, b)] = min(a, b)
    return {m: root(m) for m in edges}


def proposals(rows, key, wanted):
    result = {}
    for row in rows:
        item = row[key]
        if item not in wanted:
            continue
        values = sorted({p.strip() for p in row["proposal_id"].split(",")})
        if not values[0] or result.setdefault(item, values) != values:
            raise ValueError("ambiguous programme")
    if result.keys() != wanted:
        raise ValueError("missing proposal history")
    return result


def saved_programmes(cfg, edges, links):
    tables = {}
    for instrument, kind, query in S.queries(cfg["frame"]):
        if kind != "rows":
            continue
        rows, receipt = L.G.T.part(cfg["frame"], instrument, kind, query, fetch=False)
        if receipt != cfg["receipts"][instrument + "_rows.csv"]:
            raise ValueError("catalogue receipt mismatch")
        if instrument == "muse":
            if L.tokens(rows, edges) != links:
                raise ValueError("changed observation links")
            tables[instrument] = proposals(rows, "dp_id", set(edges))
        else:
            tables[instrument] = proposals(rows, "observationID", set().union(*edges.values()))
    return tables


def programme(p, instrument):
    # Papers list parent ESO programmes. Collapse run suffixes only for
    # this inclusive key screen, never when deciding exposure independence.
    return re.sub(r"\([A-Z]\)$", "", p) if instrument == "muse" else p


def measure(edges, links, expected, tables, refs):
    label = groups(edges, links)
    blocks = sorted(set(label.values()))
    if len(blocks) != expected:
        raise ValueError("component disagreement")
    if (tables["hst"].keys() != set().union(*edges.values())
            or tables["muse"].keys() != edges.keys()):
        raise ValueError("endpoint mismatch")
    mapping = {"hst": defaultdict(set), "muse": defaultdict(set)}
    for m, hh in edges.items():
        for p in tables["muse"][m]:
            mapping["muse"][programme(p, "muse")].add(label[m])
        for h in hh:
            for p in tables["hst"][h]:
                mapping["hst"][p].add(label[m])

    mag = refs["magnus"]
    exact, paired = set(), set()
    matches = {}
    for m, field in mag["cubes"].items():
        if m not in edges:
            continue
        possible = set(mag["acs_f814w"].get(field, []))
        hits = sorted(h for h in edges[m] if possible.intersection(tables["hst"][h]))
        matches[m] = dict(block=label[m], field=field, exposures=hits)
        exact.add(label[m])
        if hits:
            paired.add(label[m])

    reach, programmes = {}, set()
    hst_count = {p: len(v) for p, v in mapping["hst"].items()}
    for lead, rule in refs["programmes"].items():
        instrument = rule["instrument"]
        if not rule["proposals"] or not all(isinstance(k, str) and k == programme(k, instrument)
                                            for k in rule["proposals"]):
            raise ValueError("expected parent programme keys")
        by_key = {k: sorted(mapping[instrument].get(k, set())) for k in rule["proposals"]}
        touched = set().union(*by_key.values())
        reach[lead] = dict(keys=by_key, blocks=sorted(touched))
        programmes.update(touched)
    union = programmes | exact
    return dict(matches=matches, exact=sorted(exact), paired=sorted(paired),
                hst_counts=hst_count, reach=reach, programme_union=sorted(programmes),
                union=sorted(union), stricter_union=sorted(programmes | paired),
                outside=sorted(set(blocks) - union))


def config(cfg):
    return dict(graph=L.G.RESULT, graph_sha256=F.digest(S.OUT),
                closure=R.PIN, closure_sha256=F.digest(L.OUT),
                manifest=str(MANIFEST.relative_to(ROOT)), manifest_sha256=F.digest(MANIFEST),
                receipts={k: v["sha256"] for k, v in cfg["receipts"].items()},
                scope="Observation key matches only. Eligibility requires a separate evidence review.")


def compute(cfg, data, links, expected, tables):
    refs = yaml.safe_load(MANIFEST.read_text())
    measured = measure(data["intersections"], links, expected, tables, refs)
    return dict(design=data["design"], programmes=tables, measurements=measured)


def archive():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    cfg, data, links, expected = parent()
    spec = config(cfg)
    tables = saved_programmes(cfg, data["intersections"], links)
    results = compute(cfg, data, links, expected, tables)
    upstream = F.read_results(S.OUT)["provenance"]
    prov = F.collect(seed=upstream["seed"], config=spec, entry_point=__file__,
                     dataset_version=upstream["dataset_version"], repo_root=ROOT,
                     packages=(*S.old.DEFAULT_PACKAGES, "scipy", "astropy"))
    if prov["git_dirty"] or before != F.code_fingerprint(ROOT) or spec != config(cfg):
        raise ValueError("dirty run")
    F.write_results(OUT, results=results, provenance=prov)
    print(OUT)


if __name__ == "__main__":
    archive()
