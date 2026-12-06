# Task 23 ColorizingDMD mask-import experiment

The user requested a native project experiment before committing to Windows
optimizer integration. The experiment uses the verified Task 22 package and
writes a disposable copy of an existing native project directly. The
Task 11 bridge and Windows optimizer integration are outside its scope.

The pinned ColorizingDMD executable matches SHA-256
`daf356ffae699ca830d6b2bdc3ffe2791908789f0d5671c2f8f448151b6caaa7`.
The pinned source was inspected for mask import and storage. The editor's
Import and Reimport controls in the background pane act on backgrounds.
The comparison controls select a slot and edit its pixels. A bulk
comparison-mask import entry point was not found in that build. Its native
project reader loads physical bitmaps, per-frame slot IDs, and shape flags
from the .cROM. The source snapshot is preserved under
`artifacts/task23/editor-import-spike/upstream/`. See the
[editor source](https://raw.githubusercontent.com/SerumColor/ColorizingDMD/37216912eecfb0cebf1e8c2e816d350d33f5e62d/ColorizingDMD.cpp).

The saved no-mask `Projects/Test` editor project has 9,526 frames. An
exact source-frame identity comparison matched 271 of the 3,701 verified
reference assignments. Of those, 64 use 23 distinct optimized masks. This
project can exercise the native mask table and matched assignments. Full
Twister handoff evidence needs a native project from the exact locked import.

## Offline native-project readback

The disposable copy at `artifacts/task23/editor-import-spike/project/`
preserves all 9,526 source project frames and the original .cRP file
byte for byte. The experiment wrote all 60 verified bitmaps to the native
.cROM table and re-read every byte. It applied only exact, unambiguous
frame matches. All 271 corresponding native CRCs equaled the verified
selection and its slot, comparison-mode, and CRC records agreed on
readback.

| Check | Result |
|---|---:|
| Verified bitmaps written and read back | 60 |
| Verified reference decisions applied and read back | 271 of 3,701 |
| Masked references and distinct slots in use | 64 references using 23 slots |
| Normal and shape-mode references | 262 normal and 9 shape |
| Verified references absent from this pre-existing project | 3,430 |

The native version-80 project prefix was checked against the Task 2
golden file, including the one-bit polarity and unmasked sentinel.
The source project hashes matched before and after the experiment. See
`prepare_project_copy.py`, `matched-assignments.csv`, and
`project-file-check.json` in the experiment directory.

The Windows computer-use helper failed during sandbox setup. The
interactive Open, Save, and Reopen steps could not be observed. The
staged project is a partial handoff experiment with verified file
readback. A full handoff test still needs an exact native import of the
locked source.

## Pinned Serum decoder check

The pinned Serum 2.3.1 DLL loaded both the original native export and
a probe archive containing the staged .cROM. The probe replayed the 64
matched masked reference frames byte for byte. The decoder returned the
expected native reference ordinal for all 64 in both archives. These
checks used the staged project and the DLL directly. The probe script
assembled the archive for the decoder check.
See `check_pinned_decoder.py` and `decoder-check-v2.json` in the experiment
directory.

The follow-up replay selected one genuine observed alternate for each
of the 64 masked references. In each alternate, the changed pixels were
inside the assigned ignore bitmap. The native decoder produced these
results.

| Variant result | Original no-mask export | Staged mask-table archive |
|---|---:|---:|
| Selected the intended masked reference | 0 | 36 |
| Selected a different native row | 29 | 28 |
| Returned no match | 35 | 0 |

All 28 different rows in the staged archive were exact unmasked copies
of the sampled alternate. The byte and slot check confirmed that each
returned row matched the alternate's full source pixels and used native
unmasked sentinel 255. This demonstrates the mask fallback on genuine
changing pixels and exposes native precedence when exact rows coexist
with optimized references. The full handoff needs to account for that
precedence while preserving the imported authoring frames. The probe
retains all 9,526 authoring frames in their original order.

See `check_observed_variants.py` and `decoder-variant-check.json` for the
reference-level outcomes. The native editor's own open, save, and reopen
test remains open, as does the check of all 3,701 assignments on a
project imported from the exact locked source.
