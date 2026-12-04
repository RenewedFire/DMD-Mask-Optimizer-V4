# Task 22 — Demand-Driven Mask Optimization Design

> Superseded after the 2026-12-04 implementation review by
> `2026-12-04-task-22-mask-optimization-design.md`. Retained as historical
> context; use revision 2 for implementation and completion semantics.

## Intent

Starting from Task 21's immutable-corpus candidate pool, select and validate a
set of at most 64 active custom masks without changing Task 17 families,
assignments, or frame colorability. This is the dedicated optimization task;
it is intentionally separate from Task 21's safe candidate-generation work.

## Inputs

- Locked `twst_405.txt`, SHA-256
  `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`.
- Task 21 pool `artifacts/task21-demand-search-64/options.json` and its
  unchanged family manifest/corpus.
- Task 21 result: 3,701 families, zero no-option families, a partial
  collision-safe shared-mask frontier, and no selected <=64 solution yet.

## Required behavior

1. Use solver pressure—not masked-pixel count alone—to prioritize new shared
   mask proposals. Priority must favor masks that can cover families which
   presently require custom masks and reduce the projected distinct-mask count.
2. Reuse Task 21's positive and negative collision validation. A proposed
   broader mask is only an option after full observed-corpus validation.
3. Cache/reuse validation inputs so proposal selection does not repeatedly
   regenerate baseline candidates or scan irrelevant candidate combinations.
4. Iteratively: solve the current pool, identify the constraining families or
   mask cohorts, add a bounded auditable tranche of targeted proposals, and
   solve again.
5. Stop only on a validated <=64 selection, an explicitly configured resource
   limit reported as incomplete, or an exhausted declared frontier reported as
   infeasible for the observed corpus.

## Non-goals and constraints

- No family merge, sequence collapse, frame removal, or live-source intake.
- No reconstructed dump, per-frame replacement JSON, timestamp changes, or
  editor export.
- Do not equate high cohort membership with optimization value: a cohort may
  support families that already have unmasked alternatives.
- Reports must distinguish offered candidates, solver-selected masks, and
  frontier status in plain language.

## Success condition

Task 22 succeeds only when it publishes a collision-validated selected set of
at most 64 custom masks for the observed immutable corpus, with one valid
option selected for every retained Task 17 family. If a declared complete
frontier is exhausted without such a set, Task 22 may complete as an
observed-corpus infeasibility result, never as an incomplete-frontier claim.
