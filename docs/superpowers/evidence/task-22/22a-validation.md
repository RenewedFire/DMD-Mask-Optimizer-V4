# Stage 22A validation evidence

## Result

Stage 22A establishes the audited mask-validation contract on the existing
`family-closure` worktree in commit `d57e486` (base `a467320`). The commit
includes the prior local union helper required by the candidate generator.
Other pending worktree changes remain separate. The production Task 21 pool remains a historical
input. Stage 22B owns its bounded import and audit, so this stage reports no
new locked-corpus option counts or 64-mask feasibility result.

- Validator version: `mask-validation-v1`. Scope binds the immutable
  revision, family digest, per-family domain digest, profile, geometry, and
  comparison mode. The outcome identifies the physical bitmap and records
  positive and negative counts, the reference CRC, and any witness by owner,
  domain index, pixel digest, and CRC.
- The indexed path computes compared bytes and CRC once per unique input for
  each bitmap/mode and retains foreign ownership. The independent slow path
  projects bytes directly and scans each family's full negative domain.
- Minimum generation, union expansion, and augmentation use the indexed
  path. The audit API takes one legacy bitmap/mode group at a time, checks
  the candidate metadata, and recomputes safety and counts from the frozen
  domains. Old negative counts are not accepted as evidence.
- The normal-mode golden fixture verified ordered retained-pixel CRCs
  `b52ee996` and `de0c37ff` against the existing oracle. Shape-mode tests
  verified zero/nonzero comparison and separate required-ignore positions.

## Regression evidence

Before the fix, the targeted run returned **6 failed, 7 passed**. Mask
generation admitted a planted unequal-byte CRC-32 collision, the validator
API was absent, and the persisted solve contract rejected both
`frontier-incomplete` and the solver's uncertified infeasibility result.

Final affected-suite command:

```powershell
uv run --group test pytest tests/unit/test_mask_validation.py tests/unit/test_candidates.py tests/unit/test_families.py tests/unit/test_solver.py tests/integration/test_solve_handoff.py tests/integration/test_oracle.py tests/integration/test_option_pool.py tests/integration/test_static_pipeline.py -q -rs --tb=short
```

**66 passed, 10 skipped.** The 10 skips require the optional native decoder
worker. The checked-in golden CRC comparison ran without a native launch.
The indexed validator agreed with the independent oracle across all 4,096
ordered pairs of binary 2×2 frames and mask combinations, plus grayscale,
multi-frame, duplicate-owner, audit identity, and real CRC-collision cases.
`git diff --check` passed.

## Implementation decisions

- A complete pool gets a persisted infeasibility claim only when a
  deterministic packing of families with pairwise disjoint mask choices
  proves the cap is too low. The reader reconstructs that bound. A
  solver-only infeasibility result without this certificate is saved as
  `unknown` with its reason. A partial pool can publish
  `frontier-incomplete` with no selected masks or bound.
- The prior equality-only fingerprint helper and its private test were
  replaced by behavioral CRC and exact-byte regressions. The legacy pool
  schema and option IDs are preserved for the 22B import.
- New validated options carry correct negative counts. A rejected edge
  includes a witness when an input demonstrated the failure. A structural
  rejection such as an all-hidden bitmap needs no frame witness.
- No dump import, Task 21 pool regeneration, or optimization campaign was
  run. The production corpus and family assignments were not modified.
