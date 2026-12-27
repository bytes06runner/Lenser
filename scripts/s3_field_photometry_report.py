"""D-437. Show every cut and the shortfall decision without raw galaxy data."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_photometry as T

PIN = "2441a0a2a8dbe6254b1e3af6b74582f735474ca8"
STAMP = ROOT / "data/manifests/3dhst_v4_1_photometry.json"


def read():
    c, d = T.P.S.R.verified(T.OUT, PIN)
    if (c["inputs_sha256"] != T.F.digest(STAMP)
            or c["parent_sha256"] != T.F.digest(T.P.S.OUT)
            or c["selection_sha256"] != T.F.digest(T.SELECTION)
            or set(d["counts"]) != set(c["tables"]) or T.summarize(d["counts"], d["design"]) != d):
        raise ValueError("changed photometry record")
    meta = T.json.loads(T.pinned(STAMP, PIN))
    T.check_manifest(meta, c)
    return c, d, meta


def report():
    c, d, meta = read()
    print("# D-437 · Optical photometry screen\n")
    print("[Method](../research/P6_field_photometry.md) · [Audit](../audits/P6_field_photometry_review.md) · "
          "[Input versions and hashes](../../data/manifests/3dhst_v4_1_photometry.json)\n")
    print(f"Field-specific ASCII tables. F814W AB magnitude at most {c['magnitude_limit']}. "
          "A row passing these cuts might still be a blend or an unusable source.\n")
    print("Field | Bytes | Rows | In cap | Galaxy and quality | Valid band | Bright")
    print("--- | ---: | ---: | ---: | ---: | ---: | ---:")
    totals = []
    for field, r in d["counts"].items():
        line = [meta["files"][field]["size"], *[r[k] for k in ("total","inside","galaxy","valid_band","bright")]]
        if line[1:] != sorted(line[1:], reverse=True):
            raise ValueError("nonmonotone cuts")
        totals.append(line)
        print(field, *line, sep=" | ")
    print("Total", *map(sum, zip(*totals, strict=True)), sep=" | ")
    print("\nExclusions are incremental. Missing means a nonfinite value or the -99 sentinel. "
          "The remaining invalid band measurements have nonpositive flux, error or weight.\n")
    print("Field | Outside | Quality or classification | Missing | Other invalid | Fainter")
    print("--- | ---: | ---: | ---: | ---: | ---:")
    for f, x in d["counts"].items():
        print(f, x["total"]-x["inside"], x["inside"]-x["galaxy"], x["missing_band"],
              x["galaxy"]-x["valid_band"]-x["missing_band"], x["valid_band"]-x["bright"], sep=" | ")
    n = d["upper_bound"]
    r = d["design"]["required"]
    print(f"\nThe ceiling is {n} catalogue rows for {r} required groups. "
          f"Planning target before losses is {d['design']['planning_pool']}. "
          f"Difference from the hard minimum is {n-r:+d}. "
          f"{len(d['qualified_ids'])} groups qualified.")
    for f, reason in c["excluded"].items():
        print(f"\n{f} was excluded because of the following release limitation — {reason}.")


if __name__ == "__main__":
    report()
