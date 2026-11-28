# Task 14 Windows release qualification evidence

The Windows x64 directory package was built with PyInstaller 6.19.0 and its noninteractive `--check` entry point ran successfully from the generated package. The package manifest records SHA-256 digests for every shipped file and excludes the legal ROM and Twister dump.

The worktree-local immutable `twst_405.txt` copy matched the locked SHA-256:
`f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11`.

Qualification used the existing Task 6 static corpus, Task 10 solution, and Task 11 independently reopened native export evidence. It did not launch ColorizingDMD, VPinMAME, a recorder, a watcher, or an editor bridge. The report at `artifacts/task14-qualification/qualification.json` records all four current gates as `pass`.

This result certifies the bounded static qualification scope represented by those artifacts. It does not claim full-ROM coverage or a newly generated editor import.
