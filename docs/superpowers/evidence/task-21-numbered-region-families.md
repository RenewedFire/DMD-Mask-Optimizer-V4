# Numbered revised family gallery — 2026-12-07

User requested another numbered HTML of the families to validate the region bridge.
The existing 3,701-family gallery remains unchanged.

## Output

- [Standalone revised gallery](task-21-numbered-region-families.html)
- [Family 2966: former families 0193 and 0209](task-21-numbered-region-families.html#family-2966)
- Adjacent `task-21-numbered-region-families.mapping.json` contains IDs and old-to-new numbers, without frame pixels.

The gallery contains all 3,408 frozen families in manifest order, one original
128 × 32 DMD reference per family, frame/occurrence counts, original family
numbers, assessment status, full reference/family identities, search, filters,
direct family-number navigation and optional normal-mode ignore overlays.
Reference previews are embedded lossless PNGs. The HTML works without a server,
network access, external images or external JavaScript libraries. The report is
11,767,699 bytes. It presents existing analysis; it does not solve masks.

Numbers belong to this frozen revision and differ from the earlier gallery.
Search `old:0193` or `old:0209` to find revised family 2966, whose reference shows
“CHASE HURRY-UP” above the score and “SHOOT THE RAMP” below it. The overlay labels
describe family ignore requirements, not a selected optimized mask. Unresolved
assessments are explicitly distinguished from confirmed static frames.

## Inputs and identity

Reused `artifacts/task21-region-analysis-v1/foundation-final/freeze/families.json`
and its `bridge.json`, the original `artifacts/task21-demand-search-64/families.json`,
and `artifacts/task19-family-closure-v1/corpus`. All were read only.
No dump, native editor project, application source behavior, or optimizer result
was changed. No application, bridge, emulator or live intake was launched.

Frozen family digest:
`5c6ba7285a72369b2adbb396da68d9219cac863870ec6bda755d7a179f1fcfa1`.

HTML SHA-256:
`25d5c0b0994543da3199601cd9f3c6a4870707097ccb17fe02a125e96ee5e405`.

## Verification

Executed from the main project folder:

```powershell
& '.worktrees/task-23/.venv/Scripts/python.exe' -B scripts/build_region_reference_gallery.py
& '.worktrees/task-23/.venv/Scripts/python.exe' -B scripts/verify_region_reference_gallery.py
node scripts/verify_region_gallery_controls.cjs
```

Generation and verification exited successfully:

- 3,408 numbered cards and reference identities match the frozen manifest.
- All 6,816 embedded PNGs have valid checksums, dimensions and decoded data.
- Every plain image matches its actual immutable corpus reference pixel for pixel.
- Every overlay matches the corresponding family's normal ignore requirements.
- All 3,701 original family numbers map exactly once.
- Assessment counts match: 27 inferred dynamic and 3,381 unresolved.
- Both original 0193 and 0209 map to revised 2966.
- Search, old-number lookup, assessment filters, merged filter, number navigation,
  invalid number handling and overlay events passed a JavaScript DOM-stub check.

The JavaScript check initially omitted browser hash-prefix behavior in its stub;
the stub was corrected to reflect `location.hash` semantics and then passed.
No gallery code correction was needed for that check.

The generated reference PNG for family 2966 was visually inspected. Browser
access returned “The browser access host is unavailable”, so no browser layout
or real-browser interaction verification is claimed. The HTML and image checks
above completed independently. All generation and verification processes exited.
