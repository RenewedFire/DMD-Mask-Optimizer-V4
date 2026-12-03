# Task 21 family-grouping calibration

This record captures user rulings before the Task 21 grouping logic is redesigned.
All examples are conceptual; the locked `twst_405.txt` corpus remains the only
analysis input.

## Terminology boundary

Task 17's **family** remains its existing technical verification unit: a
recurring near-identical global layout with an observed dynamic-pixel domain,
an exact fallback policy, and one candidate-option assignment in the solver.
The examples below explore a separate, not-yet-designed concept: a proposed
**mask-sharing group** (also called a logical animation/sequence group in
conversation). It may retain all individual frames while proposing one mask for
reuse across them. It does not alter Task 17 family identity, discard frames,
or itself prove a mask valid. Any future link between the two layers requires a
separate approved design and negative-scope validation.

## Proposed staged mask-feasibility model (user clarification)

1. A Task 17 family is inferred from the static information of a frame/layout.
   Its initial mask covers only observed dynamic information.
2. A logical sequence (for example, castle and ship attack frames) is separate
   context. It may use multiple masks across its retained individual frames;
   it is not a universal family collapse.
3. Initial exact dynamic masks can exceed the fixed 64-mask budget. A later
   optimizer may propose progressively broader shared masks so that fewer
   pixels remain compared/unmasked, but only where each proposed mask remains
   collision-safe against the complete applicable negative scope.

In other words, mask expansion is an optimization search constrained by
recognition safety; it is not permission to mask arbitrary static information.

## Calibration 7 — distinct families may share one safe mask

A castle family and ship family have identical score/status regions in the same
locations while their unmasked scene pixels remain clearly distinct. The user
ruled that they **can use the same mask**.

Interpretation: Task 17 families remain distinct and frames remain separately
colorable. The optimizer may count an exact validated mask bitmap once across
different families when the complete negative-scope validation proves that the
remaining compared pixels retain recognition discrimination.

## Calibration 8 — safe union of dynamic fields may cover static pixels

One family has only a top score field dynamic; another has that score plus a
lower-right bonus field dynamic. The user ruled that one broader shared mask
covering both fields **may be used**, including over the first family's
lower-right static background.

Interpretation: the optimizer may safely expand a mask beyond a particular
family's observed dynamic pixels in order to share one bitmap. The acceptance
criterion is collision safety against the applicable negative scope, not whether
every covered pixel was dynamic in every participating family.

## Calibration 9 — mask expansion may be very broad

A proposed shared mask covered almost the whole panel, leaving only a few
compared pixels from each distinct family. The user ruled that the optimizer
**may expand this far if it aids reaching the 64-mask limit**.

Interpretation: there is no fixed geometric or percentage limit on a proposed
mask's breadth. The hard boundary is complete collision safety: the remaining
unmasked pixels must distinguish every incompatible covered family/frame. An
all-hidden mask, or any mask that creates a collision, remains invalid.

## Calibration outcome

Task 17 family inference stays unchanged: it groups frames with the same static
information and observed dynamic variation. A new mask-sharing optimization
layer may propose and validate masks across those retained families, starting
from exact observed dynamic masks and expanding them as needed to reach the
fixed 64-mask cap. This layer does not merge or remove frames.
This proposed direction conflicts with Task 21's earlier "no union masks"
non-goal and therefore requires a revised, explicitly approved Task 21 design
before implementation.

## Calibration 1 — score location may move

Two frames show the same castle, mountains, and bottom-third ground area. One
has a top-left score and the other a top-right score. The user ruled: **one
family**.

Interpretation: a family may contain multiple, disjoint dynamic score/status
regions. Static scene agreement—not score location—is the basis for membership.

## Calibration 2 — common HUD/ground does not define a scene

Two frames share a score box and a large bottom-third platform, but their main
art is a castle scene versus a sailing-ship scene. The user ruled: **two
families**.

Interpretation: a shared HUD or reusable bottom band alone is insufficient.
The main scene identity must remain coherent across the proposed family.

## Calibration 3 — animation and mask choice are separate

Two frames show the same castle scene. One has a closed gate; the other has an
open gate and a cannonball/explosion beside it. The user ruled: **one family**,
while noting that the frames may require **different masks**.

Interpretation: family membership captures the logical scene and is not proof
that one common mask safely serves every member. Candidate generation must allow
per-frame or per-subset mask alternatives within one family, subject to the
global 64 shared-custom-mask limit.

## Calibration 4 — flash transition remains in the family

A normal castle frame and a near-full-frame flash over the same castle sequence
were presented. The user ruled: **one family, different mask**.

Interpretation: lack of a large visible static anchor in one observed frame does
not itself create a new family when the frame is an animation/transition within
the known logical sequence. Mask selection may be frame-specific.

## Calibration 5 — camera pan reuses one mask

Two frames show a horizontally panned view of the same castle scene. Pixels in
the scene move coordinates, while the score UI remains stable. The user ruled:
**one family, same mask**.

Interpretation: a mask represents dynamic/changing information, not every pixel
that moves through an animation or camera pan. Fixed-coordinate agreement is
therefore not a required family-membership condition.

## Calibration 6 — families share masks; they do not remove frames

A wide exterior castle view and a close-up gate view may be frames of one
animation. The user ruled that they could be **one family using the same mask**
for the yellow dynamic region.

Interpretation: the optimizer must retain every observed frame for coloring.
Family grouping exists to avoid separately creating masks for every permutation
of dynamic information, not to reduce the number of frames to color or to turn
all family members into one representative image.
