from pathlib import Path

from dmd_optimizer.qualification import qualify


def test_qualification_reports_blocked_when_fixed_corpus_is_missing(tmp_path):
    report = qualify(tmp_path / "build", tmp_path / "fixtures", tmp_path / "out", budget_seconds=1)

    assert report.status == "blocked"
    assert report.gates["fixed_corpus"] == "blocked"


def test_qualification_does_not_treat_cached_task11_json_as_a_project_gate(tmp_path, monkeypatch):
    from dmd_optimizer.pipeline import PipelineResult
    import dmd_optimizer.qualification as qualification

    fixtures = tmp_path / "fixtures"
    fixtures.mkdir()
    (fixtures / "twst_405.txt").write_bytes(b"not the locked dump")
    monkeypatch.setattr(qualification, "run_static_pipeline", lambda *args, **kwargs: PipelineResult(
        "revision", tmp_path / "manifest.json", "diagnostic-only", companion_folder=tmp_path,
        report_path=tmp_path / "report.html", verified_revision="revision"))

    report = qualification.qualify(tmp_path / "build", fixtures, tmp_path / "out", budget_seconds=1)

    assert report.gates["project"] == "blocked"
    assert report.gates["pipeline"] == "blocked"
