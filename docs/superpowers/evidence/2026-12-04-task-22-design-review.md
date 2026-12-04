# Task 22 design review — 2026-12-04

Scope: read-only inspection of the original Task 22 draft, existing family-closure worktree implementation, and saved Task 21 artifacts; followed by documentation revision. No optimizer process or expensive search was started. No implementation files or historical artifacts changed.

## Finding

The original three-step plan was insufficiently specified for execution. It omitted a usable over-cap incumbent, the exact proposal objective, normalized storage, resumability, campaign budgets, and an independent selected-set verifier. Code inspection also found bypassed CRC-only negative checks in augmentation, inconsistent result-status validation, and a hard-coded legacy generation-limit contract.

These findings are directly reproducible in:

- `.worktrees/family-closure/scripts/demand_shared_masks.py`: smallest-first seed/pair ranking.
- `.worktrees/family-closure/src/dmd_optimizer/masks/candidates.py`: augmentation calls expanded validation with empty negatives and then checks compared-byte equality only; negative counts are not filled there.
- `.worktrees/family-closure/src/dmd_optimizer/solve/cover.py`: hard cap before solving; incomplete status is emitted.
- `.worktrees/family-closure/src/dmd_optimizer/solve/model.py`: incomplete status absent from allowed result statuses.
- `.worktrees/family-closure/src/dmd_optimizer/masks/manifest.py`: accepted generation limits fixed at `(256,64)`.

These are code-review findings, not newly executed reproductions or proof that a particular displayed frame has an actual CRC collision. Task 22A requires failing regressions and an audit before trusted reuse.

## Corrected baseline interpretation

Saved cap report: 3,701 families = 2,862 with an unmasked option + 839 custom-only. The Task 21 evidence's opposite wording for the 2,862 count is corrected by addendum. The 1,529,914,799-byte pool makes repeated parse/serialize cycles a material concern. Counts remain historical until the revised validator audits them.

## Decisions

1. Six sequential stages (22A–22F) replace the vague three-step plan.
2. Audit CRC and mode semantics before trusting candidate coverage.
3. Solve only custom-only demand in the reduced coverage master, retaining every family in the final assignment and all foreign frames as negatives.
4. Use feasible <=64 as success without requiring optimality or complete frontier.
5. Treat heuristic exhaustion as incomplete for the full objective; restricted-pool bounds are explicitly scoped.
6. Save per-mask validation checkpoints and compact bitmaps once; no full pool rewrite per tranche.
7. Measure a four-proposal pilot before sustained expansion; all campaign budgets are explicit and configurable.
8. Preserve Task 17 semantics and the user's decision not to introduce a new score-region policy.

## Revised documents

- `docs/superpowers/specs/2026-12-04-task-22-mask-optimization-design.md`
- `docs/superpowers/plans/2026-12-04-task-22-mask-optimization.md`

Review method: author self-review of code and cross-check of spec/plan interfaces; no independent reviewer was used. Future implementation requires independent final review. Remaining empirical questions are explicitly assigned gates: audited baseline counts (22B), actual attainable mask count (22C onward), and pilot throughput/resource costs (22E). This review does not guarantee that the fixed corpus admits <=64 masks under the preserved family boundaries.
