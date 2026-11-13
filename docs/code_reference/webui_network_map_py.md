# `webui/network_map.py`

[Open source file](../../webui/network_map.py)

## Declared purpose

Circular, event-driven network map for the existing Streamlit views.

Node and directed-edge data always come from ``src.network_model``. The
coordinates below only place those real graph entities on the canvas; they do
not create or imply simulation transitions. Attempt state is derived from the
recorded event prefix supplied by ``webui.runs.map_view``.

## Imports and dependencies

- `html`
- `math`
- `networkx`
- `src.network_model`
- `src.scenarios`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `node_labelname` (line 150)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `layoutgraph=None` (line 154)

Stable, spatial layouts for the versioned graphs used by the engine.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_edge_pathp1, p2, reciprocal=False` (line 191)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `sensor_probabilitiesscenario_name` (line 205)

Configured probabilities of a scenario, keyed by sensor name.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `node_statesroute_nodes, blocked_at, reached_database, current=None` (line 220)

State of each node for one view, derived only from recorded events.

* visited: on the route shown so far
* current: the node where the selected event happens
* blocked_target: the node a BLOCKED transition was attempted into
* reached: the database, when the attempt arrived there

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_glyphkind, cx, cy` (line 240)

Small circular/line glyphs that stay legible inside each node.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `render_mapscenario=None, route=None, blocked_at=None, selected_edge=None, strategy_edge=None, tie_edge=None, planned_route=None, previous_routes=(), observed=None, current=None, reached_database=False, alerts=(), header=None, selected_kind=None, topology_id='aae_v1', sensor_c_enabled=None, edge_metrics=None, focus_node=None` (line 259)

Return the map as an HTML fragment (a div containing inline SVG).

``route``: nodes visited in the displayed attempt, in order (from events).
``blocked_at``: node a BLOCKED transition went into, if any.
``selected_edge``: (from, to) of the event currently selected.
``strategy_edge``: (from, to) of a recorded preferred-action change being taken.
``tie_edge``: (from, to) of a random tie-break choice (not a learned change).
``planned_route``: the recorded continuation selected by a replan event.
``previous_routes``: node lists of earlier attempts, drawn faintly.
``observed``: {node: {"attempts", "blocked", "detected"}} from the events shown.
``alerts``: sensor node names with a recorded DETECTED or BLOCKED event.
``header``: optional (attempt, event position, total) text for the top bar.
``selected_kind``: outcome of the selected event, used for its edge colour.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `render_node_detailsnode, scenario=None, observed=None, state=None, topology_id='aae_v1', sensor_c_enabled=None, sensor_c_detect_prob=None, sensor_c_block_prob=None` (line 503)

Text panel for one node, built from the model and the events shown.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
