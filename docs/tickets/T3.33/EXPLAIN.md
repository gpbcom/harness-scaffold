# 🎫 T3.33: Wording rules and measurable quality words

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Asks about the wording of a specification change: a requirement without SHALL or MUST, one without a scenario, a placeholder such as `TBD`, a statement over the length limit and vague words.
- Asks, for each quality word (fast, secure, reliable) with no number, which measure and which target it has, with up to three targets taken from the page.
- Takes every word and limit from a `spec-wording` section of `app.yaml`, validated by a model, so a threshold is data and not code.
- Only asks: no check writes a file or changes an exit code. The checks are not yet reachable from `hscaffold spec check` (see the follow-ups).

## 🏗️ How it works

1. **Settings:** the `spec-wording` section holds the word lists and the 60-word limit, in [`src/hscaffold/conf/app.yaml:7471-7480`](../../../src/hscaffold/conf/app.yaml#L7471-L7480).
2. **Validation:** `WordingCatalog` refuses a bad list or number, with one exception per field, in [`src/hscaffold/model/module/spec/wording/catalog/catalog.py:21`](../../../src/hscaffold/model/module/spec/wording/catalog/catalog.py#L21). The word lists share [`validate_words`](../../../src/hscaffold/model/module/spec/wording/catalog/catalog.py#L159) and the limit is checked at [`:187`](../../../src/hscaffold/model/module/spec/wording/catalog/catalog.py#L187).
3. **Reading the section:** `WordingCatalogSection.catalog` reads the section and turns any refusal, a raw Pydantic one included, into `SEWordingCatalogUnreadable`, in [`src/hscaffold/module/spec/wording/catalog/catalog.py:44`](../../../src/hscaffold/module/spec/wording/catalog/catalog.py#L44).
4. **Statements:** `SpecStatementReader.statements` joins each prose paragraph, splits it into sentences and maps each start offset back to its source line, in [`src/hscaffold/module/spec/wording/statement/statement.py:110`](../../../src/hscaffold/module/spec/wording/statement/statement.py#L110). `words` counts the tokens at [`:137`](../../../src/hscaffold/module/spec/wording/statement/statement.py#L137).
5. **Selection:** `WordingSelection.checks` builds `WordingCheck` and `MeasureCheck` for the names enabled (both when none is given), in [`src/hscaffold/module/spec/wording/selection/selection.py:37`](../../../src/hscaffold/module/spec/wording/selection/selection.py#L37).
6. **Wording questions:** `WordingCheck.questions` loads the catalogue lazily, walks each page, and gathers requirement findings (only when the page is a requirement, [`wording.py:192`](../../../src/hscaffold/module/spec/wording/wording.py#L192)), word findings and length findings, then sorts them by page, line and text, in [`src/hscaffold/module/spec/wording/wording.py:226`](../../../src/hscaffold/module/spec/wording/wording.py#L226). The helpers are at [`:103`](../../../src/hscaffold/module/spec/wording/wording.py#L103), [`:145`](../../../src/hscaffold/module/spec/wording/wording.py#L145) and [`:171`](../../../src/hscaffold/module/spec/wording/wording.py#L171).
7. **Measure questions:** `MeasureCheck.questions` runs `_page` on each page ([`measure.py:125`](../../../src/hscaffold/module/spec/wording/measure/measure.py#L125)): a statement with a quality word and no digit becomes a finding, whose options come from `_options` ([`:107`](../../../src/hscaffold/module/spec/wording/measure/measure.py#L107)) with targets from `_targets` ([`:86`](../../../src/hscaffold/module/spec/wording/measure/measure.py#L86)). The entry is [`measure.py:155`](../../../src/hscaffold/module/spec/wording/measure/measure.py#L155).
8. **Failure:** an unreadable section raises `SEWordingCatalogUnreadable` with the usage exit code, in [`src/hscaffold/module/spec/wording/exception/wording_errors.py:21-28`](../../../src/hscaffold/module/spec/wording/exception/wording_errors.py#L21-L28).

```mermaid
flowchart LR
    yaml[spec-wording in app.yaml] --> section[WordingCatalogSection]
    section --> model[WordingCatalog]
    model --> sel[WordingSelection]
    sel --> w[WordingCheck]
    sel --> m[MeasureCheck]
    reader[SpecStatementReader] --> w
    reader --> m
    w --> f[ClarificationFinding list]
    m --> f
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [102-107](../../../src/hscaffold/conf/README.md#L102) | +6 | −0 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [7471-7480](../../../src/hscaffold/conf/app.yaml#L7471) | +10 | −0 |
| [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md) | Modified | [60](../../../src/hscaffold/model/module/spec/README.md#L60), [196-208](../../../src/hscaffold/model/module/spec/README.md#L196), [704](../../../src/hscaffold/model/module/spec/README.md#L704), [709-714](../../../src/hscaffold/model/module/spec/README.md#L709) | +21 | −1 |
| [`src/hscaffold/model/module/spec/wording/.graphify/graph.svg`](../../../src/hscaffold/model/module/spec/wording/.graphify/graph.svg) | Added | 🔄 generated | +1020 | −0 |
| [`src/hscaffold/model/module/spec/wording/README.md`](../../../src/hscaffold/model/module/spec/wording/README.md) | Added | [1-167](../../../src/hscaffold/model/module/spec/wording/README.md#L1) | +167 | −0 |
| [`src/hscaffold/model/module/spec/wording/__init__.py`](../../../src/hscaffold/model/module/spec/wording/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/wording/catalog/__init__.py`](../../../src/hscaffold/model/module/spec/wording/catalog/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/wording/catalog/catalog.py`](../../../src/hscaffold/model/module/spec/wording/catalog/catalog.py) | Added | [1-204](../../../src/hscaffold/model/module/spec/wording/catalog/catalog.py#L1) | +204 | −0 |
| [`src/hscaffold/model/module/spec/wording/catalog/exception/__init__.py`](../../../src/hscaffold/model/module/spec/wording/catalog/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/module/spec/wording/catalog/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/spec/wording/catalog/exception/wording_catalog_exceptions.py`](../../../src/hscaffold/model/module/spec/wording/catalog/exception/wording_catalog_exceptions.py) | Added | [1-31](../../../src/hscaffold/model/module/spec/wording/catalog/exception/wording_catalog_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Modified | [398-399](../../../src/hscaffold/module/spec/README.md#L398), [412](../../../src/hscaffold/module/spec/README.md#L412), [897](../../../src/hscaffold/module/spec/README.md#L897), [1023-1029](../../../src/hscaffold/module/spec/README.md#L1023), [1031-1036](../../../src/hscaffold/module/spec/README.md#L1031) | +17 | −7 |
| [`src/hscaffold/module/spec/wording/.graphify/graph.svg`](../../../src/hscaffold/module/spec/wording/.graphify/graph.svg) | Added | 🔄 generated | +2994 | −0 |
| [`src/hscaffold/module/spec/wording/README.md`](../../../src/hscaffold/module/spec/wording/README.md) | Added | [1-189](../../../src/hscaffold/module/spec/wording/README.md#L1) | +189 | −0 |
| [`src/hscaffold/module/spec/wording/__init__.py`](../../../src/hscaffold/module/spec/wording/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/wording/catalog/__init__.py`](../../../src/hscaffold/module/spec/wording/catalog/__init__.py) | Added | [1](../../../src/hscaffold/module/spec/wording/catalog/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/spec/wording/catalog/catalog.py`](../../../src/hscaffold/module/spec/wording/catalog/catalog.py) | Added | [1-70](../../../src/hscaffold/module/spec/wording/catalog/catalog.py#L1) | +70 | −0 |
| [`src/hscaffold/module/spec/wording/exception/__init__.py`](../../../src/hscaffold/module/spec/wording/exception/__init__.py) | Added | [1-8](../../../src/hscaffold/module/spec/wording/exception/__init__.py#L1) | +8 | −0 |
| [`src/hscaffold/module/spec/wording/exception/wording_errors.py`](../../../src/hscaffold/module/spec/wording/exception/wording_errors.py) | Added | [1-28](../../../src/hscaffold/module/spec/wording/exception/wording_errors.py#L1) | +28 | −0 |
| [`src/hscaffold/module/spec/wording/measure/__init__.py`](../../../src/hscaffold/module/spec/wording/measure/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/wording/measure/measure.py`](../../../src/hscaffold/module/spec/wording/measure/measure.py) | Added | [1-176](../../../src/hscaffold/module/spec/wording/measure/measure.py#L1) | +176 | −0 |
| [`src/hscaffold/module/spec/wording/selection/__init__.py`](../../../src/hscaffold/module/spec/wording/selection/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/wording/selection/selection.py`](../../../src/hscaffold/module/spec/wording/selection/selection.py) | Added | [1-60](../../../src/hscaffold/module/spec/wording/selection/selection.py#L1) | +60 | −0 |
| [`src/hscaffold/module/spec/wording/statement/__init__.py`](../../../src/hscaffold/module/spec/wording/statement/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/wording/statement/statement.py`](../../../src/hscaffold/module/spec/wording/statement/statement.py) | Added | [1-148](../../../src/hscaffold/module/spec/wording/statement/statement.py#L1) | +148 | −0 |
| [`src/hscaffold/module/spec/wording/wording.py`](../../../src/hscaffold/module/spec/wording/wording.py) | Added | [1-256](../../../src/hscaffold/module/spec/wording/wording.py#L1) | +256 | −0 |
| [`tests/model/module/spec/wording/catalog/test_catalog.py`](../../../tests/model/module/spec/wording/catalog/test_catalog.py) | Added | [1-207](../../../tests/model/module/spec/wording/catalog/test_catalog.py#L1) | +207 | −0 |
| [`tests/module/spec/wording/catalog/test_catalog.py`](../../../tests/module/spec/wording/catalog/test_catalog.py) | Added | [1-59](../../../tests/module/spec/wording/catalog/test_catalog.py#L1) | +59 | −0 |
| [`tests/module/spec/wording/exception/test_wording_errors.py`](../../../tests/module/spec/wording/exception/test_wording_errors.py) | Added | [1-38](../../../tests/module/spec/wording/exception/test_wording_errors.py#L1) | +38 | −0 |
| [`tests/module/spec/wording/measure/test_measure.py`](../../../tests/module/spec/wording/measure/test_measure.py) | Added | [1-116](../../../tests/module/spec/wording/measure/test_measure.py#L1) | +116 | −0 |
| [`tests/module/spec/wording/selection/test_selection.py`](../../../tests/module/spec/wording/selection/test_selection.py) | Added | [1-112](../../../tests/module/spec/wording/selection/test_selection.py#L1) | +112 | −0 |
| [`tests/module/spec/wording/statement/test_statement.py`](../../../tests/module/spec/wording/statement/test_statement.py) | Added | [1-91](../../../tests/module/spec/wording/statement/test_statement.py#L1) | +91 | −0 |
| [`tests/module/spec/wording/test_behaviour.py`](../../../tests/module/spec/wording/test_behaviour.py) | Added | [1-139](../../../tests/module/spec/wording/test_behaviour.py#L1) | +139 | −0 |
| [`tests/module/spec/wording/test_wording.py`](../../../tests/module/spec/wording/test_wording.py) | Added | [1-217](../../../tests/module/spec/wording/test_wording.py#L1) | +217 | −0 |
| **33 files** | | | **+6406** | **−8** |
<!-- /changes -->

- [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml), lines [`7471-7480`](../../../src/hscaffold/conf/app.yaml#L7471-L7480): the `spec-wording` section, as data (D47).
- [`src/hscaffold/model/module/spec/wording/catalog/catalog.py`](../../../src/hscaffold/model/module/spec/wording/catalog/catalog.py) and its [exceptions](../../../src/hscaffold/model/module/spec/wording/catalog/exception/wording_catalog_exceptions.py): the frozen model with one validator per field and no default.
- [`src/hscaffold/module/spec/wording/catalog/catalog.py`](../../../src/hscaffold/module/spec/wording/catalog/catalog.py) and [`wording_errors.py`](../../../src/hscaffold/module/spec/wording/exception/wording_errors.py): the section reader and its error.
- [`src/hscaffold/module/spec/wording/statement/statement.py`](../../../src/hscaffold/module/spec/wording/statement/statement.py): the sentence reader with start lines.
- [`src/hscaffold/module/spec/wording/wording.py`](../../../src/hscaffold/module/spec/wording/wording.py): `WordingCheck`.
- [`src/hscaffold/module/spec/wording/measure/measure.py`](../../../src/hscaffold/module/spec/wording/measure/measure.py): `MeasureCheck`.
- [`src/hscaffold/module/spec/wording/selection/selection.py`](../../../src/hscaffold/module/spec/wording/selection/selection.py): `WordingSelection`.
- READMEs and graphs: [`conf/README.md`](../../../src/hscaffold/conf/README.md), [`module/spec/README.md`](../../../src/hscaffold/module/spec/README.md), [`model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md), and the new [`wording/README.md`](../../../src/hscaffold/module/spec/wording/README.md) and [model README](../../../src/hscaffold/model/module/spec/wording/README.md), with redrawn `graph.svg` files.
- Tests: [`tests/model/module/spec/wording/catalog/test_catalog.py`](../../../tests/model/module/spec/wording/catalog/test_catalog.py) and the files under [`tests/module/spec/wording/`](../../../tests/module/spec/wording/test_wording.py), including [`test_behaviour.py`](../../../tests/module/spec/wording/test_behaviour.py), which runs the checks through `SpecCheck`.

## 🧪 How to test it

```bash
uv run pytest tests/module/spec/wording tests/model/module/spec/wording -n 2
uv run pytest tests/convention -n 2
uv run mypy src/hscaffold
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 23239 passed, 30 skipped.
- [mypy](tests-evidences/mypy.txt): no issues.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [onto develop](tests-evidences/onto-develop.txt), [verdict](tests-evidences/verdict.json), [ticket refs](tests-evidences/ticket-refs.txt).

## 🧐 Assumptions accepted

- T3.32's clarification question is merged; `SemanticCheck`, `SpecClarification` and `ClarificationCheck.WORDING/MEASURE` are used unchanged.
- The `specs.wording`, `specs.checks` keys and `spec check` are Proposed: the defaults sit in `spec-wording` as data, and the `harness.yaml` keys are left to the ticket that holds `SpecsConfig`.
- The 60-word limit and the four vague words are the Proposed defaults of UC-F4-08, shipped as data.
- The checks are not wired into the command because T3.37 holds `SpecsConfig` and `command/spec/spec.py`; criterion 8 is shown at module level (TKT-16).
- A requirement is a page whose kind is in `requirement-kinds` (`req`); its words are read case-insensitively in Statement; a scenario is a non-empty Acceptance criteria, where `None` and `None.` are empty.
- Quality words are a list apart from vague words, so one word never raises two questions; a statement with a digit counts as measured.
- The bands of an objective (BR-F11-08), a bare target and `--changed --base` are not delivered.
- No coercion (`'60'`, `60.0`, bool are refused), one exception for all four word lists, case-insensitive comparison and kinds matched to `[a-z]+`.
- A malformed `app.yaml` is `SEAppConfigUnreadable`, and a raw `ValidationError` becomes `SEWordingCatalogUnreadable`.
- A sentence's line is that of its first character; the `---` rule line is not prose.
- Test catalogues use kebab-case keys through `model_validate`, and findings are picked by a word of their text.
- `test_behaviour.py` uses the private `CheckProject._write_tree` and `_page`, which it may not change.
- `catalog(Optional[...])` is written with no space in docstrings to pass the British-English scanner.
- One finding per distinct line and word; targets come from the page's other statements, at most three, deduplicated.
- READMEs and graphs are redrawn, and `spec-wording` is appended at the end of `app.yaml`.
- The mypy errors seen in other tasks' tests are resolved on the integrated tree.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/command/spec/spec.py`](../../../src/hscaffold/command/spec/spec.py), [`src/hscaffold/model/core/config/spec/config.py`](../../../src/hscaffold/model/core/config/spec/config.py), [`tests/module/spec/wording/test_behaviour.py`](../../../tests/module/spec/wording/test_behaviour.py) | `hscaffold spec check` does not run the checks yet and `harness.yaml` has no `specs.checks` or `specs.wording` key. Once T3.37 releases these files, a later P3 ticket adds the optional keys (D47), passes `WordingSelection(...).checks(specs.checks)` to `SpecCheck`, and tests it through the command. |
| [`src/hscaffold/module/spec/wording/README.md`](../../../src/hscaffold/module/spec/wording/README.md) | Reword three places: "a project may change them", "the clarification flow runs them", and the placeholder row, which lacks its second option "Link an open question instead". |
| [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md) | Redraw the broken tree connectors under `template/` so `wording/` comes last. |
| [`tests/convention/scanner/prose/british_spelling.py`](../../../tests/convention/scanner/prose/british_spelling.py) | Treat the first token of an Args or Attributes entry as code, then restore `catalog (Optional[WordingCatalog])` in [`wording.py`](../../../src/hscaffold/module/spec/wording/wording.py), [`measure.py`](../../../src/hscaffold/module/spec/wording/measure/measure.py) and [`selection.py`](../../../src/hscaffold/module/spec/wording/selection/selection.py). |
| [`src/hscaffold/module/spec/wording/statement/statement.py`](../../../src/hscaffold/module/spec/wording/statement/statement.py), [`measure.py`](../../../src/hscaffold/module/spec/wording/measure/measure.py) | `_clean`, `words` and `_first_word` log at DEBUG on every line or statement. Mark them "Runs for every event" and drop the per-call logs. |
| [`src/hscaffold/module/spec/wording/measure/measure.py`](../../../src/hscaffold/module/spec/wording/measure/measure.py), [`tests/module/spec/wording/measure/test_measure.py`](../../../tests/module/spec/wording/measure/test_measure.py) | Count a statement as measured only when it matches `TARGET`, not any digit, and add that case to the tests. |
| [`src/hscaffold/module/spec/wording/wording.py`](../../../src/hscaffold/module/spec/wording/wording.py), [`measure.py`](../../../src/hscaffold/module/spec/wording/measure/measure.py) | Move the lazy catalogue loading, written twice, into a shared base. |
