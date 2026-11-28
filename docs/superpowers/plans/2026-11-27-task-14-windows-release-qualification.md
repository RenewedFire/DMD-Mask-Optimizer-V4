# Task 14 Windows Release Qualification Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task by task. Steps use checkbox (`- [ ]`) syntax for tracking. Save evidence locally; the user syncs the local commit to GitHub.

**Goal:** Build a reproducible Windows x64 desktop package and determine, from recorded checks, whether the fixed Twister profile is fit for release.

**Architecture:** A deterministic packaging script builds the existing Task 13 entry point. A separate qualification command verifies the package, pinned static input, bounded job behavior, and exported artifacts, then writes an evidence report with an explicit `pass`, `fail`, or `blocked` release decision. Qualification never infers success from a passing unit suite or from a diagnostic-only controller result.

**Tech Stack:** Python 3.11+, PySide6, pinned packaging tool, PowerShell, pytest, existing controller/corpus/export modules, Windows x64.

**Spec:** `DMD_Mask_Optimizer_Design_and_Implementation_Plan.md` §§16–17, 21–22; `docs/superpowers/plans/2026-11-18-dmd-mask-optimizer.md` Task 14; `AGENTS.md`.

## Global Constraints

- Use `twst_405.txt` or its existing immutable corpus capture as the only static Twister analysis input. If the capture is absent, make one immutable worktree-local import and record its SHA-256. Do not qualify this static input through a live recorder, VPinMAME, ColorizingDMD, watcher, or an application import session.
- Never regenerate the TXT dump or send frame pixels, masks, timestamps, or a derived dump through the editor bridge. Task 11's already recorded native import evidence may be cited; Task 14 does not repeat it.
- Keep ROM and dump fixtures local and out of the distributable package. Package synthetic fixtures only. Preserve existing projects, author edits, and prior run directories.
- Default processing budget is 1,800 seconds. Measure post-deadline flush separately. A 30-minute run requires a separate, explicit qualification invocation and abort criterion; ordinary tests must stay short.
- A native editable project claim requires an independently verified publisher and exact artifact path. Diagnostic-only output cannot pass the editable-project release gate.
- A full-ROM coverage claim requires its separate proof obligations. The first Twister release may claim only its verified static scope.
- Develop in the isolated worktree, save the plan and evidence in `docs/superpowers`, and synchronize the approved result to the main project folder. Do not push to GitHub.

## Current Baseline and Release Gates

Task 13 supplies `scripts/launch_desktop.py`, `JobController`, and the PySide6 window. Its `--check` reports the fixed dump absent in the isolated worktree. Task 12's normal `run_job` has no production stages by default, and its bounded CLI publishes a `diagnostic-only` result. Thus packaging alone cannot establish an end-to-end optimizer or an editable project. Qualification must surface these as failed or blocked gates until production wiring and publisher evidence exist; it must not relabel a smoke test as release acceptance.

## Review Focus

1. Fixed corpus missing or hash mismatch: mark qualification blocked with the expected and observed identity; never use a dynamic DMDDump replacement (Task 2).
2. Packaged UI imports from the developer checkout or has an undeclared native dependency: clean-location smoke fails (Task 1).
3. A stage finishes after deadline or cancellation: report processing time and flush separately, retain the last verified checkpoint, and fail budget compliance if the bounded contract is violated (Task 2).
4. Output contains only diagnostics or a missing companion file: fail the editable-artifact gate while preserving the report (Task 3).
5. Scale fixture exceeds available memory or the measured target: report actual supported capacity and a shortfall, without claiming the target passed (Task 3).

---

### Task 1: Reproducible package and clean-location startup

**Files:** Create `packaging/windows.spec`, `scripts/build_windows.py`, `tests/acceptance/test_package.py`; modify `pyproject.toml` and `uv.lock` only to pin the packaging tool.

**Interfaces:** `build_windows(output: Path) -> Path` returns the package directory; `scripts/launch_desktop.py --check` remains noninteractive. The build contains the UI and Python engine, not the legal ROM/dump or local artifacts.

- [ ] **Step 1: Write failing tests** for a package manifest with pinned Python/Qt/packager versions, excluded ROM/dump data, failure on unsupported OS/architecture, and startup from a copied clean directory with no checkout on `PYTHONPATH`.
- [ ] **Step 2: Run** `uv run --group test pytest tests/acceptance/test_package.py -q`; expect a failure from the missing build interface.
- [ ] **Step 3: Implement** the pinned Windows x64 package build. Include only required runtime modules and actual native binaries that the production path invokes; record hashes of every shipped file. Make `--check` report missing fixed input as unavailable without importing or launching other apps.
- [ ] **Step 4: Rerun** focused tests and a clean-location packaged `--check`; require correct exit status, no hidden checkout import, and recorded package hashes.

### Task 2: Static Twister and bounded-run qualification

**Files:** Create `scripts/qualify.py`, `src/dmd_optimizer/qualification.py`, `tests/acceptance/test_release.py`; modify `src/dmd_optimizer/ui/main.py` or controller wiring only if required to make a real bounded run from the packaged entry point.

**Interfaces:** `qualify(build: Path, fixtures: Path, output: Path, *, budget_seconds: float = 1800) -> QualificationReport`. The report binds package, profile, ROM, immutable corpus, output, command, exit status, checkpoint, stop reason, processing seconds, and flush seconds by digest.

- [ ] **Step 1: Write failing tests** for fixture-hash mismatch, missing dependency, unsupported ROM/geometry, short deadline, cancellation, resume into a fresh directory, and a nonblocking packaged window. Assert no editor, PinMAME, recorder, watcher, or bridge is started for corpus analysis.
- [ ] **Step 2: Run** `uv run --group test pytest tests/acceptance/test_release.py -q`; expect the qualification interface to be missing.
- [ ] **Step 3: Implement** the qualification command and production stage wiring against the immutable corpus and existing manifests. Verify Task 12 identity on resume and retain the prior result. If production stages or the capture are unavailable, emit a precise `blocked` result rather than a nominally completed empty job.
- [ ] **Step 4: Rerun** focused tests, then a short fixed-corpus run with an explicit small time cap. Record stop reason, checkpoint digest, phase timings, source hashes, and every missing prerequisite. Only after short runs meet the contract, run the genuine 1,800-second test on the named 8-core/16-GB Windows target with an external timeout and an abort condition for no progress or resource exhaustion.

### Task 3: Artifact reconciliation and scale measurements

**Files:** Extend `src/dmd_optimizer/qualification.py`, `scripts/qualify.py`, `tests/acceptance/test_release.py`; create `docs/superpowers/evidence/task-14-windows-release-qualification.md`.

**Interfaces:** `QualificationReport` records independent gates for package startup, bounded run, corpus identity, wrong-family matches, coverage scope, project/companion integrity, and scale. Overall `pass` requires every mandatory gate to pass; `blocked` and `fail` are preserved distinctly.

- [ ] **Step 1: Write failing tests** where a fake manifest omits a file, changes a digest, reports wrong-family matches, claims full-ROM proof without obligations, or advertises an editable project while export is diagnostic-only. Add a generated streaming scale fixture for one million occurrences, at most 100,000 unique 128×32 inputs, and 1,000 established families; assert reported capacity and peak memory rather than a presumed pass.
- [ ] **Step 2: Run** `uv run --group test pytest tests/acceptance/test_release.py -q`; expect the new reconciliation behavior to fail.
- [ ] **Step 3: Implement** independent file/digest reconciliation, zero unexplained wrong-family match gate, honest coverage labels, peak-memory and runtime measurements, and artifact-size/reference/mask counts. Compare latency to the recorded native delivery cadence only where that cadence was measured. Reuse Task 11's existing project reopen evidence where its identity matches; do not repeat fixed-dump editor import.
- [ ] **Step 4: Run** focused acceptance tests, `uv run --group test pytest -q`, and `git diff --check`. Run the qualified package from a clean location, write the evidence report and machine-readable result under `artifacts/<run-id>/`, and state each passing, failing, or blocked gate. Do not label the profile released until all mandatory gates pass.

## Completion

Task 14's implementation is complete when its Windows package and qualification command are reproducible and the report can truthfully distinguish passed, failed, and blocked release gates. The Twister profile is certified for release only if the actual clean-location package, immutable fixed-corpus run, budget/recovery behavior, verified artifact reconciliation, and measured capacity gates pass. A blocked or diagnostic-only report is a valid Task 14 finding, not a release approval.
