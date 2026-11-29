from __future__ import annotations

import hashlib
import json
import time
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from dmd_optimizer.corpus.store import Capture, append_capture
from dmd_optimizer.corpus.store import iter_occurrences
from dmd_optimizer.families.infer import _digest
from dmd_optimizer.families.manifest import write_family_set
from dmd_optimizer.families.model import Family, FamilySet
from dmd_optimizer.masks.manifest import write_option_pool
from dmd_optimizer.masks.model import MaskOption, OptionPool, option_pool_digest
from dmd_optimizer.solve import solve, write_solve_result


class NeverStop:
    def stopped(self) -> bool:
        return False


def _write_chain(tmp_path: Path):
    dump = tmp_path / "twst_405.txt"
    dump.write_bytes(b"locked Twister corpus\n")
    dump_sha256 = hashlib.sha256(dump.read_bytes()).hexdigest()
    rom_sha256 = "a" * 64
    profile_sha256 = "b" * 64
    corpus = tmp_path / "corpus"
    capture = Capture(
        dump_sha256, dump.name, "ColorizingDMD", None, {}, True, 2, 2, 4,
        "native-u8", "identity-v1", "ticks", {"grammar": "test-v1"}, rom_sha256, profile_sha256,
    )
    from dmd_optimizer.capture.text_dump import OccurrenceInput

    revision = append_capture(corpus, capture, (
        OccurrenceInput(0, 0, 0, None, "final-unknown", 0, 4, 1, b"\x00\x00\x00\x00"),
    ))
    frame_id = next(iter_occurrences(corpus, revision.digest)).frame_id
    family = Family("family", "observed-only", "c", "l", "a", frame_id, (frame_id,),
                    (b"\x00\x00\x00\x00",), (), (0, 1, 2, 3), (), None)
    semantic = {"schema_version": 1, "algorithm_version": "finite-families-v1", "revision_digest": revision.digest,
                "profile_sha256": profile_sha256, "families": (family,), "assignments": (), "unresolved": ()}
    families = FamilySet(1, "finite-families-v1", revision.digest, profile_sha256, (family,), (), (), _digest(semantic))
    families_path = tmp_path / "families.json"
    write_family_set(families, families_path)
    option = MaskOption("option", "family", frame_id, None, None, 1, False, 1, 0, "domain")
    pool = OptionPool(1, "mask-candidates-v1", revision.digest, families.digest, profile_sha256, "scope", (256, 64), (option,), (), (), True, "")
    pool = replace(pool, digest=option_pool_digest(pool))
    options_path = tmp_path / "options.json"
    write_option_pool(pool, options_path)
    profile = SimpleNamespace(profile_sha256=profile_sha256, mask_cap=64)
    solution = solve(pool, profile, NeverStop(), families=families, time_limit_seconds=1)
    solution_path = tmp_path / "solution.json"
    write_solve_result(solution, solution_path, pool_path=options_path, profile=profile)
    return dump, corpus, families_path, options_path, solution_path, profile, revision


def _request(tmp_path: Path):
    from dmd_optimizer.pipeline import StaticPipelineRequest

    dump, corpus, families, options, solution, profile, revision = _write_chain(tmp_path)
    return StaticPipelineRequest(dump, corpus, families, options, solution, tmp_path / "runs", profile), revision


def test_static_pipeline_persists_one_matching_identity_chain(tmp_path: Path):
    from dmd_optimizer.pipeline import run_static_pipeline

    request, revision = _request(tmp_path)
    result = run_static_pipeline(request, deadline=time.monotonic() + 1.0, stop=NeverStop())

    assert result.corpus_revision == revision.digest
    assert result.manifest_path.is_file()
    assert result.diagnostics["solution_digest"]
    assert result.diagnostics["canonical_dump_sha256"] == hashlib.sha256(request.canonical_dump.read_bytes()).hexdigest()


@pytest.mark.parametrize("artifact", ("dump", "families", "options", "solution"))
def test_static_pipeline_blocks_each_identity_mismatch_before_publication(tmp_path: Path, artifact: str):
    from dmd_optimizer.pipeline import PipelineIdentityError, run_static_pipeline

    request, _ = _request(tmp_path)
    if artifact == "dump":
        request.canonical_dump.write_bytes(b"different locked input")
    elif artifact == "families":
        raw = request.family_manifest.read_text(encoding="utf-8")
        request.family_manifest.write_text(raw.replace('"revision_digest":"', '"revision_digest":"x', 1), encoding="utf-8")
    elif artifact == "options":
        request.option_manifest.unlink()
    else:
        request.solution_manifest.unlink()

    with pytest.raises(PipelineIdentityError, match=artifact):
        run_static_pipeline(request, deadline=time.monotonic() + 1.0, stop=NeverStop())


def test_static_pipeline_blocks_zero_choice_solution(tmp_path: Path):
    from dmd_optimizer.pipeline import PipelineIdentityError, run_static_pipeline

    request, _ = _request(tmp_path)
    request.solution_manifest.write_text("{}", encoding="utf-8")

    with pytest.raises(PipelineIdentityError, match="solution"):
        run_static_pipeline(request, deadline=time.monotonic() + 1.0, stop=NeverStop())


def test_static_pipeline_publishes_reconciled_diagnostic_bundle(tmp_path: Path):
    from dmd_optimizer.pipeline import run_static_pipeline

    request, _ = _request(tmp_path)
    result = run_static_pipeline(request, deadline=time.monotonic() + 1.0, stop=NeverStop())

    assert result.export_status == "diagnostic-only"
    assert result.project_path is None
    assert (result.companion_folder / "coverage.json").is_file()
    assert (result.companion_folder / "frame_mapping.csv").is_file()
    assert (result.companion_folder / "verification.json").is_file()
    assert (result.companion_folder / "inventory.json").is_file()


def test_static_pipeline_links_only_rehashed_matching_native_evidence(tmp_path: Path):
    from dmd_optimizer.pipeline import StaticPipelineRequest, run_static_pipeline

    request, _ = _request(tmp_path)
    project = tmp_path / "twst_405.cRZ"
    project.write_bytes(b"native project")
    evidence = tmp_path / "task11-evidence.json"
    evidence.write_text(json.dumps({
        "canonical_dump_sha256": hashlib.sha256(request.canonical_dump.read_bytes()).hexdigest(),
        "project_path": str(project),
        "files": [{"path": str(project), "sha256": hashlib.sha256(project.read_bytes()).hexdigest()}],
    }), encoding="utf-8")
    request = replace(request, native_evidence=evidence)

    result = run_static_pipeline(request, deadline=time.monotonic() + 1.0, stop=NeverStop())

    assert result.export_status == "verified-static-project"
    assert result.project_path == project


def test_static_pipeline_rejects_mismatched_or_missing_native_project_evidence(tmp_path: Path):
    from dmd_optimizer.pipeline import run_static_pipeline

    request, _ = _request(tmp_path)
    evidence = tmp_path / "task11-evidence.json"
    evidence.write_text(json.dumps({
        "canonical_dump_sha256": "0" * 64,
        "project_path": str(tmp_path / "missing.cRZ"),
        "files": [{"path": str(tmp_path / "missing.cRZ"), "sha256": "0" * 64}],
    }), encoding="utf-8")
    request = replace(request, native_evidence=evidence)

    result = run_static_pipeline(request, deadline=time.monotonic() + 1.0, stop=NeverStop())

    assert result.export_status == "diagnostic-only"
    assert result.project_path is None
    assert "native evidence" in result.diagnostics["native_project_reason"]
