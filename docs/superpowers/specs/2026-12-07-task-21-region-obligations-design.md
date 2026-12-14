# Task 21 region obligations — execution addendum

Date 2026-12-07. The user approved family refinement and merging before masking. Region analysis now produces a revised frozen family manifest before Task 21 candidate generation.

## Objective

Infer supported dynamic field regions across the existing frame inventory and enforce those regions on every custom mask option, in normal and shape modes. A score field requires a mask even when the dump contains one value or the observed binary shape is constant. Reports must distinguish established dynamic evidence, justified static status and unresolved assessment.

Stable phrases above or below a variable score can identify a recurring layout. Exposing a region under the existing full-frame mask and normal/shape flag is sufficient for that analysis. A matching phrase proposes a relationship. It does not independently establish compatibility for every frame with that phrase.

## Measured compatibility issue

The diagnostic uses the existing 3,701-family manifest and immutable corpus with no changed family or source data. Family 0193 and 0209 reference bytes differ at 236 raw and 236 binary positions. A full-width band covering rows 10 through 24 ignores 1,920 pixels and retains 2,176. Both references have identical retained bytes under normal and shape comparison.

Under the existing complete negative scope, the shape-mode proposal fails with `equal-compared-bytes` for both families. A normal-mode proposal also fails for family 0193 with an exact foreign-family witness. For family 0209 the normal-mode band fails `positive-variability`, because its two observed members also have brightness differences outside that band.

These results establish a compatibility decision before an all-family candidate foundation can be accepted. Widening a mask cannot recover a distinction already erased between two references. Required dynamic pixels cannot be re-exposed as a workaround. Additional families also match the diagnostic. Each needs its own evidence before it can join any compatibility group.

Detailed results and original-frame overlays are at `artifacts/task21-region-analysis-v1/21ra-pair-full.json` and `.html`. The proposed band is a diagnostic hypothesis. Its full field capacity has not been established.

## Approved family-freeze contract

Family IDs and membership may change during region analysis. Retain all original family identities, members and occurrence ownership as provenance. Produce a mapping from every original family to a revised recognition family. Freeze revised IDs, reference choices, domains, requirements and occurrence assignments before candidate generation. A physical mask remains reusable across multiple frozen families when their retained bytes distinguish them.

Before approving any equivalence group, inspect its complete observed domain under the proposed region, record common identifying evidence and test every foreign input. Preserve per-mode outcomes. A chain of partial pair matches cannot automatically establish a group. The complete group needs one supported interpretation and a directly checked target rule. Mixed-mode aliases need an explicit representation rather than an assumed equivalence.

This supersedes the amendment brief's pending compatibility gate. Subsequent mask search uses the existing strict foreign-family negative rule on the revised frozen families. Mask proposals cannot merge additional frozen families or change their definitions to repair a collision. Collisions involving an existing family whose complete domain is incompatible remain explicit failures.

## First deterministic inference rule

### User correction: discover common static information first

On 2026-12-07, after inspecting revised gallery families 0139, 0140 and 0143,
the user clarified: “What it should be doing is looking through the families
and determining where there is common overlap of static information.”

This corrects the discovery direction below. The bridge must search across
existing families for common identifying static pixel patterns, propose groups
from that evidence, and assess the changing regions around that common content.
It must not require that a dynamic field first match a specific font, separated
glyphs, a single rectangle, a full-width band, or blank-row isolation. Multiple
dynamic regions may occur within the same layout. The shared identifying
content must hold across every member of a proposed group; pairwise links alone
do not establish whole-group compatibility.

Normal comparison still uses exact exposed shades and shape comparison uses
binary on/off exposed pixels. There is no separate regional comparison mode.
Common blank background alone is insufficient identifying evidence. Differing
pixels are a clue for investigating dynamic regions, not automatic proof that
every difference is dynamic or that observed variation establishes a field's
full possible extent. Known dynamic regions remain mandatory-ignore in both
modes, and uncertainty remains explicit. Complete foreign-corpus comparison
and the existing merge-before-mask freeze contract still apply.

The isolated-band implementation described below remains the current historical
implementation, but it is insufficient as the general discovery mechanism.
The 0139/0140/0143 diagnosis demonstrates two gaps: overlapping score glyphs
fail its glyph gate, and a changing footer counter prevents single-band outside
equality. All four observed members have identical retained shape pixels when
both regions are excluded. See
`../evidence/task-21-merge-0139-0140-0143.md` for the read-only evidence.

This addendum records the user's corrected requirement. It does not claim a
replacement search algorithm has been designed, implemented or validated, and
does not change any frozen family identities or existing result artifacts.

`region-families-v1`, rule `isolated-aligned-row-glyph-v2`, discovers occupied horizontal bands separated by blank rows in binary input images. The band must be isolated in every member of a proposed group. A band discovered elsewhere cannot cut through continuous content in another image. Candidates must have at least three glyph-like column runs with aligned tops and baselines. Narrow component widths and consistent vertical alignment exclude many connected graphics and multiple-line regions. Stable binary pixels outside a proposed band must agree for every member of every original family in the group. At least 16 lit pixels must remain outside, and the band must contain at least two distinct binary values across observed inputs. These thresholds govern the first supported field detector. They impose no geometric limit on later validated shared masks.

The full-width occupied band is the inferred field under a fixed-vertical-bound assumption. It includes blank leading horizontal positions and unchanging strokes. The detector does not claim semantic certainty or support for every font, field or animation. Other layouts remain unresolved. It does not certify static content from an absence of observed differences.

Candidate groups are exact partitions by a common outside projection. Rank by original-family consolidation, then narrower vertical band, location and stable source IDs. Choose disjoint groups in that deterministic order. No chain closure or iterative enlargement takes place. Independent verification checks complete source ownership, preserved domains, retained artwork equality and required fields in both modes.

The frozen family contains the union of original members and references the first source family in stable ID order. Its normal requirement covers all raw variation and the inferred band. Its shape requirement covers all binary variation and the same inferred band. Normal and shape outcomes for every inferred group are checked against the complete revised foreign scope, with exact witnesses retained. Groups whose minimum options both fail are labelled `dynamic-conflict` and remain explicit demands. A failed minimum does not establish infeasibility for all possible candidate masks.

`region-families-v1`, inference-rule version, configuration, original family digest, mapping, assessments and group comparisons feed the frozen digest through a canonical proof marker. The canonical provenance manifest accompanies the pixel-free compact family manifest. Cached reopen checks payload hashes, declared identity and metadata, original ownership and requirements, proof binding and cancellation.

Unresolved assessments remain eligible for diagnostic observed-domain option checks. Full verified selection publication rejects a scope containing `region-unresolved` families. Further supported field rules or explicit evidence are needed to clear those assessments. This prevents a standalone run from silently certifying uncertain score pixels as static.

## Consumer and cache contract

An obligation manifest must bind the original corpus/family/profile identities, inference configuration, evidence, assessment states, required pixels and adopted compatibility policy through a semantic digest. Its effective requirements must reach seed generation, both validation paths, indexed admission, audited-store import, proposal eligibility, master preprocessing, independent selected-set verification and desktop cached-package admission.

The diagnostic proved that this policy affects the definition of a negative. Reusing an old trusted validation edge under a revised negative scope would be incorrect. Old bitmap bytes may seed a new search after revised validation. Existing Task 22 and Task 23 artifacts remain historical revisions.

## Planned implementation gates

1. Finish the paired diagnostics and record the approved merge-before-mask boundary.
2. Settle deterministic supported-field discovery, extent evidence, ambiguous-field outcomes and compatibility schema in the detailed implementation plan.
3. Implement inference and canonical obligations with regression tests that fail before the feature is added.
4. Carry the same effective requirements through every candidate and verification consumer. Test stale-cache refusal when only obligations or compatibility changes.
5. Regenerate to a fresh bounded run, record the status of all families and validate the resulting handoff independently.
6. Publish readable mask evidence and exact Task 22 inputs. An all-family optimization campaign follows that handoff.

The first detector must state its supported field class and assumptions. It must handle constant digit positions and blank leading positions when field geometry supports them. A rectangle around observed differences alone does not prove the field's complete capacity. An unresolved input cannot silently count as confirmed static. Production logic must operate without AI, authored-project access or hardcoded Twister family coordinates.

## Source and artifact safety

Use `AGENTS.md` and the locked existing corpus. The authored Twister source and separate study are read-only evidence. Coloring data has no bearing on mask acceptance. Preserve all original frames, timestamps, archived results and other worktrees. Implementation belongs in `.worktrees/task21-region-analysis`, branch `task21-region-analysis`, starting from committed integration base `2719ba8`. Plans and evidence are saved in the main project folder for review.

## Optimization handoff and limits

The bounded seed audit stores indexed admission followed by independent scans for accepted options. Every completed bitmap/mode group commits atomically. Rejected outcomes retain reasons and exact or CRC-only witness identities. A resume reuses completed groups by key, not by queue position. The queue prioritizes independently checkable dynamic-field demands identified by the bridge before continuing the general seed frontier.

The store carries the standard Task 22 `scope_digest` and authoritative original frame IDs along with the revised family, source and profile identities. Complete frozen-scope verification runs before admission. Remaining seed groups and uncovered families remain visible. Task 21's bounded foundation can be inspected and resumed before a later optimization campaign. The detector's unresolved assessments also need additional evidence before a fully verified selection can be published.
