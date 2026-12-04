# Task 22: mask optimization — reviewed design, revision 2

Status: reviewed design for implementation; supersedes the 2026-12-02 Task 22 draft. No optimization campaign is authorized or launched by this document review.

## Objective and fixed boundaries

Publish an independently verified assignment for every Task 17 family using at most 64 distinct custom mask bitmaps. Finding a feasible set is sufficient; proving the smallest possible set is optional and must not delay delivery. A partial frontier may produce a valid feasible set. It cannot establish global optimality or infeasibility.

Use only the existing immutable corpus for `twst_405.txt`, source SHA-256 `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`. Preserve family domains, references, assignments, and frame colorability. No live intake, reconstructed dump, timestamp changes, editor launch, or semantic score-region policy is introduced. Dynamic requirements retain their existing observed-domain meaning. A shared mask may cover additional static pixels provided validation passes. No geometric mask-size ceiling is introduced.

Task 21 remains administratively complete under its approved scope split. This review identifies implementation trust boundaries that Task 22 must verify before relying on its output; administrative completion does not certify every historical option against a new independent audit.

## Baseline and review findings

The saved Task 21 report records 3,701 families, 2,862 with an unmasked option, 839 custom-only families, 1,403 offered custom bitmap IDs, 151 shared cohorts, and zero no-option families. Its status is `frontier-incomplete`. The pool is 1,529,914,799 bytes. Pool digest: `5e079d43ccd5cdfd816b42fdae814fcc738a997e5d52f96ea7f09015b84aabc1`; family digest: `23db3fdc80e64572e7f40257e65bcebdf2d36515b66c36a55e8fd682607b544f`.

Code inspection found these material gaps:

| Finding | Consequence | Required response |
|---|---|---|
| `demand_shared_masks.py` ranks the smallest seeds and pair unions | High membership among already-unmasked families can consume the proposal budget | Rank by custom-only demand and incumbent mask reduction |
| `augment_with_shared_masks` passes an empty negative list, then checks exact compared-byte equality only | Unequal-byte CRC collisions are not checked; accepted negative counts remain zero | Independent oracle and complete CRC index before optimization |
| `cover.solve` enforces cap 64 before searching | No over-cap incumbent is available to guide proposals | Separate diagnostic minimum-cover solve from cap-feasibility solve |
| `validate_result` does not recognize `frontier-incomplete` | Status can be emitted but cannot round-trip through the result contract | Version and test statuses end to end |
| `manifest._validate` hard-codes generation limits `(256,64)` | Proposal budget metadata is confused with the product cap | Independent, versioned budget and cap fields |
| Bitmaps and witness pixels repeat across option records | Serialization, loading, and hashing become major costs | Normalized store and bounded output |
| Previous plan has no restart cursor, cache identity, or campaign budget | Interruption and repeated batches can repeat expensive work | Transactional checkpoints and explicit budgets |

The evidence sentence saying 2,862 families need custom masks was inverted. The authoritative cap report labels those families as having an unmasked option. Recompute counts after validation; do not hard-code these historical counts as audit outcomes.

## Chosen architecture and alternatives

Use a compact validated coverage store, an integer set-cover master, and bounded proposals guided by uncovered demand and incumbent replacements. This uses existing Python/OR-Tools and avoids a new LP dependency. Keep the independent oracle simple even if slower, and use it only for differential tests and final selected options.

Smallest-first pair enumeration is rejected as the primary strategy because it ignores mask-count reduction. Exhaustive enumeration of 4,096-bit masks is infeasible. Full branch-and-price could eventually prove stronger bounds, but exact pricing and certificates are a separate research lift; do not label the proposed heuristic as exact column generation. LP dual pricing is deferred until measured evidence shows it is needed.

## 22A: establish a trustworthy validation contract

For each `(family, bitmap, comparison mode)`, require valid geometry, binary bitmap, at least one compared pixel, coverage of applicable required-ignore pixels, equal compared bytes for all family positives, and rejection of every foreign-family input whose CRC equals the reference CRC. Record whether the rejection is equal bytes or unequal bytes with equal CRC. Use the existing locked native CRC/comparison semantics; confirm correspondence with the profile's existing parity fixtures before optimizing. Do not substitute a new CRC encoding.

Normal and shape modes have separate transformed pixel domains and required-ignore sets. Preserve validated baseline modes; initially generate new unions in normal mode only. Shape is not dropped or implicitly coerced. A bitmap shared between modes consumes one physical mask slot under the existing mask-ID convention; validation and cache entries remain mode-specific. Verify that convention against existing tests.

Build one index per proposed bitmap and mode over every unique observed/domain frame, including negatives from families with unmasked alternatives. Cache compared bytes and CRC once per frame. Group by CRC; use byte comparison to classify witnesses. A fingerprint can shortlist work but never decide acceptance. Reject positive drift before constructing unnecessary option records. Replace quadratic option-ID deduplication with sets.

The independent slow oracle enumerates positives and negatives directly. Differential tests must cover multi-frame domains, shape normalization, real CRC collisions with different bytes, duplicate pixels with different owners, all-hidden masks, and invalid identities. Audit every imported edge before it enters trusted coverage, grouped by bitmap/mode for efficiency. Keep historical artifacts unchanged. If audit loses coverage, report affected family IDs as an input-integrity issue; never weaken validation or silently alter families.

## 22B: normalized state and bounded memory

Use a new versioned SQLite optimizer store, separate from the immutable corpus. Store one packed bitmap per physical mask ID; one family table referencing immutable domain/frame IDs; one validated edge per `(family, mask, mode, validator version)`; and compact rejection records referencing witness frame/domain IDs rather than copying pixels. Derived indices may be built in memory; never create replacement per-frame dump JSON. Preserve provenance needed to resolve every witness in the original corpus/domain.

Validation-cache identity includes corpus revision, family/domain digest, profile digest, geometry, comparison mode, exact bitmap bytes, and validator version. A changed identity invalidates reuse. Semantic store digests use sorted canonical rows, not SQLite file bytes. Failed or partial validations never become trusted edges.

Import the 1.53 GB legacy pool once with bounded memory: use a streaming JSON reader only if already available, otherwise implement and test a schema-specific incremental decoder. Avoid materializing the full JSON plus dataclass copy plus digest copy. Record the reader choice and benchmark its peak memory. Verify the legacy semantic digest with an incremental canonical encoding equivalent to the existing digest; test equivalence on small fixtures.

Do not write a full legacy pool per tranche. Persist only completed validation deltas. Selected-output export contains each bitmap once, references from family mappings, checksums, and readable evidence. A legacy export is optional compatibility work, performed once only if a real consumer requires it.

## 22C: useful coverage and solver model

After auditing, let U be families without a trusted unmasked option. Keep a deterministic unmasked assignment for every family outside U. This reduction is valid because the current model has no capacity or cross-family assignment constraints beyond distinct mask count; encode that assumption in tests.

For each physical mask m, let C(m) be custom-only families having at least one trusted edge to m in any retained mode. Binary x(m) variables satisfy `sum(x(m) for m covering f) >= 1` for every f in U. Minimize `sum(x)`. Reconstruct exactly one valid option per family afterward, using stable option/mode/reference ordering. Count exact physical bitmap IDs once.

Solve a diagnostic model without cap 64 to obtain an over-cap incumbent and its family-to-mask allocation. Seed with deterministic greedy set cover (maximum newly covered U, then stable ID), remove redundant masks, and use that as a CP-SAT hint. Run a separate feasibility pass with `sum(x) <= 64`; stop at the first verified feasible assignment. Avoid the old huge weighted tie objective; deterministic reconstruction is enough. Use one worker and fixed seed for reproducibility, while acknowledging time limits can affect identical-run incumbents.

Within a master solve, collapse identical coverage columns and dominated subsets, retaining source IDs and deterministic representatives. This reduction concerns current feasibility/count only. Keep every archived bitmap available as a future proposal seed; a currently dominated mask can have different future union behavior. Compare the reduced master against brute-force cover on tiny fixtures.

Bounds from this master apply only to its current columns. A lower bound above 64 on the restricted pool is not a lower bound for all discoverable masks. Adding columns can lower the optimum. Report the scope with every bound.

## 22D: targeted proposals and safe pruning

No new mask is chosen solely for having fewer ignored pixels or more total family memberships. Use two deterministic proposal streams:

1. Incumbent replacement: union masks serving distinct groups of U; begin with groups that give the largest possible reduction in active slots. Grow accepted unions into multi-mask unions so useful triples are reachable.
2. Demand coverage: prioritize poorly served U families by fewest trusted covering masks, then test unions of their required masks with promising accepted masks. Rank by weighted newly covered demand; weight each family as `1 / max(1, current covering-mask count)`.

For speculative unions, compute cheap upper-bound eligibility first: a normal-mode family can only be covered if its required-ignore bitmap is a subset of the proposal. This is potential coverage, never validated coverage. Queue score is lexicographic: potential incumbent replacement gain, weighted demand, demanded-family count, stable bitmap ID. After validation, rank accepted columns by actual coverage/reduction. Total membership outside U is explanatory metadata only. Sample half a tranche from each stream, carry over spare slots, deduplicate by identity, and persist seen/rejected proposals. Do not materialize all pairs before truncation; use bounded candidate neighborhoods and a heap with recorded excluded work.

Exact compared-byte collision witnesses permit family-specific superset pruning: masking additional pixels cannot restore a difference already erased for that same family/mode. Such a mask may still serve other families. CRC-only collision rejection is not monotone under mask expansion; never use it to prune supersets. Positive-variability rejection can become valid after adding pixels and also cannot prune supersets. All-hidden rejection is terminal. Test each rule independently.

A union-only frontier is a declared heuristic restriction. Under exact-byte discrimination, union of required regions has useful minimality properties, but CRC-only collisions and mode choices prevent claiming that union enumeration covers every safe bitmap. Exhausting pairs, a neighborhood, or all seed unions does not prove the 64-mask objective impossible.

## 22E: campaign, checkpoints, and cost gates

Stages execute in order: audit/import; current-pool solve; targeted pilot; measured campaign; selected-result verification. If the existing trusted pool already yields <=64, skip expansion.

Initial configurable defaults: one active validation worker, four proposals per tranche, 60 seconds per diagnostic/master solve, 1,800 seconds campaign wall time, 64 new unique proposals per invocation, and stop after three completed tranches with no improvement in best mask count or demanded-family coverage. These are bounded starting values, not feasibility assumptions. Record all values and stop at the first budget reached. An imported over-cap incumbent is progress even when there is no <=64 result.

Enforce memory and disk budgets through platform-aware sampling and projected-write admission. Start with a 2 GiB incremental working-set budget and 2 GiB optimizer-store budget; immutable inputs are excluded. If the loaded domain/index alone exceeds memory budget, stop with measurements and a partitioning recommendation. Do not automatically enlarge budgets or repeat an unsuccessful expensive run. Check cancellation between frames/mask groups and during solving with a functioning watchdog; a solution-only callback is insufficient for a solver that finds no solutions.

Commit checkpoints after each completed mask validation and master solve. A transaction records identity, stable proposal cursor, completed outcomes, incumbent assignment, solver status, elapsed timings, peak memory, and byte counts. On resume, verify identity; return unfinished leases to pending, never trust half-written edges. A second writer must fail cleanly. Store logical progress cursors, not an attempt to serialize CP-SAT internal state. Incumbent hints are reloaded on restart. Crash/resume must preserve candidate decisions and avoid repeating completed full-corpus validations.

Before scaling beyond a four-proposal pilot, publish phase timings (import, validation, solve, serialization), peak memory, new trusted coverage, and incumbent-mask change. Compare with the historical approximately 37-minute 64-proposal run, while documenting different workloads. No speedup claim without measured comparable results. If serialization or validation dominates, optimize that measured bottleneck before increasing proposal count.

## 22F: independent selected-set audit and readable result

Revalidate every selected option through the independent oracle against every original positive/domain input and all foreign-family negatives, with mode and native CRC semantics. Validate each physical mask ID from bytes; verify exactly one assignment per frozen family, <=64 distinct custom IDs, zero missing assignments, unchanged family/revision/profile digests, and unchanged corpus counts. Cache results from the search cannot substitute for this audit. Any failure invalidates publication and preserves diagnostic witnesses.

Publish a compact selected-mask registry, per-family mapping, run manifest, verification summary, and visual HTML using existing DMD overlays. Show selected masks first, with custom-only coverage, actual assigned families, ignored/compared counts, and original/overlaid frame pairs. Keep IDs collapsed. Include up to three examples per sampled mask and at least two positive variants where available to make invariance inspectable. Candidate samples and selected solutions must have different labels. Put small self-contained reports and evidence under `docs/superpowers/evidence/task-22/` so they are tracked; large stores stay in ignored `artifacts/` with checksums and reproduction commands.

## Outcomes and acceptance

- `verified-feasible`: independent audit passed and selected custom-mask count <=64. Success does not require complete frontier or optimality proof.
- `budget-incomplete`, `stagnation-incomplete`, `cancelled`, or `solver-unknown`: save best incumbent and cursor; Task 22 success remains unmet.
- `restricted-pool-infeasible`: a named restricted master cannot meet 64; continue proposal search if budget remains. Never present as corpus-wide impossibility.
- A general infeasibility result requires a separate complete search/certificate over the allowed bitmap and mode space. This design does not promise that certificate. Declared heuristic-frontier exhaustion is incomplete for the product objective.

Unit/integration proof must precede the expensive campaign. Synthetic planted cases must require a broad shared mask, a triple union, a multi-frame family, a shape-only option, and a rejected CRC collision. Exhaustive tiny panels provide differential truth for validation and coverage; heuristic search need not solve every panel, but it must never certify a false solution or infeasibility. Complete independent review of code and evidence before final Task 22 success is recorded.
