# How much of the local ranking was already present without an injection?

D-324 · [Archive](../../results/p6/s3_arc_neighborhood_v1.json) · [Nearest template check](P6_arc_proximity.md). Hold the injected joint_base winner and nearest position fixed in each disk. Positive margins favour that winner. Use the smaller mass.

The control already favoured that position over the nearest in 6/6. The injection narrowed the margin in 6/6. Adding the lens mixture narrowed the injected margin in 4/6.

The local winner was within the original radius in 5/6 injected images and 4/6 controls. Each uses its own winner. Control distances refer to the paired injection coordinate. The disks were selected near that coordinate. There is no alarm threshold here. These counts cannot measure recovery.

Galaxy | Site | Stream | Nearest | Winner | Control in radius | Injected in radius | Control target | Control exterior | Paired target | Paired exterior | Control gap | Paired change | Injected gap | Lens mixture change
---|---:|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:
135499 | 113 | A | 113 | 146 | True | True | +0.282187 | -0.011703 | -0.082837 | +0.024510 | +0.270484 | -0.058327 | +0.212157 | +0.000009
135499 | 114 | A | 113 | 146 | True | True | +0.222995 | +0.003792 | -0.065237 | -0.001381 | +0.226787 | -0.066618 | +0.160168 | +0.000003
135499 | 113 | B | 113 | 26 | True | True | +1.205030 | -0.081671 | -0.190443 | -0.010126 | +1.123359 | -0.200569 | +0.922791 | -0.000084
135499 | 114 | B | 113 | 116 | False | False | +0.968775 | -0.022874 | -0.120596 | -0.001760 | +0.945901 | -0.122356 | +0.823546 | -0.000567
38709 | 210 | A | 51 | 241 | False | True | +3.434841 | +0.838275 | -1.141844 | -0.066599 | +4.273116 | -1.208443 | +3.064673 | -0.055366
38709 | 210 | B | 51 | 241 | True | True | +3.584772 | +0.714222 | -0.836099 | -0.089851 | +4.298994 | -0.925951 | +3.373043 | -0.249385

Control target plus control exterior gives the control gap. Adding the paired changes gives the injected gap. Lens mixture change is a separate comparison. Shared control structure includes reconstruction error, noise and template penalties.
