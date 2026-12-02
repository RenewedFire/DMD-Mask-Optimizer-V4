# Task 19 Family-Closure Plan

## Goal

Absorb a candidate collision witness into the logical family when it exactly
matches after that family's non-empty proven raw-dynamic mask.

## Rules

- Merge the witness's complete family and remap all of its assignments.
- Recompute dynamic regions and repeat to a deterministic fixed point.
- Empty-mask identical contextual frames remain explicit no-option conflicts.
- Use rare retained-value anchors only as a shortlist; prove merges with a full
  retained-pixel comparison.
- Publish a no-option count only after linked family, option, and summary
  manifests exist.

## Status

Implementation and focused regressions exist in the `family-closure` worktree.
The root Task 19 artifact now has its corpus, coverage, family manifest, and
validated option pool.  The completed static pool contains 3,701 families,
4,421 options, and zero no-option families.
