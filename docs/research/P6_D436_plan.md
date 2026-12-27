# D-436 · Screen the remaining non-COSMOS CANDELS fields together

Metadata only. Preserve the [D-435 veto and precision rules](P6_field.md).
Screen AEGIS, GOODS-N and UDS simultaneously using fixed caps of
the same size around the EGS, GOODS-N Deep and UDS centres in
[Rodney et al., Table 1](https://doi.org/10.1088/0004-6256/148/1/13).
A cap is an allowed area for later selection, independent of the
actual mosaic boundaries. No repositioning or recutting. Require
mutual clearance and positive margins against all prior vetoes.

Use the [3D-HST release](https://archive.stsci.edu/hlsp/3dhst)
as the sole candidate catalogue family to avoid duplicating
CANDELS observations. Use all passing fields. Compare the
available photometry with the [COSMOS cuts](../../configs/p3b_cosmos_inventory_v2.yaml).
Propose one catalogue identity check, including aliases, physical
grouping and safeguards against unresolved coverage. Keep all
membership empty until a separate approved ingest and validation.
Stop if insufficient. No training, new data transfer or image reads.
