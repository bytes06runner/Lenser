# D-372 · Independent checks of signed transfer

[Protocol](../research/P6_arc_bias_transfer.md) · [Results](../generated/P6_arc_bias_transfer.md)

Static review confirmed use of the joint mean-input projections,
a fixed filter across fits and the correct noise floor. In response
to review, the producer now checks the full ordered D-366 archive
against its committed copy at the D-367 producer. It keeps a defined
squared gain when cosine is undefined and blocks a pass in that case.

A separate archive calculation without producer or report imports
checked the parent hashes, ordered identities, duplicate anchors,
native bias and crossed-cell replay. It independently matched the
signed vectors, energies, direction and gain decisions for all disks,
galaxy means and omissions. It confirmed the individual worsening
despite positive alignment. Tests include bank reversal, altered
anchor copies, zero vectors, positive alignment with overshoot,
missing banks and an omission that changes the decision.

The audit used the saved development projections. It did not refit
galaxies or evaluate injected images. Historical site selection limits
generalization. A deterministic truth-assisted subtraction passes
the specified aggregate check. No practical correction is validated.
