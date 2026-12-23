# 🎫 T5.22: Plan questions: `covers`, the data model and the Compose file

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A task of a plan can list in `covers` the requirement IDs of the ticket it meets, and the graph can list the ones no task covers.
- After the plan view, planning raises up to three kinds of question: an uncovered requirement, a storage change with no data model page, and an image or chart change with no Compose file.
- Each question lists its options with the recommended one first. With no terminal, or once the plan is approved, each question is one warning line and the exit code stays success.
- An answer is applied only after an explicit yes. It rewrites [`PLAN.md`](PLAN.md) (still awaiting approval) and records an event in [`PROGRESS.md`](PROGRESS.md). A kept question is recorded and not raised again.

## 🏗️ How it works

1. **The plan field:** a task has an optional `covers` list, validated like its other lists, in [`src/hscaffold/model/engine/orchestrator/run/graph/task/task.py:61`](../../../src/hscaffold/model/engine/orchestrator/run/graph/task/task.py#L61), and the planner's prompt asks for it in [`src/hscaffold/conf/templates/ticket/planner.md:19`](../../../src/hscaffold/conf/templates/ticket/planner.md#L19).
2. **The catalogue:** the path patterns and requirement prefixes are data, the `plan-questions` section of [`src/hscaffold/conf/app.yaml:6706`](../../../src/hscaffold/conf/app.yaml#L6706), validated by [`src/hscaffold/model/module/ticket/plan/catalog/catalog.py:17`](../../../src/hscaffold/model/module/ticket/plan/catalog/catalog.py#L17) (patterns at line 50, requirement prefixes A to Z at lines [41](../../../src/hscaffold/model/module/ticket/plan/catalog/catalog.py#L41) and [75](../../../src/hscaffold/model/module/ticket/plan/catalog/catalog.py#L75)). `read_catalog` loads it in [`detection.py:221`](../../../src/hscaffold/module/ticket/plan/question/detection/detection.py#L221).
3. **Uncovered requirements:** `requirements` finds the `BR`/`NFR`/`REQ`/`UC` IDs [`TICKET.md`](TICKET.md) cites, after dropping the left-out sections ([`detection.py:249`](../../../src/hscaffold/module/ticket/plan/question/detection/detection.py#L249), [`_left_out`](../../../src/hscaffold/module/ticket/plan/question/detection/detection.py#L94)). [`TaskGraph.uncovered`](../../../src/hscaffold/engine/orchestrator/run/graph/graph.py#L239) compares them exactly with the tasks' `covers`, without validating the graph.
4. **Detection:** [`questions`](../../../src/hscaffold/module/ticket/plan/question/detection/detection.py#L265) builds the questions in order. It tells code tasks through their agent role ([`_changed`](../../../src/hscaffold/module/ticket/plan/question/detection/detection.py#L113)), lets any task owning a data model page or the Compose file end the question ([`_in_any_task`](../../../src/hscaffold/module/ticket/plan/question/detection/detection.py#L135)), and skips the storage question when `docs/` has no such page ([`_pages`](../../../src/hscaffold/module/ticket/plan/question/detection/detection.py#L161)). Each result is a [`PlanQuestion`](../../../src/hscaffold/model/module/ticket/plan/question/question.py#L21) with 2 to 4 options, recommended first ([`recommended`](../../../src/hscaffold/model/module/ticket/plan/question/question.py#L62)).
5. **Hook into planning:** [`_present`](../../../src/hscaffold/module/ticket/plan/planning.py#L163) prints the plan view, runs the review, and prints the view again if [`PLAN.md`](PLAN.md) was rewritten.
6. **Showing:** [`PlanQuestionView.display`](../../../src/hscaffold/module/ticket/plan/question/view/view.py#L60) prints the finding and the numbered options; [`display_warning`](../../../src/hscaffold/module/ticket/plan/question/view/view.py#L73) prints the one-line form.
7. **The review loop:** [`review`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L329) warns when there is no terminal or the plan is approved; otherwise [`_ask`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L277) takes one answer per question. If input ends, the rest become warnings.
8. **Applying an answer:** [`_edit`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L225) builds the edit (add `covers`, add a task, change a file), asks [`_confirmed`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L212) (default No), arranges the waves through [`_arranged`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L183), writes [`PLAN.md`](PLAN.md) and logs an event. [`_keep`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L250) records the reason so the question is skipped later. A new task is drafted by [`PlanTaskPrompt.draft`](../../../src/hscaffold/module/ticket/plan/question/task/task.py#L87), with the next id from [`_next_id`](../../../src/hscaffold/module/ticket/plan/question/task/task.py#L44).

```mermaid
flowchart LR
    T[TICKET.md and plan tasks] --> D[PlanQuestionDetection]
    C[app.yaml plan-questions] --> D
    D --> V[PlanQuestionView]
    V --> R{terminal and not approved}
    R -- no --> W[one warning per question]
    R -- yes --> A[answer, then yes]
    A --> P[PLAN.md and PROGRESS.md]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [89](../../../src/hscaffold/conf/README.md#L89), [119](../../../src/hscaffold/conf/README.md#L119) | +2 | −1 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [6705-6712](../../../src/hscaffold/conf/app.yaml#L6705) | +8 | −0 |
| [`src/hscaffold/conf/templates/ticket/planner.md`](../../../src/hscaffold/conf/templates/ticket/planner.md) | Modified | [19](../../../src/hscaffold/conf/templates/ticket/planner.md#L19) | +1 | −0 |
| [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md) | Modified | [201-206](../../../src/hscaffold/engine/orchestrator/README.md#L201), [383](../../../src/hscaffold/engine/orchestrator/README.md#L383) | +7 | −1 |
| [`src/hscaffold/engine/orchestrator/run/graph/graph.py`](../../../src/hscaffold/engine/orchestrator/run/graph/graph.py) | Modified | [238-257](../../../src/hscaffold/engine/orchestrator/run/graph/graph.py#L238) | +20 | −0 |
| [`src/hscaffold/model/engine/orchestrator/run/graph/task/task.py`](../../../src/hscaffold/model/engine/orchestrator/run/graph/task/task.py) | Modified | [38](../../../src/hscaffold/model/engine/orchestrator/run/graph/task/task.py#L38), [61](../../../src/hscaffold/model/engine/orchestrator/run/graph/task/task.py#L61) | +2 | −2 |
| [`src/hscaffold/model/module/ticket/README.md`](../../../src/hscaffold/model/module/ticket/README.md) | Modified | [22-24](../../../src/hscaffold/model/module/ticket/README.md#L22), [52-53](../../../src/hscaffold/model/module/ticket/README.md#L52), [66-67](../../../src/hscaffold/model/module/ticket/README.md#L66), [97-103](../../../src/hscaffold/model/module/ticket/README.md#L97), [154-161](../../../src/hscaffold/model/module/ticket/README.md#L154), [183-189](../../../src/hscaffold/model/module/ticket/README.md#L183), [217-218](../../../src/hscaffold/model/module/ticket/README.md#L217), [241-244](../../../src/hscaffold/model/module/ticket/README.md#L241), [288-308](../../../src/hscaffold/model/module/ticket/README.md#L288), [323-324](../../../src/hscaffold/model/module/ticket/README.md#L323) | +58 | −6 |
| [`src/hscaffold/model/module/ticket/plan/catalog/__init__.py`](../../../src/hscaffold/model/module/ticket/plan/catalog/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/plan/catalog/catalog.py`](../../../src/hscaffold/model/module/ticket/plan/catalog/catalog.py) | Added | [1-98](../../../src/hscaffold/model/module/ticket/plan/catalog/catalog.py#L1) | +98 | −0 |
| [`src/hscaffold/model/module/ticket/plan/catalog/exception/__init__.py`](../../../src/hscaffold/model/module/ticket/plan/catalog/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/ticket/plan/catalog/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/ticket/plan/catalog/exception/plan_question_catalog_exceptions.py`](../../../src/hscaffold/model/module/ticket/plan/catalog/exception/plan_question_catalog_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/module/ticket/plan/catalog/exception/plan_question_catalog_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/ticket/plan/question/__init__.py`](../../../src/hscaffold/model/module/ticket/plan/question/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/plan/question/enums.py`](../../../src/hscaffold/model/module/ticket/plan/question/enums.py) | Added | [1-38](../../../src/hscaffold/model/module/ticket/plan/question/enums.py#L1) | +38 | −0 |
| [`src/hscaffold/model/module/ticket/plan/question/exception/__init__.py`](../../../src/hscaffold/model/module/ticket/plan/question/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/module/ticket/plan/question/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/ticket/plan/question/exception/plan_question_exceptions.py`](../../../src/hscaffold/model/module/ticket/plan/question/exception/plan_question_exceptions.py) | Added | [1-31](../../../src/hscaffold/model/module/ticket/plan/question/exception/plan_question_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/ticket/plan/question/question.py`](../../../src/hscaffold/model/module/ticket/plan/question/question.py) | Added | [1-207](../../../src/hscaffold/model/module/ticket/plan/question/question.py#L1) | +207 | −0 |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | Modified | [20-22](../../../src/hscaffold/module/ticket/README.md#L20), [56](../../../src/hscaffold/module/ticket/README.md#L56), [81-87](../../../src/hscaffold/module/ticket/README.md#L81), [156-163](../../../src/hscaffold/module/ticket/README.md#L156), [249-272](../../../src/hscaffold/module/ticket/README.md#L249), [531-532](../../../src/hscaffold/module/ticket/README.md#L531), [554-559](../../../src/hscaffold/module/ticket/README.md#L554), [606-607](../../../src/hscaffold/module/ticket/README.md#L606), [647-654](../../../src/hscaffold/module/ticket/README.md#L647), [712-716](../../../src/hscaffold/module/ticket/README.md#L712) | +66 | −6 |
| [`src/hscaffold/module/ticket/plan/planning.py`](../../../src/hscaffold/module/ticket/plan/planning.py) | Modified | [37](../../../src/hscaffold/module/ticket/plan/planning.py#L37), [56](../../../src/hscaffold/module/ticket/plan/planning.py#L56), [58](../../../src/hscaffold/module/ticket/plan/planning.py#L58), [163-175](../../../src/hscaffold/module/ticket/plan/planning.py#L163), [257](../../../src/hscaffold/module/ticket/plan/planning.py#L257), [268](../../../src/hscaffold/module/ticket/plan/planning.py#L268) | +18 | −3 |
| [`src/hscaffold/module/ticket/plan/question/__init__.py`](../../../src/hscaffold/module/ticket/plan/question/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/plan/question/detection/__init__.py`](../../../src/hscaffold/module/ticket/plan/question/detection/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/plan/question/detection/detection.py`](../../../src/hscaffold/module/ticket/plan/question/detection/detection.py) | Added | [1-293](../../../src/hscaffold/module/ticket/plan/question/detection/detection.py#L1) | +293 | −0 |
| [`src/hscaffold/module/ticket/plan/question/review/__init__.py`](../../../src/hscaffold/module/ticket/plan/question/review/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/plan/question/review/review.py`](../../../src/hscaffold/module/ticket/plan/question/review/review.py) | Added | [1-355](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L1) | +355 | −0 |
| [`src/hscaffold/module/ticket/plan/question/task/__init__.py`](../../../src/hscaffold/module/ticket/plan/question/task/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/plan/question/task/task.py`](../../../src/hscaffold/module/ticket/plan/question/task/task.py) | Added | [1-119](../../../src/hscaffold/module/ticket/plan/question/task/task.py#L1) | +119 | −0 |
| [`src/hscaffold/module/ticket/plan/question/view/__init__.py`](../../../src/hscaffold/module/ticket/plan/question/view/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/plan/question/view/view.py`](../../../src/hscaffold/module/ticket/plan/question/view/view.py) | Added | [1-86](../../../src/hscaffold/module/ticket/plan/question/view/view.py#L1) | +86 | −0 |
| [`tests/engine/orchestrator/run/graph/test_coverage.py`](../../../tests/engine/orchestrator/run/graph/test_coverage.py) | Added | [1-63](../../../tests/engine/orchestrator/run/graph/test_coverage.py#L1) | +63 | −0 |
| [`tests/model/module/ticket/plan/catalog/test_catalog.py`](../../../tests/model/module/ticket/plan/catalog/test_catalog.py) | Added | [1-127](../../../tests/model/module/ticket/plan/catalog/test_catalog.py#L1) | +127 | −0 |
| [`tests/model/module/ticket/plan/question/test_enums.py`](../../../tests/model/module/ticket/plan/question/test_enums.py) | Added | [1-49](../../../tests/model/module/ticket/plan/question/test_enums.py#L1) | +49 | −0 |
| [`tests/model/module/ticket/plan/question/test_question.py`](../../../tests/model/module/ticket/plan/question/test_question.py) | Added | [1-184](../../../tests/model/module/ticket/plan/question/test_question.py#L1) | +184 | −0 |
| [`tests/module/ticket/plan/question/conftest.py`](../../../tests/module/ticket/plan/question/conftest.py) | Added | [1-19](../../../tests/module/ticket/plan/question/conftest.py#L1) | +19 | −0 |
| [`tests/module/ticket/plan/question/detection/test_catalog.py`](../../../tests/module/ticket/plan/question/detection/test_catalog.py) | Added | [1-52](../../../tests/module/ticket/plan/question/detection/test_catalog.py#L1) | +52 | −0 |
| [`tests/module/ticket/plan/question/detection/test_detection.py`](../../../tests/module/ticket/plan/question/detection/test_detection.py) | Added | [1-212](../../../tests/module/ticket/plan/question/detection/test_detection.py#L1) | +212 | −0 |
| [`tests/module/ticket/plan/question/review/helpers.py`](../../../tests/module/ticket/plan/question/review/helpers.py) | Added | [1-100](../../../tests/module/ticket/plan/question/review/helpers.py#L1) | +100 | −0 |
| [`tests/module/ticket/plan/question/review/test_answer.py`](../../../tests/module/ticket/plan/question/review/test_answer.py) | Added | [1-156](../../../tests/module/ticket/plan/question/review/test_answer.py#L1) | +156 | −0 |
| [`tests/module/ticket/plan/question/review/test_unattended.py`](../../../tests/module/ticket/plan/question/review/test_unattended.py) | Added | [1-81](../../../tests/module/ticket/plan/question/review/test_unattended.py#L1) | +81 | −0 |
| [`tests/module/ticket/plan/question/task/test_task.py`](../../../tests/module/ticket/plan/question/task/test_task.py) | Added | [1-93](../../../tests/module/ticket/plan/question/task/test_task.py#L1) | +93 | −0 |
| [`tests/module/ticket/plan/question/test_planning.py`](../../../tests/module/ticket/plan/question/test_planning.py) | Added | [1-113](../../../tests/module/ticket/plan/question/test_planning.py#L1) | +113 | −0 |
| [`tests/module/ticket/plan/question/view/test_view.py`](../../../tests/module/ticket/plan/question/view/test_view.py) | Added | [1-80](../../../tests/module/ticket/plan/question/view/test_view.py#L1) | +80 | −0 |
| **40 files** | | | **+2787** | **−19** |
<!-- /changes -->

- [`src/hscaffold/model/engine/orchestrator/run/graph/task/task.py`](../../../src/hscaffold/model/engine/orchestrator/run/graph/task/task.py), line [61](../../../src/hscaffold/model/engine/orchestrator/run/graph/task/task.py#L61): `covers` now means requirement IDs (it said acceptance criteria).
- [`src/hscaffold/engine/orchestrator/run/graph/graph.py`](../../../src/hscaffold/engine/orchestrator/run/graph/graph.py), lines [239-257](../../../src/hscaffold/engine/orchestrator/run/graph/graph.py#L239-L257): `uncovered`.
- [`src/hscaffold/model/module/ticket/plan/catalog/`](../../../src/hscaffold/model/module/ticket/plan/catalog/catalog.py) and its [exceptions](../../../src/hscaffold/model/module/ticket/plan/catalog/exception/plan_question_catalog_exceptions.py): the validated catalogue.
- [`src/hscaffold/model/module/ticket/plan/question/question.py`](../../../src/hscaffold/model/module/ticket/plan/question/question.py), [`enums.py`](../../../src/hscaffold/model/module/ticket/plan/question/enums.py) and [its exceptions](../../../src/hscaffold/model/module/ticket/plan/question/exception/plan_question_exceptions.py): the question model, with one exception per field.
- [`src/hscaffold/module/ticket/plan/question/`](../../../src/hscaffold/module/ticket/plan/question/detection/detection.py): detection, [view](../../../src/hscaffold/module/ticket/plan/question/view/view.py), [review](../../../src/hscaffold/module/ticket/plan/question/review/review.py) and [task prompt](../../../src/hscaffold/module/ticket/plan/question/task/task.py), one class each.
- [`src/hscaffold/module/ticket/plan/planning.py`](../../../src/hscaffold/module/ticket/plan/planning.py), lines [163-175](../../../src/hscaffold/module/ticket/plan/planning.py#L163-L175): `_present`, used on the new-plan and existing-plan paths.
- [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) (line [6706](../../../src/hscaffold/conf/app.yaml#L6706) on) and [`planner.md`](../../../src/hscaffold/conf/templates/ticket/planner.md): the data and the prompt line.
- READMEs: [`conf/README.md`](../../../src/hscaffold/conf/README.md), [`engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md), [`model/module/ticket/README.md`](../../../src/hscaffold/model/module/ticket/README.md) and [`module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) describe the new section, `uncovered`, the models and the question flow.
- Tests mirror the source: [`test_coverage.py`](../../../tests/engine/orchestrator/run/graph/test_coverage.py), [`test_catalog.py`](../../../tests/model/module/ticket/plan/catalog/test_catalog.py), [`test_question.py`](../../../tests/model/module/ticket/plan/question/test_question.py), [`test_enums.py`](../../../tests/model/module/ticket/plan/question/test_enums.py), [`test_detection.py`](../../../tests/module/ticket/plan/question/detection/test_detection.py), [`test_view.py`](../../../tests/module/ticket/plan/question/view/test_view.py), [`test_answer.py`](../../../tests/module/ticket/plan/question/review/test_answer.py), [`test_unattended.py`](../../../tests/module/ticket/plan/question/review/test_unattended.py), [`test_task.py`](../../../tests/module/ticket/plan/question/task/test_task.py) and [`test_planning.py`](../../../tests/module/ticket/plan/question/test_planning.py).

## 🧪 How to test it

```bash
uv run pytest tests/engine/orchestrator/run/graph/test_coverage.py -n 2
uv run pytest tests/model/module/ticket/plan -n 2
uv run pytest tests/module/ticket/plan/question -n 2
uv run pytest tests/convention -n 2
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 19246 passed, 21 skipped.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): clean.
- [Onto develop](tests-evidences/onto-develop.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [ticket refs](tests-evidences/ticket-refs.txt) and [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

- Every non-string or `None` value of a question's `kind`, `subject`, `finding` and `options` raises that field's own exception, as `PlanTask` does.
- Options that are not members, not strings or repeated raise the options exception; a non-string task id raises the task-ids exception.
- The catalogue's five fields are required, `None` is refused, and requirement prefixes are A to Z only.
- `questions()` and `requirements()` take the text of [`TICKET.md`](TICKET.md); two data model pages give target `None`.
- Unattended: an exhausted input raises the terminal non-interactive error, which the review turns into warnings.
- The next task id is the highest number plus one; gaps are not filled and ids are never reused.
- A kept question is skipped when a `Plan question kept: <key>:` event exists; the colon stops BR-F5-1 matching BR-F5-14.
- "no", an empty line or any other reply to the confirmation leaves the plan unchanged (BR-F5-14).
- Backslashes typed in files and dependencies become slashes.
- A missing root folder lists no Compose file; a `## ` heading ends a left-out section.
- The relayed "force T5.22" request was not acted on (TKT-19).
- From [`TICKET.md`](TICKET.md): the `plan-questions` switch of BR-F5-14 is Proposed and not built; storage, image and chart changes are judged from path patterns in `app.yaml`; BR-F4-12's exception (no data model page, no question) applies.
- README wording describes what the code does now, and other tickets' README sections were left unchanged.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`question.py`](../../../src/hscaffold/model/module/ticket/plan/question/question.py) | Move the six `validate_*` validators above the "Publicly Exposed Methods" banner. No convention test checks this. |
| [`view.py`](../../../src/hscaffold/module/ticket/plan/question/view/view.py), [`review.py`](../../../src/hscaffold/module/ticket/plan/question/review/review.py), [`test_view.py`](../../../tests/module/ticket/plan/question/view/test_view.py), [`test_answer.py`](../../../tests/module/ticket/plan/question/review/test_answer.py) | `display()` numbers the options but `ChoicePrompt` accepts only the option values, and an empty line does not choose the recommended one. Accept the number and default to the recommended option, or drop the numbers; add a test for each. |
| [`task.py`](../../../src/hscaffold/module/ticket/plan/question/task/task.py) | The `draft()` docstring says "acceptance criterion"; say "requirement ID". |
| [`review.py`](../../../src/hscaffold/module/ticket/plan/question/review/review.py) | `review()` reruns detection (an rglob of `docs/`) before each question. Compute the data model pages once per review. |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md), [`src/hscaffold/model/module/ticket/README.md`](../../../src/hscaffold/model/module/ticket/README.md) | The READMEs name new most-connected nodes, but the redrawn `.graphify/graph.svg` files are not among the ticket's files. Add them at finish, or keep the old node list. |
