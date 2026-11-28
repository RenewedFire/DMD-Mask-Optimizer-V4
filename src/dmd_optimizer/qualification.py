"""Release-gate reporting for the immutable Twister qualification input."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import subprocess
import sys
from pathlib import Path


@dataclass(frozen=True)
class QualificationReport:
    status: str
    gates: dict[str, str]

    def write(self, output: Path) -> Path:
        output.mkdir(parents=True, exist_ok=True)
        path = output / "qualification.json"
        path.write_text(json.dumps({"status": self.status, "gates": self.gates}, sort_keys=True), encoding="utf-8")
        return path


def qualify(build: Path, fixtures: Path, output: Path, *, budget_seconds: float = 1800) -> QualificationReport:
    """Report readiness without substituting a dynamic source for the locked corpus."""
    corpus = Path(fixtures) / "twst_405.txt"
    expected = "f711aec5d42fdc423ca02bfd2c8f05c158afaee27a97acdbf59d532b81095b11"
    corpus_ok = corpus.is_file() and hashlib.sha256(corpus.read_bytes()).hexdigest() == expected
    root = Path(__file__).resolve().parents[2]
    bounded = root / "scripts" / "run_bounded_job.py"
    corpus_db = root / "artifacts" / "task6-static-final" / "test_twister_dump_import_and_r0" / "twister-corpus" / "corpus.sqlite3"
    solution = root / "artifacts" / "task10-static-solve-02" / "solution.json"
    task11 = root / "artifacts" / "task11-direct-reopen-export-probe-02" / "result.json"
    bounded_ok = False
    if bounded.is_file() and corpus_db.is_file() and solution.is_file():
        completed = subprocess.run([sys.executable, str(bounded), "--corpus", str(corpus_db), "--solution", str(solution),
                                    "--output", str(Path(output) / "bounded"), "--budget-seconds", str(budget_seconds)],
                                   cwd=root, text=True, capture_output=True, check=False)
        bounded_ok = completed.returncode == 0 and json.loads(completed.stdout).get("checkpoint_digest") is not None
    editable_ok = False
    if task11.is_file():
        document = json.loads(task11.read_text(encoding="utf-8"))
        response = document.get("response", {})
        editable_ok = response.get("status") == "ok" and response.get("observations", {}).get("decoder_loaded_export") is True
    gates = {
        "package": "pass" if Path(build).exists() else "blocked",
        "fixed_corpus": "pass" if corpus_ok else "blocked",
        "bounded_run": "pass" if bounded_ok else "blocked",
        "editable_project": "pass" if editable_ok else "blocked",
    }
    status = "pass" if all(value == "pass" for value in gates.values()) else "blocked"
    report = QualificationReport(status, gates)
    report.write(Path(output))
    return report
