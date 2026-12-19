# Does restarting the lens fit preserve location information?

D-304 · [Design archive](../../results/p6/s3_arc_modes_v1_design.json) · [Restart pairs](../../results/p6/s3_arc_starts_pairs_v1.json). Previously examined development simulations. No calibrated detections.

COSMOS | Method | Control start | Injected start | Control peak | Injected peak | Error (″) | Near gap | Companion difference
---|---|---|---|---:|---:|---:|---:|---:
40818 | original | original | original | 3.00749 | 5.02899 | 1.84544 | -4.63535 | 1.80596
40818 | restart | original | rigid | 3.00749 | 5.62572 | 1.84544 | -5.41476 | 0.42919
135499 | original | original | original | 1.56496 | 2.79889 | 1.83520 | -1.36793 | 0.27062
135499 | restart | flexible | circular | 1.51518 | 2.71950 | 1.83520 | -1.22832 | 0.30038
38709 | original | original | original | 9.20152 | 3.01070 | 0.19161 | 0.30460 | 8.61465
38709 | restart | original | original | 9.20152 | 3.01070 | 0.19161 | 0.30460 | 8.61465

Near means within 0.3 arcseconds. Gap is the best nearby score minus the best distant one. Difference subtracts the control at the same mass and site as the best nearby injected candidate. It includes different noise and separate fits. The detector receives only one image. Positions and companions enter the readout after the search.
