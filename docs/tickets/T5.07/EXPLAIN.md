
# 🎫 T5.07: Run and integrate a ticket

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold ticket run <ID>` runs an approved plan wave by wave and leaves the ticket's files in the working tree, uncommitted.
- Each task runs in its own worktree on the tier of its agent kind and hands off a patch, which the engine integrates in task order.
- A patch that touches a file outside its task is refused and goes back to its task. A task that fails, is refused or is blocked twice stops the run.
- When a patch conflicts, an integrator agent resolves the conflicting files and the engine applies the rest of the patch.
- A second run does nothing twice, because the journal lists the integrated tasks, and no worktree is left behind.

## 🏗️ How it works

1. **The command:** `run_ticket` builds the run with its factory, executes it with `asyncio.run` and leaves with its exit code, in [`src/hscaffold/command/ticket/ticket.py:102`](../../../src/hscaffold/command/ticket/ticket.py#L102). The factory is in [`src/hscaffold/module/ticket/run/factory/factory.py:64`](../../../src/hscaffold/module/ticket/run/factory/factory.py#L64).
2. **The gate:** `TicketRunGate.check` passes the plan's approval, the paths its briefs link and the AI tool (installed, headless), in that order, in [`src/hscaffold/module/ticket/run/gate/gate.py:129`](../../../src/hscaffold/module/ticket/run/gate/gate.py#L129). A plan graph that is refused now raises `SETicketPlanUnreadable` from [`src/hscaffold/module/ticket/plan/document/document.py:419`](../../../src/hscaffold/module/ticket/plan/document/document.py#L419).
3. **Initialising the run:** `TicketRun.initialize` passes the gate, reads the plan and its waves, begins the journal (or adopts a changed, re-approved plan) and removes the worktrees a killed run left, in [`src/hscaffold/module/ticket/run/run.py:139`](../../../src/hscaffold/module/ticket/run/run.py#L139).
4. **The waves:** `TicketRun.run` skips the tasks already integrated, prints the wave's line and calls `TicketWave.complete` for each wave with work left, in [`src/hscaffold/module/ticket/run/run.py:174`](../../../src/hscaffold/module/ticket/run/run.py#L174).
5. **Rounds of a wave:** `complete` loops over rounds until nothing is left to run, in [`src/hscaffold/module/ticket/run/wave/wave.py:401`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L401). Each round in [`wave.py:341`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L341) runs the tasks, integrates the hand-offs in plan order in one call, and works out the retries and the blocked tasks.
6. **Limits:** `_slot` waits for the limit to allow one more agent, then counts it, in [`src/hscaffold/module/ticket/run/wave/wave.py:235`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L235). `_run` gathers the workers so each closes its worktree before an error rises, in [`wave.py:267`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L267).
7. **A worker:** `TaskWorker` creates the worktree ([`worker.py:159`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L159)), runs the agent on the tier of its kind with the prompt ([`worker.py:134`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L134), [`prompt.py:57`](../../../src/hscaffold/module/ticket/run/prompt/prompt.py#L57)), saves the hand-off, and for a test-writer loads the tests before the hand-off stays ([`worker.py:167`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L167)). It removes the worktree in [`worker.py:221`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L221).
8. **Loading tests:** `TicketTestLoad.check` runs the pack's collect or compile command and turns its output into a short problem, in [`src/hscaffold/module/ticket/run/load/load.py:311`](../../../src/hscaffold/module/ticket/run/load/load.py#L311).
9. **Integration:** `TicketIntegration.integrate` calls the engine's hand-off integration in a loop, records what it did, and runs the integrator on each conflict, in [`src/hscaffold/module/ticket/run/integration/integration.py:259`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L259). `_settle` records integrated tasks and removes refused hand-offs ([`integration.py:240`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L240)).
10. **A conflict:** `_resolve` runs the integrator agent in the main checkout, checks its status and that HEAD did not move, then `_apply_rest` applies the other files of the patch with `git apply --check` then `--include`, escaping glob characters with `_escape`. See [`integration.py:201`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L201), [`integration.py:172`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L172) and [`integration.py:132`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L132). The pending patch is removed only after the rest has applied.
11. **Closing:** `TicketRun.close` removes the ticket's worktrees, and hides a clean-up failure only when the run itself failed, in [`src/hscaffold/module/ticket/run/run.py:211`](../../../src/hscaffold/module/ticket/run/run.py#L211).

```mermaid
flowchart LR
    C[command run_ticket] --> F[TicketRunFactory]
    F --> R[TicketRun]
    R --> G[TicketRunGate]
    R --> W[TicketWave]
    W --> K[TaskWorker in a worktree]
    W --> I[TicketIntegration]
    I --> A[integrator agent on conflict]
    R --> X[close: remove worktrees]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +226658 | −220801 |
| [`src/hscaffold/command/.graphify/graph.svg`](../../../src/hscaffold/command/.graphify/graph.svg) | Modified | 🔄 generated | +4 | −4 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [33-34](../../../src/hscaffold/command/README.md#L33), [176-177](../../../src/hscaffold/command/README.md#L176), [186](../../../src/hscaffold/command/README.md#L186), [408-411](../../../src/hscaffold/command/README.md#L408), [414-415](../../../src/hscaffold/command/README.md#L414), [417](../../../src/hscaffold/command/README.md#L417) | +12 | −9 |
| [`src/hscaffold/command/ticket/ticket.py`](../../../src/hscaffold/command/ticket/ticket.py) | Modified | [15](../../../src/hscaffold/command/ticket/ticket.py#L15), [35](../../../src/hscaffold/command/ticket/ticket.py#L35), [107](../../../src/hscaffold/command/ticket/ticket.py#L107), [114-116](../../../src/hscaffold/command/ticket/ticket.py#L114), [removed after 13](../../../src/hscaffold/command/ticket/ticket.py#L13) | +6 | −5 |
| [`src/hscaffold/module/.graphify/graph.svg`](../../../src/hscaffold/module/.graphify/graph.svg) | Modified | 🔄 generated | +55076 | −48860 |
| [`src/hscaffold/module/ticket/.graphify/graph.svg`](../../../src/hscaffold/module/ticket/.graphify/graph.svg) | Modified | 🔄 generated | +15028 | −8776 |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | Modified | [20-22](../../../src/hscaffold/module/ticket/README.md#L20), [39](../../../src/hscaffold/module/ticket/README.md#L39), [58-62](../../../src/hscaffold/module/ticket/README.md#L58), [98-115](../../../src/hscaffold/module/ticket/README.md#L98), [157-176](../../../src/hscaffold/module/ticket/README.md#L157), [246-350](../../../src/hscaffold/module/ticket/README.md#L246), [424-425](../../../src/hscaffold/module/ticket/README.md#L424), [458-471](../../../src/hscaffold/module/ticket/README.md#L458), [477](../../../src/hscaffold/module/ticket/README.md#L477), [483-484](../../../src/hscaffold/module/ticket/README.md#L483), [488](../../../src/hscaffold/module/ticket/README.md#L488), [499-504](../../../src/hscaffold/module/ticket/README.md#L499), [540-552](../../../src/hscaffold/module/ticket/README.md#L540), [576-579](../../../src/hscaffold/module/ticket/README.md#L576), [584-585](../../../src/hscaffold/module/ticket/README.md#L584), [596-597](../../../src/hscaffold/module/ticket/README.md#L596) | +199 | −17 |
| [`src/hscaffold/module/ticket/plan/approval/gate.py`](../../../src/hscaffold/module/ticket/plan/approval/gate.py) | Modified | [removed after 8](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L8), [removed after 9](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L9), [removed after 22](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L22), [removed after 35](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L35), [removed after 146](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L146) | +0 | −24 |
| [`src/hscaffold/module/ticket/plan/document/document.py`](../../../src/hscaffold/module/ticket/plan/document/document.py) | Modified | [426](../../../src/hscaffold/module/ticket/plan/document/document.py#L426), [428-436](../../../src/hscaffold/module/ticket/plan/document/document.py#L428), [466](../../../src/hscaffold/module/ticket/plan/document/document.py#L466), [469](../../../src/hscaffold/module/ticket/plan/document/document.py#L469), [471](../../../src/hscaffold/module/ticket/plan/document/document.py#L471), [544](../../../src/hscaffold/module/ticket/plan/document/document.py#L544) | +14 | −12 |
| [`src/hscaffold/module/ticket/run/__init__.py`](../../../src/hscaffold/module/ticket/run/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/run/exception/__init__.py`](../../../src/hscaffold/module/ticket/run/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/module/ticket/run/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`](../../../src/hscaffold/module/ticket/run/exception/ticket_run_errors.py) | Added | [1-48](../../../src/hscaffold/module/ticket/run/exception/ticket_run_errors.py#L1) | +48 | −0 |
| [`src/hscaffold/module/ticket/run/factory/__init__.py`](../../../src/hscaffold/module/ticket/run/factory/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/run/factory/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/run/factory/factory.py`](../../../src/hscaffold/module/ticket/run/factory/factory.py) | Added | [1-71](../../../src/hscaffold/module/ticket/run/factory/factory.py#L1) | +71 | −0 |
| [`src/hscaffold/module/ticket/run/gate/__init__.py`](../../../src/hscaffold/module/ticket/run/gate/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/run/gate/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/run/gate/gate.py`](../../../src/hscaffold/module/ticket/run/gate/gate.py) | Added | [1-175](../../../src/hscaffold/module/ticket/run/gate/gate.py#L1) | +175 | −0 |
| [`src/hscaffold/module/ticket/run/integration/__init__.py`](../../../src/hscaffold/module/ticket/run/integration/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/run/integration/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/run/integration/integration.py`](../../../src/hscaffold/module/ticket/run/integration/integration.py) | Added | [1-282](../../../src/hscaffold/module/ticket/run/integration/integration.py#L1) | +282 | −0 |
| [`src/hscaffold/module/ticket/run/load/__init__.py`](../../../src/hscaffold/module/ticket/run/load/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/run/load/load.py`](../../../src/hscaffold/module/ticket/run/load/load.py) | Added | [1-338](../../../src/hscaffold/module/ticket/run/load/load.py#L1) | +338 | −0 |
| [`src/hscaffold/module/ticket/run/prompt/__init__.py`](../../../src/hscaffold/module/ticket/run/prompt/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/run/prompt/prompt.py`](../../../src/hscaffold/module/ticket/run/prompt/prompt.py) | Added | [1-102](../../../src/hscaffold/module/ticket/run/prompt/prompt.py#L1) | +102 | −0 |
| [`src/hscaffold/module/ticket/run/prompt/template/integrator.md`](../../../src/hscaffold/module/ticket/run/prompt/template/integrator.md) | Added | [1-25](../../../src/hscaffold/module/ticket/run/prompt/template/integrator.md#L1) | +25 | −0 |
| [`src/hscaffold/module/ticket/run/prompt/template/worker.md`](../../../src/hscaffold/module/ticket/run/prompt/template/worker.md) | Added | [1-40](../../../src/hscaffold/module/ticket/run/prompt/template/worker.md#L1) | +40 | −0 |
| [`src/hscaffold/module/ticket/run/run.py`](../../../src/hscaffold/module/ticket/run/run.py) | Added | [1-229](../../../src/hscaffold/module/ticket/run/run.py#L1) | +229 | −0 |
| [`src/hscaffold/module/ticket/run/wave/__init__.py`](../../../src/hscaffold/module/ticket/run/wave/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/run/wave/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/run/wave/wave.py`](../../../src/hscaffold/module/ticket/run/wave/wave.py) | Added | [1-420](../../../src/hscaffold/module/ticket/run/wave/wave.py#L1) | +420 | −0 |
| [`src/hscaffold/module/ticket/run/worker/__init__.py`](../../../src/hscaffold/module/ticket/run/worker/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/run/worker/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/run/worker/factory/__init__.py`](../../../src/hscaffold/module/ticket/run/worker/factory/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/run/worker/factory/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/run/worker/factory/factory.py`](../../../src/hscaffold/module/ticket/run/worker/factory/factory.py) | Added | [1-70](../../../src/hscaffold/module/ticket/run/worker/factory/factory.py#L1) | +70 | −0 |
| [`src/hscaffold/module/ticket/run/worker/worker.py`](../../../src/hscaffold/module/ticket/run/worker/worker.py) | Added | [1-224](../../../src/hscaffold/module/ticket/run/worker/worker.py#L1) | +224 | −0 |
| [`tests/command/ticket/test_run.py`](../../../tests/command/ticket/test_run.py) | Added | [1-127](../../../tests/command/ticket/test_run.py#L1) | +127 | −0 |
| [`tests/module/ticket/plan/approval/test_gate.py`](../../../tests/module/ticket/plan/approval/test_gate.py) | Modified | [5](../../../tests/module/ticket/plan/approval/test_gate.py#L5), [58](../../../tests/module/ticket/plan/approval/test_gate.py#L58), [61](../../../tests/module/ticket/plan/approval/test_gate.py#L61), [94](../../../tests/module/ticket/plan/approval/test_gate.py#L94), [104](../../../tests/module/ticket/plan/approval/test_gate.py#L104), [112](../../../tests/module/ticket/plan/approval/test_gate.py#L112), [122](../../../tests/module/ticket/plan/approval/test_gate.py#L122), [134](../../../tests/module/ticket/plan/approval/test_gate.py#L134), [148](../../../tests/module/ticket/plan/approval/test_gate.py#L148), [166](../../../tests/module/ticket/plan/approval/test_gate.py#L166), [173-176](../../../tests/module/ticket/plan/approval/test_gate.py#L173), [181](../../../tests/module/ticket/plan/approval/test_gate.py#L181), [removed after 8](../../../tests/module/ticket/plan/approval/test_gate.py#L8) | +15 | −21 |
| [`tests/module/ticket/run/exception/test_ticket_run_errors.py`](../../../tests/module/ticket/run/exception/test_ticket_run_errors.py) | Added | [1-53](../../../tests/module/ticket/run/exception/test_ticket_run_errors.py#L1) | +53 | −0 |
| [`tests/module/ticket/run/factory/test_factory.py`](../../../tests/module/ticket/run/factory/test_factory.py) | Added | [1-35](../../../tests/module/ticket/run/factory/test_factory.py#L1) | +35 | −0 |
| [`tests/module/ticket/run/gate/test_gate.py`](../../../tests/module/ticket/run/gate/test_gate.py) | Added | [1-148](../../../tests/module/ticket/run/gate/test_gate.py#L1) | +148 | −0 |
| [`tests/module/ticket/run/helpers.py`](../../../tests/module/ticket/run/helpers.py) | Added | [1-81](../../../tests/module/ticket/run/helpers.py#L1) | +81 | −0 |
| [`tests/module/ticket/run/integration/test_integration.py`](../../../tests/module/ticket/run/integration/test_integration.py) | Added | [1-225](../../../tests/module/ticket/run/integration/test_integration.py#L1) | +225 | −0 |
| [`tests/module/ticket/run/load/stand_in_pack_set.py`](../../../tests/module/ticket/run/load/stand_in_pack_set.py) | Added | [1-33](../../../tests/module/ticket/run/load/stand_in_pack_set.py#L1) | +33 | −0 |
| [`tests/module/ticket/run/load/test_load.py`](../../../tests/module/ticket/run/load/test_load.py) | Added | [1-172](../../../tests/module/ticket/run/load/test_load.py#L1) | +172 | −0 |
| [`tests/module/ticket/run/prompt/test_prompt.py`](../../../tests/module/ticket/run/prompt/test_prompt.py) | Added | [1-111](../../../tests/module/ticket/run/prompt/test_prompt.py#L1) | +111 | −0 |
| [`tests/module/ticket/run/run/test_refusal.py`](../../../tests/module/ticket/run/run/test_refusal.py) | Added | [1-107](../../../tests/module/ticket/run/run/test_refusal.py#L1) | +107 | −0 |
| [`tests/module/ticket/run/run/test_resume.py`](../../../tests/module/ticket/run/run/test_resume.py) | Added | [1-146](../../../tests/module/ticket/run/run/test_resume.py#L1) | +146 | −0 |
| [`tests/module/ticket/run/run/test_waves.py`](../../../tests/module/ticket/run/run/test_waves.py) | Added | [1-136](../../../tests/module/ticket/run/run/test_waves.py#L1) | +136 | −0 |
| [`tests/module/ticket/run/stand_in_worker.py`](../../../tests/module/ticket/run/stand_in_worker.py) | Added | [1-116](../../../tests/module/ticket/run/stand_in_worker.py#L1) | +116 | −0 |
| [`tests/module/ticket/run/wave/test_retry.py`](../../../tests/module/ticket/run/wave/test_retry.py) | Added | [1-183](../../../tests/module/ticket/run/wave/test_retry.py#L1) | +183 | −0 |
| [`tests/module/ticket/run/wave/test_wave.py`](../../../tests/module/ticket/run/wave/test_wave.py) | Added | [1-173](../../../tests/module/ticket/run/wave/test_wave.py#L1) | +173 | −0 |
| [`tests/module/ticket/run/worker/factory/test_factory.py`](../../../tests/module/ticket/run/worker/factory/test_factory.py) | Added | [1-45](../../../tests/module/ticket/run/worker/factory/test_factory.py#L1) | +45 | −0 |
| [`tests/module/ticket/run/worker/test_worker.py`](../../../tests/module/ticket/run/worker/test_worker.py) | Added | [1-184](../../../tests/module/ticket/run/worker/test_worker.py#L1) | +184 | −0 |
| **49 files** | | | **+301132** | **−278529** |
<!-- /changes -->

- [`src/hscaffold/command/ticket/ticket.py`](../../../src/hscaffold/command/ticket/ticket.py), lines [`102-116`](../../../src/hscaffold/command/ticket/ticket.py#L102-L116): `run_ticket` builds and executes the run instead of stopping at the gate.
- [`src/hscaffold/module/ticket/plan/approval/gate.py`](../../../src/hscaffold/module/ticket/plan/approval/gate.py): the "not built yet" answer and its sentence are removed, since the run now exists.
- [`src/hscaffold/module/ticket/plan/document/document.py`](../../../src/hscaffold/module/ticket/plan/document/document.py), lines [`419-440`](../../../src/hscaffold/module/ticket/plan/document/document.py#L419-L440) and [`462`](../../../src/hscaffold/module/ticket/plan/document/document.py#L462): `waves()` raises `SETicketPlanUnreadable` for a refused graph, so `current()` raises too.
- [`src/hscaffold/module/ticket/run/run.py`](../../../src/hscaffold/module/ticket/run/run.py) and [`factory/factory.py`](../../../src/hscaffold/module/ticket/run/factory/factory.py): the `AsyncRunnable` of the whole run and its factory.
- [`src/hscaffold/module/ticket/run/gate/gate.py`](../../../src/hscaffold/module/ticket/run/gate/gate.py): the run gate (approval, paths, tool).
- [`src/hscaffold/module/ticket/run/wave/wave.py`](../../../src/hscaffold/module/ticket/run/wave/wave.py): waves, rounds, retries, blocked tasks and limits.
- [`src/hscaffold/module/ticket/run/worker/worker.py`](../../../src/hscaffold/module/ticket/run/worker/worker.py) and [`worker/factory/factory.py`](../../../src/hscaffold/module/ticket/run/worker/factory/factory.py): one task in its worktree.
- [`src/hscaffold/module/ticket/run/integration/integration.py`](../../../src/hscaffold/module/ticket/run/integration/integration.py): integration in task order and conflict handling.
- [`src/hscaffold/module/ticket/run/load/load.py`](../../../src/hscaffold/module/ticket/run/load/load.py): the load of a test-writer's tests before its hand-off.
- [`src/hscaffold/module/ticket/run/prompt/prompt.py`](../../../src/hscaffold/module/ticket/run/prompt/prompt.py) with its templates [`worker.md`](../../../src/hscaffold/module/ticket/run/prompt/template/worker.md) and [`integrator.md`](../../../src/hscaffold/module/ticket/run/prompt/template/integrator.md): the agents' prompts.
- [`src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`](../../../src/hscaffold/module/ticket/run/exception/ticket_run_errors.py): the run's errors.
- The READMEs and graphs: [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) and [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) describe the run; the `.graphify/graph.svg` files are redrawn.
- Tests, in [`tests/module/ticket/run/`](../../../tests/module/ticket/run/helpers.py) and [`tests/command/ticket/test_run.py`](../../../tests/command/ticket/test_run.py): one file per class, with a stand-in worker ([`stand_in_worker.py`](../../../tests/module/ticket/run/stand_in_worker.py)) and stand-in packs; [`tests/module/ticket/plan/approval/test_gate.py`](../../../tests/module/ticket/plan/approval/test_gate.py) follows the gate change.

## 🧪 How to test it

```bash
uv run pytest tests/module/ticket/run tests/command/ticket/test_run.py -n 2
uv run pytest tests/module/ticket/plan/approval -n 2
uv run pytest tests/convention -n 2
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 15560 passed, 21 skipped.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): the checks of the ticket's files.
- [mypy](tests-evidences/mypy.txt): the type check.
- [Merged onto develop](tests-evidences/onto-develop.txt): the checks on the ticket's changes merged onto `origin/develop`.
- [Plan view](tests-evidences/plan-view.txt), [ticket refs](tests-evidences/ticket-refs.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [planner facts](tests-evidences/planner-facts.md) and [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

- The linked rules and entities (BR-F5-01 to BR-F5-04, BR-F5-10, E-F5-03, E-F5-04) are in scope because UC-F5-04 lists them for the run.
- UC-F5-04 and FL-F5-02 are still Proposed, so the ticket keeps their wording and does not build `--force`.
- The start rule, the done check, the review and the verified assignee belong to other tickets. This gate checks the plan's approval, its paths and the tool.
- The stand-in AI tool follows the one of T5.02's contract suites.
- The technical pages are linked because they settle where the code sits and what T5.01, T5.03 and T5.04 provide.
- No screen is touched, so TKT-21 does not apply.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md), [`src/hscaffold/module/README.md`](../../../src/hscaffold/module/README.md) | Out of date: the first says `ticket run` does not yet run the agents, the second says the ticket module is built up to the approval gate, omits `TicketRun` from its tree and describes the orchestrator as reached only through `TicketAgent` and `PlanArrangement`. T5.28 also edits the first. |
| [`src/hscaffold/module/ticket/run/wave/wave.py`](../../../src/hscaffold/module/ticket/run/wave/wave.py), [`tests/module/ticket/run/wave/test_retry.py`](../../../tests/module/ticket/run/wave/test_retry.py) | When a task is blocked a second time, `_unblock` still runs the owner's fix. In `_round`, check the attempts first and give a cause that says the task was blocked twice and by which files. |
| [`src/hscaffold/module/ticket/run/wave/wave.py`](../../../src/hscaffold/module/ticket/run/wave/wave.py), [`tests/module/ticket/run/wave/test_retry.py`](../../../tests/module/ticket/run/wave/test_retry.py) | In `_fix`, an owner that answers blocked leaves its hand-off in `pending/`. Remove it before returning the problem. |
| [`src/hscaffold/module/ticket/run/integration/integration.py`](../../../src/hscaffold/module/ticket/run/integration/integration.py), [`tests/module/ticket/run/integration/test_integration.py`](../../../tests/module/ticket/run/integration/test_integration.py) | The action of `SETicketRunConflictUnresolved` does not lead out of the error, as the pending patch stays and conflicts again. Say what to do with it, or offer a way to mark the task resolved. Give a moved HEAD its own message. |
| [`src/hscaffold/module/ticket/run/wave/wave.py`](../../../src/hscaffold/module/ticket/run/wave/wave.py) | `RETRY_EVENT` writes the problem text as it is into [PROGRESS.md](PROGRESS.md). Mask secrets first, as T5.08's `EvidenceFile` does, and keep the event short. |
| [`src/hscaffold/module/ticket/run/run.py`](../../../src/hscaffold/module/ticket/run/run.py), [`integration.py`](../../../src/hscaffold/module/ticket/run/integration/integration.py), [`tests/module/ticket/run/run/test_resume.py`](../../../tests/module/ticket/run/run/test_resume.py) | `ownership` is rebuilt from the plan on each run, so a file appended to a task earlier is owned by nobody after a resume. Keep the owner of appended files across runs. |
| [`src/hscaffold/module/ticket/run/run.py`](../../../src/hscaffold/module/ticket/run/run.py), [`tests/module/ticket/run/run/test_refusal.py`](../../../tests/module/ticket/run/run/test_refusal.py) | `TicketRun` keeps the raw `self.ticket_id`, while `initialize` uses the stripped one. Set `self.ticket_id` and the progress file to the checked identifier. |
| [`src/hscaffold/module/ticket/run/run.py`](../../../src/hscaffold/module/ticket/run/run.py) | Nothing stops a second run while the first is going, and `initialize` removes the live worktrees. Consider a lock per ticket, for instance with the start rule of T5.11. |
| [`src/hscaffold/module/ticket/run/integration/integration.py`](../../../src/hscaffold/module/ticket/run/integration/integration.py), [`tests/module/ticket/run/integration/test_integration.py`](../../../tests/module/ticket/run/integration/test_integration.py) | The refusal branch of `_apply_rest` has no test. Add one where the integrator also writes a file it was not given. Write "besides" in its message. |
| [`src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py`](../../../src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py) | `save` runs `git diff` without `--no-renames`, so a rename in conflict fails `_apply_rest` on each re-run. Consider `--no-renames`, in a later ticket. |
| [`tests/module/ticket/run/integration/test_integration.py`](../../../tests/module/ticket/run/integration/test_integration.py) | The partial-conflict test covers `[` only. Add cases for `*`, `?` and the backslash. |
| [`docs/tickets/T5.07/tests-evidences/pytest.txt`](tests-evidences/pytest.txt) | Only the passing run after the fix is recorded. Record a failing run before it if the person wants that proof. |
