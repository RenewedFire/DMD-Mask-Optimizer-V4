# Task 21 Mask-Cap Feasibility Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Infer bounded observed score/status field families from the immutable corpus, then explain the resulting fixed 64-mask feasibility without changing source scope.

**Architecture:** Extend global family inference with a bounded-field predicate: pairs identical outside one at-most-512-pixel difference window join, then mask only their observed variable pixels. Regenerate a fresh pool from the same corpus. Add a pure analysis module that groups only byte-identical custom masks and reports unmasked/custom-only families. A CLI combines that analysis with the existing fixed-cap solver and writes JSON plus an HTML report.

**Tech Stack:** Python 3.11+, existing JSON manifests, OR-Tools CP-SAT solver, pytest.

**Spec:** `docs/superpowers/specs/2026-12-01-task-21-mask-cap-feasibility-design.md`; `AGENTS.md`; `docs/superpowers/evidence/task-20-task19-solver-pipeline.md`.

## Global Constraints

- Use only the locked `twst_405.txt` corpus and its existing Task 19 artifacts.
- Keep the active custom-mask cap at 64.
- Do not alter the locked dump or mask any pixel that is fixed within an accepted observed family domain.
- Do not launch VPinMAME, ColorizingDMD, a bridge, recorder, watcher, or live source.
- Write fresh analysis only under `artifacts/task21-*` and save plan/evidence under `docs/superpowers/`.

## Review Focus

1. A pair differing in one bounded score/status window joins, while a pair with two separated differing windows does not; Task 1 tests both.
2. Different bitmap bytes or shape modes must never be counted as the same shared mask; Task 2 tests exact cohort identity.
3. An unmasked alternative must exclude a family from the custom-only count; Task 2 tests mixed options.
4. The HTML must describe infeasibility as a property of the current observed pool and fixed cap, not the executable; Task 3 tests that language.
5. Task 19 files must remain unmodified; Task 4 hashes them before and after regeneration.

---

### Task 1: Infer bounded observed dynamic-field families

**Files:** Modify `src/dmd_optimizer/families/infer.py` and `tests/unit/test_families.py`.

**Interfaces:** `_within_dynamic_field_limit(left: bytes, right: bytes, *, width: int, height: int, max_area: int) -> bool` returns true only when all differing pixels occupy one bounding window no larger than `max_area`. `_global_clusters()` continues to use its existing hamming/shape paths and additionally accepts this bounded-field path with `max_area = width * height // 8`.

- [ ] Write failing tests: a 16×8 score-like pair differing in a 12×8 window must join even though it exceeds the ordinary hamming limit; a pair with differences in two separated windows must not join; an accepted joined family must mask only observed varying pixels.
- [ ] Run `uv run --group test pytest tests/unit/test_families.py -q`; expect failure because bounded-field grouping does not exist.
- [ ] Implement the pure predicate and wire it into global clustering for both raw and binary layout comparisons. Keep the current hamming threshold unchanged, retain all frame-assignment coverage checks, and derive `required_ignore` from observed variation only.
- [ ] Rerun `uv run --group test pytest tests/unit/test_families.py -q`; expect pass.
- [ ] Commit with message `feat: infer bounded observed field families`.

### Task 2: Regenerate candidates and add pure exact-sharing analysis

**Files:** Create `src/dmd_optimizer/masks/cap_analysis.py`; modify `src/dmd_optimizer/masks/__init__.py`, `tests/unit/test_candidates.py`, and `scripts/analyze_mask_candidates.py`.

**Interfaces:** `analyze_cap(pool: OptionPool, families: FamilySet, *, mask_cap: int) -> MaskCapAnalysis`. The result contains `family_count`, `unmasked_family_count`, `custom_only_family_ids`, `custom_mask_ids`, and deterministic `shared_cohorts` keyed by `(mask_id, shape, ignore)`.

- [ ] Write a failing generated-fixture test with two families offering the same custom bitmap, one family with an unmasked alternative, and one family with a different bitmap. Assert only the equal bitmap/mode pair is a cohort and only families without an unmasked option are custom-only.
- [ ] Run `uv run --group test pytest tests/unit/test_candidates.py -q`; expect failure because the analysis API does not exist.
- [ ] Implement immutable, deterministically sorted analysis. Treat `None` as unmasked and group custom choices only by exact bitmap/mode identity. Do not mutate inputs or call the solver.
- [ ] Rerun the unit file; expect pass.
- [ ] Commit the analysis module, candidate regression, and regenerated-pool entry point with message `feat: analyze exact shared mask cohorts`.

### Task 3: Publish a readable cap-feasibility report

**Files:** Create `scripts/analyze_mask_cap.py`; modify `tests/integration/test_option_pool.py`.

**Interfaces:** `analyze_mask_cap.py --pool PATH --output PATH --time-limit-seconds FLOAT` publishes `cap-analysis.json` and `mask-cap-report.html`, exiting nonzero for invalid manifests. `render_report(analysis, solve_result) -> str` returns self-contained HTML.

- [ ] Write a failing report test from the existing generated pool fixture. Assert HTML names the fixed cap, custom-only count, solver status, and `observed-corpus scope`, and never claims full executable coverage.
- [ ] Run `uv run --group test pytest tests/integration/test_option_pool.py -q`; expect failure because the report API does not exist.
- [ ] Implement the CLI using existing manifest readers, the pinned `lock_profile` helper, `analyze_cap()`, and `solve()` at the profile cap. Atomically write JSON and render a compact HTML table. State that only already validated identical masks are shared and infeasibility changes neither cap nor policy.
- [ ] Rerun the integration file; expect pass.
- [ ] Commit the runner and tests with message `feat: publish readable mask-cap analysis`.

### Task 4: Regenerate and analyze the immutable corpus

**Files:** Create ignored `artifacts/task21-field-family-pool/` plus `artifacts/task21-task19-cap-analysis/{cap-analysis.json,mask-cap-report.html}` and `docs/superpowers/evidence/task-21-mask-cap-feasibility.md`.

**Interfaces:** Consume the immutable Task 19 corpus and regenerate fresh Task 21 families/options before analysis. Task 19 remains unmodified.

- [ ] Record SHA-256 values for Task 19 `families.json` and `options.json` before analysis.
- [ ] Run the existing static candidate generator with `--corpus artifacts/task19-family-closure-v1/corpus --output artifacts/task21-field-family-pool`; expect fresh families/options linked to the same immutable revision.
- [ ] Run `analyze_mask_cap.py` against the fresh Task 21 pool into `artifacts/task21-task19-cap-analysis`; expect JSON and HTML output naming the fixed cap and current feasibility.
- [ ] Rehash both Task 19 manifests, compare to the recorded hashes, and read the Task 21 artifacts through expected identities.
- [ ] Record cap, solver status, exact shared-mask cohorts, counts, source hashes, and observed-scope limitation in Task 21 evidence.
- [ ] Run `uv run --group test pytest tests/unit/test_candidates.py tests/integration/test_option_pool.py tests/unit/test_solver.py -q` and `git diff --check`; expect all tests pass and no whitespace errors.
- [ ] Commit code and evidence with message `feat: analyze task19 mask-cap feasibility`.

## Self-review

- The fixed-cap, single-dump, immutable-input rules map to every task.
- Task 1 supplies bounded field inference; Task 2 regenerates/analyses options; Task 3 renders results; Task 4 validates the immutable artifact chain.
- Review focus has an owning test or immutable-artifact verification step.
- Arbitrary union masks remain excluded. The only added dynamic pixels are those observed to vary within an accepted bounded-field family.
