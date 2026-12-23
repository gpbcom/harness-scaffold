# 🎫 T3.34: Glossary and terminology drift

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Reads the glossary table of the specifications into glossary terms.
- Asks a question for a term a page uses that the glossary lacks, and for a second word for a term it defines.
- Asks a question when the corpus uses another spelling or another sense of a term.
- Never refuses and never changes the exit code: with no terminal, each question is a warning line.

## 🏗️ How it works

1. **The term model:** [`GlossaryTerm`](../../../src/hscaffold/model/module/spec/glossary/term/term.py#L18) holds `term`, `definition`, `aliases` and `pages`. Its validators strip and refuse empty values ([`term.py:40`](../../../src/hscaffold/model/module/spec/glossary/term/term.py#L40), [`term.py:57`](../../../src/hscaffold/model/module/spec/glossary/term/term.py#L57), [`term.py:74`](../../../src/hscaffold/model/module/spec/glossary/term/term.py#L74)), and an alias equal to its own term is refused ([`term.py:132`](../../../src/hscaffold/model/module/spec/glossary/term/term.py#L132)).
2. **Reading the glossary page:** [`GlossaryPage.rows`](../../../src/hscaffold/module/spec/glossary/page/page.py#L184) finds the first table with a Term and a Definition column and builds one term per row. [`document`](../../../src/hscaffold/module/spec/glossary/page/page.py#L156) turns a missing or unreadable page into `SEGlossaryUnreadable`. [`exceptions`](../../../src/hscaffold/module/spec/glossary/page/page.py#L215) reads the Exceptions list.
3. **Matching words:** [`GlossaryVariant`](../../../src/hscaffold/module/spec/glossary/variant/variant.py#L9) normalises a spelling ([`normalised`](../../../src/hscaffold/module/spec/glossary/variant/variant.py#L87)), removes plural endings ([`_singular`](../../../src/hscaffold/module/spec/glossary/variant/variant.py#L45)) and builds the exact and stem patterns ([`exact`](../../../src/hscaffold/module/spec/glossary/variant/variant.py#L114), [`pattern`](../../../src/hscaffold/module/spec/glossary/variant/variant.py#L130)).
4. **The glossary check:** [`GlossaryCheck.questions`](../../../src/hscaffold/module/spec/glossary/check/check.py#L292) asks once when the page is missing, gives one notice when it is unreadable, and otherwise compiles each term's patterns once per run. [`_glossary_findings`](../../../src/hscaffold/module/spec/glossary/check/check.py#L82) reports duplicate terms. [`_page_findings`](../../../src/hscaffold/module/spec/glossary/check/check.py#L151) asks about a second word, skips the term itself or an alias that its exact pattern fully matches ([`check.py:190`](../../../src/hscaffold/module/spec/glossary/check/check.py#L190)), and adds an alias hint as a notice. [`_candidates`](../../../src/hscaffold/module/spec/glossary/check/check.py#L224) finds bold words absent from the glossary and names the nearest term.
5. **The drift check:** [`DriftCheck.questions`](../../../src/hscaffold/module/spec/glossary/drift/drift.py#L220) indexes the terms ([`_index`](../../../src/hscaffold/module/spec/glossary/drift/drift.py#L184)), then for each page reads other spellings ([`_spellings`](../../../src/hscaffold/module/spec/glossary/drift/drift.py#L77)) and other senses of a defined word ([`_senses`](../../../src/hscaffold/module/spec/glossary/drift/drift.py#L145)).
6. **Notices:** a check keeps its warnings in `notices` ([`semantic.py`](../../../src/hscaffold/module/spec/check/semantic/semantic.py)). [`SpecClarification._gather`](../../../src/hscaffold/module/spec/clarification/clarification.py#L147) merges them once each after a check returns ([`clarification.py:174`](../../../src/hscaffold/module/spec/clarification/clarification.py#L174)) and writes them at the end ([`clarification.py:423`](../../../src/hscaffold/module/spec/clarification/clarification.py#L423)).

```mermaid
flowchart LR
    P[GlossaryPage] --> T[GlossaryTerm rows]
    T --> G[GlossaryCheck]
    T --> D[DriftCheck]
    V[GlossaryVariant] --> G
    V --> D
    G --> Q[Clarification questions]
    D --> Q
    G --> N[Notices]
    D --> N
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md) | Modified | [58](../../../src/hscaffold/model/module/spec/README.md#L58), [73](../../../src/hscaffold/model/module/spec/README.md#L73), [158-160](../../../src/hscaffold/model/module/spec/README.md#L158), [578-596](../../../src/hscaffold/model/module/spec/README.md#L578), [680-685](../../../src/hscaffold/model/module/spec/README.md#L680), [736](../../../src/hscaffold/model/module/spec/README.md#L736) | +31 | −0 |
| [`src/hscaffold/model/module/spec/glossary/__init__.py`](../../../src/hscaffold/model/module/spec/glossary/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/glossary/term/__init__.py`](../../../src/hscaffold/model/module/spec/glossary/term/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/glossary/term/exception/__init__.py`](../../../src/hscaffold/model/module/spec/glossary/term/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/spec/glossary/term/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/spec/glossary/term/exception/glossary_term_exceptions.py`](../../../src/hscaffold/model/module/spec/glossary/term/exception/glossary_term_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/spec/glossary/term/exception/glossary_term_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/spec/glossary/term/term.py`](../../../src/hscaffold/model/module/spec/glossary/term/term.py) | Added | [1-146](../../../src/hscaffold/model/module/spec/glossary/term/term.py#L1) | +146 | −0 |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Modified | [25-28](../../../src/hscaffold/module/spec/README.md#L25), [101-102](../../../src/hscaffold/module/spec/README.md#L101), [159-165](../../../src/hscaffold/module/spec/README.md#L159), [475](../../../src/hscaffold/module/spec/README.md#L475), [542-598](../../../src/hscaffold/module/spec/README.md#L542), [788-792](../../../src/hscaffold/module/spec/README.md#L788), [968](../../../src/hscaffold/module/spec/README.md#L968), [1055-1071](../../../src/hscaffold/module/spec/README.md#L1055), [1211-1212](../../../src/hscaffold/module/spec/README.md#L1211), [1217-1218](../../../src/hscaffold/module/spec/README.md#L1217) | +98 | −5 |
| [`src/hscaffold/module/spec/check/semantic/semantic.py`](../../../src/hscaffold/module/spec/check/semantic/semantic.py) | Modified | [22-23](../../../src/hscaffold/module/spec/check/semantic/semantic.py#L22), [29-30](../../../src/hscaffold/module/spec/check/semantic/semantic.py#L29), [42](../../../src/hscaffold/module/spec/check/semantic/semantic.py#L42) | +5 | −0 |
| [`src/hscaffold/module/spec/clarification/clarification.py`](../../../src/hscaffold/module/spec/clarification/clarification.py) | Modified | [51-52](../../../src/hscaffold/module/spec/clarification/clarification.py#L51), [160](../../../src/hscaffold/module/spec/clarification/clarification.py#L160), [173-178](../../../src/hscaffold/module/spec/clarification/clarification.py#L173) | +9 | −1 |
| [`src/hscaffold/module/spec/glossary/__init__.py`](../../../src/hscaffold/module/spec/glossary/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/glossary/check/__init__.py`](../../../src/hscaffold/module/spec/glossary/check/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/glossary/check/check.py`](../../../src/hscaffold/module/spec/glossary/check/check.py) | Added | [1-352](../../../src/hscaffold/module/spec/glossary/check/check.py#L1) | +352 | −0 |
| [`src/hscaffold/module/spec/glossary/drift/__init__.py`](../../../src/hscaffold/module/spec/glossary/drift/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/glossary/drift/drift.py`](../../../src/hscaffold/module/spec/glossary/drift/drift.py) | Added | [1-259](../../../src/hscaffold/module/spec/glossary/drift/drift.py#L1) | +259 | −0 |
| [`src/hscaffold/module/spec/glossary/exception/__init__.py`](../../../src/hscaffold/module/spec/glossary/exception/__init__.py) | Added | [1-8](../../../src/hscaffold/module/spec/glossary/exception/__init__.py#L1) | +8 | −0 |
| [`src/hscaffold/module/spec/glossary/exception/glossary_errors.py`](../../../src/hscaffold/module/spec/glossary/exception/glossary_errors.py) | Added | [1-28](../../../src/hscaffold/module/spec/glossary/exception/glossary_errors.py#L1) | +28 | −0 |
| [`src/hscaffold/module/spec/glossary/page/__init__.py`](../../../src/hscaffold/module/spec/glossary/page/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/glossary/page/page.py`](../../../src/hscaffold/module/spec/glossary/page/page.py) | Added | [1-235](../../../src/hscaffold/module/spec/glossary/page/page.py#L1) | +235 | −0 |
| [`src/hscaffold/module/spec/glossary/variant/__init__.py`](../../../src/hscaffold/module/spec/glossary/variant/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/glossary/variant/variant.py`](../../../src/hscaffold/module/spec/glossary/variant/variant.py) | Added | [1-150](../../../src/hscaffold/module/spec/glossary/variant/variant.py#L1) | +150 | −0 |
| [`tests/model/module/spec/glossary/term/test_term.py`](../../../tests/model/module/spec/glossary/term/test_term.py) | Added | [1-96](../../../tests/model/module/spec/glossary/term/test_term.py#L1) | +96 | −0 |
| [`tests/module/spec/check/semantic/test_semantic.py`](../../../tests/module/spec/check/semantic/test_semantic.py) | Modified | [64-66](../../../tests/module/spec/check/semantic/test_semantic.py#L64) | +3 | −0 |
| [`tests/module/spec/clarification/clarification/test_raise.py`](../../../tests/module/spec/clarification/clarification/test_raise.py) | Modified | [192-238](../../../tests/module/spec/clarification/clarification/test_raise.py#L192) | +47 | −0 |
| [`tests/module/spec/glossary/check/test_check.py`](../../../tests/module/spec/glossary/check/test_check.py) | Added | [1-201](../../../tests/module/spec/glossary/check/test_check.py#L1) | +201 | −0 |
| [`tests/module/spec/glossary/drift/test_drift.py`](../../../tests/module/spec/glossary/drift/test_drift.py) | Added | [1-156](../../../tests/module/spec/glossary/drift/test_drift.py#L1) | +156 | −0 |
| [`tests/module/spec/glossary/exception/test_glossary_errors.py`](../../../tests/module/spec/glossary/exception/test_glossary_errors.py) | Added | [1-38](../../../tests/module/spec/glossary/exception/test_glossary_errors.py#L1) | +38 | −0 |
| [`tests/module/spec/glossary/page/test_page.py`](../../../tests/module/spec/glossary/page/test_page.py) | Added | [1-112](../../../tests/module/spec/glossary/page/test_page.py#L1) | +112 | −0 |
| [`tests/module/spec/glossary/test_flow.py`](../../../tests/module/spec/glossary/test_flow.py) | Added | [1-130](../../../tests/module/spec/glossary/test_flow.py#L1) | +130 | −0 |
| [`tests/module/spec/glossary/test_speed.py`](../../../tests/module/spec/glossary/test_speed.py) | Added | [1-73](../../../tests/module/spec/glossary/test_speed.py#L1) | +73 | −0 |
| [`tests/module/spec/glossary/variant/test_variant.py`](../../../tests/module/spec/glossary/variant/test_variant.py) | Added | [1-65](../../../tests/module/spec/glossary/variant/test_variant.py#L1) | +65 | −0 |
| **30 files** | | | **+2282** | **−6** |
<!-- /changes -->

- [`src/hscaffold/model/module/spec/glossary/term/term.py`](../../../src/hscaffold/model/module/spec/glossary/term/term.py) and its exception file [`glossary_term_exceptions.py`](../../../src/hscaffold/model/module/spec/glossary/term/exception/glossary_term_exceptions.py): the E-F4-04 model and its exceptions.
- [`src/hscaffold/module/spec/glossary/page/page.py`](../../../src/hscaffold/module/spec/glossary/page/page.py): reads the table by hand, lines [`108-170`](../../../src/hscaffold/module/spec/glossary/page/page.py#L108-L170) region.
- [`src/hscaffold/module/spec/glossary/variant/variant.py`](../../../src/hscaffold/module/spec/glossary/variant/variant.py): plural and stem patterns, silent because it runs for every word.
- [`src/hscaffold/module/spec/glossary/check/check.py`](../../../src/hscaffold/module/spec/glossary/check/check.py) and [`drift/drift.py`](../../../src/hscaffold/module/spec/glossary/drift/drift.py): the two checks.
- [`src/hscaffold/module/spec/glossary/exception/glossary_errors.py`](../../../src/hscaffold/module/spec/glossary/exception/glossary_errors.py): `SEGlossaryUnreadable`.
- [`src/hscaffold/module/spec/check/semantic/semantic.py`](../../../src/hscaffold/module/spec/check/semantic/semantic.py) and [`clarification.py`](../../../src/hscaffold/module/spec/clarification/clarification.py): the `notices` attribute and its merge, so a check can warn without a question.
- [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) (section "The glossary checks", line 520) and [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md): documentation, plus the regenerated `.graphify/graph.svg` files.
- Tests: [`test_term.py`](../../../tests/model/module/spec/glossary/term/test_term.py), [`test_page.py`](../../../tests/module/spec/glossary/page/test_page.py), [`test_variant.py`](../../../tests/module/spec/glossary/variant/test_variant.py), [`test_check.py`](../../../tests/module/spec/glossary/check/test_check.py), [`test_drift.py`](../../../tests/module/spec/glossary/drift/test_drift.py), [`test_glossary_errors.py`](../../../tests/module/spec/glossary/exception/test_glossary_errors.py), [`test_flow.py`](../../../tests/module/spec/glossary/test_flow.py), [`test_speed.py`](../../../tests/module/spec/glossary/test_speed.py), and the extended [`test_semantic.py`](../../../tests/module/spec/check/semantic/test_semantic.py) and [`test_raise.py`](../../../tests/module/spec/clarification/clarification/test_raise.py).

## 🧪 How to test it

```bash
uv run pytest tests/module/spec/glossary tests/model/module/spec/glossary -n 2
uv run pytest tests/module/spec/clarification tests/module/spec/check -n 2
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): the whole suite passes.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): clean.
- [Ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [verdict](tests-evidences/verdict.json) and [onto develop](tests-evidences/onto-develop.txt).

## 🧐 Assumptions accepted

- The plural rules of `GlossaryVariant._singular` are a conservative English heuristic; irregular plurals are left to the exact-pattern guard. The specifications fix no plural algorithm (TKT-8).
- A DEBUG bound of 1,000 records for a run over the test project plus one page of 6,000 words is an acceptable proxy for "records grow with pages, not words". Before the fix the same page wrote more than 2,000 records.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`page.py`](../../../src/hscaffold/module/spec/glossary/page/page.py), [`README.md`](../../../src/hscaffold/module/spec/README.md) | The default page `00-vision/glossary.md` has no ID in its file name, so `SpecIdCheck` refuses it. The recommended option of AC5 points to a page that makes `spec check` fail. Settle it before wiring the checks into `spec check`: exempt the glossary page, or change the default; record an open question if the specifications do not settle it. |
| [`README.md`](../../../src/hscaffold/module/spec/README.md) | It calls `specs.glossary` and `specs.checks` keys of `app.yaml`, in the status note and under "Not wired yet". UC-F4-08 makes them keys of `harness.yaml`. Fix both sentences. |
| [`drift.py`](../../../src/hscaffold/module/spec/glossary/drift/drift.py) | `DriftCheck` is also the name of `hscaffold.engine.managed.drift.drift.DriftCheck`. Consider `TerminologyDriftCheck`. |
| [`page.py`](../../../src/hscaffold/module/spec/glossary/page/page.py) | One invalid row raises `SEGlossaryUnreadable` and skips both checks. Consider asking about that row and reading the others. |
| [`check.py`](../../../src/hscaffold/module/spec/glossary/check/check.py) | Nothing fills `GlossaryTerm.pages`: it is always `[]`. Compute it, or state in the README that it is left for later. |
| [`check.py`](../../../src/hscaffold/module/spec/glossary/check/check.py), [`variant.py`](../../../src/hscaffold/module/spec/glossary/variant/variant.py) | The five-letter stem also matches derived words (`enforced` for Enforcer, `engineering` for Engine, `decisive` for Decision), and every bold emphasis of up to four words is asked about. Expect noise on a real corpus: limit stems to multi-word terms, or require a difference in a word of a multi-word term. |
| [`check.py`](../../../src/hscaffold/module/spec/glossary/check/check.py), [`drift.py`](../../../src/hscaffold/module/spec/glossary/drift/drift.py) | Each check walks the folder again although `SpecCheck.read` added the pages, and `known` is rebuilt for every page. Build it once per run and walk only when the tree is empty. |
| [`spec.py`](../../../src/hscaffold/command/spec/spec.py) | The command does not pass the checks to `SpecCheck` and does not read `specs.glossary` or `specs.checks`. Name the ticket that wires T3.33 and T3.34 into the command and the configuration. |
| [`test_speed.py`](../../../tests/module/spec/glossary/test_speed.py) | The 15 s limit reads the budget plus the 50 percent the Measure allows, on tiny pages. Use pages of a few hundred words and about 60 terms. |
| [`variant.py`](../../../src/hscaffold/module/spec/glossary/variant/variant.py), [`test_variant.py`](../../../tests/module/spec/glossary/variant/test_variant.py) | The `-ies` rule turns `series` into `sery` and `species` into `specy`, so those lose their alias hint and second-word question. `quizzes` becomes `quizz`, and `analyses` still gets a question. Keep a short list of words that keep `-ies`, like `ES_STEMS`, and add the cases to the `normalised` parametrisation. |
| [`variant.py`](../../../src/hscaffold/module/spec/glossary/variant/variant.py) | `GlossaryVariant` no longer logs but still takes, stores and documents a `logger`. Drop it, or note that the variant stays silent. |
| [`test_speed.py`](../../../tests/module/spec/glossary/test_speed.py) | `test_the_debug_records_grow_with_the_pages_not_the_words` should also assert that at least one DEBUG record from `hscaffold.module.spec.glossary` was captured, so the bound cannot pass on zero records. |
