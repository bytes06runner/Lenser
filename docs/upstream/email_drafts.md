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
