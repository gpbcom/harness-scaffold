# 🎫 T3.32: Clarification questions in place of refusals

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A semantic check can raise a clarification question (E-F4-06) with options, a recommended one and an optional edit of one page line.
- In a terminal, `hscaffold spec check` lists the questions, asks them one at a time, shows the edit, asks for confirmation, writes it and records the answer. Without a terminal, each question prints as a warning with its options.
- `--format json` prints one object with `findings` and `questions`, and asks nothing.
- A question never changes the exit code and a project with no semantic check gets exactly today's output. No semantic check ships here: T3.33 to T3.36 bring them.

## 🏗️ How it works

1. **Option on the command:** `--format text|json` is typed as the enum, so Typer refuses other values with exit code 2, in [`src/hscaffold/command/spec/spec.py:145`](../../../src/hscaffold/command/spec/spec.py#L145).
2. **Check starts:** `SpecCheck.check` reads the tree and computes the structural findings and the exit code before any question, in [`src/hscaffold/module/spec/check/check.py:276`](../../../src/hscaffold/module/spec/check/check.py#L276).
3. **Semantic checks:** each subclasses `SemanticCheck` and returns findings from `questions()`, in [`src/hscaffold/module/spec/check/semantic/semantic.py:70`](../../../src/hscaffold/module/spec/check/semantic/semantic.py#L70).
4. **Raise:** `SpecClarification.raise_all` runs the checks (a crash gives a notice, not a failure), sorts the findings, numbers them `Q-001`..., adds the free-text option and drops those already closed in earlier records, in [`src/hscaffold/module/spec/clarification/clarification.py:357`](../../../src/hscaffold/module/spec/clarification/clarification.py#L357). The crash guard is in [`_gather`](../../../src/hscaffold/module/spec/clarification/clarification.py#L146).
5. **Models:** finding, option, edit and question validate their fields in [`finding.py:24`](../../../src/hscaffold/model/module/spec/clarification/finding/finding.py#L24), [`option.py:20`](../../../src/hscaffold/model/module/spec/clarification/option/option.py#L20), [`edit.py:20`](../../../src/hscaffold/model/module/spec/clarification/edit/edit.py#L20) and [`question.py:25`](../../../src/hscaffold/model/module/spec/clarification/question/question.py#L25). A question's identity is its [`key`](../../../src/hscaffold/model/module/spec/clarification/question/question.py#L251).
6. **Report or JSON:** in text, `check` prints the structural report, then `settle`; in JSON it calls `write_json`, in [`check.py:259`](../../../src/hscaffold/module/spec/check/check.py#L259).
7. **Settle:** [`settle`](../../../src/hscaffold/module/spec/clarification/clarification.py#L399) prints the list ([`report.py:102`](../../../src/hscaffold/module/spec/clarification/report/report.py#L102)); with a terminal ([`can_ask`](../../../src/hscaffold/module/spec/clarification/clarification.py#L343)) it asks each question ([`_ask`](../../../src/hscaffold/module/spec/clarification/clarification.py#L282), [`_free`](../../../src/hscaffold/module/spec/clarification/clarification.py#L257), [`_confirm`](../../../src/hscaffold/module/spec/clarification/clarification.py#L222)); otherwise it prints warnings ([`report.py:162`](../../../src/hscaffold/module/spec/clarification/report/report.py#L162)).
8. **Apply the edit:** [`SpecPageEdit.apply`](../../../src/hscaffold/module/spec/clarification/edit/edit.py#L89) resolves the path inside the folder, checks the line still holds what was shown and writes the page, or refuses and leaves it untouched.
9. **Record:** [`ClarificationRecord.write`](../../../src/hscaffold/module/spec/clarification/record/record.py#L117) writes `.hscaffold/clarifications/<run>.json` and [`closed`](../../../src/hscaffold/module/spec/clarification/record/record.py#L93) reads the earlier ones, skipping unusable files.
10. **Summary:** [`write_summary`](../../../src/hscaffold/module/spec/clarification/report/report.py#L208) counts applied, closed and skipped questions. `check` returns the code of step 2.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +263610 | −256175 |
| [`src/hscaffold/command/.graphify/graph.svg`](../../../src/hscaffold/command/.graphify/graph.svg) | Modified | 🔄 generated | +5350 | −5287 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [441](../../../src/hscaffold/command/README.md#L441), [445-448](../../../src/hscaffold/command/README.md#L445), [450](../../../src/hscaffold/command/README.md#L450), [641](../../../src/hscaffold/command/README.md#L641), [697-709](../../../src/hscaffold/command/README.md#L697) | +20 | −7 |
| [`src/hscaffold/command/spec/spec.py`](../../../src/hscaffold/command/spec/spec.py) | Modified | [14](../../../src/hscaffold/command/spec/spec.py#L14), [30](../../../src/hscaffold/command/spec/spec.py#L30), [46](../../../src/hscaffold/command/spec/spec.py#L46), [149-151](../../../src/hscaffold/command/spec/spec.py#L149), [158](../../../src/hscaffold/command/spec/spec.py#L158), [161-167](../../../src/hscaffold/command/spec/spec.py#L161), [171](../../../src/hscaffold/command/spec/spec.py#L171), [173-174](../../../src/hscaffold/command/spec/spec.py#L173) | +17 | −5 |
| [`src/hscaffold/model/.graphify/graph.svg`](../../../src/hscaffold/model/.graphify/graph.svg) | Modified | 🔄 generated | +117510 | −113423 |
| [`src/hscaffold/model/module/spec/.graphify/graph.svg`](../../../src/hscaffold/model/module/spec/.graphify/graph.svg) | Modified | 🔄 generated | +10257 | −6165 |
| [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md) | Modified | [23-26](../../../src/hscaffold/model/module/spec/README.md#L23), [52](../../../src/hscaffold/model/module/spec/README.md#L52), [59-61](../../../src/hscaffold/model/module/spec/README.md#L59), [79-80](../../../src/hscaffold/model/module/spec/README.md#L79), [121-127](../../../src/hscaffold/model/module/spec/README.md#L121), [231-265](../../../src/hscaffold/model/module/spec/README.md#L231), [324-343](../../../src/hscaffold/model/module/spec/README.md#L324), [367-370](../../../src/hscaffold/model/module/spec/README.md#L367), [455-458](../../../src/hscaffold/model/module/spec/README.md#L455), [471](../../../src/hscaffold/model/module/spec/README.md#L471), [476-494](../../../src/hscaffold/model/module/spec/README.md#L476), [557](../../../src/hscaffold/model/module/spec/README.md#L557) | +101 | −7 |
| [`src/hscaffold/model/module/spec/check/enums.py`](../../../src/hscaffold/model/module/spec/check/enums.py) | Modified | [24-36](../../../src/hscaffold/model/module/spec/check/enums.py#L24) | +13 | −0 |
| [`src/hscaffold/model/module/spec/clarification/__init__.py`](../../../src/hscaffold/model/module/spec/clarification/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/clarification/edit/__init__.py`](../../../src/hscaffold/model/module/spec/clarification/edit/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/clarification/edit/edit.py`](../../../src/hscaffold/model/module/spec/clarification/edit/edit.py) | Added | [1-152](../../../src/hscaffold/model/module/spec/clarification/edit/edit.py#L1) | +152 | −0 |
| [`src/hscaffold/model/module/spec/clarification/edit/exception/__init__.py`](../../../src/hscaffold/model/module/spec/clarification/edit/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/spec/clarification/edit/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/spec/clarification/edit/exception/clarification_edit_exceptions.py`](../../../src/hscaffold/model/module/spec/clarification/edit/exception/clarification_edit_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/spec/clarification/edit/exception/clarification_edit_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/spec/clarification/enums.py`](../../../src/hscaffold/model/module/spec/clarification/enums.py) | Added | [1-51](../../../src/hscaffold/model/module/spec/clarification/enums.py#L1) | +51 | −0 |
| [`src/hscaffold/model/module/spec/clarification/finding/__init__.py`](../../../src/hscaffold/model/module/spec/clarification/finding/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/clarification/finding/exception/__init__.py`](../../../src/hscaffold/model/module/spec/clarification/finding/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/module/spec/clarification/finding/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/spec/clarification/finding/exception/clarification_finding_exceptions.py`](../../../src/hscaffold/model/module/spec/clarification/finding/exception/clarification_finding_exceptions.py) | Added | [1-31](../../../src/hscaffold/model/module/spec/clarification/finding/exception/clarification_finding_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/spec/clarification/finding/finding.py`](../../../src/hscaffold/model/module/spec/clarification/finding/finding.py) | Added | [1-208](../../../src/hscaffold/model/module/spec/clarification/finding/finding.py#L1) | +208 | −0 |
| [`src/hscaffold/model/module/spec/clarification/option/__init__.py`](../../../src/hscaffold/model/module/spec/clarification/option/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/clarification/option/exception/__init__.py`](../../../src/hscaffold/model/module/spec/clarification/option/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/spec/clarification/option/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/spec/clarification/option/exception/clarification_option_exceptions.py`](../../../src/hscaffold/model/module/spec/clarification/option/exception/clarification_option_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/spec/clarification/option/exception/clarification_option_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/spec/clarification/option/option.py`](../../../src/hscaffold/model/module/spec/clarification/option/option.py) | Added | [1-141](../../../src/hscaffold/model/module/spec/clarification/option/option.py#L1) | +141 | −0 |
| [`src/hscaffold/model/module/spec/clarification/question/__init__.py`](../../../src/hscaffold/model/module/spec/clarification/question/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/clarification/question/exception/__init__.py`](../../../src/hscaffold/model/module/spec/clarification/question/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/model/module/spec/clarification/question/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/spec/clarification/question/exception/clarification_question_exceptions.py`](../../../src/hscaffold/model/module/spec/clarification/question/exception/clarification_question_exceptions.py) | Added | [1-35](../../../src/hscaffold/model/module/spec/clarification/question/exception/clarification_question_exceptions.py#L1) | +35 | −0 |
| [`src/hscaffold/model/module/spec/clarification/question/question.py`](../../../src/hscaffold/model/module/spec/clarification/question/question.py) | Added | [1-286](../../../src/hscaffold/model/module/spec/clarification/question/question.py#L1) | +286 | −0 |
| [`src/hscaffold/module/.graphify/graph.svg`](../../../src/hscaffold/module/.graphify/graph.svg) | Modified | 🔄 generated | +71415 | −67861 |
| [`src/hscaffold/module/spec/.graphify/graph.svg`](../../../src/hscaffold/module/spec/.graphify/graph.svg) | Modified | 🔄 generated | +16253 | −12641 |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Modified | [22-25](../../../src/hscaffold/module/spec/README.md#L22), [47](../../../src/hscaffold/module/spec/README.md#L47), [76-77](../../../src/hscaffold/module/spec/README.md#L76), [118-119](../../../src/hscaffold/module/spec/README.md#L118), [121-124](../../../src/hscaffold/module/spec/README.md#L121), [313-314](../../../src/hscaffold/module/spec/README.md#L313), [362-445](../../../src/hscaffold/module/spec/README.md#L362), [459-467](../../../src/hscaffold/module/spec/README.md#L459), [521-527](../../../src/hscaffold/module/spec/README.md#L521), [627](../../../src/hscaffold/module/spec/README.md#L627), [643-645](../../../src/hscaffold/module/spec/README.md#L643), [656-670](../../../src/hscaffold/module/spec/README.md#L656), [755-757](../../../src/hscaffold/module/spec/README.md#L755), [791-794](../../../src/hscaffold/module/spec/README.md#L791), [809-814](../../../src/hscaffold/module/spec/README.md#L809) | +147 | −13 |
| [`src/hscaffold/module/spec/check/check.py`](../../../src/hscaffold/module/spec/check/check.py) | Modified | [4](../../../src/hscaffold/module/spec/check/check.py#L4), [16](../../../src/hscaffold/module/spec/check/check.py#L16), [18-19](../../../src/hscaffold/module/spec/check/check.py#L18), [25](../../../src/hscaffold/module/spec/check/check.py#L25), [41-42](../../../src/hscaffold/module/spec/check/check.py#L41), [46](../../../src/hscaffold/module/spec/check/check.py#L46), [48-49](../../../src/hscaffold/module/spec/check/check.py#L48), [69-70](../../../src/hscaffold/module/spec/check/check.py#L69), [79-80](../../../src/hscaffold/module/spec/check/check.py#L79), [84-85](../../../src/hscaffold/module/spec/check/check.py#L84), [183](../../../src/hscaffold/module/spec/check/check.py#L183), [204](../../../src/hscaffold/module/spec/check/check.py#L204), [259-275](../../../src/hscaffold/module/spec/check/check.py#L259), [277](../../../src/hscaffold/module/spec/check/check.py#L277), [280](../../../src/hscaffold/module/spec/check/check.py#L280), [288-290](../../../src/hscaffold/module/spec/check/check.py#L288), [295-304](../../../src/hscaffold/module/spec/check/check.py#L295), [306](../../../src/hscaffold/module/spec/check/check.py#L306) | +51 | −10 |
| [`src/hscaffold/module/spec/check/semantic/__init__.py`](../../../src/hscaffold/module/spec/check/semantic/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/check/semantic/semantic.py`](../../../src/hscaffold/module/spec/check/semantic/semantic.py) | Added | [1-79](../../../src/hscaffold/module/spec/check/semantic/semantic.py#L1) | +79 | −0 |
| [`src/hscaffold/module/spec/clarification/__init__.py`](../../../src/hscaffold/module/spec/clarification/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/clarification/clarification.py`](../../../src/hscaffold/module/spec/clarification/clarification.py) | Added | [1-427](../../../src/hscaffold/module/spec/clarification/clarification.py#L1) | +427 | −0 |
| [`src/hscaffold/module/spec/clarification/edit/__init__.py`](../../../src/hscaffold/module/spec/clarification/edit/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/clarification/edit/edit.py`](../../../src/hscaffold/module/spec/clarification/edit/edit.py) | Added | [1-125](../../../src/hscaffold/module/spec/clarification/edit/edit.py#L1) | +125 | −0 |
| [`src/hscaffold/module/spec/clarification/exception/__init__.py`](../../../src/hscaffold/module/spec/clarification/exception/__init__.py) | Added | [1-11](../../../src/hscaffold/module/spec/clarification/exception/__init__.py#L1) | +11 | −0 |
| [`src/hscaffold/module/spec/clarification/exception/clarification_errors.py`](../../../src/hscaffold/module/spec/clarification/exception/clarification_errors.py) | Added | [1-28](../../../src/hscaffold/module/spec/clarification/exception/clarification_errors.py#L1) | +28 | −0 |
| [`src/hscaffold/module/spec/clarification/record/__init__.py`](../../../src/hscaffold/module/spec/clarification/record/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/clarification/record/record.py`](../../../src/hscaffold/module/spec/clarification/record/record.py) | Added | [1-132](../../../src/hscaffold/module/spec/clarification/record/record.py#L1) | +132 | −0 |
| [`src/hscaffold/module/spec/clarification/report/__init__.py`](../../../src/hscaffold/module/spec/clarification/report/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/clarification/report/report.py`](../../../src/hscaffold/module/spec/clarification/report/report.py) | Added | [1-226](../../../src/hscaffold/module/spec/clarification/report/report.py#L1) | +226 | −0 |
| [`tests/command/spec/check/test_format.py`](../../../tests/command/spec/check/test_format.py) | Added | [1-146](../../../tests/command/spec/check/test_format.py#L1) | +146 | −0 |
| [`tests/model/module/spec/check/test_enums.py`](../../../tests/model/module/spec/check/test_enums.py) | Modified | [7](../../../tests/model/module/spec/check/test_enums.py#L7), [36-48](../../../tests/model/module/spec/check/test_enums.py#L36) | +14 | −1 |
| [`tests/model/module/spec/clarification/edit/test_edit.py`](../../../tests/model/module/spec/clarification/edit/test_edit.py) | Added | [1-141](../../../tests/model/module/spec/clarification/edit/test_edit.py#L1) | +141 | −0 |
| [`tests/model/module/spec/clarification/finding/test_finding.py`](../../../tests/model/module/spec/clarification/finding/test_finding.py) | Added | [1-191](../../../tests/model/module/spec/clarification/finding/test_finding.py#L1) | +191 | −0 |
| [`tests/model/module/spec/clarification/option/test_option.py`](../../../tests/model/module/spec/clarification/option/test_option.py) | Added | [1-129](../../../tests/model/module/spec/clarification/option/test_option.py#L1) | +129 | −0 |
| [`tests/model/module/spec/clarification/question/test_question.py`](../../../tests/model/module/spec/clarification/question/test_question.py) | Added | [1-275](../../../tests/model/module/spec/clarification/question/test_question.py#L1) | +275 | −0 |
| [`tests/model/module/spec/clarification/test_enums.py`](../../../tests/model/module/spec/clarification/test_enums.py) | Added | [1-41](../../../tests/model/module/spec/clarification/test_enums.py#L1) | +41 | −0 |
| [`tests/module/spec/check/semantic/stand_in_check.py`](../../../tests/module/spec/check/semantic/stand_in_check.py) | Added | [1-49](../../../tests/module/spec/check/semantic/stand_in_check.py#L1) | +49 | −0 |
| [`tests/module/spec/check/semantic/test_format.py`](../../../tests/module/spec/check/semantic/test_format.py) | Added | [1-148](../../../tests/module/spec/check/semantic/test_format.py#L1) | +148 | −0 |
| [`tests/module/spec/check/semantic/test_question.py`](../../../tests/module/spec/check/semantic/test_question.py) | Added | [1-140](../../../tests/module/spec/check/semantic/test_question.py#L1) | +140 | −0 |
| [`tests/module/spec/check/semantic/test_semantic.py`](../../../tests/module/spec/check/semantic/test_semantic.py) | Added | [1-63](../../../tests/module/spec/check/semantic/test_semantic.py#L1) | +63 | −0 |
| [`tests/module/spec/clarification/clarification/helpers.py`](../../../tests/module/spec/clarification/clarification/helpers.py) | Added | [1-259](../../../tests/module/spec/clarification/clarification/helpers.py#L1) | +259 | −0 |
| [`tests/module/spec/clarification/clarification/stand_in_check.py`](../../../tests/module/spec/clarification/clarification/stand_in_check.py) | Added | [1-52](../../../tests/module/spec/clarification/clarification/stand_in_check.py#L1) | +52 | −0 |
| [`tests/module/spec/clarification/clarification/test_apply.py`](../../../tests/module/spec/clarification/clarification/test_apply.py) | Added | [1-156](../../../tests/module/spec/clarification/clarification/test_apply.py#L1) | +156 | −0 |
| [`tests/module/spec/clarification/clarification/test_ask.py`](../../../tests/module/spec/clarification/clarification/test_ask.py) | Added | [1-146](../../../tests/module/spec/clarification/clarification/test_ask.py#L1) | +146 | −0 |
| [`tests/module/spec/clarification/clarification/test_raise.py`](../../../tests/module/spec/clarification/clarification/test_raise.py) | Added | [1-191](../../../tests/module/spec/clarification/clarification/test_raise.py#L1) | +191 | −0 |
| [`tests/module/spec/clarification/edit/test_edit.py`](../../../tests/module/spec/clarification/edit/test_edit.py) | Added | [1-162](../../../tests/module/spec/clarification/edit/test_edit.py#L1) | +162 | −0 |
| [`tests/module/spec/clarification/exception/test_clarification_errors.py`](../../../tests/module/spec/clarification/exception/test_clarification_errors.py) | Added | [1-35](../../../tests/module/spec/clarification/exception/test_clarification_errors.py#L1) | +35 | −0 |
| [`tests/module/spec/clarification/record/test_record.py`](../../../tests/module/spec/clarification/record/test_record.py) | Added | [1-158](../../../tests/module/spec/clarification/record/test_record.py#L1) | +158 | −0 |
| [`tests/module/spec/clarification/report/test_report.py`](../../../tests/module/spec/clarification/report/test_report.py) | Added | [1-272](../../../tests/module/spec/clarification/report/test_report.py#L1) | +272 | −0 |
| **62 files** | | | **+489580** | **−461595** |
<!-- /changes -->

- [`src/hscaffold/model/module/spec/clarification/`](../../../src/hscaffold/model/module/spec/clarification/enums.py): the four models, their exceptions and enums.
- [`src/hscaffold/module/spec/clarification/`](../../../src/hscaffold/module/spec/clarification/clarification.py): the flow (`clarification.py`), the page edit, the record, the report and their errors.
- [`src/hscaffold/module/spec/check/semantic/semantic.py`](../../../src/hscaffold/module/spec/check/semantic/semantic.py): the base class of the semantic checks.
- [`src/hscaffold/module/spec/check/check.py`](../../../src/hscaffold/module/spec/check/check.py), lines [`259-300`](../../../src/hscaffold/module/spec/check/check.py#L259-L300): the JSON output and the call to the flow.
- [`src/hscaffold/model/module/spec/check/enums.py`](../../../src/hscaffold/model/module/spec/check/enums.py): the report format enum.
- [`src/hscaffold/command/spec/spec.py`](../../../src/hscaffold/command/spec/spec.py), lines [`145-175`](../../../src/hscaffold/command/spec/spec.py#L145-L175): the `--format` option.
- READMEs of [`command`](../../../src/hscaffold/command/README.md), [`module/spec`](../../../src/hscaffold/module/spec/README.md) and [`model/module/spec`](../../../src/hscaffold/model/module/spec/README.md), with their graphs.
- `tests/`: one test file per new class, in [`tests/model/module/spec/clarification/`](../../../tests/model/module/spec/clarification/test_enums.py), [`tests/module/spec/clarification/`](../../../tests/module/spec/clarification/record/test_record.py), [`tests/module/spec/check/semantic/`](../../../tests/module/spec/check/semantic/test_semantic.py) and [`tests/command/spec/check/test_format.py`](../../../tests/command/spec/check/test_format.py).

## 🧪 How to test it

```bash
uv run pytest tests/model/module/spec tests/module/spec tests/command/spec -n 2
uv run pytest tests/convention -n 2
```

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): passed.
- [pytest](tests-evidences/pytest.txt): 19403 passed, 21 skipped.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): clean.
- [Onto develop](tests-evidences/onto-develop.txt), [structure](tests-evidences/structure-with-open-tickets.txt), [ticket refs](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt): pass.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/spec/check/check.py`](../../../src/hscaffold/module/spec/check/check.py), [`tests/module/spec/check/semantic/test_format.py`](../../../tests/module/spec/check/semantic/test_format.py) | Add a `notices` list to the JSON object, or record the gap as an open question, and test it in test_format.py. |
| [`src/hscaffold/model/module/spec/clarification/question/question.py`](../../../src/hscaffold/model/module/spec/clarification/question/question.py) | Record this as an assumption to confirm with the owner, or propose the wording to E-F4-06. |
| [`src/hscaffold/module/spec/clarification/clarification.py`](../../../src/hscaffold/module/spec/clarification/clarification.py) | Index the tree's documents by relative path once per flow. |
| [`tests/module/spec/check/semantic/stand_in_check.py`](../../../tests/module/spec/check/semantic/stand_in_check.py), [`tests/module/spec/clarification/clarification/stand_in_check.py`](../../../tests/module/spec/clarification/clarification/stand_in_check.py) | Keep one stand-in check and import it by its full path from the other folder. |
| [`src/hscaffold/model/module/spec/clarification/question/question.py`](../../../src/hscaffold/model/module/spec/clarification/question/question.py) | Note this in IMPLEMENTATION.md and in the model README as a known trade-off, or add the line to the key if the owner prefers it. |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Split the sentence at the semicolon into two sentences. |
| [`docs/tickets/T3.32/tests-evidences/verdict.json`](tests-evidences/verdict.json) | Run `python3 .claude/scripts/docs/readmes.py check` once more before the push and keep its empty output in tests-evidences/. |
