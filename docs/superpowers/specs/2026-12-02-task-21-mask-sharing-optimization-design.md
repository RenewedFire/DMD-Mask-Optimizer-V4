# Task 21 — Safe Shared-Mask Optimization Design

## Status

2026-12-07 amendment — the user approved region analysis and family consolidation
before the mask-generation boundary. During that bridge, IDs and membership may
change with complete source provenance. The resulting families freeze before
mask comparisons. The region-obligations design and execution evidence describe
this revised scope. The preservation rules below continue to govern mask search
after that freeze. Historical results remain tied to their original revision.

See `2026-12-07-task-21-region-obligations-design.md`.

Proposed design, based on the user-approved visual calibration recorded in
`docs/superpowers/evidence/task-21-family-calibration.md`. It supersedes the
field-family change proposed in
`2026-12-01-task-21-mask-cap-feasibility-design.md`; that earlier design must
not be executed or used as the basis for a regenerated pool.

## Approved scope change (2026-12-02)

The <=64 selected-mask solve is moved to Task 22, **Demand-Driven Mask
Optimization**. Task 21 is now the completed candidate-pool foundation:
preserve Task 17 recognition families, generate and validate wider shared-mask
candidates, regenerate the immutable-corpus pool, demonstrate zero no-option
families, and publish readable evidence. Task 21 does not claim a selected
<=64 solution or infeasibility. Those are Task 22 outcomes.

## Original intent retained as Task 22 input

Reach the fixed limit of at most 64 active custom masks without removing frames
from coloring or changing Task 17 recognition-family identity. Start with each
family's observed dynamic pixels, then safely widen and share masks across
retained families when direct static-corpus validation proves that the
unmasked/compared pixels still distinguish every incompatible input.

## Definitions

- **Task 17 family:** the existing immutable recognition unit: frames with the
  same static information and its observed dynamic variation. It retains its
  own frame domain, reference, and coloring assignments.
- **Minimum mask:** the bitmap that covers that family's observed
  `required_ignore` dynamic pixels. It is the initial candidate, not an upper
  bound on ignored pixels.
- **Shared mask:** one bitmap offered as a valid candidate option to two or
  more distinct Task 17 families. Sharing a bitmap never merges those families
  or removes any observed frame.
- **Mask expansion:** forming a broader candidate bitmap by OR-ing minimum
  masks from prospective sharing families. It may therefore cover pixels that
  are static for one participating family.
- **Sequence:** optional contextual evidence used only to prioritize candidate
  proposals. It is not a recognition family and does not prove a mask safe.

## Locked constraints

- Input remains only immutable `twst_405.txt`, SHA-256
  `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`.
- Do not launch or use any live source, editor, emulator, bridge, recorder, or
  watcher. Do not reconstruct or replace the TXT dump.
- Preserve Task 17 family inference and every corpus occurrence assignment.
- Preserve every frame as separately colorable; no universal or sequence-wide
  family collapse is permitted.
- The maximum number of selected custom masks remains 64.
- A candidate is valid only if every positive frame in each offered family
  matches under it and no incompatible observed frame matches under it. Native
  CRC and exact compared-byte checks remain mandatory.
- An all-hidden mask is invalid: a valid candidate must retain at least one
  compared pixel and must discriminate against every incompatible covered
  family.
- Any feasibility/optimality statement is limited to the generated candidate
  pool and this observed corpus; it does not claim executable-wide coverage.

## Policy decisions from calibration

1. Different score values and score placements on the same static display are
   one Task 17 family.
2. Castle and ship displays can remain different Task 17 families while using
   one shared HUD mask when validated.
3. A mask may cover a pixel static in one participating family if doing so is
   needed for sharing and remains collision-safe.
4. There is no geometric or percentage ceiling on mask breadth. The negative
   scope, not mask size, is the safety boundary.
5. Animation/sequence context may prioritize proposals but must never turn
   different recognition families into one family.

## Architecture

Task 21 becomes a candidate-pool expansion task, not a family-inference task.
The existing `FamilySet` is read unchanged. `masks.candidates` first produces
each minimum normal/shape candidate, then deterministically proposes wider
bitmaps by OR-ing distinct minimum-mask bitmaps. A proposed bitmap is offered
to every family for which it passes the complete existing positive and negative
validation; it does not need to respect that family's historical
`must_compare` complement, because the validation itself establishes whether
the remaining comparison pixels are sufficient.

The generator uses a bounded, auditable column-generation frontier rather than
attempting every subset of thousands of masks. It starts with distinct minimum
masks, proposes deterministic pair unions, accepts only fully validated options,
and uses unresolved/over-cap solver pressure to extend the frontier with unions
containing already accepted masks. Every limit, skipped proposal, rejection
witness, and whether the search is complete is recorded. The solver continues
to choose one option per unchanged Task 17 family and counts exact bitmap IDs.

## Candidate validity

For a target family `F` and proposed ignore bitmap `M`:

1. `M` must cover every `F.required_ignore` pixel.
2. `M` must leave at least one pixel compared.
3. Every frame in `F.domain_pixels` must have identical compared bytes to
   `F.reference_frame_id` under `M` (normal or shape mode as applicable).
4. No frame in any other Task 17 family may have those same compared bytes;
   equal CRC values without equal bytes remain rejection witnesses.

This deliberately replaces the earlier hard `must_compare` prohibition only
for **new expanded candidates**. Minimum candidates retain their existing
meaning. The broadening is admitted only through the full safety check above.

## Data and reporting

`OptionPool` receives a new algorithm version and records generation limits,
proposal counts, accepted expanded masks, skipped frontier work, and a precise
`search_complete` flag. The human-readable cap report must show:

- unchanged Task 17 family/frame counts;
- number of minimum and expanded candidate bitmaps;
- selected mask count versus 64;
- all rejected expansion categories with witness counts;
- solver status and bound scope;
- explicit observed-corpus-only wording.

## Acceptance criteria

- No code path changes `FamilySet` grouping, assignments, or family digest
  while generating broader masks.
- A test proves two distinct families can share a validated union mask.
- A test proves a union mask may cover static pixels in one family when safe.
- A test proves the same proposal is rejected with an exact collision witness
  when it erases the last discriminating pixels.
- A test proves all-hidden masks are rejected.
- A synthetic pool needing more than one minimum mask can be solved using a
  broader shared mask, while every source frame remains assigned to its
  original Task 17 family.
- Regenerated artifacts bind the locked dump hash and report the no-option
  count and 64-mask result without overstating coverage.

## Non-goals

- Semantic scene recognition or automatic sequence inference.
- Merging families because frames occur in the same animation.
- Coloring-frame reduction, reconstructed dumps, or editor export.
- A claim that an incomplete proposal frontier proves 64-mask infeasibility.
