# Task 15 End-to-End Static Pipeline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:executing-plans` to implement this plan task by task. Steps use checkbox (`- [ ]`) syntax. Save evidence locally and synchronize the approved commit to the project folder.

**Goal:** Turn the existing Twister corpus, family, mask, solver, verifier, export, controller, desktop, and package components into one traceable static-input run that reports only results it actually produced.

**Architecture:** `run_static_pipeline()` owns the immutable input identity and runs corpus validation, family/option/solve manifests, export verification, and publication as explicit controller stages. It returns a structured `PipelineResult` that the desktop and qualification code consume. Publication uses the already verified Task 11 editable project only as a matched immutable input artifact; it never reimports or reconstructs `twst_405.txt`.

**Tech Stack:** Python 3.11+, SQLite corpus store, existing family/mask/solver/export modules, PySide6, PyInstaller, pytest.

**Spec:** `DMD_Mask_Optimizer_Design_and_Implementation_Plan.md` §§4, 7–10, 13–17, 21–22; `docs/superpowers/plans/2026-11-18-dmd-mask-optimizer.md` Tasks 7–14; `AGENTS.md`.

## Global Constraints

- `twst_405.txt` and its immutable corpus are the only Twister input. No VPinMAME, ColorizingDMD, recorder, watcher, live source, generated JSON, or replacement dump may be used.
- Every output must carry the ROM/profile/corpus/family/option/solve identity. A mismatch blocks reuse.
- The Task 11 native TXT-import result is evidence only. It may be linked when its locked dump digest and output hashes match; Task 15 must not launch or drive the editor.
- Preserve author artifacts and prior run directories. Resume always produces a new run directory after identity validation.
- A release report must distinguish `pass`, `fail`, and `blocked`. It may claim only verified static corpus coverage, never full-ROM coverage.
- Default budget remains 1,800 seconds; tests use short bounded budgets and generated fixtures.

## Review Focus

1. A stale manifest from another corpus or algorithm version must block before solve/export (Task 1).
2. A run with a valid solver artifact but no native project evidence must publish diagnostic output, not an editable-project action (Task 2).
3. Deadline, cancellation, and stage failure retain the last independently verified result and disclose the exact stop reason (Task 3).
4. The desktop must display real stage counts and paths from `PipelineResult`, never fabricated status text (Task 4).
5. Qualification must execute the same pipeline path as the desktop package, then report scale and coverage limits honestly (Task 5).

---

### Task 1: Immutable pipeline identity and manifest handoff

**Files:** Create `src/dmd_optimizer/pipeline.py`, `tests/integration/test_static_pipeline.py`; modify manifest readers only to expose their existing identity fields.

**Interfaces:** `run_static_pipeline(request: StaticPipelineRequest, *, deadline: float, stop: StopToken, progress: Callable[[PipelineProgress], None] | None = None) -> PipelineResult`; `StaticPipelineRequest` names canonical dump, corpus, family, option, solution, and output paths.

- [ ] Write failing tests for a matching artifact chain, each single identity mismatch, missing manifest, and a generated fixture with zero solver choices.
- [ ] Run `uv run --group test pytest tests/integration/test_static_pipeline.py -q`; expect missing pipeline behavior.
- [ ] Implement identity loading and strict cross-manifest validation before any stage runs. Persist a canonical run manifest with all source hashes and selected revisions.
- [ ] Rerun focused tests; require mismatch diagnostics to name the rejected artifact and expected identity.

### Task 2: Verified static publication

**Files:** Modify `src/dmd_optimizer/pipeline.py`, `src/dmd_optimizer/export/publish.py`, `src/dmd_optimizer/verify/exported.py`; extend `tests/integration/test_static_pipeline.py`.

**Interfaces:** `PipelineResult` exposes `export_status`, `project_path`, `report_path`, `companion_folder`, `verified_revision`, `pending_frames`, and `diagnostics`.

- [ ] Write failing tests for a reconciled diagnostic bundle, a linked Task 11 project with matching source/output hashes, a mismatched native artifact, and missing output files.
- [ ] Run the focused pipeline test; expect no verified-publish behavior.
- [ ] Implement atomic publication: always write coverage, mapping, inventory, verification, and report; enable `project_path` only when Task 11 evidence matches the canonical input and all recorded files rehash successfully.
- [ ] Rerun focused tests; require every occurrence to have an assignment or explicit omission reason and every published file to match inventory.

### Task 3: Controller integration, cancellation, and resume

**Files:** Modify `src/dmd_optimizer/controller/run.py`, `src/dmd_optimizer/ui/job_controller.py`; extend `tests/integration/test_controller.py`, `tests/integration/test_controller_resume.py`, `tests/unit/test_job_controller.py`.

**Interfaces:** `make_static_stages(request: StaticPipelineRequest) -> JobStages`; controller results retain the pipeline manifest path in `diagnostics`.

- [ ] Write failing tests for progress across baseline/analyze/solve/verify/publish, cancellation mid-stage, deadline with flush time, compatible resume, and a stale pipeline identity.
- [ ] Run controller and UI focused tests; expect stage wiring to be absent.
- [ ] Implement stages that call the pipeline once per lifecycle boundary and checkpoint only verified revisions. Keep the stop token cooperative and preserve the last verified artifact on every early exit.
- [ ] Rerun focused tests; require no UI-thread blocking and a new output directory for resumed work.

### Task 4: Desktop real-run presentation

**Files:** Modify `src/dmd_optimizer/ui/main.py`, `src/dmd_optimizer/ui/results.py`, `scripts/launch_desktop.py`; extend `tests/integration/test_desktop.py`.

**Interfaces:** `MainWindow` builds `StaticPipelineRequest` from supported Twister inputs and binds `PipelineResult` paths/counts to result controls.

- [ ] Write failing UI tests for immutable corpus selection, real discovered/tested/verified counts, verified project versus diagnostic actions, stale resume diagnostics, and cancelled result presentation.
- [ ] Run `uv run --group test pytest tests/integration/test_desktop.py -q`; expect real-run fields to be unavailable.
- [ ] Implement the adapter without making optional dump paths change the locked corpus. Display static-scope coverage and pending/unsupported frames distinctly.
- [ ] Rerun focused UI tests with generated artifacts. Do not launch external applications.

### Task 5: Single-path qualification and measured acceptance

**Files:** Modify `src/dmd_optimizer/qualification.py`, `scripts/qualify.py`, `tests/acceptance/test_release.py`; extend `docs/superpowers/evidence/task-15-end-to-end-static-pipeline.md`.

**Interfaces:** `qualify()` invokes `run_static_pipeline()` through the packaged entry-point configuration and records `QualificationReport` gates for identity, pipeline, project, coverage, package, capacity, deadline, cancel, and resume.

- [ ] Write failing acceptance tests proving qualification rejects cached Task 11 JSON or a standalone diagnostic controller run as substitutes for the pipeline’s own manifest. Add generated scale fixtures that measure capacity, peak memory, and latency without asserting a preselected result.
- [ ] Run `uv run --group test pytest tests/acceptance/test_release.py -q`; expect the shortcut qualification behavior to fail.
- [ ] Implement the shared qualification path and evidence report. Run short deadline/cancel/resume cases, then one explicit 1,800-second static run only after the short cases pass. Record machine details, elapsed/flush timing, peak memory, capacity, references, masks, uncertainty, and verified coverage scope.
- [ ] Run all tests, build the package, run packaged `--check` and qualification from a clean location, then `git diff --check`. Record any scale shortfall or blocked release gate; publish no full-ROM or release claim unless every mandatory gate passes.

## Completion

Task 15 is complete when one immutable Twister run links every result back to the same corpus and emits an honest, independently checkable published result. The release report may pass only when its package, pipeline, verified project linkage, recovery cases, and measured capacity all pass from that same run identity.
