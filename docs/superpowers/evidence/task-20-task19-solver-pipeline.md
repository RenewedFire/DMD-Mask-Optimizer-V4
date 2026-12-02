# Task 20 — Task 19 Solver-to-Pipeline Evidence

## Locked static inputs

- Dump: `twst_405.txt`.
- SHA-256:
  `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`.
- Candidate pool: `artifacts/task19-family-closure-v1/options.json`.
- Task 19 pool digest:
  `a968f86e20663579b7e60efc5202b04574a8a464febf8da921a997ac188e311c`.

## Completed execution steps

- Persisted solver-handoff identity and assignment regressions passed: 13
  focused solver tests.
- The strict `scripts/run_static_pipeline.py` adapter was added and its 11
  static-pipeline integration tests passed.

## Solver result and blocker

The approved Task 20 solver command was run against the immutable Task 19
pool.  CP-SAT returned `infeasible-pool` under the locked profile cap of 64
custom masks.  The manifest writer correctly refused to publish an
`infeasible-pool` solution because that status needs an external certificate.

Direct pool inspection found:

- 3,701 families and 4,421 options;
- zero families without any candidate option;
- 839 families with no unmasked candidate option;
- 1,163 distinct custom-mask IDs offered among the forced-custom families;
- 64 allowed custom masks.

Therefore zero no-option families is necessary but not sufficient for a
feasible assignment: the current candidate generator does not produce enough
shared mask alternatives to satisfy the cap.

No Task 20 solution, pipeline publication, native-project claim, or full-ROM
claim was produced.  No live source or external application was launched.

## Required next decision

Keep the 64-mask cap and expand the candidate-pool search to generate and
validate shared masks (the recommended path), or explicitly approve changing
the profile cap.  The latter changes a product constraint and cannot be
assumed by this task.
