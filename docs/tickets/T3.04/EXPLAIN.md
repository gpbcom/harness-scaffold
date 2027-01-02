# 🎫 T3.04: Byte budget of what every session loads

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Counts the UTF-8 bytes of the files every session loads (the rule index and each project-scope tool's instruction and rule files), with CRLF counted as LF.
- Holds the total and the index against two limits kept in `harness.yaml` under `rules.budget`, with defaults of 48,500 and 12,000 bytes, and a `reason` that excuses a raised limit.
- `hscaffold rule check` prints the budget as the last part of its report and exits with code 1 when a limit is exceeded, a file is missing or unreadable, or a limit is raised without a reason.
- `hscaffold rule budget` prints that part alone.

## 🏗️ How it works

1. **Configuration:** `rules.budget` is read by `RuleBudgetConfig`, with the two limits, their defaults and the reason, in [`src/hscaffold/model/core/config/rule/budget/config.py:18`](../../../src/hscaffold/model/core/config/rule/budget/config.py#L18). It hangs off `RulesConfig` in [`src/hscaffold/model/core/config/rule/config.py:56`](../../../src/hscaffold/model/core/config/rule/config.py#L56).
2. **Which files count:** `RuleBudget.session_files` lists the rule index when it exists, then the files each project-scope adapter reports and its rule layout path, each once, in [`src/hscaffold/module/rule/budget/budget.py:161`](../../../src/hscaffold/module/rule/budget/budget.py#L161). Pages are never listed.
3. **Size of one file:** `size_bytes` reads the file through the text reader, which normalises CRLF and the byte order mark, and counts the UTF-8 bytes, in [`src/hscaffold/module/rule/budget/budget.py:188`](../../../src/hscaffold/module/rule/budget/budget.py#L188).
4. **Missing and unreadable files:** `_read_all` turns a missing file into `BUDGET_FILE_MISSING` and an unreadable one into `BUDGET_FILE_UNREADABLE`, with the reason, in [`src/hscaffold/module/rule/budget/budget.py:128`](../../../src/hscaffold/module/rule/budget/budget.py#L128). The finding kinds are in [`src/hscaffold/model/module/rule/enums.py:91-95`](../../../src/hscaffold/model/module/rule/enums.py#L91-L95).
5. **The measure:** `measure` builds a first `BudgetMeasure` to read its sums, adds the exceeded-index, exceeded-total and missing-reason findings, then builds the final one, in [`src/hscaffold/module/rule/budget/budget.py:204`](../../../src/hscaffold/module/rule/budget/budget.py#L204). The model holds the sums and verdicts in [`src/hscaffold/model/module/rule/budget/measure/measure.py:143-185`](../../../src/hscaffold/model/module/rule/budget/measure/measure.py#L143-L185) and the three largest files in [`measure.py:187`](../../../src/hscaffold/model/module/rule/budget/measure/measure.py#L187). Each file is a `BudgetFile` ([`file.py:13`](../../../src/hscaffold/model/module/rule/budget/file/file.py#L13)).
6. **Printing:** `show` prints the index and total against their limits (marking a default and a reason), one line per file finding, and the three largest files only when a limit is exceeded, in [`src/hscaffold/module/rule/budget/budget.py:241`](../../../src/hscaffold/module/rule/budget/budget.py#L241).
7. **In the rules check:** `check` measures the budget last and only without `--only`, storing it in the report with `model_copy`, in [`src/hscaffold/module/rule/check/check.py:480`](../../../src/hscaffold/module/rule/check/check.py#L480). `show` prints it before the last line ([`check.py:452-454`](../../../src/hscaffold/module/rule/check/check.py#L452-L454)), and `_failed_line` counts its findings ([`check.py:321`](../../../src/hscaffold/module/rule/check/check.py#L321)).
8. **The verdict:** `RuleReport.passed` also needs the budget to pass, in [`src/hscaffold/model/module/rule/report/report.py:279`](../../../src/hscaffold/model/module/rule/report/report.py#L279).
9. **The sub-command:** `rule budget` is registered at [`src/hscaffold/command/rule/rule.py:94`](../../../src/hscaffold/command/rule/rule.py#L94) and calls `RuleBudget.report` ([`rule.py:161`](../../../src/hscaffold/command/rule/rule.py#L161)), which prints and returns the exit code ([`budget.py:273`](../../../src/hscaffold/module/rule/budget/budget.py#L273)).

```mermaid
flowchart LR
    A[rule check / rule budget] --> B[session_files]
    B --> C[_read_all: size_bytes]
    C --> D[measure: limits and findings]
    D --> E[show]
    D --> F[RuleReport.passed]
    F --> G[exit code]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +217991 | −214557 |
| [`src/hscaffold/command/.graphify/graph.svg`](../../../src/hscaffold/command/.graphify/graph.svg) | Modified | 🔄 generated | +3985 | −3917 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [25-26](../../../src/hscaffold/command/README.md#L25), [78](../../../src/hscaffold/command/README.md#L78), [151](../../../src/hscaffold/command/README.md#L151), [155](../../../src/hscaffold/command/README.md#L155), [328](../../../src/hscaffold/command/README.md#L328), [338-344](../../../src/hscaffold/command/README.md#L338), [347-351](../../../src/hscaffold/command/README.md#L347), [356-357](../../../src/hscaffold/command/README.md#L356), [444](../../../src/hscaffold/command/README.md#L444), [460](../../../src/hscaffold/command/README.md#L460), [488](../../../src/hscaffold/command/README.md#L488), [518](../../../src/hscaffold/command/README.md#L518) | +24 | −11 |
| [`src/hscaffold/command/rule/rule.py`](../../../src/hscaffold/command/rule/rule.py) | Modified | [13](../../../src/hscaffold/command/rule/rule.py#L13), [27](../../../src/hscaffold/command/rule/rule.py#L27), [47-50](../../../src/hscaffold/command/rule/rule.py#L47), [85](../../../src/hscaffold/command/rule/rule.py#L85), [94](../../../src/hscaffold/command/rule/rule.py#L94), [160-169](../../../src/hscaffold/command/rule/rule.py#L160) | +18 | −2 |
| [`src/hscaffold/model/.graphify/graph.svg`](../../../src/hscaffold/model/.graphify/graph.svg) | Modified | 🔄 generated | +86944 | −84481 |
| [`src/hscaffold/model/core/config/.graphify/graph.svg`](../../../src/hscaffold/model/core/config/.graphify/graph.svg) | Modified | 🔄 generated | +5144 | −4297 |
| [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) | Modified | [22-23](../../../src/hscaffold/model/core/config/README.md#L22), [57](../../../src/hscaffold/model/core/config/README.md#L57), [108-113](../../../src/hscaffold/model/core/config/README.md#L108), [162-164](../../../src/hscaffold/model/core/config/README.md#L162), [220-224](../../../src/hscaffold/model/core/config/README.md#L220), [243-244](../../../src/hscaffold/model/core/config/README.md#L243), [285-291](../../../src/hscaffold/model/core/config/README.md#L285), [353-356](../../../src/hscaffold/model/core/config/README.md#L353), [412-414](../../../src/hscaffold/model/core/config/README.md#L412) | +33 | −2 |
| [`src/hscaffold/model/core/config/rule/budget/__init__.py`](../../../src/hscaffold/model/core/config/rule/budget/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/core/config/rule/budget/config.py`](../../../src/hscaffold/model/core/config/rule/budget/config.py) | Added | [1-148](../../../src/hscaffold/model/core/config/rule/budget/config.py#L1) | +148 | −0 |
| [`src/hscaffold/model/core/config/rule/budget/exception/__init__.py`](../../../src/hscaffold/model/core/config/rule/budget/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/core/config/rule/budget/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/core/config/rule/budget/exception/rule_budget_config_exceptions.py`](../../../src/hscaffold/model/core/config/rule/budget/exception/rule_budget_config_exceptions.py) | Added | [1-20](../../../src/hscaffold/model/core/config/rule/budget/exception/rule_budget_config_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/model/core/config/rule/config.py`](../../../src/hscaffold/model/core/config/rule/config.py) | Modified | [12](../../../src/hscaffold/model/core/config/rule/config.py#L12), [14](../../../src/hscaffold/model/core/config/rule/config.py#L14), [41](../../../src/hscaffold/model/core/config/rule/config.py#L41), [56](../../../src/hscaffold/model/core/config/rule/config.py#L56), [193-214](../../../src/hscaffold/model/core/config/rule/config.py#L193) | +26 | −0 |
| [`src/hscaffold/model/core/config/rule/exception/__init__.py`](../../../src/hscaffold/model/core/config/rule/exception/__init__.py) | Modified | [5](../../../src/hscaffold/model/core/config/rule/exception/__init__.py#L5), [16](../../../src/hscaffold/model/core/config/rule/exception/__init__.py#L16) | +2 | −0 |
| [`src/hscaffold/model/core/config/rule/exception/rules_config_exceptions.py`](../../../src/hscaffold/model/core/config/rule/exception/rules_config_exceptions.py) | Modified | [11-14](../../../src/hscaffold/model/core/config/rule/exception/rules_config_exceptions.py#L11) | +4 | −0 |
| [`src/hscaffold/model/module/rule/.graphify/graph.svg`](../../../src/hscaffold/model/module/rule/.graphify/graph.svg) | Modified | 🔄 generated | +9470 | −7812 |
| [`src/hscaffold/model/module/rule/README.md`](../../../src/hscaffold/model/module/rule/README.md) | Modified | [31-35](../../../src/hscaffold/model/module/rule/README.md#L31), [69](../../../src/hscaffold/model/module/rule/README.md#L69), [92](../../../src/hscaffold/model/module/rule/README.md#L92), [121-125](../../../src/hscaffold/model/module/rule/README.md#L121), [163-169](../../../src/hscaffold/model/module/rule/README.md#L163), [177](../../../src/hscaffold/model/module/rule/README.md#L177), [303](../../../src/hscaffold/model/module/rule/README.md#L303), [309-324](../../../src/hscaffold/model/module/rule/README.md#L309), [375-378](../../../src/hscaffold/model/module/rule/README.md#L375), [427-428](../../../src/hscaffold/model/module/rule/README.md#L427), [451-459](../../../src/hscaffold/model/module/rule/README.md#L451), [466-467](../../../src/hscaffold/model/module/rule/README.md#L466), [482](../../../src/hscaffold/model/module/rule/README.md#L482), [502-503](../../../src/hscaffold/model/module/rule/README.md#L502), [515-521](../../../src/hscaffold/model/module/rule/README.md#L515) | +64 | −6 |
| [`src/hscaffold/model/module/rule/budget/__init__.py`](../../../src/hscaffold/model/module/rule/budget/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/rule/budget/file/__init__.py`](../../../src/hscaffold/model/module/rule/budget/file/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/rule/budget/file/exception/__init__.py`](../../../src/hscaffold/model/module/rule/budget/file/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/rule/budget/file/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/rule/budget/file/exception/budget_file_exceptions.py`](../../../src/hscaffold/model/module/rule/budget/file/exception/budget_file_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/module/rule/budget/file/exception/budget_file_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/rule/budget/file/file.py`](../../../src/hscaffold/model/module/rule/budget/file/file.py) | Added | [1-68](../../../src/hscaffold/model/module/rule/budget/file/file.py#L1) | +68 | −0 |
| [`src/hscaffold/model/module/rule/budget/measure/__init__.py`](../../../src/hscaffold/model/module/rule/budget/measure/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/rule/budget/measure/exception/__init__.py`](../../../src/hscaffold/model/module/rule/budget/measure/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/rule/budget/measure/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/rule/budget/measure/exception/budget_measure_exceptions.py`](../../../src/hscaffold/model/module/rule/budget/measure/exception/budget_measure_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/rule/budget/measure/exception/budget_measure_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/rule/budget/measure/measure.py`](../../../src/hscaffold/model/module/rule/budget/measure/measure.py) | Added | [1-197](../../../src/hscaffold/model/module/rule/budget/measure/measure.py#L1) | +197 | −0 |
| [`src/hscaffold/model/module/rule/enums.py`](../../../src/hscaffold/model/module/rule/enums.py) | Modified | [66-70](../../../src/hscaffold/model/module/rule/enums.py#L66), [91-95](../../../src/hscaffold/model/module/rule/enums.py#L91) | +10 | −0 |
| [`src/hscaffold/model/module/rule/report/exception/__init__.py`](../../../src/hscaffold/model/module/rule/report/exception/__init__.py) | Modified | [5](../../../src/hscaffold/model/module/rule/report/exception/__init__.py#L5), [18](../../../src/hscaffold/model/module/rule/report/exception/__init__.py#L18) | +2 | −0 |
| [`src/hscaffold/model/module/rule/report/exception/rule_report_exceptions.py`](../../../src/hscaffold/model/module/rule/report/exception/rule_report_exceptions.py) | Modified | [10-13](../../../src/hscaffold/model/module/rule/report/exception/rule_report_exceptions.py#L10) | +4 | −0 |
| [`src/hscaffold/model/module/rule/report/report.py`](../../../src/hscaffold/model/module/rule/report/report.py) | Modified | [11](../../../src/hscaffold/model/module/rule/report/report.py#L11), [17](../../../src/hscaffold/model/module/rule/report/report.py#L17), [41](../../../src/hscaffold/model/module/rule/report/report.py#L41), [60-62](../../../src/hscaffold/model/module/rule/report/report.py#L60), [252-271](../../../src/hscaffold/model/module/rule/report/report.py#L252), [277](../../../src/hscaffold/model/module/rule/report/report.py#L277), [279](../../../src/hscaffold/model/module/rule/report/report.py#L279) | +28 | −2 |
| [`src/hscaffold/module/.graphify/graph.svg`](../../../src/hscaffold/module/.graphify/graph.svg) | Modified | 🔄 generated | +50026 | −48968 |
| [`src/hscaffold/module/rule/.graphify/graph.svg`](../../../src/hscaffold/module/rule/.graphify/graph.svg) | Modified | 🔄 generated | +8119 | −7029 |
| [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md) | Modified | [27-29](../../../src/hscaffold/module/rule/README.md#L27), [64](../../../src/hscaffold/module/rule/README.md#L64), [90-96](../../../src/hscaffold/module/rule/README.md#L90), [136-139](../../../src/hscaffold/module/rule/README.md#L136), [227-262](../../../src/hscaffold/module/rule/README.md#L227), [362-366](../../../src/hscaffold/module/rule/README.md#L362), [429](../../../src/hscaffold/module/rule/README.md#L429), [452](../../../src/hscaffold/module/rule/README.md#L452), [456-458](../../../src/hscaffold/module/rule/README.md#L456), [504-506](../../../src/hscaffold/module/rule/README.md#L504), [525-530](../../../src/hscaffold/module/rule/README.md#L525) | +70 | −4 |
| [`src/hscaffold/module/rule/budget/__init__.py`](../../../src/hscaffold/module/rule/budget/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/rule/budget/budget.py`](../../../src/hscaffold/module/rule/budget/budget.py) | Added | [1-289](../../../src/hscaffold/module/rule/budget/budget.py#L1) | +289 | −0 |
| [`src/hscaffold/module/rule/check/check.py`](../../../src/hscaffold/module/rule/check/check.py) | Modified | [20](../../../src/hscaffold/module/rule/check/check.py#L20), [37-38](../../../src/hscaffold/module/rule/check/check.py#L37), [52](../../../src/hscaffold/module/rule/check/check.py#L52), [62-63](../../../src/hscaffold/module/rule/check/check.py#L62), [71-74](../../../src/hscaffold/module/rule/check/check.py#L71), [99](../../../src/hscaffold/module/rule/check/check.py#L99), [112](../../../src/hscaffold/module/rule/check/check.py#L112), [121](../../../src/hscaffold/module/rule/check/check.py#L121), [321-336](../../../src/hscaffold/module/rule/check/check.py#L321), [452-454](../../../src/hscaffold/module/rule/check/check.py#L452), [457-458](../../../src/hscaffold/module/rule/check/check.py#L457), [460-461](../../../src/hscaffold/module/rule/check/check.py#L460), [463](../../../src/hscaffold/module/rule/check/check.py#L463), [479-480](../../../src/hscaffold/module/rule/check/check.py#L479), [485-486](../../../src/hscaffold/module/rule/check/check.py#L485) | +41 | −4 |
| [`tests/command/rule/test_rule.py`](../../../tests/command/rule/test_rule.py) | Modified | [28-35](../../../tests/command/rule/test_rule.py#L28), [59-61](../../../tests/command/rule/test_rule.py#L59), [130-179](../../../tests/command/rule/test_rule.py#L130) | +61 | −0 |
| [`tests/model/core/config/rule/budget/test_config.py`](../../../tests/model/core/config/rule/budget/test_config.py) | Added | [1-150](../../../tests/model/core/config/rule/budget/test_config.py#L1) | +150 | −0 |
| [`tests/model/core/config/rule/test_config.py`](../../../tests/model/core/config/rule/test_config.py) | Modified | [14](../../../tests/model/core/config/rule/test_config.py#L14), [18](../../../tests/model/core/config/rule/test_config.py#L18), [40-43](../../../tests/model/core/config/rule/test_config.py#L40), [61](../../../tests/model/core/config/rule/test_config.py#L61), [73-75](../../../tests/model/core/config/rule/test_config.py#L73), [93-108](../../../tests/model/core/config/rule/test_config.py#L93), [119](../../../tests/model/core/config/rule/test_config.py#L119), [201-209](../../../tests/model/core/config/rule/test_config.py#L201), [211](../../../tests/model/core/config/rule/test_config.py#L211) | +37 | −2 |
| [`tests/model/module/rule/budget/file/test_file.py`](../../../tests/model/module/rule/budget/file/test_file.py) | Added | [1-78](../../../tests/model/module/rule/budget/file/test_file.py#L1) | +78 | −0 |
| [`tests/model/module/rule/budget/measure/test_measure.py`](../../../tests/model/module/rule/budget/measure/test_measure.py) | Added | [1-184](../../../tests/model/module/rule/budget/measure/test_measure.py#L1) | +184 | −0 |
| [`tests/model/module/rule/report/test_report.py`](../../../tests/model/module/rule/report/test_report.py) | Modified | [4](../../../tests/model/module/rule/report/test_report.py#L4), [12-13](../../../tests/model/module/rule/report/test_report.py#L12), [22](../../../tests/model/module/rule/report/test_report.py#L22), [57-64](../../../tests/model/module/rule/report/test_report.py#L57), [77](../../../tests/model/module/rule/report/test_report.py#L77), [92](../../../tests/model/module/rule/report/test_report.py#L92), [103](../../../tests/model/module/rule/report/test_report.py#L103), [116](../../../tests/model/module/rule/report/test_report.py#L116), [127](../../../tests/model/module/rule/report/test_report.py#L127), [165-170](../../../tests/model/module/rule/report/test_report.py#L165), [187](../../../tests/model/module/rule/report/test_report.py#L187), [224](../../../tests/model/module/rule/report/test_report.py#L224), [300-317](../../../tests/model/module/rule/report/test_report.py#L300) | +43 | −1 |
| [`tests/model/module/rule/test_enums.py`](../../../tests/model/module/rule/test_enums.py) | Modified | [33-37](../../../tests/model/module/rule/test_enums.py#L33), [90-91](../../../tests/model/module/rule/test_enums.py#L90) | +7 | −0 |
| [`tests/module/rule/budget/helpers.py`](../../../tests/module/rule/budget/helpers.py) | Added | [1-80](../../../tests/module/rule/budget/helpers.py#L1) | +80 | −0 |
| [`tests/module/rule/budget/test_files.py`](../../../tests/module/rule/budget/test_files.py) | Added | [1-68](../../../tests/module/rule/budget/test_files.py#L1) | +68 | −0 |
| [`tests/module/rule/budget/test_measure.py`](../../../tests/module/rule/budget/test_measure.py) | Added | [1-121](../../../tests/module/rule/budget/test_measure.py#L1) | +121 | −0 |
| [`tests/module/rule/budget/test_report.py`](../../../tests/module/rule/budget/test_report.py) | Added | [1-42](../../../tests/module/rule/budget/test_report.py#L1) | +42 | −0 |
| [`tests/module/rule/budget/test_show.py`](../../../tests/module/rule/budget/test_show.py) | Added | [1-89](../../../tests/module/rule/budget/test_show.py#L1) | +89 | −0 |
| [`tests/module/rule/check/test_budget.py`](../../../tests/module/rule/check/test_budget.py) | Added | [1-192](../../../tests/module/rule/check/test_budget.py#L1) | +192 | −0 |
| [`tests/module/rule/check/test_report.py`](../../../tests/module/rule/check/test_report.py) | Modified | [11-12](../../../tests/module/rule/check/test_report.py#L11), [53](../../../tests/module/rule/check/test_report.py#L53), [63](../../../tests/module/rule/check/test_report.py#L63), [317-390](../../../tests/module/rule/check/test_report.py#L317) | +78 | −0 |
| [`tests/module/rule/check/test_run.py`](../../../tests/module/rule/check/test_run.py) | Modified | [72-73](../../../tests/module/rule/check/test_run.py#L72), [103](../../../tests/module/rule/check/test_run.py#L103) | +3 | −1 |
| **50 files** | | | **+384043** | **−371096** |
<!-- /changes -->

- [`src/hscaffold/model/core/config/rule/budget/`](../../../src/hscaffold/model/core/config/rule/budget/config.py) and [`rule/config.py`](../../../src/hscaffold/model/core/config/rule/config.py), lines [`56`](../../../src/hscaffold/model/core/config/rule/config.py#L56) and [`194-212`](../../../src/hscaffold/model/core/config/rule/config.py#L194-L212): the `rules.budget` section, its exceptions and its wiring into `RulesConfig`. The `__init__` at [`config.py:46-58`](../../../src/hscaffold/model/core/config/rule/budget/config.py#L46-L58) lets code build it with snake_case names while files must use kebab-case keys.
- [`src/hscaffold/model/module/rule/budget/`](../../../src/hscaffold/model/module/rule/budget/measure/measure.py): `BudgetFile` and `BudgetMeasure` with their exceptions. `validate_limits` ([`measure.py:91-110`](../../../src/hscaffold/model/module/rule/budget/measure/measure.py#L91-L110)) also accepts snake_case keys in a mapping.
- [`src/hscaffold/model/module/rule/enums.py`](../../../src/hscaffold/model/module/rule/enums.py), [`report/report.py`](../../../src/hscaffold/model/module/rule/report/report.py), and the report exceptions: five `budget-*` finding kinds, and the report's `budget` field with `validate_budget` ([`report.py:252`](../../../src/hscaffold/model/module/rule/report/report.py#L252)).
- [`src/hscaffold/module/rule/budget/budget.py`](../../../src/hscaffold/module/rule/budget/budget.py): the `RuleBudget` flow described above.
- [`src/hscaffold/module/rule/check/check.py`](../../../src/hscaffold/module/rule/check/check.py): the budget joins the check (lines [`321-335`](../../../src/hscaffold/module/rule/check/check.py#L321-L335), [`452-486`](../../../src/hscaffold/module/rule/check/check.py#L452-L486)).
- [`src/hscaffold/command/rule/rule.py`](../../../src/hscaffold/command/rule/rule.py): the `budget` sub-command and the wording of the check's help (line [`47-49`](../../../src/hscaffold/command/rule/rule.py#L47-L49)).
- [`tests/`](../../../tests/module/rule/budget/helpers.py): tests of the models, the measure, the printing, the check and the command, mirroring the source folders. `helpers.py` holds the shared builders.
- The READMEs ([`command`](../../../src/hscaffold/command/README.md), [`model/core/config`](../../../src/hscaffold/model/core/config/README.md), [`model/module/rule`](../../../src/hscaffold/model/module/rule/README.md), [`module/rule`](../../../src/hscaffold/module/rule/README.md)) and the `.graphify/graph.svg` files: documented and redrawn (TKT-29).

## 🧪 How to test it

```bash
uv run pytest tests/module/rule tests/model/module/rule tests/model/core/config/rule tests/command/rule -n 2
uv run pytest tests/convention -n 2
hscaffold rule budget
```

The first two run the unit and convention tests. The last prints the budget of the current project.

## 🧾 Evidence

- [Onto develop](tests-evidences/onto-develop.txt): the ticket's changes merged onto `origin/develop`.
- [pytest](tests-evidences/pytest.txt): 15,761 passed, convention tests included.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): clean.
- [Verdict](tests-evidences/verdict.json): passed.
- [Ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt).

## 🧐 Assumptions accepted

- Defaults of 48,500 session bytes and 12,000 index bytes, taken from the project the engine was extracted from, left for the owner to confirm.
- The keys `rules.budget.session-bytes`, `index-bytes` and `reason`, and the command `rule budget`, are taken as written (Proposed), in kebab-case per D38.
- A missing file is `BUDGET_FILE_MISSING`; a file that is not UTF-8 is `BUDGET_FILE_UNREADABLE` with the cause's type name or "not UTF-8 text", as UC-F7-07 error flows 1b and 2a say.
- An index file that does not exist is left out rather than reported missing; a missing file a tool renders still fails.
- Pages are never counted: only the index, each project-scope tool's instruction and rule files, and its rule-layout path (BR-F7-02).
- A tool at the global scope adds no file; a tool's session files are those its adapter reports (I-T05-01).
- `rule check` measures the budget only without `--only`; `inspect` and `rule enforce` are unchanged (S-F7-01).
- A limit raised above its default without a reason is a finding, `BUDGET_REASON_MISSING` (BR-F7-02).
- Exit code 1 for any budget finding (S-F7-01 says non-zero).
- Sizes print with thousands commas from 1,000, and "(default)" marks a limit equal to its default.
- The CRLF tests expect equal sizes because the text reader normalises CRLF to LF (NFR-PLAT-04).
- A timing test asserting under 1 s on a small project is enough evidence for NFR-PERF-02.
- `None` stays the default for `reason`, and booleans are refused as limits.
- The test-only choices (module-level test helpers, `helpers.py` builders, parametrised boundaries) are accepted; the full suite passes.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/model/module/rule/README.md:34`](../../../src/hscaffold/model/module/rule/README.md#L34) | The sentence "which comes with its ticket" should name `RuleBudget` and `module/rule/budget/`, which this ticket ships. |
| [`src/hscaffold/module/rule/budget/budget.py:45`](../../../src/hscaffold/module/rule/budget/budget.py#L45) | `TITLE` (with two spaces) is never used and `show()` prints a literal: use it, normalised, or remove it. |
| [`src/hscaffold/model/core/config/rule/budget/config.py:46-58`](../../../src/hscaffold/model/core/config/rule/budget/config.py#L46-L58) | The `__pydantic_base_init__` flag is an internal of Pydantic: build limits in tests with `model_validate` on kebab-case keys and drop the custom `__init__`, or pin it with a test. |
| [`src/hscaffold/model/module/rule/budget/measure/measure.py:91`](../../../src/hscaffold/model/module/rule/budget/measure/measure.py#L91) | `validate_limits` also tolerates snake_case keys; keep that tolerance in one place only. |
| [`src/hscaffold/module/rule/budget/budget.py:161`](../../../src/hscaffold/module/rule/budget/budget.py#L161) | The source index and each tool's rendered index both count, so the index weighs twice. Ask the owner which one sessions load and record it. |
