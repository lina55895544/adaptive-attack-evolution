# `src/network_model.py`

[Open source file](../../src/network_model.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `hashlib`
- `json`
- `networkx`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_fingerprint_graphgraph` (line 16)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `topology_fingerprinttopology_id` (line 26)

Deterministic SHA-256 over a topology's node metadata and directed edges.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `topology_edgestopology_id=TOPOLOGY_V1` (line 31)

Return the directed edges belonging to a versioned simulation graph.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains explicit raise statements; see source for exception types and conditions.

### `build_networktopology_id=TOPOLOGY_V1` (line 96)

Build a versioned directed graph used by the simulation engine.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains explicit raise statements; see source for exception types and conditions.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
