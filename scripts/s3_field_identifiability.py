"""D-445. Exact linear identifiability of positional variances from differences."""
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_transfer_report as R

F = R.X.F
OUT = ROOT / "results/p6/s3_field_identifiability_v1.json"
NAMES = ("early", "late", "later A", "later B")


def rank(rows):
    """Exact rank. Retain one normalized basis row for each pivot."""
    pivots = {}
    for row in rows:
        v = list(map(Fraction, row))
        for j in sorted(pivots):
            if v[j]:
                v = [a-v[j]*b for a,b in zip(v,pivots[j],strict=True)]
        pivot = next((i for i,x in enumerate(v) if x),None)
        if pivot is not None:
            pivots[pivot] = [x/v[pivot] for x in v]
    return len(pivots)


def design(n, free):
    pairs = list(combinations(range(n),2))
    if n < 2 or not set(free) <= set(pairs) or len(set(free)) != len(free):
        raise ValueError("invalid covariance design")
    rows = [[int(k in pair) for k in range(n)]+[-2*int(pair == p) for p in free]
            for pair in pairs]
    size = n+len(free)
    r = rank(rows)
    known = [k for k in range(n)
             if rank(rows+[[int(i==k) for i in range(size)]]) == r]
    return dict(unknowns=size, rank=r, nullity=size-r, identified=known,
                free=free, differences=pairs, operator=rows)


def study():
    results = {}
    for n in range(2,len(NAMES)+1):
        models = {"uncorrelated":[], "internal":[(0,1)]}
        if n == 4:
            models["within pairs"] = [(0,1),(2,3)]
        models["unrestricted"] = list(combinations(range(n),2))
        checks = {m:design(n,f) for m,f in models.items()}
        # Compare I to I + 11^T, both positive definite. The increment is all ones.
        if any(sum(row) for row in checks["unrestricted"]["operator"]):
            raise ValueError("common shift invariant violated")
        results[str(n)] = checks
    return results


def run():
    if OUT.exists():
        raise FileExistsError(OUT)
    before = F.code_fingerprint(ROOT)
    R.read()
    prov = F.collect(seed=F.read_results(R.X.OUT)["provenance"]["seed"],
                     config=dict(parent=R.PIN, order=NAMES, method="exact rational row rank"),
                     dataset_version="design only/"+R.PIN, entry_point=__file__, repo_root=ROOT)
    results = study()
    if before != F.code_fingerprint(ROOT) or prov["git_dirty"]:
        raise ValueError("dirty producer")
    F.write_results(OUT,results=dict(designs=results,qualified_ids=[]),provenance=prov)
    for n,models in results.items():
        for name,d in models.items():
            print(n,name,d["rank"],d["nullity"],d["identified"])


if __name__ == "__main__":
    run()
