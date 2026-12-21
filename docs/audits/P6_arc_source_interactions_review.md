# D-389 · Interaction review

A separate implementation read the pinned development archives
without project imports and matched the detailed [tables](../generated/P6_arc_source_interactions.md),
including winning pairs, signs, rank changes and interaction sizes.
The nearest indices and grid identities matched. Relative links in
the temporary output are checked at their final report location.

The implementation checks the binary expansion against every cell
and verifies signed input terms and recovery of the D-388 mapping
effect. Tests distinguish inner reversals from outer reversals and
ties. Neither the number of contexts nor their switches provides a
sample size for independent inference. The peak variation is narrow
and does not test arbitrary regularization choices.

```sh
.venv/bin/python scripts/s3_arc_source_interactions.py
```
