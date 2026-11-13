# `webui/tokens.py`

[Open source file](../../webui/tokens.py)

## Declared purpose

Design tokens: the single source of colour, shape and motion values.

Every page, component and the network map read their colours from here, so the
palette is defined once. Changing a value here changes the whole interface.
Two palettes, ``DARK`` (default) and ``LIGHT``, share the same keys. The session's
choice lives in ``st.session_state[THEME_STATE_KEY]``; ``palette()`` returns the
active one. ``.streamlit/config.toml`` repeats the dark values for the first paint.

Semantic roles (the meaning is the same on every page):

* primary (electric blue) - primary actions, selected navigation, focus, active path
* secondary (cyan)        - current node, selected event, live signal
* violet                  - analytical overlays and secondary route information
* magenta                 - reserved accent for the landing title and hero highlights
* success (green)         - verified defense outcome or verified goal (destination reached)
* warning (amber)         - learning: Q-value updates, reward changes, strategy changes
* error (coral)           - blocked transitions, blocked targets, critical outcomes
* muted                   - inactive structure and secondary text

A colour must never imply a result that the simulation did not produce.

## Imports and dependencies

- `streamlit`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `current_mode` (line 101)

'dark' or 'light' for the current Streamlit session (dark outside a session).

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains try/except/finally handling; see source for caught exception types.

### `palettemode=None` (line 114)

Palette of the given mode, or of the current session.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `chart_colorsmode=None` (line 119)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
