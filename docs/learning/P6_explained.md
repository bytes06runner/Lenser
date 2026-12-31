# P6 explained: trying to repair the models, then testing better repairs on new exams (D-117 to D-145)

For Srijeet. DRAFT, started 2026-11-28 while the last stage-2 data were rendering. Sections 1-4 cover stage 1 (the
five registered fixes) and the design of stage 2. Section 5 is filled in only after the stage-2 confirm run and the
final P6 audit. No numbers are typed here: read them in the results files (rule 1). Claims you may use:
`docs/claims.md` C019-C022 once the P6 audit has marked them PASS, with their exact wording.

## 1. Stage 1: the five registered fixes, and what they did

Pre-registration (`prereg-v1`, amendment A5) named five repairs before any result existed. Each one was run exactly as
written, including the ones that came out badly. A fix that fails as registered is a finding, not a mistake to hide
(D-127).

| Fix | What it does, in plain words | What happened (files) |
|---|---|---|
| 1. Temperature scaling | divide the logits by one number T, chosen on clean validation images, so confidence matches accuracy there | `results/p6/s5_fix1_fix2_v1.json`, `posthoc_v1.json`. Helps the pretrained ResNet and the ViT; makes the scratch ResNet worse, because its pooled T is below 1 (it sharpens instead of softening) |
| 2. Deep ensemble | average five networks trained from different seeds | same files. Always better than the average member, but convexity guarantees that, so only the size of the gain says anything |
| 3. Augmentation | train on images with random blur, noise and lens changes | Kaggle GPU run `lenser-p6-fix3-aug-v1-s1` (frozen, `fixes-frozen-v1`); S5 on the sealed v1 ladder after `prereg-v2`: `results/p6/s5_fix3_fix4_v1.json` |
| 4. Domain adaptation (DANN) | train the network so a "which domain is this?" detector cannot tell clean from realistic images | `results/kaggle/p6_fix4_dann_v1/v1/results.json`, `results/p6/dann_probe_v1.json`, S5: `results/p6/s5_fix3_fix4_v1.json`. The built-in detector is fooled, but a fresh simple detector still tells the domains apart perfectly: the information was hidden, not removed |
| 5. Condition-aware temperature | a temperature that depends on the known blur width and noise level | `results/p6/s5_fix5_v1.json`. Helps on blur and noise rungs (mostly by moving towards "one third each"), hurts on the lens, source, dark-matter and line-of-sight rungs |

**The headline (C022, post hoc):** on almost every shifted exam, every uncorrected ensemble's Brier score is at or
above that of a model that always says "one third each" (Brier 2/3 for three classes). In plain words, under almost
every shift the models' probabilities are worse than honestly saying "I don't know".

*Analogy:* a weather forecaster who says "90% rain" every day of a drought is worse than one who always says "no
idea, 50/50". The first one sounds sure but misleads you.

## 2. Looking inside the networks (D-129 to D-132, post hoc)

- **Realistic dark matter looks like no dark matter to them.** On the pyHalo (F5) and line-of-sight (F6) exams, the
  true cdm images sit closest to the no-substructure group in the network's internal features. So the network's
  confidence cannot warn about them. A different signal can: how unfamiliar the image is to the network (the
  relative Mahalanobis score, below). It ranks the ResNets' mistakes much better than their confidence does.
- **The telescope-style exams fail for a mundane reason.** After the standard per-image brightness scaling, those
  images look much more contrasty than the training images. That is a preprocessing mismatch, not harder physics.
  Stage 2 adds a control exam (C2) to test exactly this.

## 3. Why a second stage, and why it is separately locked

Changing stage-1 fixes after seeing their results would be the real flaw (rule 2). So better repairs are tested in
stage 2, which has:
- its own written plan (`docs/preregistration_v2.md`, tag `prereg-v2`);
- its own locked models (`models-frozen-v2`, strictly after `prereg-v2`);
- a FRESH sealed test ladder (v2: new seeds, new held-out real galaxies, 25 rungs, seals committed before the tag).
  The v1 exams become a declared development set: we may look at them to design methods, and §8 of the plan lists
  every choice informed that way.

*Analogy:* stage 1 exams were used as practice papers. The real exam for stage 2 is a brand-new paper nobody has
seen, set before the students study.

## 4. The stage-2 methods and checks, in plain words

| Name | Idea | Plain words |
|---|---|---|
| M0 | baseline | the frozen stage-1 ensembles, unchanged |
| M1 | feature-gated abstention | measure how unfamiliar each image is in the network's features (relative Mahalanobis: distance to the nearest class group minus distance to a broad "everything" group). Refuse any image less familiar than 80% of clean validation images; score the rest. How many images it refuses depends on the exam: on clean images about a fifth, on far-shifted exams most or all of them |
| M2 | last-layer Laplace | treat the last layer's weights as uncertain (a bell curve around the trained values), so predictions get less sure far from the training data |
| M3 | guarded temperature | dropped before the tag (D-148): it had no confirmatory test. Listed only so the numbering makes sense |
| M4 | calibrate-then-pool | scale each member's temperature first, then average (the order that worked better in stage 1) |
| M5 | domain-randomised training | retrain the pretrained ResNet on images with randomly varied blur, noise, lens population and source brightness, with whole shift families held out to test true generalisation |
| M6 | M5 + M1 | both together |
| K1 | in-domain reference | train one model directly on each hard family's own images: how good could a model be if it had seen this shift? |
| K2 | separability check | train on pyHalo images: can this network tell realistic dark matter from none at all? If not, no repair could help on F5 |

**The main score** is the worst-class Brier: the Brier score of the class the model does worst on. It stops a method
from looking good by softening one class's mistakes while the other two stay broken.

**When does a method count?** (plan §4-§5)
- It **helps** on an exam if it is significantly better than its comparator: a paired bootstrap test, Holm-corrected
  for the many exams, with images resampled in whole galaxies where real galaxies are reused. At least 4 of the 5
  seeds must also point the same way.
- A significant change smaller than a pre-set minimum (0.01 in worst-class Brier, or 10% of the comparator's
  AUGRC for M1/M6) is labelled **negligible change**, not helps (D-151).
- It **fixes** the exam if, in addition, its worst-class Brier is clearly below the pre-set bar of 0.60 (safely
  better than the uniform 2/3).
- A family (for example "blur") is fixed if most of its severities are fixed.
- The verdict is "yes, post hoc" if one post-hoc method fixes at least 5 of the 10 families on the pretrained
  ResNet and at least 3 on each other network. It is "yes, by retraining" if M5 or M6 fixes at least 3 of the 5
  families it never saw in training.
- Either way, the method must not make clean images (R0) worse beyond a small, pre-set margin.

## 5. Stage-2 results in plain words (all audited; numbers live in the results files and generated pages)

Every sentence below restates a PASS claim from `docs/claims.md` (claim ID in brackets). No number is typed here: the
figures are in `results/p6/stage2_stats_confirm_v1.json`, `results/p6/stage2_checks_v1.json` and the generated
diagnosis page `docs/generated/P6_diagnosis.md`.

- **The registered answer is "no" (C023).** None of the after-the-fact repairs (abstention M1, Laplace M2,
  calibrate-then-pool M4) fixed enough exam families, and neither did retraining on randomised images (M5, M6).
  M5 also lost accuracy on clean images (R0), which the plan forbids. Analogy: a student drilled on blurry, noisy
  photos got better at blurry photos, worse at clean ones, and no better at kinds of photo never shown in class.
- **M1's two "fixes" are a loophole, not a success (C023, post hoc).** On the realistic dark-matter exams, M1
  refused almost every true cdm image, so the images it did answer were easy. It did not learn to spot realistic dark
  matter.
- **The stage-1 finding replicated on brand-new images (C024).** The uncorrected models do no better than a uniform
  guess, by Brier score, on almost every shifted exam. A finding that survives a fresh sealed test is much stronger
  than one seen once.
- **The information is there (C025, C026).** A network trained on one family's hardest shift (K1) does far better on
  it than the frozen model, and a network trained on realistic dark matter (K2) tells it apart from no dark matter.
  So the failure is about what the models were trained on, not about a limit of the images. Caveat for K2: its lens
  is fixed, so it may lean on knowing the lens exactly.
- **The pixel grid matters (C027).** Simply resampling clean images onto the Euclid pixel grid makes every model
  worse; restoring the clean images' contrast does not undo this. So the earlier "it's the contrast" idea is not
  supported.
- **M5 helps where it trained, and only there (C028, C029, post hoc).** On the shift families in its training it
  is labelled fixes or helps and almost never makes confident errors; on families it never saw it only helps. H-M5c
  (that M5 beats the earlier augmentation fix-3) is not supported. On the Euclid exam M5 looks worse than fix-3 when
  the five seeds are pooled, but the seeds disagree, so this is read with care.

**What this means for the next step.** The fair conclusion is narrow: these repairs, trained this way, do not make the
classifiers trustworthy under realistic shifts. The diagnosis (D-155, corrected by D-157) points at gaps in the
training data (real and lumpy galaxies, realistic dark-matter populations, line-of-sight halos, instrument grids)
and at too few clean training images. Those are hypotheses. Stage 3 (D-158) tests them on a new sealed exam.

**How the README shows results (D-152).** `scripts/make_readme.py` reads the committed results files and the
claims register and rewrites one marked section of `README.md`, plus two figures. Think of it like the paper's
auto-generated macros: nobody types a number into the README, and `tests/test_readme.py` fails if the section and
the files disagree. Only claims whose audit says PASS are written out in full.

## 6. Questions (answers at the bottom)

1. Why is a fix that made things worse still reported, unchanged?
2. Why does averaging five models "always help", and why is that not impressive on its own?
3. The DANN detector was fooled. Why does that not mean the domains now look the same to the network?
4. Why can a network's softmax confidence never flag the realistic dark-matter images, while an unfamiliarity score can?
5. Why does stage 2 need brand-new test images instead of the v1 ladder?

---
---
---

**Answers**

1. Because it was registered before the results. Changing or dropping it afterwards would let us pick only the good
   outcomes, which is exactly the bias pre-registration exists to stop. A registered failure is evidence.
2. The log loss and Brier score are convex: the score of an average is at most the average of the scores (Jensen's
   inequality). So the ensemble cannot lose to its average member; only how much it wins is informative.
3. Because a fresh, simple detector trained afterwards on the same features still separates them. The network
   learned to defeat one particular adversary, not to remove the difference.
4. In feature space those images sit next to the no-substructure group, so the classifier is confidently "no_sub".
   But they are a bit less typical than real training images, and a distance-based score sees that.
5. We used the v1 results to choose and tune stage-2 methods. Testing on the same images would reward tuning to
   those images. A fresh, sealed ladder gives an honest test.

## What if the best guess is close, but the detector stays quiet?

Imagine tracing the edge of a bright arc in a galaxy image. A small halo
moves light across that edge. The same movement across a uniformly lit
patch would make less visible difference. Real galaxies have their own
knots and sharp edges, so even an image without a halo can fool the search.

D-226 lets some residual patterns be explained by changes to the background
galaxy. D-227 gives less weight to places where the original fit was poor.
Both test the full image against cutoffs learned from separate negative
examples. Neither met its detection goal.

D-228 asks a narrower question. Given that a halo was added, how often is
the best guess close to its position? Compare that with the same question
on another noisy picture of the same lens with no halo added. The search
has to pick a spot either way. In the [repeat](../generated/P6_position_repeat.md)
the halo genuinely helped point the search near selected sharp edges.
Only the [alarm test](../generated/P6_repeat_detection.md) also asks whether
the image gave enough reason to announce a detection. That remains open.

## Why compare different arcs of one galaxy?

A gravitational lens can show different views of the same background
star-forming region, sometimes with a mirror reversal. An extra bright
knot in the background should contribute to all those views. A small
halo can bend the light of one view more strongly. D-230 looks for this
difference within a single exposure.

We compare the light left over after fitting the galaxy. Each view can
have different magnification, so even two rays that meet at the same
point may gather light from different surroundings. The comparison
with scrambled pairs checks whether matching matters. A separate
negative image checks how often an alarm fires without a halo.

D-231 repeats the calculation with the simulated truth available only
for diagnosis. It checks how much true signal remains after subtracting
the views and fitting the main lens. See the [method](../research/P6_conjugate.md)
and the [signal audit](../generated/P6_arc_replay.md).

### What if the same signal is visible in both views?

Subtracting the views can erase it. D-232 keeps the difference and a
second weighted combination containing the information that subtraction
would discard. The two combinations can reconstruct the starting values.
This is like choosing new axes to describe the same measurements. It can
matter because the scoring rule discounts unusually large errors along
each axis. The [comparison](../generated/P6_arc_basis.md) also tests
unmatched pixels, scrambled matches and the original axes.

### Can the search point closer yet still miss a halo?

Yes. The detector has to choose a location even on an image without a
halo. An alarm also requires that the evidence beat a cutoff set using
other galaxies without halos. Searching more places can raise that cutoff.

We corrected a position-dependent multiplier in the old score. A separate
calculation refitting the local lens and galaxy adjustments agreed with
the correction. The [fresh comparison](../generated/P6_refined.md) still
missed the random targets. In a [simulation check](../generated/P6_signal_budget.md),
much of what the halo changed could also be explained by adjusting the
main lens. That is why the next question is whether other parts of the
image can constrain those adjustments.

### Is predicting the background enough?

A method can describe ordinary images better on average and still
struggle with the unusual cases that trigger false alarms. We tested
whether faraway guesses in the same image can predict a mistaken peak.
The [result](../generated/P6_map_guarded.md) shows why we must count
false alarms as well as measuring average error.

We also covered a patch before fitting the galaxy. A border around the
patch keeps the same blurred detector cells from entering the fit and
the test. We then asked whether adding the simulated halo at the supplied
location made the predicted light closer to the observed light. Supplying
the location is a diagnostic privilege. Even a good result here would
need a separate test where the model has to find the location itself.

### Can separate arcs expose a small halo?

Imagine seeing a bright knot twice, flipped in one view. Changing the
galaxy to explain the knot in one arc changes the prediction in the
other arc too. A halo may bend those views differently. Our method
links them through the same background brightness grid. It also lets
the main lens move a little because that can mimic a halo.

The [uncertainty comparison](../generated/P6_arc_prediction.md) asks
how much trust to put in the predicted light inside a hidden patch.
It lets the extra mass affect the rest of the image as well. Getting
the uncertainty right can improve the score without changing the
predicted brightness. The [blind search](../generated/P6_arc_search.md)
asks a harder question. Can a model given only a noisy image raise
an alarm in the right place while staying quiet on no-halo images?
The [targeted repeat](../generated/P6_arc_repeat.md) supplies the
position, so its ranking cannot answer the blind question.

### What did the extra view change?

The uncertainty estimate helped explain why hidden pixels are hard
to predict. The first apparent improvement in ranking did not repeat
on new galaxies. We also found that a shortcut in the last calculation
allowed negative light. Enforcing the original limits fixed that issue
for the [selected positions](../generated/P6_arc_bounded.md). It raised
scores even without a halo. A model can describe light more physically
and still confuse galaxy features with evidence for extra mass.

### Can the search find the right spot?

Imagine drawing the background galaxy on a sheet of graph paper.
If the paper is too small, some of the galaxy is missing. The program
may bend the light differently to fit what it sees. Using a bigger
sheet reduced some competing peaks, but other galaxies then triggered
false alarms. [The wider scan](../generated/P6_arc_wide.md) showed
little change in reliable recovery.

We tried a separate [diagnostic](../generated/P6_arc_known.md).
We supplied the computer with the true background galaxy and the main
lens. It still had to find the small halo in a noisy image. It usually
found the right spot. This shows that the candidate locations are useful
under those conditions. An astronomer would have to reconstruct the
galaxy and lens from the image.

### Why can an alarm favour the wrong explanation?

The score compares how well a halo and a smooth lens explain the same
image. A negative log ratio means the smooth lens fits better. A cutoff
chosen to flag a fraction of negative examples can fall below zero.
This can trigger an alarm even if every halo template fits worse.
We keep the original comparison and show a separate check requiring
a positive score in the [paired report](../generated/P6_arc_partial.md).
A positive score alone cannot validate a discovery.

### What happens when the computer has to draw the galaxy?

Most of the earlier success disappears. If we make the computer draw
the galaxy assuming there is no extra halo, it may draw the disturbance
as part of the galaxy. Smoothing or imperfect alignment could also
matter. The [next calculation](../research/P6_arc_origins.md) lets it
redraw the galaxy for each possible halo. More freedom can help false
alarms too. We must check both kinds of images before deciding if this
helps. The numerical checks on small examples do not answer that yet.

### How can a review rule look better without learning to recognise errors?

Imagine a classifier that always predicts the same label. A review
rule can make the accepted answers look better by keeping more examples
of that label. It can still miss every smooth galaxy. Check the [class
breakdown](../generated/P6_hst_transfer.md) alongside the error count.
The transfer replay uses the old rules without showing them the answer.
Only after selection do we look up the labels. We multiply each old
error fraction by the new number kept for that class. This estimates
how much of the change is explained by the mix alone. None of the views
passed all the original checks. These images have simplified optics.

### How do we check the new source fit?

Use a matched negative and an image with an added halo. The solver
sees one image at a time. Every trial must use the same brightness
grid and obey the same smoothness and positivity constraints. The
new fit can always copy the old galaxy. It can therefore also improve
a false alarm. Compare the strongest peak close to the simulated
position with the strongest competitor, and repeat on the negative.
The true position is used only to read the result. Repeat a few
candidates in reverse order to check that the previous fit did not
steer the next one.

### Why do we look for a repeated wrong answer?

In the [pilot](../generated/P6_arc_probe.md), the best halo location
was the same with and without the added mass. The [earlier maps](../generated/P6_arc_repeat_peak.md)
also have repeated wrong peaks. In simulations we can subtract the
map from the same galaxy with the halo removed. This helps us see
whether the galaxy itself could be steering the search. A telescope
cannot perform that experiment. The [local check](../generated/P6_arc_local_contrast.md)
instead compares each position with its neighbours. It still failed
to locate an injected halo above threshold. Fewer false alarms alone
can simply mean that the search has become too conservative.

### Can we learn where the galaxy itself creates a misleading peak?

A halo bends light. But drawing a galaxy with the wrong shape can also
leave a bright patch where the prediction misses the image. The first
new check asks what the old score would see if the fitted smooth image
matched the exposure. Part of the score comes from the preference for
smooth galaxy light. We remove that part, then test whether discounting
pixels where the fit is poor makes the search more reliable. A genuine
halo can also leave a poor fit. We have to check the trade-off.

A [second check](../generated/P6_arc_background.md) learns a background
pattern from galaxies with no added halo. For each possible position
it uses how sensitive the fit is there, how poorly the image fits,
and what the search sees farther away. Each time we choose the strength
of the regression penalty, all positions of a galaxy stay together.
We set the alarm threshold on separate no-halo images.

### Why use the same noise twice?

If we changed the random grain in the image and the halo at once, we
could mistake a lucky noise pattern for a change caused by the halo.
We use the same random numbers to generate the grain. Its strength
still changes with the amount of light. This is useful for comparing
two simulations. It never gives us another independent galaxy.

Our [smaller mass check](../generated/P6_arc_mass.md) changes the
simulated mass while keeping the search fixed. A smaller halo bends
light differently as well as more weakly. Holding the original search
template tests how well the method transfers. It cannot tell us how
small a halo a different detector could find.

### Why a quieter image can still give the wrong answer

Suppose a correction removes a lot of faint clutter but leaves the
brightest misleading patch untouched. Its average error falls, yet
the search still points to that patch. We taught a
[model](../generated/P6_arc_choice.md) to choose between possible
halo positions and a no-halo answer. The simpler rule discounts pixels
that the galaxy model fits poorly. It raised fewer false alarms here.
Both found the same small injection. The [chance check](../generated/P6_arc_chance.md)
shows that this much agreement with the true position can occur even
when the alarm locations are unrelated to the halo.

[Most misses](../generated/P6_arc_choice_diagnosis.md) happen when
the wrong location gets the strongest score. Lowering a cutoff can
turn a quiet guess into an alarm. It cannot change which position
wins. Next we can change the physical shape we search for, then
check separately whether the grid is too coarse. Searching more
places gives clutter more chances to win, so each search needs its
own cutoff measured on images without injected halos.

### Testing a smaller bend in the light

D-267 repeats the same images with different search patterns. Turning
down a pattern's strength leaves its outline unchanged. A smaller
physical halo changes that outline too. We calculate its bend again
and move it across the fitted background galaxy. Each extra grid
point adds another possible guess. We keep all the earlier points
as a check, then measure the strongest response on each no-halo image
to set a fair alarm level for each search. The same fitted galaxy is
used for every guess within an image.

### How to check a fit when the answer is unknown

The earlier trial let each possible halo have a separately fitted
background galaxy. D-268 checks selected fits using a different
algorithm. A physically allowed brightness map gives an upper bound
on the smallest possible error. A second calculation gives a lower
bound. When these agree, changing the numerical solver is unlikely
to change that particular fit. Both methods can still share an
incorrect assumption about the galaxy.

### What does it mean for a signal to disappear?

D-269 uses the simulator to show the same lens with and without a
small halo, before noise. It asks how much of this difference could
be explained by small changes to the smooth lens, the source light,
or both. We penalize uneven light changes. This measures ambiguity
in one local model. It cannot tell us how much real dark matter is
present. The calculation also gives the search the correct location
as a separate diagnostic. That hint is unavailable to the detector.

The Mac and the original worker produced slightly different arrays
in earlier experiments. The numerical check needs the exact same
input for both solvers. D-270 therefore uses the original worker
platform and still rejects any change to the saved image hashes.

### Is the strongest individual guess always the best location?

A cluster of moderately supported guesses can fit inside the allowed
distance from one answer. A stronger isolated guess can have less
total support around it. D-271 uses the existing model's guesses to
score the entire circle around each possible answer. It first moves
only the reported position, then tests a new alarm level learned on
images without halos. The model does not know where inside a grid
cell the halo lies. We assume equal probability per unit area within
that cell and check the calculation at different numerical resolutions.

D-272 checks whether quieter guesses come from removing the same
false alarms or exchanging old mistakes for new ones. It also asks
whether random positions could fall near the selected guesses by
chance. The same galaxies appear in every comparison.

## Can one distorted image help us draw another?

Think of a patterned shirt reflected in curved mirrors. Cover one
reflection. First predict it from the surrounding picture. Then let
the program also see another reflection of the same patch of cloth.
If the pattern belongs to the shirt, it should help in both views.
A tiny mass along the light path can bend one view differently.

In [D-273 and D-274](../research/P6_arc_donor.md) the extra view
helped on the examined simulations. We supplied the main lens shape.
The program never used the covered pixels to draw its prediction.
D-275 checked that the match mattered by deliberately mixing up which
parts correspond. Making the drawing more flexible also weakened
the known halo signature. Some predictions were still too confident.

D-276 checks that the archived code and inputs agree. We still need
to infer the lens shape without peeking at the covered region, then
find an unknown halo while controlling false alarms.

## Did a better galaxy picture reveal the little halo?

Imagine trying to find a small dent in a curved mirror. You have
several reflections of a patterned shirt. This time nobody tells
you the shape of the mirror. You estimate it from the area outside
the reflections you want to compare. That prevents copying details
from the answer into the prediction.

In [D-277 through D-281](../research/P6_arc_context.md), borrowing the
other reflection often helped predict the shirt. The strongest guesses
still missed the dent. We could check why because the simulator records
the shirt, the smooth mirror and the added disturbance separately.
When we kept only the disturbance in the calculation, the guesses fell
near the right place. Errors left by the reconstruction pushed them
toward another spot. Real observations do not supply this breakdown.

We also tried covering the whole ring, giving unreliable regions less
influence and predicting which errors the fit might make. The final
correction reduced the average control error while leaving the distance
to the true halo unchanged. The next question is whether a better model
of the mirror, the shirt or the camera would remove those false peaks.

### What moved the guess?

Imagine adding camera grain to the reflections, then separately
drawing the shirt or mirror a little wrong. The simulator lets us
separate those mistakes while keeping the same tiny dent. The
[comparison](../generated/P6_arc_factor.md) shows how far the best
guess moved. Drawing the scene wrong was the bigger distraction in
these examples. Grain also affected how the mirror was fitted.

Giving the program the real simulated mirror shape helped it redraw
the shirt. Finer camera pixels made less difference. We tried letting
bright parts of the shirt keep more detail and making the mirror model
simpler. [Together](../generated/P6_arc_crossed.md) they made the
pictures easier to predict. The strongest guesses still missed the
dent. A program that always points somewhere also needs a separate
test for when it should say there is no dent.

### Can the search find the dent when it knows the mirror and shirt?

[Yes, in these simulations](../generated/P6_arc_oracle.md). We gave
the program the original shirt pattern and mirror shape, and let it
guess where the dent was. With the whole picture it pointed close to
the dent each time. There was still some sensitivity to camera noise.

When it had to draw the shirt from the distorted photo, it drew part
of the dent into the shirt. We tested this by keeping the photo used
for scoring exactly the same and changing only what the drawing step
saw. The program had more trouble finding the dent when the drawing
step saw it too. This test needs the simulator's answer key.

The [new detector experiment](../research/P6_arc_oracle.md) tries to
anticipate how the drawing will change under each possible dent.
It can also ignore patterns that look like small changes to the whole
mirror. One guess got closer, but a picture without a dent got a
stronger score somewhere else. Changing the noise moved some guesses.
Other mistakes stayed put. We need to know how often the program
would point to a dent on an undamaged mirror before trusting its score.

### Does a better mirror shape explain the false guesses?

For the [control check](../generated/P6_arc_geometry.md) we kept the
program's wrong guess fixed. We let it redraw the shirt using a better
approximation to the mirror, then the actual simulated shape. Even a
closer approximation left much of the error at the strongest false
peak. The exact shape helped more. We still need to learn whether the
important detail is in the overall curve or in smaller bends.

### Which bend looks like a dent?

In the [shape check](../generated/P6_arc_shape.md) we took the same
undented mirrors and checked the spot where the program thought it
saw a dent. We gave it a better description of the overall curve,
then a better description of the smaller bends around the rim. Which
one mattered more depended on the mirror.

The [new search](../research/P6_arc_modes.md) lets the mirror bend
in more ways. It ignores patterns that those bends could explain.
That could also hide a genuine dent. We used different galaxies to
decide how strong a guess must be and to check whether it worked.
We counted a success only when the guess was strong enough and
pointed close to the right place. A picture with no dent gives
the program an opportunity to make a false alarm.

On the picture where the new program raised its hand correctly,
both programs pointed at exactly the same spot. The new program
gave that spot a weaker score. It raised its hand because its rule
for speaking up had changed. It also raised a false alarm on a
different picture with no dent. On other pictures it moved away
from the right spot. See the [failure breakdown](../generated/P6_arc_modes_diagnose.md)
and [score changes](../generated/P6_arc_modes_margin.md).

We kept the original search as the reference. The next clue is in
pictures where we know there is no dent. We can check which parts
of the reconstruction make those pictures look suspicious.

### Why some pictures raise false alarms

Imagine looking at a galaxy through a curved glass. If we guess
the wrong curve, the reconstructed picture has an odd patch. The
search can mistake that patch for a small clump of dark matter.
In the [calibration replay](../research/P6_arc_tail.md) we froze
each suspicious spot and changed one part of the reconstruction at
a time. A bigger canvas barely helped. A finer drawing helped a
little. Giving the program a curve calculated from the simulation
helped much more on the flagged pictures.

We do not know that curve in a real observation. These selected
examples tell us what to try next. They cannot tell us how often we
will find a real clump.

### Trying different starting shapes

We now start the lens calculation from several guesses and keep the
one that best explains the picture under the same scoring rule.
The program chooses before comparing possible dark clumps. It gets
no answer key. The [large false signals](../generated/P6_arc_starts.md)
became much weaker on the flagged examples. A borderline example got
worse. We need a new calibration before counting alarms again.

Then we checked [pictures with a small clump](../generated/P6_arc_starts_pairs.md).
The winning guesses stayed just as far from the real spot as before.
When we compared the good spot with the strongest rival, the
[added clump](../generated/P6_arc_starts_gap.md) pushed in the right
direction. An error in the reconstructed picture or random speckles
could still push harder the other way. This is why making fewer big
mistakes on empty pictures is only part of the job.

[Changing the speckles](../generated/P6_arc_starts_swap.md) changed
which galaxy gave a nearby guess. In one case the program chose the
same spot even in the picture without the clump. The next check is
to cover the suspicious patch, use the other distorted views of the
same galaxy to predict it, then uncover it and compare.

## Seeing a galaxy more than once

Imagine a printed picture reflected in several curved mirrors.
Cover a small patch in one reflection. Can you guess what belongs
there by looking for the same detail in a different reflection?

We [traced the light back](../research/P6_arc_partner.md) and used
the other view to predict the hidden patch. This helped us draw
the galaxy more accurately. But a small mistake in the shape of a
reflection could still look like a bigger clue than the real clump.
The program often picked the same spot even when we left the clump out.

When we pointed to the known spot, the score there rose after we
added the clump. Finding that spot without a hint is harder. We tried
subtracting the score from less closely related parts of the picture.
The program changed some guesses and still missed. We also learned
that the matching detail can lie outside the slice we picked. Next
we need to cover a wider area *before* learning the shape of the
mirror, so the program cannot peek at the answer.

## How much of the picture should we cover?

Hiding a whole half-ring found a matching detail that the narrow
window had missed. It also hid too much information for the program
to work out the shape of the lens. Every fit ran into at least one
of the limits we set for that shape. A new way of solving the same
equations made the calculations stable. The predictions stayed poor.

We then covered small pieces in turn, keeping the target hidden
each time. Combining those guesses improved the average prediction
on each galaxy. But the same wrong spot looked even more convincing
on the pictures without an added halo. We checked the uncovered
edges too. There we found matching pixels, and they still failed
to suppress the wrong spot.

The [breakdown](../generated/P6_arc_partner_split.md) explains why
we are keeping the old detector. The program got better at drawing
the hidden picture by changing which parts it learned from. It still
needs to tell a real gravitational disturbance from a small error in
the shape it inferred. The next check gives it the correct lens shape
only in a diagnostic so we can see how much of that error disappears.

## Can a better lens model hide a halo?

Imagine tracing a picture seen through curved glass. A bend in your
tracing can come from the glass, an error in your drawing of the
original picture, or a real disturbance in the glass. In a simulation
we can give the program the correct glass shape and see what remains.
The [recurring false mark](../research/P6_arc_fixed.md) stayed strong.
How much it changed depended on noise and how the source was redrawn.

We tried a change to the glass shape and a change to the rule for
smoothing the drawing. Together they softened that false mark, but
other false marks often grew. At one spot near a real simulated halo,
the extra freedom in the glass model made the halo count against its
own location. The program used the same matching pixels there. Changing
the prediction and its uncertainty mattered even with those pixels
held fixed. We kept the old detector. Before changing it again, check
whether the allowed lens correction resembles the pattern we seek.

## Why did the nearest spot still lose?

Think of looking for a small bend in a line drawn on tracing paper.
If our drawing of the original line is slightly wrong, one spot can
already look bent before we put anything there. The halo we added
moved the score toward the right spot, but the earlier mistake still
had a bigger effect. The [paired comparison](../generated/P6_arc_gap.md)
shows that the no-halo picture already preferred the rival spot.

We tried looking outside the small window and averaging nearby
guesses. Each helped in some ways and failed other checks. The
[simulation experiment](../generated/P6_arc_rerank.md) let us subtract
errors that would be invisible to us with a real telescope. Subtracting
the drawing error helped more often than subtracting noise alone.
Even removing both did not always give the closest spot.

The next question is whether we can predict our drawing mistakes
from other visible parts of the galaxy. We have to test that on
hidden pieces of the picture before trusting the correction.

### What happened when we hid parts of the picture?

We asked the model to learn its drawing mistakes from another visible
part of the same galaxy. [Giving it more of the picture](../generated/P6_arc_sector_pairs.md)
usually helped it fill in missing pieces. But in one example the
correction also left almost no change along the pattern we expected
from a small halo after fitting again. We need to find out which part
of the fit caused that before using this correction to search the sky.

### Why looking straight across the ring can mislead us

Imagine a picture reflected in a curved mirror. Two patches on
opposite sides may show different parts of the picture. We
[traced the light back](../generated/P6_arc_sector_rays.md) and found
very little shared coverage in the reflected orientation. Sometimes
the other side still predicted an error, perhaps because both sides
share a mistake in the overall lens fit. That leaves a specific test.
Can we find a better second view by following the light instead of
choosing a direction on the sky?

[Limiting the correction](../generated/P6_arc_sector_mix.md) brought
one weak simulated response close to the reference but increased the
drawing error there compared with the previous learner. The test
did not measure whether the detector could find the halo on its own.

### Why matching a galaxy and finding a halo are different

The same patch of a distant galaxy may appear in several arcs. Tracing
the light back gave us more matching pixels. But a second noisy picture
can repeat the same mistake in the reconstructed galaxy. Even a spot
that scores well in both pictures can score well when we leave the halo
out. That is why we check whether the location gets closer and what
happens on matched images without a halo. See the [worked comparison](../generated/P6_arc_repeat_transfer.md).

### Why a better reconstruction might still miss the halo

Imagine tracing the same picture through different pieces of curved
glass. A better estimate of the whole picture can erase a faint bend
that matters in one corner. We tried telling the correction to leave
alone every predicted halo shape, the average shape, and then the
shape and its small movements around each position. Those promises
apply to the patterns predicted by the fit. When the image changes,
the fit itself moves and the real injected pattern need not match the
prediction. The [comparisons](../generated/P6_arc_local_gain.md) show
why we check where the strongest response lands as well as the overall
error and the signal that survives.

### Why the shape of the galaxy matters for a small halo (D-354)

Light bent across a bright edge looks very different from light bent
across an almost uniform patch. Even the correct bending can therefore
produce a poor prediction if the reconstructed brightness is wrong.
In the [simulation check](../generated/P6_arc_response.md), replacing the
reconstructed light by the known source helped consistently. Real images
do not come with that answer. The next test must infer light using
only the parts left visible during fitting.

### Changing the light representation (D-355)

We let adjacent points in the source share brightness through smooth
curves. We hid the search pixels while fitting the brightness. This
[improved the predicted distortion](../generated/P6_arc_spline.md)
at the nearby trial on these examples. But the detector must choose
among many positions. Better agreement at the right one can still
leave a higher peak elsewhere. A higher peak on a control image also
matters, even when the simulated halo looks easier to match.

### How much error can the ranking tolerate? (D-356)

Imagine turning down the volume of reconstruction mistakes or noise
while keeping the simulated distortion unchanged. Each possible
location gets its own score. The [margin test](../generated/P6_arc_margin.md)
checks whether the nearest can beat every other location at once.
The volume knobs are only available in a simulation. Real refitting
changes more than the volume.

### Can a perfect drawing still lose? (D-357)

When only the simulated change remains, the correct physical pattern
wins because no alternative can be closer than an exact match.
With the other terms restored, the [same pattern](../generated/P6_arc_oracle_grid.md)
can lose. The whole leftover image contains much more than the small
change we want to find. We kept the exact position outside the search
grid and checked its score separately.

### Presence and precise position are different questions (D-358)

Compare a picture with no added halo to a picture with one. Now compare
the second picture with a third, where the halo moves a tiny distance.
The second comparison can be much harder. The [noise-unit comparison](../generated/P6_arc_separation.md)
uses exact simulated pictures. It asks how clearly a linear filter
could separate two specified pictures. A search has to work without
those pictures and must also avoid false alarms.

### Which step discards a useful difference? (D-359)

We can leave pixels out, subtract a prediction, then give each remaining
difference a weight. The [paired calculation](../generated/P6_arc_projection_gap.md)
asks how much squared contrast remains after each step. A weight that
works well against random noise can amplify reconstruction mistakes.
The best weight for noise alone failed the comparison with no halo.

### Which unused pixels could help? (D-360)

Blur spreads one point into several pixels. We kept a border around
the regions used to check predictions. A [pixel map](../generated/P6_arc_footprint.md)
shows that part of this border can still be checked without sharing
blurred light with the fit. The rule uses the simulated telescope's
blur footprint. A real telescope would need a separate check.

### Why a stronger halo signal can still miss its location (D-361)

Adding more of the image can raise the score at the injected position
while raising a wrong position even more. The [wider test](../generated/P6_arc_eligible.md)
also raised peaks in images with no added halo. We need to ask which
locations the extra pixels help distinguish, and what happens when
the halo is absent.

### Did the extra pixels point the right way? (D-362)

We compared the spot closest to the known halo with the spot the
detector picked. The [halo contribution](../generated/P6_arc_increment.md)
favored the closer spot, but the extra pixels as a whole favored the
other spot. We picked that rival after looking at the scores, so this
explains these misses without estimating how often they happen.

### What if we ignore the pattern shared by nearby locations? (D-363)

Think of several guesses about where a bump sits on a curved line.
They share part of the same shape. We ignored that common part in
the extra pixels while keeping our original check for a bump.
[One more guess fell inside the allowed distance](../generated/P6_arc_common_mode.md).
The matching image without a bump also had a higher peak ranking
score. We lost some real signal and the nearest guess
still never won. We kept the existing method.

### Did we just remove too much? (D-364)

We drew a straight line for each possible location from its original
score to its fully corrected score. A location can win only if its
line rises above all the others somewhere. Even choosing the amount
of correction with the answer in hand, the nearest point
[never came out on top](../generated/P6_arc_common_bound.md).
We should now measure errors from the reconstruction itself.

### Can the rest of the galaxy predict a mistake? (D-365)

Imagine drawing the same galaxy on sheets of graph paper whose lines
start in slightly different places. We covered the region we wanted
to predict. We used the rest of the image to draw what should be
under the cover. Where the drawings disagree, the model may be
uncertain. To correct an error we also need to know which way the
drawing should change and by how much.

[The test](../generated/P6_arc_grid_error.md) checked the predictions
against simulations with and without an added halo. A shift sometimes
made the picture more accurate. It could also erase a small part of
the halo response. Changing the noise changed which sites benefited.
We left the detector alone. The next question is how much of that
instability comes from the observed brightness and how much comes
from the lens and galaxy model fitted to those observations.

### Does the same mistake survive a change of noise? (D-366)

We used two noisy pictures of each simulated scene without a halo.
We fitted a model on the visible parts of each picture. Each model
then used both versions of the visible light to predict the covered
part. That gave us a way to separate what changed with the model,
what changed with the light, and what stayed similar.

[The shared error was largest](../generated/P6_arc_fit_noise.md),
including in the comparisons between possible halo positions.
A shared mistake might come from the lens, the source light or
noise that affected both estimates. These controls contain no added
halos, so this experiment cannot tell us how many we can detect.

### D-367 · Can a better picture still mislead the search?

We kept the importance of each pixel fixed and fitted the background
galaxy again under different estimates of how the lens bends light.
We also checked the effect of letting the lens move a little.
[The same error still stood out](../generated/P6_arc_anchor.md).
Making the picture look closer overall and reducing mistakes that
look like a halo at the wrong location can give different answers.
We need to check both. We have yet to show that a correction keeps
the signal from a real injection.

### D-368 · Give the model pieces of the answer

In a simulation we can look up the paths the light really took and
the original picture of the galaxy. [Giving both to the model](../generated/P6_arc_supply.md)
recreated the smooth picture. Giving just one sometimes made the
picture cleaner while increasing the size of the errors in the
location comparisons. Squaring those errors hides which location
they favor. Those comparisons also leave out parts of the detector
score. We have no evidence here that a detector found a halo.
The next question is whether the disagreement comes from the shapes
we look for or from how we weight the pixels.

### D-369 · Is it the pattern or where we put trust?

Imagine looking for a faint bend in an arc. We can change the outline
we look for, or change how much we trust different parts of the picture.
We tried swapping those choices separately while keeping the very same
picture error. The [larger changes](../generated/P6_arc_filter_cross.md)
came from how the model weighted the pixels together.

A swap sometimes changed whether a correction looked helpful when
we averaged different regions of a galaxy. Some regions got better
while others got worse. Changing their sizes of error could tip the
average even when no individual region changed direction. We still
need to find out which estimates of uncertainty are responsible.
These pictures had no added halo, so we cannot say the detector
finds smaller halos better.

### D-370 · Why do the weights change?

Imagine tracing a bend in a photograph. You might be unsure about the
brightness of a pixel, the original shape of the distant galaxy, or
how the foreground lens bent the light. We swapped those estimates
one at a time while keeping the picture error and the bend we looked
for fixed. We repeated the swaps in every order.

[The baseline comparisons](../generated/P6_arc_covariance.md) split
evenly between uncertainty in the galaxy picture and the lens fit.
The estimate of noise in the measured pixels never led a galaxy
average. Noise can still make the fits themselves worse. A changing
weight might be useful if it correctly warns us about a real error.
Next we need to check that prediction against another exposure.

### D-371 · Does a warning carry over to another picture?

Imagine photographing the same arc twice. We used one picture to set
the model, then kept it fixed and checked the other picture. We also
switched their roles. The model generally gave bigger warnings where
the errors turned out to be larger. A simpler estimate using the same
pattern and only measurement uncertainty often did nearly as well.

[The size of the errors](../generated/P6_arc_directional_risk.md)
was the bigger surprise. The model allowed enough uncertainty for the
random noise on average. It missed a recurring difference between
the reconstructed and simulated galaxy at a fixed fit. We still need
to check whether that difference points the same way when we fit the
other picture. These images contain no added halo.

### D-372 · Do different fits make the same mistake?

We compared how the errors from each fit push the search toward or
away from the same candidate locations. Imagine two arrows pointing
roughly the same way. Subtracting one usually shortens the other,
but an arrow that is too long or too far off angle can make things
worse. [That happened in an individual region](../generated/P6_arc_bias_transfer.md).
The galaxy averages improved even when we left regions out.

We knew the simulated galaxy without added noise. A real observation
does not give us that answer. A genuine halo can make a repeating
pattern too, so we need to check how much of its signal is at risk.

### D-373 · Can we safely erase that mistake?

Think of a race. The right location closed the gap to the leader,
but another location still won. Sometimes the new leader was farther
from the halo. [The paired comparison](../generated/P6_arc_interference.md)
also shows why lower scores on empty scenes can be misleading. Letting
each picture decide how much to erase often weakened the response
to the added halo. We kept the detector unchanged.

### D-374 · Would turning the correction up or down help?

Imagine adjusting a single volume knob. To beat one wrong location,
the knob has to go above a mark. To beat another, it has to stay below
a lower mark. [Those demands conflict](../generated/P6_arc_signed_bound.md)
in every nearby example, even if we allow the correction to run
backwards. We need to check which parts of the pattern point the
wrong way. The experiment tells us nothing about how often we would
find halos in new galaxies.

### D-375 · Getting close and getting the exact grid point

The simulator lets us remove the effect of noise or the error in
the reconstructed galaxy from each score. We kept the original
galaxy fit and asked every possible position in the patch to compete
again. [Removing the reconstruction error](../generated/P6_arc_wide_rerank.md)
brought all nearby winners inside the allowed distance. It did not
make the closest grid point win. Even after removing both terms, the
same competing point still won in both views of one patch.

That suggests a new question. Does our predicted halo distortion
have the right shape but the wrong strength? This is separate from
adjusting the reconstruction error, which we already tested. A real
telescope cannot tell us which terms to erase.

### D-376 · Can we fix the pattern by changing its strength?

We let each location choose how strong its predicted distortion
should be. [The same neighboring spot](../generated/P6_arc_template_strength.md)
still matched the simulated distortion better in both views of the
difficult region. It was within the allowed distance, but another
point on the grid was physically closer to the true position.

Changing strength also raised scores on images without a halo.
We kept the detector unchanged. Next we can check the predicted
shape by supplying the known galaxy light, paths of the light rays
and halo profile separately in the simulation.

### D-377 · What gave the wrong point a better match?

We changed the predicted pattern while keeping the image being
searched fixed. [Supplying the simulated background galaxy](../generated/P6_arc_wide_physics.md)
put the closest point ahead of its neighbor in the isolated comparison
when strength could vary. Correcting geometry or the halo profile
alone did not. On the actual noisy simulation the reconstruction
mistakes are still in the image. Even the ideal pattern failed to
put the nearest point first there.

### D-378 · A neighborhood and an address

A noisy picture can still put the peak in the right neighborhood
while swapping the order of neighboring trial locations. The
[joint replay](../generated/P6_arc_joint_risk.md) changes the noise
on the whole map together. Nearby guesses share pixels. Clearing
the smooth reconstruction error sometimes makes the neighborhood
guess worse. Even with supplied light, picking the nearest point
remains difficult. The exercise freezes a fit made from noisy data.

### D-379 · What if we know how noisy every measurement is?

The [weighting experiment](../generated/P6_arc_grid_information.md)
asks which of two predicted distortions would be easier to tell
apart if either one were exactly true. Some neighboring patterns
look very similar even with the best linear weighting under the
assumed noise model. On the actual simulated scenes the new rule
still misses the nearest trial. Earlier steps may already have
discarded useful differences between the patterns.

### D-380 · How similar are neighboring guesses?

The [pixel comparison](../generated/P6_arc_information_path.md)
tracks a single pair of predicted distortions as the analysis drops
some pixels, subtracts a prediction and turns the remainder into
scores. The differences shrink most before the final scoring step.
Some locations look similar from the beginning. These comparisons
supply the clean galaxy light and cannot be used as blind results.

### D-381 · Why using more pixels can hurt

When we predict one patch from another, the second patch contributes
both a pattern and random measurement errors. The [separate switches](../generated/P6_arc_exterior_split.md)
show a larger penalty from carrying in those errors on these nearby
examples. This calculation supplies clean galaxy light. It does
not show how to remove errors from a single observed galaxy.

### D-382 · Two questions about the same picture

Choosing between two nearby locations and distinguishing a halo
from no halo use different clues. On these [development views](../generated/P6_arc_noise_paths.md)
the galaxy-light fit usually carries more of the noise that confuses
nearby locations. Lens corrections often matter more for telling
whether a halo is present. Both reuse the same pixels. Their noise
can reinforce or cancel.

### D-383 · A second picture outside the patch

A second view of the same scene helps average out random errors
outside the patch. The [paired test](../generated/P6_arc_paired_exterior.md)
showed that most of the noise in the final score difference remained.
The new prediction also raised some scores on images without a halo.
We kept the old detector. Any benefit of combining the tested pixels
themselves is a different question.

### D-384 · Quieter pictures can still point to the wrong place

The [full comparison](../generated/P6_arc_paired_regions.md)
averages the counts in both views while keeping the original
galaxy reconstruction. This reduces random variation in the
measurement. The predictor still uses a fit made from one noisy
view. It can consistently prefer the wrong place. We stopped
this averaging approach after it lost a previous neighborhood
win and increased some no-halo peaks.

### D-385 · Same picture, different answers

Both fits see the same averaged picture when they rank possible
halo locations. Each learned from a different exposure how much
to trust each pattern of neighboring pixels. A small mismatch
between the smooth galaxy model and the picture can matter a lot
under one set of weights and much less under another.

The [swap experiment](../generated/P6_arc_anchor_effects.md)
tests this by changing the weights, predicted galaxy light and
halo pattern separately. The weights had the largest effect across
nearby search grids. The other parts still mattered for which
location won. The same instability appeared on images without
an added halo. This gives us a way to investigate unreliable
predictions. It does not establish improved detection.

### D-386 · Why the same picture gets different weights

Imagine filling a gap in a photo from the visible parts. If the
model thinks a curve of light inside the gap is hard to predict,
it gives a mismatch along that curve less weight. Another fit
can be more confident about the same curve.

In the [development replay](../generated/P6_arc_anchor_covariance.md),
changing how sure the model was about galaxy light had the biggest
effect overall. This happened even in pictures with no added halo.
Changing that setting could flip the choice between the original
favorites while a different location won the full search. We
still need to learn why those confidence estimates differ and
whether any change helps find real signals in simulations.

### Reading the README charts

The [weighting chart](../generated/figures/p6_weighting.svg)
uses the same scale for every row. Each bar shows how much a
particular uncertainty term changed score gaps between candidate
locations. The corresponding control shows what happens without an
added halo. A longer bar does not imply more successful detections.

The [ResNet chart](../generated/figures/p3_resnet_training.svg)
tracks average validation accuracy at each completed epoch. Its
endpoint labels can differ from the benchmark table because that
table evaluates selected checkpoints on a separate test set.

### D-387 · Which input changes the weights?

The fit predicts the missing light from the visible parts of the arc.
It must decide which points on the background galaxy those pixels
show and how much to trust each measurement. On these examples,
changing the map and brightness scale together moved the scores
much more than changing the trust assigned to the visible pixels.
This holds even for images with no added halo.

### D-388 · Brightness or position?

Even after we kept the brightness scale fixed, moving where the
lens traced the light on the source grid changed the scores. The
same effect appears without an added halo. Which location wins
can change even though the telescope recorded the same pixels.
The result alone cannot distinguish a physically incorrect lens
from an accurate mapping sampled on a coarse grid.

### D-389 · Why comparing just the favorites can mislead

At a given site we compared the locations preferred by the original
fits. We also let every location compete again, comparing the best
score near the halo with the best score farther away. A change that
consistently favors the same original contender can help the correct
neighborhood in one setting and hurt it in another. That is why we
keep testing the whole search and the no-halo controls.

### D-390 · Why the same change can help or hurt

Changing our estimate of lens uncertainty can reverse how the
mapping affects the local search. This setting had the largest
effect across the grid, but the leading influence on which
neighborhood wins varied. We therefore check the actual locations
and no-halo scores before accepting any change.

### D-391 · Closer can still be wrong

Averaging the scores from both sets of weights put more guesses
in the right neighborhood. The closest tested point still lost
every time. At each nearby view a competitor beat it under both
sets of weights, so that competitor also wins their head-to-head
comparison at every mix. The screen also caught weaker signals and
higher scores without a halo. We kept the original method.

### D-392 · When averaging cannot help

Suppose every version of a search gives a particular wrong point
a higher score than the nearest point. Any weighted average that
uses the same weights everywhere preserves that ordering. We found
a competitor like that at every nearby site. Which competitor it
was depended on the site. This tells us when to stop tuning the
average. It says nothing about a new reconstruction.

### D-393 · What disappears with the errors?

In the simulation we can remove the effect of noise on the scores
and separately remove the mismatch in the smooth galaxy light.
Even with both removed, the nearest point still loses at one
nearby site. That directs attention to what the halo pattern
looks like and how heavily the detector penalizes its strength.

### D-394 · Can we turn up the strength of the pattern?

We let each position choose the strength that fits best. At the
most difficult nearby site, the wrong position still resembles
the simulated signal more closely. At another site the nearest
position sometimes wins, but images without an injected halo also
get higher scores. A higher score alone cannot tell us whether the
search is more reliable.

### D-395 · What if we swap the two views?

Changing which view supplies each part of the calculation can
remove a win. Giving both versions the same fitted strength
helps on one galaxy, but only some mixtures beat the strongest
spot in the matching image without a halo. We still need to
check what caused the apparent improvement.

### D-396 · Was the simulated halo helping?

We held the reconstructed galaxy still and removed the halo's
direct contribution to the calculation. The apparent wins went
away. That is encouraging for this one image. In another, adding
the halo's contribution made the wrong spot look even better
relative to the right one. The same recipe needs to work across
galaxies before we can trust it.

### D-397 · Does one recipe work across the images?

The same recipe moved the best guess much closer on one image.
It weakened the signal on another and raised some scores without
any halo. We kept the old detector. The next check asks whether
using the same smooth representation of the galaxy throughout
the calculation avoids this tradeoff.

### D-398 · A better picture can still point to the wrong spot

We made the reconstruction use the same smooth curves as the halo
patterns. It predicted the hidden pixels more accurately in every
example. The search still missed the nearest location each time.
A small leftover error shaped like a halo can matter more for this
decision than a large error spread across the rest of the image.

### D-399 · Why a cleaner image can still hide a halo

A pattern can add to another pattern or cancel it out. In one
example a leftover error pointed against the halo strongly enough
to erase its score. In another it made a different spot stand out.
Removing either the image noise or the reconstruction error alone
still left the nearest guess wrong on each nearby example. This
calculation relies on the simulation telling us which part is which.

### D-400 · Can leftover errors ever help?

In the simulation we can turn down the leftover galaxy error and
the noise separately. With the smoother reconstruction there is a
combination where all nearby locations win against their own
controls. Removing both errors entirely loses one of those wins.
That makes us suspicious of a lucky cancellation. A real detector
cannot see the separate pieces.

### D-401 · A tougher comparison

Beating the empty version of the same picture is easier than
beating the strongest false signal across the whole collection.
Even after letting the simulation tell us how to adjust the two
types of error, no shared adjustment passed the tougher test.
This is a reason to stop tuning those amounts on these examples.

The reason is visible in two comparisons. One location needs some
of the leftover light to push it past its neighbor. Keeping that
much leftover light lets a false peak in a different picture beat
another location. A single setting cannot satisfy both demands.

### D-402 · Can the visible arcs warn us about a false peak?

Imagine covering up a patch of an image. We use the visible part
to predict what should be under the cover in two ways. One draws a
smooth galaxy with nonnegative brightness. The other allows local
changes to the galaxy and lens. We compare their predictions in
the direction of each possible halo pattern. A large positive
difference is a warning that the reconstruction itself might
produce a halo-like spot.

Knowing roughly which parts of a map are risky is easier than
identifying the strongest false spot. The warning missed the
largest false peak. It also sometimes grew at the true location
after a simulated halo was added. Subtracting the warning could
remove some of the response we want. We kept the original scores.
The previous search chose these patches, so the test describes
these examples only.

### D-403 · When two reconstructions agree on the wrong spot

Imagine covering part of a picture and asking two people to fill
in the gap. Both might leave out the same bright knot. When we
uncover the picture, that knot looks surprising to both. Comparing
their drawings with each other would hardly warn us about it.

In the [development check](../generated/P6_arc_shared_residual.md)
we know how the picture looked before noise was added. With the same
scoring rule, the two predictions often left the same spot looking
like a halo. A different scoring rule could move the strongest spot
even when the leftover light was identical. The visible parts still
contained noise, so we cannot yet say why the drawings went wrong.

### D-404 · Same galaxy, different scores

Imagine comparing the same picture with two outlines. You can change
the outline, or change how much you trust different parts of the
picture. We tried both changes separately and together. Each version
used exactly the same leftover light from the galaxy.

In the [nearby examples](../generated/P6_arc_shared_transfer.md),
changing how we weight the errors generally moved the scores more.
That still left another location ahead of the halo. The next check
breaks the weights into measurement, source and lens contributions.

### D-405 · Why a different spot can win

When we trust some parts of a picture less, the score can change for
every possible halo. One reason to trust a patch less is uncertainty
about how the background galaxy looks. Another is uncertainty about
how the foreground lens bends its light.

In the [comparison](../generated/P6_arc_shared_blocks.md), which
reason mattered more depended on the galaxy. Sometimes the real
location gained on its original rival while another spot jumped
ahead. We need to check how much of this repeats with different
noise before changing the weights.

### D-406 · Would another picture help?

We kept the reconstruction made from the visible part of the galaxy
and changed only the simulated noise in the hidden part. All the
guesses about a halo location see the same picture, so a single
speck of noise can affect several guesses together.

In the [repeat check](../generated/P6_arc_shared_repeat.md), the
correct location sometimes scored positively almost every time
and still lost to a stronger false spot. Changing noise on the
hidden pixels alone rarely rescued the nearest point. Taking an
entirely new picture would also change the visible light used to
build the reconstruction. That question stays open.

### Would a new picture make the same mistake?

In [D-407](../generated/P6_arc_exterior_repeat.md) we gave the model
new noisy views of the surrounding galaxy. We kept the patch under
test perfectly clean. Many places looked suspicious again, even
without a halo. The exact top spot often changed. Adding a halo
helped its own location in the nearby comparisons, yet another
spot could still look more convincing. We need to check the ranking
of competing locations as well as the score at the known injection.

### What if we could choose the perfect average?

[D-408](../generated/P6_arc_refit_blend.md) lets us see the answer
and choose how much to trust each reconstruction. The weights have
to be the same across the whole patch. Even with that advantage,
the matched maps always leave a competitor ahead or the target
below zero. There is little reason to spend more time adjusting
these averages. We still need to know how far off the best guesses are.

### Near the halo versus closest to it

The [offset check](../generated/P6_arc_refit_radius.md) shows why a
broad circle can be misleading. It can cover most of a search patch.
Even a guess that repeats inside the circle can also appear in the
average of images with no halo. Keep the distances and the matched
controls next to each apparent success.

### How specific is a close match?

Imagine leaving a pin where the detector pointed. Swing the correct
answer around the center of the patch, keeping its distance from
the center fixed. [D-410](../generated/P6_arc_refit_angles.md) asks
how often the pin would still look close. The encouraging example
also passes for many other directions. We need a more precise test
before trusting that pin.

### Does the brightness floor change what survives?

Galaxy light cannot be negative. A formula that lets a dark patch
become darker than zero may predict the wrong change in that patch.
[D-411](../research/P6_arc_positive_response.md) compares the formula
with fitting the light again under the brightness rule. The location
search uses candidate patterns. A separate check uses the known
simulated disturbance solely to measure what the fit absorbs.

### What did the brightness check show?

Picture tracing a faint ripple on a photograph. A rule that keeps
dark areas from becoming darker than black changes the prediction
a little. In [our test](../generated/P6_arc_positive_response.md)
that change never moved the detector's top choice. The apparent
weakening also depended on which galaxies we included.

Allowing the foreground lens to adjust had a larger effect on the
contest between the true spot and its rivals. Sometimes it helped.
The next question is whether that adjustment boosts the true spot,
suppresses a rival, or simply changes which rival wins. The simulated
halo position is only available when we check the answer.

### Why compare every other spot?

Suppose a runner gains on the person in front. A different runner
can still pass them both. In [D-412](../generated/P6_arc_lens_rivals.md)
we checked the halo against its original rival and then against the
entire patch. The apparent advantage in nearby patches disappeared.
The matching pictures without a halo showed a similar change against
the original rival. A useful correction needs to work across the
whole patch and keep false alarms under control.

### Can a second picture tell us what to erase?

In [D-413](../generated/P6_arc_lens_repeat.md) we picked the brightest
spot on a score map and checked the same spot in another fit. The
fits saw different noise around the patch but shared the same clean
light inside it. A repeating spot can come from the galaxy model or
the halo. Seeing it again does not tell us which one to remove.

We checked the score at the true location against the same scene
without a halo. Our correction often narrowed that difference, even
when the filter responded more strongly to the injected light alone.
The model can also change what it thinks the galaxy looks like. We
kept the existing detector. [Individual exposures](../generated/P6_arc_lens_single.md)
show the same risk.

### Why does changing the search pattern cost us a halo clue?

We made two simulated pictures of the same galaxy, one with a halo
and one without. The model draws a slightly different galaxy in each
case. It also changes which pixels it trusts in a halo search.

[D-414](../generated/P6_arc_lens_cross.md) let us swap the drawings
while keeping the scoring rule fixed, then swap the scoring rules
while keeping the drawing fixed. We also reversed the order. In the
nearby patches the different drawings explained more of the lost
advantage on average. We still have to check whether recovering that
advantage would help the right spot beat every other spot. An observer
would never have a matching picture with the halo removed.

### What happens if we give the correction the right background?

In [D-415](../generated/P6_arc_lens_margin.md) we let a correction
borrow a prediction from a matching simulation without a halo.
The true location scored better against its own background in
every nearby comparison. Some wrong locations gained even more.
The nearest point still never won. The original search also uses
a reconstructed galaxy, so it can carry mistakes into the comparison
before any correction is added.

### Was the halo itself spoiling the galaxy drawing?

[D-416](../generated/P6_arc_lens_freeze.md) used a drawing made
before adding the halo. Even that drawing had small mistakes. Those
mistakes could make the wrong spot win even when the isolated halo
pointed to the right one. On another patch the halo alone pointed
to a neighbor. Removing background mistakes and telling close
neighbors apart are separate problems.

### Could we just turn down the background errors?

[D-417](../generated/P6_arc_lens_bound.md) checked every possible
strength between leaving all the background error in place and
removing it completely. In one patch, turning it down enough to
beat one wrong answer let another wrong answer win. A narrow range
worked when we also borrowed the fit from a no-halo simulation.
We cannot borrow that picture for a real observation.

### Why check both pictures together?

[D-418](../generated/P6_arc_lens_conflict.md) tried the scoring
filter from the no-halo simulation while keeping the drawing from
the injected picture. Each pair could put the right spot first
at some setting. A setting that worked for one failed on the other.
Choosing a different setting after looking up each correct answer
would make a test look better without helping on a new galaxy.

### D-419 · Which pixels does the search trust?

The search compares a picture with the shape a halo might leave.
It also decides which pixel differences to trust together. We
changed those choices separately, borrowing each from a simulation
of the galaxy without a halo. Near the injection, changing pixel
weights moved the contest between locations more. Sometimes it
favored the wrong location even more strongly.

In the [comparison](../generated/P6_arc_lens_factors.md), the halo
signal on its own sometimes led the search to the nearest spot.
After the galaxy reconstruction error was added back, none of the
nearby searches did. We know how to separate the two here because
we made the simulation. A telescope gives us the combined image.

### D-420 · Why did the pixel weights change?

The detector estimates how much to trust a patch using the expected
measurement noise, the uncertainty in the background galaxy and
the uncertainty in how the foreground lens bends its light.

In the [matched simulations](../generated/P6_arc_lens_blocks.md),
changing the galaxy and lens estimates separately moved the contest
between the true spot and its closest scoring rival by similar amounts.
Changing the measurement estimate usually mattered less. The direction
could change with the exposure. We still could not locate the nearest
spot with the galaxy reconstruction error present. Swapping estimates
from a simulation without a halo tells us what the calculation reacts
to. It does not tell us which estimate is physically correct.

### D-421 · Can the score improve while the halo looks weaker?

Imagine the right spot and the wrong spot both lose points. If the
wrong spot loses more, the right spot catches up even though its own
score fell. That is why we check the halo score separately from its
lead over the strongest alternative.

In the [simulation comparison](../generated/P6_arc_lens_interaction.md),
we measured how changing the galaxy and lens uncertainties together
differed from adding the individual effects. Most of the average
extra gain near the halo came from how the leftover galaxy image
was scored. Some isolated halo scores fell relative to the original
method. No full search picked the nearest spot. We kept the detector
unchanged.

### D-422 · Can we blame the scoring formula?

The detector measures a weighted match and divides by the size of
the expected pattern. The match moved more in the nearby cases
where the halo score fell. But changing the units of only the
second pattern reversed which part appeared responsible while the
final score stayed the same. The [experiment](../generated/P6_arc_lens_scale.md)
gives us a reason to check quantities that stay the same under this
change of units.

### D-423 · Does one photograph get too much say?

We gave each exposure equal influence. The nearby drops in the
halo score persisted. The main change came from how the search
scored each exposure before combining them. The [diagnostic](../generated/P6_arc_lens_pairing.md)
still uses the same simulated light behind the hidden patch.

### D-424 · A weaker score can still win

Imagine turning down the volume equally on every song. The loudest
song stays the loudest. For the isolated halo a common positive
length multiplies every match. Only the relative matches can change
the winner. Changing which pixels count most can affect both
quantities, even with exactly the same light. In the [replay](../generated/P6_arc_lens_norm.md)
a nearby candidate sometimes lost points but gained ground because
its rival lost more. The reconstruction can still overwhelm both.

### D-425 · The galaxy fit can favor the wrong spot before a halo is added

[Compare the same positions](../generated/P6_arc_lens_response.md)
using the same filter. H is the signal alone. HM adds the error
left by fitting the no-halo image. HP adds only the change caused
by using the other prediction. F includes both. The baseline
error can favor the wrong spot even when the signal by itself
picks the right one. A smaller change in the galaxy fit can also
swap close rivals. A real image comes without its no-halo twin.

### D-426 · A good average can hide the wrong winner

The [opposite control](../generated/P6_arc_lens_reference.md)
resembles the background across much of the grid. The winning spot
depends on whether one rival beats the target. Even a small remaining
error can move it. The comparison also needs a simulated twin without
a halo. A second picture of a real lens would contain the same halo.

### D-427 · What changed between fits?

The prediction is the picture of the smooth galaxy. The filter
specifies which distortion to look for and how much each pixel
counts. In the [comparison](../generated/P6_arc_lens_refit.md)
changing the control filter alone removed the nearby wins. The
prediction could also move the winner, and which change mattered
more depended on the galaxy. This test needs simulated pairs.

### D-428 · Where the filter is sensitive

One part predicts the pattern of an extra distortion. Another tells
us how much to trust different combinations of pixels. Changing the
second part of a simulated reference moved the nearby contest more
on average across the [checks](../generated/P6_arc_lens_metric.md).
The wider group was less consistent. Scoring a real galaxy cannot
depend on having a copy without the halo.

### D-429 · More consistent weights did not find the halo

The [trial](../generated/P6_arc_lens_pool.md) used a single estimate
of how pixel errors vary together across pictures of each scene.
The correct spot got closer to winning on average. Yet the part
of its score coming from the halo itself weakened on every nearby
comparison. The winner still landed elsewhere. Keep the old rule.

### D-430 · Checking every mix at once

For the [tested mixture](../generated/P6_arc_lens_path.md), we
can bound the highest score the nearest point could reach and
the lowest score a rival could reach. When the rival always stays
above the target, trying more percentages cannot change the answer.
A target that never has a positive score also cannot win. This
conclusion applies only to mixing these inverse covariances on
these development images.

### D-431 · What if we ignore the pattern the predictions disagree about?

Imagine tracing the difference between two drawings of the same
arc. The new filter ignores anything shaped exactly like that
tracing. This makes its score agree under either drawing when we
keep the filter fixed. Both drawings can still be wrong in the same
place. Also, part of a real disturbance might look like the tracing.
The [test](../generated/P6_arc_lens_null.md) found no recovery of
the nearest location. We kept the original detector.

### D-432 · Was the correction just too strong?

Give each exposure a separate dial, from doing nothing to ignoring
the entire pattern. Instead of trying a few settings, bound how high
the correct location can score and how low its rivals can score.
If a rival always wins, changing the dials cannot help. When the
correct score never turns positive, even the option of no signal
blocks it. The [comparison](../generated/P6_arc_lens_square.md)
ruled out the whole range for these simulated pairs. A different
source of information is needed.

### D-433 · Does the other arc fill in the missing detail?

Imagine looking at a painting in two curved mirrors. Cover both
reflections and use the rest of the picture to estimate the curves
and the painting. Now uncover one reflection and predict the other.
Reverse the roles. A fair check lets both drawings have extra
texture, then asks whether using the same texture actually helps.

We checked both the pixel errors and whether the predictions were
as precise as they claimed. Shared texture made little difference
to the average pixel error compared with independent texture.
Its uncertainty predictions scored worse. One pair of regions
also had poor overlap. The [test](../generated/P6_arc_detail.md)
stopped before looking for halos. We still need to learn whether
the mirrors pointed us to the same part of the painting.

### D-434 · Were the mirrors showing the same detail?

Imagine trying to restore a patch of a painting by looking at
another reflection. Making the canvas larger changed nothing.
Using the simulation's smooth lens changed which patches seemed
to match. The restored picture was also much farther from the
clean picture than our error estimates suggested, even when the
simulation contained no added halo.

The [check](../generated/P6_arc_correspondence.md) tells us to
take both problems seriously. It did not test a better way to
find halos. We have studied these paintings too often to use
them as a fair new test. The [source audit](../generated/P6_arc_source_inventory.md)
shows why a different exposure does not solve that problem.

### D-435 · Does a different catalogue give us new galaxies?

Several telescopes may have looked at the same patch of sky.
We checked where earlier targets were before asking for new
images. [GOODS-South](../generated/P6_field.md) overlaps a
previous target list. We skipped that field. Even a field that
clears this test still needs individual identity checks.

### D-436 · Which parts of the sky remain available?

[These areas](../generated/P6_fields.md) are far enough from the
earlier targets for a catalogue check. Some objects in them may
be stars, too faint, blended together or too small to resolve.
Counting plausible galaxies first can save an entire imaging run.

### D-437 · How many possible galaxies are bright enough?

We checked just the [catalogue entries](../generated/P6_field_photometry.md).
There are enough rows to keep checking. A telescope can record
separate parts of the same galaxy as different objects. We need
to find out how many entries might have that problem before
treating them as independent examples.

### D-438 · Are two spots two galaxies?

A catalogue can split two bright knots in one galaxy. It can also
correctly separate two real neighbors. The [flag check](../generated/P6_field_ambiguity.md)
shows why automatically trusting or rejecting every split would
be risky. We need to know which pixels belong to each spot and
how accurate its position is before counting independent galaxies.

### D-439 · Why do the positions look different?

A map can print the same location with more decimal places.
That is enough to explain the differences in the
[original tables](../generated/P6_field_positions.md).
We still need separate observations to measure how far a
galaxy's estimated centre can move between exposures.
Counting a bright knot twice would make a test look more
independent than it really is.

### D-440 · How many measurements are there?

A telescope team can combine views in different colours to mark
a galaxy's centre once and reuse that mark in each colour's table.
We need [separate observations](../research/P6_field_visits.md)
before using the spread of those marks to judge positional accuracy.

### D-441 · Did Hubble really look again?

A raw photograph and its cleaned copy contain the same light.
We checked the original exposure names and the times when Hubble
looked again. Some galaxy centres fall in separate visits through
the same filter, but far too few for that test on every galaxy.
The [visit list](../generated/P6_field_exposures.md) tells us where
we might measure a position again. It cannot tell us if the galaxy
was clear enough to measure or if both visits share a mapping error.

### D-442 · Did the telescope cover the same spot twice?

For each part of the sky, compare earlier and later visits through
the same filter. A galaxy centre counts once even if several frames
cover it. [Many centres overlap](../generated/P6_field_epochs.md).
The original catalogue can include light from both visits, so each
half must be measured separately. A bad pixel can still spoil a
measurement.

### D-443 · What if one frame is spoiled?

[Check for another frame](../generated/P6_field_redundancy.md)
covering the same spot in the same colour and period. This protects
against losing a frame. It cannot protect against a mistake that
affects both frames, such as the same error in the sky map.

### D-444 · Is the later picture comparable?

A galaxy can look brighter on one side in a different colour.
That can move its apparent centre. The [comparison](../generated/P6_field_transfer.md)
requires the same filter. UDS has later matching frames, but
they do not give another pair of visits in the same colour.

### D-445 · Can all the pictures be wrong together?

Imagine putting the same misplaced grid over every photograph.
Comparing the photographs can tell us how much the marks move
relative to each other. It cannot tell us how far the grid moved.
The [calculation](../generated/P6_field_identifiability.md) shows
why we need a separate reference to check the map.

### D-446 · Why a sharper telescope is not enough

Imagine two bright knots in one galaxy. If the left knot is redder,
it can pull the measured centre to the left in a redder image.
A sharper picture can show us both knots and still give a different
centre. We checked [possible references](../research/P6_field_references.md)
and found no verified way to transfer their position accuracy to
our combined Hubble measurement.

### D-447 · When moving the map matters

Slide or turn a paper map and the distance between towns stays the
same. Stretch one corner and the distance can change. Repeat photos
of the same stretched map can agree every time. Neighbouring light
can also pull a galaxy's measured centre towards a bright knot.
Our [calculation](../research/P6_field_relative.md) tells us how much
room to allow for such errors **if** we can bound them. We still
need evidence for those bounds in both fields.

### D-448 · Checking two bright knots

Imagine a galaxy with a red knot and a blue knot. A telescope that
sees more red light puts the centre closer to the red knot. To check
Hubble with Webb, we need to work out where Hubble could have placed
the centre given what Webb saw. Our [calculation](../research/P6_field_centroid.md)
tracks the possible centres when the light is uncertain. If the
software merged two galaxies, we must flag the pair. Even a small
distance between reported centres cannot settle which object is which.

### D-449 · When a patch of colour matters

Imagine the same galaxy getting twice as bright everywhere. Its centre
stays put if we keep the same outline. Now brighten just one patch on
the left. The centre moves left. The two telescopes give different
weight to each colour, so a bright patch can affect them differently.

Our [filter comparison](../generated/P6_field_overlap.md) shows where
to check that effect. A filter still lets some light through near its
edges. The table cannot tell us how bright a patch actually is.
The calculation checks a proposed range for the centre if the inputs
are reliable. We still need to establish that for actual galaxies.

### D-450 · Can a colour map tell us where a galaxy is?

Imagine balancing a photo on your fingertip, with brighter patches
weighing more. The balance point is the centre we want. A spectrum at
each patch can reveal that a bright knot belongs to a neighbour.
But the map can end before the galaxy does. Even a faint patch far
from your finger can tip the balance.

Our [calculation](../research/P6_field_spectroscopy.md) checks whether
different pictures could give identical measurements and still balance
at different places. If we can limit how much light the map missed and
how far away it lies, we can limit how far the balance point moves.
We have not measured those limits for the galaxy pairs in either field.

### D-451 · Why a wider photo can still leave us unsure

Imagine a dim patch just outside the map. Put the same patch on the
opposite side of the galaxy. Both photos now have the same total light
and the same amount at each distance from the centre. Yet the balance
point moves in opposite directions.

A wider photo can still help if we know how much light it might have
missed in each ring, including where neighbours overlap. Our
[calculation](../research/P6_field_outskirts.md) asks how far the
balance point could move in the worst allowed arrangement. A stack
of many galaxies cannot tell us that limit for one particular pair.

The [classifier table](../../README.md#image-classification-compared-with-ml4sci-deeplense)
now shows the strongest entry in the archived Model I transformer table
as well as its filtered median. We compare the same Lenser run twice.
Recognizing the kind of image and pointing to the right spot in it
are different tests.

### Why a good guess can still miss a halo

Imagine asking someone to point to a tiny mark on a photo. If we
only count the times they first said they saw a mark, we leave out
every mark they missed. If we give them the clean photo, we also
make the problem easier than it will be at the telescope.

The [comparison rules](../research/P6_D453_comparison.md) count all
the hidden marks and the false alarms on photos without a mark.
Both methods have to use the same observations. We need galaxies
that played no part in designing the search before we can tell
whether a change really helps.

### Why the easiest galaxies cannot fill the sample

Imagine a photo where two bright patches touch. They could be two
galaxies, or two bright knots in one galaxy. If two catalogues agree
that light is there but disagree about how many objects it belongs
to, counting names can give us the wrong answer.

We [counted how far the simpler cases could take us](../generated/P6_field_capacity.md).
Even giving the repeat observations every possible advantage leaves
some difficult cases without that check. We need an independent way
to tell when the software split one object or merged several.

### Can a spectrum tell us which galaxy is which?

Think of hearing two voices through a wall. You might hear that they
are different without knowing which window each speaker is behind.
Light poses a similar problem. The gas in a single galaxy can also
move at different speeds.

Our [spectral check](../research/P6_field_spectral_overlap.md)
asks whether a single galaxy could still explain the measurements.
It keeps uncertain interpretations open. Even if we could rule out
one galaxy, we would still need to connect each spectrum to the
correct patch of light before counting separate galaxies.

### Can the alarm setting make one detector look better?

Suppose both detectors point to the right place, but only one raises
an alarm. The quieter detector may have learned an unusually strict
cutoff from a strange image with no halo. It would lose the comparison
even if it ranked the right locations just as well.

Our [planning calculation](../research/P6_comparison_budget.md) gives
each cutoff a range. To test a win, make the decision harder for Lenser
and easier for its rival within those ranges. Count every injected halo,
including misses. A smaller control sample can save effort but leave so
much doubt about the cutoffs that the comparison cannot resolve a win.

### What if more smooth examples still miss the problem?

Imagine two cutoffs with no smooth images scoring between them. Moving
the cutoff appears harmless on smooth images. But every real hit could
score in that gap. Raising the cutoff would lose them all. The
[calculation](../research/P6_comparison_power.md) shows exactly where
we would need evidence about correct positions on injected images.

### How would we check whether the cutoff hides an advantage?

On the same images give Lenser the harder cutoff and its rival the
easier one. Count correct alarms, including every miss in the denominator.
Separately count how often a correct location disappears when we raise
the cutoff. Both detectors could lose a hit on the same image.

A detector that never finds anything would also lose nothing. That is
why the [proposed pilot](../research/P6_localization_pilot.md) compares
actual correct hits. We have checked the arithmetic only. A future
pilot needs fresh galaxies that will never enter the final evaluation.

### D-459 · Is that a second galaxy or a bright patch?

A light on a distant house could look like a second house. Counting
every light separately would let the same house appear in practice
and in the exam. A sharper picture helps, but we need examples with
known answers, including neighbours that our catalogue missed.

Once the galaxies qualify, hide part of each image. Predict the missing
light using the estimated path of the rays, then repeat with the path
known to the simulator. A consistent improvement would give us a reason
to work on the lens map. A detector still has to find an unknown halo
and keep quiet when there is none.

The [calculator](../../scripts/s3_geometry_power.py) checks how often
that improvement would have to happen for the experiment to have a
good chance of passing. It counts wins over independent galaxies.
The [tests](../../tests/test_s3_geometry_power.py) check both sides
of the cutoff and reverse the power calculation. These
[planning numbers](../generated/P6_D459_geometry.md) say nothing about
how often the detector actually succeeds.

### D-460 · Finding the other views

Gravity can show the same galaxy in several places. Give the model
one image position and ask where the others appear. The solver traces
the light backwards and then finds every path forward. The runner leaves
out related systems together. The report charges for missing images,
extra guesses and positional errors. The [oval lens](generated/P6_counterimage.md)
made smaller mistakes on average but fewer close matches. These are
catalogue positions. This exercise never asked where a small halo was.

### D-461 · Compare distances where the telescope sees them

A lens can stretch a galaxy much more in one direction than another.
A small error tracing the light back can mean a large error on the sky.
The new fit asks how far all the images would need to move to agree
about their origin. We still scored the actual positions predicted by
the full lens equation. The [comparison](../generated/P6_counterimage_metric.md)
shows why we kept several checks. Some guesses landed closer, but the
model also predicted more images without a catalogue match. We stopped
there. Finding another image of a known galaxy is a different question
from finding a faint disturbance caused by a small halo.

### D-462 · Count the galaxies, then check how their light was assigned

A galaxy can sit in front of several distant quasars. Counting every
pair gives the same galaxy extra votes. The [sample check](../generated/P6_public_sample.md)
counts it once and asks whether even the most generous total is large
enough. The sky check examines one direction for possible prior use.

A second trap is tracing a galaxy's outline on a photograph and using
that outline to extract its spectrum. If the outline joined two objects,
the spectrum can inherit that mistake. The [review](../research/P6_D462.md)
explains why a separate measurement needs its own way to find the objects.

### D-463 · Why several galaxies can share a mistake

Suppose one photograph has an error in the background level. Every
galaxy measured from that photograph can inherit the error. More
galaxies in the same picture can give useful detail, but the shared
mistake can make the evidence look stronger than it is.

The [field check](../generated/P6_muse_fields.md) groups measurements
that share the observation used to find the galaxies. It also checks
whether fields with different names used the same Hubble exposures.
The [program](../../scripts/s3_muse_fields.py) checks the original sky
direction and file contents so an old response cannot silently move to
another field. The [report](../../scripts/s3_muse_fields_report.py)
counts each linked set once when all its exposures are used. The sample
falls short even if every permitted field supplies a suitable galaxy.
The detector has yet to face this test.

### D-464 · How many separate observations can we use?

Imagine laying two sets of transparent maps over the sky. One marks
where Hubble took photographs. The other marks where MUSE measured
spectra. The [reader](../../scripts/s3_frame_tap.py) checks each list
against its archive. The [geometry code](../../scripts/s3_frame.py)
lays both outlines on the same flat map near each observation. It
draws a link when their interiors overlap.

The [saved graph](../../scripts/s3_frame_archive.py) remembers these
links. The [report](../generated/P6_frame.md) first asks how many
pairs can be made without using a product twice. It checks this by
finding a set of products that touches every link. Every separate
pair has to use a different member of this set. Then it asks what
happens if all linked observations must stay together. That leaves
fewer separate opportunities.

The key remaining question is about the light. Two bright patches
might be neighbouring galaxies or parts of the same galaxy. A
telescope footprint cannot decide which. Without an independent check,
a reconstruction mistake could still look like the disturbance from
a small dark matter halo.

A reviewer spotted that the archive sometimes builds different files
from the same telescope visit. The [follow-up](../generated/P6_frame_links.md)
links those files by observation ID. This joins some areas we initially
counted separately. We can check that arithmetic from the saved graph.
We still need independent evidence about the actual galaxies.

### D-465 · Why two people agreeing can still miss a galaxy

Imagine giving two people the same list of bright patches and asking
whether each patch is a separate galaxy. They can agree on every entry
and both miss a faint neighbour that never made the list. If we give
its light to the wrong galaxy, the detector may mistake that error
for a halo.

The [new check](../generated/P6_identity_reference.md) follows the
published observation IDs back to our saved telescope visits. Several
studies use the same observations, so each connected area counts once.
The exact spectrum file and a compatible camera programme still cannot
tell us which galaxy supplied the light. We need a separate reference
that checked whole patches of sky, including missed and ambiguous
objects. [Evidence and decision](../research/P6_D465.md).

### D-466 · Why another picture can help

A cluster can bend light from the same spiral galaxy into several
images. One image might lie behind a bright foreground galaxy while
another shows the same spiral arm more clearly. A useful test would
hide the overlap and predict how much light the arm contributes there.

Two guesses can give the same total brightness. Moving a little light
on one side from the spiral to the foreground and doing the reverse on
the other side can shift the spiral's centre. A detector might then
mistake our error for a halo. We need an independent way to limit that
shift. [The observation list](../generated/P6_refsdal_ancestry.md)
shows which files belong together. [The proposal](../research/P6_D466.md)
explains what would have to be measured. No new galaxies were approved.

### D-467 · Using a spectrum to separate overlapping light

The light from the foreground galaxy has dips at wavelengths where
stars absorb light. The distant spiral has its own pattern, shifted by
a different amount. If we know how strong a dip could be in each galaxy,
we can ask which mixtures explain the dip we see. The [calculator](../../src/lenser/foreground_share.py)
keeps the full range of answers. A weak or shared feature may tell us
very little. To estimate what Hubble sees through its wider filter, we
also need to know each galaxy's colour.

A slit collects light across a narrow strip of sky. Even with the right
amount for the strip, we can assign too much light on the left and too
little on the right. That can move the apparent centre. [D-467](../research/P6_D467.md)
explains why seeing the foreground in the published spectrum helps
choose a test but leaves the small-halo search unchanged.

### D-468 · Knowing how far a telescope moved

Imagine sliding a narrow window over a picture. The ruler tells us how
far we moved the window. If we placed it wrong at the start, every move
can agree with the ruler while the view stays shifted.

[The measurement script](../../scripts/s3_refsdal_ob2.py) reads the
telescope records and checks the moves. The [report](../generated/P6_refsdal_ob2.md)
compares them with the starting position and checks which calibration
files the exposures share. Both views were aimed at the galaxy. Subtracting
them can erase a common glow, and a bright star viewed through a wider
opening cannot tell us how much galaxy light fell outside ours. We
would need independent stars to check the position before measuring
that light. [The decision](../research/P6_D468.md) keeps the test closed.

### D-469 · Checking the telescope against stars

Imagine placing a transparent map on a photo. If all the landmarks
are on your right, a slight bend in the map on the left might go
unnoticed. We wanted stars around the slit to line up the map, then
different stars around it to check the result.

The [calculation](../../scripts/s3_refsdal_registration.py) used a
catalogue and the camera records to predict where the stars would fall.
The [table](../generated/P6_refsdal_registration.md) shows the problem.
Every shared star with measured motion lands on the same side. We
stopped before opening the photos. That leaves the telescope's actual
alignment unknown. It also leaves our small-halo score unchanged.

### D-470 · Why an internal lamp cannot locate a galaxy

Imagine looking through a narrow opening while someone moves a picture
behind it. Checking that the opening is straight tells you very little
about which part of the picture you can see. Inside the telescope, a
lamp helps measure how the instrument flexes. It never sees the galaxy.

The [calculation](../../scripts/s3_refsdal_calibration.py) follows the
lamp and science records separately. The [reader](../../scripts/s3_refsdal_calibration_report.py)
checks which files the reductions used. In the [table](../generated/P6_refsdal_calibration.md),
the signed projection tells us which way a shift toward the zenith would
cross the slit. It cannot tell us how much light went through. All the
views could share the same placement error, which disappears when we
subtract one position from another. We closed this route without
changing the small-halo detector.

### D-471 · What if a galaxy fools the detector in a predictable place?

Imagine a practice picture with a bright arc. The detector points at a
bend even when there is no small halo. Make a second version by adding
a simulated halo somewhere else. During training we can teach it to
prefer the added halo over that misleading bend. During the actual test
it sees a single image. A control uses the bend from a different source
behind the same lens. If that works just as well, matching the original
galaxy has not earned its place.

[Design](../research/P6_D471.md) · [Count checker](../../scripts/s3_d471_design.py).
The checker counts how often a fixed error limit might be crossed by chance
using binomial probabilities. It also accounts for asking several questions
at once. It cannot say how often a detector will succeed. We still need
approval, software checks and independent evidence from real images.

### What the D-471 fixture can tell us

Imagine two pictures drawn with the same pencil, one with a tiny extra
bend. If the pencil is too blunt, both drawings may look accurate while
the bend itself comes out wrong. We draw more finely and check the bend
separately. We also give the old detector each picture alone and check
its answer after reversing the order.

The [spatial checks](../research/P6_D471_fixture.md) use a practice map.
They ask whether the penalty points at the intended false peak and whether
switching the companion changes the learning signal. No weights are
updated. Only a separate blind test could show that this helps find a halo.

The Mac can do the reference arithmetic on its processor. It checks the
same simulated light and the same scoring rules. A successful Mac check
would still leave the speed and numerical behaviour of a GPU untested.
The receipt records which machine did the work.

The Mac repeated the same answers when the pictures came in reverse order.
A warning also appeared on simple sums with known answers. Those sums
were correct. The detector did much more complicated work, so checking
a different numerical library still matters. The [warning audit](../generated/P6_D471_mac_audit.md)
separates that question from whether the detector can find a hidden halo.

### Why check the fit status separately?

A calculation can return a number after the solver has run out of time
or steps. We check the number and the solver's report separately. The
[fixed controls](../research/P6_D471_numerics.md) ask whether the code
recognizes success, stops on a failed attempt and rejects impossible
numbers. A deliberate bad input tests the alarm. It tells us nothing
about how often a fit failed on previous galaxies.

### What slipped through the check?

A helper fit could run out of steps without stopping the detector.
Another problem appeared when we deliberately returned an impossible
slope. Limiting a proposed step can make an infinite slope look like
a finite step. We need to check the slope before applying that limit.
The [controls](../generated/P6_D471_numerics.md) tested the alarm.
They cannot tell us whether a previous galaxy fit had either problem.

### How can we add a safety check without changing the answer?

The [guard](../../src/lenser/d471_safety.py) watches a private copy of
the calculation. It returns each valid number unchanged. Each time
the solver tries to fit a patch of light, the guard records how that
attempt ended. Even a discarded patch must have a valid fit. The
[comparison](../../src/lenser/d471_safety_controls.py) gives the original
and checked calculations the same inputs. It compares their settings,
steps, outputs and tied winners. We deliberately feed in bad values
to see exactly where the guard stops. These checks cannot say whether
the detector can find a smaller halo.

The [new controls](../generated/P6_D471_safety.md) stopped the bad
attempts and kept the valid answers. We now know when these particular
calculations should be rejected. To find out whether the model can
locate a smaller halo more often, we still need the [blind comparison](../research/P6_D471_screen_request.md).
It counts every injected halo and checks false alarms on galaxies
without one. Those results would apply to the tested simulations.

### D-471 · Why check the hardware?

Give both machines the same made-up numbers and the same starting model.
Check which wrong location each would penalize and how it would change
every weight. Calculate the expected penalty and its direction separately.
A fast update is useful only when these checks agree. Throw away the
updated weights. This exercise cannot tell us how often the detector
will find a halo. [Protocol](../research/P6_D471_readiness.md)

The [readiness result](../generated/P6_D471_readiness.md) shows why
we check more than the answer. Both machines picked the same places
and agreed on the score. When they calculated how to change the model,
some changes differed too much. The check stopped there. We have no
evidence yet about better halo recovery.

### D-471 · Which calculation diverged?

A weight can receive many tiny corrections that add up to almost zero.
Computers may add them in different orders. A small change can also
switch which pixel wins, so we need to check those choices too. The
[backward diagnostic](../research/P6_D471_backward.md) feeds each
operation the same numbers, then adds the contributions independently
at higher precision. We also check how much the model would change.
All inputs are fixed patterns and every change is discarded.

The [saved comparison](../generated/P6_D471_backward.md) separates
the inputs to a sum from the way a machine adds them. Both machines
still disagreed when they added the same list. Adding that list in order
gave the CPU answer. The model would have taken the same step for that
particular bias. Elsewhere a tiny difference near zero changed a step
more, because the optimizer divides by a small number there.

Some other differences are larger than our calculation allows for
ordinary direct sums. We cannot see exactly how the GPU grouped those
operations. That leaves the cause open. We stopped without changing
the detector or testing it on galaxies.

### D-471 · Why the saved positions matter

Imagine checking a bill for the largest error in money and the largest
error as a share of a small purchase. They can point to different items.
The saved report kept a location for one check and only a count and
peak size for the other. The [new reading](../generated/P6_D471_execution.md)
rules out many displayed locations for the second check.

The [proposal](../research/P6_D471_primitive_plan.md) uses numbers small
enough to add exactly in any order. A different answer would tell us
that ordinary rearrangement alone cannot explain that calculation.
We would also need a record of exactly which GPU operation ran.
The test has not run. How often the model finds a halo is still open.

### Why the proposed GPU check stopped

The [records](../research/P6_D471_capture.md) tell us which software
was installed. They cannot connect a particular calculation to the
memory that held its inputs and answer. We couldn't verify a way to
collect that evidence on this machine before spending GPU time.

The [budget table](../generated/P6_D471_budget.md) counts time on
every allocated card. The host clock runs too. With the proposed
fixed order of sums, we could time one expensive calculation repeated
throughout training. A slow result could rule out this schedule. A fast
one would still leave most of the work to measure. Even with identical
gradients, some changes to weights missed the reference. We still need
to check the entire model before testing it on simulated halos.

### Timing one repeated calculation

Each filter weight collects products from the same image positions
in a fixed order. Grouping nearby numbers first can change a rounded
sum. The [dW test](../research/P6_D471_dw.md) checks the order with
small examples where the difference is visible. It checks the full
shape against sums we can compute exactly with integers. Only then
can we time the calculation. If this part would use the entire training
allowance at that speed, the proposed schedule is too risky. A shorter
time leaves the cost of all other operations open.

The [service record](../generated/P6_D471_dw.md) shows we cancelled
while waiting. The clock in that record measures waiting and responding
to the queue. The calculation itself has no recorded duration. Giving
it a time of zero would falsely make the method look fast. The receipt
reader requires an absent measurement and leaves feasibility open.

### Why a fresh queue attempt changes the timing target

[This cost test](../research/P6_D471_dw2.md) asks how long one part
of a model update would take. The project sets aside the entire allowed
time on submission even if the job never reaches a GPU. That leaves
less time for the same planned work. A queue cancellation gives us
no speed measurement. A fast result on its own would still leave the
other operations, the accuracy checks and the halo experiment open.

The [measured block](../generated/P6_D471_dw2.md) cleared this check.
Here the GPU and CPU combined products in the same prescribed order.
Tiny differences from an ideal sum can arise because the machine rounds
as it goes. The [reader](../../scripts/s3_d471_dw2_report.py) checks
the machine results and the ideal reference separately. The next cost
question concerns everything left outside this block. Detecting a halo
would require a separate blind test with a limit on false alarms.

The [offline review](../research/P6_D471_close.md) found a second
problem. The computer saves a weight after several steps. Rounding it
partway through can change the last digit. When we subtract the old
weight to measure a tiny update, that digit can matter. This explains
the saved failure examples. The archive lacks enough detail to check
every failure. The whole network would also need unverified speedups.

The [next proposal](../research/P6_D472_proposal.md) asks whether a
small set of measurements of the shapes of arcs can help find a halo.
During fitting we would compare the same scene with and without a halo.
At the test the detector would see only one picture. It must point to
the right place while keeping false alarms low. That test has yet to run.

### D-472 · Why the new method passed its check and still has to wait

Imagine matching a small bend in a line. You can measure how quickly
brightness changes and how sharply the line turns. The new method
looks at those changes with several amounts of blur. When learning,
it can compare the bend with the same picture before a change.
When tested, it gets one picture and must find the right place alone.

A [second calculation](../research/P6_D472_cpu.md) checked the answer
by a different route. The first kept running sums. The second reduced
small batches of equations, preserving their squared errors. We also
changed which pictures were paired. Where we measure a bend matters
because the same picture can have different bright spots inside
different regions.

The [timed check](../generated/P6_D472.md) used invented patterns.
Both calculations agreed. We still need the original methods for a
fair comparison, and they spend most of the time rebuilding the light
in each picture. The [next proposal](../research/P6_D472.md#one-alternative-for-separate-approval)
would give separate pictures to separate workers. Each must reach
the same answer as before. We still have no evidence here that the
new method finds a halo.

### D-473 · Why scheduling matters

Suppose each person must rebuild the light in one picture and then
check it twice with different assumptions about halo mass. Giving
a whole picture to each person lets them work at the same time.
Splitting the two checks could force them to rebuild the light twice.

We first saved the answers from one worker. Two workers then handled
different patterns and swapped them on replay. The [evidence](../generated/P6_D473.md)
shows their answers matched down to the last byte. We included time
spent waiting for the slower worker, starting the calculation and
saving the results. The [proposal](../research/P6_D474_request.md)
would test whether that schedule also works when light bends in a
simulation. We have yet to test whether a detector finds a small halo.
