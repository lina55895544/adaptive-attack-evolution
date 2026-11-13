# `webui/diagrams.py`

[Open source file](../../webui/diagrams.py)

## Declared purpose

Static, conceptual diagrams (inline SVG). Nothing here shows run data.

Colours come from ``webui.tokens``. Every SVG id is prefixed, so several diagrams on one
page never collide. Motion is CSS and is switched off under reduced motion.

## Imports and dependencies

- `html`
- `webui.tokens`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_defsprefix` (line 30)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `feedback_loop_svgprefix='loop'` (line 37)

Four steps on a loop. The arrows move; a signal travels the loop.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `pipeline_svgprefix='pipe'` (line 68)

Training, attack evolution and evaluation, as three connected stages.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_wraptext, width` (line 102)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `evidence_stripitems` (line 115)

Horizontal strip that separates four kinds of claim. Each item: (label, question, answer).

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
