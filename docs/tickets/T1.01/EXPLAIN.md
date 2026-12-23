# 🎫 T1.01: Template rendering

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A template is filled in from the project's validated `harness.yaml`: the same template and configuration give the same bytes on every system.
- A placeholder the configuration does not hold, or that names a mapping or a list, stops the rendering with an error that names the variable and the template, and no file is written.
- The rendered text comes back with the template's id and version, ready for the manifest.
- Text files are read and written as strict UTF-8, with `\n` line endings and no byte order mark.

## 🏗️ How it works

1. **Find the template:** `render` looks the template up by id among the `Template` models it was given, and raises `SETemplateNotFound` when none matches, in [`src/hscaffold/managed/templates/template_renderer.py:67`](../../../src/hscaffold/managed/templates/template_renderer.py#L67).
2. **Read the template file:** [`src/hscaffold/managed/templates/template_renderer.py:164`](../../../src/hscaffold/managed/templates/template_renderer.py#L164) calls `TextFile.read`, which decodes the bytes as strict UTF-8 and normalises them, in [`src/hscaffold/managed/texts/text_file.py:56`](../../../src/hscaffold/managed/texts/text_file.py#L56). A file that is missing or not UTF-8 raises `SETextFileUnreadable` (line [`71`](../../../src/hscaffold/managed/texts/text_file.py#L71)).
3. **Normalise:** one leading byte order mark is removed and `\r\n` and `\r` become `\n`, in [`src/hscaffold/managed/texts/text_file.py:42`](../../../src/hscaffold/managed/texts/text_file.py#L42).
4. **Dump the configuration:** the validated `HarnessConfig` becomes kebab-case JSON data, in [`src/hscaffold/managed/templates/template_renderer.py:165`](../../../src/hscaffold/managed/templates/template_renderer.py#L165).
5. **Find the placeholders:** `VARIABLE_PATTERN` matches a dotted kebab-case path between double braces, in [`src/hscaffold/managed/templates/template_renderer.py:40-42`](../../../src/hscaffold/managed/templates/template_renderer.py#L40-L42). The loop over `finditer` builds the output from the text between matches and the filled values, in [`src/hscaffold/managed/templates/template_renderer.py:168-175`](../../../src/hscaffold/managed/templates/template_renderer.py#L168-L175).
6. **Look the variable up:** `_lookup` follows each segment through a mapping key or a decimal list index, and raises `SETemplateVariableMissing` when a key, an index or the value (`None`) is absent, in [`src/hscaffold/managed/templates/template_renderer.py:89-118`](../../../src/hscaffold/managed/templates/template_renderer.py#L89-L118).
7. **Turn the value into text:** `_text_of` gives `true` or `false` for a boolean, refuses a mapping or a list with `SETemplateVariableInvalid`, and uses `str` for the rest, in [`src/hscaffold/managed/templates/template_renderer.py:120-142`](../../../src/hscaffold/managed/templates/template_renderer.py#L120-L142).
8. **Return the result:** the joined text is normalised again, so a value holding a CR or a BOM cannot leak, and wrapped in a `RenderedFile` with the template's id and version, in [`src/hscaffold/managed/templates/template_renderer.py:176-182`](../../../src/hscaffold/managed/templates/template_renderer.py#L176-L182). The model validates each field in [`src/hscaffold/models/managed/rendered_files/rendered_file.py:33-48`](../../../src/hscaffold/models/managed/rendered_files/rendered_file.py#L33-L48).
9. **Write:** `write` calls `render` first, so a failed rendering creates nothing, then hands the text to `TextFile.write`, in [`src/hscaffold/managed/templates/template_renderer.py:198-199`](../../../src/hscaffold/managed/templates/template_renderer.py#L198-L199). That method encodes to UTF-8 bytes, creates the parent folders and writes the bytes, and raises `SETextFileUnwritable` on an `OSError`, in [`src/hscaffold/managed/texts/text_file.py:80-101`](../../../src/hscaffold/managed/texts/text_file.py#L80-L101).

```mermaid
flowchart LR
    T[Template: id, version, path] --> F[_find]
    F --> R[TextFile.read]
    R --> L[_lookup and _text_of]
    C[HarnessConfig] --> L
    L --> O[RenderedFile]
    O --> W[TextFile.write]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | Modified | [27-28](../../../src/hscaffold/README.md#L27), [71](../../../src/hscaffold/README.md#L71), [100-105](../../../src/hscaffold/README.md#L100), [120](../../../src/hscaffold/README.md#L120), [134](../../../src/hscaffold/README.md#L134) | +11 | −4 |
| [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) | Modified | [1-3](../../../src/hscaffold/managed/README.md#L1), [5-9](../../../src/hscaffold/managed/README.md#L5), [11-190](../../../src/hscaffold/managed/README.md#L11) | +188 | −3 |
| [`src/hscaffold/managed/exceptions/__init__.py`](../../../src/hscaffold/managed/exceptions/__init__.py) | Added | [1-23](../../../src/hscaffold/managed/exceptions/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/managed/exceptions/template_errors.py`](../../../src/hscaffold/managed/exceptions/template_errors.py) | Added | [1-19](../../../src/hscaffold/managed/exceptions/template_errors.py#L1) | +19 | −0 |
| [`src/hscaffold/managed/exceptions/text_file_errors.py`](../../../src/hscaffold/managed/exceptions/text_file_errors.py) | Added | [1-15](../../../src/hscaffold/managed/exceptions/text_file_errors.py#L1) | +15 | −0 |
| [`src/hscaffold/managed/templates/__init__.py`](../../../src/hscaffold/managed/templates/__init__.py) | Added | [1](../../../src/hscaffold/managed/templates/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/managed/templates/template_renderer.py`](../../../src/hscaffold/managed/templates/template_renderer.py) | Added | [1-201](../../../src/hscaffold/managed/templates/template_renderer.py#L1) | +201 | −0 |
| [`src/hscaffold/managed/texts/__init__.py`](../../../src/hscaffold/managed/texts/__init__.py) | Added | [1](../../../src/hscaffold/managed/texts/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/managed/texts/text_file.py`](../../../src/hscaffold/managed/texts/text_file.py) | Added | [1-101](../../../src/hscaffold/managed/texts/text_file.py#L1) | +101 | −0 |
| [`src/hscaffold/models/README.md`](../../../src/hscaffold/models/README.md) | Modified | [3](../../../src/hscaffold/models/README.md#L3), [5](../../../src/hscaffold/models/README.md#L5), [17](../../../src/hscaffold/models/README.md#L17), [25](../../../src/hscaffold/models/README.md#L25), [33](../../../src/hscaffold/models/README.md#L33), [44-48](../../../src/hscaffold/models/README.md#L44), [73-75](../../../src/hscaffold/models/README.md#L73) | +13 | −3 |
| [`src/hscaffold/models/managed/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/managed/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +55 | −0 |
| [`src/hscaffold/models/managed/.graphify/graph.svg`](../../../src/hscaffold/models/managed/.graphify/graph.svg) | Added | 🔄 generated | +1294 | −0 |
| [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md) | Added | [1-170](../../../src/hscaffold/models/managed/README.md#L1) | +170 | −0 |
| [`src/hscaffold/models/managed/__init__.py`](../../../src/hscaffold/models/managed/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/managed/rendered_files/__init__.py`](../../../src/hscaffold/models/managed/rendered_files/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/managed/rendered_files/exceptions/__init__.py`](../../../src/hscaffold/models/managed/rendered_files/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/managed/rendered_files/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/managed/rendered_files/exceptions/rendered_file_exceptions.py`](../../../src/hscaffold/models/managed/rendered_files/exceptions/rendered_file_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/managed/rendered_files/exceptions/rendered_file_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/managed/rendered_files/rendered_file.py`](../../../src/hscaffold/models/managed/rendered_files/rendered_file.py) | Added | [1-84](../../../src/hscaffold/models/managed/rendered_files/rendered_file.py#L1) | +84 | −0 |
| [`src/hscaffold/models/managed/templates/__init__.py`](../../../src/hscaffold/models/managed/templates/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/managed/templates/exceptions/__init__.py`](../../../src/hscaffold/models/managed/templates/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/managed/templates/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/managed/templates/exceptions/template_exceptions.py`](../../../src/hscaffold/models/managed/templates/exceptions/template_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/managed/templates/exceptions/template_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/managed/templates/template.py`](../../../src/hscaffold/models/managed/templates/template.py) | Added | [1-91](../../../src/hscaffold/models/managed/templates/template.py#L1) | +91 | −0 |
| [`tests/managed/exceptions/test_template_errors.py`](../../../tests/managed/exceptions/test_template_errors.py) | Added | [1-61](../../../tests/managed/exceptions/test_template_errors.py#L1) | +61 | −0 |
| [`tests/managed/exceptions/test_text_file_errors.py`](../../../tests/managed/exceptions/test_text_file_errors.py) | Added | [1-54](../../../tests/managed/exceptions/test_text_file_errors.py#L1) | +54 | −0 |
| [`tests/managed/templates/conftest.py`](../../../tests/managed/templates/conftest.py) | Added | [1-48](../../../tests/managed/templates/conftest.py#L1) | +48 | −0 |
| [`tests/managed/templates/test_template_renderer.py`](../../../tests/managed/templates/test_template_renderer.py) | Added | [1-134](../../../tests/managed/templates/test_template_renderer.py#L1) | +134 | −0 |
| [`tests/managed/texts/test_text_file.py`](../../../tests/managed/texts/test_text_file.py) | Added | [1-97](../../../tests/managed/texts/test_text_file.py#L1) | +97 | −0 |
| [`tests/models/managed/rendered_files/test_rendered_file.py`](../../../tests/models/managed/rendered_files/test_rendered_file.py) | Added | [1-96](../../../tests/models/managed/rendered_files/test_rendered_file.py#L1) | +96 | −0 |
| [`tests/models/managed/templates/test_template.py`](../../../tests/models/managed/templates/test_template.py) | Added | [1-95](../../../tests/models/managed/templates/test_template.py#L1) | +95 | −0 |
| **29 files** | | | **+2920** | **−10** |
<!-- /changes -->

- [`src/hscaffold/managed/templates/template_renderer.py`](../../../src/hscaffold/managed/templates/template_renderer.py), lines [`24-201`](../../../src/hscaffold/managed/templates/template_renderer.py#L24-L201): the new `TemplateRenderer`, with `render` and `write` and the three private helpers. It adds no dependency, since placeholders are found with `re`.
- [`src/hscaffold/managed/texts/text_file.py`](../../../src/hscaffold/managed/texts/text_file.py), lines [`12-101`](../../../src/hscaffold/managed/texts/text_file.py#L12-L101): `TextFile`, the only code that reads and writes text (`normalise`, `read`, `write`).
- [`src/hscaffold/managed/exceptions/template_errors.py`](../../../src/hscaffold/managed/exceptions/template_errors.py), [`src/hscaffold/managed/exceptions/text_file_errors.py`](../../../src/hscaffold/managed/exceptions/text_file_errors.py) and [`src/hscaffold/managed/exceptions/__init__.py`](../../../src/hscaffold/managed/exceptions/__init__.py): two error families under `SEError`, `SETemplateError` (not found, variable missing, variable invalid) and `SETextFileError` (unreadable, unwritable). The `__init__.py` files of `templates/` and `texts/` are package markers.
- [`src/hscaffold/models/managed/templates/template.py`](../../../src/hscaffold/models/managed/templates/template.py), lines [`18-91`](../../../src/hscaffold/models/managed/templates/template.py#L18-L91): the frozen `Template` model with a validator per field, and its exceptions in [`src/hscaffold/models/managed/templates/exceptions/template_exceptions.py`](../../../src/hscaffold/models/managed/templates/exceptions/template_exceptions.py).
- [`src/hscaffold/models/managed/rendered_files/rendered_file.py`](../../../src/hscaffold/models/managed/rendered_files/rendered_file.py), lines [`14-48`](../../../src/hscaffold/models/managed/rendered_files/rendered_file.py#L14-L48) and on: the frozen `RenderedFile` model, whose text is never stripped, and its exceptions in [`src/hscaffold/models/managed/rendered_files/exceptions/rendered_file_exceptions.py`](../../../src/hscaffold/models/managed/rendered_files/exceptions/rendered_file_exceptions.py).
- READMEs: [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md), [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md), [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) and [`src/hscaffold/models/README.md`](../../../src/hscaffold/models/README.md) describe the renderer (TKT-29). The graph of the new folder is in [`src/hscaffold/models/managed/.graphify/graph.svg`](../../../src/hscaffold/models/managed/.graphify/graph.svg) and [`src/hscaffold/models/managed/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/managed/.graphify/GRAPH_REPORT.md).
- Tests: [`tests/managed/templates/test_template_renderer.py`](../../../tests/managed/templates/test_template_renderer.py) with its [`tests/managed/templates/conftest.py`](../../../tests/managed/templates/conftest.py), [`tests/managed/texts/test_text_file.py`](../../../tests/managed/texts/test_text_file.py), [`tests/managed/exceptions/test_template_errors.py`](../../../tests/managed/exceptions/test_template_errors.py), [`tests/managed/exceptions/test_text_file_errors.py`](../../../tests/managed/exceptions/test_text_file_errors.py), [`tests/models/managed/templates/test_template.py`](../../../tests/models/managed/templates/test_template.py) and [`tests/models/managed/rendered_files/test_rendered_file.py`](../../../tests/models/managed/rendered_files/test_rendered_file.py).

## 🧪 How to test it

```bash
uv run pytest tests/managed tests/models/managed -n 2
uv run pytest tests/conventions -n 2
uv run ruff check src tests
uv run mypy src
```

The first shows the seven acceptance criteria, the second that the new folders obey the file-shape rules.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 1533 passed, 10 skipped.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): the code checks.
- [Onto develop](tests-evidences/onto-develop.txt): the checks on `origin/develop` at 9a47f9649e21.
- [Plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md) and [ticket references](tests-evidences/ticket-refs.txt): the planning checks.

## 🧐 Assumptions accepted

- The roadmap row names no use case, business rule or flow, so the criteria cite REQ-T07-01, REQ-T07-05 and I-T07-01.
- The rule that a template reads only the configuration (Proposed in REQ-T07-01) is left out.
- The names in I-T07-01 and `templates.yaml` are Proposed, and the ticket picks no further names (TKT-8).
- The behaviour on a template that is not text (REQ-T07-05, Proposed) is left out.
- No template engine library is picked, since the specifications name none.
- The tests run on whatever system runs them, and the three-system matrix belongs to P0's CI.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) | Use examples that render with a real `harness.yaml`: the path `ai-tools.0.id` for a list index and `modules.qa` for a boolean. |
| [`src/hscaffold/managed/texts/text_file.py`](../../../src/hscaffold/managed/texts/text_file.py), [`tests/managed/texts/test_text_file.py`](../../../tests/managed/texts/test_text_file.py), [`tests/managed/templates/test_template_renderer.py`](../../../tests/managed/templates/test_template_renderer.py) | Write the escape for the byte order mark in place of the literal character. |
| [`src/hscaffold/models/managed/templates/template.py`](../../../src/hscaffold/models/managed/templates/template.py) | Move the Notes section after Raises. |
| [`src/hscaffold/models/managed/templates/template.py`](../../../src/hscaffold/models/managed/templates/template.py), [`src/hscaffold/models/managed/rendered_files/rendered_file.py`](../../../src/hscaffold/models/managed/rendered_files/rendered_file.py) | Place the validators before any banner and drop the empty banner. |
| [`src/hscaffold/managed/templates/template_renderer.py`](../../../src/hscaffold/managed/templates/template_renderer.py), [`tests/managed/templates/test_template_renderer.py`](../../../tests/managed/templates/test_template_renderer.py) | Consider refusing any text in double braces that is not a valid placeholder (for example with `SETemplateVariableInvalid` naming it and the template), and change the test to match. |
| [`src/hscaffold/models/README.md`](../../../src/hscaffold/models/README.md) | Change it to "(`models/config/`), the templates and the rendered files of the managed files (`models/managed/`)". |
| [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md) | Rewrap the Status note so its lines match the width of the rest of the README. |
