# `webui/charts.py`

[Open source file](../../webui/charts.py)

## Declared purpose

Styled bar charts for recorded experiment results (Altair, already a Streamlit dependency).

Colours come from ``webui.tokens``. Every chart states its title, axis titles and the
source of its numbers in the caption that the page writes next to it.

## Imports and dependencies

- `altair`
- `pandas`
- `src.timeline`
- `webui.tokens`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `policy_coloursnames` (line 16)

Fixed colour per policy family, so the same policy looks the same everywhere.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `outcome_colours` (line 32)

Colour per defense outcome, for the current theme.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_stylechart` (line 41)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `bar_chartframe, category, value, colours, title, value_title, category_title, error=None, value_format='.2f', height=280` (line 57)

Vertical bars with value labels. ``error`` names a column of +/- spread (optional).

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `grouped_hbarframe, category, series, value, colours, title, category_title, value_title, value_format='.2f'` (line 89)

Horizontal bars: one group per category (a Q-table state), one bar per series (an action).

Horizontal bars keep long labels readable on narrow screens, which a heatmap does not.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `line_chartframe, x, y, series, colours, title, x_title, y_title, height=280` (line 120)

Lines in long format: one row per (x, series). Colours are fixed per series name.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `attack_activity_chartframe, events, colours, title='Recorded attack activity'` (line 138)

Cumulative movement/detection/block/Q lines with event-index annotations.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `grouped_barframe, group, series, value, colours, title, group_title, value_title, tooltip_extra=(), value_format='.2f', height=260` (line 200)

Bars side by side per group (e.g. sensor), one bar per series (configured vs observed).

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `q_dumbbell_chartframe, title='Recorded Q values before and after updates'` (line 226)

Paired before/after Q observations, one row per recorded update.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
