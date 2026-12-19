# What limits the angular search?

D-299 · [Paired development screen](P6_arc_modes.md). The same fixed cutoffs and original maps are used below. Supplied sites enter only after scoring.

Method | Hit | Nearby clears but loses | Nearby wins below cut | Neither | Control and injection both alarm | Same winning location
---|---:|---:|---:|---:|---:|---:
expanded | 1 | 0 | 0 | 23 | 1 | 0
original | 0 | 0 | 3 | 21 | 0 | 0

Neither means the best nearby candidate is below or at the cutoff and loses to a distant candidate. The distant candidate may itself be below cutoff.

Method | Expected accidental overlaps | Count tail | Leave-one-out cutoff range | Hit range
---|---:|---:|---:|---:
expanded | 0.1344 | 0.1284 | 9.7979–9.8545 | 1–1
original | 0.0000 | 1.0000 | 11.6376–19.9338 | 0–1

The geometric reference redraws positions uniformly in the simulated annulus with alarm sites held fixed. Leave-one-out drops each calibration galaxy in turn at fixed flag budget. Neither calculation is a new decision rule or independent validation.
