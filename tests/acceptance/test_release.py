from pathlib import Path

from dmd_optimizer.qualification import qualify


def test_qualification_reports_blocked_when_fixed_corpus_is_missing(tmp_path):
    report = qualify(tmp_path / "build", tmp_path / "fixtures", tmp_path / "out", budget_seconds=1)

    assert report.status == "blocked"
    assert report.gates["fixed_corpus"] == "blocked"
