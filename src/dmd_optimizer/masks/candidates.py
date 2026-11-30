from __future__ import annotations
import hashlib, zlib
from dataclasses import replace
from .model import MaskOption, OptionPool, Rejection, option_pool_digest

def _digest(value: bytes) -> str: return hashlib.sha256(value).hexdigest()
def _compared(frame: bytes, ignore: bytes | None, *, shape=False) -> bytes:
    values = (1 if value else 0 for value in frame) if shape else frame
    return bytes(values) if ignore is None else bytes(value for value, masked in zip(values, ignore) if not masked)
def _mask_id(ignore: bytes, width: int, height: int) -> str:
    return _digest(width.to_bytes(4, "big") + height.to_bytes(4, "big") + ignore)


def _fingerprint_state(all_domains, *, native_shades: int, shape=False):
    frames = tuple(dict.fromkeys(pixel for domain in all_domains.values() for pixel in domain))
    if not frames:
        return (), (), {}
    width = len(frames[0])
    tokens = tuple(tuple(int.from_bytes(hashlib.blake2b(position.to_bytes(2, "big") + bytes((shade,)), digest_size=16).digest(), "big")
                         for shade in range(native_shades)) for position in range(width))
    full = {}
    for pixels in frames:
        value = 0
        for index, shade in enumerate(pixels):
            shade = int(bool(shade)) if shape else shade
            value ^= tokens[index][shade]
        full[pixels] = value
    return frames, tokens, full


def _fingerprint_index(all_domains, ignore: bytes | None, *, native_shades: int, shape=False, state=None):
    """Return exact-comparison candidates without materializing masked frames.

    XOR fingerprints are only a shortlist: callers still compare bytes before
    deciding that two masked frames are equal.  That makes the index safe even
    in the vanishingly unlikely event of a fingerprint collision.
    """
    frames, tokens, full = state or _fingerprint_state(all_domains, native_shades=native_shades, shape=shape)
    masked_positions = () if ignore is None else tuple(index for index, masked in enumerate(ignore) if masked)
    frame_signature = {}
    for pixels in frames:
        value = full[pixels]
        for index in masked_positions:
            shade = int(bool(pixels[index])) if shape else pixels[index]
            value ^= tokens[index][shade]
        frame_signature[pixels] = value
    signatures: dict[int, list[tuple[str, bytes]]] = {}
    for owner, domain in all_domains.items():
        for pixels in domain:
            signatures.setdefault(frame_signature[pixels], []).append((owner, pixels))
    return {pixels: tuple(signatures[frame_signature[pixels]]) for pixels in frames}

def check_candidate(family, reference: bytes, ignore: bytes | None, negatives: tuple[bytes,...], *, width: int, height: int, native_shades: int, shape=False, required_ignore=None, must_compare=None):
    size = width * height
    if len(reference) != size or any(value >= native_shades for value in reference): raise ValueError("invalid reference")
    if ignore is not None and (len(ignore) != size or any(value > 1 for value in ignore)): return Rejection(family.family_id, None, "invalid-bitmap", None, None, None, None)
    if ignore is not None and not any(ignore): ignore = None
    mask_id = None if ignore is None else _mask_id(ignore, width, height)
    masked = bytes(size) if ignore is None else ignore
    required_ignore = family.required_ignore if required_ignore is None else required_ignore
    must_compare = family.must_compare if must_compare is None else must_compare
    if any(masked[index] for index in must_compare): return Rejection(family.family_id, mask_id, "must-compare-violation", None, None, None, None)
    for index in required_ignore:
        if not masked[index]: return Rejection(family.family_id, mask_id, "positive-variability", None, None, None, None)
    expected = _compared(reference, ignore, shape=shape); crc = zlib.crc32(expected) & 0xffffffff
    for positive in family.domain_pixels:
        if _compared(positive, ignore, shape=shape) != expected: return Rejection(family.family_id, mask_id, "positive-variability", _digest(positive), crc, zlib.crc32(_compared(positive, ignore, shape=shape)) & 0xffffffff, positive)
    for negative in negatives:
        candidate = _compared(negative, ignore, shape=shape); actual = zlib.crc32(candidate) & 0xffffffff
        if candidate == expected: return Rejection(family.family_id, mask_id, "equal-compared-bytes", _digest(negative), crc, actual, negative)
        if actual == crc: return Rejection(family.family_id, mask_id, "crc-collision", _digest(negative), crc, actual, negative)
    domain = _digest(b"".join(family.domain_pixels))
    option_id = _digest((family.family_id + (mask_id or "unmasked") + domain + ("shape" if shape else "normal")).encode())
    return MaskOption(option_id, family.family_id, family.reference_frame_id, mask_id, ignore, crc, shape, len(family.domain_pixels), len(negatives), domain)

def generate(families, revision, profile, *, project=None, existing_masks=()):
    if families.revision_digest != revision.digest or families.profile_sha256 != profile.profile_sha256:
        raise ValueError("family identity does not match revision/profile")
    if families.schema_version != 1 or families.algorithm_version not in {"finite-families-v1", "finite-families-v2-compact"}:
        raise ValueError("unsupported family manifest")
    size = profile.width * profile.height
    for family in families.families:
        if not family.domain_pixels or any(len(pixels) != size or any(value >= profile.native_shades for value in pixels) for pixels in family.domain_pixels):
            raise ValueError("family domain does not match profile")
        if (set(family.required_ignore) & set(family.must_compare)
                or any(index < 0 or index >= size for index in (*family.required_ignore, *family.must_compare))):
            raise ValueError("family pixel partition is invalid")
    if project is not None:
        from dmd_optimizer.corpus import iter_occurrences, read_frames, read_revision
        from dmd_optimizer.families.model import OccurrenceKey

        if read_revision(project, revision.digest) != revision:
            raise ValueError("project revision does not match requested revision")
        rows = tuple(iter_occurrences(project, revision.digest))
        assignments = dict(families.assignments)
        family_by_id = {family.family_id: family for family in families.families}
        expected_keys = {OccurrenceKey(row.capture_id, row.index) for row in rows}
        if set(assignments) != expected_keys or any(target not in family_by_id for target in assignments.values()):
            raise ValueError("family assignments do not cover the corpus scope")
        pixels = read_frames(project, (row.frame_id for row in rows))
        for row in rows:
            family = family_by_id[assignments[OccurrenceKey(row.capture_id, row.index)]]
            if pixels[row.frame_id] not in family.domain_pixels:
                raise ValueError("family domain does not cover assigned corpus frame")
    options, rejections, missing = [], [], []
    ordered_families = tuple(sorted(families.families, key=lambda item: item.family_id))
    all_domains = {family.family_id: tuple(family.domain_pixels) for family in ordered_families}
    total_inputs = sum(len(domain) for domain in all_domains.values())
    requested: dict[tuple[bytes | None, bool], list] = {}
    for item in ordered_families:
        bitmap = bytearray(size)
        for index in item.required_ignore:
            bitmap[index] = 1
        own_mask = bytes(bitmap) if any(bitmap) else None
        # A required mask is the smallest safe candidate.  Do not synthesize
        # pair/triple unions from unrelated families: doing so turns a static
        # corpus into an O(families x masks x frames) search.
        masks = ((own_mask, False, item.required_ignore, item.must_compare),
                 *((mask, False, item.required_ignore, item.must_compare) for mask in existing_masks))
        shape_required_ignore = item.shape_required_ignore
        if (item.status == "observed-clustered" and shape_required_ignore is not None
                and set(shape_required_ignore) < set(item.required_ignore)):
            shape_bitmap = bytearray(size)
            for index in shape_required_ignore:
                shape_bitmap[index] = 1
            shape_ignore = bytes(shape_bitmap) if any(shape_bitmap) else None
            shape_compare = tuple(index for index in range(size) if index not in set(shape_required_ignore))
            masks += ((shape_ignore, True, shape_required_ignore, shape_compare),)
        for ignore, shape, required, compared in masks:
            masked = bytes(size) if ignore is None else ignore
            if (any(masked[index] for index in compared)
                    or any(not masked[index] for index in required)):
                continue
            requested.setdefault((ignore, shape), []).append((item, required, compared))

    accepted_by_family = {family.family_id: False for family in ordered_families}
    ordered_masks = sorted(requested, key=lambda item: (item[1], "" if item[0] is None else _mask_id(item[0], profile.width, profile.height)))
    fingerprint_states = {shape: _fingerprint_state(all_domains, native_shades=profile.native_shades, shape=shape) for shape in (False, True)}
    for ignore, shape in ordered_masks:
        shortlist = _fingerprint_index(all_domains, ignore, native_shades=profile.native_shades, shape=shape, state=fingerprint_states[shape])
        for family, required, compared in requested[(ignore, shape)]:
            result = check_candidate(family, family.domain_pixels[0], ignore, (), width=profile.width,
                                     height=profile.height, native_shades=profile.native_shades, shape=shape,
                                     required_ignore=required, must_compare=compared)
            if not isinstance(result, Rejection):
                compared = _compared(family.domain_pixels[0], ignore, shape=shape)
                conflict = next((item for item in shortlist[family.domain_pixels[0]]
                                 if item[0] != family.family_id and _compared(item[1], ignore, shape=shape) == compared), None)
                if conflict is not None:
                    owner, pixels = conflict
                    result = Rejection(family.family_id, result.mask_id, "equal-compared-bytes", _digest(pixels),
                                       result.crc32, result.crc32, pixels)
                else:
                    result = replace(result, negative_count=total_inputs - len(family.domain_pixels))
            if isinstance(result, Rejection):
                rejections.append(result)
            else:
                options.append(result)
                accepted_by_family[family.family_id] = True
    missing.extend(family_id for family_id, accepted in accepted_by_family.items() if not accepted)
    scope = _digest(b"".join(pixel for domain in all_domains.values() for pixel in domain))
    semantic = "|".join(option.option_id for option in options).encode()
    draft = OptionPool(1, "mask-candidates-v1", revision.digest, families.digest, profile.profile_sha256, scope, (256,64), tuple(options), tuple(rejections), tuple(missing), True, "")
    return replace(draft, digest=option_pool_digest(draft))
