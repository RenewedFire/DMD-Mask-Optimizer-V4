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
        revision = read_revision(request.corpus_path)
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


def _write_manifest(request: StaticPipelineRequest, *, dump_sha256: str, revision, families, options, solution) -> Path:
    run_id = f"static-{uuid.uuid4().hex[:12]}"
    folder = Path(request.output_dir) / run_id
    if folder.exists():
        raise PipelineIdentityError(f"pipeline output already exists: {folder}")
    staging = Path(request.output_dir) / f".{run_id}.{uuid.uuid4().hex}.staging"
    try:
        staging.mkdir(parents=True, exist_ok=False)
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
        manifest = staging / "pipeline-manifest.json"
        manifest.write_text(json.dumps(payload, sort_keys=True, separators=(",", ":")), encoding="utf-8")
        os.replace(staging, folder)
        return folder / manifest.name
    except OSError as error:
        raise PipelineIdentityError(f"could not persist pipeline manifest: {error}") from error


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
    manifest_path = _write_manifest(request, dump_sha256=dump_sha256, revision=revision,
                                    families=families, options=options, solution=solution)
    return PipelineResult(
        corpus_revision=revision.digest,
        manifest_path=manifest_path,
        diagnostics={"canonical_dump_sha256": dump_sha256, "family_digest": families.digest,
                     "option_digest": options.digest, "solution_digest": solution.digest},
    )
