import json
from pathlib import Path

from scripts.build_windows import build_windows


def test_build_manifest_records_runtime_and_excludes_local_fixtures(tmp_path):
    package = build_windows(tmp_path / "package", dry_run=True)
    manifest = json.loads((package / "package-manifest.json").read_text(encoding="utf-8"))

    assert manifest["target"] == "windows-x64"
    assert manifest["entry_point"] == "scripts.launch_desktop"
    assert "twst_405.txt" not in manifest["files"]
    assert "twst_405.zip" not in manifest["files"]
