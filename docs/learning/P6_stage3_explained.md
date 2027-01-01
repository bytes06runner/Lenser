# P6 stage 3 explained: building M7 (D-158 to D-162)

Plain-language companion to decisions D-158 to D-162. No results are quoted here: numbers live in the results
files named in `docs/decisions.md`. This note explains *what* was built and *why*, so every file can be defended.

## 1. Why a stage 3 at all

Stage 2 tried to make the frozen classifiers honest under realistic observing shifts (blur, noise, different galaxies,
different dark-matter worlds) and did not reach the registered bar. The research round (D-160) gave one organising
argument. Changing how often a nuisance appears in training shifts the ideal classifier's answer by an amount that
depends only on that nuisance. So:

- if the nuisance looks the same under every class (blur), the network just has not learned enough yet;
- if the nuisance can *imitate* the class (clumpy galaxies look like subhaloes), no after-the-fact calibration can
  fix it: the training data must contain it;
- if a test condition lies outside everything seen in training, nothing is guaranteed.

Hence M7: show the network the conditions, cover the confusable things in training, and train it to be honest.

## 2. The data engine: a bank of ray maps, painted on the GPU

Drawing a lens with dark-matter haloes (pyHalo, lenstronomy) takes seconds on a CPU; training needs millions of
images. The trick (D-159): a lens bends light the same way whatever galaxy sits behind it. So, for each lens, we
store once *where every pixel's light ray comes from* (the **ray map**). Painting any galaxy behind that lens is
then just "look up the galaxy's brightness at those points": milliseconds on a GPU.

- **Counterfactual triplets** (D-160): each lens is stored three times: smooth, with CDM subhaloes, with a vortex.
  Images from a triplet differ *only* in the dark matter, which teaches the network to look at the right thing.
- Every time a lens is used it gets a fresh galaxy (real COSMOS, clumpy or smooth Sersic), fresh blur, noise, pixel
  size, a rotation and a small shift. The bank is finite, the images are not.
- The CPU work runs on Kaggle CPU sessions and the Mac; the GPU only paints and trains (D-162).

## 3. Drawing finer than one point per pixel (D-160, D-161)

The original simulator measured each pixel's brightness at its centre only. For small sharp galaxies this misses part
of the subhalo signal. Stage-3 images (except the clean R0 share) are drawn at 4 x 4 points inside each pixel.

But the bank only stores rays at pixel centres, so the in-between rays are *interpolated*. Interpolation is a smooth
guess and fails where the lens is "sharp": the main lens's centre and the point-like clumps. D-161 computes those
sharp parts from their formulas at every sub-point and interpolates only the gentle remainder. Point masses are
treated exactly only in a small window around each one (farther away they are smooth), which keeps the cost low.

**Amendment 2 (the foreground map).** Some haloes lie *in front of* the main lens. They nudge each ray before it
reaches the main lens, so the sharp parts must be evaluated where the ray actually arrives, not where it started.
A second small bank stores this nudge for every pixel. The accuracy script compares the painter with lenstronomy's
own fine render, in units of each pixel's noise, with and without this correction.

## 4. How the network is trained (D-162)

- **Input:** the image divided by its own noise level and passed through arcsinh, so faint and bright images share
  one number range.
- **Told the conditions (FiLM):** blur, pixel size, noise and exposure are given to the network, which uses them to
  scale its internal channels. It starts exactly as the ImageNet-pretrained ResNet-18 used by earlier models.
- **Loss:** cross-entropy plus Brier (the registered score), with **group DRO**: groups of images (class x galaxy type
  x difficulty) that are currently doing worst get more weight, within limits so a hopeless group cannot take over.
- **Teacher:** a network that sees perfect images (no blur, no noise) is trained first and calibrated. The student,
  seeing the degraded image, learns to match the teacher's probabilities. This teaches *how sure it may be*:
  confident when the evidence survives, unsure when blur and noise erased it.
- **Batch mix:** part of every batch is the exact clean recipe (so clean accuracy is protected), part is triplets
  with identical galaxy and noise, the rest single images.
- **Choosing the checkpoint:** the training step with the lowest worst-group Brier on a fixed validation set made
  from validation lenses and validation galaxies (never a test set).
- **Bank size pilot:** 5k, 15k and 30k lenses. If the network does much better on lenses it trained on than on new
  ones (the memorisation gap), the bank is too small.
- **Ablations:** A without condition information, B without clean share, teacher and pairing, C with only simple
  Sersic galaxies. They show which ingredients matter.

## 4b. Two runs per Kaggle session

Each Kaggle GPU session has two graphics cards (T4 x2) and Kaggle counts the whole session against the weekly quota.
One training run only uses one card. So the job can now start a second run (another seed or an ablation) on the
second card in the same session: the same price for twice the work.

Two runs would each need the whole lens bank in memory, and two copies do not fit. The bank is therefore written once
to disk as plain arrays and both runs *memory-map* it: the operating system keeps one copy in RAM and both processes
read from it, like two people reading the same library book instead of each buying one. Tests check that training
from this shared copy gives exactly the same numbers as training from the in-memory bank.

## 5. Guard rails that stay in place

- Development runs use only training-side data; the v3 test ladder is generated and sealed *after* the stage-3 plan
  is pre-registered (`prereg-v3`), and models are frozen after that.
- Every GPU run starts only after Srijeet approves a GPU-hour projection computed from a measured timing results file.
- Every results file records the commit, config, seeds and package versions; files from uncommitted code are marked
  dirty and cannot reach the paper.

## 6. Questions (answers at the bottom)

1. Why can a ray-map bank be reused with any background galaxy?
2. Why does interpolating the ray map fail near point masses, and how does D-161 fix it cheaply?
3. What does the foreground map correct, and why is it needed only for lenses with line-of-sight haloes?
4. Why use a teacher that sees perfect images instead of forcing the network to give the same answer on clean and
   degraded versions of an image?
5. What would a large memorisation gap in the bank-size pilot tell us, and what would we do?
6. Why does running two seeds in one Kaggle session halve the GPU-hour cost, and why does it need a memory-mapped bank?

---

<details><summary>Answers</summary>

1. Lensing depends only on the mass distribution and geometry, not on the light of the source. The ray map says
   where each pixel looks in the source plane; any galaxy placed there can be sampled at those points.
2. A point mass's deflection grows like 1/distance, a spike that a smooth curve through grid points cannot follow.
   D-161 adds, only inside a small window around each point mass, the exact deflection minus its own interpolation;
   outside the window the interpolation is already accurate.
3. Haloes in front of the main lens bend the ray before it reaches the main-lens plane, so the main lens's sharp
   centre and the clumps are met at a shifted position. Without line-of-sight haloes there is nothing in front, the
   shift is zero and no map is needed.
4. Forcing equal answers would make the network as confident on a blurred image as on a sharp one, which is
   dishonest when blur erased the evidence. The teacher's probabilities, averaged over what the degraded image allows,
   are exactly the honest target for the degraded image.
5. That the network recognises the training lenses themselves instead of learning substructure in general: the bank
   is too small. We would pick a larger bank size (the pilot exists to make this choice before the registered runs).
6. Kaggle charges the whole two-GPU session and one run uses one GPU, so a second run on the idle GPU costs nothing
   extra. Each run would otherwise hold its own copy of the bank in RAM, and two copies do not fit; a memory-mapped
   file is shared by both processes through the operating system's page cache.

</details>

### What the bank check can tell us

The bank holds simulated lenses. A student can learn features specific to familiar lenses, so we
compare its accuracy on familiar and unfamiliar lenses using validation galaxies in both cases.
The difference is a warning sign. A single draw can also reflect differences in image difficulty.
Even the largest pilot bank missed the target. Moving to a larger bank alone has no clear support yet.

The instrument check reuses the same simulated scene and changes either blur or background noise.
The renderer applies the change before resizing the image. The model gets the updated observing
conditions and the corresponding brightness scaling. Replaying a random seed keeps the draws linked,
although changing the incoming light can change the photon noise too. A changed prediction may be
reasonable when detail is lost. We also check probability errors and false alarms on smooth lenses.

### Checking familiarity with matched pictures

Imagine showing every student the same source galaxy under the same observing conditions, changing
which lens bends its light. Some lenses came from a pool available to every student, others only from
the larger pools. The validation pool was used for choosing checkpoints. We compare the models on
all of them. If the advantage follows which pool a student trained on, familiarity deserves closer
investigation. If every student struggles with the same lenses, the lenses may simply be harder.

Repeated pictures of a lens count together when estimating uncertainty. Otherwise taking more
pictures of the same objects could make the answer look more certain than it is.

### When the shape of a lens triggers an alarm

A smooth galaxy can bend light into a ring. Its characteristic scale is the Einstein radius.
The ring can also look stretched because the galaxy is elliptical or nearby matter distorts
the light. None of these changes requires adding a small clump inside the lens.

We start with a smooth lens and change one property at a time. We also try the reverse,
restoring one property while keeping the others varied. That tells us whether correcting
a single property could be enough. A model that always says smooth would pass a smooth-only
test. Any proposed fix must also find genuine simulated injections on separate scenes.

### Giving varied lenses their own training groups

An average can hide a model's mistakes on unfamiliar lens shapes. During training we now keep a
separate error tally for those shapes within each class and observing condition. The trainer gives
more attention to groups where errors stay high. The control uses the earlier grouping. Both
students must still work from images and instrument settings alone. We check how often each student
raises a false alarm while finding the same share of simulated injections.

### A single alarm threshold

We set how much evidence should trigger an alarm using one collection of pictures. We then apply
the same rule to other pictures without telling the model which lenses are simple. We count both
missed injections and false alarms. Even when a rule catches half the injections in the first
collection, it can miss most of the difficult ones in the second collection.

### Why fewer alarms can still disappoint

The new training groups reduced false alarms on varied lenses at the default decision rule, but
also missed more injections. At the same detection rate, the apparent false-alarm benefit disappeared.
Checking the last training step separately left this conclusion unchanged.

We then compared a smooth lens with its own injected version. That comparison can reveal a tiny
change that would be invisible among different galaxies. The model often reacted differently
across the simulation recipes. A telescope does not give us a second picture of the same galaxy
with the clump removed. We still need a method that works on individual pictures.

### Why the same model can look good and still miss a clump

Imagine comparing two pictures of the same simulated lens. We add clumps to one and
draw fresh noise for both. Many differences between galaxies cancel because the scene
is the same. Now replace the smooth picture with one from another galaxy. The shape
of that galaxy can change the score more than the clumps do. That second comparison
is closer to how the model would have to rank individual images.

We checked whether the difference came from sharing noise or estimating the paths of
light rays between pixels. The pyHalo response survived independent noise. Recomputing
ray paths directly gave the same direction of change in a small sample. Neither check
tells us that the model found a particular clump.

We also measured how much the clumps change the expected image at the telescope's
pixel scale. We allowed ordinary changes in brightness, position and shape to explain
some of the difference. That adjustment can remove part of a genuine signal too.
We can do this check because the simulator gives us the smooth picture. We could not
give that picture to a model looking at an unknown lens.

On varied lenses, the final classifier could give less misleading probabilities while
still having trouble telling the classes apart. We then kept the strongest response
and the spread of responses in earlier layers as well as their averages. That change
hurt the main ranking comparison. These summaries still throw away where the response
happened. A useful next test is whether the model needs to see patterns along an arc.
The answer remains open. See D-173 through D-178 and their linked results.

### Can a model learn where to look?

For the spatial pilot, we simulate the same galaxy with and without a change in the lens.
We compare the expected light in each region before adding detector noise. The network
gets the noisy image and learns to place more weight on the regions that changed.
At evaluation it only gets a single picture and the instrument settings.

Another model gets the same training hints shifted to the wrong place. A third gets
only the class labels. If the aligned model beats both and the original classifier,
that is a reason to investigate the location hints further. A change in brightness may
extend far from a clump, so a highlighted region does not tell us a clump is located there.

We also tried focusing on edges at different distances from the image centre. It helped
compared with one way of summarising the image, but scrambling which regions belonged to
each ring gave similar results. This comparison shows why we need more than one control.
See D-179 and D-180.

### Why location hints did not earn a larger run

Giving the network the correct hints during training helped balance its confidence across
classes. But when we asked it to catch the same share of injected images, it flagged more
smooth lenses too. The simpler model still did better on this test.

We checked whether a different way of turning the scores into a decision would help. Adjusting
the probabilities made them a little more accurate on average. Giving every class equal
probability still did slightly better on the varied lenses. More flexible rules lost accuracy
on clean images. We therefore kept the original model as our comparison point. See D-181.

## When should the model ask for help?

A lens can bend light unevenly even when we add no dark matter clump. An image can
therefore look surprising because the main lens has a complicated shape. D-182 asks
whether fitting the image can help choose which predictions a scientist should check.

- `sim/hard_negatives.py` keeps a lens and source together while changing the main
  lens shape or adding structure. Shared random numbers reduce accidental differences
  between versions, but a brighter pixel still gets more photon noise in counts.
- `inference_gate.py` starts from the light in one image and fits an elliptical source
  seen through a centred lens with shear and a quadrupole. The flexible fit lets the
  lens bend light in more angular patterns. Both fits use the same detector pixels,
  blur and noise weights. We measure how much the fit improves and how much structure
  remains. This is an approximate description of the image. It cannot establish a
  clump's existence. The gate learns which measurements tend to accompany mistakes.
- `scripts/s3_hst_gate.py` compares methods with the same number of accepted predictions.
  A fixed score threshold can accept a different fraction on new images. We record that
  too. We resample complete lens groups because the images within a group are related.
  The compact injection is a truncated halo. Its mass label describes its parent profile
  before truncation. It has no training class, so only its binary flag is counted.
- `roman_background.py` measures the typical scatter of empty sky using the median
  absolute deviation and checks whether neighbouring pixels fluctuate together.
  A rendered publicity image has already been processed for display. Only calibrated
  sky data with quality flags and uncertainties can support this comparison.

### From review to a different decision

A review rule cannot correct a classifier that always gives the same answer. In
D-184, `scripts/s3_hst_readout.py` instead learns how the fit measurements relate
to each possible answer. To check whether this is just measuring how disturbed an
image looks, one comparison sees only the average squared mismatch. Another sees
only the original network outputs. The same lens reappears with a clumpy source
and with extra blur. Count the lens once when estimating uncertainty. Success here
would apply to these simulated classes and this observing setup only.

### Could a bright knot in the galaxy explain the mismatch?

D-185 maps bright leftover pixels back through the fitted lens. It adds small positive
light components at those candidate source positions, then predicts how they would
look after lensing and blur. The component brightnesses minimise the weighted error
and cannot be negative. The lens is held fixed. The method can absorb noise and lens
errors too, so a better fit alone does not identify the cause. The classifier has to
do better on different lenses, including against a control that simply measures bright
and dark peaks. `scripts/s3_source_light.py` also tests whether a finer rendering grid
changes the labels.

### Checking these decisions without a GPU

Run `.venv/bin/python scripts/s3_review_replay.py` after installing the package.
The early review counts are read directly. The later predicted labels are rebuilt
from the saved measurements by subtracting the training mean, dividing by the
training spread and applying the stored class weights. The largest score wins.
A confusion table counts each true class by the answer given. The script stops
if the rebuilt table disagrees with the stored result.

### A control for the extra freedom

`scripts/s3_detector_control.py` adds bright patches directly to the image. The
source model instead puts those patches behind the lens, where the same patch
can appear in multiple places. Both get the same number of adjustable brightnesses.
Their difference helps test whether lensing geometry contributed to the prediction.
This question came from looking at the previous results, so the answer needs a
fresh test before it could support a scientific claim.

The detector comparison's uncertainty includes no difference. A stronger test
would find a bright knot on one arc, then use the lens to predict where the same
knot should appear on a different arc. Success there would say more than fitting
the pixels used to find the knot.

### Hide half the light

D-188 asks whether a fit to one side predicts the other. `lenser.cross_arc` blanks
the hidden pixels before even guessing the starting lens. `AngularFit` integrates
over a selectable grid inside each pixel. The fitted lens tells us where light
from each candidate knot could appear elsewhere. Flip the extra light upside
down for a comparison with the same brightness pattern in the wrong place.
`scripts/s3_cross_arc.py` measures the error on every hidden pixel, swaps sides,
and checks both finer and coarser fits. Count each lens once. A better score
would support predicting light across the image. It would not identify dark matter.

### Which way would mass move the light?

D-189 tests how much an image mismatch resembles the change expected if we
slightly changed the bending of light. `lenser.bending` averages the deflection
from a continuous line with a softened centre, then computes the predicted
brightness change using the fitted source gradient. The code removes patterns
that small changes to the fitted smooth model could also produce. This is a
local linear approximation. Constraints on those parameters may be active.

`scripts/s3_bending.py` compares several measurements on the same image. A
rotated version points each deflection sideways as a control. A radial version
looks only for centrally concentrated changes. A high match after scanning
several orientations is a classifier input, never a detection probability.

### Can the main lens fool the new classifier?

In D-190, `scripts/s3_profile.py` changes how quickly the main galaxy's mass
density falls with distance from its centre. It also changes the size and shape
of the background source, and the number and brightness of its knots, keeping
its total unlensed light fixed. All the decision rules are locked before this
test. If a small change of slope looks like a different substructure class,
a high score on the original simulations cannot be trusted for other galaxies.

### A blind search for one extended halo

The original classes describe populations of compact objects and a toy line.
D-191 asks about one extended clump instead. `lenser.halo_scan` computes how the
predicted light would shift around each possible location. It removes changes
that could be explained by small adjustments of the fitted lens. A second version
also allows extra structure in the source. These adjustments can remove a real
signal as well as false alarms.

`scripts/s3_halo_scan.py` calibrates the largest score anywhere in a negative
image. A large score in a positive image can be in the wrong place. We report
how often the winning position lands near the injected halo as well as the
overall flag rate. The injections deliberately favour bright arcs. Their recovery
is not a survey-wide sensitivity.

### Learning what should stay the same

In D-192 the training pairs have the same background galaxy and added
structures. Only the main lens profile changes. `scripts/s3_invariance.py`
first trains with both versions. Then it trains another classifier on the same
images with a cost for changing the class scores between partners. At evaluation
each image is processed alone. A method can reduce false alarms by missing
real injections, so we inspect each class and each mass slope separately.

### Replaying the evidence

Run `.venv/bin/python scripts/s3_evidence.py`. The generated tables separate
checking the image model, predicting toy labels, finding a single injected
halo and protecting against changes of the primary lens. The replay checks
the classification scores directly. It prints the other summaries from the
saved measurements. It does not regenerate the images.

### Accounting for uncertain lens profiles

D-194 gives the lens one extra way to explain a mismatch. It estimates how
the image changes if the main galaxy's density falls faster with distance.
A separate control divides the scan score by the typical size of the unexplained
residual. This changes which images are flagged but never moves the winning
location in a given image. `scripts/s3_scan_control.py` tests both ideas together
and separately, counting every injected image in the localisation denominator.

### Reading the figure

`scripts/s3_profile_figure.py` places the accuracy change beside the false
alarms among images with no added substructure. The bars show uncertainty.
A positive average gain can coexist with many false alarms in a particular
kind of lens. The plot uses the original frozen decision without retraining.

### Does the choice of hiding place give away the answer?

D-196 keeps the earlier search fixed. `scripts/s3_placement.py` puts a halo
near the brightest arc or at a random position in a ring. To give all equal
areas the same chance we draw the squared distance uniformly. The comparison
rule points to the brightest observed pixel whenever the search flags the image.
It uses no knowledge of the injected location. Check where the search does
better than that guess and how often it raises a false alarm.

### Checking the counts

`scripts/s3_scan_evidence.py` rebuilds the threshold from known negatives, then
checks how often the winning position is near the true injection on new images.
A flag anywhere in an image is easier than finding the right location. A smooth
background galaxy also makes the search much easier than a galaxy full of knots.

### What to look for in the location figure

`scripts/s3_scan_figure.py` plots every source condition with a common
denominator. It shows how often the search found the right location and how
often the same flags would succeed by pointing at the brightest pixel.
The final panel uses lenses without an added halo. Always read the false
flags next to the recovery rate.

### Was the search looking in the wrong place?

In D-199 the code checks the winning location even when the image received
no flag. This gives the best possible recovery if only the flag rule changes.
The code uses the amount of leftover mismatch after fitting to choose a
cutoff. It never gets the source type or halo location at prediction time.
A halo can itself raise that mismatch and change which cutoff applies.
Compare the methods on the same images and check false alarms separately.

The public replay in `scripts/s3_residual_report.py` shows the calibration
flags alongside errors on different lenses. The same number of false alarms
during calibration does not guarantee equal numbers on new images.

### Calibrating with a harder set of examples

In D-201, yesterday's mistakes become calibration examples. For each amount
of leftover mismatch, `scripts/s3_matched_cuts.py` asks which simulated
condition requires the strictest cutoff. Then it uses that cutoff for all
images in that range. A common cutoff gets the same total allowance on
those same examples. New lenses measure what actually changes.

In `scripts/s3_matched_report.py`, a quiet twin means the same simulated
galaxy without the added halo did not raise an alarm. This is useful in
a controlled test. A telescope cannot take that second picture.

The panels in `scripts/s3_matched_figure.py` show correct locations for each
mass and false alarms when there is no added halo. Read the printed counts
and axis ticks. The panels zoom in where the rates are small.

### Can bright knots help reveal a small halo?

Light from the same patch of a background galaxy can appear in several
parts of an arc. The original scan allowed knots to explain away residual
light. It ignored how an extra mass would shift their light. D-204 fits the
knots and main lens together. It predicts how the observed image would
change if an extra mass bent the light of the host and the knots.

`src/lenser/joint_light.py` uses the change in brightness across a small
distance to predict that response. Tests compare its formula to the change
after actually adding tiny deflections of opposite signs. Detector-fixed
knots are a check on adding extra fitting freedom. In `scripts/s3_joint.py`
the strongest response wins. A right location without a flag still counts
as a miss in the recovery test. An injected halo can be anywhere in the
ring, even where there is almost no light.

### Testing the same search on Hubble galaxy shapes

D-205 uses galaxy pictures that Hubble took for COSMOS. One view keeps the
prepared galaxy and the other replaces it with a smoother version of the
same size and shape. `scripts/s3_joint_cosmos.py` lenses both pictures and
adds the same simulated halo. Only the background galaxy comes from the
telescope. The lens, halo, exposure and noise are simulated. A success on
the earlier artificial knots might disappear here.

### What if the simulated galaxies match our assumptions too well?

D-206 varies the size and shape of the galaxy, the number of bright knots
and their share of the light. `scripts/s3_joint_stress.py` also checks the
same pixels with a finer calculation inside each pixel. The fine calculation
has no calibrated cutoff. It can tell us where the strongest response is
but cannot make an accepted detection.

### How much does the cutoff depend on a particular galaxy?

`scripts/s3_joint_report.py` repeats the calibration without one whole lens
at a time. All views of the omitted lens leave together. Moving even one
extreme score can move the decision for many images when the allowance for
false alarms is small. The resulting range is a check on those examples.

The figure in `scripts/s3_joint_figure.py` places successful detections
beside the false alarms on images without an added halo. The bottom rows
use the same Hubble galaxies before and after simplifying their structure.
The rows show related observations. Do not add their sample sizes together.

### Is the change in light hidden by a bad model?

`scripts/s3_joint_signal.py` regenerates paired images with the noise turned
off. It measures the change along the direction the search expected at
the known location. It also measures the fitting mistake along that same
direction before adding the halo. If that mistake is larger, a flag might
reflect a poor picture of the galaxy. Only a simulation lets us do this check.

### A grid of corrections for the background galaxy

D-210 adds a flexible sheet of small brightness adjustments. The same
patch of galaxy can affect several arcs. A control instead puts adjustments
directly on the image. `src/lenser/source_grid.py` penalises large changes.
It lets the adjustments explain both image errors and parts of what a halo
would do. A better-looking image alone can therefore be misleading.
`scripts/s3_grid.py` tests locations and false alarms on separate galaxies.

The grid replay distinguishes a location from a detection. It also shows
how much sensitivity to the original pattern remains in the calculation
after the grid can explain parts of that pattern. That ratio is a property
of the fit and template. It cannot tell us whether a halo is present.

### Does the extra light help predict the bending?

In D-212 the grid also changes what the search expects a halo to do.
`scripts/s3_grid_update.py` uses the brightness change across each grid
cell to make that prediction. The earlier search only used the extra
light to explain errors. Both searches estimate the same galaxy model.

### When the best guess is too weak to count

The search always chooses a position, even on an image with no added
halo. A nearby guess only counts as a detection when the score also
passes a cutoff set on earlier images. A third check asks if the same
galaxy without an added halo also set off the alarm. Read these together
in the [grid comparison](../research/P6_grid.md). The figure from
`scripts/s3_grid_figure.py` separates the two galaxy samples. Compare
methods within each sample. Fitting extra detail in the galaxy helps
point towards some larger halos. It can also explain away part of the
signal we want to find.

### Let the lens change when checking a small halo

A galaxy can contain bright knots that resemble an extra bend in the light.
The new fit gives the galaxy a grid of brightness values. They cannot go
below zero. A penalty discourages strong jumps between neighbours.
`positive_refit.py` traces rays again after every lens change. It first
looks for promising sky positions. It then checks whether adding an extra
bend helps even after giving the original model another chance to fit.

`s3_positive.py` measures how often the search sounds an alarm and points
near the hidden halo. It runs on the image alone. The version without an
added halo is scored separately. We also check a smooth copy of each galaxy
to see how the details of the light affect the answer. The Kaggle CPU
wrapper verifies the galaxy files and runs the same script.

### Why check the strength limit?

A model that keeps asking for the largest bend it is allowed to use may
be trying to explain something else in the picture. The earlier search
did this even without a halo. The [audit](../generated/P6_positive_audit.md)
shows the images involved. Scaling the peak by the variation across the
image also produced [false matches](../generated/P6_positive_relative.md).

The follow-up in `scripts/s3_strength.py` gives both searches longer to
settle. One keeps the original halo shape. The other recalculates how
a smaller halo bends light and narrows how strongly it can bend it.
Both use the same images. This helps diagnose the method without
spending another sample of galaxies. The [position check](../generated/P6_positive_positions.md)
shows whether the correct area reaches the final fit at all.

### Giving both searches the same start

When fitting a galaxy without an added halo, the assumed halo shape
should have no effect. Even a parameter pinned to zero can still give
the optimiser information about a possible bend. We now remove that
bend from the calculation entirely and share one starting fit between
the searches. We save a fingerprint of each fitted vector so a reader
can check that both began from the same galaxy and lens.

### Reading the paired comparison

The public replay in `scripts/s3_strength_report.py` checks each saved
search. A search may finish and still miss the simulated halo. Read the
completion counts separately from the correct detections. A large
projected step means the optimiser still has a direction it can move in
despite the constraints. A small step alone cannot establish the best fit.

### Looking for the part of the image that changed

In a simulation we can take the halo out and compare where the search
points. The position contrast script subtracts two maps of scores for
the same scene. It checks what happens when the other map comes from a
different galaxy, too. The same simulated noise draws can cancel in the
matched pair. A telescope cannot take a second picture with the halo
removed. This test helps diagnose what the search sees.

### Reading the score plot

In the strength figure, moving up means a stronger score with the halo.
Moving right means a stronger score even without it. A promising point
sits above the horizontal cutoff and left of the vertical cutoff, and
its diamond shows that the fitted location is close. The quiet count
also checks that both searches finished.

### Is shared noise making the halo easier to find?

In `s3_contrast_noise.py` we simulate the same galaxy under different
noise draws. We try subtraction with matching noise and then different
noise. We also subtract images where neither contains an added halo.
The last comparison tells us how often noise alone can point near the
chosen sky position. Repeating the noise gives extra views of the same
galaxy. It does not increase the number of independent galaxies.

The [noise table](../generated/P6_contrast_noise.md) shows why both
comparisons matter. With different noise, subtraction did better than
comparing two halo-free images. It gave no average position gain over
searching the injected image alone. A difference between images can
contain information without making a single-image search more useful.

### D-476 · Who still gets a prediction?

Suppose we want lenses with cold dark matter. A system can be accurate
on the images it accepts and still reject nearly every example we wanted.
The [coverage figure](../generated/P6_D476_coverage.svg) measures how
often that happened in an earlier simulation. Compare error among answers
with the share of the target class that never got one.

Finding a halo adds another requirement. The alarm has to land near the
halo. The [next design](../research/P6_D476_localization.md) asks whether
learning from the same galaxy helps more than learning from a different
galaxy behind the same lens. A missed image stays in the denominator.
The [reader](../../scripts/s3_d476.py) checks archived counts and the
chance of making incorrect decisions across comparisons. It cannot
locate a halo. The cost of carrying out the comparison is still unknown.
