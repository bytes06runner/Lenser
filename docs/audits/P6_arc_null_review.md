# Review of smooth-scene and joint decision experiments

## Scope

This is a development review. No sealed images were accessed. The
reported pairs use real galaxy light as input to simulated lenses.
The detector receives a single image. Simulation parameters are used
to generate injections, establish labels and check rendering.

## Fixed and learned corrections

- [D-259](../generated/P6_arc_null.md) passed independent mathematical
  review. The projected noise norm and template energy differ by the
  regularization cost. An augmented least-squares calculation checks
  the score and an explicit basis calculation checks residual scaling.
  All earlier reference fits and maps matched. Shared noise reuses the
  normal draws and changes the shot-noise scaling. Guarding can reduce
  both nuisance peaks and true responses. It has no nominal Gaussian
  interpretation.
- [D-260](../generated/P6_arc_background.md) passed independent
  coefficient, split and outcome verification. A separate ridge
  implementation checks grouped training and prediction. The risk
  estimate on the cutoff split measures average prediction loss.
  Locations compete through a maximum, so that loss is a poor proxy
  for discovery. The bootstrap excludes model fitting uncertainty.
- [D-261](../generated/P6_arc_mass.md) passed independent replay of
  pairing, angular scaling and outcomes. At fixed redshift and
  concentration both characteristic and truncation radii vary with
  the cube root of the parent mass. The deflection at the scale radius
  varies with its square. Inverting the angular conversion checks each
  new parent mass. The control keeps the original search template.
  A null result here cannot define a sensitivity limit.
