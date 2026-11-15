# Email drafts to ml4-sci@cern.ch

Upstream asks for an email **before** any pull request. Never sent by the assistant.

## Template

```
### EMAIL-NNN: <subject>
Status: DRAFT - not sent
To: ml4-sci@cern.ch
Subject: [DeepLense] <project directory or research area>: <short topic>

Dear ML4SCI DeepLense team,

1. Scientific question / idea: <two or three sentences>
2. Project directory or research area: <exact folder name, e.g. Domain_Adaptation_for_DeepLense_Marcos_Tidball/>
3. My background: <one short paragraph; link to the public repo or paper only if Srijeet wants>
4. Contribution I would like to make: <what, how it was tested, size of the change>

<Optional: link to a reproducibility issue draft that is already filed>

Best regards,
Srijeet Prasad Banerjee
```

## Drafts

### EMAIL-001: Calibration and abstention of DeepLense substructure classifiers under realism shifts
Status: DRAFT - not sent. Suggested timing: after the P3 baseline exists, so the email can point to a working reproduction.
To: ml4-sci@cern.ch
Subject: [DeepLense] Dark-matter substructure classification / Domain_Adaptation_for_DeepLense_Marcos_Tidball: calibration under realism shifts

Dear ML4SCI DeepLense team,

1. Scientific question / idea: When DeepLense-style substructure classifiers (no substructure / CDM subhalos / axion-like) are evaluated on progressively more realistic images (survey-like PSF and noise, real galaxy sources, line-of-sight halos), how do their calibration and their ability to abstain change, and do fixes that recover accuracy (temperature scaling, ensembles, augmentation, domain adaptation) also recover honest confidence? I plan a pre-registered stress test with paired statistics.
2. Project directory or research area: dark-matter substructure classification; closest existing folder `Domain_Adaptation_for_DeepLense_Marcos_Tidball/` (accuracy and AUROC under a harder target dataset). I would like to ask whether anyone in the group is already working on calibration or selective prediction for this task, so I do not duplicate ongoing work.
3. My background: third-year B.Tech IT student (Guru Nanak Institute of Technology, Kolkata) working in ML/DL; first author of a calibrated period-alias resolver for TESS light curves (submitted to the Astronomical Journal). <Srijeet: add or remove links as you prefer.>
4. Contribution I would like to make: an open, reproducible benchmark (code, data-generation scripts, frozen models, every number reproducible from scripts), plus any small fixes to existing folders found while reproducing baselines, coordinated with you first. <Srijeet: add the P3 reproduction result once it exists.>

Best regards,
Srijeet Prasad Banerjee

### EMAIL-002: Current download links for DeepLense Model I-IV and the code version that made them
Status: DRAFT - not sent (Srijeet decides whether and when; it can be merged into EMAIL-001)
To: ml4-sci@cern.ch
Subject: [DeepLense] DeepLenseSim Model I-IV datasets: current links and generating code version

Dear ML4SCI DeepLense team,

1. Scientific question / idea: I am reproducing a DeepLense substructure classifier as the in-distribution
   baseline for a study of calibration under realistic observing shifts. The Google Drive links for the Model I-III
   train and test sets in the DeepLenseSim READMEs return "not found" (checked 2026-11-15), as also reported in
   DeepLenseSim issue #5, and the Model IV README has no links.
2. Project directory or research area: DeepLenseSim (github.com/mwt5345/DeepLenseSim, Model_I to Model_IV) and the
   classification folders of ML4SCI/DeepLense that use these datasets.
3. Questions:
   a. Is there a current official location for the Model I-IV train/test files (or the GSoC Common Test data)?
   b. Which code version generated the published Model II and III files? At the latest DeepLenseSim commit the
      `simple_sim_2` function does not add the computed noise (DeepLenseSim PR #9 proposes a fix) and
      `set_instrument` has no HST branch, so I would like to describe the data accurately rather than guess.
   c. Under which terms may the datasets be redistributed or used in a publication (with citation)?
4. Contribution I would like to make: once I can match the files, a short data note (sizes, shapes, checksums,
   noise statistics) that the project could link from the READMEs, if useful. No changes without your agreement.

Best regards,
Srijeet Prasad Banerjee
