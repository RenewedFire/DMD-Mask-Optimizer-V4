"""Strict, static-only handoff for the optimizer's immutable artifacts."""

from __future__ import annotations

import hashlib
import json
import os
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Protocol

from dmd_optimizer.corpus.store import CorpusError, read_capture_metadata, read_revision
from dmd_optimizer.families.manifest import ManifestError as FamilyManifestError, read_family_set
from dmd_optimizer.masks.manifest import ManifestError as OptionManifestError, read_option_pool
from dmd_optimizer.solve.model import SolveError
from dmd_optimizer.solve.manifest import read_solve_result
from dmd_optimizer.export.compile import compile_selection
from dmd_optimizer.export.preflight import preflight
from dmd_optimizer.export.publish import publish_diagnostic
from dmd_optimizer.controller.model import InputIdentity
from dmd_optimizer.controller.run import JobStages, StageOutcome


class StopToken(Protocol):
    def stopped(self) -> bool: ...


class PipelineIdentityError(ValueError):
    """One of the immutable source artifacts cannot participate in this run."""


@dataclass(frozen=True)
class StaticPipelineRequest:
    canonical_dump: Path
    corpus_path: Path
    family_manifest: Path
    option_manifest: Path
    solution_manifest: Path
    output_dir: Path
    profile: Any
    native_evidence: Path | None = None
    corpus_revision: str | None = None


@dataclass(frozen=True)
class PipelineProgress:
    stage: str
    corpus_revision: str | None = None


@dataclass(frozen=True)
class PipelineResult:
    corpus_revision: str
    manifest_path: Path
    export_status: str = "not-published"
    project_path: Path | None = None
    report_path: Path | None = None
    companion_folder: Path | None = None
    verified_revision: str | None = None
    pending_frames: int = 0
    diagnostics: dict[str, Any] = field(default_factory=dict)


class _NeverStop:
    def stopped(self) -> bool:
        return False


def _sha256(path: Path, artifact: str) -> str:
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError as error:
        raise PipelineIdentityError(f"{artifact} is unavailable: {path}") from error


def _require_running(stop: StopToken, deadline: float) -> None:
    if stop.stopped():
        raise PipelineIdentityError("pipeline cancelled before validation")
    if time.monotonic() >= deadline:
        raise PipelineIdentityError("pipeline deadline elapsed before validation")


def _load_chain(request: StaticPipelineRequest, stop: StopToken, deadline: float):
    _require_running(stop, deadline)
    dump_sha256 = _sha256(request.canonical_dump, "dump")
    try:
        revision = read_revision(request.corpus_path, request.corpus_revision)
        sources = read_capture_metadata(request.corpus_path, revision.digest)
    except (CorpusError, OSError) as error:
        raise PipelineIdentityError(f"corpus is invalid: {error}") from error
    if not sources or any(source.source.source_sha256 != dump_sha256 for source in sources):
        raise PipelineIdentityError("dump identity does not match corpus provenance")
    profile_sha256 = getattr(request.profile, "profile_sha256", None)
    if not isinstance(profile_sha256, str):
        raise PipelineIdentityError("profile identity is unavailable")
    if any(source.source.profile_sha256 != profile_sha256 for source in sources):
        raise PipelineIdentityError("corpus profile does not match request profile")
    _require_running(stop, deadline)
    try:
        families = read_family_set(request.family_manifest)
    except (FamilyManifestError, OSError) as error:
        raise PipelineIdentityError(f"families artifact is invalid: {error}") from error
    if families.revision_digest != revision.digest or families.profile_sha256 != profile_sha256:
        raise PipelineIdentityError("families identity does not match corpus or profile")
    _require_running(stop, deadline)
    try:
        options = read_option_pool(request.option_manifest)
    except (OptionManifestError, OSError) as error:
        raise PipelineIdentityError(f"options artifact is invalid: {error}") from error
    if (options.revision_digest, options.family_digest, options.profile_sha256) != (revision.digest, families.digest, profile_sha256):
        raise PipelineIdentityError("options identity does not match families, corpus, or profile")
    _require_running(stop, deadline)
    try:
        solution = read_solve_result(request.solution_manifest, pool_path=request.option_manifest, profile=request.profile)
    except (SolveError, OSError, ValueError) as error:
        raise PipelineIdentityError(f"solution artifact is invalid: {error}") from error
    if not solution.assignment:
        raise PipelineIdentityError("solution has zero solver choices")
    if (solution.revision_digest, solution.family_digest, solution.pool_digest, solution.profile_sha256) != (revision.digest, families.digest, options.digest, profile_sha256):
        raise PipelineIdentityError("solution identity does not match options, families, corpus, or profile")
    return dump_sha256, revision, families, options, solution


def _manifest_payload(request: StaticPipelineRequest, *, dump_sha256: str, revision, families, options, solution) -> bytes:
    payload = {
        "schema_version": 1,
        "kind": "static-pipeline-manifest",
        "canonical_dump": {"path": str(Path(request.canonical_dump).resolve()), "sha256": dump_sha256},
        "corpus": {"path": str(Path(request.corpus_path).resolve()), "revision": revision.digest,
                   "occurrences": revision.occurrence_count, "unique_frames": revision.unique_frame_count},
        "families": {"path": str(Path(request.family_manifest).resolve()), "digest": families.digest},
        "options": {"path": str(Path(request.option_manifest).resolve()), "digest": options.digest},
        "solution": {"path": str(Path(request.solution_manifest).resolve()), "digest": solution.digest,
                     "choices": len(solution.assignment), "status": solution.status},
        "profile_sha256": families.profile_sha256,
    }
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _native_project(evidence_path: Path | None, dump_sha256: str) -> tuple[Path | None, str]:
    if evidence_path is None:
        return None, "no native evidence supplied"
    try:
        evidence = json.loads(Path(evidence_path).read_text(encoding="utf-8"))
        if evidence.get("canonical_dump_sha256") != dump_sha256:
            return None, "native evidence dump identity mismatch"
        project = Path(evidence["project_path"])
        files = evidence["files"]
        if not project.is_file() or not isinstance(files, list) or not files:
            return None, "native evidence project output is missing"
        for item in files:
            path = Path(item["path"])
            if not path.is_file() or _sha256(path, "native evidence") != item["sha256"]:
                return None, "native evidence output hash mismatch"
        if project not in {Path(item["path"]) for item in files}:
            return None, "native evidence does not inventory its project"
        return project, "native evidence and outputs rehashed"
    except (OSError, KeyError, TypeError, json.JSONDecodeError, PipelineIdentityError):
        return None, "native evidence is invalid"


def run_static_pipeline(request: StaticPipelineRequest, *, deadline: float, stop: StopToken,
                        progress: Callable[[PipelineProgress], None] | None = None) -> PipelineResult:
    """Validate one immutable handoff and persist its identity before publication."""
    if deadline <= 0:
        raise PipelineIdentityError("pipeline deadline must be a future monotonic timestamp")
    if progress:
        progress(PipelineProgress("baseline"))
    dump_sha256, revision, families, options, solution = _load_chain(request, stop, deadline)
    if progress:
        progress(PipelineProgress("analyze", revision.digest))
    decision = preflight(solution, options, families, revision_digest=revision.digest)
    selection = compile_selection(solution, options, families, decision, request.corpus_path)
    project_path, native_reason = _native_project(request.native_evidence, dump_sha256)
    reasons = decision.reasons or ("static diagnostic publication; native project linkage not established",)
    record = publish_diagnostic(selection, request.output_dir, reasons=reasons,
                                run_id=f"static-{uuid.uuid4().hex[:12]}",
                                extra_files={"pipeline-manifest.json": _manifest_payload(
                                    request, dump_sha256=dump_sha256, revision=revision, families=families,
                                    options=options, solution=solution)})
    manifest_path = record.folder / "pipeline-manifest.json"
    return PipelineResult(
        corpus_revision=revision.digest,
        manifest_path=manifest_path,
        export_status="verified-static-project" if project_path is not None else record.status,
        project_path=project_path,
        report_path=record.folder / "report.html",
        companion_folder=record.folder,
        verified_revision=revision.digest,
        diagnostics={"canonical_dump_sha256": dump_sha256, "family_digest": families.digest,
                     "option_digest": options.digest, "solution_digest": solution.digest,
                     "native_project_reason": native_reason},
    )


def pipeline_identity(request: StaticPipelineRequest) -> InputIdentity:
    """Validate the immutable chain before a controller accepts a prior run."""
    _, revision, families, options, _ = _load_chain(request, _NeverStop(), float("inf"))
    metadata = read_capture_metadata(request.corpus_path, revision.digest)
    return InputIdentity(metadata[0].source.rom_sha256, families.profile_sha256, revision.digest,
                         (("families", families.algorithm_version), ("options", options.algorithm_version),
                          ("solver", "mask-cover-v1")))


def make_static_stages(request: StaticPipelineRequest) -> JobStages:
    """Adapt one static pipeline run to the controller's checkpoint lifecycle."""
    result: PipelineResult | None = None
    stop: StopToken = _NeverStop()

    def bind_stop(token: StopToken) -> None:
        nonlocal stop
        stop = token

    def get(deadline: float) -> PipelineResult:
        nonlocal result
        if result is None:
            result = run_static_pipeline(request, deadline=deadline, stop=stop)
        return result

    def outcome(deadline: float) -> StageOutcome:
        current = get(deadline)
        manifest = {"pipeline_manifest": str(current.manifest_path),
                    "report_path": str(current.report_path) if current.report_path else "",
                    "companion_folder": str(current.companion_folder) if current.companion_folder else ""}
        if current.project_path is not None:
            manifest["project_path"] = str(current.project_path)
        return StageOutcome(verified_revision=current.verified_revision,
                            pending_frames=tuple(str(index) for index in range(current.pending_frames)),
                            export_status=current.export_status,
                            diagnostics={"pipeline_manifest": str(current.manifest_path), "manifest": manifest,
                                         "pipeline_report": str(current.report_path) if current.report_path else "",
                                         "pipeline_folder": str(current.companion_folder) if current.companion_folder else ""})

    return JobStages(baseline=outcome, analyze=outcome, solve=outcome, verify=outcome, publish=outcome,
                     identity=pipeline_identity(request), stop_binder=bind_stop)
