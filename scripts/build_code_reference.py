"""Generate an AST-backed inventory of maintained Python files and tests.

Run from the repository root with ``python scripts/build_code_reference.py``.
This produces documentation only; it does not import project modules or run code.
"""

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/code_reference"
AREAS = ("src", "pages", "webui", "tests")


def rel(path):
    return path.relative_to(ROOT).as_posix()


def doc(node):
    return ast.get_docstring(node) or "No docstring is declared for this symbol. See its source for the complete implementation."


def function_sig(node):
    return f"{node.name}{ast.unparse(node.args)}"


def imports(tree):
    values = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            values.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            values.add("." * node.level + (node.module or ""))
    return sorted(value for value in values if value)


def source_imports(paths):
    module_path = {}
    for path in paths:
        if path.name == "__init__.py":
            name = path.parent.as_posix().replace("/", ".")
        else:
            name = path.with_suffix("").as_posix().replace("/", ".")
        module_path[name] = path
    deps = {path: set() for path in paths}
    for path in paths:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel(path))
        for imported in imports(tree):
            prefix = imported.lstrip(".")
            target = module_path.get(prefix)
            if target and target != path:
                deps[path].add(target)
    return deps


def side_effect_notes(node):
    names = {item.id for item in ast.walk(node) if isinstance(item, ast.Name)}
    attrs = {item.attr for item in ast.walk(node) if isinstance(item, ast.Attribute)}
    notes = []
    if attrs & {"write_text", "write_bytes", "to_csv", "savefig", "mkdir", "unlink", "replace", "rename"}:
        notes.append("Contains filesystem/output write calls; inspect this function's call sites before invoking it.")
    if "open" in names or "read_text" in attrs or "read_bytes" in attrs or "read_csv" in attrs or "read_json" in attrs:
        notes.append("Contains file read/open calls.")
    if attrs & {"button", "selectbox", "slider", "metric", "markdown", "write", "altair_chart", "dataframe"}:
        notes.append("Contains Streamlit/UI rendering or widget calls.")
    if not notes:
        notes.append("No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.")
    if any(isinstance(item, ast.Raise) for item in ast.walk(node)):
        notes.append("Contains explicit raise statements; see source for exception types and conditions.")
    if any(isinstance(item, ast.Try) for item in ast.walk(node)):
        notes.append("Contains try/except/finally handling; see source for caught exception types.")
    return notes


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = sorted(path for area in AREAS for path in (ROOT / area).rglob("*.py")
                   if "__pycache__" not in path.parts)
    app = ROOT / "app.py"
    files.insert(0, app)
    dependencies = source_imports(files)
    rows = []
    for path in files:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=rel(path))
        stem = re.sub(r"[^a-z0-9]+", "_", rel(path).lower()).strip("_")
        page = OUT / f"{stem}.md"
        md = [f"# `{rel(path)}`", "", f"[Open source file](../../{rel(path)})", "",
              "## Declared purpose", "", doc(tree), "", "## Imports and dependencies", ""]
        parsed_imports = imports(tree)
        md += [f"- `{name}`" for name in parsed_imports] or ["- No imports."]
        callers = sorted(importer for importer, targets in dependencies.items() if path in targets)
        md += ["", "## First-party importers", ""]
        md += [f"- [`{rel(caller)}`](../../{rel(caller)})" for caller in callers] or ["- No direct first-party importer detected by module import scan."]
        tests = [test for test in files if test.parts and test.parts[0] == "tests"
                 and (path.stem in test.read_text(encoding="utf-8"))]
        md += ["", "## Related tests (name/import scan)", ""]
        md += [f"- [`{rel(test)}`](../../{rel(test)})" for test in tests] or ["- No test file mentions this filename; this is not evidence of untested behavior."]
        classes = [node for node in tree.body if isinstance(node, ast.ClassDef)]
        functions = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        md += ["", "## Classes and methods", ""]
        if not classes:
            md.append("No top-level classes are declared.")
        for cls in classes:
            md += [f"### `class {cls.name}` (line {cls.lineno})", "", doc(cls), ""]
            methods = [node for node in cls.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
            if not methods:
                md.append("No methods declared.")
            for method in methods:
                md += [f"- **`{function_sig(method)}`** (line {method.lineno}): {doc(method).replace(chr(10), ' ')}"]
                md += [f"  - Static side-effect/error scan: {' '.join(side_effect_notes(method))}"]
        md += ["", "## Top-level functions", ""]
        if not functions:
            md.append("No top-level functions are declared.")
        for function in functions:
            md += [f"### `{function_sig(function)}` (line {function.lineno})", "", doc(function), "",
                   "**Static side-effect/error scan:**"]
            md += [f"- {note}" for note in side_effect_notes(function)]
            md.append("")
        md += ["## Data and control notes", "",
               "This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.", ""]
        page.write_text("\n".join(md), encoding="utf-8")
        rows.append((path, page, parsed_imports, len(classes), len(functions)))

    index = ["# Python Module and Test Index", "",
             "Generated from the current repository Python AST by `scripts/build_code_reference.py`. The detailed pages preserve module docstrings, import dependencies, top-level APIs, method/function signatures, declared behavior, direct importers, and a name/import scan for tests. This report is structural documentation; consult linked source to verify runtime return values, side effects, and exact exception paths.", "",
             "## Maintained Python inventory", "",
             "| Source file | Reference | Classes | Functions |", "|---|---|---:|---:|"]
    for path, page, _, classes, functions in rows:
        index.append(f"| [`{rel(path)}`](../../{rel(path)}) | [`API reference`](./{page.name}) | {classes} | {functions} |")
    index += ["", "## Test module inventory", "",
              "Each module has a detailed AST entry above. Filenames below preserve the exact current suite inventory.", ""]
    index += [f"- [`{rel(path)}`](../../{rel(path)})" for path, *_ in rows if path.parts[0] == "tests"]
    index += ["", "## Non-Python project files", "",
              "- [`requirements.txt`](../../requirements.txt): runtime and test dependencies.",
              "- [`README.md`](../../README.md): quick-start, architecture, and experiment notes.",
              "- `assets/*.svg`, `webui/*.svg`: project logos.",
              "- `webui/components/*.js` and `webui/components/*/index.html`: browser-side rendering assets invoked by the Python UI.",
              "- `outputs/**`: generated research data and saved event runs; schemas and naming patterns are described in the complete guide. The original datasets are not copied into this API inventory.", ""]
    (OUT / "MODULE_INDEX.md").write_text("\n".join(index), encoding="utf-8")
    print(f"Wrote {len(rows)} module/test references to {OUT}")


if __name__ == "__main__":
    main()
