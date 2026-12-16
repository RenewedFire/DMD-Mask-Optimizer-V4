# Task 21 Safe Shared-Mask Optimization Implementation Plan

2026-12-07 amendment — region analysis may consolidate families and change their
IDs before mask generation. Follow the approved region-bridge execution plan
for that new input revision. Family definitions freeze before the candidate
validation and sharing steps below. Earlier completion evidence describes the
historical input and pool.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal (superseded by approved scope change):** Select at most 64 collision-safe shared masks across unchanged Task 17 families.

> **Scope change, 2026-12-02:** This goal and the remaining solver-driven
> optimization work move to Task 22. Task 21 is complete as the verified safe
> candidate-pool foundation; its completion evidence is
> `docs/superpowers/evidence/task-21-mask-sharing-optimization.md`.

**Numeric-region amendment, 2026-12-16:** The corpus-wide numeric discovery
work is locked separately as the v16 grouped numeric context checkpoint. See
`docs/superpowers/plans/2026-12-13-task-21-corpus-wide-numeric-discovery.md`
and `docs/superpowers/evidence/task-21-numeric-recognizer-v16-lock.md`.
This successful recognizer checkpoint feeds later candidate validation; it
does not alter family IDs or make the Task 22 64-mask result complete.

**Architecture:** Keep `FamilySet` and its occurrence assignments immutable. Generate minimum masks from each family's observed dynamic pixels, then deterministically propose broader OR-union masks and validate each option against all positives and incompatible observed frames. The existing solver continues to choose one option per original family and count exact bitmap IDs.

**Tech Stack:** Python 3.12, pytest, existing dataclasses/manifests, OR-Tools CP-SAT.

**Spec:** `docs/superpowers/specs/2026-12-02-task-21-mask-sharing-optimization-design.md`

## Global Constraints

- Use only the locked `twst_405.txt` corpus, SHA-256 `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`.
- Do not start any live source, editor, emulator, bridge, recorder, or watcher.
- Do not alter Task 17 families, assignments, or frame colorability.
- A candidate must distinguish all incompatible observed inputs by exact compared bytes and CRC; all-hidden masks are invalid.
- Limit selected custom masks to 64; report all results as observed-corpus candidate-pool results only.

## Review Focus

- Static pixels may be masked for one family only when complete negative-scope validation still passes — Task 2.
- A pair-union that collides with a third family must retain its exact witness — Task 2.
- An all-hidden candidate must fail even if its positives agree — Task 1.
- A truncated candidate frontier must not produce an infeasibility claim — Task 3.
- Regeneration must preserve family/assignment identity and locked dump hash — Task 4.

---

### Task 1: Restore Task 17 family preservation and validate expanded masks

**Files:**
- Modify: `src/dmd_optimizer/families/infer.py`
- Modify: `src/dmd_optimizer/masks/candidates.py`
- Modify: `tests/unit/test_families.py`
- Modify: `tests/unit/test_candidates.py`

**Interfaces:**
- Produces: `check_expanded_candidate(family, reference: bytes, ignore: bytes, negatives: tuple[bytes, ...], *, width: int, height: int, native_shades: int, shape: bool = False) -> MaskOption | Rejection`.
- Preserves: `infer(...) -> FamilySet` and all existing assignments.

- [ ] Write tests proving the rejected bounded-field `A→B→C` chain cannot alter Task 17 grouping, and candidate generation does not change assignments.
- [ ] Run `uv run --group test pytest tests/unit/test_families.py -q`; expect failure under the rejected uncommitted field-union code.
- [ ] Remove `_within_dynamic_field_limit()` and the distributed-probe field-union path from `families/infer.py`; retain existing global-layout and shape behavior.
- [ ] Write tests proving expanded candidates accept a safe static-pixel expansion, reject an all-hidden bitmap (`all-hidden-mask`), and retain an exact negative witness for a collision.
- [ ] Run `uv run --group test pytest tests/unit/test_candidates.py -q`; expect failure because current `must_compare` prohibits expansion.
- [ ] Implement `check_expanded_candidate()` alongside unchanged `check_candidate()`: require `required_ignore`, one compared pixel, positive-domain equality, exact-byte negative discrimination, and CRC-collision detection; do not reject solely because an expanded bitmap covers historical `must_compare` pixels.
- [ ] Run `uv run --group test pytest tests/unit/test_families.py tests/unit/test_candidates.py -q`; expect PASS.
- [ ] Commit: `git commit -m "fix: preserve family inference during mask expansion"`.

### Task 2: Generate and persist deterministic shared-mask unions

**Files:**
- Create: `src/dmd_optimizer/masks/expansion.py`
- Modify: `src/dmd_optimizer/masks/candidates.py`
- Modify: `src/dmd_optimizer/masks/model.py`
- Modify: `src/dmd_optimizer/masks/manifest.py`
- Modify: `src/dmd_optimizer/masks/__init__.py`
- Modify: `tests/unit/test_candidates.py`

**Interfaces:**
- Produces: `propose_union_masks(seed_masks: tuple[bytes, ...], *, proposal_limit: int) -> tuple[bytes, ...]`.
- Produces: `ExpansionStats(proposed: int, accepted: int, skipped: int, rejected: int)`.
- Extends: `OptionPool` with expansion statistics and accurate `search_complete`.

- [ ] Write tests for bytewise-OR pair unions, duplicate removal, deterministic ordering under input reordering, and a truthful skipped count at `proposal_limit`.
- [ ] Run `uv run --group test pytest tests/unit/test_candidates.py -q`; expect failure because the expansion API does not exist.
- [ ] Implement sorted distinct non-null seed-mask collection and lexicographic pair-union enumeration. Exclude seed-equivalent results; stop at the recorded limit.
- [ ] Version `OptionPool`/manifest identity so old pools are not reinterpreted as expanded pools.
- [ ] For every proposed union and normal/shape mode, offer it to every unchanged family through `check_expanded_candidate()`; persist only valid options and every rejection witness. Mark `search_complete=False` when proposals were skipped.
- [ ] Run `uv run --group test pytest tests/unit/test_candidates.py tests/unit/test_masks_manifest.py -q`; expect PASS.
- [ ] Commit: `git commit -m "feat: generate validated shared mask unions"`.

### Task 3: Enrich the frontier toward cap feasibility without overclaiming

**Files:**
- Modify: `src/dmd_optimizer/masks/expansion.py`
- Modify: `src/dmd_optimizer/masks/candidates.py`
- Modify: `src/dmd_optimizer/solve/cover.py`
- Modify: `src/dmd_optimizer/solve/model.py`
- Modify: `tests/unit/test_solver.py`
- Modify: `tests/integration/test_solve_handoff.py`

**Interfaces:**
- Produces: `expand_until_feasible(families, revision, profile, *, proposal_limit: int, rounds: int) -> OptionPool`.
- Produces: solver stop state `frontier-incomplete` distinct from exhausted-pool `infeasible-pool`.

- [ ] Write a synthetic test where two minimum masks exceed cap 1 but a validated union solves it with one mask; add a capped-frontier test that cannot claim infeasibility.
- [ ] Run `uv run --group test pytest tests/unit/test_solver.py tests/integration/test_solve_handoff.py -q`; expect failure because enrichment/status semantics do not exist.
- [ ] Implement deterministic tranche-based expansion: retain accepted options, add the next union tranche, solve, and stop only on optimal solution, exhausted frontier, or configured limit. Never mutate `FamilySet`.
- [ ] Report `frontier-incomplete` whenever limits leave candidate work unexamined; reserve `infeasible-pool` for exhausted generation only.
- [ ] Run the same tests; expect PASS.
- [ ] Commit: `git commit -m "feat: enrich shared masks toward cap feasibility"`.

### Task 4: Regenerate static artifacts and publish readable evidence

**Files:**
- Modify: `scripts/analyze_mask_candidates.py`
- Modify: `scripts/analyze_mask_cap.py`
- Modify: `src/dmd_optimizer/masks/cap_analysis.py`
- Modify: `tests/integration/test_option_pool.py`
- Create: `docs/superpowers/evidence/task-21-mask-sharing-optimization.md`
- Create: `artifacts/task21-mask-sharing-pool/`
- Create: `artifacts/task21-mask-sharing-cap-analysis/`

**Interfaces:**
- Consumes: `artifacts/task19-family-closure-v1/corpus` only.
- Produces: an expanded OptionPool, cap-analysis JSON, readable HTML report, and evidence.

- [ ] Write a failing HTML/report test requiring minimum-versus-expanded counts, frontier completeness, rejection-witness counts, selected masks versus 64, unchanged family count, and `does not claim full executable coverage`.
- [ ] Run `uv run --group test pytest tests/integration/test_option_pool.py -q`; expect failure because expansion provenance is absent.
- [ ] Add CLI `--proposal-limit` and `--rounds` with recorded values, and expose expansion/solver provenance in JSON and HTML. Do not publish an optimal solution for an incomplete frontier.
- [ ] Regenerate from the existing immutable corpus into the new Task 21 artifact directories. Rehash `twst_405.txt` before recording evidence.
- [ ] Run `uv run --group test pytest tests/unit/test_families.py tests/unit/test_candidates.py tests/unit/test_solver.py tests/integration/test_option_pool.py tests/integration/test_solve_handoff.py -q` and `git diff --check`; expect PASS.
- [ ] Record family count, no-option count, mask count, frontier status, solver status, and corpus-only limitation in the evidence file.
- [ ] Commit: `git commit -m "feat: report safe shared mask feasibility"`.

## Self-review

- Tasks 1–4 cover unchanged family identity, safe expanded candidates, bounded deterministic search, solver truthfulness, static-only regeneration, and readable evidence.
- Task 1 defines candidate validation used by Task 2; Task 2 produces the pool enriched in Task 3; Task 4 reports the exact results.
- Each Review Focus item has an owning task and test.

## Execution handoff

This is a draft plan accompanying a proposed design. Do not execute it until the user approves both documents. Recommended execution: **Native**, because the candidate, manifest, and solver changes have tightly coupled interfaces and one final locked-corpus regeneration.
