"""Conservative recognition-family inference over immutable corpus revisions."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Sequence

from dmd_optimizer.corpus import CorpusError, Revision, iter_occurrences, read_capture_metadata, read_frames, read_revision
from dmd_optimizer.explore.coverage import CoverageReport

from .model import ComplementIndices, Family, FamilySet, FieldEvidence, OccurrenceKey
from .fields import FieldError, render_domain

_ALGORITHM = "finite-families-v2-compact"
_LEGACY_ALGORITHM = "finite-families-v1"
_STATIC_CLUSTER_DENOMINATOR = 64


class FamilyError(ValueError):
    pass


def _canonical(value: object) -> bytes:
    def default(item: object):
        if is_dataclass(item):
            return asdict(item)
        if isinstance(item, bytes):
            return {"bytes": item.hex()}
        raise TypeError(f"not canonical JSON: {type(item).__name__}")
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=default).encode("utf-8")


def _digest(value: object) -> str:
    return hashlib.sha256(_canonical(value)).hexdigest()


def compact_semantic(*, revision_digest, profile_sha256, families, assignments, unresolved):
    """Digest v2 exact families by immutable frame IDs, not copied pixels."""
    encoded = []
    for family in families:
        domain = ("corpus-frames", family.observed_frame_ids) if family.status in {"observed-only", "observed-clustered"} else family.domain_pixels
        compared = ("all-except", family.must_compare.size, family.must_compare.excluded) if isinstance(family.must_compare, ComplementIndices) else family.must_compare
        encoded.append((family.family_id, family.status, family.context, family.layout_id, family.animation_state,
                        family.reference_frame_id, family.observed_frame_ids, domain, family.required_ignore,
                        compared, family.evidence_ids, family.reason, family.shape_required_ignore))
    return {"schema_version": 1, "algorithm_version": _ALGORITHM, "revision_digest": revision_digest,
            "profile_sha256": profile_sha256, "families": tuple(encoded), "assignments": assignments,
            "unresolved": unresolved}


def _scope(revision: Revision, project: Path, coverage: CoverageReport):
    if coverage.revision_digest != revision.digest:
        raise FamilyError("coverage revision does not match requested revision")
    try:
        stored = read_revision(project, revision.digest)
        metadata = read_capture_metadata(project, revision.digest)
    except CorpusError as error:
        raise FamilyError(str(error)) from error
    if stored != revision or coverage.capture_count != revision.capture_count or coverage.occurrence_count != revision.occurrence_count:
        raise FamilyError("coverage counts do not match revision")
    profiles = {item.source.profile_sha256 for item in metadata}
    if profiles != {coverage.profile_sha256}:
        raise FamilyError("coverage profile does not match revision")
    roms = {item.source.rom_sha256 for item in metadata}
    if roms != {coverage.rom_sha256}:
        raise FamilyError("coverage ROM does not match revision")
    training, validation = set(coverage.training_sessions), set(coverage.validation_sessions)
    if training & validation:
        raise FamilyError("coverage training and validation sessions overlap")
    rows = tuple(iter_occurrences(project, revision.digest))
    sessions = {(row.capture_id, row.session) for row in rows}
    if not training <= sessions or not validation <= sessions:
        raise FamilyError("coverage names an unknown session")
    return rows, training


def _family_id(frame_ids: tuple[str, ...], context: str, layout: str, animation: str) -> str:
    return _digest([_ALGORITHM, context, layout, animation, frame_ids])


def _within_hamming_limit(left: bytes, right: bytes, limit: int) -> bool:
    """Compare only until a candidate can no longer be a layout match."""
    differences = 0
    for left_value, right_value in zip(left, right):
        if left_value != right_value:
            differences += 1
            if differences > limit:
                return False
    return True


def _global_clusters(rows, payloads: dict[str, bytes]) -> tuple[tuple[object, ...], ...]:
    """Find recurring layouts across the whole corpus, independent of time.

    Several deterministic sparse projections cheaply propose near-identical
    layouts; every proposed edge is then checked against the complete native
    frame.  The projections only save work—they never establish a family.
    """
    frame_ids = tuple(sorted({row.frame_id for row in rows}))
    if not frame_ids:
        return ()
    size = len(payloads[frame_ids[0]])
    sample_size = max(1, min(64, size // 8))
    parent = {frame_id: frame_id for frame_id in frame_ids}

    def root(frame_id):
        while parent[frame_id] != frame_id:
            parent[frame_id] = parent[parent[frame_id]]
            frame_id = parent[frame_id]
        return frame_id

    def join(left, right):
        left, right = root(left), root(right)
        if left != right:
            parent[max(left, right)] = min(left, right)

    limit = max(1, size // _STATIC_CLUSTER_DENOMINATOR)
    checked: set[tuple[str, str]] = set()
    shape_payloads = {frame_id: bytes(bool(value) for value in payloads[frame_id]) for frame_id in frame_ids}
    for comparison_payloads in (payloads, shape_payloads):
        buckets: dict[tuple[int, bytes], list[str]] = {}
        for ordinal in range(8):
            positions = tuple((ordinal + index * 131) % size for index in range(sample_size))
            for frame_id in frame_ids:
                signature = bytes(comparison_payloads[frame_id][index] for index in positions)
                bucket = buckets.setdefault((ordinal, signature), [])
                if len(bucket) <= 512:
                    bucket.append(frame_id)
        for bucket in buckets.values():
            if len(bucket) > 512:
                continue
            for offset, left in enumerate(bucket):
                for right in bucket[offset + 1:]:
                    pair = (left, right) if left < right else (right, left)
                    # A pair may already have been accepted by raw comparison,
                    # but must still be checked once under binary shape rules.
                    checked_key = (id(comparison_payloads), pair)
                    if checked_key in checked:
                        continue
                    checked.add(checked_key)
                    if _within_hamming_limit(comparison_payloads[left], comparison_payloads[right], limit):
                        join(left, right)
    components: dict[str, set[str]] = {}
    for frame_id in frame_ids:
        components.setdefault(root(frame_id), set()).add(frame_id)
    # Rows belong to exactly one component.  Build that mapping once instead
    # of scanning every occurrence for every component.
    grouped_rows = {component: [] for component in components}
    for row in rows:
        grouped_rows[root(row.frame_id)].append(row)
    return tuple(tuple(grouped_rows[component]) for component in components)


def infer(revision: Revision, evidence: Sequence[FieldEvidence], *, project: Path, coverage: CoverageReport) -> FamilySet:
    """Return exact fallbacks, promoting only evidence whose domain reproduces input frames."""
    rows, training = _scope(revision, project, coverage)
    selected = [row for row in rows if (row.capture_id, row.session) in training]
    payloads = read_frames(project, (row.frame_id for row in selected))
    claimed: set[OccurrenceKey] = set()
    promoted: list[tuple[Family, tuple[OccurrenceKey, ...]]] = []
    families: list[Family] = []
    unresolved: list[tuple[str, str]] = []
    for item in sorted(evidence, key=lambda item: item.evidence_id):
        if item.revision_digest != revision.digest or item.source_kind not in {"synthetic-renderer", "rom-renderer"}:
            unresolved.append((item.evidence_id, "invalid-evidence-identity")); continue
        if any(key in claimed for key in item.occurrence_keys):
            unresolved.append((item.evidence_id, "conflicting-occurrence-expectation")); continue
        frame_ids = set(item.member_frame_ids)
        selected_by_key = {OccurrenceKey(row.capture_id, row.index): row for row in selected}
        if not item.occurrence_keys or not frame_ids or any(key not in selected_by_key for key in item.occurrence_keys):
            unresolved.append((item.evidence_id, "outside-training-scope")); continue
        if any(selected_by_key[key].frame_id not in frame_ids for key in item.occurrence_keys):
            unresolved.append((item.evidence_id, "occurrence-does-not-match-member")); continue
        if not frame_ids <= set(payloads):
            unresolved.append((item.evidence_id, "member-outside-training-scope")); continue
        if item.source_kind == "rom-renderer" and (len(item.source_digest) != 64 or any(char not in "0123456789abcdef" for char in item.source_digest) or not item.provenance.startswith("verified-rom-renderer:")):
            unresolved.append((item.evidence_id, "unverified-rom-renderer")); continue
        if item.template_frame_id not in payloads:
            unresolved.append((item.evidence_id, "unknown-template-frame")); continue
        source = next((meta.source for meta in read_capture_metadata(project, revision.digest)), None)
        try:
            domain = render_domain(payloads[item.template_frame_id], item.fields, item.joint_values,
                                   width=source.width, height=source.height, native_shades=source.native_shades)
        except FieldError:
            unresolved.append((item.evidence_id, "does-not-reproduce-observations")); continue
        observed = {payloads[frame_id] for frame_id in frame_ids if frame_id in payloads}
        if not observed or not observed <= set(domain):
            unresolved.append((item.evidence_id, "does-not-reproduce-observations")); continue
        required_ignore = tuple(index for index in range(len(domain[0])) if len({frame[index] for frame in domain}) > 1)
        family_id = _family_id(tuple(sorted(frame_ids)), item.context, item.layout_id, item.animation_state)
        must_compare = tuple(index for index in range(len(domain[0])) if index not in set(required_ignore))
        promoted.append((Family(family_id, "established-finite", item.context, item.layout_id, item.animation_state,
                                min(frame_ids), tuple(sorted(frame_ids)), tuple(dict.fromkeys(domain)), required_ignore,
                                must_compare, (item.evidence_id,), None), item.occurrence_keys))
        claimed.update(item.occurrence_keys)
    remaining_rows = [row for row in selected if OccurrenceKey(row.capture_id, row.index) not in claimed]
    clustered: list[tuple[Family, tuple[OccurrenceKey, ...]]] = []
    unclustered = {}
    for cluster in _global_clusters(remaining_rows, payloads):
        frame_ids = tuple(sorted({row.frame_id for row in cluster}))
        keys = tuple(OccurrenceKey(row.capture_id, row.index) for row in cluster)
        if len(frame_ids) < 2:
            for row in cluster:
                unclustered.setdefault(row.frame_id, []).append(OccurrenceKey(row.capture_id, row.index))
            continue
        domain = tuple(payloads[frame_id] for frame_id in frame_ids)
        # Native-shade variation is dynamic for normal comparison. Shape mode
        # gets a separate lit/unlit mask, retaining static layout pixels whose
        # brightness changes.
        required_ignore = tuple(index for index in range(len(domain[0])) if len({frame[index] for frame in domain}) > 1)
        shape_required_ignore = tuple(index for index in range(len(domain[0])) if len({bool(frame[index]) for frame in domain}) > 1)
        must_compare = ComplementIndices(len(domain[0]), required_ignore)
        layout = f"global-layout-{max(1, len(domain[0]) // _STATIC_CLUSTER_DENOMINATOR)}"
        family_id = _family_id(frame_ids, "static-global", layout, "observed")
        clustered.append((Family(family_id, "observed-clustered", "static-global", layout, "observed",
                                 frame_ids[0], frame_ids, domain, required_ignore, must_compare,
                                 (), "static-global-layout", shape_required_ignore), keys))
    for frame_id in sorted(unclustered):
        pixels = payloads[frame_id]
        family_id = _family_id((frame_id,), "exact", "exact", "exact")
        all_positions = ComplementIndices(len(pixels), ())
        families.append(Family(family_id, "observed-only", "exact", "exact", "exact", frame_id, (frame_id,),
                               (pixels,), (), all_positions, (), None))
    assignments = [(key, family.family_id) for family, keys in promoted for key in keys]
    assignments.extend((key, family.family_id) for family, keys in clustered for key in keys)
    assignments.extend((key, _family_id((frame_id,), "exact", "exact", "exact"))
                       for frame_id, keys in unclustered.items() for key in keys)
    assignments = tuple(sorted(assignments))
    families.extend(family for family, _ in promoted)
    families.extend(family for family, _ in clustered)
    frozen_families = tuple(sorted(families, key=lambda item: item.family_id))
    semantic = compact_semantic(revision_digest=revision.digest, profile_sha256=coverage.profile_sha256,
                                families=frozen_families, assignments=assignments, unresolved=tuple(sorted(unresolved)))
    return FamilySet(1, _ALGORITHM, revision.digest, coverage.profile_sha256, frozen_families,
                     assignments, tuple(sorted(unresolved)), _digest(semantic))
