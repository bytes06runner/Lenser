# D-400 · Verification of the feasibility inequalities

An independent calculation without project imports recovered the
[D-398 profiles](../generated/P6_arc_source_cubic.md), the D-399
corners, individual optimal margins with and without the controls,
both nearby joint optima, and equal-fraction limits. The reviewer
checked the dual and explicit-fraction formulations separately.
The regression fixture includes an interior solution when every
corner fails. No unresolved nearby classification was found.

The [bounds](../generated/P6_arc_source_feasibility.md) use
previously examined sites, fixed operators and unavailable true
terms. A small positive margin may rely on a helpful error.
Treat this as a diagnostic only.

```sh
.venv/bin/python scripts/s3_arc_source_feasibility.py
```
