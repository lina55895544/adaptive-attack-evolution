# `webui/analysis.py`

[Open source file](../../webui/analysis.py)

## Declared purpose

Evidence-derived path and defender analysis for one recorded run.

## Imports and dependencies

- `collections`
- `html`
- `src.network_model`
- `src.strategy`
- `src.timeline`
- `webui.tokens`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `analyze_attemptevents, attempt` (line 11)

Summarize one chronological attempt without simplifying away revisits.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `q_evolution_rowsevents, attempt=None` (line 105)

Return Q-before/after observations and preference evidence from logged decisions.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `sensor_summarydecisions` (line 146)

Observed response rates per sensor, preserving their actual sample sizes.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `activity_seriesdecisions` (line 165)

Cumulative event counts by recorded decision order, never wall-clock time.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `sensor_effectivenessdecisions, topology_id='aae_v1', sensor_c_enabled=None` (line 182)

Observed sensor rates with explicit attempt denominators and N/A when empty.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `sensor_gauges_htmlrows` (line 214)

Paired detection and blocking radial meters with honest denominators.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `network_metricsdecisions, topology_id='aae_v1', attempts=(), successful_attempts=()` (line 249)

Observed visits and edge outcomes against the versioned modeled topology.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `outcome_countsevents` (line 279)

Count only recorded attempt terminal outcomes; incomplete attempts stay explicit.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `route_diagramresult` (line 298)

Compact route-first diagram with traversed edges separated from blocked probes.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
