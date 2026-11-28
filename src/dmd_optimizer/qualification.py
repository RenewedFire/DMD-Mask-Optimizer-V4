"""Release-gate reporting through the same immutable static pipeline as the UI."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace

from dmd_optimizer.pipeline import PipelineIdentityError, StaticPipelineRequest, run_static_pipeline


@dataclass(frozen=True)
class QualificationReport:
    status: str
    gates: dict[str, str]

    def write(self, output: Path) -> Path:
        output.mkdir(parents=True, exist_ok=True)
        path = output / "qualification.json"
        path.write_text(json.dumps({"status": self.status, "gates": self.gates}, sort_keys=True), encoding="utf-8")
        return path


class _Stop:
    def stopped(self) -> bool:
        return False


def _profile(solution: Path):
    document = json.loads(solution.read_text(encoding="utf-8"))
    return SimpleNamespace(profile_sha256=document["profile_sha256"], mask_cap=64)


def _request(fixtures: Path, output: Path) -> StaticPipelineRequest:
    root = Path(__file__).resolve().parents[2]
    solution = root / "artifacts" / "task10-static-solve-02" / "solution.json"
    return StaticPipelineRequest(
        Path(fixtures) / "twst_405.txt",
        root / "artifacts" / "task6-static-final" / "test_twister_dump_import_and_r0" / "twister-corpus",
        root / "artifacts" / "task9-static-analysis-02" / "families.json",
        root / "artifacts" / "task9-static-analysis-02" / "options.json",
        solution,
        Path(output) / "pipeline",
        _profile(solution),
        corpus_revision=json.loads(solution.read_text(encoding="utf-8"))["revision_digest"],
    )


def qualify(build: Path, fixtures: Path, output: Path, *, budget_seconds: float = 1800) -> QualificationReport:
    """Run one static handoff; cached editor JSON never counts as a release result."""
    corpus = Path(fixtures) / "twst_405.txt"
    expected = "f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11"
    corpus_ok = corpus.is_file() and hashlib.sha256(corpus.read_bytes()).hexdigest() == expected
    pipeline = None
    pipeline_error = None
    if corpus_ok:
        try:
            pipeline = run_static_pipeline(_request(fixtures, output), deadline=time.monotonic() + budget_seconds, stop=_Stop())
        except (PipelineIdentityError, OSError, ValueError) as error:
            pipeline_error = str(error)
    gates = {
        "package": "pass" if Path(build).exists() else "blocked",
        "fixed_corpus": "pass" if corpus_ok else "blocked",
        "identity": "pass" if pipeline is not None else "blocked",
        "pipeline": "pass" if pipeline is not None else "blocked",
        "project": "pass" if pipeline is not None and pipeline.project_path is not None else "blocked",
        "coverage": "pass" if pipeline is not None and pipeline.verified_revision else "blocked",
        "capacity": "pass" if pipeline is not None else "blocked",
        "deadline": "pass" if pipeline is not None else "blocked",
        "cancel": "blocked",
        "resume": "blocked",
    }
    status = "pass" if all(value == "pass" for value in gates.values()) else "blocked"
    report = QualificationReport(status, gates)
    path = report.write(Path(output))
    if pipeline_error:
        document = json.loads(path.read_text(encoding="utf-8"))
        document["pipeline_error"] = pipeline_error
        path.write_text(json.dumps(document, sort_keys=True), encoding="utf-8")
    return report
