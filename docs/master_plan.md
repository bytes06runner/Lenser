# Master plan (2026-11-16, Account A; statuses updated 2026-11-16 by Account B; Srijeet: no deadline, aim for the strongest honest result)

This is the long-form plan behind `docs/HANDOFF.md`. It supersedes the order of work in
`docs/roadmap.md` where they differ. Nothing here is a result. Items marked **[in scope, D-036]** change the
size of the study and need Srijeet's yes before work starts; everything confirmatory is fixed in the
P4 pre-registration before any model sees a shifted test set (rules 2, 3).

## 1. What we are building (one paragraph)

Neural networks are trained on simulated pictures of gravitationally lensed galaxies to say which kind
of dark matter bent the light. We build a **trust test** for them: (a) a simulator we control and can
re-run exactly, (b) a ladder of increasingly realistic images, (c) a physical yardstick, the
*information limit*, that says for every image how much dark-matter signal is really there, and
(d) measurements of whether each network's accuracy, stated confidence and "I don't know" behaviour
follow that yardstick, before and after the usual repairs. We do not detect dark matter and do not
claim to.

## 2. The upgrades, and why each one matters

| # | Upgrade | Plain meaning | Why it makes the result stronger | Status |
|---|---|---|---|---|
| U1 | Sound baselines | Train the CNN and the transformer properly (both pretrained, plus a from-scratch CNN), 5 seeds each | Conclusions about honesty are worthless if the models are under-trained; 5 seeds give ensembles and a seed spread | Baselines trained and audited (P3, D-040, D-043, D-044); final 5-seed recipe to fix in P4 §10.1 |
| U2 | Information limit, oracle version | Signal-to-noise of the dark-matter effect for an observer who knows everything else | A physical ground truth for "should the model be sure here?" | Done for the P3 test split (`results/p3/oracle_snr_v1.json`) |
| U3 | Information limit, marginalised version **[in scope, D-036]** | The same, after removing the part of the signal that a slightly different lens or source could imitate (a Fisher-matrix projection using small changes of every lens and source parameter) | The oracle is too generous; this is the honest limit for an observer who does not know the lens. The gap between oracle and marginalised limit measures the lens-source degeneracy itself | Done: linear projection + non-linear refit, toy-tested; results for the P3 test split (`results/p3/information_v1.json`, D-038); real-galaxy nuisance set open |
| U4 | Physical dark-matter populations **[in scope, D-036]** | Replace the recipe's 25 heavy point masses by a properly normalised population of extended subhalos (pyHalo), and line-of-sight halos | Tests claim C2: is the benchmark's cold-dark-matter class easy only because of unphysical clumps? Without this, C2 cannot be stated | pyHalo 1.4.6 populations in the simulator (D-039; host mass fixed in D-044); C2 information run v2 on Kaggle |
| U5 | Realistic observing conditions | Euclid-like and HST-like blur and noise from published instrument settings, with noise actually added | The rungs must mean something to an astronomer | Instrument-derived settings (Euclid VIS, HST F160W) from lenstronomy (D-038); resampling to the R0 grid in `lenser.sim.resample` |
| U6 | Real galaxy shapes as sources | Licensed real galaxy images instead of smooth blobs, split by galaxy so none is shared between training and testing | The most cited weakness of simulations | COSMOS sources with measured smooth twins and disjoint galaxy pools (D-042, D-044); sample downloaded and inventoried |
| U7 | Dose-response ladders **[in scope, D-036]** | Several strengths of every realism factor, not one step | Shows where honesty breaks and lets each curve be read against the information limit | Candidate severities scored by the information limit on a design split (Kaggle, v1 + v2); choice in P4 §10.2 |
| U8 | Shortcut controls | Classes matched in trivial statistics; a lensing-blind classifier as a floor | Shows the networks use lensing, not quirks | Descriptive evidence of the ring-size shortcut (P3 join); predictions P-1..P-5 committed; controls to fix in P4 |
| U9 | Evaluation that cannot be gamed | Proper scores first, debiased calibration error, risk-coverage areas, paired statistics, multiple-test correction | Reviewers cannot dismiss the numbers as estimator artefacts | Library written and tested; sample sizes by script (`results/p4/power_v2.json`); estimators fixed in the P4 draft |
| U10 | Repairs, including one of our own | Temperature scaling, ensembles, augmentation, one domain-adaptation method, plus calibration that uses the recorded observing conditions | Answers "do fixes restore honesty or only accuracy?", measured against the information limit | P6 |
| U11 | Label-free look at real lenses **[in scope, D-036]** | Run frozen models on real lens cutouts and report only confidence and abstention | Shows whether real images look in-distribution; cannot validate anything | Later list |
| U12 | Independent replication | The other account re-derives every headline number from raw files in a clean clone; a human expert reads the physics | Catches our own mistakes before a referee does | Every phase audit; expert via EMAIL-001 after P5 |

## 3. Order of work

1. **Finish P3.** Pull the simulator job and the v2 diagnostic; P3 results page (baselines, post-hoc
   v2, oracle section); join oracle signal to test logits as a descriptive figure; propose the final
   training run (U1) with a GPU estimate; P3 audit.
2. **P3b: simulator upgrades** (U4, U5, U6), each as a preset with tests and a data card, each checked
   against the upstream recipe and the literature through the scripted search. No model is evaluated
   on any of them yet.
3. **P3c: the information limit done properly** (U3): design note with the maths in plain words,
   toy-case tests where the answer is known, then the test split.
4. **P4: pre-registration.** Rungs and severities (U7), controls (U8), metrics and statistics (U9),
   the claims C1-C4 as hypotheses with what would count against them, fixes (U10). Seal test sets,
   train and freeze the final models (U1), tag.
5. **P5: evaluation.** Every rung, every model, against both information limits.
6. **P6: fixes.** Pre-registered comparisons; everything else labelled post hoc.
7. **P7: papers.** Workshop version (headline: the information-limit yardstick and the ladder),
   then the journal version with the full set.
8. **P8: GSoC pack and upstream drafts** (Srijeet sends everything).

## 4. What would make this a result people cite (and what would not)

- Strong if: confidence and abstention are shown against a physical limit across a ladder, with a
  clear answer to which repairs restore honesty, and the benchmark's cold-dark-matter class is shown
  (with a physical population) to depend on unphysical clumps.
- Still publishable if the answer is boring (models stay honest): a pre-registered null with a
  physical yardstick is rare and useful.
- Not allowed whatever happens: "first", "solves", "state of the art", statements about real dark
  matter (rules 6, 12). A breakthrough is something readers decide; we supply evidence.

## 5. Risks to watch

- U3 may be hard (degeneracies make the Fisher matrix ill-conditioned). Fall-back: report the oracle
  limit only and say it is an upper bound.
- U4 can make the cold-dark-matter class nearly invisible; then the three-class task itself changes.
  That is a finding, but it needs a decision on how the ladder treats it (P4).
- Scope: twelve upgrades is a lot. The pre-registration is the place to cut; nothing is run "just to see".
- Compute: Kaggle allows two GPU sessions and a weekly quota; estimate before every full run.
