# 🎫 T3.36: Contradictions across the specifications

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Finds the pages of the specifications that cite at least two of the same IDs and whose numbers, limits, units, enum values or modal verbs next to those IDs differ.
- Asks an AI coding tool, when one is set up, to confirm each pair from the two statements alone. With no tool, or an agent that fails, the pair stays "possible".
- Turns each remaining pair into one clarification question with the first page, the second page, both or neither as options.
- Runs by default inside `hscaffold spec check`, as a warning that never changes the exit code and never edits a page. The Proposed `hscaffold spec contradictions` command is not wired yet.

## 🏗️ How it works

1. **Vocabulary:** the spellings of units, limits and modal verbs are data in the `spec-contradiction` section of [`src/hscaffold/conf/app.yaml:7471`](../../../src/hscaffold/conf/app.yaml#L7471), validated by [`ContradictionVocabulary`](../../../src/hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py#L19).
2. **Values of a line:** `StatementValues.of_line` finds numbers, limits, modals and enum values in a cited line, in [`value.py:143`](../../../src/hscaffold/module/spec/contradiction/value/value.py#L143). `differences` compares two lines in [`value.py:204`](../../../src/hscaffold/module/spec/contradiction/value/value.py#L204).
3. **Pairing:** `CitingPairs.pairs` indexes pages by ID and keeps the pairs sharing at least two IDs ([`pair.py:129`](../../../src/hscaffold/module/spec/contradiction/pair/pair.py#L129)). `candidates` then compares lines within those pairs only ([`pair.py:161`](../../../src/hscaffold/module/spec/contradiction/pair/pair.py#L161)), so the cost follows NFR-PERF-03 and not the corpus squared.
4. **Models:** each candidate is a [`ContradictionCandidate`](../../../src/hscaffold/model/module/spec/contradiction/candidate/candidate.py#L23) of two [`ContradictionStatement`](../../../src/hscaffold/model/module/spec/contradiction/statement/statement.py#L22), with a status from [`enums.py`](../../../src/hscaffold/model/module/spec/contradiction/enums.py#L8).
5. **Selecting candidates:** `ContradictionCheck.candidates` skips pages whose IDs check fails and records a notice, in [`contradiction.py:193`](../../../src/hscaffold/module/spec/contradiction/contradiction.py#L193).
6. **Confirmation:** `confirm` runs one `asyncio.run` over `_review_all` ([`contradiction.py:160`](../../../src/hscaffold/module/spec/contradiction/contradiction.py#L160), [`contradiction.py:231`](../../../src/hscaffold/module/spec/contradiction/contradiction.py#L231)). Each review is [`ContradictionAgent.review`](../../../src/hscaffold/module/spec/contradiction/agent/agent.py#L104), which sees only the two statements ([`agent.py:84`](../../../src/hscaffold/module/spec/contradiction/agent/agent.py#L84)). A cleared pair is dropped. An unreachable agent or an answer that is not a real bool keeps the pair "possible" with a warning.
7. **Question:** `finding` builds the question, with the proposed edit only when each differing span occurs once in the target line, in [`contradiction.py:260`](../../../src/hscaffold/module/spec/contradiction/contradiction.py#L260). `questions` is the entry point of the check ([`contradiction.py:303`](../../../src/hscaffold/module/spec/contradiction/contradiction.py#L303)).
8. **Asking:** `SpecClarification` collects the notices of each check once, in [`clarification.py:174`](../../../src/hscaffold/module/spec/clarification/clarification.py#L174), and logs a warning only when a check gave notices ([`clarification.py:178`](../../../src/hscaffold/module/spec/clarification/clarification.py#L178)). The record keeps an answer such as "both hold" until a statement changes.
9. **In `spec check`:** `SpecCheck` defaults `checks=None` to `[ContradictionCheck()]` and `[]` to none, in [`check.py:90`](../../../src/hscaffold/module/spec/check/check.py#L90).
10. **Module flow:** [`ContradictionSearch.search`](../../../src/hscaffold/module/spec/contradiction/search/search.py#L120) is the flow the future command will call.

```mermaid
flowchart LR
    A[Pages] --> B[CitingPairs]
    B --> C[StatementValues.differences]
    C --> D[ContradictionAgent]
    D --> E[ContradictionCheck.finding]
    E --> F[SpecClarification]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [106](../../../src/hscaffold/conf/README.md#L106) | +1 | −0 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [7493-7517](../../../src/hscaffold/conf/app.yaml#L7493) | +25 | −0 |
| [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md) | Modified | [28](../../../src/hscaffold/model/module/spec/README.md#L28), [60](../../../src/hscaffold/model/module/spec/README.md#L60), [64](../../../src/hscaffold/model/module/spec/README.md#L64), [593-642](../../../src/hscaffold/model/module/spec/README.md#L593), [668](../../../src/hscaffold/model/module/spec/README.md#L668), [720-738](../../../src/hscaffold/model/module/spec/README.md#L720) | +73 | −7 |
| [`src/hscaffold/model/module/spec/contradiction/__init__.py`](../../../src/hscaffold/model/module/spec/contradiction/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/candidate/__init__.py`](../../../src/hscaffold/model/module/spec/contradiction/candidate/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/candidate/candidate.py`](../../../src/hscaffold/model/module/spec/contradiction/candidate/candidate.py) | Added | [1-177](../../../src/hscaffold/model/module/spec/contradiction/candidate/candidate.py#L1) | +177 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/candidate/exception/__init__.py`](../../../src/hscaffold/model/module/spec/contradiction/candidate/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/spec/contradiction/candidate/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/candidate/exception/contradiction_candidate_exceptions.py`](../../../src/hscaffold/model/module/spec/contradiction/candidate/exception/contradiction_candidate_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/spec/contradiction/candidate/exception/contradiction_candidate_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/enums.py`](../../../src/hscaffold/model/module/spec/contradiction/enums.py) | Added | [1-36](../../../src/hscaffold/model/module/spec/contradiction/enums.py#L1) | +36 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/statement/__init__.py`](../../../src/hscaffold/model/module/spec/contradiction/statement/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/statement/exception/__init__.py`](../../../src/hscaffold/model/module/spec/contradiction/statement/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/spec/contradiction/statement/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/statement/exception/contradiction_statement_exceptions.py`](../../../src/hscaffold/model/module/spec/contradiction/statement/exception/contradiction_statement_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/spec/contradiction/statement/exception/contradiction_statement_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/statement/statement.py`](../../../src/hscaffold/model/module/spec/contradiction/statement/statement.py) | Added | [1-173](../../../src/hscaffold/model/module/spec/contradiction/statement/statement.py#L1) | +173 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/value/__init__.py`](../../../src/hscaffold/model/module/spec/contradiction/value/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/value/exception/__init__.py`](../../../src/hscaffold/model/module/spec/contradiction/value/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/spec/contradiction/value/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/value/exception/statement_value_exceptions.py`](../../../src/hscaffold/model/module/spec/contradiction/value/exception/statement_value_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/spec/contradiction/value/exception/statement_value_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/value/value.py`](../../../src/hscaffold/model/module/spec/contradiction/value/value.py) | Added | [1-129](../../../src/hscaffold/model/module/spec/contradiction/value/value.py#L1) | +129 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/vocabulary/__init__.py`](../../../src/hscaffold/model/module/spec/contradiction/vocabulary/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/vocabulary/exception/__init__.py`](../../../src/hscaffold/model/module/spec/contradiction/vocabulary/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/spec/contradiction/vocabulary/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/vocabulary/exception/contradiction_vocabulary_exceptions.py`](../../../src/hscaffold/model/module/spec/contradiction/vocabulary/exception/contradiction_vocabulary_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/spec/contradiction/vocabulary/exception/contradiction_vocabulary_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py`](../../../src/hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py) | Added | [1-85](../../../src/hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py#L1) | +85 | −0 |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Modified | [209-213](../../../src/hscaffold/module/spec/README.md#L209), [414-417](../../../src/hscaffold/module/spec/README.md#L414), [551-625](../../../src/hscaffold/module/spec/README.md#L551), [873-877](../../../src/hscaffold/module/spec/README.md#L873), [1057](../../../src/hscaffold/module/spec/README.md#L1057), [1117-1134](../../../src/hscaffold/module/spec/README.md#L1117) | +108 | −3 |
| [`src/hscaffold/module/spec/check/check.py`](../../../src/hscaffold/module/spec/check/check.py) | Modified | [26](../../../src/hscaffold/module/spec/check/check.py#L26), [51-52](../../../src/hscaffold/module/spec/check/check.py#L51), [85](../../../src/hscaffold/module/spec/check/check.py#L85), [90](../../../src/hscaffold/module/spec/check/check.py#L90) | +5 | −2 |
| [`src/hscaffold/module/spec/clarification/clarification.py`](../../../src/hscaffold/module/spec/clarification/clarification.py) | Modified | [178-181](../../../src/hscaffold/module/spec/clarification/clarification.py#L178) | +4 | −1 |
| [`src/hscaffold/module/spec/contradiction/__init__.py`](../../../src/hscaffold/module/spec/contradiction/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/contradiction/agent/__init__.py`](../../../src/hscaffold/module/spec/contradiction/agent/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/contradiction/agent/agent.py`](../../../src/hscaffold/module/spec/contradiction/agent/agent.py) | Added | [1-133](../../../src/hscaffold/module/spec/contradiction/agent/agent.py#L1) | +133 | −0 |
| [`src/hscaffold/module/spec/contradiction/contradiction.py`](../../../src/hscaffold/module/spec/contradiction/contradiction.py) | Added | [1-317](../../../src/hscaffold/module/spec/contradiction/contradiction.py#L1) | +317 | −0 |
| [`src/hscaffold/module/spec/contradiction/exception/__init__.py`](../../../src/hscaffold/module/spec/contradiction/exception/__init__.py) | Added | [1-11](../../../src/hscaffold/module/spec/contradiction/exception/__init__.py#L1) | +11 | −0 |
| [`src/hscaffold/module/spec/contradiction/exception/contradiction_errors.py`](../../../src/hscaffold/module/spec/contradiction/exception/contradiction_errors.py) | Added | [1-28](../../../src/hscaffold/module/spec/contradiction/exception/contradiction_errors.py#L1) | +28 | −0 |
| [`src/hscaffold/module/spec/contradiction/pair/__init__.py`](../../../src/hscaffold/module/spec/contradiction/pair/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/contradiction/pair/pair.py`](../../../src/hscaffold/module/spec/contradiction/pair/pair.py) | Added | [1-180](../../../src/hscaffold/module/spec/contradiction/pair/pair.py#L1) | +180 | −0 |
| [`src/hscaffold/module/spec/contradiction/search/__init__.py`](../../../src/hscaffold/module/spec/contradiction/search/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/contradiction/search/search.py`](../../../src/hscaffold/module/spec/contradiction/search/search.py) | Added | [1-143](../../../src/hscaffold/module/spec/contradiction/search/search.py#L1) | +143 | −0 |
| [`src/hscaffold/module/spec/contradiction/value/__init__.py`](../../../src/hscaffold/module/spec/contradiction/value/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/contradiction/value/value.py`](../../../src/hscaffold/module/spec/contradiction/value/value.py) | Added | [1-230](../../../src/hscaffold/module/spec/contradiction/value/value.py#L1) | +230 | −0 |
| [`tests/model/module/spec/contradiction/candidate/test_candidate.py`](../../../tests/model/module/spec/contradiction/candidate/test_candidate.py) | Added | [1-141](../../../tests/model/module/spec/contradiction/candidate/test_candidate.py#L1) | +141 | −0 |
| [`tests/model/module/spec/contradiction/statement/test_statement.py`](../../../tests/model/module/spec/contradiction/statement/test_statement.py) | Added | [1-136](../../../tests/model/module/spec/contradiction/statement/test_statement.py#L1) | +136 | −0 |
| [`tests/model/module/spec/contradiction/test_enums.py`](../../../tests/model/module/spec/contradiction/test_enums.py) | Added | [1-50](../../../tests/model/module/spec/contradiction/test_enums.py#L1) | +50 | −0 |
| [`tests/model/module/spec/contradiction/value/test_value.py`](../../../tests/model/module/spec/contradiction/value/test_value.py) | Added | [1-112](../../../tests/model/module/spec/contradiction/value/test_value.py#L1) | +112 | −0 |
| [`tests/model/module/spec/contradiction/vocabulary/test_vocabulary.py`](../../../tests/model/module/spec/contradiction/vocabulary/test_vocabulary.py) | Added | [1-124](../../../tests/model/module/spec/contradiction/vocabulary/test_vocabulary.py#L1) | +124 | −0 |
| [`tests/module/spec/check/helpers.py`](../../../tests/module/spec/check/helpers.py) | Modified | [176](../../../tests/module/spec/check/helpers.py#L176), [178](../../../tests/module/spec/check/helpers.py#L178) | +2 | −2 |
| [`tests/module/spec/check/semantic/stand_in_check.py`](../../../tests/module/spec/check/semantic/stand_in_check.py) | Modified | [25](../../../tests/module/spec/check/semantic/stand_in_check.py#L25), [31](../../../tests/module/spec/check/semantic/stand_in_check.py#L31), [49](../../../tests/module/spec/check/semantic/stand_in_check.py#L49) | +3 | −0 |
| [`tests/module/spec/clarification/clarification/stand_in_check.py`](../../../tests/module/spec/clarification/clarification/stand_in_check.py) | Modified | [5](../../../tests/module/spec/clarification/clarification/stand_in_check.py#L5), [21](../../../tests/module/spec/clarification/clarification/stand_in_check.py#L21), [27-32](../../../tests/module/spec/clarification/clarification/stand_in_check.py#L27), [37](../../../tests/module/spec/clarification/clarification/stand_in_check.py#L37), [42](../../../tests/module/spec/clarification/clarification/stand_in_check.py#L42), [60](../../../tests/module/spec/clarification/clarification/stand_in_check.py#L60) | +11 | −2 |
| [`tests/module/spec/clarification/clarification/test_raise.py`](../../../tests/module/spec/clarification/clarification/test_raise.py) | Modified | [16](../../../tests/module/spec/clarification/clarification/test_raise.py#L16), [199-200](../../../tests/module/spec/clarification/clarification/test_raise.py#L199), [209-210](../../../tests/module/spec/clarification/clarification/test_raise.py#L209), [229](../../../tests/module/spec/clarification/clarification/test_raise.py#L229), [235-260](../../../tests/module/spec/clarification/clarification/test_raise.py#L235) | +32 | −10 |
| [`tests/module/spec/contradiction/agent/test_agent.py`](../../../tests/module/spec/contradiction/agent/test_agent.py) | Added | [1-108](../../../tests/module/spec/contradiction/agent/test_agent.py#L1) | +108 | −0 |
| [`tests/module/spec/contradiction/contradiction/helpers.py`](../../../tests/module/spec/contradiction/contradiction/helpers.py) | Added | [1-148](../../../tests/module/spec/contradiction/contradiction/helpers.py#L1) | +148 | −0 |
| [`tests/module/spec/contradiction/contradiction/test_confirmation.py`](../../../tests/module/spec/contradiction/contradiction/test_confirmation.py) | Added | [1-60](../../../tests/module/spec/contradiction/contradiction/test_confirmation.py#L1) | +60 | −0 |
| [`tests/module/spec/contradiction/contradiction/test_question.py`](../../../tests/module/spec/contradiction/contradiction/test_question.py) | Added | [1-70](../../../tests/module/spec/contradiction/contradiction/test_question.py#L1) | +70 | −0 |
| [`tests/module/spec/contradiction/contradiction/test_record.py`](../../../tests/module/spec/contradiction/contradiction/test_record.py) | Added | [1-46](../../../tests/module/spec/contradiction/contradiction/test_record.py#L1) | +46 | −0 |
| [`tests/module/spec/contradiction/contradiction/test_skip.py`](../../../tests/module/spec/contradiction/contradiction/test_skip.py) | Added | [1-55](../../../tests/module/spec/contradiction/contradiction/test_skip.py#L1) | +55 | −0 |
| [`tests/module/spec/contradiction/exception/test_contradiction_errors.py`](../../../tests/module/spec/contradiction/exception/test_contradiction_errors.py) | Added | [1-53](../../../tests/module/spec/contradiction/exception/test_contradiction_errors.py#L1) | +53 | −0 |
| [`tests/module/spec/contradiction/pair/test_pair.py`](../../../tests/module/spec/contradiction/pair/test_pair.py) | Added | [1-118](../../../tests/module/spec/contradiction/pair/test_pair.py#L1) | +118 | −0 |
| [`tests/module/spec/contradiction/search/helpers.py`](../../../tests/module/spec/contradiction/search/helpers.py) | Added | [1-103](../../../tests/module/spec/contradiction/search/helpers.py#L1) | +103 | −0 |
| [`tests/module/spec/contradiction/search/test_check.py`](../../../tests/module/spec/contradiction/search/test_check.py) | Added | [1-41](../../../tests/module/spec/contradiction/search/test_check.py#L1) | +41 | −0 |
| [`tests/module/spec/contradiction/search/test_search.py`](../../../tests/module/spec/contradiction/search/test_search.py) | Added | [1-51](../../../tests/module/spec/contradiction/search/test_search.py#L1) | +51 | −0 |
| [`tests/module/spec/contradiction/search/test_speed.py`](../../../tests/module/spec/contradiction/search/test_speed.py) | Added | [1-43](../../../tests/module/spec/contradiction/search/test_speed.py#L1) | +43 | −0 |
| [`tests/module/spec/contradiction/value/test_value.py`](../../../tests/module/spec/contradiction/value/test_value.py) | Added | [1-131](../../../tests/module/spec/contradiction/value/test_value.py#L1) | +131 | −0 |
| **58 files** | | | **+3662** | **−27** |
<!-- /changes -->

- [`src/hscaffold/model/module/spec/contradiction/`](../../../src/hscaffold/model/module/spec/contradiction/enums.py): the Pydantic models (candidate, statement, value, vocabulary), their enums and grouped exceptions. Each field has its own validator ([`candidate.py:48-153`](../../../src/hscaffold/model/module/spec/contradiction/candidate/candidate.py#L48-L153)).
- [`src/hscaffold/module/spec/contradiction/`](../../../src/hscaffold/module/spec/contradiction/contradiction.py): the extraction, pairing, agent, check, search flow and errors described above.
- [`src/hscaffold/module/spec/check/check.py`](../../../src/hscaffold/module/spec/check/check.py), line [`90`](../../../src/hscaffold/module/spec/check/check.py#L90): the contradiction check runs by default.
- [`src/hscaffold/module/spec/clarification/clarification.py`](../../../src/hscaffold/module/spec/clarification/clarification.py), lines [`160-180`](../../../src/hscaffold/module/spec/clarification/clarification.py#L160-L180): notices of each check are kept once and counted.
- [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml), line [`7471`](../../../src/hscaffold/conf/app.yaml#L7471): the `spec-contradiction` vocabulary.
- READMEs and graphs: [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md), [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md) and [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) describe the search, the models and the new section (TKT-29). The `.graphify/graph.svg` files are redrawn.
- Tests: [`tests/model/module/spec/contradiction/`](../../../tests/model/module/spec/contradiction/test_enums.py) for the models and [`tests/module/spec/contradiction/`](../../../tests/module/spec/contradiction/pair/test_pair.py) for the value, pair, agent, check, search and speed ([`test_speed.py`](../../../tests/module/spec/contradiction/search/test_speed.py)).
- Existing tests adapted: [`tests/module/spec/check/helpers.py`](../../../tests/module/spec/check/helpers.py) runs `SpecCheck` with `checks=[]`; [`stand_in_check.py`](../../../tests/module/spec/clarification/clarification/stand_in_check.py) takes its notices in the constructor, and [`test_raise.py`](../../../tests/module/spec/clarification/clarification/test_raise.py) follows.

## 🧪 How to test it

```bash
uv run pytest tests/model/module/spec/contradiction -n 2
uv run pytest tests/module/spec/contradiction -n 2
uv run pytest tests/module/spec/check tests/module/spec/clarification -n 2
uv run pytest tests/convention -n 2
```

## 🧾 Evidence

- [Onto develop](tests-evidences/onto-develop.txt): the ticket's changes merged onto `origin/develop` without conflict.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): pass.
- [mypy](tests-evidences/mypy.txt): passes.
- [pytest](tests-evidences/pytest.txt): passes.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [ticket refs](tests-evidences/ticket-refs.txt) and [plan view](tests-evidences/plan-view.txt): pass.
- [Verdict](tests-evidences/verdict.json): every check passed.

## 🧐 Assumptions accepted

- `hscaffold spec contradictions` (UC-F4-09) stays Proposed and unwired in T3.36: the ticket delivers the `ContradictionSearch` module flow and runs the contradiction check from `spec check`. The README now says so, which matches TICKET.md's recorded assumption.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Update the `spec check` paragraph: the contradiction check runs by default, asks in a terminal, is a warning with no terminal, and is listed under `questions` in JSON. Name the semantic checks that are still not built. |
| [`src/hscaffold/module/spec/change/merge/merge.py`](../../../src/hscaffold/module/spec/change/merge/merge.py) | Pass `checks=[]` to the post-merge `SpecCheck` (or decide on purpose that the merge re-check asks), and add a merge test that asserts no contradiction question is raised after a `--yes` merge. |
| [`src/hscaffold/module/spec/contradiction/contradiction.py`](../../../src/hscaffold/module/spec/contradiction/contradiction.py) | Keep the status and the line numbers out of the text that keys the closed question (for example, put the status in a notice or in the option labels), and add a test in [`test_record.py`](../../../tests/module/spec/contradiction/contradiction/test_record.py) where the status flips between runs. |
| [`src/hscaffold/module/spec/contradiction/value/value.py`](../../../src/hscaffold/module/spec/contradiction/value/value.py) and [`src/hscaffold/module/spec/change/contradiction/search.py`](../../../src/hscaffold/module/spec/change/contradiction/search.py) | In a later ticket, have the change proposal search reuse `CitingPairs`/`StatementValues` (or merge them into a single comparator), so the two searches cannot disagree. |
| [`src/hscaffold/module/spec/contradiction/search/search.py`](../../../src/hscaffold/module/spec/contradiction/search/search.py) and [`src/hscaffold/module/spec/check/check.py`](../../../src/hscaffold/module/spec/check/check.py) | Move `read` into `SpecFlow` with its message and progress label as parameters, and call it from both flows. |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Restore `ContradictionSearch` as the subject of "it reads every page of the folder" (line 553), for example "`ContradictionSearch` is the module flow that the Proposed `hscaffold spec contradictions` command will call (not wired yet). It reads every page of the folder, ...". |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Re-wrap the reworded Business logic bullet (line 210) and the How it works paragraph (line 553) to 120 characters, like the surrounding prose. |
