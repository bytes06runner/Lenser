# D-469 · Can Gaia check the Refsdal acquisition independently?

[Decision](../research/P6_D469.md) · [Locked protocol](../research/P6_D469_protocol.md) · [Review](../audits/P6_D469_review.md) · [Inputs and results](../../results/p6/s3_refsdal_registration_v1.json) · [OB2](P6_refsdal_ob2.md)

ESA/Gaia/DPAC · gaiadr3.gaia_source at J2016.0 TCB. Radius 144″ around the last numeric CRVAL. ESA and GAVO returned the same 14 source IDs, 10 with measured motion. Counted once. Retained CSV payloads total 2,880 bytes.

## Nominal projections

- Frame 1 `XSHOO.2015-06-15T23:24:41.356`, midpoint 2015-06-15T23:24:43.856 UTC, 562 × 528 pixels, z_prime (PS12). Padded footprint radius bound 96.04″ about query centre.
- Frame 2 `XSHOO.2015-06-15T23:25:10.476`, midpoint 2015-06-15T23:25:12.976 UTC, 562 × 528 pixels, z_prime (PS12). Padded footprint radius bound 88.62″ about query centre.

| Added per edge | All in frames 1 / 2 | All common | With motion 1 / 2 | Common with motion | Enclosing triples in both | Disjoint fit and check |
|---|---:|---:|---:|---:|---:|---|
| 0″ | 4 / 4 | 4 | 3 / 3 | 3 | 0 | none |
| 10″ | 4 / 5 | 4 | 3 / 4 | 3 | 0 | none |

Required 3 fit stars and 3 different checks surrounding the slit in both frames. The all-source columns include catalogue-epoch positions without measured motion. We propagate only sources with motion. These are potential references before any quality or identity exclusions.

**BLOCKED before pixel access.** The padded geometry fails.

There are enough distinct IDs for a shift and a separate check by count alone. That would leave rotation, scale and spatial variation untested.

## Where the common motion candidates lie

Offsets from the corrected nominal slit pixel in detector pixels, positive toward increasing detector indices. These are predictions.

| Gaia DR3 source | Δx₁ | Δy₁ | Δx₂ | Δy₂ |
|---|---:|---:|---:|---:|
| `4003715637989195008` | +6.84 | -10.97 | +8.13 | -53.05 |
| `4003715702413619584` | +258.27 | +92.45 | +259.56 | +50.38 |
| `4003715706708671360` | +225.26 | -145.43 | +226.55 | -187.51 |

Additional dependence check. At the initial midpoint the nearest common motion candidate to the commanded TEL TARG coordinate is `4003715637989195008` at approximately 0.17″ nominal separation. Excluding it would leave 2. Proximity cannot establish identity. The primary count retains it.
