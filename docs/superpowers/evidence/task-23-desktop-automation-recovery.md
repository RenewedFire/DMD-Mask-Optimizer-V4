# Task 23 desktop automation recovery

Date: 2026-12-04; recovery completed 2026-12-05. Status: native desktop
automation restored and verified by a successful fresh application inventory.

## Observed failure

A fresh desktop inventory request failed before listing applications:

```
node_repl kernel exited unexpectedly
windows sandbox failed: helper_unknown_error: setup refresh had errors
```

The local sandbox setup log
`C:\Users\sk8r_\.codex\.sandbox\sandbox.2026-12-05.log`
provides the underlying error:

```
deny ACE failed on C:\DMD Colorization\DMD Mask Optimizer V4\.git:
open deny ACL target for update (READ_CONTROL | WRITE_DAC):
Access is denied. (os error 5)
setup refresh completed with errors
```

This failure occurs before desktop API initialization. Ordinary sandboxed
shell startup also fails; approved execution outside that sandbox works.

## Read-only permission findings

- Project root owner: `SEAN-MAIN-LAPTO\sk8r_`.
- `.git` owner: SID `S-1-5-21-2144726583-2853913717-2577346020-1004`.
- Current account: `SEAN-MAIN-LAPTO\sk8r_`, SID ending `1002`.
- Current execution token is not an administrator.
- `.git` has inherited Modify permissions, with FullControl for SYSTEM and
  Administrators. Current-user Modify does not grant WRITE_DAC.
- `CodexSandboxService.OpenAI.Codex` is running as LocalSystem.

The differing owner and missing permission to update the DACL are consistent
with the setup error. A targeted ownership correction is a proposed repair;
it is not yet proven to restore the helper.

## Proposed repair and approval boundary

Change the owner of only
`C:\DMD Colorization\DMD Mask Optimizer V4\.git` to the current user,
preserving all existing access-control entries and verifying their DACL
before and after. No recursive change, content modification, sandbox
disablement, or removal of protection is proposed. This may require an
administrator because the current token is not elevated.

The attempted tool request was rejected by automatic approval review before
execution:

> Changing ownership of the project's .git directory is a persistent
> access-control change; the user authorized troubleshooting desktop
> automation but did not specifically authorize this ownership transfer
> and its security scope.

No ownership or access-control change was applied. Do not retry indirectly.
Obtain explicit scope approval first. After any approved successful repair,
reset desktop control and request a fresh inventory. Only a successful
inventory establishes that automation is unblocked.

## Approved repair attempt

The user explicitly approved the owner-only change. `Set-Acl` failed with
"Some or all identity references could not be translated." The native
Windows `takeown` operation then reported that the current token lacks
ownership privileges. Neither attempt changed the directory owner.

The exact repair is saved in
`artifacts/task23/desktop-recovery/repair-git-owner.ps1`. It requires the
approved account SID ending 1002, records the original descriptor, runs
`takeown /F` on only this project's `.git` directory, and verifies the new
owner and unchanged DACL. There is no recursion, access-rule reset, permission
grant, or sandbox disablement. `Start-Process -Verb RunAs` launched this script
with a Windows administrator prompt. Outcome must be checked from
`ownership-result.json` and a fresh desktop inventory before claiming recovery.

## Verified recovery

The first administrator prompt was canceled, as reported by Windows. After
the user renewed approval, the second elevated invocation completed:

- New owner: approved user SID ending `1002`.
- `accessRulesPreserved: true`.
- `success: true`.
- Native descriptor before/after and the exact result remain under
  `artifacts/task23/desktop-recovery/ownership-result.json`.

After resetting the desktop JavaScript session, `cua.getState()` succeeded
and returned native applications and the open Visual Studio Code window.
This proves the prior sandbox initialization failure is cleared for native
desktop access. Browser inventory separately reported that the browser
access host is unavailable; that is outside this native-editor recovery.

No ColorizingDMD session was launched as part of this recovery. Task 23's
native editor Save/Reopen/export verification remains to be executed.

The pre-repair `.git` security descriptor is retained for comparison:

```
O:S-1-5-21-2144726583-2853913717-2577346020-1004G:S-1-5-21-2144726583-2853913717-2577346020-513D:AI(A;OICIID;0x1301bf;;;S-1-5-21-780268265-383250108-1997631762-2879705974)(A;OICIID;0x1301bf;;;S-1-5-21-2144726583-2853913717-2577346020-1003)(A;OICIID;0x1301bf;;;S-1-5-21-1549087987-1398784904-1446263207-2299587621)(A;OICIID;FA;;;BA)(A;OICIID;FA;;;SY)(A;OICIID;0x1200a9;;;BU)(A;ID;0x1301bf;;;AU)(A;OICIIOID;SDGXGWGR;;;AU)
```
