# D-407 · Do false peaks repeat with new exterior noise?

[Protocol](../research/P6_arc_exterior_repeat.md) · [First batch](../../results/p6/s3_arc_exterior_repeat_v1_0.json) · [Second batch](../../results/p6/s3_arc_exterior_repeat_v1_1.json) · [Full grid](P6_arc_exterior_repeat.csv)

O is the original exposure pair. A and B are fresh independent pairs for the same selected simulations. Hidden light is clean throughout. For a cell like AO the first letter chooses the prediction, the second the filter including its pattern and covariance. NN and CC are the D-404 endpoint recipes.

The archive config inherits ancestor fields including D-406 draws and stream. Only the noise registry and per-record stream keys specify new realizations. These disks overlap on the same galaxies. A positive peak is not a calibrated detection.


## Full refit repeatability

Same requires identical unique positive leaders. Lost and new count transitions to and from no positive peak. Empty means neither map had a positive peak. Order compares every pair of signed trial values before clipping. No trial counts are treated as independent observations.

Group | Scene | End | Change | Disks | Same | Moved | Lost | New | Empty | Tie | Positive order
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
All | control | NN | AB | 8 | 2 | 3 | 1 | 1 | 1 | 0 | 8/8
All | control | NN | OA | 8 | 2 | 4 | 1 | 0 | 1 | 0 | 8/8
All | control | NN | OB | 8 | 3 | 3 | 1 | 0 | 1 | 0 | 8/8
All | control | CC | AB | 8 | 3 | 3 | 1 | 0 | 1 | 0 | 8/8
All | control | CC | OA | 8 | 2 | 5 | 0 | 0 | 1 | 0 | 8/8
All | control | CC | OB | 8 | 3 | 3 | 1 | 0 | 1 | 0 | 8/8
All | injected | NN | AB | 8 | 3 | 3 | 1 | 0 | 1 | 0 | 8/8
All | injected | NN | OA | 8 | 3 | 4 | 0 | 0 | 1 | 0 | 7/8
All | injected | NN | OB | 8 | 2 | 4 | 1 | 0 | 1 | 0 | 8/8
All | injected | CC | AB | 8 | 3 | 3 | 1 | 0 | 1 | 0 | 8/8
All | injected | CC | OA | 8 | 4 | 3 | 0 | 0 | 1 | 0 | 8/8
All | injected | CC | OB | 8 | 1 | 5 | 1 | 0 | 1 | 0 | 8/8
Nearby | control | NN | AB | 3 | 1 | 2 | 0 | 0 | 0 | 0 | 3/3
Nearby | control | NN | OA | 3 | 0 | 3 | 0 | 0 | 0 | 0 | 3/3
Nearby | control | NN | OB | 3 | 1 | 2 | 0 | 0 | 0 | 0 | 3/3
Nearby | control | CC | AB | 3 | 1 | 2 | 0 | 0 | 0 | 0 | 3/3
Nearby | control | CC | OA | 3 | 1 | 2 | 0 | 0 | 0 | 0 | 3/3
Nearby | control | CC | OB | 3 | 2 | 1 | 0 | 0 | 0 | 0 | 3/3
Nearby | injected | NN | AB | 3 | 0 | 3 | 0 | 0 | 0 | 0 | 3/3
Nearby | injected | NN | OA | 3 | 0 | 3 | 0 | 0 | 0 | 0 | 2/3
Nearby | injected | NN | OB | 3 | 0 | 3 | 0 | 0 | 0 | 0 | 3/3
Nearby | injected | CC | AB | 3 | 1 | 2 | 0 | 0 | 0 | 0 | 3/3
Nearby | injected | CC | OA | 3 | 1 | 2 | 0 | 0 | 0 | 0 | 3/3
Nearby | injected | CC | OB | 3 | 0 | 3 | 0 | 0 | 0 | 0 | 3/3

## Signal safeguards

The nearest injected trial must be positive and uniquely first for a win. Paired change is injection minus control at the same trial. Original control leaders are protected here only as diagnostic anchors. The last column counts positive control disks regardless of original status.

Group | End | Cell | Positive nearest | Nearest wins | Positive paired change | Retained original control leader | Positive control disks
--- | --- | --- | --- | --- | --- | --- | ---
All | NN | OO | 3/8 | 0/8 | 5/8 | 7/7 | 7/8
All | NN | OA | 3/8 | 0/8 | 5/8 | 5/7 | 7/8
All | NN | OB | 5/8 | 0/8 | 4/8 | 4/7 | 6/8
All | NN | AO | 4/8 | 0/8 | 6/8 | 4/7 | 6/8
All | NN | AA | 4/8 | 0/8 | 5/8 | 2/7 | 6/8
All | NN | AB | 2/8 | 0/8 | 4/8 | 3/7 | 7/8
All | NN | BO | 5/8 | 0/8 | 5/8 | 6/7 | 7/8
All | NN | BA | 5/8 | 1/8 | 5/8 | 3/7 | 6/8
All | NN | BB | 2/8 | 0/8 | 4/8 | 3/7 | 6/8
All | CC | OO | 3/8 | 0/8 | 4/8 | 7/7 | 7/8
All | CC | OA | 3/8 | 0/8 | 5/8 | 3/7 | 7/8
All | CC | OB | 4/8 | 0/8 | 4/8 | 4/7 | 6/8
All | CC | AO | 4/8 | 0/8 | 5/8 | 4/7 | 7/8
All | CC | AA | 3/8 | 0/8 | 5/8 | 2/7 | 7/8
All | CC | AB | 3/8 | 0/8 | 5/8 | 2/7 | 6/8
All | CC | BO | 6/8 | 0/8 | 4/8 | 3/7 | 7/8
All | CC | BA | 4/8 | 0/8 | 5/8 | 2/7 | 7/8
All | CC | BB | 4/8 | 0/8 | 5/8 | 3/7 | 6/8
Nearby | NN | OO | 1/3 | 0/3 | 2/3 | 3/3 | 3/3
Nearby | NN | OA | 1/3 | 0/3 | 3/3 | 2/3 | 3/3
Nearby | NN | OB | 3/3 | 0/3 | 3/3 | 1/3 | 2/3
Nearby | NN | AO | 2/3 | 0/3 | 3/3 | 1/3 | 3/3
Nearby | NN | AA | 2/3 | 0/3 | 3/3 | 0/3 | 3/3
Nearby | NN | AB | 1/3 | 0/3 | 3/3 | 0/3 | 3/3
Nearby | NN | BO | 3/3 | 0/3 | 2/3 | 3/3 | 3/3
Nearby | NN | BA | 3/3 | 1/3 | 3/3 | 2/3 | 3/3
Nearby | NN | BB | 1/3 | 0/3 | 3/3 | 1/3 | 3/3
Nearby | CC | OO | 1/3 | 0/3 | 2/3 | 3/3 | 3/3
Nearby | CC | OA | 1/3 | 0/3 | 3/3 | 2/3 | 3/3
Nearby | CC | OB | 2/3 | 0/3 | 3/3 | 2/3 | 3/3
Nearby | CC | AO | 2/3 | 0/3 | 3/3 | 1/3 | 3/3
Nearby | CC | AA | 1/3 | 0/3 | 3/3 | 1/3 | 3/3
Nearby | CC | AB | 1/3 | 0/3 | 3/3 | 1/3 | 3/3
Nearby | CC | BO | 3/3 | 0/3 | 2/3 | 1/3 | 3/3
Nearby | CC | BA | 2/3 | 0/3 | 3/3 | 1/3 | 3/3
Nearby | CC | BB | 1/3 | 0/3 | 3/3 | 2/3 | 3/3

## Prediction versus filter

RMS of signed changes across trial pairs. Contributions average both switch orders before RMS. Aggregate disks within each galaxy and give each galaxy equal weight. Interaction is reported separately.

Group | Scene | End | Change | Galaxy selection | Prediction | Filter | Interaction | Lead
--- | --- | --- | --- | --- | --- | --- | --- | ---
All | control | NN | AB | All | 0.5517544 | 2.508797 | 0.6110442 | filter
All | control | NN | AB | Only 135499 | 0.651566 | 0.5029228 | 0.2738781 | prediction
All | control | NN | AB | Omit 135499 | 0.4943484 | 3.051988 | 0.7228817 | filter
All | control | NN | AB | Only 38709 | 0.3223688 | 3.166136 | 0.4540647 | filter
All | control | NN | AB | Omit 38709 | 0.6361514 | 2.104492 | 0.6759994 | filter
All | control | NN | AB | Only 40818 | 0.6203539 | 2.933401 | 0.9159373 | filter
All | control | NN | AB | Omit 40818 | 0.514033 | 2.266864 | 0.374956 | filter
All | control | NN | OA | All | 0.6810405 | 1.770071 | 0.7444425 | filter
All | control | NN | OA | Only 135499 | 0.6596753 | 0.7395083 | 0.435066 | filter
All | control | NN | OA | Omit 135499 | 0.6914756 | 2.103876 | 0.8582837 | filter
All | control | NN | OA | Only 38709 | 0.3957782 | 1.419825 | 0.810858 | filter
All | control | NN | OA | Omit 38709 | 0.7857507 | 1.9214 | 0.7089053 | filter
All | control | NN | OA | Only 40818 | 0.8942241 | 2.614705 | 0.9032225 | filter
All | control | NN | OA | Omit 40818 | 0.5439723 | 1.131984 | 0.6506816 | filter
All | control | NN | OB | All | 0.4269037 | 2.062869 | 0.4367616 | filter
All | control | NN | OB | Only 135499 | 0.3639908 | 0.9245104 | 0.4661554 | filter
All | control | NN | OB | Omit 135499 | 0.4551104 | 2.440448 | 0.4212964 | filter
All | control | NN | OB | Only 38709 | 0.2479904 | 2.631945 | 0.4994485 | filter
All | control | NN | OB | Omit 38709 | 0.4925653 | 1.708677 | 0.401767 | filter
All | control | NN | OB | Only 40818 | 0.5939291 | 2.232585 | 0.3248578 | filter
All | control | NN | OB | Omit 40818 | 0.311439 | 1.972543 | 0.4830888 | filter
All | control | CC | AB | All | 0.5539963 | 2.573334 | 0.6831464 | filter
All | control | CC | AB | Only 135499 | 0.6521481 | 0.6252846 | 0.2622136 | prediction
All | control | CC | AB | Omit 135499 | 0.4977141 | 3.120509 | 0.8158771 | filter
All | control | CC | AB | Only 38709 | 0.347935 | 2.149604 | 0.3549334 | filter
All | control | CC | AB | Omit 38709 | 0.6323278 | 2.760918 | 0.7981507 | filter
All | control | CC | AB | Only 40818 | 0.6118659 | 3.854135 | 1.097877 | filter
All | control | CC | AB | Omit 40818 | 0.5226642 | 1.583 | 0.3120366 | filter
All | control | CC | OA | All | 0.5867041 | 1.71157 | 0.8657853 | filter
All | control | CC | OA | Only 135499 | 0.6738329 | 1.073239 | 0.4862802 | filter
All | control | CC | OA | Omit 135499 | 0.5378728 | 1.954044 | 1.003066 | filter
All | control | CC | OA | Only 38709 | 0.2161148 | 1.231585 | 0.9117041 | filter
All | control | CC | OA | Omit 38709 | 0.7021251 | 1.906779 | 0.8418873 | filter
All | control | CC | OA | Only 40818 | 0.7293207 | 2.473817 | 1.086775 | filter
All | control | CC | OA | Omit 40818 | 0.500378 | 1.155128 | 0.7306411 | filter
All | control | CC | OB | All | 0.4315357 | 2.0491 | 0.4623078 | filter
All | control | CC | OB | Only 135499 | 0.3702228 | 0.9432764 | 0.4718528 | filter
All | control | CC | OB | Omit 135499 | 0.4591319 | 2.419366 | 0.4574606 | filter
All | control | CC | OB | Only 38709 | 0.2024939 | 2.596296 | 0.5342564 | filter
All | control | CC | OB | Omit 38709 | 0.508756 | 1.711093 | 0.4217556 | filter
All | control | CC | OB | Only 40818 | 0.6169282 | 2.228432 | 0.3648432 | filter
All | control | CC | OB | Omit 40818 | 0.2983863 | 1.953269 | 0.5040213 | filter
All | injected | NN | AB | All | 0.4460121 | 1.609928 | 0.3889962 | filter
All | injected | NN | AB | Only 135499 | 0.4272481 | 0.6353591 | 0.3754949 | filter
All | injected | NN | AB | Omit 135499 | 0.4551041 | 1.919886 | 0.3955741 | filter
All | injected | NN | AB | Only 38709 | 0.3765586 | 2.504459 | 0.4286677 | filter
All | injected | NN | AB | Omit 38709 | 0.4769612 | 0.8669742 | 0.3675582 | filter
All | injected | NN | AB | Only 40818 | 0.5219608 | 1.048622 | 0.3594463 | filter
All | injected | NN | AB | Omit 40818 | 0.4027017 | 1.827019 | 0.4029593 | filter
All | injected | NN | OA | All | 0.5045575 | 1.752323 | 0.5919733 | filter
All | injected | NN | OA | Only 135499 | 0.5487455 | 0.5678248 | 0.3493517 | filter
All | injected | NN | OA | Omit 135499 | 0.4809435 | 2.108255 | 0.6816343 | filter
All | injected | NN | OA | Only 38709 | 0.3956232 | 1.885112 | 0.6049237 | filter
All | injected | NN | OA | Omit 38709 | 0.5510069 | 1.682001 | 0.5853908 | filter
All | injected | NN | OA | Only 40818 | 0.5532591 | 2.309942 | 0.7505452 | filter
All | injected | NN | OA | Omit 40818 | 0.478351 | 1.392134 | 0.4939531 | filter
All | injected | NN | OB | All | 0.5077838 | 1.961149 | 0.9093824 | filter
All | injected | NN | OB | Only 135499 | 0.4614925 | 0.5049298 | 0.7478475 | filter
All | injected | NN | OB | Omit 135499 | 0.5294137 | 2.375223 | 0.9802176 | filter
All | injected | NN | OB | Only 38709 | 0.2813715 | 2.103775 | 1.074595 | filter
All | injected | NN | OB | Omit 38709 | 0.5892211 | 1.885795 | 0.8143019 | filter
All | injected | NN | OB | Only 40818 | 0.6938212 | 2.618682 | 0.8757278 | filter
All | injected | NN | OB | Omit 40818 | 0.3821944 | 1.529841 | 0.925751 | filter
All | injected | CC | AB | All | 0.4627638 | 1.40785 | 0.4310893 | filter
All | injected | CC | AB | Only 135499 | 0.4238458 | 0.611476 | 0.4067672 | filter
All | injected | CC | AB | Omit 135499 | 0.4810436 | 1.669165 | 0.4427496 | filter
All | injected | CC | AB | Only 38709 | 0.3544188 | 2.229661 | 0.3924353 | filter
All | injected | CC | AB | Omit 38709 | 0.5083495 | 0.6981179 | 0.4491706 | filter
All | injected | CC | AB | Only 40818 | 0.5806833 | 0.775135 | 0.4879027 | filter
All | injected | CC | AB | Omit 40818 | 0.3906776 | 1.634823 | 0.3996655 | filter
All | injected | CC | OA | All | 0.44295 | 1.436151 | 0.6578494 | filter
All | injected | CC | OA | Only 135499 | 0.5471382 | 0.7869376 | 0.3801767 | filter
All | injected | CC | OA | Omit 135499 | 0.3802985 | 1.66858 | 0.7595272 | filter
All | injected | CC | OA | Only 38709 | 0.2668881 | 1.221145 | 0.7127124 | filter
All | injected | CC | OA | Omit 38709 | 0.5086181 | 1.532383 | 0.6286249 | filter
All | injected | CC | OA | Only 40818 | 0.4669311 | 2.01919 | 0.8036195 | filter
All | injected | CC | OA | Omit 40818 | 0.4304587 | 1.027245 | 0.57118 | filter
All | injected | CC | OB | All | 0.5530531 | 1.753932 | 0.7228852 | filter
All | injected | CC | OB | Only 135499 | 0.5020006 | 0.5870296 | 0.8167922 | filter
All | injected | CC | OB | Omit 135499 | 0.5768876 | 2.107633 | 0.6710214 | filter
All | injected | CC | OB | Only 38709 | 0.2534161 | 2.250559 | 0.462901 | filter
All | injected | CC | OB | Omit 38709 | 0.6532165 | 1.442883 | 0.8226213 | filter
All | injected | CC | OB | Only 40818 | 0.7754863 | 1.954282 | 0.8284095 | filter
All | injected | CC | OB | Omit 40818 | 0.3976332 | 1.64463 | 0.6638625 | filter
Nearby | control | NN | AB | All | 0.607731 | 0.5754176 | 0.4849031 | prediction
Nearby | control | NN | AB | Only 135499 | 0.7569839 | 0.544055 | 0.2941119 | prediction
Nearby | control | NN | AB | Omit 135499 | 0.4070005 | 0.6051569 | 0.6194838 | filter
Nearby | control | NN | AB | Only 38709 | 0.4070005 | 0.6051569 | 0.6194838 | filter
Nearby | control | NN | AB | Omit 38709 | 0.7569839 | 0.544055 | 0.2941119 | prediction
Nearby | control | NN | OA | All | 0.6815233 | 0.6577108 | 0.9944883 | prediction
Nearby | control | NN | OA | Only 135499 | 0.7779909 | 0.8651227 | 0.5063272 | filter
Nearby | control | NN | OA | Omit 135499 | 0.5689272 | 0.3416573 | 1.312115 | prediction
Nearby | control | NN | OA | Only 38709 | 0.5689272 | 0.3416573 | 1.312115 | prediction
Nearby | control | NN | OA | Omit 38709 | 0.7779909 | 0.8651227 | 0.5063272 | filter
Nearby | control | NN | OB | All | 0.3289238 | 0.9359727 | 0.6772876 | filter
Nearby | control | NN | OB | Only 135499 | 0.3824224 | 1.087232 | 0.5697046 | filter
Nearby | control | NN | OB | Omit 135499 | 0.2648298 | 0.7549947 | 0.7699828 | filter
Nearby | control | NN | OB | Only 38709 | 0.2648298 | 0.7549947 | 0.7699828 | filter
Nearby | control | NN | OB | Omit 38709 | 0.3824224 | 1.087232 | 0.5697046 | filter
Nearby | control | CC | AB | All | 0.6214162 | 0.6589939 | 0.3599044 | filter
Nearby | control | CC | AB | Only 135499 | 0.7708068 | 0.6182257 | 0.2788099 | prediction
Nearby | control | CC | AB | Omit 135499 | 0.4221056 | 0.6973828 | 0.4258256 | filter
Nearby | control | CC | AB | Only 38709 | 0.4221056 | 0.6973828 | 0.4258256 | filter
Nearby | control | CC | AB | Omit 38709 | 0.7708068 | 0.6182257 | 0.2788099 | prediction
Nearby | control | CC | OA | All | 0.5690267 | 0.9080781 | 1.045712 | filter
Nearby | control | CC | OA | Only 135499 | 0.790023 | 1.090842 | 0.5760433 | filter
Nearby | control | CC | OA | Omit 135499 | 0.1531218 | 0.6776988 | 1.362058 | filter
Nearby | control | CC | OA | Only 38709 | 0.1531218 | 0.6776988 | 1.362058 | filter
Nearby | control | CC | OA | Omit 38709 | 0.790023 | 1.090842 | 0.5760433 | filter
Nearby | control | CC | OB | All | 0.3594934 | 0.9065565 | 0.5248706 | filter
Nearby | control | CC | OB | Only 135499 | 0.393632 | 1.122441 | 0.5737266 | filter
Nearby | control | CC | OB | Omit 135499 | 0.3217528 | 0.6195282 | 0.4709736 | filter
Nearby | control | CC | OB | Only 38709 | 0.3217528 | 0.6195282 | 0.4709736 | filter
Nearby | control | CC | OB | Omit 38709 | 0.393632 | 1.122441 | 0.5737266 | filter
Nearby | injected | NN | AB | All | 0.4597218 | 0.7700381 | 0.511875 | filter
Nearby | injected | NN | AB | Only 135499 | 0.4789702 | 0.7167602 | 0.3945667 | filter
Nearby | injected | NN | AB | Omit 135499 | 0.4396315 | 0.8198611 | 0.6069178 | filter
Nearby | injected | NN | AB | Only 38709 | 0.4396315 | 0.8198611 | 0.6069178 | filter
Nearby | injected | NN | AB | Omit 38709 | 0.4789702 | 0.7167602 | 0.3945667 | filter
Nearby | injected | NN | OA | All | 0.5552001 | 0.7657178 | 0.6893816 | filter
Nearby | injected | NN | OA | Only 135499 | 0.6434228 | 0.6450742 | 0.3812592 | filter
Nearby | injected | NN | OA | Omit 135499 | 0.4500015 | 0.8697855 | 0.8972934 | filter
Nearby | injected | NN | OA | Only 38709 | 0.4500015 | 0.8697855 | 0.8972934 | filter
Nearby | injected | NN | OA | Omit 38709 | 0.6434228 | 0.6450742 | 0.3812592 | filter
Nearby | injected | NN | OB | All | 0.4469526 | 0.5791485 | 1.42454 | filter
Nearby | injected | NN | OB | Only 135499 | 0.520686 | 0.5313453 | 0.9078167 | filter
Nearby | injected | NN | OB | Omit 135499 | 0.3583565 | 0.6232963 | 1.79847 | filter
Nearby | injected | NN | OB | Only 38709 | 0.3583565 | 0.6232963 | 1.79847 | filter
Nearby | injected | NN | OB | Omit 38709 | 0.520686 | 0.5313453 | 0.9078167 | filter
Nearby | injected | CC | AB | All | 0.4322607 | 0.7603139 | 0.5409394 | filter
Nearby | injected | CC | AB | Only 135499 | 0.4888177 | 0.6981183 | 0.463994 | filter
Nearby | injected | CC | AB | Omit 135499 | 0.367091 | 0.817793 | 0.6082273 | filter
Nearby | injected | CC | AB | Only 38709 | 0.367091 | 0.817793 | 0.6082273 | filter
Nearby | injected | CC | AB | Omit 38709 | 0.4888177 | 0.6981183 | 0.463994 | filter
Nearby | injected | CC | OA | All | 0.4550746 | 0.7079807 | 0.8428411 | filter
Nearby | injected | CC | OA | Only 135499 | 0.6382544 | 0.682351 | 0.4436989 | filter
Nearby | injected | CC | OA | Omit 135499 | 0.08256564 | 0.7327144 | 1.106297 | filter
Nearby | injected | CC | OA | Only 38709 | 0.08256564 | 0.7327144 | 1.106297 | filter
Nearby | injected | CC | OA | Omit 38709 | 0.6382544 | 0.682351 | 0.4436989 | filter
Nearby | injected | CC | OB | All | 0.4910227 | 0.6751611 | 0.8719926 | filter
Nearby | injected | CC | OB | Only 135499 | 0.5820392 | 0.5914693 | 0.9969561 | filter
Nearby | injected | CC | OB | Omit 135499 | 0.3787307 | 0.7495659 | 0.7258242 | filter
Nearby | injected | CC | OB | Only 38709 | 0.3787307 | 0.7495659 | 0.7258242 | filter
Nearby | injected | CC | OB | Omit 38709 | 0.5820392 | 0.5914693 | 0.9969561 | filter

## Where did the peak move?

Each row compares the first and last diagonal maps in a change. All leader sets are given as trial indices.

Site | Nearby | Scene | End | Change | Before | New prediction | New filter | After | Order | Prediction RMS | Filter RMS | Interaction RMS
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | control | NN | AB | none | none | 40 | 40 | 0.4767677 | 0.8759343 | 3.875706 | 1.291432
40818/147 | False | control | NN | OA | 1 | none | 1 | none | 0.830303 | 1.227955 | 2.255027 | 1.263425
40818/147 | False | control | NN | OB | 1 | 33 | 40 | 40 | 0.5535354 | 0.79029 | 2.126282 | 0.4470286
40818/147 | False | control | CC | AB | 1 | 1 | 40 | 40 | 0.4545455 | 0.8639998 | 5.367616 | 1.54394
40818/147 | False | control | CC | OA | 13 | 33 | 1 | 1 | 0.769697 | 0.9642022 | 2.676574 | 1.529675
40818/147 | False | control | CC | OB | 13 | 33 | 40 | 40 | 0.6121212 | 0.8228591 | 2.706247 | 0.5087904
40818/147 | False | injected | NN | AB | 40 | 40 | 40 | 40 | 0.8343434 | 0.7357854 | 1.166563 | 0.4977576
40818/147 | False | injected | NN | OA | 40 | 40 | 40 | 40 | 0.6808081 | 0.7299868 | 2.255585 | 1.001538
40818/147 | False | injected | NN | OB | 40 | 40 | 40 | 40 | 0.5353535 | 0.9537837 | 2.789575 | 1.235073
40818/147 | False | injected | CC | AB | 40 | 33 | 33 | 33 | 0.8909091 | 0.8126129 | 0.9360085 | 0.6800063
40818/147 | False | injected | CC | OA | 40 | 33 | 40 | 40 | 0.7636364 | 0.576734 | 1.710686 | 1.120372
40818/147 | False | injected | CC | OB | 40 | 33 | 40 | 33 | 0.8080808 | 1.083163 | 1.954549 | 1.168062
40818/162 | False | control | NN | AB | 10 | 10 | 11 | 11 | 0.8424242 | 0.04916364 | 1.479389 | 0.1004308
40818/162 | False | control | NN | OA | 11 | 11 | 11 | 10 | 0.6727273 | 0.3023252 | 2.930567 | 0.1880948
40818/162 | False | control | NN | OB | 11 | 11 | 11 | 11 | 0.769697 | 0.2845088 | 2.334052 | 0.1059744
40818/162 | False | control | CC | AB | 11 | 11 | 11 | 11 | 0.9050505 | 0.0475832 | 0.947321 | 0.1640608
40818/162 | False | control | CC | OA | 11 | 11 | 11 | 11 | 0.7939394 | 0.3662398 | 2.252886 | 0.1491758
40818/162 | False | control | CC | OB | 11 | 11 | 11 | 11 | 0.8646465 | 0.2900066 | 1.614945 | 0.08575265
40818/162 | False | injected | NN | AB | 10 | 10 | 10 | 10 | 0.9272727 | 0.05921147 | 0.9156124 | 0.1031539
40818/162 | False | injected | NN | OA | 11 | 11 | 10 | 10 | 0.7090909 | 0.2816214 | 2.363049 | 0.351509
40818/162 | False | injected | NN | OB | 11 | 11 | 10 | 10 | 0.7454545 | 0.2303744 | 2.435828 | 0.09161354
40818/162 | False | injected | CC | AB | 11 | 11 | 11 | 11 | 0.9454545 | 0.1185177 | 0.5705757 | 0.117002
40818/162 | False | injected | CC | OA | 11 | 11 | 11 | 11 | 0.789899 | 0.321601 | 2.28644 | 0.1907223
40818/162 | False | injected | CC | OB | 11 | 11 | 11 | 11 | 0.8363636 | 0.1718006 | 1.954015 | 0.09030619
135499/113 | True | control | NN | AB | 19 | 6 | 44 | 6 | 0.2161616 | 1.037168 | 0.4156634 | 0.1499027
135499/113 | True | control | NN | OA | 6 | 18 | 6 | 19 | 0.4747475 | 0.9681086 | 0.3635671 | 0.6156911
135499/113 | True | control | NN | OB | 6 | 6 | 6 | 6 | 0.6040404 | 0.4398549 | 0.3647143 | 0.4297197
135499/113 | True | control | CC | AB | 12 | 13 | 44 | 6 | 0.3858586 | 1.063962 | 0.5387001 | 0.1869164
135499/113 | True | control | CC | OA | 6 | 18 | 6 | 12 | 0.5494949 | 1.002247 | 0.5781199 | 0.6357054
135499/113 | True | control | CC | OB | 6 | 13 | 6 | 6 | 0.6505051 | 0.4474105 | 0.3423975 | 0.4518211
135499/113 | True | injected | NN | AB | 12 | 13 | 12 | 13 | 0.3111111 | 0.6272774 | 0.4235321 | 0.3329847
135499/113 | True | injected | NN | OA | 39 | 18 | 6 | 12 | 0.5494949 | 0.6234513 | 0.7124968 | 0.4764629
135499/113 | True | injected | NN | OB | 39 | 18 | 13 | 13 | 0.1434343 | 0.428303 | 0.3433984 | 0.7355953
135499/113 | True | injected | CC | AB | 12 | 13 | 18 | 13 | 0.2707071 | 0.6709633 | 0.3582588 | 0.3493006
135499/113 | True | injected | CC | OA | 44 | 24 | 13 | 12 | 0.6343434 | 0.6489483 | 0.7353403 | 0.5222244
135499/113 | True | injected | CC | OB | 44 | 18 | 24 | 13 | 0.0989899 | 0.4831294 | 0.4307561 | 0.8208248
135499/114 | True | control | NN | AB | 13 | 14 | 13 | 20 | 0.7131313 | 0.2652 | 0.6474686 | 0.3879856
135499/114 | True | control | NN | OA | 14 | 14 | 14 | 13 | 0.2808081 | 0.5227863 | 1.168201 | 0.3655939
135499/114 | True | control | NN | OB | 14 | 14 | 13 | 20 | 0.4464646 | 0.3146768 | 1.493696 | 0.6815187
135499/114 | True | control | CC | AB | 13 | 25 | 25 | 20 | 0.7010101 | 0.2372172 | 0.6886278 | 0.3471774
135499/114 | True | control | CC | OA | 15 | 25 | 13 | 13 | 0.3292929 | 0.4937353 | 1.430262 | 0.5094413
135499/114 | True | control | CC | OB | 15 | 21 | 13 | 20 | 0.4787879 | 0.3312343 | 1.550004 | 0.6739303
135499/114 | True | injected | NN | AB | 25 | 14 | 20 | 20 | 0.6020202 | 0.2556326 | 0.9209293 | 0.4477577
135499/114 | True | injected | NN | OA | 14 | 14 | 14 | 25 | 0.5373737 | 0.6627927 | 0.5697278 | 0.2523889
135499/114 | True | injected | NN | OB | 14 | 14 | 13 | 20 | 0.7131313 | 0.5989862 | 0.6683811 | 1.052218
135499/114 | True | injected | CC | AB | 25 | 25 | 25 | 25 | 0.6161616 | 0.1664145 | 0.919994 | 0.5554908
135499/114 | True | injected | CC | OA | 14 | 25 | 25 | 25 | 0.5232323 | 0.6273781 | 0.6248843 | 0.347878
135499/114 | True | injected | CC | OB | 14 | 14 | 13 | 25 | 0.7171717 | 0.6664272 | 0.7170223 | 1.146337
135499/199 | False | control | NN | AB | 5 | 1 | 5 | 5 | 0.7252525 | 0.357163 | 0.4084143 | 0.2280877
135499/199 | False | control | NN | OA | 5 | 5 | 1 | 5 | 0.7919192 | 0.3081796 | 0.3791343 | 0.2347613
135499/199 | False | control | NN | OB | 5 | 5 | 5 | 5 | 0.6262626 | 0.3239972 | 0.4472282 | 0.05268511
135499/199 | False | control | CC | AB | 1 | 1 | 5 | 1 | 0.7555556 | 0.2959814 | 0.6391685 | 0.2253841
135499/199 | False | control | CC | OA | 12 | 12 | 1 | 1 | 0.3878788 | 0.3374603 | 1.037138 | 0.2139008
135499/199 | False | control | CC | OB | 12 | 5 | 12 | 1 | 0.6242424 | 0.3182805 | 0.3867334 | 0.09803437
135499/199 | False | injected | NN | AB | 5 | 1 | 5 | 5 | 0.6565657 | 0.2979899 | 0.4284311 | 0.3341011
135499/199 | False | injected | NN | OA | 5 | 5 | 1 | 5 | 0.7979798 | 0.2745524 | 0.3674691 | 0.2746321
135499/199 | False | injected | NN | OB | 5 | 5 | 5 | 5 | 0.5757576 | 0.310963 | 0.4474445 | 0.1719459
135499/199 | False | injected | CC | AB | 1 | 1 | 5 | 1 | 0.8787879 | 0.2470834 | 0.3833672 | 0.2565105
135499/199 | False | injected | CC | OA | 12 | 12 | 1 | 1 | 0.4383838 | 0.2886924 | 0.9626041 | 0.1996638
135499/199 | False | injected | CC | OB | 12 | 5 | 1 | 1 | 0.5515152 | 0.2801329 | 0.5780478 | 0.1166436
38709/86 | False | control | NN | AB | none | none | none | none | 0.610101 | 0.2543127 | 5.218273 | 0.183912
38709/86 | False | control | NN | OA | none | none | none | none | 0.8242424 | 0.2057525 | 2.051581 | 0.4281693
38709/86 | False | control | NN | OB | none | none | none | none | 0.7171717 | 0.321562 | 3.91657 | 0.3797831
38709/86 | False | control | CC | AB | none | none | none | none | 0.8121212 | 0.3243352 | 3.037608 | 0.1893637
38709/86 | False | control | CC | OA | none | none | none | none | 0.9353535 | 0.2106185 | 1.595412 | 0.7148211
38709/86 | False | control | CC | OB | none | none | none | none | 0.7717172 | 0.09988738 | 3.738727 | 0.770392
38709/86 | False | injected | NN | AB | none | none | none | none | 0.7333333 | 0.2468822 | 3.93201 | 0.1505288
38709/86 | False | injected | NN | OA | none | none | none | none | 0.7373737 | 0.2428053 | 2.94289 | 0.5160186
38709/86 | False | injected | NN | OB | none | none | none | none | 0.7535354 | 0.1671138 | 2.765871 | 0.4307077
38709/86 | False | injected | CC | AB | none | none | none | none | 0.8424242 | 0.2791104 | 3.104943 | 0.1368075
38709/86 | False | injected | CC | OA | none | none | none | none | 0.8888889 | 0.2671122 | 1.768291 | 0.5297414
38709/86 | False | injected | CC | OB | none | none | none | none | 0.8525253 | 0.09567761 | 2.700899 | 0.2377252
38709/167 | False | control | NN | AB | 44 | 44 | 44 | none | 0.9575758 | 0.285378 | 1.573738 | 0.448264
38709/167 | False | control | NN | OA | 44 | 44 | 44 | 44 | 0.9616162 | 0.322349 | 1.312247 | 0.2598012
38709/167 | False | control | NN | OB | 44 | 44 | 44 | none | 0.9474747 | 0.1046937 | 2.20723 | 0.1060076
38709/167 | False | control | CC | AB | 44 | 44 | none | none | 0.9636364 | 0.2825063 | 2.036908 | 0.4009328
38709/167 | False | control | CC | OA | 43 | 43 | 44 | 44 | 0.9575758 | 0.268906 | 1.243296 | 0.35699
38709/167 | False | control | CC | OB | 43 | 43 | none | none | 0.9575758 | 0.09751411 | 2.420818 | 0.2024097
38709/167 | False | injected | NN | AB | 44 | 43 | none | none | 0.969697 | 0.4137179 | 1.638314 | 0.4003247
38709/167 | False | injected | NN | OA | 44 | 44 | 44 | 44 | 0.9393939 | 0.4561768 | 1.115262 | 0.162442
38709/167 | False | injected | NN | OB | 44 | 44 | none | none | 0.9333333 | 0.2848917 | 2.288902 | 0.2103717
38709/167 | False | injected | CC | AB | 43 | 43 | none | none | 0.9838384 | 0.4051909 | 2.145858 | 0.27085
38709/167 | False | injected | CC | OA | 43 | 43 | 43 | 43 | 0.9818182 | 0.3681328 | 0.8999231 | 0.1391303
38709/167 | False | injected | CC | OB | 43 | 43 | none | none | 0.969697 | 0.2001698 | 2.708936 | 0.2439217
38709/210 | True | control | NN | AB | 43 | 43 | 42 | 43 | 0.7393939 | 0.4070005 | 0.6051569 | 0.6194838
38709/210 | True | control | NN | OA | 37 | 43 | 43 | 43 | 0.6686869 | 0.5689272 | 0.3416573 | 1.312115
38709/210 | True | control | NN | OB | 37 | 37 | none | 43 | 0.5616162 | 0.2648298 | 0.7549947 | 0.7699828
38709/210 | True | control | CC | AB | 43 | 43 | 43 | 43 | 0.6626263 | 0.4221056 | 0.6973828 | 0.4258256
38709/210 | True | control | CC | OA | 43 | 43 | 43 | 43 | 0.7090909 | 0.1531218 | 0.6776988 | 1.362058
38709/210 | True | control | CC | OB | 43 | 43 | 43 | 43 | 0.6464646 | 0.3217528 | 0.6195282 | 0.4709736
38709/210 | True | injected | NN | AB | 43 | 10 | none | 4 | 0.3090909 | 0.4396315 | 0.8198611 | 0.6069178
38709/210 | True | injected | NN | OA | 44 | 43 | 43 | 43 | -0.03838384 | 0.4500015 | 0.8697855 | 0.8972934
38709/210 | True | injected | NN | OB | 44 | 9 | 11 | 4 | 0.4464646 | 0.3583565 | 0.6232963 | 1.79847
38709/210 | True | injected | CC | AB | 44 | 44 | 42 | 42 | 0.4323232 | 0.367091 | 0.817793 | 0.6082273
38709/210 | True | injected | CC | OA | 44 | 43 | 43 | 44 | 0.420202 | 0.08256564 | 0.7327144 | 1.106297
38709/210 | True | injected | CC | OB | 44 | 44 | 43 | 42 | 0.2808081 | 0.3787307 | 0.7495659 | 0.7258242

## Paired transfer

Changes in the residual against smooth light include response to the halo in the exterior fit and any filter movement. The signal column is only the direct held contribution. The paired signed change is their sum.

Site | Nearby | End | Cell | Trial | Control max score | Injected target | Smooth change | Signal | Paired change
--- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | False | NN | OO | 3 | 0.4920761 | -2.728319 | 0.8852364 | 0.312239 | 1.197475
40818/147 | False | NN | OA | 3 | 0.0176657 | -3.00262 | 3.701607 | 0.2680984 | 3.969706
40818/147 | False | NN | OB | 3 | 6.84833 | -2.712897 | 0.4182546 | 0.2947749 | 0.7130296
40818/147 | False | NN | AO | 3 | 0 | -3.403328 | 4.811629 | 0.312239 | 5.123868
40818/147 | False | NN | AA | 3 | 0 | -4.095264 | 6.187299 | 0.2680984 | 6.455398
40818/147 | False | NN | AB | 3 | 1.353856 | -3.360607 | 5.826148 | 0.2947749 | 6.120923
40818/147 | False | NN | BO | 3 | 2.787098 | -1.847742 | 1.093393 | 0.312239 | 1.405632
40818/147 | False | NN | BA | 3 | 0 | -2.911322 | 4.690542 | 0.2680984 | 4.958641
40818/147 | False | NN | BB | 3 | 15.23222 | -2.577913 | 0.3637552 | 0.2947749 | 0.6585302
40818/147 | False | CC | OO | 3 | 11.57283 | -0.6954119 | 0.039396 | 0.3062331 | 0.3456291
40818/147 | False | CC | OA | 3 | 11.21486 | -0.8617229 | 2.308627 | 0.2595782 | 2.568206
40818/147 | False | CC | OB | 3 | 22.66914 | -0.5966959 | 1.429432 | 0.2768087 | 1.70624
40818/147 | False | CC | AO | 3 | 4.855061 | -1.116263 | 3.314785 | 0.3062331 | 3.621019
40818/147 | False | CC | AA | 3 | 4.154293 | -1.122661 | 4.38855 | 0.2595782 | 4.648128
40818/147 | False | CC | AB | 3 | 13.66422 | -0.4111159 | 7.353187 | 0.2768087 | 7.629996
40818/147 | False | CC | BO | 3 | 22.78469 | 0.8180734 | 0.8472874 | 0.3062331 | 1.153521
40818/147 | False | CC | BA | 3 | 9.064411 | 0.2657892 | 3.995922 | 0.2595782 | 4.2555
40818/147 | False | CC | BB | 3 | 33.51273 | 0.4061689 | 2.323927 | 0.2768087 | 2.600735
40818/162 | False | NN | OO | 6 | 49.23816 | 0.6336932 | 0.3460949 | -0.07892898 | 0.2671659
40818/162 | False | NN | OA | 6 | 28.46953 | 1.680354 | 0.05174753 | -0.0686295 | -0.01688197
40818/162 | False | NN | OB | 6 | 20.07896 | 0.5487794 | 0.008403068 | -0.07748546 | -0.06908239
40818/162 | False | NN | AO | 6 | 46.31126 | 0.4553278 | 0.4355746 | -0.07892898 | 0.3566456
40818/162 | False | NN | AA | 6 | 24.98378 | 0.9580566 | -0.1511143 | -0.0686295 | -0.2197438
40818/162 | False | NN | AB | 6 | 15.25756 | -0.2863431 | -0.2315164 | -0.07748546 | -0.3090019
40818/162 | False | NN | BO | 6 | 45.32594 | 0.2002234 | 0.2820244 | -0.07892898 | 0.2030954
40818/162 | False | NN | BA | 6 | 25.93694 | 0.8952741 | -0.409504 | -0.0686295 | -0.4781335
40818/162 | False | NN | BB | 6 | 16.31488 | -0.2476806 | -0.2773177 | -0.07748546 | -0.3548031
40818/162 | False | CC | OO | 6 | 75.80906 | 0.6899077 | 0.01501726 | -0.0764035 | -0.06138624
40818/162 | False | CC | OA | 6 | 59.27969 | 1.505577 | -0.08069279 | -0.05333385 | -0.1340266
40818/162 | False | CC | OB | 6 | 55.45369 | 0.8788749 | 0.02998466 | -0.06745086 | -0.0374662
40818/162 | False | CC | AO | 6 | 72.85322 | 0.4967591 | -0.004329694 | -0.0764035 | -0.08073319
40818/162 | False | CC | AA | 6 | 53.48586 | 0.7349229 | -0.2687585 | -0.05333385 | -0.3220923
40818/162 | False | CC | AB | 6 | 49.28701 | 0.09564313 | -0.3262079 | -0.06745086 | -0.3936588
40818/162 | False | CC | BO | 6 | 71.67832 | 0.2327835 | -0.1535533 | -0.0764035 | -0.2299568
40818/162 | False | CC | BA | 6 | 54.33943 | 0.6408425 | -0.555594 | -0.05333385 | -0.6089279
40818/162 | False | CC | BB | 6 | 51.10655 | 0.1384841 | -0.2932766 | -0.06745086 | -0.3607275
135499/113 | True | NN | OO | 22 | 0.5995871 | -0.9760996 | 0.09105533 | 0.4962113 | 0.5872666
135499/113 | True | NN | OA | 22 | 1.368751 | -1.024042 | -0.3870996 | 0.4825012 | 0.09540166
135499/113 | True | NN | OB | 22 | 0.05353173 | 0.02496455 | 0.4463221 | 0.4997361 | 0.9460582
135499/113 | True | NN | AO | 22 | 0.241198 | 0.1920177 | 0.1176886 | 0.4962113 | 0.6138999
135499/113 | True | NN | AA | 22 | 0.03585449 | -0.8237198 | 0.0517109 | 0.4825012 | 0.5342121
135499/113 | True | NN | AB | 22 | 0.0006763881 | -0.4143095 | 0.7622576 | 0.4997361 | 1.261994
135499/113 | True | NN | BO | 22 | 0.8443076 | 1.030514 | 1.057089 | 0.4962113 | 1.5533
135499/113 | True | NN | BA | 22 | 0.4579514 | 0.08626013 | 0.3801199 | 0.4825012 | 0.8626211
135499/113 | True | NN | BB | 22 | 0.004991321 | -0.336382 | 0.2693184 | 0.4997361 | 0.7690545
135499/113 | True | CC | OO | 22 | 0.3732622 | -0.9256389 | 0.04006936 | 0.5319415 | 0.5720108
135499/113 | True | CC | OA | 22 | 1.077222 | -0.6449239 | -0.1094865 | 0.5141731 | 0.4046866
135499/113 | True | CC | OB | 22 | 0.06635485 | 0.230878 | 0.518486 | 0.5410644 | 1.05955
135499/113 | True | CC | AO | 22 | 0.7279597 | 0.6199161 | 0.09279309 | 0.5319415 | 0.6247346
135499/113 | True | CC | AA | 22 | 0.1333195 | -0.5081595 | -0.08266448 | 0.5141731 | 0.4315086
135499/113 | True | CC | AB | 22 | 0.06657229 | -0.1518818 | 0.5053919 | 0.5410644 | 1.046456
135499/113 | True | CC | BO | 22 | 0.6155791 | 1.303185 | 1.104731 | 0.5319415 | 1.636672
135499/113 | True | CC | BA | 22 | 0.5115949 | 0.2865589 | 0.3767224 | 0.5141731 | 0.8908955
135499/113 | True | CC | BB | 22 | 0.0005216107 | -0.2319531 | 0.2490706 | 0.5410644 | 0.7901349
135499/114 | True | NN | OO | 30 | 10.1727 | 1.7289 | -0.8925236 | 0.4464146 | -0.446109
135499/114 | True | NN | OA | 30 | 9.401343 | 1.878219 | -0.2176887 | 0.4227425 | 0.2050539
135499/114 | True | NN | OB | 30 | 7.318735 | 0.5384984 | -0.2116658 | 0.3909752 | 0.1793093
135499/114 | True | NN | AO | 30 | 3.568534 | 1.583588 | 0.1619193 | 0.4464146 | 0.6083338
135499/114 | True | NN | AA | 30 | 4.285346 | 1.831264 | 0.8178242 | 0.4227425 | 1.240567
135499/114 | True | NN | AB | 30 | 2.764994 | 0.4942746 | 0.1735544 | 0.3909752 | 0.5645296
135499/114 | True | NN | BO | 30 | 5.960271 | 0.8244032 | -0.6847 | 0.4464146 | -0.2382855
135499/114 | True | NN | BA | 30 | 4.774976 | 1.522902 | -0.205736 | 0.4227425 | 0.2170066
135499/114 | True | NN | BB | 30 | 3.388726 | 0.1913634 | -0.118599 | 0.3909752 | 0.2723762
135499/114 | True | CC | OO | 30 | 7.307994 | 1.77019 | -1.197211 | 0.4719828 | -0.7252283
135499/114 | True | CC | OA | 30 | 5.562824 | 1.987723 | 0.1446132 | 0.447205 | 0.5918183
135499/114 | True | CC | OB | 30 | 4.628411 | 0.9558643 | 0.04747262 | 0.4196057 | 0.4670784
135499/114 | True | CC | AO | 30 | 2.588961 | 1.815125 | -0.1478283 | 0.4719828 | 0.3241545
135499/114 | True | CC | AA | 30 | 2.301666 | 1.95729 | 1.037115 | 0.447205 | 1.48432
135499/114 | True | CC | AB | 30 | 2.61483 | 0.7707638 | 0.1533887 | 0.4196057 | 0.5729945
135499/114 | True | CC | BO | 30 | 3.909264 | 1.335126 | -0.6822483 | 0.4719828 | -0.2102655
135499/114 | True | CC | BA | 30 | 3.626758 | 1.780186 | 0.116625 | 0.447205 | 0.56383
135499/114 | True | CC | BB | 30 | 2.344897 | 0.6383598 | 0.0321933 | 0.4196057 | 0.451799
135499/199 | False | NN | OO | 33 | 3.333687 | 1.093462 | 0.002513412 | 0.1171923 | 0.1197057
135499/199 | False | NN | OA | 33 | 1.993595 | 0.7614809 | 0.03379995 | 0.1445046 | 0.1783045
135499/199 | False | NN | OB | 33 | 3.248018 | 0.6309683 | -0.3858981 | 0.1040412 | -0.2818569
135499/199 | False | NN | AO | 33 | 8.741551 | 1.842328 | 0.04190512 | 0.1171923 | 0.1590974
135499/199 | False | NN | AA | 33 | 7.193161 | 2.097487 | -0.02047799 | 0.1445046 | 0.1240266
135499/199 | False | NN | AB | 33 | 8.98973 | 1.414777 | -0.3715184 | 0.1040412 | -0.2674771
135499/199 | False | NN | BO | 33 | 4.203219 | 1.101896 | 0.04574989 | 0.1171923 | 0.1629422
135499/199 | False | NN | BA | 33 | 3.131707 | 0.5402296 | -0.05328733 | 0.1445046 | 0.09121722
135499/199 | False | NN | BB | 33 | 4.541424 | 0.8769612 | -0.3324818 | 0.1040412 | -0.2284406
135499/199 | False | CC | OO | 33 | 2.498215 | 1.01991 | -0.05116841 | 0.1516814 | 0.100513
135499/199 | False | CC | OA | 33 | 2.265529 | 0.1620554 | -0.007683724 | 0.1478845 | 0.1402007
135499/199 | False | CC | OB | 33 | 1.118929 | 0.146222 | -0.1524491 | 0.1282659 | -0.02418318
135499/199 | False | CC | AO | 33 | 6.771468 | 1.591109 | -0.03172252 | 0.1516814 | 0.1199589
135499/199 | False | CC | AA | 33 | 5.743922 | 1.156003 | -0.01772257 | 0.1478845 | 0.1301619
135499/199 | False | CC | AB | 33 | 4.275469 | 0.7481351 | -0.07403429 | 0.1282659 | 0.05423159
135499/199 | False | CC | BO | 33 | 2.822223 | 0.8529123 | -0.02236954 | 0.1516814 | 0.1293119
135499/199 | False | CC | BA | 33 | 3.188845 | -0.307642 | -0.005614069 | 0.1478845 | 0.1422704
135499/199 | False | CC | BB | 33 | 2.129251 | 0.2551224 | -0.07293656 | 0.1282659 | 0.05532932
38709/86 | False | NN | OO | 1 | 0 | -17.53402 | -1.712199 | 0.07804869 | -1.634151
38709/86 | False | NN | OA | 1 | 0 | -15.06622 | -0.4332437 | 0.09571745 | -0.3375262
38709/86 | False | NN | OB | 1 | 0 | -17.35907 | -1.386524 | 0.09379339 | -1.292731
38709/86 | False | NN | AO | 1 | 0 | -17.95606 | -1.876374 | 0.07804869 | -1.798326
38709/86 | False | NN | AA | 1 | 0 | -15.41242 | -0.563756 | 0.09571745 | -0.4680385
38709/86 | False | NN | AB | 1 | 0 | -17.54856 | -1.537082 | 0.09379339 | -1.443289
38709/86 | False | NN | BO | 1 | 0 | -17.95974 | -1.673129 | 0.07804869 | -1.59508
38709/86 | False | NN | BA | 1 | 0 | -14.93943 | -0.4712159 | 0.09571745 | -0.3754985
38709/86 | False | NN | BB | 1 | 0 | -16.85724 | -0.9945997 | 0.09379339 | -0.9008063
38709/86 | False | CC | OO | 1 | 0 | -25.67862 | -1.274863 | 0.09733922 | -1.177524
38709/86 | False | CC | OA | 1 | 0 | -24.69805 | -0.4647537 | 0.07241062 | -0.3923431
38709/86 | False | CC | OB | 1 | 0 | -26.52782 | -2.246809 | 0.06252385 | -2.184285
38709/86 | False | CC | AO | 1 | 0 | -25.6466 | -1.425965 | 0.09733922 | -1.328625
38709/86 | False | CC | AA | 1 | 0 | -24.86353 | -0.6675194 | 0.07241062 | -0.5951088
38709/86 | False | CC | AB | 1 | 0 | -26.59018 | -2.1945 | 0.06252385 | -2.131976
38709/86 | False | CC | BO | 1 | 0 | -25.34963 | -1.537648 | 0.09733922 | -1.440309
38709/86 | False | CC | BA | 1 | 0 | -24.64882 | -0.7506652 | 0.07241062 | -0.6782546
38709/86 | False | CC | BB | 1 | 0 | -26.02565 | -1.687463 | 0.06252385 | -1.624939
38709/167 | False | NN | OO | 6 | 6.376987 | -26.85867 | -1.49646 | -0.1217966 | -1.618256
38709/167 | False | NN | OA | 6 | 12.88319 | -27.04868 | -0.548266 | -0.1980358 | -0.7463018
38709/167 | False | NN | OB | 6 | 0.02751389 | -34.26268 | -1.135769 | -0.2459879 | -1.381757
38709/167 | False | NN | AO | 6 | 7.913937 | -27.24717 | -1.749365 | -0.1217966 | -1.871162
38709/167 | False | NN | AA | 6 | 13.10286 | -27.20701 | -0.1389777 | -0.1980358 | -0.3370135
38709/167 | False | NN | AB | 6 | 0.0008565261 | -34.61095 | -0.7968232 | -0.2459879 | -1.042811
38709/167 | False | NN | BO | 6 | 5.997368 | -26.99207 | -1.555672 | -0.1217966 | -1.677468
38709/167 | False | NN | BA | 6 | 11.82638 | -26.9387 | 0.02570221 | -0.1980358 | -0.1723336
38709/167 | False | NN | BB | 6 | 0 | -34.16448 | -0.5865229 | -0.2459879 | -0.8325108
38709/167 | False | CC | OO | 6 | 5.40572 | -29.296 | -1.697313 | -0.1729029 | -1.870216
38709/167 | False | CC | OA | 6 | 8.157431 | -30.47292 | -2.397579 | -0.212034 | -2.609613
38709/167 | False | CC | OB | 6 | 0 | -38.70997 | -2.725364 | -0.2557032 | -2.981068
38709/167 | False | CC | AO | 6 | 7.294057 | -29.68982 | -2.160617 | -0.1729029 | -2.33352
38709/167 | False | CC | AA | 6 | 7.677876 | -30.76118 | -2.045157 | -0.212034 | -2.257191
38709/167 | False | CC | AB | 6 | 0 | -39.06164 | -2.566506 | -0.2557032 | -2.822209
38709/167 | False | CC | BO | 6 | 4.957056 | -29.57278 | -1.976533 | -0.1729029 | -2.149436
38709/167 | False | CC | BA | 6 | 6.376642 | -30.59251 | -1.999551 | -0.212034 | -2.211585
38709/167 | False | CC | BB | 6 | 0 | -38.70615 | -2.337393 | -0.2557032 | -2.593097
38709/210 | True | NN | OO | 10 | 0.1841988 | -1.278961 | -0.7779483 | 1.531743 | 0.7537951
38709/210 | True | NN | OA | 10 | 0.2450802 | -0.4675567 | 1.016255 | 1.585851 | 2.602106
38709/210 | True | NN | OB | 10 | 0 | 0.4891716 | 0.64963 | 1.416551 | 2.066181
38709/210 | True | NN | AO | 10 | 1.07127 | -0.6874964 | -0.2496203 | 1.531743 | 1.282123
38709/210 | True | NN | AA | 10 | 0.3332779 | 0.6331609 | 1.1678 | 1.585851 | 2.753651
38709/210 | True | NN | AB | 10 | 0.00479011 | -0.6275364 | 0.2084961 | 1.416551 | 1.625047
38709/210 | True | NN | BO | 10 | 0.1721455 | 0.9487243 | 0.5394104 | 1.531743 | 2.071154
38709/210 | True | NN | BA | 10 | 0.01332047 | 0.9981083 | 1.100673 | 1.585851 | 2.686524
38709/210 | True | NN | BB | 10 | 0.008469123 | -0.3214099 | 0.1180404 | 1.416551 | 1.534591
38709/210 | True | CC | OO | 10 | 0.4654902 | -1.31334 | -0.2969471 | 1.842918 | 1.54597
38709/210 | True | CC | OA | 10 | 1.401726 | -0.859138 | 0.6400838 | 1.83398 | 2.474064
38709/210 | True | CC | OB | 10 | 0.1556869 | -0.5804478 | 0.2607622 | 1.69914 | 1.959902
38709/210 | True | CC | AO | 10 | 1.816033 | -1.263211 | -0.2542769 | 1.842918 | 1.588641
38709/210 | True | CC | AA | 10 | 1.005297 | -0.225454 | 0.3580474 | 1.83398 | 2.192028
38709/210 | True | CC | AB | 10 | 0.2997846 | -1.553827 | 0.03923092 | 1.69914 | 1.738371
38709/210 | True | CC | BO | 10 | 0.6116673 | 0.184095 | 0.3704807 | 1.842918 | 2.213398
38709/210 | True | CC | BA | 10 | 0.3566518 | -0.1246093 | 0.3688678 | 1.83398 | 2.202848
38709/210 | True | CC | BB | 10 | 0.117329 | -0.6322437 | 0.03944051 | 1.69914 | 1.738581

## Original competitors and moving rivals

Controls use each original OO positive leader. Injections use the nearest trial. Keep every tied original competitor separate. The free gap uses the strongest other trial in each cell. Missing positive control leaders have no target.

Site | Scene | End | Target | Cell | Signed target | Original rival | Fixed gap | Free rival | Free gap
--- | --- | --- | --- | --- | --- | --- | --- | --- | ---
40818/147 | control | NN | 1 | OO | 0.9920445 | 6 | 0.2213425 | 6 | 0.2213425
40818/147 | control | NN | 1 | OA | 0.1879665 | 6 | 0.9128095 | 7 | 0.8768292
40818/147 | control | NN | 1 | OB | -0.3093026 | 6 | 0.1855289 | 40 | -4.010203
40818/147 | control | NN | 1 | AO | -2.416022 | 6 | 0.1601592 | 40 | -0.7660355
40818/147 | control | NN | 1 | AA | -2.767239 | 6 | 1.339502 | 7 | 1.181791
40818/147 | control | NN | 1 | AB | -4.972099 | 6 | 0.1751185 | 40 | -6.617612
40818/147 | control | NN | 1 | BO | 1.441215 | 6 | 0.1419059 | 33 | -0.9197585
40818/147 | control | NN | 1 | BA | -0.6939228 | 6 | 1.051121 | 7 | 0.9494458
40818/147 | control | NN | 1 | BB | -0.3755751 | 6 | 0.2113237 | 40 | -5.895036
40818/147 | control | CC | 13 | OO | 4.810993 | 6 | 0.06223226 | 6 | 0.06223226
40818/147 | control | CC | 13 | OA | 1.896356 | 6 | -1.850379 | 1 | -2.839645
40818/147 | control | CC | 13 | OB | 3.087477 | 6 | 1.291839 | 40 | -3.645894
40818/147 | control | CC | 13 | AO | 2.075457 | 6 | -0.01455123 | 33 | -1.04065
40818/147 | control | CC | 13 | AA | -1.206393 | 6 | -2.594885 | 1 | -4.088854
40818/147 | control | CC | 13 | AB | -1.751081 | 6 | 0.9614781 | 40 | -6.978742
40818/147 | control | CC | 13 | BO | 6.064766 | 6 | 0.5439554 | 33 | -0.6857442
40818/147 | control | CC | 13 | BA | 1.237834 | 6 | -1.817831 | 1 | -3.019962
40818/147 | control | CC | 13 | BB | 3.098188 | 6 | 1.315273 | 40 | -5.08872
40818/147 | injected | NN | 3 | OO | -2.728319 | 40 | -7.780847 | 40 | -7.780847
40818/147 | injected | NN | 3 | OA | -3.00262 | 40 | -10.2785 | 40 | -10.2785
40818/147 | injected | NN | 3 | OB | -2.712897 | 40 | -10.60197 | 40 | -10.60197
40818/147 | injected | NN | 3 | AO | -3.403328 | 40 | -7.738223 | 40 | -7.738223
40818/147 | injected | NN | 3 | AA | -4.095264 | 40 | -10.99219 | 40 | -10.99219
40818/147 | injected | NN | 3 | AB | -3.360607 | 40 | -9.946188 | 40 | -9.946188
40818/147 | injected | NN | 3 | BO | -1.847742 | 40 | -6.269112 | 40 | -6.269112
40818/147 | injected | NN | 3 | BA | -2.911322 | 40 | -9.357079 | 40 | -9.357079
40818/147 | injected | NN | 3 | BB | -2.577913 | 40 | -8.590636 | 40 | -8.590636
40818/147 | injected | CC | 3 | OO | -0.6954119 | 40 | -9.602 | 40 | -9.602
40818/147 | injected | CC | 3 | OA | -0.8617229 | 40 | -10.87915 | 40 | -10.87915
40818/147 | injected | CC | 3 | OB | -0.5966959 | 40 | -13.11307 | 40 | -13.11307
40818/147 | injected | CC | 3 | AO | -1.116263 | 40 | -9.568559 | 33 | -10.25528
40818/147 | injected | CC | 3 | AA | -1.122661 | 40 | -10.99901 | 40 | -10.99901
40818/147 | injected | CC | 3 | AB | -0.4111159 | 40 | -12.20247 | 33 | -12.56815
40818/147 | injected | CC | 3 | BO | 0.8180734 | 40 | -7.86706 | 33 | -8.887965
40818/147 | injected | CC | 3 | BA | 0.2657892 | 40 | -9.244356 | 33 | -9.42862
40818/147 | injected | CC | 3 | BB | 0.4061689 | 40 | -10.58549 | 33 | -10.76432
40818/162 | control | NN | 11 | OO | 9.923524 | 17 | 0.3045351 | 17 | 0.3045351
40818/162 | control | NN | 11 | OA | 7.545797 | 17 | 1.250005 | 10 | 0.008130968
40818/162 | control | NN | 11 | OB | 6.337028 | 17 | 0.04394746 | 17 | 0.04394746
40818/162 | control | NN | 11 | AO | 9.62406 | 17 | 0.4121353 | 12 | 0.3618584
40818/162 | control | NN | 11 | AA | 7.023513 | 17 | 1.285381 | 10 | -0.04526126
40818/162 | control | NN | 11 | AB | 5.524048 | 17 | 0.1102872 | 17 | 0.1102872
40818/162 | control | NN | 11 | BO | 9.521128 | 17 | 0.4151328 | 12 | 0.3388469
40818/162 | control | NN | 11 | BA | 7.144468 | 17 | 1.271522 | 10 | -0.05788401
40818/162 | control | NN | 11 | BB | 5.712247 | 17 | 0.1399595 | 17 | 0.1399595
40818/162 | control | CC | 11 | OO | 12.31333 | 18 | 0.2607621 | 18 | 0.2607621
40818/162 | control | CC | 11 | OA | 10.8885 | 18 | 1.354204 | 12 | 0.5789998
40818/162 | control | CC | 11 | OB | 10.53126 | 18 | 0.5251229 | 18 | 0.5251229
40818/162 | control | CC | 11 | AO | 12.07089 | 18 | 0.4241118 | 12 | 0.3583356
40818/162 | control | CC | 11 | AA | 10.34271 | 18 | 1.450429 | 12 | 0.6042735
40818/162 | control | CC | 11 | AB | 9.928445 | 18 | 0.6267979 | 12 | 0.6126786
40818/162 | control | CC | 11 | BO | 11.97316 | 18 | 0.3793044 | 12 | 0.3305301
40818/162 | control | CC | 11 | BA | 10.42492 | 18 | 1.424721 | 12 | 0.6130187
40818/162 | control | CC | 11 | BB | 10.11005 | 18 | 0.5986691 | 12 | 0.5870557
40818/162 | injected | NN | 6 | OO | 0.6336932 | 11 | -8.90283 | 11 | -8.90283
40818/162 | injected | NN | 6 | OA | 1.680354 | 11 | -6.177482 | 10 | -6.243034
40818/162 | injected | NN | 6 | OB | 0.5487794 | 11 | -5.089849 | 10 | -5.188935
40818/162 | injected | NN | 6 | AO | 0.4553278 | 11 | -8.42256 | 11 | -8.42256
40818/162 | injected | NN | 6 | AA | 0.9580566 | 11 | -6.234419 | 10 | -6.349274
40818/162 | injected | NN | 6 | AB | -0.2863431 | 11 | -4.830658 | 10 | -4.991869
40818/162 | injected | NN | 6 | BO | 0.2002234 | 11 | -8.585025 | 11 | -8.585025
40818/162 | injected | NN | 6 | BA | 0.8952741 | 11 | -6.267157 | 10 | -6.39635
40818/162 | injected | NN | 6 | BB | -0.2476806 | 11 | -4.932847 | 10 | -5.086964
40818/162 | injected | CC | 6 | OO | 0.6899077 | 11 | -11.55009 | 11 | -11.55009
40818/162 | injected | CC | 6 | OA | 1.505577 | 11 | -9.389378 | 11 | -9.389378
40818/162 | injected | CC | 6 | OB | 0.8788749 | 11 | -9.719269 | 11 | -9.719269
40818/162 | injected | CC | 6 | AO | 0.4967591 | 11 | -11.20156 | 11 | -11.20156
40818/162 | injected | CC | 6 | AA | 0.7349229 | 11 | -9.387497 | 11 | -9.387497
40818/162 | injected | CC | 6 | AB | 0.09564313 | 11 | -9.567645 | 11 | -9.567645
40818/162 | injected | CC | 6 | BO | 0.2327835 | 11 | -11.37716 | 11 | -11.37716
40818/162 | injected | CC | 6 | BA | 0.6408425 | 11 | -9.453581 | 11 | -9.453581
40818/162 | injected | CC | 6 | BB | 0.1384841 | 11 | -9.645688 | 11 | -9.645688
135499/113 | control | NN | 6 | OO | 1.095068 | 13 | 0.5007548 | 13 | 0.5007548
135499/113 | control | NN | 6 | OA | 1.65454 | 13 | 0.3730369 | 13 | 0.3730369
135499/113 | control | NN | 6 | OB | 0.3272055 | 13 | 0.323579 | 13 | 0.323579
135499/113 | control | NN | 6 | AO | -0.3000102 | 13 | -0.1511468 | 18 | -0.9945574
135499/113 | control | NN | 6 | AA | -0.1281934 | 13 | 0.176123 | 19 | -0.3959787
135499/113 | control | NN | 6 | AB | -1.27574 | 13 | 0.2252747 | 44 | -1.31252
135499/113 | control | NN | 6 | BO | 1.299467 | 13 | 0.1394839 | 13 | 0.1394839
135499/113 | control | NN | 6 | BA | 0.9570282 | 13 | 0.06278461 | 13 | 0.06278461
135499/113 | control | NN | 6 | BB | 0.09991317 | 13 | 0.2114876 | 13 | 0.2114876
135499/113 | control | CC | 6 | OO | 0.8640164 | 13 | 0.3934945 | 13 | 0.3934945
135499/113 | control | CC | 6 | OA | 1.467802 | 13 | 0.2127033 | 13 | 0.2127033
135499/113 | control | CC | 6 | OB | 0.3642934 | 13 | 0.2584243 | 13 | 0.2584243
135499/113 | control | CC | 6 | AO | -0.4842823 | 13 | -0.3490908 | 18 | -1.690897
135499/113 | control | CC | 6 | AA | 0.100481 | 13 | -0.05053967 | 12 | -0.4158899
135499/113 | control | CC | 6 | AB | -1.210436 | 13 | 0.03909384 | 44 | -1.575325
135499/113 | control | CC | 6 | BO | 1.06738 | 13 | -0.04219565 | 13 | -0.04219565
135499/113 | control | CC | 6 | BA | 0.9031206 | 13 | -0.1084078 | 13 | -0.1084078
135499/113 | control | CC | 6 | BB | 0.03229894 | 13 | 0.1146014 | 13 | 0.1146014
135499/113 | injected | NN | 22 | OO | -0.9760996 | 39 | -1.24363 | 39 | -1.24363
135499/113 | injected | NN | 22 | OA | -1.024042 | 39 | -0.7303248 | 6 | -2.213371
135499/113 | injected | NN | 22 | OB | 0.02496455 | 39 | 0.0559194 | 13 | -0.3619434
135499/113 | injected | NN | 22 | AO | 0.1920177 | 39 | -0.2485851 | 18 | -0.7705953
135499/113 | injected | NN | 22 | AA | -0.8237198 | 39 | -0.88101 | 12 | -1.239267
135499/113 | injected | NN | 22 | AB | -0.4143095 | 39 | -0.3582393 | 12 | -0.6585896
135499/113 | injected | NN | 22 | BO | 1.030514 | 39 | 0.2636182 | 18 | -0.5301694
135499/113 | injected | NN | 22 | BA | 0.08626013 | 39 | 0.2963712 | 13 | -1.477565
135499/113 | injected | NN | 22 | BB | -0.336382 | 39 | 0.2434821 | 13 | -0.6358325
135499/113 | injected | CC | 22 | OO | -0.9256389 | 44 | -1.097091 | 44 | -1.097091
135499/113 | injected | CC | 22 | OA | -0.6449239 | 44 | -0.7785444 | 13 | -1.631928
135499/113 | injected | CC | 22 | OB | 0.230878 | 44 | 0.2657878 | 24 | -0.2845728
135499/113 | injected | CC | 22 | AO | 0.6199161 | 44 | -0.09656335 | 24 | -0.8242904
135499/113 | injected | CC | 22 | AA | -0.5081595 | 44 | -0.816036 | 12 | -1.028722
135499/113 | injected | CC | 22 | AB | -0.1518818 | 44 | -0.3941209 | 18 | -0.7080324
135499/113 | injected | CC | 22 | BO | 1.303185 | 44 | 0.8575567 | 18 | -0.4182545
135499/113 | injected | CC | 22 | BA | 0.2865589 | 44 | 0.5127121 | 13 | -1.232378
135499/113 | injected | CC | 22 | BB | -0.2319531 | 44 | 0.2842917 | 13 | -0.5182752
135499/114 | control | NN | 14 | OO | 4.510588 | 15 | 0.1495471 | 15 | 0.1495471
135499/114 | control | NN | 14 | OA | 4.336206 | 15 | 1.024501 | 13 | 0.00593287
135499/114 | control | NN | 14 | OB | 3.479797 | 15 | 1.575683 | 13 | -0.3460974
135499/114 | control | NN | 14 | AO | 2.671529 | 15 | 0.279993 | 15 | 0.279993
135499/114 | control | NN | 14 | AA | 2.791015 | 15 | 1.156984 | 13 | -0.1365591
135499/114 | control | NN | 14 | AB | 2.205166 | 15 | 1.318338 | 13 | -0.1464265
135499/114 | control | NN | 14 | BO | 3.452614 | 15 | 0.3264369 | 15 | 0.3264369
135499/114 | control | NN | 14 | BA | 3.0903 | 15 | 0.9009815 | 13 | 0.01833031
135499/114 | control | NN | 14 | BB | 2.570321 | 15 | 1.273476 | 20 | -0.03303242
135499/114 | control | CC | 15 | OO | 3.823086 | 21 | 0.004641725 | 21 | 0.004641725
135499/114 | control | CC | 15 | OA | 2.311406 | 21 | 0.02924119 | 13 | -1.024107
135499/114 | control | CC | 15 | OB | 1.366641 | 21 | -0.7204645 | 13 | -1.675862
135499/114 | control | CC | 15 | AO | 2.084836 | 21 | 0.03806113 | 25 | -0.1906689
135499/114 | control | CC | 15 | AA | 1.021725 | 21 | -0.227182 | 13 | -1.123813
135499/114 | control | CC | 15 | AB | 0.5839867 | 21 | -0.759565 | 25 | -1.702858
135499/114 | control | CC | 15 | BO | 2.665629 | 21 | -0.1305337 | 21 | -0.1305337
135499/114 | control | CC | 15 | BA | 1.533201 | 21 | -0.2159487 | 25 | -1.160034
135499/114 | control | CC | 15 | BB | 0.896743 | 21 | -0.7779717 | 20 | -1.26885
135499/114 | injected | NN | 30 | OO | 1.7289 | 14 | -3.245025 | 14 | -3.245025
135499/114 | injected | NN | 30 | OA | 1.878219 | 14 | -1.904852 | 14 | -1.904852
135499/114 | injected | NN | 30 | OB | 0.5384984 | 14 | -3.492971 | 13 | -3.596279
135499/114 | injected | NN | 30 | AO | 1.583588 | 14 | -1.961412 | 14 | -1.961412
135499/114 | injected | NN | 30 | AA | 1.831264 | 14 | -1.010902 | 25 | -1.049517
135499/114 | injected | NN | 30 | AB | 0.4942746 | 14 | -2.19909 | 20 | -2.289113
135499/114 | injected | NN | 30 | BO | 0.8244032 | 14 | -2.524733 | 14 | -2.524733
135499/114 | injected | NN | 30 | BA | 1.522902 | 14 | -1.076298 | 14 | -1.076298
135499/114 | injected | NN | 30 | BB | 0.1913634 | 14 | -2.249804 | 20 | -2.37171
135499/114 | injected | CC | 30 | OO | 1.77019 | 14 | -2.273833 | 14 | -2.273833
135499/114 | injected | CC | 30 | OA | 1.987723 | 14 | -0.8625129 | 25 | -1.103197
135499/114 | injected | CC | 30 | OB | 0.9558643 | 14 | -2.619538 | 13 | -2.647584
135499/114 | injected | CC | 30 | AO | 1.815125 | 14 | -0.9600647 | 25 | -1.221796
135499/114 | injected | CC | 30 | AA | 1.95729 | 14 | -0.06743378 | 25 | -1.262135
135499/114 | injected | CC | 30 | AB | 0.7707638 | 14 | -1.401365 | 25 | -1.919925
135499/114 | injected | CC | 30 | BO | 1.335126 | 14 | -1.530073 | 14 | -1.530073
135499/114 | injected | CC | 30 | BA | 1.780186 | 14 | -0.0614163 | 25 | -1.281893
135499/114 | injected | CC | 30 | BB | 0.6383598 | 14 | -1.330504 | 25 | -1.720264
135499/199 | control | NN | 5 | OO | 2.582126 | 12 | 0.3609115 | 12 | 0.3609115
135499/199 | control | NN | 5 | OA | 1.642093 | 12 | -0.1344349 | 1 | -0.354702
135499/199 | control | NN | 5 | OB | 2.548732 | 12 | 0.1279857 | 12 | 0.1279857
135499/199 | control | NN | 5 | AO | 4.18128 | 12 | 0.389451 | 12 | 0.389451
135499/199 | control | NN | 5 | AA | 3.792931 | 12 | 0.07567447 | 12 | 0.07567447
135499/199 | control | NN | 5 | AB | 4.240219 | 12 | 0.176034 | 12 | 0.176034
135499/199 | control | NN | 5 | BO | 2.899386 | 12 | 0.60125 | 1 | 0.2190344
135499/199 | control | NN | 5 | BA | 2.009025 | 12 | 0.2106945 | 1 | -0.4936566
135499/199 | control | NN | 5 | BB | 3.013777 | 12 | 0.3491737 | 12 | 0.3491737
135499/199 | control | CC | 12 | OO | 2.23527 | 5 | 0.0873382 | 5 | 0.0873382
135499/199 | control | CC | 12 | OA | 0.6103887 | 5 | 0.02307889 | 1 | -1.518239
135499/199 | control | CC | 12 | OB | 1.495947 | 5 | 0.05589518 | 5 | 0.05589518
135499/199 | control | CC | 12 | AO | 3.680073 | 5 | 0.1172458 | 5 | 0.1172458
135499/199 | control | CC | 12 | AA | 2.341304 | 5 | -0.237095 | 1 | -1.048068
135499/199 | control | CC | 12 | AB | 2.886143 | 5 | -0.03805575 | 5 | -0.03805575
135499/199 | control | CC | 12 | BO | 2.268979 | 5 | -0.106825 | 5 | -0.106825
135499/199 | control | CC | 12 | BA | 0.4962013 | 5 | -0.2743798 | 1 | -2.029208
135499/199 | control | CC | 12 | BB | 1.553023 | 5 | -0.2013968 | 1 | -0.5105905
135499/199 | injected | NN | 33 | OO | 1.093462 | 5 | -1.767113 | 5 | -1.767113
135499/199 | injected | NN | 33 | OA | 0.7614809 | 5 | -1.118331 | 1 | -1.349705
135499/199 | injected | NN | 33 | OB | 0.6309683 | 5 | -1.729812 | 5 | -1.729812
135499/199 | injected | NN | 33 | AO | 1.842328 | 5 | -2.618151 | 5 | -2.618151
135499/199 | injected | NN | 33 | AA | 2.097487 | 5 | -1.709657 | 5 | -1.709657
135499/199 | injected | NN | 33 | AB | 1.414777 | 5 | -2.511197 | 5 | -2.511197
135499/199 | injected | NN | 33 | BO | 1.101896 | 5 | -2.186472 | 5 | -2.186472
135499/199 | injected | NN | 33 | BA | 0.5402296 | 5 | -1.734311 | 1 | -2.066777
135499/199 | injected | NN | 33 | BB | 0.8769612 | 5 | -2.028309 | 5 | -2.028309
135499/199 | injected | CC | 33 | OO | 1.01991 | 12 | -1.389878 | 12 | -1.389878
135499/199 | injected | CC | 33 | OA | 0.1620554 | 12 | -0.7046376 | 1 | -2.087759
135499/199 | injected | CC | 33 | OB | 0.146222 | 12 | -1.165042 | 1 | -1.606484
135499/199 | injected | CC | 33 | AO | 1.591109 | 12 | -2.179274 | 12 | -2.179274
135499/199 | injected | CC | 33 | AA | 1.156003 | 12 | -1.300928 | 1 | -2.20719
135499/199 | injected | CC | 33 | AB | 0.7481351 | 12 | -1.914555 | 5 | -2.066889
135499/199 | injected | CC | 33 | BO | 0.8529123 | 12 | -1.704545 | 5 | -1.793333
135499/199 | injected | CC | 33 | BA | -0.307642 | 12 | -1.197861 | 1 | -2.957998
135499/199 | injected | CC | 33 | BB | 0.2551224 | 12 | -1.309059 | 1 | -2.125146
38709/86 | injected | NN | 1 | OO | -17.53402 | 6 | 0.5784147 | 6 | 0.5784147
38709/86 | injected | NN | 1 | OA | -15.06622 | 6 | 1.310186 | 6 | 1.310186
38709/86 | injected | NN | 1 | OB | -17.35907 | 6 | -0.5486882 | 6 | -0.5486882
38709/86 | injected | NN | 1 | AO | -17.95606 | 6 | 0.532624 | 6 | 0.532624
38709/86 | injected | NN | 1 | AA | -15.41242 | 6 | 1.27153 | 6 | 1.27153
38709/86 | injected | NN | 1 | AB | -17.54856 | 6 | -0.5063095 | 6 | -0.5063095
38709/86 | injected | NN | 1 | BO | -17.95974 | 6 | 0.4172202 | 6 | 0.4172202
38709/86 | injected | NN | 1 | BA | -14.93943 | 6 | 1.236651 | 6 | 1.236651
38709/86 | injected | NN | 1 | BB | -16.85724 | 6 | -0.4642097 | 6 | -0.4642097
38709/86 | injected | CC | 1 | OO | -25.67862 | 6 | -1.50381 | 6 | -1.50381
38709/86 | injected | CC | 1 | OA | -24.69805 | 6 | -0.7992812 | 6 | -0.7992812
38709/86 | injected | CC | 1 | OB | -26.52782 | 6 | -2.226132 | 33 | -5.193969
38709/86 | injected | CC | 1 | AO | -25.6466 | 6 | -1.454301 | 6 | -1.454301
38709/86 | injected | CC | 1 | AA | -24.86353 | 6 | -0.8498592 | 6 | -0.8498592
38709/86 | injected | CC | 1 | AB | -26.59018 | 6 | -2.195539 | 33 | -4.60681
38709/86 | injected | CC | 1 | BO | -25.34963 | 6 | -1.54919 | 6 | -1.54919
38709/86 | injected | CC | 1 | BA | -24.64882 | 6 | -0.8539178 | 6 | -0.8539178
38709/86 | injected | CC | 1 | BB | -26.02565 | 6 | -2.214158 | 33 | -5.292681
38709/167 | control | NN | 44 | OO | 3.571271 | 43 | 0.5582679 | 43 | 0.5582679
38709/167 | control | NN | 44 | OA | 5.076059 | 43 | 1.480877 | 43 | 1.480877
38709/167 | control | NN | 44 | OB | 0.23458 | 43 | 1.429361 | 43 | 1.429361
38709/167 | control | NN | 44 | AO | 3.978426 | 43 | 0.5328864 | 43 | 0.5328864
38709/167 | control | NN | 44 | AA | 5.119152 | 43 | 1.502349 | 43 | 1.502349
38709/167 | control | NN | 44 | AB | 0.04138903 | 43 | 1.474876 | 43 | 1.474876
38709/167 | control | NN | 44 | BO | 3.463342 | 43 | 0.5245652 | 43 | 0.5245652
38709/167 | control | NN | 44 | BA | 4.86341 | 43 | 1.439345 | 43 | 1.439345
38709/167 | control | NN | 44 | BB | -0.2871586 | 43 | 1.47089 | 43 | 1.47089
38709/167 | control | CC | 43 | OO | 3.288076 | 44 | 0.8355753 | 44 | 0.8355753
38709/167 | control | CC | 43 | OA | 4.009891 | 44 | -0.0292749 | 44 | -0.0292749
38709/167 | control | CC | 43 | OB | -1.853342 | 44 | 0.2197955 | 44 | 0.2197955
38709/167 | control | CC | 43 | AO | 3.819439 | 44 | 0.7818808 | 44 | 0.7818808
38709/167 | control | CC | 43 | AA | 3.869554 | 44 | -0.04908747 | 44 | -0.04908747
38709/167 | control | CC | 43 | AB | -1.862114 | 44 | 0.2013465 | 44 | 0.2013465
38709/167 | control | CC | 43 | BO | 3.148668 | 44 | 0.8623546 | 44 | 0.8623546
38709/167 | control | CC | 43 | BA | 3.514464 | 44 | -0.0567098 | 44 | -0.0567098
38709/167 | control | CC | 43 | BB | -2.309929 | 44 | 0.1897143 | 44 | 0.1897143
38709/167 | injected | NN | 6 | OO | -26.85867 | 44 | -30.36303 | 44 | -30.36303
38709/167 | injected | NN | 6 | OA | -27.04868 | 44 | -30.377 | 44 | -30.377
38709/167 | injected | NN | 6 | OB | -34.26268 | 44 | -33.21708 | 44 | -33.21708
38709/167 | injected | NN | 6 | AO | -27.24717 | 44 | -30.75859 | 44 | -30.75859
38709/167 | injected | NN | 6 | AA | -27.20701 | 44 | -30.74876 | 44 | -30.74876
38709/167 | injected | NN | 6 | AB | -34.61095 | 44 | -33.27428 | 44 | -33.27428
38709/167 | injected | NN | 6 | BO | -26.99207 | 44 | -30.21531 | 44 | -30.21531
38709/167 | injected | NN | 6 | BA | -26.9387 | 44 | -30.17652 | 43 | -30.21947
38709/167 | injected | NN | 6 | BB | -34.16448 | 44 | -32.65937 | 44 | -32.65937
38709/167 | injected | CC | 6 | OO | -29.296 | 43 | -32.706 | 43 | -32.706
38709/167 | injected | CC | 6 | OA | -30.47292 | 43 | -33.31537 | 43 | -33.31537
38709/167 | injected | CC | 6 | OB | -38.70997 | 43 | -35.43499 | 43 | -35.43499
38709/167 | injected | CC | 6 | AO | -29.68982 | 43 | -33.11366 | 43 | -33.11366
38709/167 | injected | CC | 6 | AA | -30.76118 | 43 | -33.75391 | 43 | -33.75391
38709/167 | injected | CC | 6 | AB | -39.06164 | 43 | -35.69628 | 43 | -35.69628
38709/167 | injected | CC | 6 | BO | -29.57278 | 43 | -32.64479 | 43 | -32.64479
38709/167 | injected | CC | 6 | BA | -30.59251 | 43 | -33.16196 | 43 | -33.16196
38709/167 | injected | CC | 6 | BB | -38.70615 | 43 | -35.09147 | 43 | -35.09147
38709/210 | control | NN | 37 | OO | 0.6069577 | 38 | 0.04728026 | 38 | 0.04728026
38709/210 | control | NN | 37 | OA | -0.2027799 | 38 | 0.4366095 | 43 | -0.9028945
38709/210 | control | NN | 37 | OB | -0.1180879 | 38 | 0.322374 | 43 | -0.0453104
38709/210 | control | NN | 37 | AO | 0.4376399 | 38 | 0.3767581 | 43 | -1.026102
38709/210 | control | NN | 37 | AA | -0.06384098 | 38 | 0.1166746 | 43 | -0.8802696
38709/210 | control | NN | 37 | AB | -0.9006599 | 38 | 0.6648353 | 42 | -0.9985385
38709/210 | control | NN | 37 | BO | 0.5867631 | 38 | 0.002083463 | 38 | 0.002083463
38709/210 | control | NN | 37 | BA | -0.521869 | 38 | 0.1493016 | 43 | -0.6850895
38709/210 | control | NN | 37 | BB | -0.1937621 | 38 | 0.4467041 | 43 | -0.3239092
38709/210 | control | CC | 43 | OO | 0.9648733 | 44 | 0.05471661 | 44 | 0.05471661
38709/210 | control | CC | 43 | OA | 1.674351 | 44 | 0.2608433 | 42 | 0.1789178
38709/210 | control | CC | 43 | OB | 0.5580088 | 44 | 0.260389 | 42 | 0.08768701
38709/210 | control | CC | 43 | AO | 1.905798 | 44 | 0.3218083 | 42 | 0.1135724
38709/210 | control | CC | 43 | AA | 1.417955 | 44 | 0.01022941 | 44 | 0.01022941
38709/210 | control | CC | 43 | AB | 0.7743185 | 44 | 0.5345108 | 42 | 0.05389035
38709/210 | control | CC | 43 | BO | 1.106045 | 44 | 0.1343576 | 44 | 0.1343576
38709/210 | control | CC | 43 | BA | 0.8445731 | 44 | 0.0699598 | 44 | 0.0699598
38709/210 | control | CC | 43 | BB | 0.4844152 | 44 | 0.4047801 | 42 | 0.05094321
38709/210 | injected | NN | 10 | OO | -1.278961 | 44 | -1.651422 | 44 | -1.651422
38709/210 | injected | NN | 10 | OA | -0.4675567 | 44 | -1.05552 | 43 | -1.311905
38709/210 | injected | NN | 10 | OB | 0.4891716 | 44 | 1.094002 | 11 | -0.05111841
38709/210 | injected | NN | 10 | AO | -0.6874964 | 44 | -1.750902 | 43 | -1.910147
38709/210 | injected | NN | 10 | AA | 0.6331609 | 44 | -0.03735221 | 43 | -0.1395908
38709/210 | injected | NN | 10 | AB | -0.6275364 | 44 | 0.1314655 | 42 | -0.5968084
38709/210 | injected | NN | 10 | BO | 0.9487243 | 44 | 0.6640049 | 9 | -0.03459097
38709/210 | injected | NN | 10 | BA | 0.9981083 | 44 | 0.6939879 | 4 | 0.05466562
38709/210 | injected | NN | 10 | BB | -0.3214099 | 44 | -0.03993459 | 4 | -0.42226
38709/210 | injected | CC | 10 | OO | -1.31334 | 44 | -2.23426 | 44 | -2.23426
38709/210 | injected | CC | 10 | OA | -0.859138 | 44 | -2.088403 | 43 | -2.253473
38709/210 | injected | CC | 10 | OB | -0.5804478 | 44 | -0.8633297 | 43 | -1.09584
38709/210 | injected | CC | 10 | AO | -1.263211 | 44 | -2.938511 | 43 | -3.090781
38709/210 | injected | CC | 10 | AA | -0.225454 | 44 | -1.432682 | 44 | -1.432682
38709/210 | injected | CC | 10 | AB | -1.553827 | 44 | -1.540755 | 42 | -2.112867
38709/210 | injected | CC | 10 | BO | 0.184095 | 44 | -1.03026 | 44 | -1.03026
38709/210 | injected | CC | 10 | BA | -0.1246093 | 44 | -0.953699 | 44 | -0.953699
38709/210 | injected | CC | 10 | BB | -0.6322437 | 44 | -0.5363188 | 42 | -0.911752
