# Task 18 Global Layout and Shape-Mode Progress

## Locked input

- Canonical static input remains `twst_405.txt`, SHA-256
  `f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`.
- All analysis reused
  `artifacts/task15-static-regenerated-v2-bg/corpus`; no application,
  VPinMAME, ColorizingDMD, bridge, recorder, or live source was launched.

## Confirmed family rule

Recognition is global across the complete immutable corpus, not limited to
adjacent dump records. A recurring display is one family even when unrelated
gameplay appears between its occurrences. The dynamic region is the union of
variation across the complete accepted family.

The `SHOOT LOCK` and `SUPER LOCK / SHOOT LEFT ORB` examples established a
second rule: static text/artwork may vary in native brightness while retaining
the same lit/unlit geometry. Such pixels remain identifying content and may be
compared in shape mode; changing numeric/status geometry is still masked.

## Completed implementation and evidence

- Global deterministic layout grouping was added in
  `src/dmd_optimizer/families/infer.py`.
- A regression test proves matching layouts are grouped even when separated by
  an unrelated frame in `tests/unit/test_families.py`.
- The normal global run is `artifacts/task17-global-layout-v1`:
  7,955 families, 7,951 options, and four no-option families.
- The four no-option families were confirmed by the user as one
  `SUPER LOCK / SHOOT LEFT ORB` family whose text shading changes but geometry
  remains static.
- Shape-mode support was added to candidate comparison and option manifests.
- Focused tests passed after that change:
  `uv run --group test pytest tests/integration/test_option_pool.py tests/unit/test_candidates.py tests/unit/test_families.py -q`
  with `20 passed`.

## Current state and required correction

`artifacts/task18-global-shape-v3` completed its candidate pool, but it has
49 no-option families, worse than the four in the normal global run. The
implementation incorrectly changed `Family.required_ignore` globally to use
binary lit/unlit variation. That weakens normal-mode candidates for every
family, instead of adding a separate shape-mode alternative only when proven
eligible.

The next implementation must:

1. Restore `Family.required_ignore` to raw native-shade variation for normal
   comparison.
2. Derive a separate shape-mode required-ignore bitmap from lit/unlit
   variation only when a family has static geometry with native-shade changes.
3. Generate both candidates independently: normal mode with the raw bitmap,
   and shape mode with the binary bitmap. Each must validate against the whole
   global negative scope using its own transform.
4. Preserve the existing rule that shape mode never hides fixed text/layout;
   it only normalizes retained pixels from native shade to lit/unlit state.
5. Regenerate the pool in a new ignored `artifacts/task18-...` folder and run
   the solver only after `options.json` is published.

## Do not reuse as final evidence

- `task18-global-shape-v3` is diagnostic only. Its 49 unresolved families are
  evidence of the over-broad rule, not a final pool.
- Earlier partial `task16-*` artifacts are ignored test outputs and should not
  be committed or used as a final handoff.
