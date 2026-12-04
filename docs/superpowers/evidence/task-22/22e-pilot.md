# Stage 22E resumable controller and pilot

## Verification before pilot

Seven initial tests failed for the missing controller/watchdog. The final
targeted command passed **52 tests** across optimization, import, coverage
solving, proposals, candidate generation, and mask validation.

The full project suite reported **282 passed, 27 skipped, 28 setup errors**.
All 28 errors were in the pre-existing editor-roundtrip registry probe
fixture because `compile.cmd` was unavailable in this worktree. This matches
the same environment errors observed in Stage 22B. The local static pilot
does not use that fixture.

Fault injection checked interruption before publishing a validation, after a
single validation commit, and before the next solve. Resuming at the same
total number of new validations produced the same cursor and incumbent.
Tests also covered mismatched inputs, corrupt checkpoint checksums,
conflicting writers, budget stops, and a real CP-SAT cancellation before any
solution. Proposal budgets reset per invocation, so a restarted pilot can
use a smaller allowance to end at the same total checkpoint.

## Production command

From the project root:

```powershell
uv run --project .worktrees/family-closure --group test python .worktrees/family-closure/scripts/optimize_mask_cap.py --store artifacts/task22/22b-audit.sqlite3 --families artifacts/task21-demand-search-64/families.json --corpus artifacts/task19-family-closure-v1/corpus --incumbent artifacts/task22/22c-master/diagnostic.json --report-dir artifacts/task22/22e-pilot --expected-snapshot-digest fa194b1d586f2d18b7850d44143328b87bd7fb675ad8ee288be8e58ff9892458 --max-proposals 4
```

The measured pilot is limited to four proposals. The campaign database
stores deltas and checkpoints separately from the audited store. The
default wall limit is 30 minutes, with 2 GiB each for incremental memory
and campaign-store disk use and a 60-second limit per solve.

## Production result

Stage 22E completed on `family-closure` at `d96ad1b`. The measured
pilot completed and checkpointed all four proposals. The best assignment
and proved minimum for the expanded pool are **619 custom masks**, down
**39** from 658. The cap check reports `restricted-pool-infeasible` with
a lower bound of 619 on this expanded pool. The campaign status is
`budget-incomplete` because it stopped at the four-proposal limit.

| Measure | Result |
|---|---:|
| Validated proposals / cached validations / unfinished | 4 / 0 / 0 |
| New trusted options / rejected options | 251 / 2 |
| Custom-only families with a trusted shared mask, before → after | 250 → 276 |
| Assigned families / no-option families | 3,701 / 0 |
| Input load and identity verification | 9.018 s |
| Proposal ranking / validation | 0.442 s / 0.837 s |
| Master and cap checks / checkpoint writes | 0.674 s / 0.335 s |
| Summary encoding | 0.006 s |
| Invocation measured before summary publication | 11.618 s |
| Peak working set / growth | 455,462,912 / 357,605,376 bytes |
| Campaign SQLite / peak including journal | 1,871,872 / 1,892,920 bytes |

The two rejected edges were exact compared-byte collisions in the same
proposal. The pilot added 102, 56, 78 and 15 trusted edges respectively.
These edges passed full observed negative-scope and positive validation
for their targeted families. A fresh read checked the SQLite integrity,
the checkpoint digest, the 251-edge difference, the complete assignment,
and the unchanged Stage 22B database hash.

The measured work after input loading was approximately 2.6 seconds.
That provides an initial estimate for another four-proposal tranche with
inputs already loaded, subject to different bitmap shapes, target counts
and solver work. A separate invocation also pays the input loading cost.
The Task 21 historical 64-proposal run took about 37 minutes and rewrote a
large legacy pool. The workloads differ in proposal count, candidate
targeting, and storage, so this is not a controlled speed comparison.

The pilot passes the resource and progress gate for Stage 22F. Resume
with `--resume` and a new bounded proposal allowance from this checkpoint.
The saved cursor and four completed validations are reused. No campaign
past the pilot was started in Stage 22E.

- Campaign: `artifacts/task22/22e-pilot/campaign.sqlite3`
- Run summary: `artifacts/task22/22e-pilot/run-summary.json`
- Expanded snapshot digest: `d1e6294cde7f488e7df36697cb48dd53890f739a3109f1b825ab87c63d27f1cf`
- Campaign SHA-256: `568bb90d2aa52b2e25cb816a14983251bdd4fc64ca63f6661cff8dac81bb5d20`
- Run summary SHA-256: `c9e591d65797bd36123453950d32d6202cd48b96c0dc2dd75f32c4b9d36e2628`
