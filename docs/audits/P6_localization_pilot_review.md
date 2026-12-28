# D-458 · Audit of the proposed direct localization pilot

**Accept the analytic design only.** Parent `4846980`. [Method](../research/P6_localization_pilot.md) ·
[Implementation](../../src/lenser/localization_pilot.py) ·
[Fixtures](../../tests/test_localization_pilot.py)

- The mathematics reviewer checked the switch interval, coincident
  switches, normalization, family accounting and bounded-mean inversion.
  The decision controls the joint event of proceeding and subsequently
  missing a cutoff. Conditioning on having proceeded is a different claim.
- The design reviewer confirmed the physical group as unit of analysis,
  separate pilot and evaluation, and the evidence stop. A failed rival
  can make a difference look favourable. Retain explicit failure limits
  and the worst-case analysis in D-453.
- The numerical reviewers flagged cancellation in the initial inversion.
  The revised entropy calculation bounds the log terms from below using
  neighbouring decimal values and rational arithmetic. It moves the
  upper endpoint only after checking the inequality. The lower confidence
  endpoint rounds outward too. This covers the entropy computation on
  supplied inputs. It does not certify measurement rounding, the simpler
  additive comparator or the floating-point evaluation exponent.

Independent static rechecks passed. Local tests enumerate fractional
sampling laws, score ties, threshold choices and simultaneous switches.
They verify that clipping can reverse the ordering of bounds. The final
high-precision fixtures also check the adjacent smaller floating-point
value to exclude a needlessly wide answer on resolvable examples.

The caller still has to verify independent, complete, aligned group
membership, target population, immutable thresholds, model and data
ancestry, failures and the full error budget. No operational selector,
pilot estimates, new eligibility or superiority claims result.
