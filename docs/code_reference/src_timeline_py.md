# `src/timeline.py`

[Open source file](../../src/timeline.py)

## Declared purpose

Timeline events: one schema for live runs, saved runs and experiment logs.

Two sources produce the same event dictionaries:

* ``run_session`` (live runs and saved runs in ``outputs/runs``) records
  every event directly.
* ``events_from_attempt_log`` rebuilds the events of a historical experiment
  from ``attempt_log.csv`` and ``attempt_summary.csv``. Only fields that the
  log actually contains are filled. Missing fields stay ``None`` and are never
  estimated.

Nothing here invents an event. Attempt boundaries are derived from the attempt
number in the log, and every decision row becomes exactly one decision event.

## Imports and dependencies

- `json`
- `pandas`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `decision_eventsevents, up_to_index=None` (line 28)

Project canonical decision/response/Q phases into decision rows for analysis.

Older saved runs already contain a composite ``decision`` row and pass
through unchanged. New logs retain separate immutable causal events.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_split_actionstext` (line 87)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_greedy_infoq_values` (line 93)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_as_boolvalue` (line 103)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `events_from_attempt_loglog, summary=None, run_id='historical', learning=False, alpha=None, gamma=None` (line 109)

Rebuild timeline events from an attack-evolution attempt log.

``log`` is the DataFrame of ``attempt_log.csv``. ``summary`` (optional) is
``attempt_summary.csv``; when present it provides the attempt_end events.
``learning`` and ``alpha``/``gamma`` come from ``run_config.json`` because the
CSV does not store them.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `sensor_forgraph, node` (line 215)

Sensor guarding a node, from the network model (None if unguarded).

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `describeevent` (line 220)

One-sentence description built only from the recorded event fields.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `event_frameevents` (line 282)

Flat table of events for display and filtering.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `filter_eventsevents, attempts=None, outcomes=None, event_types=None` (line 305)

Keep events matching the selected attempts, outcomes and types.

``None`` means "no filter". Attempt start/end events follow their attempt
only through the attempt filter, not the outcome filter.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `q_update_checkevent, tolerance=1e-09` (line 332)

Recompute the Q-update of a recorded decision from its own fields.

Returns None when the event is not a learning update or lacks the values
needed to check it (for example, historical logs without ``future_q``).

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `attempt_pathevents, attempt, up_to_index=None` (line 361)

Route of one attempt up to an event index (inclusive).

Returns ``(nodes, blocked_at, decisions)``: the nodes reached, the node a
BLOCKED transition was attempted into (or None), and the decision events
considered. Only the given attempt is read.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `search_eventsevents, query` (line 382)

Events whose recorded text or node names contain ``query`` (case-insensitive).

Searches only fields the engine recorded: the description, the attempt number,
the nodes, the outcome and the terminal reason. An empty query matches everything.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
