# Task 21 evidence — safe shared-mask optimization

## Locked input

- Source: `twst_405.txt`
- SHA-256: `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`
- Scope: observed immutable corpus only; this evidence does not claim full executable coverage.

## Preserved recognition boundary

Task 17 family inference was restored to its prior near-identical global-layout
behavior. The rejected bounded-field family merge was removed. Shared-mask work
now augments an existing verified Task 19 option pool and does not alter family
assignments or remove frames.

## Published artifacts

- Pool: `artifacts/task21-mask-sharing-pool/options.json`
- Family manifest: `artifacts/task21-mask-sharing-pool/families.json`
- Read-through corpus junction: `artifacts/task21-mask-sharing-pool/corpus`
  points to the existing immutable Task 19 corpus; no dump or frame payload was
  reconstructed.
- Readable cap report: `artifacts/task21-mask-sharing-cap-analysis/mask-cap-report.html`
- Machine-readable cap report: `artifacts/task21-mask-sharing-cap-analysis/cap-analysis.json`

## Result

The first demand-driven proposal was the union of all observed family dynamic
regions. It was rejected as `all-hidden-mask`: it left no compared pixels, so it
cannot be used for recognition. The pool retains all verified Task 19 options,
has no no-option families, and is marked `search_complete: false`.

The fixed-64 solver status is `frontier-incomplete`. This is intentionally not
an infeasibility claim: the current demand-driven frontier has not explored
enough safe mask proposals to prove whether 64 masks are feasible.

## Performance correction

The first Task 21 generator rebuilt all pairwise union proposals before applying
the configured limit, and also regenerated every minimum candidate. It did not
publish options after more than 30 CPU minutes. The current augmentation path
reuses the immutable Task 19 pool, validates broad masks once across the corpus,
and publishes a result without regenerating baseline candidates.

## Original remaining requirement (superseded by the approved Task 22 split)

At the time this evidence was first written, Task 21 was not to be declared
complete until the demand-driven search generated sufficient additional
collision-safe shared masks and either produced a validated <=64-mask solution
or exhausted a complete, declared frontier. That success condition now belongs
to Task 22; this section is retained only as historical context.

## Demand-driven batch 64 (2026-12-02)

The bounded demand-driven run completed against the existing immutable Task 19
pool. It tested 64 additional ranked shared-mask proposals from the existing
seed masks; it did not regenerate the dump, frames, families, or baseline
minimum options.

- Pool: `artifacts/task21-demand-search-64/options.json`
- Family manifest: `artifacts/task21-demand-search-64/families.json`
- Read-through corpus junction: `artifacts/task21-demand-search-64/corpus`
- Readable report: `artifacts/task21-demand-search-64-analysis/mask-cap-report.html`
- Machine-readable report: `artifacts/task21-demand-search-64-analysis/cap-analysis.json`
- Pool digest: `5e079d43ccd5cdfd816b42fdae814fcc738a997e5d52f96ea7f09015b84aabc1`
- Family digest: `23db3fdc80e64572e7f40257e65bcebdf2d36515b66c36a55e8fd682607b544f`

Results:

- 3,701 Task 17 families; 2,862 have an unmasked option (wording corrected
  during the 2026-12-04 Task 22 review against the saved cap report).
- 1,403 distinct custom masks are offered, grouped into 151 shared cohorts.
- 839 families have only custom-mask options.
- No family lost all options.
- Solver status: `frontier-incomplete`; no selected count or lower bound is
  claimed.

This is progress in safe sharing, not a 64-mask solve. The false
`candidate_search_complete` flag is intentional: the finite 64-proposal batch
is a partial search frontier, so its non-solution cannot be read as
infeasibility.

## Human spot-check report (2026-12-02)

- Report: `artifacts/task21-demand-search-64-analysis/mask-spot-check.html`
- Source pool: `artifacts/task21-demand-search-64/options.json`
- Pool digest: `5e079d43ccd5cdfd816b42fdae814fcc738a997e5d52f96ea7f09015b84aabc1`
- Contents: exactly 12 deterministic validated shared-mask cohorts, ranked by
  descending supported-family count and mask ID tie-breaker.

Each section displays the red ignored pixels, green compared pixels, every
family supported by that exact candidate, and up to three representative
unmodified reference frames with the explanatory mask overlay. This is a
review artifact only: it neither selects the final 64 masks nor changes Task
17 families, candidate options, or the immutable corpus.

Layout correction: the frame and mask SVG grids now appear before the family
IDs. The full family list is inside a collapsed `Supported families` section,
preventing high-sharing cohorts from pushing the visuals below the fold.

## Task 21 completion (approved scope change, 2026-12-02)

Task 21 is complete as the safe shared-mask candidate-pool foundation. It
preserved Task 17 family identity and frame colorability, regenerated from the
locked immutable corpus, produced collision-validated expanded candidates,
published readable spot-check evidence, and left **zero no-option families**.

The selected <=64-mask outcome is explicitly deferred to Task 22,
`Demand-Driven Mask Optimization`. The existing `frontier-incomplete` result
is Task 22 input, not a Task 21 failure or infeasibility conclusion.
