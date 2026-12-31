# D-471 · Offline closure

Evidence at `182a9586da8270ba3d5122b8a747d117fab97b11`. [Inputs](../../configs/p6_s3_d471_close_v1.yaml) · [Record](../../results/p6/s3_d471_close_v1.json) · [Reader](../../scripts/s3_d471_close.py) · [Interpretation](../research/P6_D471_close.md) · [Review](../audits/P6_D471_close_review.md)

## Identical supplied gradients

|Kaggle comparison|Elements|CPU outside|GPU outside|Device pair outside|Unequal between devices|
|---|---:|---:|---:|---:|---:|
|first|487,009|0|0|0|0|
|second|487,009|0|0|0|78,649|
|update|487,009|64|64|0|7,797|
|weight|487,009|0|0|0|8,111|

The older readiness batch stays closed. Its separate parity misses were 11 exp_avg, 308 gradients, 638 update, 185 weights.

The following are the saved worst coordinates of affected tensors. The count is for the entire tensor. Errors are in units of 10⁻⁹. Nearest means round the ideal updated weight once and difference it against the old weight. Hex strings are inferred FP32 bit patterns.

|Control|Tensor and index|Count|Initial|Gradient|Signed error|Decay contribution|Best absolute error|Allowed|Nearest passes|Staged reproduces|
|---|---|---:|---|---|---:|---:|---:|---:|---|---|
|kaggle|`encoder_0_0.bias[12]`|2|`be0bf110`|`3931b499`|+17.8244|+10.8013|2.9233|10.3000|True|True|
|kaggle|`encoder_0_0.weight[114]`|57|`be8bbcde`|`37904638`|+35.9223|+21.6146|6.1200|10.2998|True|True|
|kaggle|`head.weight[12]`|5|`be12be64`|`324ec62e`|+15.5784|+10.6020|0.6772|10.1639|True|True|
|mac|`encoder_0_0.bias[14]`|3|`be8f5626`|`3957662e`|+16.6231|+21.4037|13.1792|10.3000|False|True|
|mac|`encoder_0_0.weight[30]`|55|`3e8293da`|`3905ea27`|-35.8172|-22.1513|6.0148|10.3000|True|True|
|mac|`head.weight[3]`|4|`be2c2c34`|`bace2950`|+16.8427|+9.8570|1.9415|10.3000|True|True|

- kaggle cpu · 64 violations, 3 retained failing extrema, 61 without individual records. Staged arithmetic reproduced 30/30 extrema. Maximum staged gap 0 FP32 weight spacings.
- kaggle cuda · 64 violations, 3 retained failing extrema, 61 without individual records. Staged arithmetic reproduced 25/30 extrema. Maximum staged gap 1 FP32 weight spacings. Unmatched `decoder_0_0.weight[107510]`, `decoder_0_2.weight[12961]`, `decoder_1_0.weight[15212]`, `encoder_2_0.weight[7295]`, `encoder_2_2.weight[15459]`.
- mac cpu · 62 violations, 3 retained failing extrema, 59 without individual records. Staged arithmetic reproduced 30/30 extrema. Maximum staged gap 0 FP32 weight spacings.

Maximum number of CPU/GPU update differences in any affected Kaggle array 1. With equal failure counts per array and the same reference, the failing sets coincide. The Mac control is separate.

Learning rate 0.0003, decay 0.0001, rounded decay multiplier 0.99999994039535522. Initial lattice spacing 2⁻24. Inverse enclosure uses 32 binary64 unit roundoffs times rate × (1 + |weight × decay|). Unchanged tolerance 1e-08 + 1e-06 × |reference|.

## Workload and timing

Batch 32, 40,960 updates and 81,920 reverse passes. 487,009 parameters, 19,947,888,640 scalar updates. Logical staged optimizer traffic 1.676 TB before verification.

|Layer|Side|In → out|Forward or filter products|Input-gradient products|Padded filter leaves|
|---|---:|---:|---:|---:|---:|
|`encoder_0_0`|56|1 → 16|14,450,688|0|18,874,368|
|`encoder_0_2`|56|16 → 16|231,211,008|231,211,008|301,989,888|
|`encoder_1_0`|28|16 → 32|115,605,504|115,605,504|150,994,944|
|`encoder_1_2`|28|32 → 32|231,211,008|231,211,008|301,989,888|
|`encoder_2_0`|14|32 → 64|115,605,504|115,605,504|150,994,944|
|`encoder_2_2`|14|64 → 64|231,211,008|231,211,008|301,989,888|
|`encoder_3_0`|7|64 → 128|115,605,504|115,605,504|150,994,944|
|`encoder_3_2`|7|128 → 128|231,211,008|231,211,008|301,989,888|
|`decoder_0_0`|14|192 → 64|693,633,024|693,633,024|905,969,664|
|`decoder_0_2`|14|64 → 64|231,211,008|231,211,008|301,989,888|
|`decoder_1_0`|28|96 → 32|693,633,024|693,633,024|905,969,664|
|`decoder_1_2`|28|32 → 32|231,211,008|231,211,008|301,989,888|
|`decoder_2_0`|56|48 → 16|693,633,024|693,633,024|905,969,664|
|`decoder_2_2`|56|16 → 16|231,211,008|231,211,008|301,989,888|
|`head`|56|16 → 1|1,605,632|1,605,632|2,097,152|

Filter counts above the registered launcher's destination limit occur in `encoder_3_0`, `encoder_3_2`, `decoder_0_0`.

|All fits|Direct products|Padded leaves|Seconds if leaf throughput transfers|
|---|---:|---:|---:|
|db|0|1,256,277,934,080|25.91|
|dw|332,779,434,803,200|434,650,690,355,200|8,963.06|
|dx|331,595,634,442,240|589,401,046,384,640|12,154.21|
|forward|166,389,717,401,600|245,243,974,778,880|5,057.25|
|Total|830,764,786,647,040|1,270,551,989,452,800|26,200.41|

[Measured](P6_D471_dw2.md) block 597,832,235 ns / 32 = 18.682257344 ms/call. Conditional anchor cost 1,530.451 s. The separately synchronized correctness calls averaged 34.731 ms, equivalent to 2,845.192 s at that pace. The registered timing is unchanged.

Uniform direct rate 37.1279 Gproducts/s gives 8,963.06 s for all filter gradients alone and 22,375.75 s for all convolutions. At 10× that rate for only the remaining direct products, total 3,614.98 s before biases, checks and optimizer. These are scaling scenarios. Only the anchor has been measured.

## Joint scheduling

After all prior debits 3.00 T4-hours and 9.00 CPU wall hours remain. Reserve 1 T4-hour outside learning including a possible 900 s verification session, and 2 CPU hours for creation and checks. Learned evaluation 5,632 image-model calls (714,955,816,960 direct products). Protected 1,408 images and 788,480 template scores per pass. No overlap credit.

|Cards|Training s|Remaining s after anchor|Other direct rate needed ×|Other leaf rate needed ×|Other direct × with overhead|Other leaf × with overhead|Direct × at slower anchor only|Reserve wall s after verification|Protected s/image at full spend|With replay|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|1|7200|5669.549|3.677|4.351|3.873|4.583|4.787|2700|10.22727|5.11364|
|2|3600|2069.549|10.072|11.920|11.692|13.838|27.617|900|14.06250|7.03125|

Assumptions per update for sensitivity only · 2 ms optimizer (81.92 s per pass), 5 ms other work (204.80 s). Fast remainder assumes 10× the anchor leaf rate for all unmeasured training trees and learned inference. The slow-anchor column changes only the measured operation's time and allows zero overhead. Inference is included in the reserve and charged again only for excess.

|Cards|Scaling|Passes|Protected s/image|Train s|Learned inference s|T4 h|CPU wall h|Fits on assumptions|
|---:|---|---:|---:|---:|---:|---:|---:|---|
|1|same leaf rate|1|10|26,487.13|21.73|8.358|14.269|False|
|1|same leaf rate|1|15|26,487.13|21.73|8.358|16.224|False|
|1|fast remainder|1|10|4,284.17|2.17|2.190|8.101|True|
|1|fast remainder|1|15|4,284.17|2.17|2.190|10.057|False|
|1|fast with replay|2|10|8,568.33|4.35|3.380|13.202|False|
|1|fast with replay|2|15|8,568.33|4.35|3.380|17.113|False|
|2|same leaf rate|1|10|26,487.13|21.73|15.715|13.769|False|
|2|same leaf rate|1|15|26,487.13|21.73|15.715|15.724|False|
|2|fast remainder|1|10|4,284.17|2.17|3.380|7.601|False|
|2|fast remainder|1|15|4,284.17|2.17|3.380|9.557|False|
|2|fast with replay|2|10|8,568.33|4.35|5.760|12.702|False|
|2|fast with replay|2|15|8,568.33|4.35|5.760|16.613|False|

No scenario certifies throughput. Neither protected fits nor the full graph have a validated upper cost. No readiness or training release.

## Proposed D-472

Unpriced design · 24 channels, 25 coefficients per learner, 8,192 pairs, 51,380,224 pixel rows, up to 2,293,760 contrast rows per penalty term before masking. Explicit QR contrast rows per learner · Disk 0, Rival 2,293,760, Paired and Swapped each 4,587,520 before masking. Each fit also needs the pixel rows and 24 ridge rows. Materialized FP64 features 9.865 GB. Stream them. With 3600 CPU seconds provisionally set aside for fitting and inference plus the existing CPU reserve and no GPU session, at most 15.341 effective wall s per protected image before any replay.

Preserve 6 arms, 128 smooth calibration groups, ranks 4/25, 640 screen groups, 0.10 alarm cap and 0.3 arcsec tolerance. At most 41 smooth alarms per arm. At least 161 located and 360 positive lifts for the candidate, and 96 net wins per rival on each gain. 46 tails × 0.001 = 0.046. All original confidence bounds, adverse comparisons, failure and transfer rules still apply.
