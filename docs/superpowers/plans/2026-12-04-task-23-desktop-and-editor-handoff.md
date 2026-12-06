# Task 23 Desktop Analysis and ColorizingDMD Handoff Implementation Plan

> **For agentic workers** Use superpowers:executing-plans or superpowers:subagent-driven-development for implementation. The approval gate in Stage 23C governs any new editor operation.

**Goal** Run the optimizer on the dump selected in Windows and carry verified mask decisions into a fresh editable ColorizingDMD project.

**Architecture** The executable produces a verified selection for the selected corpus. A separate handoff compiles those decisions into editor slots and a reference mapping. An approved editor-owned operation applies the handoff to a fresh project, then independent checks compare the saved project and runtime export with the selection.

**Tech stack** Existing Python corpus, optimizer, and verifier, PySide6, the Windows package, and the pinned original ColorizingDMD and Serum builds.

**Design** [Original ColorizingDMD project creation and separate exports](../../../DMD_Mask_Optimizer_Design_and_Implementation_Plan.md#14-original-colorizingdmd-project-creation-and-separate-exports).

**Execution record** [Task 23 evidence](../evidence/task-23-execution.md) and
[readable native handoff report](../evidence/task-23-handoff.html).

**Current status** Desktop input analysis, the portable package, and handoff
reconciliation passed. The editor-side importer and action compile in the
native fixture, and the full handoff applies successfully to the locked
project tables in memory. The complete staged editor now compiles with recovered
dependencies, and all eleven staged dependency DLLs pass Windows loading.
Save/Reopen/runtime export gates remain open because desktop automation fails
before listing applications. See the dependency-build evidence.

## Constraints and baseline

- The product accepts a user-supplied dump supported by its input profile. Qualify only `twst_405.txt` in this development round. Use existing synthetic unit fixtures for input and failure branches. Keep combined multi-dump analysis outside this task.
- Reuse the immutable Twister capture under `artifacts/task19-family-closure-v1/corpus` and its source SHA-256 `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`. Create one worktree-local immutable import only if the capture is unavailable. For Twister regression, compare against the same 3,701 families and 14,443 corpus occurrences, representing 10,301 unique frames.
- Preserve the existing family, reference, frame assignment, and validation semantics. Count physical bitmaps toward the 64-slot cap. Keep normal and shape comparison mode on the associated reference assignment. Use the editor's sentinel 255 for unmasked references.
- Follow [AGENTS.md](../../../AGENTS.md). Use static corpus analysis and ordinary tests for the locked dump. The Task 11 bridge remains limited to the original absolute TXT path, SHA-256, and expected imported-frame count. Keep the handoff out of that bridge and keep the original TXT, timestamps, and source frames intact.
- Reuse the verified Task 22 package at `artifacts/task22/pair-focused/verified/` to test handoff and replay. Its 60 masks are a known-good Twister selection. An equivalent independently verified selection within 64 passes the optimizer gate. A configured limit can yield a resumable best result with its count and scope.
- Apply changes only to a fresh staged project. Retain authoring metadata and original frame pixels. Treat ambiguous reference mapping, stale identity, or a failed reopen/replay as a reason to withhold a verified project.

## Stage 23A — Wire the Windows executable to the selected dump

**Files** Integrate the Task 22 engine and verifier from `family-closure` at `1159ca5`. Use `src/dmd_optimizer/ui/main.py`, `src/dmd_optimizer/pipeline.py`, `src/dmd_optimizer/capture/text_dump.py`, and the existing controller and package entry points. Extend `tests/integration/test_desktop.py`, `tests/integration/test_static_pipeline.py`, and `tests/acceptance/test_package.py`.

**Interface** The desktop run supplies the selected dump, supported profile, output directory, resource limits, and cancellation to a bounded corpus analysis job. The job returns its run status, checkpoint location, counts, readable report, and the verified package path when independent validation succeeds.

- [ ] Integrate the Task 22 code and verify its unit and integration tests.
- [ ] Add tests that the selected input reaches parsing and corpus analysis, the locked input can reuse its capture, and unsupported format, cancellation, and an over-cap result produce specific statuses. Use synthetic input fixtures to expose accidental dependence on the Twister path or source hash.
- [ ] Run the desktop and static pipeline tests and confirm they expose the existing fixed-artifact wiring.
- [ ] Connect the normal desktop entry point to the Task 22 engine. Keep runtime input identity separate from the locked Twister qualification identity. Scope the checkpoint, trusted coverage, and assignment to the selected input.
- [ ] Verify the build and noninteractive package check. Exercise the same production analysis entry point against the immutable corpus and compare its family and occurrence counts with the Task 22 baseline. Preserve the report and checkpoint if the available budget ends before the verified cap is reached.

## Stage 23B — Compile and check the handoff without launching the editor

**Files** Add `src/dmd_optimizer/editor_handoff.py` and `tests/integration/test_editor_handoff.py`. Reuse the Task 22 selection and manifest types and the existing golden round-trip fixture.

**Interface** `prepare_editor_handoff(verified_package, families, profile)` returns a versioned handoff containing source and selection identities, native mask slots, and per-family reference identities, slots, comparison modes, and verification metadata. A separate reconciliation input describes native project frame identity and ordinal after TXT import. The readable report records the slot list, reference matches, and any blocking discrepancies.

- [x] Test a slot shared by normal and shape assignments, the unmasked sentinel, the 64-slot cap, forged or stale package identity, and missing or ambiguous native references.
- [x] Implement deterministic slot assignment and verification of package identity, stored proofs, and source scope. Carry reference IDs and pixel digests.
- [x] Reconcile exact native frame identities and preserve each original occurrence in the mapping. Record the native variant rows that could take precedence for the Stage 23C runtime test.
- [x] Compile the real Twister handoff from the verified 60-mask package. All 3,701 references and 14,443 occurrences map to the archived native import. A saved optimized project requires Stage 23C.

## Stage 23C — Apply the handoff and prove the native round trip

**Approval gate** Record the editor mechanism and request a separate explicit decision before implementation that applies masks in the editor or runs a new editor session. Any change to fixed-dump authorization requires a new locked input revision under the current project instructions. Planning this stage leaves those instructions in force.

- [x] Inspect the pinned editor and the Task 2 fixture. The execution evidence records the proposed staged editor-side import action, source pin, allowed files, and test scope for approval.
- [ ] After approval, apply the handoff to a fresh staged project created from the original TXT by native import, or reuse a verified unedited native import of that source as a staged copy. First use the existing small fixture to prove slot assignment, mode, one-bit polarity, and rollback on failure. Add a cap-boundary fixture to the authorized test scope, since Task 2 did not run the 64/65 native experiment.
- [ ] Apply the Twister handoff, save and close, and reopen with a fresh pinned original editor process. Read the saved project independently and compare every mapped recognition reference, physical bitmap, slot, and mode with the handoff. Check source frame bytes, retained order, and duplicate reconciliation against the original native import.
- [ ] Export from the editor. Load the exported runtime package with the pinned Serum runtime and replay the locked corpus. Compare returned reference identities with the verified assignments. Record the first occurrence for any wrong, missing, or precedence-dependent match. Publish a verified editable project only after the native project and runtime checks both pass.
- [ ] Save a readable pass or failure report, project and export hashes, verified selection digest, native mapping, and reproduction steps in the project. Re-run the executable package checks on the final integration. Record the prior Windows editor registry test failures and the results of the relevant tests on the integrated build.

## Completion evidence

Save a Markdown evidence entry under `docs/superpowers/evidence/` with the Windows input path proof, handoff reconciliation, native reopen and replay results, and links to artifacts. Save the handoff, staged project, runtime export, and diagnostics under `artifacts/task23/`. The final report should show cap and scope, native slot usage, mapped and unresolved counts, and a small set of DMD originals with red ignored pixels and green compared pixels.
