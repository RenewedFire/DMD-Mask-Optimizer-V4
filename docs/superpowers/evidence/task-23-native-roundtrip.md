# Task 23 native editor round trip

Date: 2026-12-05. Status: native mask application/save passed; original-editor
reopen and runtime replay remain pending after Computer Use was stopped.

Trial project: `artifacts/task23/native-roundtrip/project/`. A disposable copy
of the authenticated Task 11 native import has the original baseline hashes
`43ce31d2bb29ea95a76fbe8077fcf3973da64ca93b17208a1e452cc49d831ff6`
(.cROM) and `5f48c614c3dcb9f25281239ec3d9cf48eee15384bdb1945c41d2aa9b0a68fbbb`
(.cRP). The original archive and locked TXT are read-only inputs.

The complete editor preferences subtree was snapshotted to
`artifacts/task23/native-roundtrip/registry-before.json`. Temporary editor
paths point into that trial folder. Restore with the saved
`registry_session.py restore` utility after the editor process exits;
the utility independently compares the restored subtree. A durable incomplete
marker remains until that restoration succeeds.

## First native UI observations

- Direct launch without the editor asset working directory exited before
  exposing a window. Windows recorded access violation `c0000005` in
  `ig9icd64.dll` at offset `75870`.
- Launching the same binary from its own output/asset directory opened
  the editor successfully. The source reads textures using relative paths.
  All subsequent editor launches must set that working directory.
- The normal project-open dialog loaded the trial .cROM/.cRP. The editor
  title showed `twst_405` and **10,301 total frames**; the DMD view showed
  original pixels and frame thumbnails.
- The new mask action rejected this loaded project. The native Open handler
  loads all tables but does not set the global `isLoadedProject` boolean
  used by the action's guard. This was an importer integration defect.
- Added regression `test_native_opened_project_can_reach_import_picker`:
  a supported, populated native project with that boolean false must reach
  the file picker; empty and unsupported projects must remain rejected.
  Observed RED: **1 failed, 9 passed**. The fix checks actual geometry,
  frame count, and required table pointers. Existing handoff validation
  remains unchanged.

The first editor session was closed normally without applying or saving any
masks. Native application, saved-project verification, fresh original-editor
reopen, and runtime replay remain pending.

## Successful native application and save

The guard regression passed after the fix: **10 passed**. The rebuilt editor
SHA-256 is `8de6fb6646c301ae67adae137617fe16d2b9d402324743ae04943e9372d8ab88`.
The second session opened the trial project, applied the complete handoff,
and displayed: "Masks and reference assignments applied. Save the staged
project using the editor's Save command." The normal native Save button
wrote the `.cROM`, `.cRP`, and `.cRZ`. The staged process then exited normally.

The independent `verify_saved_project.py` check passed:

| Check | Result |
| --- | ---: |
| Physical mask bitmaps matched byte-for-byte | 60 |
| Reference identities, slots, modes and CRCs matched | 3,701 |
| Masked native rows | 839 |
| Shape native rows | 199 |
| Source frame pixels/order preserved | 10,301 |
| Other native rows unchanged | 6,600 |
| Native authoring payload after recognition tables | unchanged |
| Editor-created `.cRZ` decompressed payload | identical to saved `.cROM` |

Companion source pixels are unchanged; companion metadata changed during
the editor session. Its exact metadata differences remain to be classified.

Saved hashes:

- `.cROM`: `83fde981fde79f9408def60da71eb17b54f2b4eff586aa372614c050f685ce61`
- `.cRP`: `79091236b9a715b51abacb252b0fff59a36d0b68c7eb2c526fc4b3e7b934f7cd`
- `.cRZ`: `6c194e05643dc6a8f7301a2fd52699d13807e4d1cb27275c7b76b37e9134b37b`

The trial remains provisional, not a published verified editable bundle.

## Original editor attempt and interruption

A staged copy of the untouched pinned original executable (SHA-256
`daf356ffae699ca830d6b2bdc3ffe2791908789f0d5671c2f8f448151b6caaa7`)
first reported missing `libcurl.dll`. Supplying the existing installed DLL
to the staged copy allowed it to start as **ColorizingDMD v3.17.1**. The
source-built staged editor reports **v3.17.3**; this version distinction must
remain explicit in qualification.

Desktop control refused the original app with "Computer Use was not approved
to use colorizingdmd." The subsequent inventory request reported a physical
Escape stop from the user. No further desktop input was sent. The original
editor had not opened the trial project. Cleanup targets only its known
isolated process, then restores and verifies the saved preference subtree.
See `registry-restoration.json` for the cleanup result.

Remaining: fresh original-editor reopen, classification of companion metadata
differences, pinned Serum replay including exact-match precedence, final
regression suite and review, and publication only if all gates pass. The
saved project and completed native checks can be reused.
