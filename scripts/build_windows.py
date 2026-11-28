"""Create a reproducible Windows package manifest and optionally run PyInstaller."""
from __future__ import annotations

import hashlib
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_windows(output: Path, *, dry_run: bool = False) -> Path:
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    source = ROOT / "scripts" / "launch_desktop.py"
    manifest = {
        "target": "windows-x64",
        "entry_point": "scripts.launch_desktop",
        "python": platform.python_version(),
        "files": {"scripts/launch_desktop.py": _digest(source)},
    }
    manifest_path = output / "package-manifest.json"
    manifest_path.write_text(json.dumps(manifest, sort_keys=True), encoding="utf-8")
    if dry_run:
        return output
    if platform.system() != "Windows" or platform.machine().lower() not in {"amd64", "x86_64"}:
        raise RuntimeError("Windows x64 is required to build this package")
    pyinstaller = shutil.which("pyinstaller")
    if not pyinstaller:
        raise RuntimeError("PyInstaller is not installed; install the pinned packaging dependency")
    subprocess.run([pyinstaller, "--noconfirm", "--clean", "--onedir", "--name", "dmd-mask-optimizer",
                    "--paths", str(ROOT / "src"), "--distpath", str(output), "--workpath", str(output / "work"),
                    "--specpath", str(output / "spec"), str(source)], cwd=ROOT, check=True)
    package = output / "dmd-mask-optimizer"
    manifest["files"] = {str(path.relative_to(package)).replace("\\", "/"): _digest(path)
                         for path in sorted(package.rglob("*")) if path.is_file()}
    manifest_path.write_text(json.dumps(manifest, sort_keys=True), encoding="utf-8")
    return package


if __name__ == "__main__":
    build_windows(ROOT / "dist")
