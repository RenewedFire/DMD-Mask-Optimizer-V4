# Task 21 Mask Spot-Check Report Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish one readable, deterministic HTML report with twelve validated Task 21 shared-mask candidates and representative frame overlays.

**Architecture:** Add a read-only reporting module that ranks shared cohorts, loads only the bounded representative reference frames, and renders each frame plus its mask as inline SVG. A command-line script reads the existing demand-search pool and writes one standalone HTML artifact and its concise evidence entry.

**Tech Stack:** Python standard library, existing family/option-pool/corpus readers, inline SVG and HTML.

**Spec:** `docs/superpowers/specs/2026-12-02-task-21-mask-spot-check-report-design.md`

## Global Constraints

- Read only `artifacts/task21-demand-search-64/options.json`, its sibling `families.json`, and its read-through immutable corpus junction.
- Never reconstruct or serialize `twst_405.txt`, frames, timestamps, or a replacement dump.
- Preserve Task 17 family assignments and option-pool contents.
- Save generated report and evidence in the project folder for GitHub.
- The report must be deterministic for the same pool and sample count.

## Review Focus

- A cohort with many families must outrank one with fewer families; tie-break by mask ID — covered by Task 1 ranking test.
- The report must contain exactly the requested bounded number when enough cohorts exist — covered by Task 1 limit test.
- A mask overlay must expose both ignored and compared pixels — covered by Task 1 SVG-content test.
- Frame samples must be bounded to three representative references per cohort — covered by Task 2 integration test.
- The report must state that candidates are not a final 64-mask solution or full executable coverage — covered by Task 2 integration test.

---

### Task 1: Read-only spot-check renderer

**Files:**
- Create: `src/dmd_optimizer/masks/spot_check.py`
- Modify: `src/dmd_optimizer/masks/__init__.py`
- Test: `tests/unit/test_spot_check.py`

**Interfaces:**
- Consumes: `MaskCapAnalysis.shared_cohorts`, `FamilySet`, and `read_frames`.
- Produces: `select_spot_check_cohorts(analysis, limit) -> tuple[MaskCohort, ...]` and `render_spot_check_report(pool, families, analysis, corpus, limit) -> str`.

- [ ] **Step 1: Write failing unit tests** for descending cohort-size selection with mask-ID tie-breaking, exact limit behavior, and SVG markup containing ignored and compared pixel classes.
- [ ] **Step 2: Run** `uv run --group test pytest tests/unit/test_spot_check.py -v` **to verify failure** because the module is absent.
- [ ] **Step 3: Implement** the selection and renderer in `src/dmd_optimizer/masks/spot_check.py`, using only inline SVG and bounded corpus reads.
- [ ] **Step 4: Export** the public rendering functions from `src/dmd_optimizer/masks/__init__.py`.
- [ ] **Step 5: Run** `uv run --group test pytest tests/unit/test_spot_check.py -v` **and verify pass.**

### Task 2: Publish and verify the 12-mask artifact

**Files:**
- Create: `scripts/render_mask_spot_check.py`
- Test: `tests/integration/test_mask_spot_check.py`
- Create: `artifacts/task21-demand-search-64-analysis/mask-spot-check.html`
- Modify: `docs/superpowers/evidence/task-21-mask-sharing-optimization.md`

**Interfaces:**
- Consumes: `render_spot_check_report(pool, families, analysis, corpus, limit)` from Task 1.
- Produces: CLI `scripts/render_mask_spot_check.py --pool PATH --output PATH --limit 12` and a standalone report.

- [ ] **Step 1: Write a failing integration test** that builds a small verified pool/corpus fixture and asserts the CLI/rendered report includes scope wording, no more than three frames per cohort, and twelve-cohort behavior where available.
- [ ] **Step 2: Run** `uv run --group test pytest tests/integration/test_mask_spot_check.py -v` **to verify failure** because the publisher is absent.
- [ ] **Step 3: Implement** the read-only CLI using existing manifest readers and atomic output publication.
- [ ] **Step 4: Run** `uv run --group test pytest tests/integration/test_mask_spot_check.py -v` **and verify pass.**
- [ ] **Step 5: Generate** the report from `artifacts/task21-demand-search-64/options.json` with `--limit 12`, inspect its size and headings, and append its path and pool digest to the Task 21 evidence.
- [ ] **Step 6: Run** `uv run --group test pytest tests/unit/test_spot_check.py tests/integration/test_mask_spot_check.py tests/unit/test_candidates.py tests/unit/test_solver.py tests/integration/test_option_pool.py -q` **and verify pass.**
