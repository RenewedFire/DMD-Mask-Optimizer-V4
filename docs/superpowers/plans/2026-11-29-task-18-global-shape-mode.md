# Task 18 Global Shape-Mode Plan

## Goal

Add binary lit/unlit shape comparison as an additional candidate mode for
families whose static layout changes only in native brightness.

## Rules

- Normal comparison must retain raw native-shade variation rules.
- Shape comparison may normalize retained pixels to lit/unlit, but must never
  hide fixed text or layout.
- Dynamic score/status regions remain masked.
- Validate each mode against the entire static negative scope.

## Status

The initial broad shape-mask experiment was diagnostic and produced an
unacceptable no-option increase.  The preserved evidence records the required
correction: generate independent normal and shape candidates.
