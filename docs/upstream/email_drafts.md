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
Status: SUPERSEDED by EMAIL-002 v2 below (kept for the record)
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

### EMAIL-002 v2 (final draft): dataset links, generating code version, terms of use
Status: SENT 2026-11-16 (about 08:06 IST) by Srijeet to ml4-sci@cern.ch. The list returned one delivery failure for a
single list member whose mailbox is inactive (not the list itself); no resend needed. No reply yet. Facts re-checked
2026-11-16 before sending: the
Model I-III Drive links still return 404; ML4SCI/DeepLense unchanged since `0f17e80`; DeepLenseSim issue #5 and PR #9 still open)
To: ml4-sci@cern.ch
Subject: [DeepLense] DeepLenseSim Model I-IV datasets: current download links and generating code version

Dear ML4SCI DeepLense team,

I hope you are well. I am Srijeet Prasad Banerjee, a third-year B.Tech (Information Technology) student at
Guru Nanak Institute of Technology, Kolkata, working on machine learning for astrophysics. Following the
contribution guidelines in the DeepLense README, I am writing before opening any issue or pull request.

1. Research area: I am studying how DeepLense-style dark-matter substructure classifiers hold up under more
   realistic observing conditions (instrument blur and noise, realistic sources and substructure populations),
   including how reliable their predicted confidence remains. As a first step I am reproducing the standard
   three-class baseline (no substructure, CDM subhalos, axion vortices).

2. Project directory: DeepLenseSim (github.com/mwt5345/DeepLenseSim, folders Model_I to Model_IV) and the
   ML4SCI/DeepLense classification projects that use these datasets, e.g.
   Transformers_Classification_DeepLense_Kartik_Sachdev, DeepLense_Classification_Transformers_Archil_Srivastava
   and Domain_Adaptation_for_DeepLense_Marcos_Tidball.

3. Questions:
   a. The Google Drive links for the Model I-III train and test sets in the DeepLenseSim READMEs currently return
      "not found" (also reported in DeepLenseSim issue #5), and the Model IV README has no links. Is there a
      current official location for these files, or for the GSoC Common Test data?
   b. Which code version generated the published Model II and Model III files? At the latest DeepLenseSim commit,
      `simple_sim_2` computes the noise but does not add it (DeepLenseSim PR #9 proposes a fix), and
      `set_instrument` has no HST branch, which the Model III script requests. I would like to describe the data
      accurately in my work rather than guess.
   c. Under which terms may the datasets be used and cited in a publication?

4. Background: I am first author of a calibrated period-alias resolver for TESS light curves, currently submitted
   to the Astronomical Journal (code: github.com/bytes06runner/exo_gargantua). In the meantime I am regenerating
   Model-I-like data with a seeded re-implementation of the DeepLenseSim recipe, so that my results are
   reproducible.

5. Contribution I can offer: once I can match the official files, a short data note (file counts, image shapes,
   checksums and noise statistics) that the project could link from the READMEs, if that would be useful. I will
   not propose any change without your agreement.

Thank you very much for your time and for maintaining DeepLense.

Best regards,
Srijeet Prasad Banerjee
B.Tech (Information Technology), Guru Nanak Institute of Technology, Kolkata
GitHub: github.com/bytes06runner

