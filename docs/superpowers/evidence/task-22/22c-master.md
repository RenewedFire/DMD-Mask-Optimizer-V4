# Stage 22C coverage solver

Stage 22C completed on `family-closure` in commit `f6b5e80`.
The current audited pool requires **658 custom masks**. The saved
assignment uses 658 and covers every family, and a separately verified
lower bound proves that the same pool cannot do better. The result
applies to the Stage 22B candidate pool. Stage 22D can add shared masks
that change this bound.

| Measure | Result |
|---|---:|
| Audited candidate options | 175,378 |
| Assigned families | 3,701 |
| Assigned without a custom mask | 2,862 |
| Assigned with a custom mask | 839 |
| Families without a trusted option | 0 |
| Physical custom mask IDs in the archive | 1,403 |
| IDs that cover at least one custom-only family | 1,215 |
| Columns retained after equivalent/subset reduction | 672 |
| Selected custom masks | 658 |
| Selected masks assigned to one family / multiple families | 589 / 69 |
| Largest group assigned to one mask | 25 families |

The solver reduced equivalent and subset coverage for the solve while
keeping the original identifiers and bitmap archive available for proposal
generation. In the uncapped pass, CP-SAT proved the 658-mask minimum.
The cap pass proved that the current pool cannot meet 64 by identifying
658 families whose mask choices are pairwise disjoint. A fresh read
reconstructed the bound and checked that those families have disjoint
choices in the original, unreduced pool as well. It also validated every
saved family assignment and confirmed the Stage 22B database file still
has its recorded SHA-256.

With a 60-second limit per solve, reading the snapshot took 7.160 seconds.
The uncapped solve took 0.873 seconds, and the cap proof took 0.185 seconds.
Times include construction of each coverage model. The cap check used
the disjoint-family bound and did not need to search.

## Verification and handoff

The initial five tests failed for the expected missing solver interface.
The final targeted unit and integration suite passed **43 tests**, including
exhaustive small set-cover comparisons, free options, shared bitmap IDs
across modes, a known 65-mask optimum, time-limit behavior, and reopening
the stored results. The benchmark command was run once against the audited
store. No candidate-generation run was started.

```powershell
uv run --project .worktrees/family-closure --group test python .worktrees/family-closure/scripts/solve_mask_master.py --store artifacts/task22/22b-audit.sqlite3 --output artifacts/task22/22c-master --cap 64 --seconds 60 --expected-snapshot-digest fa194b1d586f2d18b7850d44143328b87bd7fb675ad8ee288be8e58ff9892458
```

- Stage 22D input: `artifacts/task22/22c-master/diagnostic.json`. The assignment includes the family ID, physical bitmap ID, comparison mode, and option ID, allowing later stages to target groups served by distinct masks.
- Cap check: `artifacts/task22/22c-master/capped.json`.
- Run metrics: `artifacts/task22/22c-master/summary.json`.
- Snapshot digest: `fa194b1d586f2d18b7850d44143328b87bd7fb675ad8ee288be8e58ff9892458`.
- File SHA-256, diagnostic: `5414c2228b2e47a267ce9c3474200d10cd44a786ee8aa666b51cf1aaf6fcc5ef`.
- File SHA-256, capped: `d768f64ba96e89de623b67d4fff5020deb0aace27c4341327563f6be80223c5c`.
- File SHA-256, summary: `605a26e381adf3b672ad5899f5cf72c30825ce3e8b4cf79c4e93e21b929896e8`.
