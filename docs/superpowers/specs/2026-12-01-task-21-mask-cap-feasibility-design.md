# Task 21 — Mask-Cap Feasibility Design

## Intent

Use the existing immutable `twst_405.txt` corpus to infer one observed dynamic
field family when frames have the same layout outside a bounded changing region,
then determine exactly how much mask sharing the resulting contract permits.
Present the result in a human-readable report. This is a logic-refinement task;
it does not claim that the one-dump corpus represents final executable coverage.

## Fixed constraints

- Source remains `twst_405.txt`, SHA-256
  `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`.
- The active custom-mask cap remains 64.
- Every family’s inferred `required_ignore` positions must be masked.
- Every family’s `must_compare` positions must remain compared.
- No live source, editor, emulator, bridge, recorder, watcher, new dump, or
  replacement dump is permitted.

## Key finding

For normal comparison, the current family policy partitions every pixel into
either `required_ignore` or `must_compare`. A candidate mask for a family must
include all required-ignore positions and none of its must-compare positions.
Consequently, a single normal mask can serve two families only when their
permitted ignored regions are identical. A union of different family masks
would mask at least one mandatory identifying pixel and is not a valid
candidate under the present policy.

The missing step is earlier: two instances of the same display whose score or
status field differs can remain separate exact families when their changed
pixel count exceeds the global-layout hamming threshold. They should first be
joined as one observed field family. Its dynamic mask then consists only of
the pixels observed to vary; all other pixels remain mandatory comparison.

The current generator already deduplicates equal bitmaps by mask ID. It cannot
safely manufacture broader normal shared masks without a separately approved
change to the `must_compare` policy.

## Goals

1. Join field variants that are identical outside one bounded dynamic window.
2. Make the 64-mask feasibility result explainable without opening JSON.
3. Identify existing exact shared-mask cohorts, custom-only families, and
   unmasked families in the regenerated pool.
4. Prove that a proposed mask is shareable under the current policy only when
   every eligible family offers that exact validated bitmap and comparison mode.
5. Preserve current collision, CRC, and family-domain validation rules.

## Non-goals

- Do not increase the 64-mask cap.
- Do not mask any pixel that does not actually vary in the accepted observed
  field-family domain.
- Do not create mask unions across different dynamic regions.
- Do not claim a final executable solution from one dump.

## Approaches considered

### A. Infer bounded observed field families, then analyze exact sharing (selected)

Extend global layout inference: accept a pair when all differences fall inside
one dynamic-field bounding rectangle of at most 512 pixels (one eighth of the
128×32 panel), and raw or binary values outside that rectangle are identical.
The accepted family masks only actual observed variation, not the full
rectangle. Then regenerate candidates, group exact bitmap/mode identities into
cohorts, and run the solver at the fixed 64 cap.

### B. Generate union masks

Rejected under the current contract. A union normally masks another family’s
mandatory pixels, making it invalid before collision testing.

### C. Relax mandatory comparison after negative-scope validation

Deferred. This could create additional safe sharing only after a new,
explicitly approved family-policy revision. It changes what defines family
identity and cannot be smuggled into candidate generation.

## Design

Extend global family inference with a deterministic bounded-field predicate.
The predicate is a proposal filter only: the normal candidate checker still
tests every accepted field family against the complete static negative scope.
It must preserve the existing small-hamming and shape grouping behavior.

Create a pure cap-analysis module over the regenerated `OptionPool` and
`FamilySet`. It will return deterministic counts and exact mask cohorts,
distinguish unmasked from custom-only families, and identify custom mask IDs
already shared by more than one family. It will not propose an unvalidated
bitmap.

Add a CLI that reads manifests, invokes the existing solver at the pinned cap,
and writes both machine-readable JSON and a compact HTML report. The HTML will
state the observed-corpus limitation, the solver outcome, the mask cap, and the
exact-sharing findings in plain language. It will link to source manifests for
technical drill-down but will not require JSON reading.

## Acceptance criteria

- Analysis never treats different `ignore` bytes or shape modes as one shared
  mask.
- A family with an unmasked option is not reported as custom-only.
- A score/status-like pair outside the ordinary hamming threshold joins only
  when all changes fit one bounded field window; a second differing region
  prevents the join.
- The report records the fixed cap, solver status, custom-only count, exact
  shared-mask cohort count, and current-pool feasibility.
- Task 19 manifests remain unchanged.
- The output makes no broader coverage or relaxed-policy claim.
