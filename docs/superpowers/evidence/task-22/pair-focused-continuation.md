# Task 22 continuation from 88 masks

The unchanged parent checkpoint contains 132 completed proposals and an
88-mask current-pool optimum. Its assignment has 42 singleton mask groups.
The audited pool includes 41 custom-only families with no shared option.

## Bounded execution plan

1. Reuse the audited store and copy the saved 88-mask checkpoint to a new
   campaign so the measured parent remains reproducible.
2. Screen pairs and groups of three or four active masks by the union of
   their assigned families' required normal-mode ignore positions. Give
   priority to private-only families and singleton groups. Recover
   stronger same-family exact collision blockers from the frozen pixel
   differences in the recorded witnesses. Only full validation can add
   an option to the trusted pool.
3. Use the first 16 proposals as a measured gate. If the count or private
   coverage improves, continue with up to 48 further proposals within the
   configured 64-new allowance. If progress stalls, inspect failures and
   adjust before spending more.
4. At 64 or fewer masks, independently audit every assigned option and
   publish the selected set only after verification passes. At a budget
   stop, preserve the best assignment and document the remaining gaps.

The targeted suite passed 44 tests before the probe, including witness
ownership, exact-byte subset pruning, and required-only union construction.

The 16-proposal gate passed: 88 → 79 → 75 → 70 → 65 masks, 214 trusted
edges added. All 132 completed parent validations were reused. The probe
is saved in `artifacts/task22/pair-focused/probe/run-summary.json`.

The resumed run performed four further proposals and stopped at a
60-mask candidate, after 20 new proposals total. The combined continuation
added 261 trusted edges and rejected 21 exact-byte collisions. All 41
previously private-only families gained a shared option. The selected
assignment covers 3,701 families and uses only two singleton groups,
down from 42 at the parent checkpoint.

## Search evidence

| Measure | Result |
|---|---:|
| Selected slots eliminated | 28 |
| Formerly private-only families with a shared option | 41 of 41 |
| Custom-only families reached by new edges | 122 of 839 |
| Custom-only families with a shared option in the final pool | 839 of 839 |
| Custom-mask assignments / unmasked assignments | 839 / 2,862 |
| No-option families / pending proposals | 0 / 0 |
| Completed audit rows retained from the parent / added | 132 / 20 |
| Exact-byte rejections / distinct directed family pairs | 21 / 20 |
| Combined campaign wall time including both input loads | 48.208 s |
| Peak incremental working set across both invocations | 392,916,992 bytes |
| Peak campaign disk usage across both invocations | 17,613,344 bytes |

The 21 rejections are all equal-compared-byte collisions. Each outcome records
the rejected family, foreign family, domain index, and pixel digest. Matching
these witnesses against the frozen domain let the policy skip candidate
supersets for the affected family in normal mode. The independent audit still
checks every selected option. The final exact solve has a lower bound of 60 for
this saved candidate pool.

## Saved inputs and checkpoint

- Code commit `1159ca5` on `family-closure`.
- Audited store `artifacts/task22/22b-audit.sqlite3`, SHA-256
  `248688f80f31da861402f8a10f5a5ca79f53ad27faed331de124645c536281f7`.
- Audited baseline snapshot
  `fa194b1d586f2d18b7850d44143328b87bd7fb675ad8ee288be8e58ff9892458`.
- Parent checkpoint `artifacts/task22/coverage-directed/campaign.sqlite3`,
  SHA-256 `a28b7afb0e23db7d9f83420889de374cfea965a2ebd2f5cc75be142c2edfa5b8`.
- Resumable checkpoint `artifacts/task22/pair-focused/campaign.sqlite3`,
  SHA-256 `b8407ad2af174cf1e6678732d163d3adc5acfe06cb947c8131d6d1feff3bfa87`.
- Assignment and measured run summary
  `artifacts/task22/pair-focused/campaign/run-summary.json`, SHA-256
  `8930b652e7e9ce360831b99fcd009c87e0a815a210e0fcc3826bb271d2d549bd`.
- Solved snapshot digest
  `5deb0cb3ae6dea43aa1e8ad105ebe7be77e431c6c3d13659c8f03c82fcba4e7f`.
- Master result digest
  `a05e95209cbcabb419f23d32ecbbf49cdad68e9212136538674a1cb3a296bc69`.
- Locked source SHA-256
  `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`.
- Corpus revision
  `89a9cfd92f708b78be5e8d14feae3105058105b7af7a1606c16884c977e2b7c6`.
- Family manifest digest
  `23db3fdc80e64572e7f40257e65bcebdf2d36515b66c36a55e8fd682607b544f`.
- Locked profile SHA-256
  `d53fd3d94b3cff7d1633d32b730610c247de24a9601d8823e7a132274fe9abff`.
- Independently recomputed domain digest, matched against the audited store
  `c16c259a63d0751ed4e2375483ff382768a33a99cbd9b9a9d025e4b6461de3f7`.

The parent checkpoint and audited store retain their original file hashes.
The child checkpoint passes SQLite `quick_check`. All 132 completed parent
audit rows, including their proposal and outcome payloads, match the child
checkpoint byte for byte.

To reproduce the bounded search from the implementation worktree, use a
fresh report directory and a separate copy of the parent checkpoint.
`--resume` retains the completed audit rows in that copy. The controller
stops expansion at the 64-mask gate.

```powershell
$artifactRoot = '../../artifacts'
$task22Root = "$artifactRoot/task22"
$replayRoot = "$task22Root/pair-focused-replay"
New-Item -ItemType Directory -Path $replayRoot
Copy-Item -LiteralPath "$task22Root/coverage-directed/campaign.sqlite3" -Destination "$replayRoot/campaign.sqlite3"
$optimizerArgs = @(
    '--store', "$task22Root/22b-audit.sqlite3",
    '--families', "$artifactRoot/task21-demand-search-64/families.json",
    '--corpus', "$artifactRoot/task19-family-closure-v1/corpus",
    '--campaign', "$replayRoot/campaign.sqlite3",
    '--resume',
    '--proposal-policy', 'pair-focus-v3',
    '--expected-snapshot-digest', 'fa194b1d586f2d18b7850d44143328b87bd7fb675ad8ee288be8e58ff9892458'
)
uv run --group test python scripts/optimize_mask_cap.py @optimizerArgs --max-proposals 16 --report-dir "$replayRoot/probe"
uv run --group test python scripts/optimize_mask_cap.py @optimizerArgs --max-proposals 48 --report-dir "$replayRoot/campaign"
```

## Code verification

The focused regression suite passed all 48 tests for proposals, campaign
resume, independent verification, validation, and the master solver.

```powershell
uv run --group test pytest tests/unit/test_optimization_proposals.py tests/integration/test_optimization_run.py tests/integration/test_optimized_solution.py tests/unit/test_mask_validation.py tests/unit/test_mask_master.py -q --tb=short
```

The full suite recorded 306 passed, 32 skipped, and 18 failed. Every failure
is in `tests/integration/test_editor_roundtrip.py` (Windows registry probe
error `0xe06d7363`). The static optimizer and locked-corpus verification use
the read-only corpus path.

The code review found an empty required union that could be submitted as a
custom mask, and an output path that could accept a TXT or JSON filename as
the HTML report. Regression tests cover both fixes. The final CLI also
matches the independently recomputed domain digest to the audited store.
A separate read-only check confirmed that match for the inputs used in the
completed production audit.

## Independent verification passed

The verifier exited successfully after checking 62 bitmap-and-mode groups
and every selected option for the locked `twst_405.txt` corpus.
`verified-feasible` completes Task 22 with **60 custom masks**, four below
the cap. The run took about 17 minutes 51 seconds including input loading
and publication, within the 1,800-second audit limit.

| Verified measure | Count |
|---|---:|
| Families assigned and independently checked | 3,701 |
| Families without a valid assignment | 0 |
| Corpus occurrences | 14,443 |
| Unique corpus frames | 10,301 |
| Physical custom masks | 60 |
| Normal-mode assignments | 3,502 |
| Shape-mode assignments | 199 |

The verified registry, per-family assignment, audit result, and HTML are in
`artifacts/task22/pair-focused/verified/`. All four payload hashes matched
`manifest.json` after publication. Manifest SHA-256
`e70adf0aa9c9e2705109e6f81f0089eb7b7b035d07342c2f91115c5b8e1ae184`.
Selection digest
`0e855e55898223e73aacae0be1e70558b27750c2485726492fa174da1563dd8e`.

The [readable HTML report](verified-masks.html) matches the bundle copy.
It shows eight selected masks with 24 original DMD frame and overlay pairs.
Red marks pixels ignored by the mask. Green marks pixels used for comparison.

To repeat verification from the implementation worktree, use fresh output
paths. This command reuses the saved assignment and locked inputs.

```powershell
$artifactRoot = '../../artifacts'
$task22Root = "$artifactRoot/task22"
$selectionRoot = "$task22Root/pair-focused"
uv run --group test python scripts/verify_optimized_masks.py `
    --store "$task22Root/22b-audit.sqlite3" `
    --campaign "$selectionRoot/campaign.sqlite3" `
    --run-summary "$selectionRoot/campaign/run-summary.json" `
    --families "$artifactRoot/task21-demand-search-64/families.json" `
    --corpus "$artifactRoot/task19-family-closure-v1/corpus" `
    --output "$selectionRoot/verified-replay" `
    --html "$selectionRoot/verified-replay.html"
```
