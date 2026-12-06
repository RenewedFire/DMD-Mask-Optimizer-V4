# Task 23 dependency locator

**Superseded finding:** the complete pinned source archive subsequently
provided LiteZip's header/import library and the ZeDMD/libserialport libraries.
See [dependency recovery and build](task-23-dependency-build.md). The original
inspection below used a partial source snapshot.

Date: 2026-12-04

## Finding

The user did not need to have built ColorizingDMD in order to provide these
dependencies. The pinned editor source assumes that its original developer
already had a separate C++ dependency tree. The `.vcxproj` refers to absolute
`D:\Mes documents\C++\...` and `E:\Mes documents\C++\...` include/library
paths and does not contain a submodule, package-manager lock, or project-local
dependency bundle.

## Reusable local runtime files

The installed editor folders already contain runtime DLLs that can be used to
identify the ABI family and, where practical, to stage a build-compatible
bundle. These were inspected read-only:

| Component | Local runtime path | SHA-256 |
| --- | --- | --- |
| LiteZip | `C:\DMD Colorization\ColorizingDMD\LiteZip.dll` | `A647B71BB58A413569E18962AA04887775CF3D155FD8ED8F545DD68FAA175E8C` |
| libserialport | `C:\DMD Colorization\ColorizingDMD\libserialport64.dll` | `30C26A023E40A8AE01AB4631E299A2F4F2F7E3CA3715D7695F49E3F3C3E40582` |
| ZeDMD | `C:\DMD Colorization\ColorizingDMD\zedmd64.dll` | `7D56E05DBB5FE89590DA33DD0DD8CA1C4ECE5711A674481C1F8EF0C90FB18A3C` |
| GLEW | `C:\DMD Colorization\ColorizingDMD\glew32.dll` | `EABB3DFEC3A95F0282F10F5BA4B633E681AA5AFF19995CAD069E6E954A9CEA12` |
| GLFW | `C:\DMD Colorization\ColorizingDMD\glfw3.dll` | `59298BC897B077422AA2FF1D3F41F6204FDF40430EB675A72F34BA38A4D09633` |
| OpenCV core | `C:\DMD Colorization\ColorizingDMD\opencv_core451.dll` | `41E00FE421FB162E81F248BCBD27E39F95A851D7A30DBF74ED880BFDC79CB5D2` |
| OpenCV imgproc | `C:\DMD Colorization\ColorizingDMD\opencv_imgproc451.dll` | `D199AAABB5BB91401191AAA6E79E4CEF494003930C17E104E1A0E4D29D8587BC` |
| OpenCV imgcodecs | `C:\DMD Colorization\ColorizingDMD\opencv_imgcodecs451.dll` | `98EB0DF02A6001B51E2944A059B6B0A3C79ADDD664D1AC2078848AEB65E0EE27` |
| OpenCV videoio | `C:\DMD Colorization\ColorizingDMD\opencv_videoio451.dll` | `4DE1400E1B0E2496640C127ED0B9598C2B7815A57B0F776BC25A7E43BCAC62CF` |

`C:\vPinball\ColorizingDMD` also contains `libcurl.dll` and the same family
of runtime libraries. These files are not treated as source or silently
modified.

## Official source/release locations found

- [ColorizingDMD source and editor releases](https://github.com/SerumColor/ColorizingDMD)
- [OpenCV 4.5.1 release](https://opencv.org/opencv-4-5-1/), including the
  official Windows package and source archive
- [GLFW releases](https://github.com/glfw/glfw/releases)
- [GLEW source and Windows build instructions](https://github.com/nigels-com/glew)
- [libserialport source and Visual Studio project](https://github.com/sigrokproject/libserialport)
- [libzedmd source and Windows build instructions](https://github.com/PPUC/libzedmd)
- [ZeDMD source/releases](https://github.com/PPUC/ZeDMD/releases)
- [cURL source/development downloads](https://curl.se/download.html)

## Remaining uncertainty

`LiteZip.lib` is the outlier. The editor links a legacy `LiteZip.lib`, while
the installed editor exposes only `LiteZip.dll`. The exact matching header and
import library must be recovered from the original LiteZip source/package or
recreated from the DLL exports and API header. The unrelated modern macOS
project named LiteZip is not an acceptable substitute.

The current runtime DLLs also do not prove that their matching import
libraries or headers are available. Before compiling the staged editor, the
dependency bundle must be assembled, hashed, and tested against the pinned
editor ABI.

## Next bounded action

Create a project-local dependency bundle using the pinned OpenCV 4.5.1 build,
matching GLFW/GLEW/libserialport/libzedmd/cURL inputs, and the recovered
LiteZip API. Then compile the staged editor once. No optimizer rerun is
required.
