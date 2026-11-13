# `webui/theme.py`

[Open source file](../../webui/theme.py)

## Declared purpose

Visual identity and reusable components for the Streamlit platform.

Colours and shape values come from ``webui.tokens``; nothing here hard-codes a
palette value. The interface uses no emoji and no symbol icons. Typography is one
family (Inter), with monospace for numbers and node identifiers.

## Imports and dependencies

- `html`
- `json`
- `pathlib`
- `src.timeline`
- `streamlit`
- `webui.diagrams`
- `webui.network_map`
- `webui.tokens`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `logo_svgmode=None` (line 39)

Hexagon logo with a network path, in the colours of a theme.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `logo_pathmode=None` (line 62)

Logo file for st.logo. Dark: assets/logo.svg; light: assets/logo-light.svg.
A missing file is created from the palette.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `_root_variables` (line 100)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `landing_hero` (line 537)

Cover: logo top bar, title and summary on the left, network drawing on the right.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `ambient_backgroundhero` (line 560)

Animated canvas behind every page. The landing uses the hero intensity.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `init_theme` (line 576)

Set the session theme once: from the URL (?theme=light) or the default (dark).

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_on_theme_change` (line 584)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `theme_selectorcontainer=None` (line 593)

Dark / Light switch. The choice is kept in the session and in the URL.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_sync_streamlit_theme` (line 603)

Give Streamlit's own widgets (tables, inputs, menus) the active palette.

Streamlit reads these options when a script run starts, so a change made here
is applied with one immediate rerun. Returns True when an option changed.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains try/except/finally handling; see source for caught exception types.

### `inspector_headerevent` (line 646)

Badge, title and plain description for the selected event.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `kv_gridpairs` (line 667)

Label/value cells in a grid. Values are text already; missing values say so.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `show_mapmap_html, height=None` (line 677)

Show a network map (inline SVG). Updates replace the element in place.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `inject_theme` (line 682)

Global CSS for the active theme and the background. Safe to call on every run.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `heroeyebrow, title, lead` (line 698)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `sectionanchor, eyebrow, title, text=''` (line 707)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `badgekind` (line 717)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `show_badgekind, extra=''` (line 722)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `cardtitle, text, number=None` (line 731)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `notetext, tone=''` (line 740)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `empty_statetitle, body, command=None` (line 745)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `status_messageloaded, what, command` (line 754)

Explain a Loaded result. Returns True when the data is usable.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `tocitems` (line 772)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `footer` (line 779)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `record_listrecords, header, pairs, tone='secondary'` (line 787)

Event-level records as cards. ``header(r)`` and ``pairs(r)`` build the text; nothing is estimated.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
