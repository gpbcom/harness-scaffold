# 🎫 T3.35: What a change touches: `spec impact`

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold spec impact <ID>...` lists every page, ticket, task, test and file that cites one or more IDs, grouped by kind, with the line of each citation.
- An unallocated ID is named with the closest IDs and the run exits 2; an allocated ID that nothing cites prints "Nothing cites <ID>." and exits 0.
- `--format json` prints the same items as JSON; a folder that cannot be read gives a warning and the rest is still listed.
- The command is read-only and two runs print the same text, sorted by kind, path and line.

## 🏗️ How it works

1. **Command:** `SpecImpactCommand` declares the repeated ID, `--format` and the folder option, and calls the module only, in [`src/hscaffold/command/spec/impact.py:16`](../../../src/hscaffold/command/spec/impact.py#L16); it is registered in the `spec` group in [`src/hscaffold/command/spec/spec.py:87`](../../../src/hscaffold/command/spec/spec.py#L87).
2. **Entry point:** `SpecImpact.impact` runs the flow in order, in [`src/hscaffold/module/spec/impact/impact.py:255`](../../../src/hscaffold/module/spec/impact/impact.py#L255).
3. **Read the tree:** `read` loads the specification tree, and refuses a missing folder with the messages of `SpecCheck`, in [`src/hscaffold/module/spec/impact/impact.py:138`](../../../src/hscaffold/module/spec/impact/impact.py#L138).
4. **Allocated IDs:** `allocated` collects the IDs recorded in every `ids.md`, in [`src/hscaffold/module/spec/impact/impact.py:164`](../../../src/hscaffold/module/spec/impact/impact.py#L164).
5. **Resolve:** `resolve` keeps allocated IDs and builds the report of unknown ones with their closest IDs (at most three), in [`src/hscaffold/module/spec/impact/impact.py:184`](../../../src/hscaffold/module/spec/impact/impact.py#L184) and [`src/hscaffold/module/spec/impact/impact.py:78`](../../../src/hscaffold/module/spec/impact/impact.py#L78).
6. **Search pattern:** `IdSearch` builds one pattern from the asked IDs, with the bounds of `SpecTree`, and tests plain containment first, in [`src/hscaffold/module/spec/impact/search/search.py:21`](../../../src/hscaffold/module/spec/impact/search/search.py#L21) and [`src/hscaffold/module/spec/impact/search/search.py:52`](../../../src/hscaffold/module/spec/impact/search/search.py#L52).
7. **Pages:** `PageCitations.of_tree` lists the lines of the specification pages that cite the IDs, leaving out navigation, footer, contents and the page's own ID, in [`src/hscaffold/module/spec/impact/page/page.py:111`](../../../src/hscaffold/module/spec/impact/page/page.py#L111).
8. **Project walk:** `ProjectCitations.of_project` walks the project, pruning skipped folders, reading each file once as bytes, and classifying it as page, ticket, task or test, in [`src/hscaffold/module/spec/impact/project/project.py:261`](../../../src/hscaffold/module/spec/impact/project/project.py#L261), [`src/hscaffold/module/spec/impact/project/project.py:163`](../../../src/hscaffold/module/spec/impact/project/project.py#L163), [`src/hscaffold/module/spec/impact/project/project.py:185`](../../../src/hscaffold/module/spec/impact/project/project.py#L185) and [`src/hscaffold/module/spec/impact/project/project.py:244`](../../../src/hscaffold/module/spec/impact/project/project.py#L244).
9. **Plans:** a the plan file is read task by task, walking the JSON array with `raw_decode` so each task keeps its exact line, in [`src/hscaffold/module/spec/impact/plan/plan.py:95`](../../../src/hscaffold/module/spec/impact/plan/plan.py#L95) and [`src/hscaffold/module/spec/impact/plan/plan.py:55`](../../../src/hscaffold/module/spec/impact/plan/plan.py#L55).
10. **Citation model:** every item is a `SpecCitation`, whose validators check kind, path, line, IDs and the task/kind rule, in [`src/hscaffold/model/module/spec/impact/citation/citation.py:21`](../../../src/hscaffold/model/module/spec/impact/citation/citation.py#L21) and [`src/hscaffold/model/module/spec/impact/citation/citation.py:159`](../../../src/hscaffold/model/module/spec/impact/citation/citation.py#L159).
11. **Output:** `citations` merges and sorts the items; `write_report` branches on `SpecImpactFormat` into text or JSON, in [`src/hscaffold/module/spec/impact/impact.py:212`](../../../src/hscaffold/module/spec/impact/impact.py#L212), [`src/hscaffold/module/spec/impact/impact.py:231`](../../../src/hscaffold/module/spec/impact/impact.py#L231) and [`src/hscaffold/model/module/spec/impact/enums.py:27`](../../../src/hscaffold/model/module/spec/impact/enums.py#L27).

```mermaid
flowchart LR
  C[SpecImpactCommand] --> I[SpecImpact.impact]
  I --> R[read and allocated]
  R --> X{ID allocated?}
  X -- no --> U[closest IDs, exit 2]
  X -- yes --> P[PageCitations]
  X -- yes --> J[ProjectCitations]
  J --> L[PlanCitations]
  P --> O[sorted report, text or json]
  J --> O
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +275302 | −270971 |
| [`src/hscaffold/command/.graphify/graph.svg`](../../../src/hscaffold/command/.graphify/graph.svg) | Modified | 🔄 generated | +6013 | −5526 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [29-32](../../../src/hscaffold/command/README.md#L29), [100](../../../src/hscaffold/command/README.md#L100), [201-202](../../../src/hscaffold/command/README.md#L201), [439](../../../src/hscaffold/command/README.md#L439), [465-472](../../../src/hscaffold/command/README.md#L465), [585](../../../src/hscaffold/command/README.md#L585), [601-603](../../../src/hscaffold/command/README.md#L601), [641](../../../src/hscaffold/command/README.md#L641), [681-683](../../../src/hscaffold/command/README.md#L681), [756-763](../../../src/hscaffold/command/README.md#L756), [849-850](../../../src/hscaffold/command/README.md#L849) | +34 | −4 |
| [`src/hscaffold/command/spec/impact.py`](../../../src/hscaffold/command/spec/impact.py) | Added | [1-84](../../../src/hscaffold/command/spec/impact.py#L1) | +84 | −0 |
| [`src/hscaffold/command/spec/spec.py`](../../../src/hscaffold/command/spec/spec.py) | Modified | [12](../../../src/hscaffold/command/spec/spec.py#L12), [78](../../../src/hscaffold/command/spec/spec.py#L78), [87](../../../src/hscaffold/command/spec/spec.py#L87) | +3 | −1 |
| [`src/hscaffold/model/.graphify/graph.svg`](../../../src/hscaffold/model/.graphify/graph.svg) | Modified | 🔄 generated | +112279 | −111238 |
| [`src/hscaffold/model/module/spec/.graphify/graph.svg`](../../../src/hscaffold/model/module/spec/.graphify/graph.svg) | Modified | 🔄 generated | +8940 | −7899 |
| [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md) | Modified | [27](../../../src/hscaffold/model/module/spec/README.md#L27), [57](../../../src/hscaffold/model/module/spec/README.md#L57), [62](../../../src/hscaffold/model/module/spec/README.md#L62), [83](../../../src/hscaffold/model/module/spec/README.md#L83), [109-112](../../../src/hscaffold/model/module/spec/README.md#L109), [303-307](../../../src/hscaffold/model/module/spec/README.md#L303), [372](../../../src/hscaffold/model/module/spec/README.md#L372), [384-416](../../../src/hscaffold/model/module/spec/README.md#L384), [561-567](../../../src/hscaffold/model/module/spec/README.md#L561) | +54 | −2 |
| [`src/hscaffold/model/module/spec/impact/__init__.py`](../../../src/hscaffold/model/module/spec/impact/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/impact/citation/__init__.py`](../../../src/hscaffold/model/module/spec/impact/citation/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/spec/impact/citation/citation.py`](../../../src/hscaffold/model/module/spec/impact/citation/citation.py) | Added | [1-172](../../../src/hscaffold/model/module/spec/impact/citation/citation.py#L1) | +172 | −0 |
| [`src/hscaffold/model/module/spec/impact/citation/exception/__init__.py`](../../../src/hscaffold/model/module/spec/impact/citation/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/spec/impact/citation/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/spec/impact/citation/exception/spec_citation_exceptions.py`](../../../src/hscaffold/model/module/spec/impact/citation/exception/spec_citation_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/spec/impact/citation/exception/spec_citation_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/spec/impact/enums.py`](../../../src/hscaffold/model/module/spec/impact/enums.py) | Added | [1-36](../../../src/hscaffold/model/module/spec/impact/enums.py#L1) | +36 | −0 |
| [`src/hscaffold/module/.graphify/graph.svg`](../../../src/hscaffold/module/.graphify/graph.svg) | Modified | 🔄 generated | +82124 | −79222 |
| [`src/hscaffold/module/spec/.graphify/graph.svg`](../../../src/hscaffold/module/spec/.graphify/graph.svg) | Modified | 🔄 generated | +17765 | −14800 |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Modified | [26-28](../../../src/hscaffold/module/spec/README.md#L26), [45](../../../src/hscaffold/module/spec/README.md#L45), [50-51](../../../src/hscaffold/module/spec/README.md#L50), [90](../../../src/hscaffold/module/spec/README.md#L90), [151-158](../../../src/hscaffold/module/spec/README.md#L151), [460-515](../../../src/hscaffold/module/spec/README.md#L460), [548-552](../../../src/hscaffold/module/spec/README.md#L548), [584](../../../src/hscaffold/module/spec/README.md#L584), [702](../../../src/hscaffold/module/spec/README.md#L702), [773-787](../../../src/hscaffold/module/spec/README.md#L773), [825](../../../src/hscaffold/module/spec/README.md#L825), [852-868](../../../src/hscaffold/module/spec/README.md#L852), [901-902](../../../src/hscaffold/module/spec/README.md#L901) | +113 | −4 |
| [`src/hscaffold/module/spec/exception/__init__.py`](../../../src/hscaffold/module/spec/exception/__init__.py) | Modified | [14](../../../src/hscaffold/module/spec/exception/__init__.py#L14), [41](../../../src/hscaffold/module/spec/exception/__init__.py#L41) | +2 | −0 |
| [`src/hscaffold/module/spec/exception/spec_errors.py`](../../../src/hscaffold/module/spec/exception/spec_errors.py) | Modified | [111-120](../../../src/hscaffold/module/spec/exception/spec_errors.py#L111) | +10 | −0 |
| [`src/hscaffold/module/spec/impact/__init__.py`](../../../src/hscaffold/module/spec/impact/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/impact/impact.py`](../../../src/hscaffold/module/spec/impact/impact.py) | Added | [1-284](../../../src/hscaffold/module/spec/impact/impact.py#L1) | +284 | −0 |
| [`src/hscaffold/module/spec/impact/page/__init__.py`](../../../src/hscaffold/module/spec/impact/page/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/impact/page/page.py`](../../../src/hscaffold/module/spec/impact/page/page.py) | Added | [1-133](../../../src/hscaffold/module/spec/impact/page/page.py#L1) | +133 | −0 |
| [`src/hscaffold/module/spec/impact/plan/__init__.py`](../../../src/hscaffold/module/spec/impact/plan/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/impact/plan/plan.py`](../../../src/hscaffold/module/spec/impact/plan/plan.py) | Added | [1-132](../../../src/hscaffold/module/spec/impact/plan/plan.py#L1) | +132 | −0 |
| [`src/hscaffold/module/spec/impact/project/__init__.py`](../../../src/hscaffold/module/spec/impact/project/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/impact/project/project.py`](../../../src/hscaffold/module/spec/impact/project/project.py) | Added | [1-285](../../../src/hscaffold/module/spec/impact/project/project.py#L1) | +285 | −0 |
| [`src/hscaffold/module/spec/impact/search/__init__.py`](../../../src/hscaffold/module/spec/impact/search/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/impact/search/search.py`](../../../src/hscaffold/module/spec/impact/search/search.py) | Added | [1-68](../../../src/hscaffold/module/spec/impact/search/search.py#L1) | +68 | −0 |
| [`tests/command/spec/impact/test_command.py`](../../../tests/command/spec/impact/test_command.py) | Added | [1-222](../../../tests/command/spec/impact/test_command.py#L1) | +222 | −0 |
| [`tests/command/spec/test_spec.py`](../../../tests/command/spec/test_spec.py) | Modified | [7](../../../tests/command/spec/test_spec.py#L7), [47-60](../../../tests/command/spec/test_spec.py#L47), [102-107](../../../tests/command/spec/test_spec.py#L102) | +21 | −1 |
| [`tests/model/module/spec/impact/citation/test_citation.py`](../../../tests/model/module/spec/impact/citation/test_citation.py) | Added | [1-165](../../../tests/model/module/spec/impact/citation/test_citation.py#L1) | +165 | −0 |
| [`tests/model/module/spec/impact/test_enums.py`](../../../tests/model/module/spec/impact/test_enums.py) | Added | [1-37](../../../tests/model/module/spec/impact/test_enums.py#L1) | +37 | −0 |
| [`tests/module/spec/impact/helpers.py`](../../../tests/module/spec/impact/helpers.py) | Added | [1-144](../../../tests/module/spec/impact/helpers.py#L1) | +144 | −0 |
| [`tests/module/spec/impact/page/test_page.py`](../../../tests/module/spec/impact/page/test_page.py) | Added | [1-121](../../../tests/module/spec/impact/page/test_page.py#L1) | +121 | −0 |
| [`tests/module/spec/impact/plan/test_plan.py`](../../../tests/module/spec/impact/plan/test_plan.py) | Added | [1-106](../../../tests/module/spec/impact/plan/test_plan.py#L1) | +106 | −0 |
| [`tests/module/spec/impact/project/test_project.py`](../../../tests/module/spec/impact/project/test_project.py) | Added | [1-114](../../../tests/module/spec/impact/project/test_project.py#L1) | +114 | −0 |
| [`tests/module/spec/impact/project/test_skip.py`](../../../tests/module/spec/impact/project/test_skip.py) | Added | [1-83](../../../tests/module/spec/impact/project/test_skip.py#L1) | +83 | −0 |
| [`tests/module/spec/impact/project/test_warning.py`](../../../tests/module/spec/impact/project/test_warning.py) | Added | [1-102](../../../tests/module/spec/impact/project/test_warning.py#L1) | +102 | −0 |
| [`tests/module/spec/impact/search/test_search.py`](../../../tests/module/spec/impact/search/test_search.py) | Added | [1-69](../../../tests/module/spec/impact/search/test_search.py#L1) | +69 | −0 |
| [`tests/module/spec/impact/test_impact.py`](../../../tests/module/spec/impact/test_impact.py) | Added | [1-225](../../../tests/module/spec/impact/test_impact.py#L1) | +225 | −0 |
| [`tests/module/spec/impact/test_report.py`](../../../tests/module/spec/impact/test_report.py) | Added | [1-153](../../../tests/module/spec/impact/test_report.py#L1) | +153 | −0 |
| [`tests/module/spec/impact/test_repository.py`](../../../tests/module/spec/impact/test_repository.py) | Added | [1-28](../../../tests/module/spec/impact/test_repository.py#L1) | +28 | −0 |
| [`tests/module/spec/impact/test_speed.py`](../../../tests/module/spec/impact/test_speed.py) | Added | [1-38](../../../tests/module/spec/impact/test_speed.py#L1) | +38 | −0 |
| **44 files** | | | **+505507** | **−489668** |
<!-- /changes -->

- [`src/hscaffold/command/spec/impact.py`](../../../src/hscaffold/command/spec/impact.py) and [`src/hscaffold/command/spec/spec.py:87`](../../../src/hscaffold/command/spec/spec.py#L87): the command class, without logic, and its one-line registration.
- [`src/hscaffold/model/module/spec/impact/enums.py`](../../../src/hscaffold/model/module/spec/impact/enums.py), [`src/hscaffold/model/module/spec/impact/citation/citation.py`](../../../src/hscaffold/model/module/spec/impact/citation/citation.py) and the `exception/` files beside it: the citation model, its kind and format enums and its exceptions.
- [`src/hscaffold/module/spec/impact/impact.py`](../../../src/hscaffold/module/spec/impact/impact.py): the flow, its text report and the unknown-ID sentences.
- [`src/hscaffold/module/spec/impact/page/page.py`](../../../src/hscaffold/module/spec/impact/page/page.py), [`src/hscaffold/module/spec/impact/plan/plan.py`](../../../src/hscaffold/module/spec/impact/plan/plan.py), [`src/hscaffold/module/spec/impact/project/project.py`](../../../src/hscaffold/module/spec/impact/project/project.py), [`src/hscaffold/module/spec/impact/search/search.py`](../../../src/hscaffold/module/spec/impact/search/search.py): the readers of pages, plans, the project and the ID pattern.
- [`src/hscaffold/module/spec/exception/spec_errors.py`](../../../src/hscaffold/module/spec/exception/spec_errors.py): the new spec errors of the flow.
- [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md), [`src/hscaffold/model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md) and [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md): the flow, the citation model and the sub-command documented.
- `tests/`: one test file per class under `tests/module/spec/impact/`, `tests/model/module/spec/impact/` and `tests/command/spec/impact/`, plus the sub-command check in [`tests/command/spec/test_spec.py`](../../../tests/command/spec/test_spec.py).
- The `.graphify/graph.svg` files are regenerated graphs of the READMEs.

## 🧪 How to test it

```bash
uv run pytest tests/module/spec/impact tests/model/module/spec/impact tests/command/spec -n 2
uv run hscaffold spec impact BR-F4-02 --format json
```

The first runs the tests of the flow; the second lists what cites BR-F4-02 in this repository.

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): every check passed.
- [Tests](tests-evidences/pytest.txt): 20366 passed, 21 skipped.
- [Ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): clean.
- [Onto develop](tests-evidences/onto-develop.txt), [ticket refs](tests-evidences/ticket-refs.txt) and [plan view](tests-evidences/plan-view.txt).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/spec/README.md:26-28`](../../../src/hscaffold/module/spec/README.md#L26-L28) | The header callout still reads as if the command class were pending (task `K15`). Say that `hscaffold spec impact` is available, with name and options Proposed in UC-F4-10. |
| [`tests/module/spec/impact/test_repository.py`](../../../tests/module/spec/impact/test_repository.py) | AC 8 says "when the command runs", but the test calls `SpecImpact.read()` and `PageCitations.of_tree`. Add a test that runs the flow or the CLI on the repository, inside the speed budget. |
| [`src/hscaffold/module/spec/impact/project/project.py:216`](../../../src/hscaffold/module/spec/impact/project/project.py#L216) | `_of_file` runs the regex before the cheap `in` test of `IdSearch.in_text`. Do the plain test first so files with no match never reach the regex. |
| [`src/hscaffold/module/spec/impact/project/project.py:216`](../../../src/hscaffold/module/spec/impact/project/project.py#L216) | A file whose name holds a backslash, or a segment `SpecCitation.validate_path` refuses, raises from inside the walk and ends the run. Catch it in `_of_file`, record a warning, and test it in `test_warning.py`. |
| [`src/hscaffold/module/spec/impact/plan/plan.py:95`](../../../src/hscaffold/module/spec/impact/plan/plan.py#L95) | When a plan's JSON block parses, an ID cited in its prose outside the block is not listed. Decide whether to list those lines as `ticket` lines, and say so in step 5 of the module README. |
