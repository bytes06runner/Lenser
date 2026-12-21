# D-396 · Check of the signal intervention

An independent single-threaded calculation from the raw terms
matched every nearby summary and every reported winning pair,
including strongest competitors, margins and control gaps. The
reviewer reproduced D-395 and confirmed that loss of the nearest
location explains each lost clear win.

The implementation reconstructs the linear term after subtraction
by adding the smooth and direct noise projections. Removing signal
from controls must leave the same scores. A synthetic regression
checks changing competitors and rejects inconsistent measurements.
The signal enters before the nonlinear fit of strength. The rest
of each fitted model is still conditioned on its observed image.

[Results](../generated/P6_arc_source_transfer.md). Replay with
the handoff thread limits.

```sh
.venv/bin/python scripts/s3_arc_source_transfer.py
```
