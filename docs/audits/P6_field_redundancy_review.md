# D-443 · Independent frame checks

Separate AEGIS and UDS reviewers independently rebuilt the
photometric rosters, checked the D-442 baseline and visit loss
counts, then counted individual frames per position. Each
reproduced the [overlap and duration results](../generated/P6_field_redundancy.md)
for all filters, margins and blocks. The results distinguish
the union of multiple pointings from a visit supporting both
filters by itself. Intermediate-margin UDS dependence was
reproduced. Increasing the margin can remove vulnerable centres
entirely, so a decline in dependence need not imply better coverage.

Tests include dependence on adjacent visits, missing coverage
in a filter, undefined time ratios and invalid durations.
Frame counts do not check offsets on the detector, clean light,
registration, independent errors or identity. No holdout access
or change to the model.
