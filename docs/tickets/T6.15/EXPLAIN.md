# 🎫 T6.15: The efficiency report of an epic

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- An epic `E<n>.<m>` now has an efficiency report, next to the report of a phase ([UC-F7-10](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md)).
- Its facts are collected from the roadmap, the progress files and the done check, and can be printed as lines or as JSON.
- A report is kept only when every figure comes from those facts, every lever has a valid ID and a priority, and every lever of the previous epic is cited.
- A phase report behaves as before, and may now cite epic lever IDs.
- No command is wired yet: the flows are called from code.

## 🏗️ How it works

1. **Collect:** the epic collection reads the facts of the epic, in [`src/hscaffold/module/rule/efficiency/epic/collect/collect.py:95-117`](../../../src/hscaffold/module/rule/efficiency/epic/collect/collect.py#L95-L117). With `as_json` it prints the JSON document and writes nothing. Otherwise it prints the lines and calls the report writing.
2. **Check the epic ID:** the text is stripped and must be written `E<n>.<m>`, in [`src/hscaffold/module/rule/efficiency/epic/fact/fact.py:83-103`](../../../src/hscaffold/module/rule/efficiency/epic/fact/fact.py#L83-L103).
3. **List its tickets:** the tickets are the roadmap rows whose epic cell starts with the epic ID, sorted by number, and an epic with none is refused, in [`src/hscaffold/module/rule/efficiency/epic/fact/fact.py:120-141`](../../../src/hscaffold/module/rule/efficiency/epic/fact/fact.py#L120-L141).
4. **Read the facts:** the done set and each ticket are read with the inherited phase reader methods, giving an `EpicFacts` with `host-available` false, in [`src/hscaffold/module/rule/efficiency/epic/fact/fact.py:158-177`](../../../src/hscaffold/module/rule/efficiency/epic/fact/fact.py#L158-L177).
5. **Validate the model:** the epic ID, the ticket list (no ticket twice) and the host flag are validated, in [`src/hscaffold/model/module/rule/efficiency/epic/epic.py:52-117`](../../../src/hscaffold/model/module/rule/efficiency/epic/epic.py#L52-L117).
6. **Print the lines:** one epic line, one line per ticket through the phase collection's `ticket_line`, then the host line, in [`src/hscaffold/module/rule/efficiency/epic/collect/collect.py:67-82`](../../../src/hscaffold/module/rule/efficiency/epic/collect/collect.py#L67-L82).
7. **Refuse an unfinished epic:** the writing reads the facts again and raises when a ticket is not done, before any agent runs, in [`src/hscaffold/module/rule/efficiency/epic/writing/writing.py:139-146`](../../../src/hscaffold/module/rule/efficiency/epic/writing/writing.py#L139-L146).
8. **Find the earlier reports:** the previous epic is the one before in the sorted list of all epics ([`src/hscaffold/module/rule/efficiency/epic/fact/fact.py:143-156`](../../../src/hscaffold/module/rule/efficiency/epic/fact/fact.py#L143-L156)), and the phase before is `P<n-1>` ([`src/hscaffold/module/rule/efficiency/epic/writing/writing.py:73-86`](../../../src/hscaffold/module/rule/efficiency/epic/writing/writing.py#L73-L86)). Each report is read only when its file exists ([`src/hscaffold/module/rule/efficiency/epic/writing/writing.py:147-150`](../../../src/hscaffold/module/rule/efficiency/epic/writing/writing.py#L147-L150)).
9. **Ask the analyst:** the prompt holds the phase template with the epic ID, the facts as JSON, the earlier reports and the rules for figures and lever IDs ([`src/hscaffold/module/rule/efficiency/epic/writing/writing.py:88-122`](../../../src/hscaffold/module/rule/efficiency/epic/writing/writing.py#L88-L122)). It is run once by the phase flow's `analyse` ([`src/hscaffold/module/rule/efficiency/writing/writing.py:153-186`](../../../src/hscaffold/module/rule/efficiency/writing/writing.py#L153-L186)).
10. **Check the answer:** the shared checks run with the epic lever pattern, then one finding is added for each lever of the previous report that the new text never cites, in [`src/hscaffold/module/rule/efficiency/epic/check/check.py:89-111`](../../../src/hscaffold/module/rule/efficiency/epic/check/check.py#L89-L111). The shared checks are in [`src/hscaffold/module/rule/efficiency/check/check.py:348-373`](../../../src/hscaffold/module/rule/efficiency/check/check.py#L348-L373).
11. **Keep or refuse:** with findings, they are printed and nothing is written. Without any, the report is written as `EFFICIENCY-E<n>.<m>.md`, in [`src/hscaffold/module/rule/efficiency/epic/writing/writing.py:152-162`](../../../src/hscaffold/module/rule/efficiency/epic/writing/writing.py#L152-L162).
12. **Check a report later:** the same findings can be run on a report already on disk, in [`src/hscaffold/module/rule/efficiency/epic/check/check.py:113-140`](../../../src/hscaffold/module/rule/efficiency/epic/check/check.py#L113-L140).

```mermaid
sequenceDiagram
    participant C as EpicEfficiencyCollection
    participant R as EpicFactsReader
    participant W as EpicReportWriting
    participant A as EfficiencyReportWriting.analyse
    participant K as EpicReportCheck
    participant F as EfficiencyReportFile
    C->>R: read_epic
    C->>W: write
    W->>R: read_epic, previous
    W->>F: read earlier reports
    W->>A: prompt
    W->>K: findings
    W->>F: write when there is no finding
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/model/module/rule/README.md`](../../../src/hscaffold/model/module/rule/README.md) | Modified | [55-57](../../../src/hscaffold/model/module/rule/README.md#L55), [543-544](../../../src/hscaffold/model/module/rule/README.md#L543), [557-561](../../../src/hscaffold/model/module/rule/README.md#L557), [584](../../../src/hscaffold/model/module/rule/README.md#L584), [601](../../../src/hscaffold/model/module/rule/README.md#L601), [660](../../../src/hscaffold/model/module/rule/README.md#L660), [662-663](../../../src/hscaffold/model/module/rule/README.md#L662) | +15 | −2 |
| [`src/hscaffold/model/module/rule/efficiency/epic/__init__.py`](../../../src/hscaffold/model/module/rule/efficiency/epic/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/rule/efficiency/epic/epic.py`](../../../src/hscaffold/model/module/rule/efficiency/epic/epic.py) | Added | [1-117](../../../src/hscaffold/model/module/rule/efficiency/epic/epic.py#L1) | +117 | −0 |
| [`src/hscaffold/model/module/rule/efficiency/epic/exception/__init__.py`](../../../src/hscaffold/model/module/rule/efficiency/epic/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/rule/efficiency/epic/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/rule/efficiency/epic/exception/epic_facts_exceptions.py`](../../../src/hscaffold/model/module/rule/efficiency/epic/exception/epic_facts_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/rule/efficiency/epic/exception/epic_facts_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md) | Modified | [34-37](../../../src/hscaffold/module/rule/README.md#L34), [84](../../../src/hscaffold/module/rule/README.md#L84), [142-145](../../../src/hscaffold/module/rule/README.md#L142), [698-731](../../../src/hscaffold/module/rule/README.md#L698), [825](../../../src/hscaffold/module/rule/README.md#L825), [828-832](../../../src/hscaffold/module/rule/README.md#L828), [835](../../../src/hscaffold/module/rule/README.md#L835) | +50 | −5 |
| [`src/hscaffold/module/rule/efficiency/check/check.py`](../../../src/hscaffold/module/rule/efficiency/check/check.py) | Modified | [15](../../../src/hscaffold/module/rule/efficiency/check/check.py#L15), [31](../../../src/hscaffold/module/rule/efficiency/check/check.py#L31), [55](../../../src/hscaffold/module/rule/efficiency/check/check.py#L55), [202-204](../../../src/hscaffold/module/rule/efficiency/check/check.py#L202), [212-214](../../../src/hscaffold/module/rule/efficiency/check/check.py#L212), [231-233](../../../src/hscaffold/module/rule/efficiency/check/check.py#L231), [293-294](../../../src/hscaffold/module/rule/efficiency/check/check.py#L293), [297](../../../src/hscaffold/module/rule/efficiency/check/check.py#L297), [302-304](../../../src/hscaffold/module/rule/efficiency/check/check.py#L302), [309](../../../src/hscaffold/module/rule/efficiency/check/check.py#L309), [315](../../../src/hscaffold/module/rule/efficiency/check/check.py#L315), [330](../../../src/hscaffold/module/rule/efficiency/check/check.py#L330), [334](../../../src/hscaffold/module/rule/efficiency/check/check.py#L334), [337-338](../../../src/hscaffold/module/rule/efficiency/check/check.py#L337), [343-359](../../../src/hscaffold/module/rule/efficiency/check/check.py#L343), [368](../../../src/hscaffold/module/rule/efficiency/check/check.py#L368), [370](../../../src/hscaffold/module/rule/efficiency/check/check.py#L370), [375-386](../../../src/hscaffold/module/rule/efficiency/check/check.py#L375), [removed after 217](../../../src/hscaffold/module/rule/efficiency/check/check.py#L217), [removed after 340](../../../src/hscaffold/module/rule/efficiency/check/check.py#L340) | +55 | −24 |
| [`src/hscaffold/module/rule/efficiency/collect/collect.py`](../../../src/hscaffold/module/rule/efficiency/collect/collect.py) | Modified | [79-83](../../../src/hscaffold/module/rule/efficiency/collect/collect.py#L79), [119](../../../src/hscaffold/module/rule/efficiency/collect/collect.py#L119), [removed after 107](../../../src/hscaffold/module/rule/efficiency/collect/collect.py#L107) | +6 | −6 |
| [`src/hscaffold/module/rule/efficiency/epic/__init__.py`](../../../src/hscaffold/module/rule/efficiency/epic/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/efficiency/epic/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/efficiency/epic/check/__init__.py`](../../../src/hscaffold/module/rule/efficiency/epic/check/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/efficiency/epic/check/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/efficiency/epic/check/check.py`](../../../src/hscaffold/module/rule/efficiency/epic/check/check.py) | Added | [1-140](../../../src/hscaffold/module/rule/efficiency/epic/check/check.py#L1) | +140 | −0 |
| [`src/hscaffold/module/rule/efficiency/epic/collect/__init__.py`](../../../src/hscaffold/module/rule/efficiency/epic/collect/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/efficiency/epic/collect/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/efficiency/epic/collect/collect.py`](../../../src/hscaffold/module/rule/efficiency/epic/collect/collect.py) | Added | [1-117](../../../src/hscaffold/module/rule/efficiency/epic/collect/collect.py#L1) | +117 | −0 |
| [`src/hscaffold/module/rule/efficiency/epic/fact/__init__.py`](../../../src/hscaffold/module/rule/efficiency/epic/fact/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/efficiency/epic/fact/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/efficiency/epic/fact/fact.py`](../../../src/hscaffold/module/rule/efficiency/epic/fact/fact.py) | Added | [1-177](../../../src/hscaffold/module/rule/efficiency/epic/fact/fact.py#L1) | +177 | −0 |
| [`src/hscaffold/module/rule/efficiency/epic/writing/__init__.py`](../../../src/hscaffold/module/rule/efficiency/epic/writing/__init__.py) | Added | [1](../../../src/hscaffold/module/rule/efficiency/epic/writing/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/rule/efficiency/epic/writing/writing.py`](../../../src/hscaffold/module/rule/efficiency/epic/writing/writing.py) | Added | [1-162](../../../src/hscaffold/module/rule/efficiency/epic/writing/writing.py#L1) | +162 | −0 |
| [`src/hscaffold/module/rule/efficiency/exception/__init__.py`](../../../src/hscaffold/module/rule/efficiency/exception/__init__.py) | Modified | [5-7](../../../src/hscaffold/module/rule/efficiency/exception/__init__.py#L5), [17-19](../../../src/hscaffold/module/rule/efficiency/exception/__init__.py#L17) | +6 | −0 |
| [`src/hscaffold/module/rule/efficiency/exception/efficiency_errors.py`](../../../src/hscaffold/module/rule/efficiency/exception/efficiency_errors.py) | Modified | [12](../../../src/hscaffold/module/rule/efficiency/exception/efficiency_errors.py#L12), [31-60](../../../src/hscaffold/module/rule/efficiency/exception/efficiency_errors.py#L31) | +31 | −1 |
| [`src/hscaffold/module/rule/efficiency/writing/writing.py`](../../../src/hscaffold/module/rule/efficiency/writing/writing.py) | Modified | [153-187](../../../src/hscaffold/module/rule/efficiency/writing/writing.py#L153), [210](../../../src/hscaffold/module/rule/efficiency/writing/writing.py#L210), [removed after 110](../../../src/hscaffold/module/rule/efficiency/writing/writing.py#L110) | +36 | −36 |
| [`tests/model/module/rule/efficiency/epic/test_epic.py`](../../../tests/model/module/rule/efficiency/epic/test_epic.py) | Added | [1-139](../../../tests/model/module/rule/efficiency/epic/test_epic.py#L1) | +139 | −0 |
| [`tests/module/rule/efficiency/check/test_check.py`](../../../tests/module/rule/efficiency/check/test_check.py) | Modified | [5](../../../tests/module/rule/efficiency/check/test_check.py#L5), [8-9](../../../tests/module/rule/efficiency/check/test_check.py#L8), [150-195](../../../tests/module/rule/efficiency/check/test_check.py#L150) | +49 | −0 |
| [`tests/module/rule/efficiency/epic/check/helpers.py`](../../../tests/module/rule/efficiency/epic/check/helpers.py) | Added | [1-82](../../../tests/module/rule/efficiency/epic/check/helpers.py#L1) | +82 | −0 |
| [`tests/module/rule/efficiency/epic/check/test_check.py`](../../../tests/module/rule/efficiency/epic/check/test_check.py) | Added | [1-152](../../../tests/module/rule/efficiency/epic/check/test_check.py#L1) | +152 | −0 |
| [`tests/module/rule/efficiency/epic/collect/helpers.py`](../../../tests/module/rule/efficiency/epic/collect/helpers.py) | Added | [1-118](../../../tests/module/rule/efficiency/epic/collect/helpers.py#L1) | +118 | −0 |
| [`tests/module/rule/efficiency/epic/collect/test_collect.py`](../../../tests/module/rule/efficiency/epic/collect/test_collect.py) | Added | [1-140](../../../tests/module/rule/efficiency/epic/collect/test_collect.py#L1) | +140 | −0 |
| [`tests/module/rule/efficiency/epic/fact/helpers.py`](../../../tests/module/rule/efficiency/epic/fact/helpers.py) | Added | [1-47](../../../tests/module/rule/efficiency/epic/fact/helpers.py#L1) | +47 | −0 |
| [`tests/module/rule/efficiency/epic/fact/test_fact.py`](../../../tests/module/rule/efficiency/epic/fact/test_fact.py) | Added | [1-109](../../../tests/module/rule/efficiency/epic/fact/test_fact.py#L1) | +109 | −0 |
| [`tests/module/rule/efficiency/epic/writing/helpers.py`](../../../tests/module/rule/efficiency/epic/writing/helpers.py) | Added | [1-159](../../../tests/module/rule/efficiency/epic/writing/helpers.py#L1) | +159 | −0 |
| [`tests/module/rule/efficiency/epic/writing/test_writing.py`](../../../tests/module/rule/efficiency/epic/writing/test_writing.py) | Added | [1-161](../../../tests/module/rule/efficiency/epic/writing/test_writing.py#L1) | +161 | −0 |
| [`tests/module/rule/efficiency/exception/test_efficiency_errors.py`](../../../tests/module/rule/efficiency/exception/test_efficiency_errors.py) | Modified | [8](../../../tests/module/rule/efficiency/exception/test_efficiency_errors.py#L8), [11-13](../../../tests/module/rule/efficiency/exception/test_efficiency_errors.py#L11), [27-29](../../../tests/module/rule/efficiency/exception/test_efficiency_errors.py#L27), [57-63](../../../tests/module/rule/efficiency/exception/test_efficiency_errors.py#L57) | +14 | −0 |
| **31 files** | | | **+2127** | **−74** |
<!-- /changes -->

- [`src/hscaffold/model/module/rule/efficiency/epic/epic.py`](../../../src/hscaffold/model/module/rule/efficiency/epic/epic.py), lines [`20-117`](../../../src/hscaffold/model/module/rule/efficiency/epic/epic.py#L20-L117): the new `EpicFacts` model, frozen, with kebab-case keys. Its exceptions are in [`src/hscaffold/model/module/rule/efficiency/epic/exception/epic_facts_exceptions.py:6-23`](../../../src/hscaffold/model/module/rule/efficiency/epic/exception/epic_facts_exceptions.py#L6-L23), re-exported by [`src/hscaffold/model/module/rule/efficiency/epic/exception/__init__.py`](../../../src/hscaffold/model/module/rule/efficiency/epic/exception/__init__.py).
- [`src/hscaffold/module/rule/efficiency/epic/fact/fact.py`](../../../src/hscaffold/module/rule/efficiency/epic/fact/fact.py), lines [`20-177`](../../../src/hscaffold/module/rule/efficiency/epic/fact/fact.py#L20-L177): `EpicFactsReader`, a subclass of `PhaseFactsReader`.
- [`src/hscaffold/module/rule/efficiency/epic/check/check.py`](../../../src/hscaffold/module/rule/efficiency/epic/check/check.py), lines [`21-140`](../../../src/hscaffold/module/rule/efficiency/epic/check/check.py#L21-L140): `EpicReportCheck`, the lever patterns and the follow-up of the previous epic.
- [`src/hscaffold/module/rule/efficiency/epic/writing/writing.py`](../../../src/hscaffold/module/rule/efficiency/epic/writing/writing.py), lines [`22-162`](../../../src/hscaffold/module/rule/efficiency/epic/writing/writing.py#L22-L162): `EpicReportWriting`.
- [`src/hscaffold/module/rule/efficiency/epic/collect/collect.py`](../../../src/hscaffold/module/rule/efficiency/epic/collect/collect.py), lines [`18-117`](../../../src/hscaffold/module/rule/efficiency/epic/collect/collect.py#L18-L117): `EpicEfficiencyCollection`.
- [`src/hscaffold/module/rule/efficiency/check/check.py`](../../../src/hscaffold/module/rule/efficiency/check/check.py): epic lever IDs are stripped before figures are read ([`55`](../../../src/hscaffold/module/rule/efficiency/check/check.py#L55)), and the check is split into `ticket_figures` and `report_findings` ([`293-385`](../../../src/hscaffold/module/rule/efficiency/check/check.py#L293-L385)) so that the epic check can reuse it.
- [`src/hscaffold/module/rule/efficiency/writing/writing.py`](../../../src/hscaffold/module/rule/efficiency/writing/writing.py): `_analyst` became the public `analyse` ([`153-186`](../../../src/hscaffold/module/rule/efficiency/writing/writing.py#L153-L186)).
- [`src/hscaffold/module/rule/efficiency/collect/collect.py`](../../../src/hscaffold/module/rule/efficiency/collect/collect.py): `_ticket_line` became the public `ticket_line` ([`83`](../../../src/hscaffold/module/rule/efficiency/collect/collect.py#L83)).
- [`src/hscaffold/module/rule/efficiency/exception/efficiency_errors.py`](../../../src/hscaffold/module/rule/efficiency/exception/efficiency_errors.py): three epic errors ([`31-58`](../../../src/hscaffold/module/rule/efficiency/exception/efficiency_errors.py#L31-L58)), re-exported by [`src/hscaffold/module/rule/efficiency/exception/__init__.py`](../../../src/hscaffold/module/rule/efficiency/exception/__init__.py).
- The package files of the new folders, [`src/hscaffold/model/module/rule/efficiency/epic/__init__.py`](../../../src/hscaffold/model/module/rule/efficiency/epic/__init__.py), [`src/hscaffold/module/rule/efficiency/epic/__init__.py`](../../../src/hscaffold/module/rule/efficiency/epic/__init__.py), [`src/hscaffold/module/rule/efficiency/epic/check/__init__.py`](../../../src/hscaffold/module/rule/efficiency/epic/check/__init__.py), [`src/hscaffold/module/rule/efficiency/epic/collect/__init__.py`](../../../src/hscaffold/module/rule/efficiency/epic/collect/__init__.py), [`src/hscaffold/module/rule/efficiency/epic/fact/__init__.py`](../../../src/hscaffold/module/rule/efficiency/epic/fact/__init__.py) and [`src/hscaffold/module/rule/efficiency/epic/writing/__init__.py`](../../../src/hscaffold/module/rule/efficiency/epic/writing/__init__.py).
- [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md) ([`698-731`](../../../src/hscaffold/module/rule/README.md#L698-L731)) and [`src/hscaffold/model/module/rule/README.md`](../../../src/hscaffold/model/module/rule/README.md) ([`543-544`](../../../src/hscaffold/model/module/rule/README.md#L543-L544)): the epic report and its model are documented.
- Tests: the model in [`tests/model/module/rule/efficiency/epic/test_epic.py`](../../../tests/model/module/rule/efficiency/epic/test_epic.py).
- Tests of the epic flows: [`tests/module/rule/efficiency/epic/fact/test_fact.py`](../../../tests/module/rule/efficiency/epic/fact/test_fact.py) with [`tests/module/rule/efficiency/epic/fact/helpers.py`](../../../tests/module/rule/efficiency/epic/fact/helpers.py), [`tests/module/rule/efficiency/epic/check/test_check.py`](../../../tests/module/rule/efficiency/epic/check/test_check.py) with [`tests/module/rule/efficiency/epic/check/helpers.py`](../../../tests/module/rule/efficiency/epic/check/helpers.py), [`tests/module/rule/efficiency/epic/writing/test_writing.py`](../../../tests/module/rule/efficiency/epic/writing/test_writing.py) with [`tests/module/rule/efficiency/epic/writing/helpers.py`](../../../tests/module/rule/efficiency/epic/writing/helpers.py), and [`tests/module/rule/efficiency/epic/collect/test_collect.py`](../../../tests/module/rule/efficiency/epic/collect/test_collect.py) with [`tests/module/rule/efficiency/epic/collect/helpers.py`](../../../tests/module/rule/efficiency/epic/collect/helpers.py).
- Existing tests that only gained cases: [`tests/module/rule/efficiency/check/test_check.py`](../../../tests/module/rule/efficiency/check/test_check.py) and [`tests/module/rule/efficiency/exception/test_efficiency_errors.py`](../../../tests/module/rule/efficiency/exception/test_efficiency_errors.py).

## 🧪 How to test it

```bash
uv run pytest tests/module/rule/efficiency tests/model/module/rule/efficiency -n 2
uv run pytest tests/convention -n 2
```

The first command runs the tests of the phase and epic reports and of their models. The second checks the rules of the repository on the new files.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 31087 passed, 58 skipped.
- [mypy](tests-evidences/mypy.txt): no issues in 4711 source files.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): 29 files already formatted.
- [Merged onto develop](tests-evidences/onto-develop.txt): the code checks ran on the ticket's changes merged onto `origin/develop` at 51a1a8350b4d.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.
- [Ticket references](tests-evidences/ticket-refs.txt) and [plan view](tests-evidences/plan-view.txt): nothing to report.
- [Review findings](tests-evidences/review-findings.json): the findings recorded by the review.

## 🧐 Assumptions accepted

- K01: `epic=None` raises `SEEpicFactsInvalidEpic`, as `PhaseFacts` does for `phase`: it matches the model rules (a required field has no default).
- K01: the frozen-model and exception-hierarchy tests are copied from [`tests/model/module/rule/efficiency/phase/test_phase.py`](../../../tests/model/module/rule/efficiency/phase/test_phase.py).
- K02: the `__all__` test is derived from `EXIT_CODES` (nine errors). The coupling is stated in the decision.
- K03: determinism is compared with `model_dump_json(by_alias=True)`, as the keys are kebab-case (D38).
- K03: an epic is attached to a ticket row through the epic table of the same phase page, as `Roadmap` reads rows.
- K04: `EpicFacts` is built from kebab-case keys with `model_validate`.
- K04: the previous-report fixture holds only a Levers table, as only lever rows are read from it.
- K04/K06: `EpicFactsReader.previous` is sync and `read_epic` async, and stand-ins declare them in that order (async-after-sync).
- K04/K06: the epic samples reuse the phase sample's tickets and figures.
- K05: the AC 8 test adds epic lever IDs to a valid phase report and expects no findings, which matches UC-F7-10 AC 4 (the phase report may cite epic reports).
- K05: the `STRIPPED` order is pinned through the `.pattern` strings.
- K06: `EpicFactsReader(root)` with a stubbed `previous='E3.1'`, reports written with `EfficiencyReportFile.write`.
- K06: the `AgentKind` `EFFICIENCY_ANALYST` is not asserted directly. `analyse` is the phase flow's unchanged code, which builds the request with that kind.
- K06: `analyse` is public so that the epic flow and a recording subclass can call it, with no behaviour change.
- K07: roadmap epic rows use the 6-cell format with `N: T1.01 to T1.02`, as K03 pins.
- K07: AC 7 is shown with `a_row` in S02 and `READY` with no reasons. The test could be stronger (see follow-ups).
- K07: the stand-in writing skips `super().__init__`, which is accepted for a test double.
- K07: the done set comes from a real Git repository (`a_done`), following the no-mocks rule.
- K08: the model test was already present and passes unchanged.
- K09/K13: failures owned by other tasks while they ran are accepted, as the full suite now passes (31087 passed, [pytest](tests-evidences/pytest.txt)).
- K10: the phase reader guarantees `P<n>`, so `phase[1:]` equals the former conditional. `PhaseFactsReader.phase` refuses anything else.
- K11: an epic with no ticket row is not listed by `epic_ids()`, which matches UC-F7-10 alternative flow 3.
- K12: [`src/hscaffold/module/rule/efficiency/epic/check/__init__.py`](../../../src/hscaffold/module/rule/efficiency/epic/check/__init__.py) holds only the future import, like its siblings.
- K13: `phase_before` takes the number between `E` and the dot, as the ID format is `E<phase>.<n>`.
- K15: the "never holds a ticket of its own" wording is accepted as documentation, with a wording follow-up because the code does not enforce it.
- K15: the epic report is named `EFFICIENCY-E<n>.<m>.md` through the same writer, the Proposed path of UC-F7-10.
- K15: the phase report's unchanged status is taken from the brief. The phase check and prompt are unchanged for a report without `LV-E` IDs.
- K15: the `EpicFacts` row is placed after `EnforcerPattern` in the model README's exception table (alphabetical).
- [TICKET.md](TICKET.md): the Proposed command names, path and lever IDs of UC-F7-10 are followed, as the most conservative option (TKT-8).

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/rule/efficiency/epic/check/check.py:70-87`](../../../src/hscaffold/module/rule/efficiency/epic/check/check.py#L70-L87) and [`tests/module/rule/efficiency/epic/check/test_check.py`](../../../tests/module/rule/efficiency/epic/check/test_check.py) | `lever_ids(previous)` takes every table row of the previous report whose first cell is any epic lever ID, in any section. If the previous report has a follow-up table citing its own previous epic's levers (`LV-E3.1-xx` inside the Rework section of E3.2), E3.3 is asked to follow those up as well, and this can keep going down the epics. Take only the rows of the Levers section, and only IDs whose scope is the previous epic. Add a test with a previous report that cites an older epic's lever in a table row. |
| [`src/hscaffold/module/rule/efficiency/check/check.py:50-58`](../../../src/hscaffold/module/rule/efficiency/check/check.py#L50-L58) and [`tests/module/rule/efficiency/epic/check/test_check.py`](../../../tests/module/rule/efficiency/epic/check/test_check.py) | The hyphenated-ID pattern strips only `EFFICIENCY-E3` from a plain-prose `EFFICIENCY-E3.1.md` (for example a Sources line naming the previous epic's report). That leaves `.1`, so `FIGURE` reads the figure `1` and reports it as unknown when no fact is 1. Phase report names (`EFFICIENCY-P2.md`) are not affected. Strip the epic report file name, or `E<n>.<m>` after a hyphen, before the hyphenated-ID pattern, and pin it in a test. |
| [`tests/module/rule/efficiency/epic/collect/test_collect.py:131`](../../../tests/module/rule/efficiency/epic/collect/test_collect.py#L131) | `test_a_done_epic_whose_report_is_missing_holds_no_later_ticket` judges the start rule on a repository that has no epic in its roadmap. It shows that the start rule ignores efficiency files in general, not that a done epic without its report holds nothing. Build the roadmap with a done epic (all its tickets merged), leave out its report, and assert `READY` with no reasons. |
| [`tests/module/rule/efficiency/epic/writing/test_writing.py`](../../../tests/module/rule/efficiency/epic/writing/test_writing.py) and [`tests/module/rule/efficiency/epic/writing/helpers.py`](../../../tests/module/rule/efficiency/epic/writing/helpers.py) | AC 2 is proven with a stand-in `EpicFactsReader` that returns fixed facts. Add one test that runs a real `EpicFactsReader` over a roadmap with progress timings and a real done repository, then `EpicReportWriting` with the stand-in analyst, and asserts that the report is written and that `EpicReportCheck.check` passes on it. |
| [`src/hscaffold/module/rule/README.md:142-145`](../../../src/hscaffold/module/rule/README.md#L142-L145) | The new "How it works" bullet says the facts of an epic are "read from the roadmap rows of its tickets, as counts and identifiers". They are also read from each ticket's progress file and the done check. The same bullet says "an epic report never holds a ticket of its own", which no code enforces. Say where the facts come from, and drop the sentence or make clear it is a convention of the report. |
| [`src/hscaffold/module/rule/efficiency/report/report.py:15-32`](../../../src/hscaffold/module/rule/efficiency/report/report.py#L15-L32) | `EfficiencyReportFile` and its methods still describe "the report of a phase" and `FILE_NAME` uses `{phase}`, but they now also write epic reports. Change the docstrings to say a phase or an epic. |
| [`src/hscaffold/model/module/rule/efficiency/epic/epic.py`](../../../src/hscaffold/model/module/rule/efficiency/epic/epic.py), [`src/hscaffold/model/module/rule/efficiency/phase/phase.py`](../../../src/hscaffold/model/module/rule/efficiency/phase/phase.py), [`src/hscaffold/module/rule/efficiency/epic/writing/writing.py`](../../../src/hscaffold/module/rule/efficiency/epic/writing/writing.py) and [`src/hscaffold/module/rule/efficiency/writing/writing.py`](../../../src/hscaffold/module/rule/efficiency/writing/writing.py) | `EpicFacts` repeats the validators of `PhaseFacts` (tickets, duplicate ticket, host-available), and `EpicReportWriting.write` repeats the not-done guard, the printing of findings and the write of the phase flow. Consider a shared base for the facts of a scope and for the write, check and keep step. |
