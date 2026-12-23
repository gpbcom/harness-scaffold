# 🎫 T5.01: Task graph and waves

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Models a plan's task (`PlanTask`) with the fields of E-F5-02 and refuses a bad field with its own exception.
- Validates a task graph in seven checks, and refuses it with the task ids and the field named.
- Splits a valid graph into waves, the same waves on every run.
- Runs a fixed command with no shell and no agent: its exit code decides, and the code and the output are kept.

## 🏗️ How it works

1. **A task is a model:** `PlanTask` is frozen, forbids extra keys and reads kebab-case keys (D38), in [`src/hscaffold/models/plans/tasks/task.py:24`](../../../src/hscaffold/models/plans/tasks/task.py#L24). Each field has its own `before` validator, from [`validate_id`](../../../src/hscaffold/models/plans/tasks/task.py#L64) to [`validate_interface`](../../../src/hscaffold/models/plans/tasks/task.py#L232). The role of an agent kind is `AgentRole` (`code`, `other`, `tests`), in [`src/hscaffold/models/plans/enums.py:8`](../../../src/hscaffold/models/plans/enums.py#L8).
2. **A graph holds the tasks and the roles:** `TaskGraph` copies the tasks and the agent-to-role map, in [`src/hscaffold/orchestrator/graphs/graph.py:33`](../../../src/hscaffold/orchestrator/graphs/graph.py#L33).
3. **`validate()` runs the checks in order and stops at the first failure,** in [`graph.py:213`](../../../src/hscaffold/orchestrator/graphs/graph.py#L213):
   - [`_check_basics`](../../../src/hscaffold/orchestrator/graphs/graph.py#L109): empty plan, duplicated ids, unknown agent, unknown dependency.
   - [`_check_cycles`](../../../src/hscaffold/orchestrator/graphs/graph.py#L149): a task is on a cycle when [`_reachable`](../../../src/hscaffold/orchestrator/graphs/graph.py#L54) finds it from itself.
   - [`_check_files`](../../../src/hscaffold/orchestrator/graphs/graph.py#L163): a file listed by two tasks of one wave is refused, never moved.
   - [`_check_tests_first`](../../../src/hscaffold/orchestrator/graphs/graph.py#L186): a code task with no tests task among its dependencies is refused.
   Each check logs at `ERROR` then raises a subclass of `SEGraphError`, in [`graph_errors.py:11`](../../../src/hscaffold/orchestrator/exceptions/graph_errors.py#L11), which carries the cause, a hint, the task ids and the field.
4. **`waves()` validates, then groups:** [`_levels`](../../../src/hscaffold/orchestrator/graphs/graph.py#L75) gives each task its wave number from its dependencies, and [`_grouped`](../../../src/hscaffold/orchestrator/graphs/graph.py#L98) lists each wave in plan order, so the result is the same on every run. See [`waves`](../../../src/hscaffold/orchestrator/graphs/graph.py#L225).
5. **A factory builds a fixed command:** [`FixedCommandFactory.create`](../../../src/hscaffold/orchestrator/fixed_commands/factories/fixed_command_factory.py#L39) returns a `FixedCommand` of the argument list and the folder.
6. **`initialize()` checks the command can start:** non-empty argv, an existing folder, an executable found by `shutil.which`, else `SEFixedCommandUnstartable`, in [`fixed_command.py:63`](../../../src/hscaffold/orchestrator/fixed_commands/fixed_command.py#L63).
7. **`run()` starts it with no shell** and merges stderr into stdout, in [`fixed_command.py:86`](../../../src/hscaffold/orchestrator/fixed_commands/fixed_command.py#L86) (the `Popen` is at [line 95](../../../src/hscaffold/orchestrator/fixed_commands/fixed_command.py#L95)). `communicate()` waits for the end ([line 110](../../../src/hscaffold/orchestrator/fixed_commands/fixed_command.py#L110)) and the code and output are kept in a `FixedCommandResult`.
8. **The exit code decides:** the `status` property of the result is `DONE` for 0, else `FAILED`, in [`result.py:113`](../../../src/hscaffold/models/fixed_commands/results/result.py#L113). `close()` kills a process still running, in [`fixed_command.py:119`](../../../src/hscaffold/orchestrator/fixed_commands/fixed_command.py#L119).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | Modified | [105-112](../../../src/hscaffold/README.md#L105) | +8 | −3 |
| [`src/hscaffold/models/fixed_commands/__init__.py`](../../../src/hscaffold/models/fixed_commands/__init__.py) | Added | [1](../../../src/hscaffold/models/fixed_commands/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/fixed_commands/enums.py`](../../../src/hscaffold/models/fixed_commands/enums.py) | Added | [1-17](../../../src/hscaffold/models/fixed_commands/enums.py#L1) | +17 | −0 |
| [`src/hscaffold/models/fixed_commands/results/__init__.py`](../../../src/hscaffold/models/fixed_commands/results/__init__.py) | Added | [1](../../../src/hscaffold/models/fixed_commands/results/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/fixed_commands/results/exceptions/__init__.py`](../../../src/hscaffold/models/fixed_commands/results/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/fixed_commands/results/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/fixed_commands/results/exceptions/fixed_command_result_exceptions.py`](../../../src/hscaffold/models/fixed_commands/results/exceptions/fixed_command_result_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/fixed_commands/results/exceptions/fixed_command_result_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/fixed_commands/results/result.py`](../../../src/hscaffold/models/fixed_commands/results/result.py) | Added | [1-119](../../../src/hscaffold/models/fixed_commands/results/result.py#L1) | +119 | −0 |
| [`src/hscaffold/models/plans/__init__.py`](../../../src/hscaffold/models/plans/__init__.py) | Added | [1](../../../src/hscaffold/models/plans/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/plans/enums.py`](../../../src/hscaffold/models/plans/enums.py) | Added | [1-19](../../../src/hscaffold/models/plans/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/models/plans/tasks/__init__.py`](../../../src/hscaffold/models/plans/tasks/__init__.py) | Added | [1](../../../src/hscaffold/models/plans/tasks/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/plans/tasks/exceptions/__init__.py`](../../../src/hscaffold/models/plans/tasks/exceptions/__init__.py) | Added | [1-27](../../../src/hscaffold/models/plans/tasks/exceptions/__init__.py#L1) | +27 | −0 |
| [`src/hscaffold/models/plans/tasks/exceptions/plan_task_exceptions.py`](../../../src/hscaffold/models/plans/tasks/exceptions/plan_task_exceptions.py) | Added | [1-43](../../../src/hscaffold/models/plans/tasks/exceptions/plan_task_exceptions.py#L1) | +43 | −0 |
| [`src/hscaffold/models/plans/tasks/task.py`](../../../src/hscaffold/models/plans/tasks/task.py) | Added | [1-249](../../../src/hscaffold/models/plans/tasks/task.py#L1) | +249 | −0 |
| [`src/hscaffold/orchestrator/README.md`](../../../src/hscaffold/orchestrator/README.md) | Modified | [1-3](../../../src/hscaffold/orchestrator/README.md#L1), [5-9](../../../src/hscaffold/orchestrator/README.md#L5), [11-180](../../../src/hscaffold/orchestrator/README.md#L11) | +178 | −3 |
| [`src/hscaffold/orchestrator/exceptions/__init__.py`](../../../src/hscaffold/orchestrator/exceptions/__init__.py) | Added | [1-29](../../../src/hscaffold/orchestrator/exceptions/__init__.py#L1) | +29 | −0 |
| [`src/hscaffold/orchestrator/exceptions/fixed_command_errors.py`](../../../src/hscaffold/orchestrator/exceptions/fixed_command_errors.py) | Added | [1-12](../../../src/hscaffold/orchestrator/exceptions/fixed_command_errors.py#L1) | +12 | −0 |
| [`src/hscaffold/orchestrator/exceptions/graph_errors.py`](../../../src/hscaffold/orchestrator/exceptions/graph_errors.py) | Added | [1-67](../../../src/hscaffold/orchestrator/exceptions/graph_errors.py#L1) | +67 | −0 |
| [`src/hscaffold/orchestrator/fixed_commands/__init__.py`](../../../src/hscaffold/orchestrator/fixed_commands/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/orchestrator/fixed_commands/factories/__init__.py`](../../../src/hscaffold/orchestrator/fixed_commands/factories/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/orchestrator/fixed_commands/factories/fixed_command_factory.py`](../../../src/hscaffold/orchestrator/fixed_commands/factories/fixed_command_factory.py) | Added | [1-46](../../../src/hscaffold/orchestrator/fixed_commands/factories/fixed_command_factory.py#L1) | +46 | −0 |
| [`src/hscaffold/orchestrator/fixed_commands/fixed_command.py`](../../../src/hscaffold/orchestrator/fixed_commands/fixed_command.py) | Added | [1-127](../../../src/hscaffold/orchestrator/fixed_commands/fixed_command.py#L1) | +127 | −0 |
| [`src/hscaffold/orchestrator/graphs/__init__.py`](../../../src/hscaffold/orchestrator/graphs/__init__.py) | Added | [1](../../../src/hscaffold/orchestrator/graphs/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/orchestrator/graphs/graph.py`](../../../src/hscaffold/orchestrator/graphs/graph.py) | Added | [1-237](../../../src/hscaffold/orchestrator/graphs/graph.py#L1) | +237 | −0 |
| [`tests/models/fixed_commands/results/test_result.py`](../../../tests/models/fixed_commands/results/test_result.py) | Added | [1-130](../../../tests/models/fixed_commands/results/test_result.py#L1) | +130 | −0 |
| [`tests/models/fixed_commands/test_enums.py`](../../../tests/models/fixed_commands/test_enums.py) | Added | [1-43](../../../tests/models/fixed_commands/test_enums.py#L1) | +43 | −0 |
| [`tests/models/plans/tasks/test_task.py`](../../../tests/models/plans/tasks/test_task.py) | Added | [1-184](../../../tests/models/plans/tasks/test_task.py#L1) | +184 | −0 |
| [`tests/models/plans/test_enums.py`](../../../tests/models/plans/test_enums.py) | Added | [1-41](../../../tests/models/plans/test_enums.py#L1) | +41 | −0 |
| [`tests/orchestrator/exceptions/test_fixed_command_errors.py`](../../../tests/orchestrator/exceptions/test_fixed_command_errors.py) | Added | [1-37](../../../tests/orchestrator/exceptions/test_fixed_command_errors.py#L1) | +37 | −0 |
| [`tests/orchestrator/exceptions/test_graph_errors.py`](../../../tests/orchestrator/exceptions/test_graph_errors.py) | Added | [1-77](../../../tests/orchestrator/exceptions/test_graph_errors.py#L1) | +77 | −0 |
| [`tests/orchestrator/fixed_commands/factories/test_fixed_command_factory.py`](../../../tests/orchestrator/fixed_commands/factories/test_fixed_command_factory.py) | Added | [1-26](../../../tests/orchestrator/fixed_commands/factories/test_fixed_command_factory.py#L1) | +26 | −0 |
| [`tests/orchestrator/fixed_commands/test_fixed_command.py`](../../../tests/orchestrator/fixed_commands/test_fixed_command.py) | Added | [1-100](../../../tests/orchestrator/fixed_commands/test_fixed_command.py#L1) | +100 | −0 |
| [`tests/orchestrator/graphs/graph/helpers.py`](../../../tests/orchestrator/graphs/graph/helpers.py) | Added | [1-32](../../../tests/orchestrator/graphs/graph/helpers.py#L1) | +32 | −0 |
| [`tests/orchestrator/graphs/graph/test_graph_refusals.py`](../../../tests/orchestrator/graphs/graph/test_graph_refusals.py) | Added | [1-134](../../../tests/orchestrator/graphs/graph/test_graph_refusals.py#L1) | +134 | −0 |
| [`tests/orchestrator/graphs/graph/test_graph_tests_first.py`](../../../tests/orchestrator/graphs/graph/test_graph_tests_first.py) | Added | [1-47](../../../tests/orchestrator/graphs/graph/test_graph_tests_first.py#L1) | +47 | −0 |
| [`tests/orchestrator/graphs/graph/test_graph_waves.py`](../../../tests/orchestrator/graphs/graph/test_graph_waves.py) | Added | [1-83](../../../tests/orchestrator/graphs/graph/test_graph_waves.py#L1) | +83 | −0 |
| **35 files** | | | **+2151** | **−6** |
<!-- /changes -->

- [`src/hscaffold/models/plans/`](../../../src/hscaffold/models/plans/enums.py): `AgentRole` ([`enums.py:8-19`](../../../src/hscaffold/models/plans/enums.py#L8-L19)) and `PlanTask` ([`task.py:24-249`](../../../src/hscaffold/models/plans/tasks/task.py#L24-L249)) with its own exceptions, because the graph needs a validated task.
- [`src/hscaffold/models/fixed_commands/`](../../../src/hscaffold/models/fixed_commands/enums.py): `FixedCommandStatus` ([`enums.py:8-17`](../../../src/hscaffold/models/fixed_commands/enums.py#L8-L17)) and `FixedCommandResult` ([`result.py:18`](../../../src/hscaffold/models/fixed_commands/results/result.py#L18)), the evidence kept after a run (AC4).
- [`src/hscaffold/orchestrator/graphs/graph.py`](../../../src/hscaffold/orchestrator/graphs/graph.py), lines [`21-237`](../../../src/hscaffold/orchestrator/graphs/graph.py#L21-L237): validation and waves (AC1 to AC3).
- [`src/hscaffold/orchestrator/exceptions/`](../../../src/hscaffold/orchestrator/exceptions/graph_errors.py): `SEGraphError` and its seven subclasses ([`graph_errors.py:11-67`](../../../src/hscaffold/orchestrator/exceptions/graph_errors.py#L11-L67)), `SEFixedCommandError` and `SEFixedCommandUnstartable` ([`fixed_command_errors.py:7-12`](../../../src/hscaffold/orchestrator/exceptions/fixed_command_errors.py#L7-L12)).
- [`src/hscaffold/orchestrator/fixed_commands/`](../../../src/hscaffold/orchestrator/fixed_commands/fixed_command.py): `FixedCommand` ([`fixed_command.py:16-127`](../../../src/hscaffold/orchestrator/fixed_commands/fixed_command.py#L16-L127)) and its factory (AC4).
- [`src/hscaffold/orchestrator/README.md`](../../../src/hscaffold/orchestrator/README.md) and [`src/hscaffold/README.md`](../../../src/hscaffold/README.md), lines [`105-111`](../../../src/hscaffold/README.md#L105-L111): the folder's documentation and the container's new item 8 (TKT-29).
- [`tests/models/plans/`](../../../tests/models/plans/tasks/test_task.py), [`tests/models/fixed_commands/`](../../../tests/models/fixed_commands/results/test_result.py): the model tests, written first.
- [`tests/orchestrator/`](../../../tests/orchestrator/graphs/graph/test_graph_refusals.py): the graph, the errors, the command and its factory.

## 🧪 How to test it

```bash
uv run pytest tests/orchestrator tests/models/plans tests/models/fixed_commands -n 2
uv run pytest tests/conventions -n 2
uv run mypy src
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 6923 passed, 13 skipped.
- [mypy](tests-evidences/mypy.txt): no issues.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): pass.
- [ticket refs](tests-evidences/ticket-refs.txt), [onto develop](tests-evidences/onto-develop.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/models/README.md`](../../../src/hscaffold/models/README.md) | The Structure tree and "How it works" leave out `models/plans/` and `models/fixed_commands/`. The README already left out other domains before this ticket. |
| [`graph_errors.py`](../../../src/hscaffold/orchestrator/exceptions/graph_errors.py), [`test_graph_errors.py`](../../../tests/orchestrator/exceptions/test_graph_errors.py) | The docstring of `SEGraphTestsMissing` says the tests are not written in the first wave. The check refuses a code task with no tests task among its dependencies and never checks the wave. Reword it. |
| [`docs/specs/07-questions/`](../../specs/07-questions/) | BR-F5-03 says a shared file moves the later task to wave 3, while REQ-T06-01 and AC1 say the plan is refused. The code refuses. Raise a question before T5.06 and T5.07 build on it. |
| [`docs/specs/07-questions/`](../../specs/07-questions/) | No ticket carries REQ-T06-03 criteria 3, 4 and 6 (timeout with process-group stop, stopping children, removing credentials from evidence). `FixedCommand.run()` calls `communicate()` with no timeout, so a hanging command blocks the engine. Raise a roadmap question. |
| [`fixed_command.py`](../../../src/hscaffold/orchestrator/fixed_commands/fixed_command.py), [`test_fixed_command.py`](../../../tests/orchestrator/fixed_commands/test_fixed_command.py) | `initialize()` resolves `argv[0]` against the engine's folder, while `Popen(cwd=...)` resolves a relative executable against `cwd`. Resolve a relative path with a separator against `self.cwd` and add a test. |
| [`src/hscaffold/orchestrator/README.md`](../../../src/hscaffold/orchestrator/README.md) | The badge says Python 3.13, but `requires-python` is >=3.11 and CI tests 3.11 and 3.14. The graph edge counts may drift when `finish` redraws the graph: check them or drop them. |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | The Status note (lines 17 to 28) leaves out T5.01, and the Mermaid diagram has no orchestrator node (any edge would be dashed). |
| [`PLAN.md`](PLAN.md) | K11's brief still says not to touch the container README, though its files now include [`src/hscaffold/README.md`](../../../src/hscaffold/README.md). |
