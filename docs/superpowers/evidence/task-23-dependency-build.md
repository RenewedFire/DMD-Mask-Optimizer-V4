# Task 23 dependency recovery and editor build

Date: 2026-12-04. Status: complete editor compilation passed; desktop round trip pending.

The earlier locator used a partial source snapshot. Downloading the complete
pinned GitHub archive recovered `LiteZip.h`, `LiteZip.lib`, `ZeDMD.h`,
`zedmd64.lib`, and `libserialport64.lib`. The previous claim that LiteZip's
development files were unavailable is superseded by this finding.

Source: https://codeload.github.com/SerumColor/ColorizingDMD/zip/37216912eecfb0cebf1e8c2e816d350d33f5e62d

Archive SHA-256: `76771B94D8FCF07D3E2316E403CC010EA4EF4CE9C3EFF42732827C41E0BF1E80`.

Working folder: `artifacts/task23/dependency-build/`.

Ruling: reuse pinned bundled libraries and installed DLLs where possible,
and generate x64 import libraries from their exact exports. This avoids
rebuilding dependencies whose runtime binaries are already available. Headers
must match their APIs; a successful native link and later round trip remain
required. The four shipped OpenCV 4.5.1 modules are core, imgproc, imgcodecs,
and videoio. The upstream linker list includes many unused modules.

Steps: obtain remaining headers; assemble project-local include/import-library
paths; compile full staged source; record errors or binary hashes; perform
native round trip when an operational editor session is available. Existing
optimizer and handoff proofs are reused.

## Recovered inputs

| Archive | Exact URL | SHA-256 |
| --- | --- | --- |
| Editor | URL above | `76771b94d8fcf07d3e2316e403cc010ea4ef4ce9c3eff42732827c41e0bf1e80` |
| OpenCV | https://codeload.github.com/opencv/opencv/zip/refs/tags/4.5.1 | `5fbc26ee09e148a4d494b225d04217f7c913ca1a4d46115b70cca3565d7bbe05` |
| GLFW headers | https://codeload.github.com/glfw/glfw/zip/refs/tags/3.3.8 | `8106e1a432305a8780b986c24922380df6a009a96b2ca590392cb0859062c8ff` |
| GLEW headers | https://github.com/nigels-com/glew/releases/download/glew-2.2.0/glew-2.2.0-win32.zip | `ea6b14a1c6c968d0034e61ff6cb242cff2ce0ede79267a0f2b47b1b0b652c164` |
| cURL headers | https://curl.se/download/curl-8.11.0.zip | `3efe0ec3ec585d4cfa44d2a9f63704240e467bb48bcec52da42e0d5a1ed5362d` |
| GLFW x64 | https://github.com/glfw/glfw/releases/download/3.3.8/glfw-3.3.8.bin.WIN64.zip | `7851c068b63c3cebf11a3b52c9e7dbdb6159afe32666b0aad268e4a258a9bdd1` |

Archives and extracted headers remain under the working folder. Generated
OpenCV module declarations enable only the four shipped 4.5.1 modules.
Import libraries are generated using MSVC `dumpbin /exports` and `lib` for
the exact runtime DLL exports. The bundled LiteZip/ZeDMD/libserialport
libraries are retained. The installed GLFW DLL was found to be 32-bit by a
failed Windows load check (WinError 193); the staged folder uses the official
GLFW 3.3.8 x64 DLL instead. Installed files remain unchanged.

## Build corrections and reproduction

The script is saved at `.worktrees/task-23/scripts/build_staged_editor.ps1`.
It stages the full source and the previously tested mask action, normalizes
missing resource icon locations using the archive's own root icons, and
defines four identifiers omitted by the pinned `resource.h`:
`IDC_DYNATOSTAT=50001`, `IDC_NOFRAME=50002`, `IDC_SEARCHFRAME=50003`,
`IDC_SEARCHMASK=50004`. These values are unique in the pinned resource map
and shared by the resource compiler and C++ compiler.

From the project root:

```powershell
& .worktrees/task-23/scripts/build_staged_editor.ps1 -BuildRoot artifacts/task23/dependency-build
& .venv/Scripts/python.exe artifacts/task23/dependency-build/check_runtime.py
```

The OpenCV header-only extraction uses the Windows archive tool:

```powershell
tar -xf artifacts/task23/dependency-build/downloads/opencv.zip -C artifacts/task23/dependency-build/deps/opencv-headers --include 'opencv-4.5.1/modules/*/include/*' --include 'opencv-4.5.1/include/*'
```

MSVC 14.51 and the installed Windows SDK compile the complete nine-source
editor target and resources in C++20 mode. The native editor source emits
existing source-encoding warnings and three C4172 warnings about returning
local-buffer addresses; these were not introduced or repaired by this build
setup. Compile success is not a runtime qualification of those functions.
Logs: `compile.log`, `resource.log`. Input archive hashes and output file
hashes are generated at `download-hashes.json` and `output-hashes.json`.

Final binary: `artifacts/task23/dependency-build/output/ColorizingDMD-task23.exe`.
SHA-256: `117196a6399b91e8c1752e25321aaa3e776f4c8fa8463736a30e34e0581c858d`.
The final loader check passed for all eleven staged dependency DLLs; see
`dll-load-check.json`. This checks DLL loading, not editor UI behavior.

## Remaining gate

Two fresh desktop helper attempts failed before listing applications. The
second reports `windows sandbox failed: helper_unknown_error: setup refresh
had errors`. No editor session was operated. The controlled Save/Close/Reopen
and Serum export replay remain required to complete Task 23. The missing
development dependencies are no longer a blocker.
