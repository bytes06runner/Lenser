"""D-454. Necessary capacity bounds from pinned counts with metadata integrity checks."""
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import s3_field_ambiguity_report as ambiguity
from scripts import s3_field_photometry_report as optical
from scripts import s3_field_report as design
from scripts import s3_field_transfer_report as transfer

# SExtractor FLAGS mask for a successful deblending operation, not a truth label.
DEBLENDED = 2


def bounds(required, fields):
    """Each field gives (bright, deblended, compatible pair) marginal counts.

    Representatives must be distinct rows. Even giving every pair opportunity
    to a deblended row first can cover at most min(pairs, deblended) per field.
    """
    if type(required) is not int or required <= 0 or not fields:
        raise ValueError("invalid design")
    for n, d, p in fields.values():
        if any(type(x) is not int for x in (n, d, p)) or not (0 <= d <= n and 0 <= p <= n):
            raise ValueError("invalid marginals")
    total = sum(n for n, _, _ in fields.values())
    if total < required:
        raise ValueError("not enough rows even before grouping")
    ordinary = sum(n - d for n, d, _ in fields.values())
    overlap_cap = sum(min(d, p) for _, d, p in fields.values())
    return dict(
        by_field={f: max(0, required - (total - n)) for f, (n, _, _) in fields.items()},
        without_bit=ordinary,
        need_bit=max(0, required - ordinary),
        overlap_cap=overlap_cap,
        need_beyond=max(0, required - ordinary - overlap_cap),
    )


def inputs():
    """Verify the common optical roster and the complete archived margin set."""
    verify, digest = design.verified, design.F.digest
    _, base = verify(design.F.OUT, design.PIN)
    _, phot, _ = optical.read()
    cfg, flags = verify(ambiguity.A.OUT, ambiguity.PIN)
    tc, ledger = verify(transfer.X.E.OUT, transfer.X.V.PARENT)
    coverage = transfer.read()
    protocol = yaml.safe_load(transfer.X.D.CONFIG.read_text())
    return validate(base, phot, cfg, flags, tc, ledger, coverage,
                    digest(optical.T.OUT), digest(ambiguity.A.OUT), protocol["margins_arcsec"])


def validate(base, phot, cfg, flags, tc, ledger, coverage, phot_hash, flag_hash, expected_margins):
    """Check that the marginal tables describe the same screened population."""
    target = base["design"]["required"]
    names = set(phot["counts"])
    if (base["design"] != phot["design"] or target != flags["required"]
            or target != ledger["required"] or cfg["parent"] != optical.PIN
            or cfg["photometry_sha256"] != phot_hash
            or tc["roster"] != flag_hash
            or flags["bright"] != phot["upper_bound"]
            or flags["matching_radius_arcsec"] is not None
            or any(rec["qualified_ids"] for rec in (base, phot, flags, ledger, coverage))
            or any(set(rec["fields"]) != names for rec in (flags, ledger, coverage))):
        raise ValueError("inconsistent roster or scope")
    margins = [str(m) for m in expected_margins]
    if not margins or len(set(margins)) != len(margins):
        raise ValueError("missing margins")
    fields = {}
    for name in sorted(names):
        row = flags["fields"][name]
        hist = row["histogram"]
        if any(type(n) is not int or n < 0 for n in hist.values()):
            raise ValueError("invalid histogram")
        n = sum(hist.values())
        d = sum(v for flag, v in hist.items() if int(flag) & DEBLENDED)
        visits = coverage["fields"][name]
        if (n != phot["counts"][name]["bright"] or n != row["bright"]
                or n != ledger["fields"][name]["roster"]
                or d != row["warnings"][str(DEBLENDED)] or set(visits) != set(margins)):
            raise ValueError("inconsistent field totals")
        fields[name] = (n, d, {m: visits[m]["compatible"]["paired"] for m in margins})
    if sum(v[0] for v in fields.values()) != flags["bright"]:
        raise ValueError("inconsistent bright total")
    return target, fields, margins


def report():
    target, fields, margins = inputs()
    rows = {}
    for m in margins:
        rows[m] = bounds(target, {k: (n, d, p[m]) for k, (n, d, p) in fields.items()})
    fixed = rows[margins[0]]
    print("# D-454 · What evidence must reach beyond repeat visits?\n")
    print("[Derivation](../research/P6_field_capacity.md) · [Review](../audits/P6_field_capacity_review.md) · "
          "[Generator](../../scripts/s3_field_capacity_report.py)\n")
    print(f"Conditional on obtaining {target} disjoint groups from the current "
          "optical roster alone, each with its own bright representative. "
          "No sources assigned. These are necessary bounds, not new selection rules.\n")
    print("Field | Bright rows | Deblended rows | Minimum representatives from field")
    print("---|---:|---:|---:")
    for name, (n, d, _) in fields.items():
        print(name, n, d, fixed["by_field"][name], sep=" | ")
    print(f"\nAt most {fixed['without_bit']} rows lack the deblending bit, "
          f"so at least {fixed['need_bit']} representatives must carry it. "
          "Other flags are allowed in both categories for this upper bound.\n")
    print("Inward margin (arcsec) | Maximum deblended rows with D-444 strict compatible pairs "
          "| Minimum deblended representatives outside that support")
    print("---:|---:|---:")
    for m, row in rows.items():
        print(m, row["overlap_cap"], row["need_beyond"], sep=" | ")
    print("\nThe maximum is an optimistic overlap ceiling from separate counts. "
          "Actual overlap is unknown. A footprint does not certify identity or accuracy. "
          "Do not add minima across rows or margins.")


if __name__ == "__main__":
    report()
