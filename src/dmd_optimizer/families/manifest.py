"""Canonical family-set publication for the next optimization stage."""

from __future__ import annotations

import json
import os
from dataclasses import asdict
from pathlib import Path

from .infer import _ALGORITHM, _LEGACY_ALGORITHM, _digest, compact_semantic
from .model import ComplementIndices, Family, FamilySet, OccurrenceKey
from dmd_optimizer.corpus import read_frames


class ManifestError(ValueError):
    pass


def _jsonable(value):
    if isinstance(value, bytes):
        return {"bytes": value.hex()}
    if isinstance(value, tuple):
        return [_jsonable(item) for item in value]
    if isinstance(value, list):
        return [_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {key: _jsonable(item) for key, item in value.items()}
    return value


def _payload(value: FamilySet, path: Path) -> dict:
    payload = {
        "schema_version": value.schema_version,
        "algorithm_version": value.algorithm_version,
        "revision_digest": value.revision_digest,
        "profile_sha256": value.profile_sha256,
        "families": [],
        "assignments": [
            [{"capture_id": key.capture_id, "index": key.index}, family_id]
            for key, family_id in value.assignments
        ],
        "unresolved": _jsonable(value.unresolved),
        "digest": value.digest,
    }
    # Static families need no duplicated 4,096-byte payload in JSON: their
    # immutable corpus frame IDs are already part of the family.
    for source_family in value.families:
        family = _jsonable(asdict(source_family))
        if (value.algorithm_version == _ALGORITHM and (path.parent / "corpus" / "corpus.sqlite3").is_file()
                and family["status"] in {"observed-only", "observed-clustered"}
                and family["reference_frame_id"] in family["observed_frame_ids"]):
            family.pop("domain_pixels")
            family.pop("must_compare")
            family["corpus_frames"] = family["observed_frame_ids"]
        payload["families"].append(family)
    return payload


def write_family_set(families: FamilySet, path: Path) -> None:
    path = Path(path)
    payload = _payload(families, path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    os.replace(temporary, path)


def _bytes(value) -> bytes:
    if not isinstance(value, dict) or set(value) != {"bytes"} or not isinstance(value["bytes"], str):
        raise ManifestError("invalid byte payload")
    try:
        return bytes.fromhex(value["bytes"])
    except ValueError as error:
        raise ManifestError("invalid byte payload") from error


def read_family_set(path: Path) -> FamilySet:
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        if raw.get("schema_version") != 1:
            raise ManifestError("unsupported family manifest schema")
        if raw.get("algorithm_version") not in {_ALGORITHM, _LEGACY_ALGORITHM}:
            raise ManifestError("unsupported family manifest algorithm")
        manifest_path = Path(path)
        compact_ids = [frame_id for item in raw["families"] if "domain_pixels" not in item
                       for frame_id in item.get("corpus_frames", ())]
        try:
            compact_pixels = read_frames(manifest_path.parent / "corpus", compact_ids) if compact_ids else {}
        except ValueError as error:
            raise ManifestError("compact family corpus frame is unavailable") from error
        def pixels(item):
            if "domain_pixels" in item:
                return tuple(_bytes(pixel) for pixel in item["domain_pixels"])
            frame_ids = tuple(item.get("corpus_frames", ()))
            if (item.get("status") not in {"observed-only", "observed-clustered"}
                    or frame_ids != tuple(item.get("observed_frame_ids", ()))
                    or item.get("reference_frame_id") not in frame_ids):
                raise ManifestError("invalid compact family payload")
            if any(frame_id not in compact_pixels for frame_id in frame_ids):
                raise ManifestError("compact family corpus frame is unavailable")
            return tuple(compact_pixels[frame_id] for frame_id in frame_ids)
        def compared(item, domain):
            if "must_compare" not in item and item.get("status") in {"observed-only", "observed-clustered"}:
                return ComplementIndices(len(domain[0]), tuple(item["required_ignore"]))
            value = item["must_compare"]
            if isinstance(value, dict) and set(value) == {"size", "excluded"}:
                return ComplementIndices(value["size"], tuple(value["excluded"]))
            return tuple(value)
        families = tuple(
            Family(item["family_id"], item["status"], item["context"], item["layout_id"], item["animation_state"],
                   item["reference_frame_id"], tuple(item["observed_frame_ids"]), (domain := pixels(item)),
                   tuple(item["required_ignore"]), compared(item, domain), tuple(item["evidence_ids"]), item["reason"],
                   None if item.get("shape_required_ignore") is None else tuple(item["shape_required_ignore"]))
            for item in raw["families"]
        )
        assignments = tuple((OccurrenceKey(item[0]["capture_id"], item[0]["index"]), item[1]) for item in raw["assignments"])
        result = FamilySet(1, raw["algorithm_version"], raw["revision_digest"], raw["profile_sha256"], families, assignments,
                           tuple(tuple(item) for item in raw["unresolved"]), raw["digest"])
        identifiers = {item.family_id for item in families}
        if len(identifiers) != len(families):
            raise ManifestError("duplicate family ID")
        if len({key for key, _ in assignments}) != len(assignments) or any(target not in identifiers for _, target in assignments):
            raise ManifestError("invalid family assignment")
        for family in families:
            if not family.domain_pixels or len({len(pixel) for pixel in family.domain_pixels}) != 1:
                raise ManifestError("invalid family domain")
            expected = set(range(len(family.domain_pixels[0])))
            ignored, compared = set(family.required_ignore), set(family.must_compare)
            if ignored & compared or ignored | compared != expected:
                raise ManifestError(f"invalid family pixel partition: {family.family_id}")
        semantic = (compact_semantic(revision_digest=result.revision_digest, profile_sha256=result.profile_sha256,
                    families=result.families, assignments=result.assignments, unresolved=result.unresolved)
                    if result.algorithm_version == _ALGORITHM else
                    {"schema_version": 1, "algorithm_version": _LEGACY_ALGORITHM, "revision_digest": result.revision_digest,
                     "profile_sha256": result.profile_sha256, "families": result.families, "assignments": result.assignments,
                     "unresolved": result.unresolved})
        if _digest(semantic) != result.digest:
            raise ManifestError("family manifest digest mismatch")
        return result
    except (OSError, KeyError, TypeError, json.JSONDecodeError, ManifestError) as error:
        if isinstance(error, ManifestError):
            raise
        raise ManifestError(f"invalid family manifest: {path}") from error
