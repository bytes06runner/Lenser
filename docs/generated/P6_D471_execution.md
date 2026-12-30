# D-471 · Archived convolution evidence and planning limits

Base `bd9fb7c64f08bbcf4cb5d5cf3cb847b1b596ec3c`. [Readiness](P6_D471_readiness.md) · [Backward trace](P6_D471_backward.md) · [Method](../research/P6_D471_execution.md) · [Reader](../../scripts/s3_d471_plan_evidence.py)

* Readiness · Tesla T4, Torch 2.11.0+cu130, build CUDA 13.0, cuDNN code 92700, Torch revision `unrecorded`, image `gcr.io/kaggle-private-byod/python@sha256:fc720c15545eb096a510e1f085b17fc118387a007599424d953a4f327b71cacf`.
* Backward · Tesla T4, Torch 2.11.0+cu130, build CUDA 13.0, cuDNN code 92700, Torch revision `70d99e998b4955e0049d13a98d77ae1b14db1f45`, image `gcr.io/kaggle-private-byod/python@sha256:fc720c15545eb096a510e1f085b17fc118387a007599424d953a4f327b71cacf`.

33 of 88 derivative rows have CUDA conditional excesses (60,741 overlapping element checks across 17 layer and derivative combinations). 0 of those rows also fail CPU/GPU tolerance and 0 fail local GPU/FP64 tolerance. At 28 of the flagged rows, even a conservative lower bound rules out the displayed local error index as a conditional violation under the direct FP64 reference assumptions. This test alone cannot classify the remaining indices.

Rows with a conditional excess or cross-device failure. dX native uses the unique receiving edge. Pair counts compare CPU and GPU. The index and signed error are local CUDA versus FP64. The maximum ratio can occur elsewhere.

|Layer|Derivative|Operands|Pair outside|CPU vs FP64 outside|GPU vs FP64 outside|CUDA excess|Peak ratio|Local flat index|Signed error|Index excluded?|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
|head|db|shared|1|1|1|0|1.202213e-06|0|+1.2606506e-08|n/a|
|head|db|native|1|1|1|0|1.150173e-06|0|+1.2060809e-08|n/a|
|decoder_2_2|dX|shared|0|0|0|164|2.268031|501070|+1.0461977e-10|yes|
|decoder_2_2|dX|native|0|0|0|182|2.267956|779779|-1.2360859e-10|yes|
|decoder_2_2|dW|shared|53|51|0|0|3.135064e-05|1672|-4.532244e-09|n/a|
|decoder_2_2|dW|native|55|51|0|0|3.136476e-05|1672|-4.5811448e-09|n/a|
|decoder_2_2|db|shared|12|12|0|0|3.927031e-06|4|+3.3374477e-09|n/a|
|decoder_2_2|db|native|12|12|0|0|2.180789e-06|4|+3.4126515e-09|n/a|
|decoder_2_0|dX|shared|0|0|0|12597|80.48514|1871100|+2.9756761e-10|yes|
|decoder_2_0|dX|native|0|0|0|12684|74.68282|2407136|+4.1308171e-10|unknown|
|decoder_2_0|dW|shared|103|11|84|0|0.06748119|3744|-4.4361632e-08|n/a|
|decoder_2_0|dW|native|93|11|83|0|0.05646284|3744|-4.6061863e-08|n/a|
|decoder_2_0|db|shared|3|3|0|0|2.769264e-06|10|-6.5793337e-10|n/a|
|decoder_2_0|db|native|3|3|0|0|2.559095e-06|9|+1.305782e-09|n/a|
|decoder_1_2|dW|shared|0|0|0|62|4.818549e+19|6948|-2.0517334e-10|yes|
|decoder_1_2|dW|native|0|0|0|60|3.613912e+19|7362|-2.4869551e-10|yes|
|decoder_1_0|dX|shared|0|0|0|529|3.667696|977324|-8.7670632e-11|yes|
|decoder_1_0|dX|native|0|0|0|547|5.815116|43472|-7.5498368e-11|unknown|
|decoder_1_0|dW|shared|0|0|0|543|2.710434e+19|22457|+2.5733113e-11|yes|
|decoder_1_0|dW|native|0|0|0|547|2.108115e+19|22463|+2.8013799e-11|yes|
|decoder_0_2|dX|shared|0|0|0|21|2.183678|123404|-3.3047028e-11|unknown|
|decoder_0_2|dX|native|0|0|0|38|2.525162|186068|+3.2173982e-11|yes|
|decoder_0_2|dW|shared|0|0|0|478|2.267459e+21|13807|-1.0653454e-11|yes|
|decoder_0_2|dW|native|0|0|0|474|1.708875e+21|13808|-1.4978957e-11|yes|
|decoder_0_0|dX|shared|0|0|0|14|1.984213|159268|-8.7249352e-12|yes|
|decoder_0_0|dX|native|0|0|0|19|1.981938|477964|+1.0721258e-11|unknown|
|decoder_0_0|dW|shared|0|0|0|1732|1.73447e+21|79004|-1.5387441e-11|yes|
|decoder_0_0|dW|native|0|0|0|1735|7.708757e+20|68634|-1.1034141e-11|yes|
|encoder_3_2|dX|native|0|0|0|1|1.03228|92904|-4.3240375e-12|unknown|
|encoder_3_2|dW|shared|0|0|0|5401|2.600462e+21|68040|+3.6316044e-12|yes|
|encoder_3_2|dW|native|0|0|0|5405|2.600462e+21|68040|+3.4028716e-12|yes|
|encoder_3_0|dW|shared|0|0|0|3288|2.167052e+21|70119|-1.5303692e-12|yes|
|encoder_3_0|dW|native|0|0|0|3288|2.696775e+21|48809|+1.3772508e-12|yes|
|encoder_2_2|dW|shared|0|0|0|1823|1.237617e+21|4743|+4.4339536e-12|yes|
|encoder_2_2|dW|native|0|0|0|1830|8.687408e+20|10926|-4.0858616e-12|yes|
|encoder_2_0|dW|shared|0|0|0|977|4.51685e+19|9937|+4.3870118e-13|yes|
|encoder_2_0|dW|native|0|0|0|979|3.011233e+19|15699|-4.9666555e-13|yes|
|encoder_1_2|dW|shared|0|0|0|383|1.180545e+21|1386|-3.6392726e-10|yes|
|encoder_1_2|dW|native|0|0|0|365|1.686492e+21|9|-3.5767832e-10|yes|
|encoder_1_0|dW|shared|0|0|0|60|6.264114e+20|9|+3.9252079e-10|yes|
|encoder_1_0|dW|native|0|0|0|61|8.191534e+20|9|+3.6167527e-10|yes|
|encoder_0_2|dX|shared|0|0|0|2218|4.586023|641732|-7.2693496e-12|yes|
|encoder_0_2|dX|native|0|0|0|2236|5.161369|789132|+8.1518853e-12|yes|

Each device uses its corresponding local reference. Exclusion concerns only the conditional test. Rows overlap. Disjoint flags by row cannot exclude effects propagating to other layers.

## Prospective arithmetic only

Proposed caps from the pinned policy · 900 s including setup, 300 s queue ceiling, 1 CPU worker, 1 active of at most 2 allocated T4s, 4 GB scratch. No authorization.

Target decoder_2_2, batch 32, channels in and out 16, square width 56. Integer absolute-sum ceilings for dX, dW, db are 9,280,656, 12,644,352, 6,322,176. All below 16,777,216. No inputs were generated.

Direct dense arithmetic including padded taps. Forward 4,062,248,960 multiplies per batch, reverse 8,110,047,232. For 40,960 learned steps including auxiliary passes, 830,764,786,647,040 convolution multiplies plus the corresponding additions. Excludes all other work, storage and overhead.

Planning allowance outside training 1 T4-hour, outside Guarded 2 CPU wall hours. Guarded denominator 1408 image fits before any repeats. Use original caps and full reservation charges.

|Case|T4-hours left|CPU wall hours left|Allocated T4s|Max ms/step after allowance|Required direct Gmult/s|Standalone CPU s/image|Joint CPU s/image|
|---|---:|---:|---:|---:|---:|---:|---:|
|Current|4.00|9.50|1|263.6719|76.92|19.1761|8.9489|
|Current|4.00|9.50|2|131.8359|153.85|19.1761|14.0625|
|If approved and fully charged|3.50|9.25|1|219.7266|92.31|18.5369|9.5881|
|If approved and fully charged|3.50|9.25|2|109.8633|184.61|18.5369|14.0625|

One active GPU even when two are allocated. Standalone is a marginal ceiling ignoring GPU sessions. Joint deducts the entire remaining GPU allocation at that card count from CPU wall time as well. No overlap credit. Any unbudgeted overhead or replay cuts the rates available. These are planning constraints, not timings or approval.
