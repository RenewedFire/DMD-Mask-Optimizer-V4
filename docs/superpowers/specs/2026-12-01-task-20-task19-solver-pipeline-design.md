# Task 20 — Task 19 Solver-to-Pipeline Design

## Intent

Turn the verified Task 19 static candidate pool into a complete, traceable
static-result chain: solve its family assignments, validate the selected
options, then run the existing Task 15 static pipeline with only artifacts
whose immutable identities match that exact pool.

The immediate objective is an honest observed-corpus result.  It is not a
full-ROM coverage claim and it does not change the locked source boundary.

## Starting evidence

- Locked source: `twst_405.txt`, SHA-256
  `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`.
- Task 19 artifact: `artifacts/task19-family-closure-v1/`.
- Verified Task 19 pool: 3,701 families, 4,421 options, zero no-option
  families, pool digest
  `a968f86e20663579b7e60efc5202b04574a8a464febf8da921a997ac188e311c`.
- The existing Task 10 solution and Task 11 evidence bind earlier family/pool
  identities.  They are historical evidence only and cannot be used as a
  solution or editable-project proof for Task 19.

## Goals

1. Produce a solver manifest that binds Task 19's pool, family, revision,
   profile, scope, model, and solver identities.
2. Prove every Task 19 family has exactly one selected option; enforce the
   64-custom-mask cap and preserve solver status/bounds accurately.
3. Validate the selected assignment against the Task 19 pool before any export
   or publication stage.
4. Drive Task 15 through its normal static pipeline path using only the new
   matching artifacts.
5. Save all plans and evidence under `docs/superpowers/` and all generated
   artifacts beneath a new ignored Task 20 output directory.

## Non-goals

- No VPinMAME, ColorizingDMD, recorder, watcher, bridge, or live source.
- No reconstruction, serialization, or replacement of `twst_405.txt`.
- No reuse of old Task 10/11 artifacts as if they matched Task 19.
- No full-ROM, native-editor, or release-pass claim without the separate
  evidence required by the existing Task 15 qualification gates.

## Approaches considered

### A. Solve Task 19 first, then use Task 15 (selected)

Run the existing solver over `task19-family-closure-v1/options.json`, publish
a new solution, validate its identity chain, and give that solution to the
existing pipeline/qualification entry points.  This preserves the architecture
already implemented for Tasks 10 and 15 while ensuring the new family closure
has a matching proof.

### B. Reuse the Task 10 solution

Rejected.  Its pool and family digests differ from Task 19, so accepting it
would violate the manifest identity boundary and could select invalid options.

### C. Start with desktop/export qualification

Rejected.  The desktop and publication stages require a valid solution
artifact.  Bypassing the solver would make downstream evidence diagnostic only.

## Design

1. Create `artifacts/task20-task19-solve/` with a fresh solution manifest and
   summary by invoking the existing solver against the Task 19 pool.  The
   original Task 19 artifact remains immutable.
2. Read back the family, pool, and solution manifests.  Reject mismatched
   revision, profile, family, scope, model, or pool identities before calling
   the pipeline.
3. Add regression tests for a matching Task 19 chain and each individual
   mismatch.  The tests use generated fixtures; they do not use the dump or
   start external applications.
4. Invoke `run_static_pipeline()` with the Task 19 corpus/family/pool and new
   Task 20 solution, writing a fresh pipeline result directory.  Missing native
   project evidence yields a diagnostic output, not an editable-project claim.
5. Record the solver status, selected-mask count, selected-option count,
   pipeline stage results, coverage scope, and any blocked qualification gates
   in `docs/superpowers/evidence/task-20-task19-solver-pipeline.md`.

## Acceptance criteria

- A solution manifest exists and validates against the Task 19 family/pool
  identities.
- All 3,701 families have exactly one selected option and there are no silent
  omissions.
- The mask cap is enforced and the report states the solver status and bound.
- The pipeline rejects every stale or cross-run artifact tested.
- Static publication distinguishes diagnostic output from verified editable
  project linkage.
- The evidence records the verified observed-corpus scope and makes no
  full-ROM claim.

## Builder decisions

- The solver output belongs in a separate Task 20 directory rather than the
  Task 19 pool directory, so the published candidate pool remains immutable.
- A missing matching Task 11 project is expected to produce a diagnostic
  pipeline publication.  Requalifying the staged native editor is outside this
  static solver/pipeline task.
