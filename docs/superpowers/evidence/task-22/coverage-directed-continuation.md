# Task 22 coverage-directed continuation

## Diagnosis and experiment plan

The verified 553-mask checkpoint contained 68 completed validations.
Their accepted edges reached 219 of 839 custom-only families. The other
620 families were distributed across 549 active groups, all of them
entirely untouched by the new trusted edges. Of all 553 active groups, 512
were single-family groups. The two proposal streams reached nearly the
same families even though their seeds differed.

The original ranking put large incumbent groups and high-coverage seeds
first. It reset both stream offsets when the snapshot or assignment
changed. It had no cumulative exposure penalty, so a new snapshot could
send the search back to the same group of families. The prior production
run gained substantial coverage early, then spent many validations adding
more options to families already reached by its new masks.

Run a 16-proposal probe of the opt-in `underserved-v2` ranking, using a
copy of the verified 553-mask checkpoint. Inspect the first four tranches
for actual slots saved, first trusted alternatives, and rejected edges.
If measured progress supports the ranking, spend up to the remaining 48
proposals in the configured 64-new-proposal envelope. Otherwise change
the ranking before another tranche. Retain the immutable audited store,
all completed validations, the seen-mask set, and exact collision witnesses.

The revised ranking orders anchors by historical trusted gains and
validation attempts. It explores unions of required normal-mode pixels
from spatially compatible incumbent groups, including up to 32 groups,
and ranks additional demand proposals with a penalty for overlapping
targets within the same tranche. The validator still checks every
proposed option against the same frozen positive and negative scope.

## 16-proposal gate

The targeted suite passed 42 tests, including the change of policy on a
committed campaign, preserved identity and prior work, and rotation after
an unsuccessful validation. The first probe reused all 68 prior
validations and ran for 19.122 seconds including input loading.

| Measure | Probe result |
|---|---:|
| Verified current-pool minimum | 553 → 494 → 458 → 418 → 380 masks |
| Active mask slots eliminated | 173 |
| Previously unreached families with a new trusted option | 200 |
| Newly attempted families | 217 |
| Newly trusted edges / rejected edges | 1,181 / 528 |

This justified keeping the ranking for the remaining 48 proposals in
the 64-new-proposal envelope. The intermediate machine-readable summary
is at `artifacts/task22/coverage-directed/probe/run-summary.json`.

## Bounded continuation result

The remaining 48 proposals resumed at 380 masks and finished at **88**.
The two invocations together used the complete configured allowance of
64 new proposals. The search stopped with `budget-incomplete` and
`proposal-limit`. The deterministic coverage solver reported an optimum
of 88 on the expanded pool. The separate capped pass reported a
restricted-pool lower bound of 87. Neither statement extends to
unexplored bitmaps.

| Measure | Result |
|---|---:|
| Current-pool minimum before / after | 553 / 88 |
| Slots eliminated | 465 |
| Previously unreached families gaining a trusted option | 563 of 620 |
| Custom-only families receiving at least one option during this continuation | 778 of 839 |
| Custom-only families with trusted shared options in the full pool | 798 of 839 |
| New trusted options / rejected edges | 4,195 / 2,559 |
| Final trusted options / archived masks | 190,647 / 1,535 |
| Assigned families / no-option families | 3,701 / 0 |
| Total elapsed for both invocations, including both input loads | 56.112 s |
| Peak incremental working set / peak campaign bytes, final invocation | 378,822,656 / 17,031,712 |

All previous proposal results were reused from the saved lineage. The read-only
audited database and 553-mask parent checkpoint retained their file hashes.
The new SQLite checkpoint passed its integrity check. The saved assignment
was reopened and checked against the committed coverage snapshot. At 88,
there was no under-cap selection to submit to the independent final verifier.

## Remaining constraint and next experiment

The last two tranches reduced the current-pool minimum from 92 to 90 to 88.
Of the 88 selected masks, 42 currently serve one family each. In particular,
41 families have no available bitmap that also serves another custom-only
family. These 41 families require 41 separate slots in this pool, even
though each can choose between multiple private bitmaps. Their median
required-ignore footprint is 474 pixels, versus 106 for the other
custom-only families. Every one of the 41 had at least one exact collision
witness during this continuation. This points to a discrimination problem
for the remaining groups rather than a simple lack of trials.

The next bounded experiment should use the 88-mask assignment to prioritize
those private-only families and other singleton groups. Test narrow pair or
small-group unions of the required pixels first, retaining as many
discriminating pixels as possible. Reject a family/mode early when a known
exact-byte collision witness proves that the proposed superset still
collides. Judge the batch by newly shareable private-only families and
actual slots saved. Reaching 64 requires eliminating at least 24 of the
88 slots. Broadening blindly would mask more discriminating pixels and
would not address these recorded collisions.

## Saved artifacts

- Code: `37cf679` on `family-closure`.
- Checkpoint: `artifacts/task22/coverage-directed/campaign.sqlite3` (SHA-256
  `a28b7afb0e23db7d9f83420889de374cfea965a2ebd2f5cc75be142c2edfa5b8`).
- Latest assignment and metrics: `artifacts/task22/coverage-directed/campaign/run-summary.json`
  (SHA-256 `94a0ce5bf35e7c01162bbd37f9c7112f13a319713cd8d7c9de3fed273cbaffaf`).
- Solved snapshot digest: `d41d8b5c4e471e3664678ea26a1dd22ae804fec97485ecac2ec0c1ce1c1895fc`.
- [Current assignment visual report](coverage-directed-assignment.html).

To reproduce the measured trial, start from a copy of the verified
`22f-campaign/campaign.sqlite3` checkpoint. Use the same audited store,
family manifest, corpus, and baseline digest as the 22F invocation. Pass
`--campaign <copy>`, `--resume --proposal-policy underserved-v2
--max-proposals 16`, and a fresh report directory for the probe. Then
resume that same copy with `--max-proposals 48` and a separate report
directory. The existing continuation checkpoint already includes those
64 trials.
