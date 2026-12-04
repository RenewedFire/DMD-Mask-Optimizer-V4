# Task 22 Mask Optimization Implementation Plan — revision 2

> **For agentic workers:** Use superpowers:executing-plans for native execution, task by task. Preserve pre-existing worktree edits. Record each gate and deviation in the project evidence folder. This plan authorizes no campaign during document review.

**Goal:** Publish an independently verified <=64-custom-mask assignment over the fixed corpus.

**Architecture:** Audited normalized coverage feeds a reduced set-cover master. Bounded targeted unions extend it only when necessary; checkpoints preserve completed work. An independent oracle verifies the chosen result.

**Tech Stack:** Existing Python environment, pytest, SQLite, OR-Tools CP-SAT, existing HTML/SVG renderer. No dependency or software-version upgrade is planned.

**Spec:** `docs/superpowers/specs/2026-12-04-task-22-mask-optimization-design.md`

## Global constraints

- Reuse immutable `twst_405.txt` corpus, SHA-256 `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`.
- Preserve Task 17 families, domains, references, assignments, frame colorability, and native comparison semantics.
- No live source, reconstructed dump, editor launch, or automatic score-region inference.
- Physical bitmap count <=64 is the success threshold; optimality proof is optional.
- Never translate heuristic exhaustion or restricted-pool bounds into global infeasibility.
- Save reviewable evidence in tracked `docs/superpowers/evidence/task-22/`; large stores use `artifacts/task22/`.

## Review focus and coverage

| Risk | Owning tests/gate |
|---|---|
| Exact-byte indexing misses unequal-byte CRC collisions | 22A differential oracle tests |
| Normal/shape modes conflate cache entries or mask slots | 22A/22B mode fixtures; 22C reconstruction tests |
| Most members of a cohort already have unmasked options | 22C/22D custom-only demand tests |
| Dominance or collision pruning removes a future useful proposal | 22C archive preservation; 22D superset tests |
| Restart, budget exit, or heuristic exhaustion produces false success | 22E fault injection; 22F independent verifier |

## Execution order and evidence gates

22A -> 22B -> 22C -> 22D -> 22E -> 22F. Small targeted tests run during development; run the affected unit/integration suite at each gate. Run the full existing test suite once before campaign admission, resolving or recording named failures. No repeated full-corpus campaign is needed for unit-test iteration. Use small immutable synthetic fixtures until 22E. Each stage has a separate commit limited to its own changes; do not stage unrelated Task 19/21 work. Keep a ledger with actual commands, results, timings, and code revision.

### 22A — Validation contract and independent oracle

Status: complete on `family-closure` at `d57e486`. See
[stage evidence](../evidence/task-22/22a-validation.md) for the verified
scope and the production audit handoff to 22B.

Files: create `src/dmd_optimizer/masks/validation.py`, `tests/unit/test_mask_validation.py`; modify `masks/candidates.py`, `solve/model.py`, `solve/cover.py` only for validation/status integration. Evidence: `task-22/22a-validation.md`.

Interfaces:

- `ValidationIdentity`: revision/family/domain/profile digests, geometry, mode, validator version.
- `ValidationOutcome`: family ID, bitmap ID, mode, acceptance, positive/negative counts, reference CRC, rejection reason, witness identity.
- `validate_slow(family, bitmap, mode, scope, profile) -> ValidationOutcome`.
- `validate_indexed(bitmap, mode, scope, profile) -> tuple[ValidationOutcome, ...]`.

- [ ] Write tests for multi-positive invariance, required-ignore coverage, all-hidden/invalid bitmap rejection, equal compared bytes across owners, different compared bytes with an actual equal CRC, shape transformation, and normal/shape separation. Use a deterministic checked-in tiny CRC collision fixture with independently asserted unequal bytes and equal CRC; never brute-force CRCs during tests.
- [ ] Run `uv run --group test pytest tests/unit/test_mask_validation.py -q`; expect missing-interface failures.
- [ ] Implement the slow oracle directly and indexed validation grouped by CRC, including full negative scope and witness references. Confirm profile parity fixtures specify the same CRC input representation. Repair augmentation to use the audited contract. Add an audit entry point for existing edges.
- [ ] Test every emitted solver status through validation/serialization; permit truthful incomplete results and require certificates for any claimed infeasibility. Keep existing callers compatible or explicitly version their result schema.
- [ ] Run new tests plus `tests/unit/test_candidates.py tests/unit/test_solver.py tests/integration/test_solve_handoff.py`; expect all pass. Differentially enumerate binary 2x2 panels for accepted/rejected outcomes, plus grayscale/mode fixtures.
- [ ] Record validator identity and observed legacy discrepancies, then commit. Gate: no trusted edge bypasses CRC-negative checks.

### 22B — Compact store and bounded import

Status: complete on `family-closure` at `229417b`. See
[stage evidence](../evidence/task-22/22b-import.md) for audited coverage,
performance measurements, and the Stage 22C input identity.

Files: create `src/dmd_optimizer/masks/optimization_store.py`, `scripts/import_optimization_pool.py`, `tests/unit/test_optimization_store.py`, `tests/integration/test_optimization_import.py`. Existing manifests remain readable and immutable. Evidence: `task-22/22b-import.md`.

Interfaces:

- `OptimizationStore`: versioned run identity, mask registry, audited edges, rejections, pending/completed proposals, checkpoints and incumbents.
- `import_legacy(pool_path, corpus_path, store, validator) -> ImportSummary`.
- `coverage_snapshot(store) -> CoverageSnapshot`, containing stable family/mask IDs, mode-specific trusted edges, and semantic digest.

- [ ] Write tests proving identical semantic identity to the legacy digest on small fixtures, one stored bitmap across many edges, witness references resolve correctly, normal/shape cache keys differ, changed profile/revision/version invalidates reuse, and interrupted transactions expose no partial trusted outcomes.
- [ ] Run `uv run --group test pytest tests/unit/test_optimization_store.py tests/integration/test_optimization_import.py -q`; expect failures before implementation.
- [ ] Implement normalized schema, uniqueness constraints, canonical semantic hashing, incremental legacy decoder, and transaction publication. Cache valid/invalid mask-mode outcomes under complete identities. Add explicit read-only corpus handling.
- [ ] Run those tests; expect pass. Use a generated repetitive legacy fixture to measure memory scaling without loading the production pool repeatedly.
- [ ] Import/audit the locked pool once after 22A passes. Record raw vs trusted edges, mask counts, custom-only/missing family counts, import time, peak memory, output size, and source digests. If any family loses all options, gate 22C on a documented integrity correction using existing families; do not quietly continue with missing coverage.
- [ ] Commit. Gate: complete trusted snapshot and resumable audited import, with measured budget compliance.

### 22C — Set-cover master and useful incumbent

Status: complete on `family-closure` at `f6b5e80`. The verified current-pool
minimum is 658. See the [stage evidence](../evidence/task-22/22c-master.md)
for the saved incumbent and bound passed to Stage 22D.

Files: create `src/dmd_optimizer/solve/mask_master.py`, `tests/unit/test_mask_master.py`; modify `solve/model.py` for versioned master outcomes. Evidence: `task-22/22c-master.md`.

Interfaces:

- `solve_master(snapshot, *, cap: int | None, time_limit_seconds: float, incumbent, stop) -> MasterResult`.
- `MasterResult`: selected physical IDs, reconstructed family assignments, count/bound, explicit restricted-pool scope, solver status, stop reason.

- [ ] Write tests for custom-only reduction, free unmasked assignment, shared normal/shape bitmap counted once, identical/subset column reduction preserving tiny brute-force optima, and archived dominated masks remaining available for proposal generation.
- [ ] Add a known optimum >64 fixture: diagnostic cap=None must retain an over-cap incumbent; capped solve may report restricted failure. Add a feasible <=64 fixture that succeeds with an incomplete frontier, and round-trip result statuses.
- [ ] Run `uv run --group test pytest tests/unit/test_mask_master.py -q`; expect missing-interface failures.
- [ ] Implement greedy coverage hint, redundant-mask removal, CP-SAT coverage model, stable assignment reconstruction, and current-pool bounds. Keep deterministic one-worker/fixed-seed settings. Avoid weighted option tie-break optimization.
- [ ] Run new tests plus existing solver tests; expect pass and agreement with brute-force tiny set cover. Benchmark current trusted snapshot once.
- [ ] Record a baseline incumbent/count or explicit unknown state. If <=64, advance directly to 22F; otherwise preserve incumbent for 22D. Commit.

### 22D — Targeted bounded proposals

Status: complete on `family-closure` at `1167575`. See the
[stage evidence](../evidence/task-22/22d-proposals.md) for the reproducible
preview, proposal cursor, and measured evaluation count.

Files: create `src/dmd_optimizer/masks/optimization_proposals.py`, `tests/unit/test_optimization_proposals.py`; integrate with `masks/expansion.py` without changing legacy reproduction behavior. Evidence: `task-22/22d-proposals.md`.

Interfaces:

- `next_proposals(snapshot, incumbent, cursor, *, limit: int, requirements: ProposalRequirements) -> ProposalBatch`.
- `ProposalBatch`: bitmap/mode, source masks/families, potential score, stream, next cursor, excluded-neighborhood statistics.

- [ ] Write tests where a tiny mask serving thousands of unmasked families ranks below a union serving two custom-only demands; verify family scarcity weights, stable ties, unique proposals, bounded enumeration before limit, and continuation without repeating completed work.
- [ ] Include a planted solution requiring a broad union and one requiring a triple union. Test all-hidden rejection, same-family exact-collision superset pruning, no pruning of other families, and no superset pruning from CRC-only or positive-variability failures.
- [ ] Run `uv run --group test pytest tests/unit/test_optimization_proposals.py -q`; expect missing-interface failures.
- [ ] Implement equal-share incumbent-replacement/demand streams, eligibility bitsets, lexicographic scores from the spec, bounded neighborhoods, accepted multi-union growth, and persisted identities. Use actual coverage after validation. Every generated mode has explicit required-ignore semantics.
- [ ] Run tests; expect pass. Compare proposed decisions against tiny exhaustive panels without requiring heuristic completeness. Record candidate count and enumeration work, then commit.

### 22E — Resumable controller and measured pilot

Status: complete on `family-closure` at `d96ad1b`. The bounded pilot
reduced the current-pool minimum from 658 to 619. See the
[stage evidence](../evidence/task-22/22e-pilot.md) for the checkpoint,
measured costs, and Stage 22F handoff.

Files: create `src/dmd_optimizer/solve/optimization_run.py`, `scripts/optimize_mask_cap.py`, `tests/integration/test_optimization_run.py`. Evidence: `task-22/22e-pilot.md`.

Interfaces:

- `RunConfig`: tranche size, solve time, campaign wall time, proposal/memory/disk budgets, stagnation limit, seed, validator/model versions.
- `optimize(store, config, stop) -> RunSummary`: incumbent, cursor, outcomes and measured phase costs.
- CLI: `--store`, `--resume`, `--tranche-size`, `--solve-seconds`, `--wall-seconds`, `--max-proposals`, `--memory-mib`, `--disk-mib`, `--stagnation-tranches`, `--report-dir`.

- [ ] Write fault-injection tests for crashes after validation/before commit and after commit/before solve, resumed versus uninterrupted completed decisions, identity mismatch, conflicting writer, corrupt checkpoint, budget exit before another tranche, and cancellation during a solve finding no solutions.
- [ ] Add outcome tests: feasible partial frontier succeeds; no-improvement stop is incomplete; restricted-pool failure and neighborhood exhaustion cannot become global infeasibility. Use deterministic mock clocks only for budget boundaries; run real solver/validator integration on tiny fixtures.
- [ ] Run `uv run --group test pytest tests/integration/test_optimization_run.py -q`; expect missing-interface failures.
- [ ] Implement controller, transactions, progress events, platform memory/disk accounting, and solver cancellation watchdog. Default to 4 proposals/tranche, 60 solve seconds, 1,800 campaign seconds, 64 new proposals, 2,048 MiB memory growth, 2,048 MiB store size, and 3 stagnant tranches.
- [ ] Run integration tests and the affected suite; expect pass. Run the full project suite before pilot and record any named failure. New campaign work must not hide prior failures.
- [ ] Execute a four-proposal locked-corpus pilot. Save timings, memory, bytes, cache-hit counts, trusted coverage gained, incumbent change, and estimated next-tranche cost. Gate further campaign work on budget compliance and evidence that the measured bottleneck is addressed. A pilot that gains nothing is a diagnostic result, not permission for blind budget escalation.
- [ ] Commit. The controller must report process state only from an observed live process.

### 22F — Campaign and independently verified deliverable

**Complete.** The final assignment uses 60 custom masks. The independent
verifier checked all 3,701 families against the locked `twst_405.txt` corpus
and returned `verified-feasible`. The [final run evidence](../evidence/task-22/pair-focused-continuation.md)
records the checkpoint and verified package. The
[visual report](../evidence/task-22/verified-masks.html) shows original DMD
frames with red and green overlays.

The [initial campaign](../evidence/task-22/22f-campaign.md) reached 553
masks. The [coverage-directed continuation](../evidence/task-22/coverage-directed-continuation.md)
reduced that count to 88. The final continuation reused those completed audits
and reached 60 after 20 new proposals. Its code is on `family-closure` at
`1159ca5`.

Files: create `scripts/verify_optimized_masks.py`, `tests/integration/test_optimized_solution.py`; extend `masks/spot_check.py` for selected-first report and original/overlay pairs. Save evidence and small HTML in `docs/superpowers/evidence/task-22/`; selected registry/mapping and store under `artifacts/task22/`.

Interfaces:

- `verify_selected(selection, families, corpus, profile) -> VerificationReport`, using 22A slow oracle and original scope rather than trusted search-cache outcomes.
- Selected export: versioned mask registry, per-family option/mode/reference mapping, provenance/digests, validation summary, reproduction command.

- [x] Test forged selections, family coverage, cap enforcement, corpus provenance, positive drift, unequal-byte CRC collisions, and physical-mask counting across modes.
- [x] Implement independent verification and atomic publication with failure witnesses.
- [x] Test the verifier and report. The final focused suite passed 48 tests. The full-suite editor registry failures are recorded in the final evidence.
- [x] Run bounded campaigns after the 22E pilot. Stop expansion at 60, then audit every selected family and option.
- [x] Review the code and record family and frame counts, no-option count, custom-only coverage, selected mask count, bound scope, input digests, timings, and peak resource use.
- [x] Commit task-owned code. Save the report, verified package, and reproduction commands in the project.

## Plan review

Interfaces align sequentially: validation outcomes -> trusted store -> coverage snapshot -> master incumbent -> bounded proposals -> controller -> independent verification. Each stage has a regression gate and produces reusable output. The first expensive pass is the single audited import at 22B; full optimization waits until the pilot. Normal/shape handling, CRC semantics, status scope, memory growth, storage normalization, and interruption are covered explicitly. No implementation or campaign ran during this review.
