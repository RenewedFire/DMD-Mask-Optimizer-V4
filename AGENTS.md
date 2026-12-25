# Project instructions

## Static dump analysis rule

The fixed project dump `twst_405.txt` is the canonical input for this build.
Every future implementation plan and execution step must reuse its immutable
corpus capture, or create one worktree-local immutable import only when that
capture is unavailable.

Do not plan or run a separate interactive qualification process, application
launch, VPinMAME session, ColorizingDMD session, dump recorder, folder watcher,
or live-source intake to analyze this build's static dump. Use direct corpus
analysis and ordinary unit/integration tests instead. Any later change to this
rule requires an explicit user decision and a new locked input revision.

## Locked input revision 2 — interactive optimizer UI test

The user explicitly approved one interactive source-based test of the DMD Mask
Optimizer UI against the same immutable `twst_405.txt` corpus. This exception
permits launching the optimizer UI only to select the locked local inputs and
observe its static result presentation. It does not permit launching or driving
ColorizingDMD, VPinMAME, a bridge, a recorder, a watcher, or any live source.
The source dump, SHA-256, and regenerated static corpus remain unchanged.

## ColorizingDMD import boundary

The optimizer must never reconstruct or serialize `twst_405.txt` into derived
per-frame JSON, regenerated timestamps, or a replacement dump. Task 11 may use
the native editor bridge solely as a staged-editor launcher and isolation wrapper
to give ColorizingDMD the original locked TXT path through its normal native
TXT-import workflow. That preserves timestamps and the application's own
duplicate-frame handling. The optimizer consumes the same fixed dump/corpus for
direct static analysis and produces companion mappings, masks, and reports.

The editor bridge is not a production data transport or project writer. Its only
permitted fixed-dump role is Task 11's explicitly approved staged launch of the
editor's own TXT importer. It must pass only the original absolute dump path,
its SHA-256, and expected native imported-frame count; it must never receive
frame pixels, masks, synthetic timestamps, or a dump payload.

## Mask-logic correction rule

When the user identifies a frame whose proposed mask is wrong or missing, treat
that frame as evidence of a general logic failure. Diagnose the cause, change
the relevant detection or mask-generation code, and regenerate the affected
mask output from the immutable corpus. Add a regression check for the reported
failure and check analogous frames for unintended effects. Save the code,
tests, generated visual output, and readable evidence in the project folder.

Do not manually edit mask bounds, overlays, candidate data, or reports to make
the cited frame look correct. A hand-annotated diagnostic may illustrate a
hypothesis, but it is not a corrected result and must never be presented as
one. State clearly when a code-generated proposal still lacks validation or
assignment.
