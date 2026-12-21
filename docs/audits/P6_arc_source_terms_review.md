# D-393 · Counterfactual score review

The independent calculation from the D-387 archive matched the
nearby full-family bounds in the [report](../generated/P6_arc_source_terms.md)
for every intervention. It used the reported nearest indices.
The production calculation loads the pinned trial distances and
checks pairing and identities through D-392. Removing each error
by subtraction agreed with adding the retained terms directly.
The control signal must vanish. The unit test checks a signed
example with nonzero penalty and rejects a changed score.

The optimization knows the nearest trial. Its feasibility count
cannot represent detection accuracy. The matched control diagnostic
counts movements for individual maps without optimizing on controls.
Each site reuses the same fits across maps.

```sh
.venv/bin/python scripts/s3_arc_source_terms.py
```
