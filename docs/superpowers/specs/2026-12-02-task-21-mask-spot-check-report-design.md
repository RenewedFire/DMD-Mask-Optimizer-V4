# Task 21 mask spot-check report design

## Intent

Provide a readable, local HTML artifact that lets a reviewer inspect a small
sample of validated shared-mask candidates from the Task 21 demand-search pool
without reading JSON or producing a JPG per candidate.

## Chosen approach

The report is a static self-contained HTML file generated from one immutable
option pool and its adjacent immutable corpus. It selects exactly twelve
shared-mask cohorts deterministically: the highest-sharing cohorts first, with
mask ID as the stable tie-breaker. For each cohort it shows the mask as a DMD
pixel grid and up to three representative reference frames, each with an
overlay that clearly distinguishes masked pixels from compared pixels.

This was chosen over an interactive all-mask viewer because it provides a
small, reviewable first checkpoint and avoids loading or rendering all 1,403
offered masks. It was chosen over JPG generation because the report embeds
small SVG grids and requires only one portable HTML file.

## Report content

Each sampled cohort must show its mask ID, number of safely supported Task 17
families, family IDs, ignored-pixel count, compared-pixel count, and the
sampled representative frame IDs. Frames retain their original pixels; the
mask overlay is explanatory only. A prominent scope note must say that these
are validated candidate masks from the observed immutable corpus, not a final
64-mask selection and not full executable coverage.

## Constraints

- Read only `artifacts/task21-demand-search-64/options.json`, its sibling
  `families.json`, and its read-through immutable corpus junction.
- Never reconstruct or serialize `twst_405.txt`, frames, timestamps, or a
  replacement dump.
- Preserve Task 17 family assignments and option-pool contents.
- Save generated report and evidence in the project folder for GitHub.
- The report must be deterministic for the same pool and sample count.
