# Task 22 Demand-Driven Mask Optimization Implementation Plan

> Superseded by `2026-12-04-task-22-mask-optimization.md` after code and cost
> review. Do not execute this historical three-step draft.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Select a collision-validated set of at most 64 custom masks from the Task 21 immutable-corpus foundation.

**Architecture:** Drive bounded shared-mask proposal tranches from solver pressure and custom-only coverage, rather than smallest bitmap population. Reuse Task 21 validation and manifests; each tranche is validated, added to the immutable baseline pool, then re-solved with explicit progress and termination evidence.

**Tech Stack:** Python, pytest, existing option-pool/candidate validator, OR-Tools CP-SAT.

**Spec:** `docs/superpowers/specs/2026-12-02-task-22-demand-driven-mask-optimization-design.md`

## Global Constraints

- Use only the locked `twst_405.txt` corpus and Task 21 artifacts.
- Do not alter Task 17 families, assignments, or frame colorability.
- Do not use live sources or reconstruct/replace the dump.
- Every selected mask must be collision-safe on the observed immutable corpus.
- Never report incomplete exploration as infeasibility.

## Review Focus

- Families with unmasked alternatives must not inflate proposal priority — Task 1.
- A proposal tranche must be deterministic for identical pool/solver inputs — Task 1.
- Cached validation must preserve the same accepted/rejected outcomes — Task 2.
- Solver-selected masks, merely offered masks, and rejected masks must be visibly distinct — Task 3.
- A capped run must preserve `frontier-incomplete`; only exhausted work may be `infeasible-pool` — Task 3.

---

### Task 1: Compute solver-driven proposal demand

**Files:**
- Modify: `src/dmd_optimizer/masks/expansion.py`
- Modify: `src/dmd_optimizer/masks/cap_analysis.py`
- Test: `tests/unit/test_candidates.py`

**Interfaces:**
- Produces: deterministic ranked proposal inputs based on custom-only family
  coverage and current solver result.

- [ ] Write failing tests that exclude families with unmasked alternatives from demand priority and rank equal candidates deterministically.
- [ ] Run the focused tests and confirm the ranking API is absent.
- [ ] Implement the smallest ranking interface and persist its auditable inputs.
- [ ] Run focused tests and confirm pass.

### Task 2: Add bounded targeted tranches with validation reuse

**Files:**
- Modify: `scripts/demand_shared_masks.py`
- Modify: `src/dmd_optimizer/masks/candidates.py`
- Test: `tests/unit/test_candidates.py`

**Interfaces:**
- Consumes: Task 1 ranking and the Task 21 pool.
- Produces: one deterministic validated tranche without regenerating minimum candidates.

- [ ] Write failing tests for tranche determinism, baseline reuse, and unchanged rejection behavior.
- [ ] Run focused tests and confirm failure.
- [ ] Implement targeted candidate selection and cached validation reuse.
- [ ] Run focused tests and confirm pass.

### Task 3: Iterative solve, readable decision evidence, and final regeneration

**Files:**
- Modify: `src/dmd_optimizer/solve/cover.py`
- Modify: `scripts/analyze_mask_cap.py`
- Create: `scripts/optimize_mask_cap.py`
- Test: `tests/unit/test_solver.py`
- Test: `tests/integration/test_option_pool.py`
- Create: `docs/superpowers/evidence/task-22-demand-driven-mask-optimization.md`

**Interfaces:**
- Consumes: validated tranches from Task 2.
- Produces: selected <=64 result, or a truthful incomplete/exhausted result.

- [ ] Write failing tests for iterative stopping, truthful solver status, and distinct reporting of offered versus selected masks.
- [ ] Run focused tests and confirm failure.
- [ ] Implement the bounded solve/propose loop and readable report fields.
- [ ] Regenerate only from the locked corpus, record pool/family digests and no-option count, and publish final evidence.
- [ ] Run the relevant unit/integration suite and confirm pass.

## Self-review

- Task 1 provides decision-relevant demand inputs consumed by Task 2.
- Task 2 produces collision-safe targeted candidates consumed by Task 3.
- Task 3 owns the <=64 success condition and all completion reporting.
