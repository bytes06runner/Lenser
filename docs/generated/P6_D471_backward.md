# D-471 · Backward arithmetic on fixed inputs

**UNRESOLVED.** The registered direct-sum model leaves discrepancies unexplained. A bias reduction reproduces a local discrepancy. No specific implementation defect is established. The previous readiness failure stands. No new readiness check, training or scientific inference is justified.

[Protocol](../research/P6_D471_backward.md) · [Audit](../audits/P6_D471_backward_review.md) · [Mac](../../results/p6/s3_d471_backward_mac_v1.json) · [Device](../../results/kaggle/p6_s3_d471_backward/v1/results.json) · [Receipt](../../results/p6/s3_d471_backward_v1.json)

Unchanged tolerance 1e-08 + 1e-06 × absolute reference. Cross-device comparisons use CPU as the reference. Discrete choices require equality.

|Registered check|Flagged comparisons|
|---|---:|
|`changed_choices`|0|
|`changed_common_adam`|0|
|`changed_switches`|0|
|`conditional_excess`|60741|
|`copy_failures`|0|
|`objective_pair`|0|
|`reference_failures`|0|

## Cross-device comparisons

Signed differences are GPU minus CPU. Columns count scalar comparisons, including overlapping checks. Sign changes include zero transitions. FP64 columns count each device outside tolerance against the independent reference. Shared local operands use the captured CPU inputs and incoming gradient. Chain uses native gradients. Common optimizer uses the same CPU gradients on both devices.

|Comparison|Elements|Unequal|Sign changes|Outside|CPU vs FP64|GPU vs FP64|
|---|---:|---:|---:|---:|---:|---:|
|Graph forward|38434816|20233466|0|1009911|342581|832845|
|Isolated forward|38133760|8627738|0|368349|73851|324665|
|relu switches|11640832|0|0|0|0|0|
|pool switches|702464|0|0|0|0|0|
|Objective including choices|100402|18769|0|0|0|0|
|Logit derivative|100352|18768|0|0|0|0|
|Activation derivatives|38133760|29164164|50|0|0|0|
|Isolated input derivatives|40843264|14695713|21|0|0|0|
|Parameter derivatives|487009|242707|14420|164|80|82|
|Shared logit derivative|487009|242930|14431|170|80|78|
|Shared local operands|487009|237005|14428|172|78|85|
|chain first|487009|242241|14420|8|8|0|
|chain second|487009|243299|14413|0|0|0|
|chain update|487009|49739|441|1627|339|1649|
|chain weight|487009|49889|0|536|98|499|
|common first|487009|0|0|0|0|0|
|common second|487009|78649|0|0|0|0|
|common update|487009|7797|0|0|64|64|
|common weight|487009|8111|0|0|0|0|

Earliest tensor in graph order, reversed for backpropagation. Weight precedes bias only to select a witness. Each entry gives the selected signed difference at the largest violation in that tensor, or its largest gap if all pass.

|Trace|First unequal|First outside|Flat index outside|Signed gap outside|Tolerance|
|---|---|---|---:|---:|---:|
|Graph forward|truediv (+2.384186e-07)|encoder_0_0|449056|-2.5331974e-07|1.62837023e-07|
|Isolated forward|encoder_0_2 (-2.682209e-07)|encoder_0_2|1024146|-2.68220901e-07|2.47123609e-07|
|relu switches|—|—|—|—|—|
|pool switches|—|—|—|—|—|
|Logit derivative|head (-4.656613e-10)|—|—|—|—|
|Activation derivatives|head (-4.656613e-10)|—|—|—|—|
|Isolated input derivatives|decoder_2_2.input0 (-2.619345e-10)|—|—|—|—|
|Parameter derivatives|head.weight (+6.111804e-09)|head.bias|0|-1.1852535e-06|1.04153579e-08|
|Shared logit derivative|head.weight (+6.344635e-09)|head.bias|0|-1.18478783e-06|1.04153579e-08|
|Shared local operands|head.weight (+4.656613e-09)|head.bias|0|-1.18478783e-06|1.04153579e-08|
|chain first|head.weight (+6.111804e-10)|head.bias|0|-1.1852535e-07|1.00415358e-08|
|chain second|head.weight (-2.708944e-14)|—|—|—|—|
|chain update|decoder_2_2.weight (+1.788139e-07)|decoder_2_2.weight|1380|+1.78813934e-07|1.02885126e-08|
|chain weight|decoder_2_2.weight (+1.788139e-07)|decoder_2_2.weight|1380|+1.78813934e-07|4.23407389e-08|
|common first|—|—|—|—|—|
|common second|head.weight (-5.551115e-17)|—|—|—|—|
|common update|decoder_2_2.weight (+7.450581e-09)|—|—|—|—|
|common weight|decoder_2_2.weight (+7.450581e-09)|—|—|—|—|

## First parameter breach · head.bias at index 0

Each sum contains 100352 binary32 terms. The accurate sums agree with an independent integer accumulation rounded to binary64. The last columns are illustrative sequential FP32 sums in flat and reverse order.

|Operands|Observed|Accurate sum|Observed − sum|Absolute sum|Flat|Reverse|
|---|---:|---:|---:|---:|---:|---:|
|CPU|0.0004153579066042|0.0004141605122641|1.197394340124e-06|0.8660564091651|0.0004153579066042|0.0004153754271101|
|GPU|0.0004141726531088|0.0004141605922996|1.206080924021e-08|0.8660564146003|0.0004153434711043|0.0004153773188591|
|Shared CPU|0.0004153579066042|0.0004141605122641|1.197394340124e-06|0.8660564091651|0.0004153579066042|0.0004153754271101|
|Shared GPU|0.0004141731187701|0.0004141605122641|1.260650606127e-08|0.8660564091651|0.0004153579066042|0.0004153754271101|

Native gap -1.1852534954e-06 = operand effect +8.0035533756e-11 + local reduction effect -1.1853335309e-06. Shared-operand gap -1.1847878341e-06. Native signed steps are -0.000299990177155 on CPU and -0.000299990177155 on GPU. Agreement with a sequential sum cannot establish a library's internal reduction order.

The largest native update difference occurs at decoder_1_2.weight[5443]. Initial weight -0.03141367435, full FP64 gradient -1.004207808e-09. Native gradients -9.720393379e-10 and -1.103103386e-09, observed steps +2.657994628e-05 and +2.980977297e-05. The first-step formula applied to the native gradients predicts a gap of +3.227550855e-06 against +3.229826689e-06 measured.

## Conditional error model

All nonzero excess counts appear below. Some entries test the same derivatives on native and shared operands. Incoming names the tensor receiving the gradient. The ratios compare with the model for direct products and sums. The actual cuDNN algorithm and reduction order are unknown. Counts overlap and differ from parity failures.

|Path|Terms|Excess|Max error / model bound|
|---|---:|---:|---:|
|`layers.cat.incoming.cuda.roundoff`|576|19|1.9819379|
|`layers.cat_1.incoming.cuda.roundoff`|288|547|5.8151159|
|`layers.cat_2.incoming.cuda.roundoff`|144|12684|74.682822|
|`layers.decoder_0_0.common.input0.roundoff.cuda`|576|14|1.9842133|
|`layers.decoder_0_0.common.weight.roundoff.cuda`|6272|1732|1.7344703e+21|
|`layers.decoder_0_0.own.cuda.weight.roundoff`|6272|1735|7.708757e+20|
|`layers.decoder_0_1.incoming.cuda.roundoff`|576|38|2.5251624|
|`layers.decoder_0_2.common.input0.roundoff.cuda`|576|21|2.1836777|
|`layers.decoder_0_2.common.weight.roundoff.cuda`|6272|478|2.2674586e+21|
|`layers.decoder_0_2.own.cuda.weight.roundoff`|6272|474|1.7088748e+21|
|`layers.decoder_1_0.common.input0.roundoff.cuda`|288|529|3.6676964|
|`layers.decoder_1_0.common.weight.roundoff.cuda`|25088|543|2.7104339e+19|
|`layers.decoder_1_0.own.cuda.weight.roundoff`|25088|547|2.1081153e+19|
|`layers.decoder_1_2.common.weight.roundoff.cuda`|25088|62|4.8185492e+19|
|`layers.decoder_1_2.own.cuda.weight.roundoff`|25088|60|3.6139119e+19|
|`layers.decoder_2_0.common.input0.roundoff.cuda`|144|12597|80.48514|
|`layers.decoder_2_1.incoming.cuda.roundoff`|144|182|2.2679559|
|`layers.decoder_2_2.common.input0.roundoff.cuda`|144|164|2.2680313|
|`layers.encoder_0_1.incoming.cuda.roundoff`|144|2236|5.1613688|
|`layers.encoder_0_2.common.input0.roundoff.cuda`|144|2218|4.5860233|
|`layers.encoder_1_0.common.weight.roundoff.cuda`|25088|60|6.264114e+20|
|`layers.encoder_1_0.own.cuda.weight.roundoff`|25088|61|8.1915337e+20|
|`layers.encoder_1_2.common.weight.roundoff.cuda`|25088|383|1.1805446e+21|
|`layers.encoder_1_2.own.cuda.weight.roundoff`|25088|365|1.6864922e+21|
|`layers.encoder_2_0.common.weight.roundoff.cuda`|6272|977|4.5168498e+19|
|`layers.encoder_2_0.own.cuda.weight.roundoff`|6272|979|3.0112332e+19|
|`layers.encoder_2_2.common.weight.roundoff.cuda`|6272|1823|1.2376168e+21|
|`layers.encoder_2_2.own.cuda.weight.roundoff`|6272|1830|8.6874078e+20|
|`layers.encoder_3_0.common.weight.roundoff.cuda`|1568|3288|2.1670515e+21|
|`layers.encoder_3_0.own.cuda.weight.roundoff`|1568|3288|2.6967753e+21|
|`layers.encoder_3_1.incoming.cuda.roundoff`|1152|1|1.03228|
|`layers.encoder_3_2.common.weight.roundoff.cuda`|1568|5401|2.6004618e+21|
|`layers.encoder_3_2.own.cuda.weight.roundoff`|1568|5405|2.6004618e+21|

## Layer trace

Outside the original CPU/GPU tolerance by layer. Local means identical operands. A dash means that derivative was absent.

|Layer|Kind|Forward|Local forward|Output derivative|Weight|Bias|Local weight|Local bias|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|encoder_0_0|conv|23974|0|0|0|0|0|0|
|encoder_0_1|relu|11769|0|0|—|—|—|—|
|encoder_0_2|conv|69034|53723|0|0|0|0|0|
|encoder_0_3|relu|35487|0|0|—|—|—|—|
|max_pool2d|pool|6873|0|0|—|—|—|—|
|encoder_1_0|conv|72563|34747|0|0|0|0|0|
|encoder_1_1|relu|39656|0|0|—|—|—|—|
|encoder_1_2|conv|72071|20695|0|0|0|0|0|
|encoder_1_3|relu|31960|0|0|—|—|—|—|
|max_pool2d_1|pool|12465|0|0|—|—|—|—|
|encoder_2_0|conv|10979|1298|0|0|0|0|0|
|encoder_2_1|relu|6393|0|0|—|—|—|—|
|encoder_2_2|conv|11005|6989|0|0|0|0|0|
|encoder_2_3|relu|5582|0|0|—|—|—|—|
|max_pool2d_2|pool|1718|0|0|—|—|—|—|
|encoder_3_0|conv|2803|2128|0|0|0|0|0|
|encoder_3_1|relu|1564|0|0|—|—|—|—|
|encoder_3_2|conv|3138|2447|0|0|0|0|0|
|encoder_3_3|relu|1802|0|0|—|—|—|—|
|interpolate|up|2464|0|0|—|—|—|—|
|cat|cat|8046|0|0|—|—|—|—|
|decoder_0_0|conv|1669|1287|0|0|0|0|0|
|decoder_0_1|relu|857|0|0|—|—|—|—|
|decoder_0_2|conv|285|168|0|0|0|0|0|
|decoder_0_3|relu|120|0|0|—|—|—|—|
|interpolate_1|up|86|0|0|—|—|—|—|
|cat_1|cat|32046|0|0|—|—|—|—|
|decoder_1_0|conv|14369|7903|0|0|0|0|0|
|decoder_1_1|relu|8952|0|0|—|—|—|—|
|decoder_1_2|conv|4816|1583|0|0|0|0|0|
|decoder_1_3|relu|1931|0|0|—|—|—|—|
|interpolate_2|up|595|0|0|—|—|—|—|
|cat_2|cat|36082|0|0|—|—|—|—|
|decoder_2_0|conv|258153|231946|0|93|3|103|3|
|decoder_2_1|relu|123653|0|0|—|—|—|—|
|decoder_2_2|conv|55018|3434|0|55|12|53|12|
|decoder_2_3|relu|29962|0|0|—|—|—|—|
|head|conv|9971|1|0|0|1|0|1|

Skip additions compared with double-precision sums of both incoming contributions.

|Junction|Device|Outside|Max absolute error|Conditional excess|
|---|---|---:|---:|---:|
|encoder_0_3|cpu|0|6.4233063e-12|0|
|encoder_0_3|cuda|0|5.6843419e-12|0|
|encoder_1_3|cpu|0|6.6080474e-13|0|
|encoder_1_3|cuda|0|7.8159701e-13|0|
|encoder_2_3|cpu|0|7.1054274e-14|0|
|encoder_2_3|cuda|0|8.5265128e-14|0|

## Execution and reservations

Registered `219d8411c06641fb9ff3e884adc2a4eee9b70f01`, isolated source `c9bcc4a072252f63acb5ecc41376e3a6a0e17e40`, 24 files. Returned launcher SHA-256 `f5426c8d33396d19aac0aa3133972dcb95fcd81a5052e68d4c172570ba31d4cd`. Device receipt `14445aa535d118f606c3357e3e6bf916228ea63e004bcac46067776a6065068b`. Mac receipt `f354ef5d3f86f10616e050114c1733297a4c62cb625de598bc10704248a8a481`.

Mac control · Torch 2.15.0, seed 2213116883, 2 pairs, 1.518 s after imports, 0 integrity or envelope flags. This control uses different inputs and a different build.

Private srijeetbanerjee/lenser-d471-backward-v1 version 1 · seed 1364901416, 16 pairs. Torch 2.11.0+cu130 at `70d99e998b4955e0049d13a98d77ae1b14db1f45`, CUDA 13.0, cuDNN 92700. Recorded convolution dispatch ['_ConvBackend.Mkldnn'] and ['_ConvBackend.Cudnn'].

From issuance, first running poll 4.777 s (queue ceiling 300 s), launcher start 7.054 s, first completion poll 124.847 s. Launcher 100.627 s, including setup through install 25.592 s. Probe after imports 63.570 s, CPU process 62.819 s. Poll times are observations.

Allocated 2 × Tesla T4, active 1, CPU threads 1, peak Torch allocation 331719168 B, peak RSS 3989094400 B, largest sampled scratch 705683816 B.

Charge the full 900 s reservation · 0.50 T4-hours and 0.25 CPU wall hours. After [readiness](P6_D471_readiness.md) and this diagnostic, 4.00 T4-hours and 9.50 CPU wall hours remain in the original limits. This grants no permission to use them.
