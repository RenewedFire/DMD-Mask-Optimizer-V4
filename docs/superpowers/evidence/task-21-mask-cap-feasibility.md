# Task 21 evidence — bounded dynamic-field feasibility

## Locked input

- Source: `twst_405.txt`
- SHA-256: `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`
- Analysis scope: observed immutable corpus only. This evidence does not claim full executable coverage.

## Rejected regeneration

The first field-family implementation allowed a pair of frames to join when their
differences fitted a single observed 512-pixel bounding rectangle. Although every
pairwise comparison was fully checked, the union-find grouping made that rule
transitive across different rectangles. The regenerated pool consequently
collapsed all 10,301 unique frames (14,443 occurrences) into **one family**.

Transitive membership is not inherently invalid. For example, score changes at
the top-left and top-right may both belong to one castle-scene family when a
sufficient static anchor (such as the common bottom third) remains identical.
The defect is that the rejected implementation did not prove such an anchor for
the complete resulting family; it only proved individual pairwise links.

Generated artifact identities, retained for diagnosis:

- Family digest: `7bd12c9cb1c84085f7346efb4fc52bf121db91bac4a9943853608dbef5468b4f`
- Pool digest: `07930eb4b17a429839602694e5a74fdb23b58a6c0dea62a75e922a4a0fe121fd`
- Revision digest: `89a9cfd92f708b78be5e8d14feae3105058105b7af7a1606c16884c977e2b7c6`

The fixed-64 pool solver then reported `optimal-pool`, selecting one custom mask.
That result is invalid as feasibility evidence because it relies on the collapsed
one-family pool. It must not be used to claim that the 64-mask constraint is
satisfied.

## Performance observation

The initial 512-frame probe cohorts ran for more than 25 CPU minutes without
publishing. Reducing the proposal cohort bound to 64 preserved the focused tests
and allowed regeneration, but it revealed the independent transitive-merge
correctness defect above.

## Required correction before rerun

Replace unrestricted pairwise union-find with family-level anchor validation:
every proposed member must preserve sufficient common static pixels with the
whole family, while the union of observed dynamic regions may contain multiple
score/status fields. The family-level static anchor and its dynamic complement
must be revalidated against all members. Do not use the rejected Task 21 pool or
cap report as a candidate-pool baseline.
