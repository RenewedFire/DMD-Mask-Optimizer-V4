# Task 23 execution evidence

Plan [Task 23 desktop analysis and editor handoff](../plans/2026-12-04-task-23-desktop-and-editor-handoff.md).
The source workspace remains available for the user's manual GitHub workflow.

## Integration

Task 22's committed implementation at `1159ca5` was integrated onto the
isolated `task-23` worktree based on `00aeedc`. The original family-closure
worktree also contains older uncommitted work. The Task 23 commit
`54ff845` incorporates the prior family-closure implementation and tests
needed for fresh selected dumps in the new worktree.

The handoff compiler can use the existing verified Task 22 package while
desktop wiring is developed. The selected-dump analysis and handoff share
the verified selection and frozen family-set identities. The native editor
can consume a later approved import of the reconciled handoff.

The previous [editor experiment](task-23-editor-import-spike.md) showed
that native exact unmasked rows can take precedence over a masked family
reference. Native qualification must account for this behavior before
publishing a verified editable project.

## Desktop analysis

The Windows worker now sends the selected file to the text parser, immutable
corpus importer, family closure, validated Task 22 candidate and solver path,
and independent verifier. The run directory and resume checks use the
selected dump digest and supported profile identity. Synthetic tests
exercise a fresh capture, malformed input, cancellation and resume,
over-cap output, and the wall-time stop reason. The source entry point
also accepted the selected locked Twister file and reopened its
independently verified Task 22 result.

The first portable build lacked OR-Tools' native DLLs and failed on
`cp_model_helper`. The package builder now includes the installed OR-Tools
native library directory. The packaged `--check` also runs a small solver
readiness check. The Windows package does not contain local ROM or dump files.

The independent review identified three issues. The desktop now exposes
the real analysis directory after interruption and passes the operator's
stop token separately from resource limits. Saved packages either match
the independently pinned Twister selection digest or go back through the
selected-option verifier. Regression tests exercise a coherently
rehashed report with a foreign collision, exact-domain staleness, and
checkpoint reuse.

The full Task 23 suite passed **331 tests**, with 32 skipped, using
`uv run --group test pytest -q --tb=short` and the Qt offscreen platform.
See `artifacts/task23/test-suite-release.log`. The editor registry failures
from the earlier Task 22 environment did not reproduce in this run.

## Full handoff reconciliation

The previous experiment's project copy matched 271 references. An archived
Task 11 native save was subsequently located in the original
`task2-editor-roundtrip` worktree under
`artifacts/task11-direct-save-probe-01/project/`. Its request metadata
identifies the original locked dump and expected 10,301 native frames.
The compiler read this project and the existing immutable corpus directly.

| Measure | Result |
|---|---:|
| Verified physical masks compiled | 60 |
| Family references reconciled to exact native rows | 3,701 |
| Unresolved reference mappings | 0 |
| Normal and shape reference assignments | 3,502 normal, 199 shape |
| Source occurrences mapped | 14,443 |
| Distinct retained native rows reached by those occurrences | 10,301 |
| Other retained native rows | 6,600 |
| Unmasked native variant rows flagged for possible precedence | 5,619 across 839 masked families |

The checks compare both the corpus frame identity and source pixel digest
for each reference. The occurrence mapping records native ordinals for
every repeat. The 5,619 rows are a pre-application inventory of
possible exact-match precedence. Which rows win in a native runtime
export is the Stage 23C replay check.

The handoff and its readable report are saved in
`artifacts/task23/editor-handoff-locked-project/`. The verified selection
digest is `0e855e55898223e73aacae0be1e70558b27750c2485726492fa174da1563dd8e`.
The handoff JSON SHA-256 is
`af41acced733400bd850d958c16f43773a4f6497ca726ff1de7d7792ce769aaf`.
The [readable report](task-23-handoff.html) is also saved with this evidence.

The native baseline hashes are
`43ce31d2bb29ea95a76fbe8077fcf3973da64ca93b17208a1e452cc49d831ff6`
for .cROM and
`5f48c614c3dcb9f25281239ec3d9cf48eee15384bdb1945c41d2aa9b0a68fbbb`
for .cRP. The original TXT still matches the locked SHA-256.

## Native editor application gate

The pinned editor source exposes normal project opening in the `IDC_OPEN`
handler and comparison-mask editing through `IDC_MASKLIST` and the drawing
tools. Its `Load_cRom`, `Load_cRP`, and `Save_cRom` routines own the v80
project format. The pin is source commit
`37216912eecfb0cebf1e8c2e816d350d33f5e62d`, with the local original editor
binary SHA-256 recorded in the [native experiment](task-23-editor-import-spike.md).

The proposed editor entry is an explicit **Apply verified mask handoff**
action in a staged build. It would validate source identity and a unique
native reference mapping, then apply physical mask bytes, per-frame slots,
and shape flags in the editor's data model. The editor's native save
routine would recompute checksums and produce the .cROM, .cRP, and .cRZ.
The staged input is a fresh project from the original TXT import, with the
handoff as a separate local file. The writable scope is a new trial folder
under `artifacts/task23/`. The original TXT, archived projects, and installed
editor are the comparison inputs. The Task 11 bridge retains its original
TXT-import authorization.

The user's continuation authorized development of the staged editor action.
A working Windows editor session and a complete editor build environment
are still needed for the original-editor save and reopen test.

## Stage 23C native importer implementation

The new `native/editor_mask_import.h` validates the complete handoff
before modifying editor tables. It checks geometry, the 64-slot cap,
binary bitmap bytes, unique physical masks, comparison modes, native
row mappings, exact pixel digests, native CRCs, and ambiguous duplicate
source rows. A rejected handoff leaves every table intact. The action
works on a fresh unmasked project and preserves source frame pixels.

`native/editor_mask_action.h` exposes the file-selection action for a
staged original editor build. The action uses the editor's in-memory
tables and leaves normal Save to the editor. The source staging command
adds an **Apply verified mask handoff** item to the main window's system
menu. Its changed source and patch are under
`artifacts/task23/staged-editor-source-final/`.

The importer and action headers were compiled with the installed MSVC
compiler against fixture editor globals. Six native fixture cases first
passed. A fresh review then identified a missing duplicate-pixel
ambiguity check. The added regression failed before the fix, and the
importer now enforces that check independently.

The standalone read-only probe `native/editor_mask_probe.cpp` compiled
and loaded the original locked native project tables. Applying the real
handoff in memory produced these verified counts.

| Native table check | Result |
|---|---:|
| Original native frames read | 10,301 |
| Reference assignments applied | 3,701 |
| Physical masks applied | 60 |
| Shape references applied | 199 |
| Masked reference rows | 839 |

The probe validates every imported reference digest and CRC before
application. It reads the native project and handoff without saving a
project. The final output is
`artifacts/task23/native-import/native-memory-check-final.json`.

The final full suite passed **338 tests**, with 32 skipped. Its output
is in `artifacts/task23/test-suite-native-final.log`. The implementation
is committed locally on `task-23` at `bbef46b`, after the desktop
and handoff commit `54ff845`. The complete editor build requires C++20
and WindowsApp, BCrypt, User32, and Comdlg32 libraries in addition to the
pinned editor's dependencies. The fixture compiler linked those libraries.

## Remaining environment blockers

**Update:** [Dependency recovery and build](task-23-dependency-build.md)
subsequently cleared the full-editor build blocker. The exact pinned archive
includes several libraries missed by the partial source inspection. The full
staged editor now compiles, and all eleven staged runtime dependency DLLs load.
[Desktop automation recovery](task-23-desktop-automation-recovery.md) then
cleared sandbox initialization through the approved owner-only repair to `.git`,
with unchanged access rules and a successful native application inventory.
The native Save/Reopen and runtime replay gates remain to be executed.
Details below describe the earlier state and are retained as history.

The Windows computer-use helper was retried during this continuation.
Both attempts failed before listing apps with
`helper_unknown_error: setup refresh had errors`. No editor session
was operated in this continuation.

The upstream pinned `ColorizingDMD.vcxproj` references third-party
include and library directories under `E:/Mes documents/C++/` and
`D:/Mes documents/C++/`. Those directories are absent. MSVC and the
Windows SDK are available and compiled the native importer, but the
staged complete editor build, its Save/Reopen test, and its runtime export
replay remain unverified.

Task 23 remains incomplete until those native editor gates pass. The
verified desktop executable is at
`artifacts/task23/windows-release/dmd-mask-optimizer/dmd-mask-optimizer.exe`.
