# D-449 · Where additional Webb bands could help

[Method](../research/P6_field_passbands.md) · [Inputs](../../configs/p6_s3_field_overlap_v1.yaml) · [Archive](../../results/p6/s3_field_overlap_v1.json) · [Review](../audits/P6_field_passbands_review.md)

Follow-up using published filter summaries. Each row is between nominal half-power bands of Webb. Each Hubble column gives the length inside that Hubble band, in nm. Columns can cover the same wavelengths. Do not add them.

Scenario | Adjacent Webb bands | Interval (nm) | F125W | F140W | F160W
---|---|---|---:|---:|---:
base | F115W / F150W | 1282–1331 | 49.0 | 49.0 | 0.0
base | F150W / F200W | 1668–1755 | 0.0 | 0.0 | 19.6
CEERS+SPAM | F115W / F140M | 1282–1331 | 49.0 | 49.0 | 0.0
CEERS+SPAM | F162M / F182M | 1713–1722 | 0.0 | 0.0 | 0.0
PRIMER+MINERVA-UDS-2 | F115W / F140M | 1282–1331 | 49.0 | 49.0 | 0.0
PRIMER+MINERVA-UDS-2 | F150W / F182M | 1668–1722 | 0.0 | 0.0 | 19.6

Base uses the [common wide bands](P6_field_passbands.md). Additional filters are conditional on spatial coverage. Values describe wavelength lengths only. Zero overlap here does not imply zero transmission or accurate positions.
