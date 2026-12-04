# Stage 22B compact import and audit

## Inputs and verification

- Legacy pool: `artifacts/task21-demand-search-64/options.json`
- Expected legacy semantic SHA-256: `5e079d43ccd5cdfd816b42fdae814fcc738a997e5d52f96ea7f09015b84aabc1`
- Read-only corpus: `artifacts/task19-family-closure-v1/corpus`, captured from
  `twst_405.txt` with SHA-256 `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`
- Outputs: `artifacts/task22/22b-audit.sqlite3` and
  `artifacts/task22/22b-import-summary.json`

The schema-specific reader uses the standard library and bounds the size of
each decoded JSON value. It canonically re-encodes each row and incrementally
hashes the original v1 semantic fields, including historical rejections.
Legacy rejections are counted by reason. Rejections found during the new
audit store references to the frozen domain and its witness CRC.

The schema stores 128×32 bitmaps as 512-byte blobs, one per physical ID.
Normal and shape comparisons have separate audit groups. Coverage becomes
available only after the last group is committed. The source admission
transaction must finish before audit begins. If interrupted during initial
admission the reader restarts that pass. Later interruptions can repeat an
unfinished audit group but reuse all committed groups. Reuse checks the
immutable source file identity, expected semantic digest, validator version,
family and profile identities, revision, and geometry. Proposal and solver
checkpoints belong to their consuming stages.

## Synthetic run

The initial integration run failed all three tests because the Stage 22B
interfaces were absent. The first affected suite passed **41 tests**.
The incremental reader used 486,633 peak traced bytes on 1,068,386 input
bytes and 485,185 peak traced bytes on 34,177,378 input bytes. These are
Python allocation peaks for the streaming parser fixture, not whole-process
working-set measurements. Tests also covered digest rollback, recovery
after interrupted publication, stale identity, mode separation, and witness
resolution.

The final targeted suite (import, store, validator, candidates, manifests,
and static pipeline) passed **54 tests** after adding the bulk projection
regressions. The broader unit/integration run returned **254 passed,
23 skipped, 28 setup errors**. All 28 were in
`tests/integration/test_editor_roundtrip.py` at the shared registry probe
fixture because `compile.cmd` was unavailable in the worktree. No native
editor was launched to address them.

## Measured audit optimization

Profiling one completed corpus group with 588 ignored pixels and 10,301
domain inputs attributed about 0.99 seconds of the 1.017-second audit to
the indexed projection loop. On the same group the scalar and bulk paths
returned identical outcomes. Scalar took 1.001 seconds, bulk 0.436 seconds
with a cold matrix, and bulk 0.262 seconds with a warm matrix. This is one
interleaved bitmap measurement, so it does not establish a full-audit
speedup. The bulk implementation uses NumPy already installed with
OR-Tools. Sparse masks use retained byte slices, and the scalar fallback
continues to work without NumPy. Mode-specific synthetic tests compared
both implementations with the independent oracle.

The active first pass was interrupted after admission and the new process
reused **273 committed groups** out of 1,406. It did not reread the
1.53 GB legacy pool. The final summary measures its resumed invocation,
so `import_seconds` is preparation and identity checking on resume. It
does not include the initial legacy streaming pass.

## Production command

Run from the project root with the existing worktree environment:

```powershell
uv run --project .worktrees/family-closure --group test python -u .worktrees/family-closure/scripts/import_optimization_pool.py --pool artifacts/task21-demand-search-64/options.json --corpus artifacts/task19-family-closure-v1/corpus --store artifacts/task22/22b-audit.sqlite3 --summary artifacts/task22/22b-import-summary.json --expected-pool-digest 5e079d43ccd5cdfd816b42fdae814fcc738a997e5d52f96ea7f09015b84aabc1
```

## Production result

Stage 22B completed on `family-closure`, commit `229417b`. The audited
snapshot is ready for the Stage 22C solver. No optimization solve was run.

| Measure | Result |
|---|---:|
| Corpus occurrences / unique frames | 14,443 / 10,301 |
| Frozen families | 3,701 |
| Unmasked option available | 2,862 |
| Custom-mask-only families | 839 |
| Families without a trusted option | 0 |
| Legacy / trusted candidate edges | 175,379 / 175,378 |
| Legacy / trusted distinct custom mask IDs | 1,403 / 1,403 |
| Legacy rejection records streamed | 65,906 |
| Newly rejected edges | 1 |
| Legacy JSON / final store bytes | 1,529,914,799 / 162,603,008 |
| Resumed preparation / validation / total | 5.093 s / 234.093 s / 243.382 s |
| Resumed peak process working set / growth | 407,601,152 / 380,301,312 bytes |
| Resumed peak store plus journal | 162,624,040 bytes |

The final store is about 89% smaller than the legacy JSON. The resumed
invocation stayed below the 2 GiB memory growth and disk limits. The reader
did not separately log elapsed time or peak memory for initial admission.
SQLite integrity and foreign keys passed verification. A fresh read verified
the canonical snapshot digest, edge count, and coverage of every family.

The one rejected normal-mode edge retained unequal compared bytes with
the same CRC-32, `c0ba1fc1`. The independent slow checker reproduced it
against the immutable family domains. It did not remove the affected
family's last option or the bitmap's last trusted edge.

- Rejected family: `6dc5096c3ac5360862b69e8964e6ed74b67c4e190f5abf71a7e443fba3095770`
- Mask: `3cbecd154312022567340e5c23d18963b77dff90304933d9e20610f639cdfadf`
- Witness family/domain index: `4a58d5a89f94234e34fb6dd47b96a40af9af9372627f9c3446f1cb01e5f70e1b`, 1
- Witness pixel SHA-256: `980a0c9fbdee8beca3132f6a1f987a8a23fe2fe38715e6535328188e64b982a7`
- Immutable revision: `89a9cfd92f708b78be5e8d14feae3105058105b7af7a1606c16884c977e2b7c6`
- Family digest: `23db3fdc80e64572e7f40257e65bcebdf2d36515b66c36a55e8fd682607b544f`
- Profile SHA-256: `d53fd3d94b3cff7d1633d32b730610c247de24a9601d8823e7a132274fe9abff`
- Canonical snapshot digest: `fa194b1d586f2d18b7850d44143328b87bd7fb675ad8ee288be8e58ff9892458`
- SQLite file SHA-256: `248688f80f31da861402f8a10f5a5ca79f53ad27faed331de124645c536281f7`
- Import summary SHA-256: `cfc514a3e35d191779c9433d10c0d484bf3e681a2569995647b5785b215e618c`
