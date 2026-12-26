# D-416 · Original fit freeze audit

The initial review distinguished this scene crossing from the
exposure crossing in D-407 and the replacement in D-415.
An independent standard-library calculation used the raw D-414
files and the earlier D-409 nearest indices. It reproduced the
nearest wins, gains and losses, paired repeats, control comparisons,
signed group margins, omissions and moving-rival costs. The full
injected endpoints matched D-414. The direct map under the injected
filter also agrees with the D-408 extraction.

Testing caught an incorrect helper import and a shared array view
before the report was generated. The direct maps now own independent
copies. Tests cover filter assignment, a tied original competitor,
changes to and from zero, repeated wins and missing control comparisons.
The [generated report](../generated/P6_arc_lens_freeze.md) reproduced
byte for byte.

These checks use the original selected development disks, including
overlap. A no-halo fit is unavailable in blind observations. Direct
projections still use a fitted search pattern and its weights. Neither
the comparison nor the independent arithmetic validates a new detector.

A second review reproduced every displayed row but flagged the
order of the initial replay. The earlier D-414 validation read
locations before D-416 map construction. No locations entered the
map formula. At 6817716 the script first constructs every map
directly from pinned projections before loading any spatial labels,
then checks each array against the validated parent. A regression
test checks the order. The rerun produced an identical report.
