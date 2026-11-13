# `webui/research_dashboard.py`

[Open source file](../../webui/research_dashboard.py)

## Declared purpose

Evidence-first analytics over saved evaluation rows and event logs.

## Imports and dependencies

- `pandas`
- `src.strategy`
- `src.timeline`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `filter_evaluationsframes, scenarios=None, policies=None` (line 9)

Concatenate saved frames after applying filters; never creates rows.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `summarize_performanceframe, policy=None, scenario=None` (line 22)

Compute attempt-weighted descriptive metrics for one compatible scope.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `policy_comparisonframe, scenario, metric='success_rate', policies=None` (line 71)

Return per-seed means, standard deviations, and seed counts for charts.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `defense_sharesframe` (line 88)

Build mutually exclusive shares when detection and block counts are separable.

In v3 event summaries, detection_count includes blocked transitions and blocks
are a subset. Legacy rows without a block count retain a combined category.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `learning_evidenceevents` (line 127)

Count Q and behavior evidence from explicitly recorded event fields.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `feedback_sequenceevents, decision_id` (line 175)

Return a defensive response and the next recorded decision, if available.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
