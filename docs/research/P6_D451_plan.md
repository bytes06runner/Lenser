# D-451 · Can independent imaging bound light outside a spectral map?

Start with the [D-450 result](P6_field_spectroscopy.md). A small
spectral map can miss a faint feature far from the measured centre.
That feature can matter more than brighter light near the centre.

## One question before further work

For AEGIS and UDS separately, do published calibrations of wider,
independent imaging constrain the **first moment of the omitted light**
in the Hubble detection image for extended neighbours? Use literature
and product documentation only. Do not repeat band counts or search for
more bright line detections. Prioritize measured extended-source recovery
under real sky subtraction, crowding and masks. A point-source depth or
blank-sky scatter alone leaves diffuse emission and subtraction bias open.

For any proposed example, identify the released products, common
footprint, object assignments, target weights and reference frame.
Trace backgrounds, wings of the point spread function, shared exposures,
masks and alignment references. Check the evidence for converting the
wider measurements to the target bands. Avoid using Hubble component
assignments to validate those same assignments.

## Decision rule

- Before reading outcomes require a justified error allowance from the
  [identity protocol](P6_D437_plan.md) and its risk budget. Hold all
  supported assignments and the independent constraints fixed.
- Seek simultaneous bounds for the captured flux floor, omitted flux
  ceiling and reach in D-450. Alternatively, for omitted nonnegative
  light $g$ and captured centre $a$, bound the norm of
  $\int (x-a)g(x)\,dx$ directly for every allowed $a$. Dividing by
  the positive captured flux floor gives a conservative displacement
  bound. Account separately for signed background error, contamination
  and reassignment. Include the rest of the position error budget.
- If either field lacks calibration, record the exact missing measurement
  and stop this route. Do not keep screening instruments without new
  evidence. If sufficient, propose a bounded validation protocol using
  the [reserved groups and simultaneous risk checks](P6_D449_plan.md).
  This note authorizes no data retrieval, fitting, selection, assignment,
  detector changes or access to the sealed holdout.
