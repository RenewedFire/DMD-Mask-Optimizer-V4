# Stage 22D targeted mask proposals

Stage 22D is complete on `family-closure` at `1167575`. It produces
bounded candidate batches for Stage 22E. The verified Stage 22C baseline
still stands at 658 selected masks in the current audited pool.

## How proposals are chosen

- The replacement stream tests unions from groups already using different
  active masks. In addition to pairs, it evaluates spans of 4, 8, and 16
  groups so it can propose substantial consolidation in one round.
- The demand stream starts with families that have few trusted choices and
  unions their required pixels with accepted mask seeds. Accepted unions
  remain available as seeds in later rounds. A previously seen physical
  bitmap can be proposed if it has additional unaudited targets.
- A proposal's score considers complete incumbent groups it could cover,
  then the scarcity of the new custom-only families it could serve.
  Families with an unmasked option contribute no demand. A bounded window
  evaluates at most 16 trials per requested output slot, then selects
  alternately from the two streams and uses spare slots from either.
- A chosen mask still requires all positives and foreign negatives to be
  checked under the locked validator. The preview and its ranks are
  estimates based on required-pixel eligibility. The actual ranking uses
  audited coverage. For a bitmap that already has trusted edges, it tests
  additional families and keeps its existing trusted coverage.

The proposal API takes the immutable family requirements separately because
the audited coverage snapshot does not duplicate required-ignore pixels.
The production preview checks the family, revision, and profile against the
snapshot before building those requirements. The cursor binds the search
and validator versions and frozen scope, tracks both stream offsets, and
keeps previously scheduled IDs across snapshot changes. An exact collision
stores one bitmap with the affected family IDs. It prunes only those families
under supersets in the same mode. CRC-only and positive-variability failures
do not cause superset pruning. New proposal validation uses normal mode.

Window slots that lose on rank and combinations outside the declared
neighborhood are recorded as omitted work. Exhausting these windows cannot
establish that the 64-mask objective is infeasible.

## Tests and production preview

The first four tests failed for the missing proposal API. The regression
for expanding the coverage of a known bitmap also failed before its fix.
The final affected suite passed **55 tests**. Tests include scarcity weights,
stable order, no repeats across resumed windows, existing-mask coverage,
synthetic broad and triple unions, bounded enumeration, and comparison
against the independent checker on binary 2×2 panels.

The production preview read the immutable audited store in 7.316 seconds
and ranked four candidates in 0.340 seconds. It examined 64 trials in the
current windows, omitted 4 for insufficient demand and 56 by rank, and
left 13,825 unexamined trials inside its declared neighborhoods. Another
1,223,598 pair or demand/seed combinations were outside those neighborhoods.
The SQLite file SHA-256 still matches Stage 22B.

| Stream | Ignored pixels | Potentially covered custom-only families | Potential active slots saved |
|---|---:|---:|---:|
| Replacement | 930 | 102 | 21 |
| Demand | 1,990 | 58 | 20 |
| Replacement | 934 | 78 | 21 |
| Demand | 137 | 15 | 6 |

These four estimates are for individual masks. Their target families can
overlap, so the potential slot savings cannot be added. Stage 22E owns
validation of its production pilot and recording actual incumbent change.
The preview cursor marks the displayed masks as scheduled. Start the pilot
from a fresh cursor or validate the saved preview entries explicitly.
Advance the campaign checkpoint only when the corresponding validation
work is durably accounted for.

- Preview: `artifacts/task22/22d-proposals/preview.json`
- Preview SHA-256: `62a9a0dfaa1cc0c716e4dd04f4932a75a3d0c8d7cae825005d15ecacb21e8c35`
- Audited snapshot: `fa194b1d586f2d18b7850d44143328b87bd7fb675ad8ee288be8e58ff9892458`
- Baseline assignment digest: `53a395fb3694c251dbc001bf2c20d378b191b2e6ecd888f276fd0a50f2bc60e4`

```powershell
uv run --project .worktrees/family-closure --group test python .worktrees/family-closure/scripts/preview_mask_proposals.py --store artifacts/task22/22b-audit.sqlite3 --families artifacts/task21-demand-search-64/families.json --corpus artifacts/task19-family-closure-v1/corpus --incumbent artifacts/task22/22c-master/diagnostic.json --output artifacts/task22/22d-proposals/preview.json --limit 4
```
