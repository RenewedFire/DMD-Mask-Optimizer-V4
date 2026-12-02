# Task 20 Task 19 Solver-to-Pipeline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce and validate a Task 19-bound solve result, then publish an honest static pipeline result from that exact artifact chain.

**Architecture:** Keep `artifacts/task19-family-closure-v1/` immutable as the family/pool handoff.  Write the new solution and pipeline result under fresh Task 20 directories.  Add a small CLI adapter around the existing `StaticPipelineRequest` API so the same strict identity checks used by controller and qualification paths are used for the Task 20 static run.

**Tech Stack:** Python 3.11+, existing SQLite corpus, JSON manifests, OR-Tools CP-SAT solver, pytest.

**Spec:** `docs/superpowers/specs/2026-12-01-task-20-task19-solver-pipeline-design.md`; `DMD_Mask_Optimizer_Design_and_Implementation_Plan.md` §§9–10, 14–17; `AGENTS.md`.

## Global Constraints

- The only source input is `twst_405.txt`, SHA-256 `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`.
- Use direct corpus analysis and ordinary tests only; do not launch VPinMAME, ColorizingDMD, a bridge, recorder, watcher, or any live source.
- Do not reconstruct, serialize, timestamp-regenerate, or replace the locked TXT dump.
- Treat `artifacts/task19-family-closure-v1/{corpus,families.json,options.json}` as immutable inputs.  Write solve and pipeline outputs only beneath fresh `artifacts/task20-*` directories.
- Reject all cross-run revision, profile, family, pool, scope, model, and solution identity mismatches before publication.
- A missing matching Task 11 native project yields a diagnostic static publication, never an editable-project claim.
- Save the implementation plan and resulting evidence under `docs/superpowers/` in the root project folder.

## Review Focus

1. A solution with a matching pool digest but mismatched family/scope/model identity must be rejected before publication; Task 1 adds this manifest-validation test.
2. A Task 19 family with no selected option or two selected options must fail validation rather than being silently omitted; Task 1 adds a tampered-assignment test.
3. The 64-custom-mask cap and solver lower-bound status must survive the Task 19 run and evidence summary; Task 2 reads the persisted result and asserts both fields.
4. A valid static solution with no matching native evidence must produce `diagnostic-only`, not a project action; Task 3 uses no native evidence and asserts that result.
5. The CLI must not accept a dump whose SHA-256 differs from corpus provenance; Task 2 adds a wrong-dump CLI/request test.

---

### Task 1: Strengthen Task 19 solve-result validation

**Files:**
- Modify: `tests/integration/test_solve_handoff.py`
- Modify: `tests/unit/test_solver.py` only if a generated fixture needs a new shared helper
- Modify: `src/dmd_optimizer/solve/manifest.py` only if the new tests expose a missing validation branch

**Interfaces:**
- Consumes: `read_solve_result(path: Path, *, pool_path: Path, profile) -> SolveResult`
- Produces: a persisted `SolveResult` that `validate_result()` has proven binds one selected option to every family in the exact option pool.

- [ ] **Step 1: Write failing manifest-tampering tests**

Add `test_solve_result_rejects_family_scope_or_model_identity_mismatch` and
`test_solve_result_rejects_missing_or_duplicate_family_assignment`.  Write a
generated family/pool fixture, solve it, persist it, then independently tamper
one identity field or assignment tuple.  Assert `read_solve_result()` raises
`SolveError` with the affected identity/assignment reason.

- [ ] **Step 2: Run the focused test file to verify failure**

Run: `uv run --group test pytest tests/integration/test_solve_handoff.py -q`

Expected: FAIL because a forged persisted solve result is currently accepted,
or PASS only if the existing validator already enforces every new assertion.
If it passes, record that the behavior was already present and do not add
production code.

- [ ] **Step 3: Implement the smallest missing validation in `src/dmd_optimizer/solve/manifest.py` or `solve/model.py`**

Keep `read_solve_result()` as the sole persisted-result validation boundary.
Require the result identities to equal the loaded pool/family identities and
require its assignment family IDs to be a one-to-one cover of the pool’s
families before returning it.

- [ ] **Step 4: Run focused solver tests**

Run: `uv run --group test pytest tests/unit/test_solver.py tests/integration/test_solve_handoff.py -q`

Expected: PASS with all persisted identity and assignment cases green.

- [ ] **Step 5: Commit the validation change**

```powershell
git add src/dmd_optimizer/solve tests/unit/test_solver.py tests/integration/test_solve_handoff.py
git commit -m "fix: validate complete solver handoff assignments"
```

### Task 2: Add a strict static-pipeline CLI adapter

**Files:**
- Create: `scripts/run_static_pipeline.py`
- Modify: `tests/integration/test_static_pipeline.py`

**Interfaces:**
- Consumes: `StaticPipelineRequest(canonical_dump, corpus_path, family_manifest, option_manifest, solution_manifest, output_dir, profile, native_evidence=None, corpus_revision=None)`.
- Produces: CLI exit `0` and JSON summary only after `run_static_pipeline()` returns; on `PipelineIdentityError`, exits nonzero without publication.

- [ ] **Step 1: Write failing request/CLI tests**

Add `test_static_pipeline_cli_builds_matching_request` using the existing
`_write_chain()` fixture and a direct call to a new
`build_request(args) -> StaticPipelineRequest` function in the script.  Assert
the request paths point to corpus/families/options/solution supplied by the
arguments.  Add `test_static_pipeline_cli_rejects_dump_outside_corpus_provenance`
with a replaced dump path and assert `PipelineIdentityError` before an output
folder is created.

- [ ] **Step 2: Run the focused pipeline test to verify failure**

Run: `uv run --group test pytest tests/integration/test_static_pipeline.py -q`

Expected: FAIL because `scripts.run_static_pipeline` and `build_request` do
not exist.

- [ ] **Step 3: Implement `build_request(args) -> StaticPipelineRequest` and `main() -> int` in `scripts/run_static_pipeline.py`**

Accept required `--dump`, `--corpus`, `--families`, `--options`, `--solution`,
and `--output` paths plus optional `--native-evidence` and
`--budget-seconds` (default `1800`).  Derive the locked profile from the
solution profile digest using the same `lock_profile` helper as
`solve_mask_assignment.py`.  Call `run_static_pipeline()` with a never-stopped
token and `time.monotonic() + budget_seconds`; print a compact JSON summary of
status, manifest path, report path, and diagnostics.  Do not catch identity
errors as success.

- [ ] **Step 4: Run pipeline integration tests**

Run: `uv run --group test pytest tests/integration/test_static_pipeline.py -q`

Expected: PASS; matching fixtures publish a diagnostic bundle and wrong dump
fixtures publish nothing.

- [ ] **Step 5: Commit the CLI adapter**

```powershell
git add scripts/run_static_pipeline.py tests/integration/test_static_pipeline.py
git commit -m "feat: add strict static pipeline runner"
```

### Task 3: Solve and publish the Task 19 static chain

**Files:**
- Create: `artifacts/task20-task19-solve/solution.json` (ignored generated artifact)
- Create: `artifacts/task20-task19-solve/summary.json` (ignored generated artifact)
- Create: `artifacts/task20-task19-pipeline/` (ignored generated artifact)
- Create: `artifacts/task20-task19-pipeline/task20-results.html` (ignored human-readable artifact)
- Create: `docs/superpowers/evidence/task-20-task19-solver-pipeline.md`

**Interfaces:**
- Consumes: Task 19 corpus, families, and options; `scripts/solve_mask_assignment.py`; `scripts/run_static_pipeline.py`.
- Produces: a Task 20 solve result whose `pool_digest` equals Task 19’s pool digest and a `PipelineResult` whose manifest names the same corpus/family/pool/solution identities.

- [ ] **Step 1: Run the Task 19-bound solver into a fresh Task 20 directory**

Run:

```powershell
uv run --group test python scripts/solve_mask_assignment.py --pool artifacts/task19-family-closure-v1/options.json --output artifacts/task20-task19-solve --time-limit-seconds 1800
```

Expected: `solution.json` and `summary.json` exist; the summary reports an
assignment count of 3,701, a selected-mask count no greater than 64, and an
honest solver status/bound.

- [ ] **Step 2: Validate the persisted Task 20 solution against Task 19 inputs**

Run a short Python validation using `read_family_set`, `read_option_pool`, and
`read_solve_result(solution_path, pool_path=task19_options, profile=locked_profile)`.

Expected: the family/pool/revision/profile digests match and exactly 3,701
assignments are present.

- [ ] **Step 3: Run the strict static-pipeline CLI without native evidence**

Run:

```powershell
uv run --group test python scripts/run_static_pipeline.py --dump twst_405.txt --corpus artifacts/task19-family-closure-v1/corpus --families artifacts/task19-family-closure-v1/families.json --options artifacts/task19-family-closure-v1/options.json --solution artifacts/task20-task19-solve/solution.json --output artifacts/task20-task19-pipeline --budget-seconds 1800
```

Expected: a fresh pipeline manifest and diagnostic bundle are published.  The
result is `diagnostic-only` unless matching native evidence is supplied; no
editor is launched.

- [ ] **Step 4: Publish a human-readable Task 20 results report**

Write `task20-results.html` beside the pipeline output.  It must not embed one
image per family.  Instead, render a compact summary with the locked dump
identity, corpus scope, family/option/assignment counts, selected custom-mask
count and cap, solver status/lower bound, publication status, native-project
gate, and plain-language coverage limitation.  Include clickable relative
links to `report.html`, `pipeline-manifest.json`, `solution.json`, and the
Task 20 evidence file for technical drill-down.  A reader must be able to
understand whether a usable static result was produced without opening JSON.

- [ ] **Step 5: Write Task 20 evidence**

Record locked dump SHA-256, Task 19 family/pool digests, Task 20 solution
digest/status/bounds/mask count/assignment count, pipeline manifest path,
publication status, verified scope, and any blocked native-project gate.
State explicitly that the result is observed-corpus scope only.

- [ ] **Step 6: Run the complete automated verification set**

Run:

```powershell
uv run --group test pytest tests/unit/test_solver.py tests/integration/test_solve_handoff.py tests/integration/test_static_pipeline.py tests/integration/test_controller.py tests/acceptance/test_release.py -q
git diff --check
```

Expected: all tests pass and `git diff --check` produces no output.  If any
pre-existing failure occurs, record it in Task 20 evidence before handoff.

- [ ] **Step 7: Commit code and evidence**

```powershell
git add scripts/run_static_pipeline.py src/dmd_optimizer/solve tests docs/superpowers
git commit -m "feat: solve and publish task19 static pipeline chain"
```

## Self-review

- Spec coverage: Task 1 covers solver identity/assignment integrity; Task 2
  covers strict handoff construction and wrong-dump failure; Task 3 produces,
  validates, publishes, and documents the required Task 19-bound static run.
- Type consistency: Task 2 produces `StaticPipelineRequest`, which Task 3
  passes directly to `run_static_pipeline()`; Task 1 preserves the existing
  `read_solve_result()` handoff contract consumed by that pipeline.
- Review Focus coverage: each listed risk has a named test in Task 1, Task 2,
  or an observed artifact assertion in Task 3.
- No gaps: native-editor requalification and full-ROM coverage are explicitly
  out of scope and remain separately gated by Task 11/Task 15 evidence.
