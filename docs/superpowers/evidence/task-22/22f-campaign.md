# Stage 22F bounded campaign and verification

The verifier, selected-mask report, and bounded campaign are delivered on
`family-closure` at `6987bc9`. The campaign stopped at its allowance of
64 new proposals with a **553-custom-mask** assignment. Task 22's
**64-mask objective remains open**.

## Production result

| Measure | Result |
|---|---:|
| Stage 22C baseline / Stage 22E pilot / Stage 22F incumbent | 658 / 619 / 553 masks |
| Stage 22F reduction from the pilot | 66 masks |
| Reused pilot validations / new proposals / pending | 4 / 64 / 0 |
| New trusted options this invocation | 10,823 |
| All trusted options after pilot and campaign | 186,452 |
| Exact-byte rejects this invocation | 86 |
| Distinct custom-only families reached by the new options | 219 of 839 |
| Assigned families / families without a trusted option | 3,701 / 0 |
| Frozen corpus occurrences / unique frames | 14,443 / 10,301 |

The diagnostic solver proved a minimum of 553 for this expanded pool.
A fresh check confirmed 553 families with pairwise disjoint choices in
the unreduced columns, independently verifying the lower bound. The
saved assignment covers all frozen families. The cap check is
`restricted-pool-infeasible`; the campaign status is
`budget-incomplete` with reason `proposal-limit`. The bound applies to
the available pool, and the remaining mask space has not been exhausted.

The first 64 new proposals gave 10,823 edges but reached only 219
custom-only families. The 100 most frequently reached families accounted
for 6,231 of those edges. The 66-slot improvement is useful, but the
cohort concentration suggests changing proposal priority before another
run. A measurable follow-up would prioritize incumbent groups whose
families have not gained a new shared option in previous batches, then
compare distinct demand reached and slots saved per validated proposal.

## Resource measurements

| Measurement for this invocation | Result |
|---|---:|
| Input read and identity verification | 9.083 s |
| Proposal ranking | 6.220 s |
| Validation | 6.836 s |
| Solver calls | 7.284 s |
| Checkpoint writes | 4.635 s |
| Summary encoding | 0.008 s |
| Total through campaign summary preparation | 39.646 s |
| Peak working set / growth | 453,480,448 / 355,553,280 bytes |
| Campaign SQLite file / peak including journal | 10,833,920 / 10,850,848 bytes |

The source was the existing Stage 22B audited database, with the Stage 22E
campaign copied to a new checkpoint before resume. The audited database
and pilot hashes still matched their recorded values. No legacy pool
import or pilot validation was repeated.

## Independent verifier and visual report

The independent verifier checks physical bitmap identity, cap, exactly one
option per frozen family, the original corpus and profile identities,
positive invariance, and all foreign CRC matches. It recomputes comparisons
from the original domain pixels using the slow oracle with per-bitmap and
per-mode projection reuse. Successful export binds the verification to
the precise selection digest and publishes the bitmap registry, family
mapping, verification, visual report, and file checksums together.

The initial nine integration tests failed for the missing verifier.
The final affected suite passed **60 tests**. It covers a valid
shared-mode selection, the full cap check, forged bitmap and reference
metadata, stale inputs, missing assignments, positive drift, unequal-byte
CRC collision witnesses, atomic export, and the existing report and
pipeline regressions. The production assignment exceeds 64, so the
independent verifier's success path was exercised on fixtures and no
production success package was published.

[Current pool assignment](22f-assignments.html) contains eight sampled masks
from the saved assignment and 24 original/overlay frame pairs. The report
labels the over-cap assignment and collapses the family IDs below the
visuals.

## Artifacts and reproduction

- Campaign: `artifacts/task22/22f-campaign/campaign.sqlite3`
- Run summary: `artifacts/task22/22f-campaign/run-summary.json`
- Expanded snapshot digest: `8259a6d740f785c4a3b1c173b2752e63352cca34f7ce6ab499f166a5d0bd5bc0`
- Campaign SHA-256: `112994ad43fe7e243bf97954c9bdafb23cb781369c56e8bd136033735010c2fb`
- Run summary SHA-256: `4f8e0adeba664ba39e14ee1744ef5842d398fc1933c266e3052cdf2d833166c7`
- Visual report SHA-256: `5a0c73a627904b17ab1be298dcea81ce6bba266d5b6d7083e63446dee8b42641`
- Locked source SHA-256: `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`

For a reproduction, copy the completed pilot checkpoint to a new output
folder as `campaign.sqlite3`, then use that folder in place of
`artifacts/task22/22f-campaign` below. The existing 22F checkpoint has
already consumed the 64 proposals documented here.

```powershell
uv run --project .worktrees/family-closure --group test python .worktrees/family-closure/scripts/optimize_mask_cap.py --store artifacts/task22/22b-audit.sqlite3 --families artifacts/task21-demand-search-64/families.json --corpus artifacts/task19-family-closure-v1/corpus --report-dir artifacts/task22/22f-campaign --expected-snapshot-digest fa194b1d586f2d18b7850d44143328b87bd7fb675ad8ee288be8e58ff9892458 --resume --max-proposals 64
uv run --project .worktrees/family-closure --group test python .worktrees/family-closure/scripts/verify_optimized_masks.py --store artifacts/task22/22b-audit.sqlite3 --campaign artifacts/task22/22f-campaign/campaign.sqlite3 --run-summary artifacts/task22/22f-campaign/run-summary.json --families artifacts/task21-demand-search-64/families.json --corpus artifacts/task19-family-closure-v1/corpus --output artifacts/task22/22f-verified --html docs/superpowers/evidence/task-22/22f-assignments.html
```
