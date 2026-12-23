# 🎫 T5.07: Run and integrate a ticket

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [🔀 FL-F5-02](../../specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)
- [📏 BR-F5-02](../../specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)
- [📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📏 BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)
- [📌 REQ-T06-05](../../specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md)
- [📏 BR-F5-01 Nothing is built before a person approves the plan](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [🗃️ E-F5-03 Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md)
- [🗃️ E-F5-04 Hand-off](../../specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md)
- [📌 REQ-T06-01 Task graph run in waves with file ownership](../../specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md)
- [📌 REQ-T06-04 Worktrees and hand-offs](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.07 makes `hscaffold ticket run <ID>` run an approved plan wave by wave. It is 24 tasks in 8 waves. Wave 1 holds the 12 test tasks, one of which writes the shared stand-in AI tool. The code then goes bottom-up in `src/hscaffold/module/ticket/run/`: the errors; the prompts, the test loading and the run gate; one worker in its worktree and the integration of the patches; one wave with its limits, its retry and its blocked files; the whole run with its journal; the command. The approval gate's placeholder is removed last, and two doc-writers update the two READMEs. The engine classes of T5.01 to T5.05 are used as they are and none is changed. The only files shared with the open ticket T5.28 are the mergeable README and graph of `src/hscaffold/module/ticket/`.

## 🧐 Assumptions

- The roadmap row names UC-F5-04 and FL-F5-02; BR-F5-01 to BR-F5-04, BR-F5-10, E-F5-03 and E-F5-04 are linked because UC-F5-04 lists them for the run.
- UC-F5-04 and FL-F5-02 are Proposed, so the ticket keeps their wording as it stands until the owner confirms them, and builds neither `--force` nor the `.git/hscaffold/<ID>/` location of the run state beyond what the row says.
- The start rule (BR-F5-08), the done check, the review and the verified assignee are other tickets, so the gate of this ticket checks the plan's approval and its paths and the tool, and the other gates are not built here.
- The row's "Done when" names "a stand-in AI tool" and a "three-wave plan"; the stand-in is the one of the contract suites of T5.02, taken as an assumption.
- The roadmap row names no technical page; the repository layout and REQ-T06-01, REQ-T06-04 and REQ-T06-05 are linked because they settle where the code sits and what T5.01, T5.03 and T5.04 give it.
- The ticket builds no screen and no front end, so TKT-21 does not apply.
- The command file is src/hscaffold/command/ticket/ticket.py, where T5.06 put it, and not src/hscaffold/command/ticket.py as the roadmap row says.
- T5.28 is open and also edits the README and the graph of src/hscaffold/module/ticket/. Both are mergeable files (TKT-16), so this ticket can work in its own worktree. No other file of this plan is held by T5.28.
- The two prompt templates sit beside their module, as the repository layout and T5.06 have it today. T5.28 plans to move all templates to a conf folder and to add a convention test for it: whichever ticket merges second has to move these two files and change the path constants of WorkerPrompt.
- The errors of the run have a family and a file of their own, so that T5.08, planned at the same time, shares no Python file with this ticket.
- BR-F5-02 says the command that loads a test comes from the language pack, but the pack interface has no such operation and T5.28 holds the pack files. The run uses the packs' own commands with a small table per pack id (pytest with --collect-only for Python, install then typecheck for TypeScript). The table should move into the packs in a later ticket.
- When a pack has no loading command, a tool is missing or the install fails, the tests are handed off without being loaded, and an event of PROGRESS.md says so: it is not the agent's fault.
- The paths an approved plan reads as existing are the Markdown links of its briefs. Paths in backticks are not checked, because a relative one would refuse a sound plan.
- Two tasks owning one file in one wave: ticket plan already moves the later task, and the approval gate already refuses and voids a plan edited by hand to share one. The run adds no third check, and tests both cases.
- A task runs at most twice, whether it failed, was refused or was blocked. UC-F5-04 says a task that fails twice stops the run and a blocked task is retried once.
- The partial work of a blocked task is put in the working tree before its retry, limited to its own files, so that it is not lost. The journal does not list the task as integrated until its retry succeeds.
- A blocked file is fixed only by a task already integrated. A file owned by no task or by a later one stops the run and names the file. The wider fix routing is T5.24.
- The integrator agent works in the main checkout, as BR-F5-04 allows. The engine checks that it ended done and that HEAD did not move. That it touched only the conflicting files rests on its prompt.
- An agent that commits is caught at its hand-off, when the HEAD of its worktree has moved. The engine does not see an agent's shell commands through the adapters, so a push is not caught here: refusing the call itself is the guard of T5.03 and REQ-T08-04.
- The limits use the LimitGate of T5.05 with its defaults (8 agents, 85 percent of CPU, 80 percent of memory), because harness.yaml has no orchestrator section yet. The credit check of T5.14 is not called, as the ticket does not name it.
- The progress report every two minutes is not printed by the run: TICKET.md puts it out of scope, and the source that reads the journal for it is still abstract. The run prints one line per wave. The sprint goal mentions the report on screen, so the person may want it added to this ticket or to a later one.
- The run stays on the branch and in the checkout it is started from. The shared work branch and a ticket's own worktree belong to the start rule (T5.11), and --force is not built.
- The run ends after the last wave with exit code 0. The done check that UC-F5-04 continues with is T5.08.
- The journal and the pending hand-offs stay where T5.03 and T5.04 already put them, in the Git directory under hscaffold/<ID>/. They are the state of the ticket and not temporary files.
- When the person approves a changed plan again, the journal adopts it and keeps the integrated tasks that did not change, as T5.04 provides.
- A worker or an integrator may run for 3600 seconds. No page settles it, and the 1800 seconds of T5.06 are for agents that only read.
- The placeholder answer of PlanApprovalGate is removed, since nothing calls it once the run exists.
- The README text of the container folder src/hscaffold/module/ belongs to no task (TKT-29).
- The relayed user request, to assign the three tickets and start planning, was addressed to the main session. Nothing was changed for it here.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | 8 of 12 |
| 2 | [K13](#k13) | 1 of 1 |
| 3 | [K14](#k14), [K15](#k15), [K16](#k16) | 3 of 3 |
| 4 | [K17](#k17), [K18](#k18) | 2 of 2 |
| 5 | [K19](#k19) | 1 of 1 |
| 6 | [K20](#k20) | 1 of 1 |
| 7 | [K21](#k21) | 1 of 1 |
| 8 | [K22](#k22), [K24](#k24) | 2 of 2 |
| 9 | [K23](#k23) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the errors of a ticket run | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K02](#k02) Shared helpers and the stand-in AI tool of the run's tests | 🧪 test-writer | none | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20) |
| 1 | [K03](#k03) Tests of the prompts of the workers and of the integrator | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K04](#k04) Tests of the loading of the tests a worker wrote | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K05](#k05) Tests of the gate of a run | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K06](#k06) Tests of one worker in its worktree | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K07](#k07) Tests of the integration of the hand-offs | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K08](#k08) Tests of one wave: parallel workers, retries and blocked tasks | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K09](#k09) Tests of a whole run: three waves end to end | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K10](#k10) Tests of a run that is refused, stopped or run again | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K11](#k11) Tests of the command hscaffold ticket run | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K12](#k12) Tests of the approval gate without its placeholder answer | 🧪 test-writer | none | [K22](#k22) |
| 2 | [K13](#k13) The errors of a ticket run | 🐍 implementer | [K01](#k01) | [K14](#k14), [K15](#k15), [K16](#k16), [K18](#k18) |
| 3 | [K14](#k14) The prompts of the workers and of the integrator | 🐍 implementer | [K03](#k03), [K13](#k13) | [K17](#k17), [K18](#k18) |
| 3 | [K15](#k15) The loading of the tests a worker wrote | 🐍 implementer | [K04](#k04), [K13](#k13) | [K17](#k17) |
| 3 | [K16](#k16) The gate of a run: approval, paths and tool | 🐍 implementer | [K02](#k02), [K05](#k05), [K13](#k13) | [K20](#k20) |
| 4 | [K17](#k17) One worker in its worktree | 🐍 implementer | [K02](#k02), [K06](#k06), [K14](#k14), [K15](#k15) | [K19](#k19) |
| 4 | [K18](#k18) The integration of the hand-offs | 🐍 implementer | [K02](#k02), [K07](#k07), [K13](#k13), [K14](#k14) | [K19](#k19) |
| 5 | [K19](#k19) One wave: parallel workers, retries and blocked tasks | 🐍 implementer | [K02](#k02), [K08](#k08), [K17](#k17), [K18](#k18) | [K20](#k20) |
| 6 | [K20](#k20) The whole run: gate, journal, waves and clean-up | 🐍 implementer | [K02](#k02), [K09](#k09), [K10](#k10), [K16](#k16), [K19](#k19) | [K21](#k21) |
| 7 | [K21](#k21) The command hscaffold ticket run calls the run | 🐍 implementer | [K11](#k11), [K20](#k20) | [K22](#k22), [K24](#k24) |
| 8 | [K22](#k22) Remove the placeholder answer of the approval gate | 🐍 implementer | [K12](#k12), [K21](#k21) | [K23](#k23) |
| 8 | [K24](#k24) README and graph of the command layer | 📝 doc-writer | [K21](#k21) | none |
| 9 | [K23](#k23) README and graph of the tickets module | 📝 doc-writer | [K22](#k22) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the errors of a ticket run"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Shared helpers and the stand-in AI tool of the run's tests"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the prompts of the workers and of the integrator"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the loading of the tests a worker wrote"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the gate of a run"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of one worker in its worktree"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the integration of the hand-offs"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of one wave: parallel workers, retries and blocked tasks"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of a whole run: three waves end to end"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of a run that is refused, stopped or run again"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests of the command hscaffold ticket run"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests of the approval gate without its placeholder answer"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The errors of a ticket run"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K14["K14 · 🐍 implementer<br/>The prompts of the workers and of the integrator"]:::implementer
    K15["K15 · 🐍 implementer<br/>The loading of the tests a worker wrote"]:::implementer
    K16["K16 · 🐍 implementer<br/>The gate of a run: approval, paths and tool"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K17["K17 · 🐍 implementer<br/>One worker in its worktree"]:::implementer
    K18["K18 · 🐍 implementer<br/>The integration of the hand-offs"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K19["K19 · 🐍 implementer<br/>One wave: parallel workers, retries and blocked tasks"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K20["K20 · 🐍 implementer<br/>The whole run: gate, journal, waves and clean-up"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K21["K21 · 🐍 implementer<br/>The command hscaffold ticket run calls the run"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K22["K22 · 🐍 implementer<br/>Remove the placeholder answer of the approval gate"]:::implementer
    K24["K24 · 📝 doc-writer<br/>README and graph of the command layer"]:::doc_writer
  end
  subgraph W9["Wave 9"]
    direction TB
    K23["K23 · 📝 doc-writer<br/>README and graph of the tickets module"]:::doc_writer
  end
  K01 --> K13
  K03 --> K14
  K13 --> K14
  K04 --> K15
  K13 --> K15
  K02 --> K16
  K05 --> K16
  K13 --> K16
  K02 --> K17
  K06 --> K17
  K14 --> K17
  K15 --> K17
  K02 --> K18
  K07 --> K18
  K13 --> K18
  K14 --> K18
  K02 --> K19
  K08 --> K19
  K17 --> K19
  K18 --> K19
  K02 --> K20
  K09 --> K20
  K10 --> K20
  K16 --> K20
  K19 --> K20
  K11 --> K21
  K20 --> K21
  K12 --> K22
  K21 --> K22
  K21 --> K24
  K22 --> K23
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the errors of a ticket run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/exception/test_ticket_run_errors.py`

**Done when:** `uv run pytest --collect-only -q tests/module/ticket/run/exception/test_ticket_run_errors.py` reports no error but the import of hscaffold.module.ticket.run.exception, which is not written yet.

**Brief:**

Write the tests of the error family of `hscaffold ticket run`, in one class `TestTicketRunErrors`, after the model of tests/module/ticket/exception/test_ticket_errors.py.

Cover: each of the three errors is a `SETicketRunError` and a `SETicketError`; each exits with `ExitCode.FAILURE`; the cause and the action given are kept; the package `__all__` is sorted and lists exactly the four names.

Specifications: the error flows of [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and the errors of [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md). Rules: AGENT.md, Exceptions and Tests. No `__init__.py` in tests.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/exception/ticket_run_errors.py. The package hscaffold.module.ticket.run.exception re-exports the four names through a sorted `__all__`.

- class SETicketRunError(SETicketError): base of the family. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
- class SETicketRunConflictUnresolved(SETicketRunError): the integrator agent did not resolve a conflict. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
- class SETicketRunPathMissing(SETicketRunError): a path the plan reads as existing is missing. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
- class SETicketRunTaskFailed(SETicketRunError): a task failed twice. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE

Each is built as every SEError, with (cause: str, action: str), read back as `.cause` and `.action`. SETicketError comes from hscaffold.module.ticket.exception, ExitCode from hscaffold.core.exception.enums.

### <a id="k02"></a>K02: Shared helpers and the stand-in AI tool of the run's tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/helpers.py`
- `tests/module/ticket/run/stand_in_worker.py`

**Done when:** `uv run python -c "import tests.module.ticket.run.helpers, tests.module.ticket.run.stand_in_worker"` exits 0, and `uv run ruff check tests/module/ticket/run` passes.

**Brief:**

Write what every test of the run shares: the helper functions and a stand-in AI tool that really starts a process, changes files in its working folder and answers as an agent. The other test tasks import both by the pinned interface.

Build the stand-in on `StandInAiToolAdapter` of tests/engine/orchestrator/run/agent/stand_in_ai_tool.py (its `_headless_command(executable, request, model)` returns `self._headless([executable, "-c", script, ...], request, request.prompt)`). It writes its scenario as a JSON file in `folder`, and its script, run by `sys.executable`, does this:
- reads the prompt on the standard input and finds the lines `Agent: <kind>` and `Task: <id>`. For `Agent: integrator` the scenario key is `integrator`, else the task id;
- takes the next step of that key, counting with one file per key in `folder`. When no step is left or given, the default step writes each file of the task with the text `# <id>` and a line end, and answers `{"status": "done"}`;
- appends one JSON line to a log file in `folder` at its start and at its end, sleeps `sleep-s` between the two, writes the files of `write` below its working folder, writes the files of `checkout` below the main checkout, runs `git add -A` and `git commit` when `commit` is true, then prints `answer` as JSON.

Use `encoding="utf-8"` everywhere and paths that work with spaces and accents on Windows, macOS and Linux. The git calls of the helpers go through `subprocess.run`, as tests/core/git/sample_repository.py does.

Specifications: the stand-in AI tool of [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) acceptance criterion 1, the hand-off fields of [E-F5-04](docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md). Rules: AGENT.md, Tests (no unittest.mock, one class per file).

Interface (the tests and the code meet on it): Module tests/module/ticket/run/helpers.py:
- TICKET: str = "T1.01"
- def a_task(task_id: str, agent: str = "implementer", depends_on: Optional[List[str]] = None, files: Optional[List[str]] = None, brief: str = "", interface: str = "") -> PlanTask: files default to ["src/&lt;id in lower case>.py"], brief to "Do the work of &lt;id>.", done_when to "The work of &lt;id> is done."
- def a_config(languages: Optional[List[str]] = None) -> HarnessConfig: no language by default, tickets module on, ai-tools [claude-code, project]
- def a_limit(max_agents: int = 8) -> LimitGate: a gate on a MachineMeter whose readers give 10 percent of CPU and little memory, so the real machine never makes a test wait
- def write_approved_plan(root: Path, tasks: List[PlanTask], approved: bool = True) -> TicketPlanFile: writes harness.yaml (same content as a_config()) and docs/tickets/T1.01/PLAN.md with TicketPlanFile.write, then the approved status line when approved
- def git(root: Path, *arguments: str) -> str: runs git in root and returns its output, stripped
- def worktrees(root: Path) -> List[str]: the `worktree` lines of `git worktree list --porcelain`

Module tests/module/ticket/run/stand_in_worker.py:
- class StandInWorkerAdapter(StandInAiToolAdapter)
  - def __init__(self, folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None) -> None; folder is outside the checkout
  - requests: List[AgentRequest]: every request it was asked to run, in order
  - def runs(self) -> List[Dict[str, JsonValue]]: the log lines in order, each {"event": "start" or "end", "task": str, "agent": str, "folder": str}; empty when nothing ran
  - the keys of a step, all optional: "write" {relative path: text}, "checkout" {relative path: text}, "answer" {"status": "done" | "blocked" | "failed", "blocked-by": ["&lt;path>: &lt;change>"], "assumptions": [str], "problem": str}, "commit" bool, "sleep-s" number. The answer defaults to {"status": "done"}

### <a id="k03"></a>K03: Tests of the prompts of the workers and of the integrator

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/prompt/test_prompt.py`

**Done when:** `uv run pytest --collect-only -q tests/module/ticket/run/prompt/test_prompt.py` reports no error but the import of hscaffold.module.ticket.run.prompt.prompt, which is not written yet.

**Brief:**

Write `TestWorkerPrompt`, the tests of the prompt each worker agent of a run gets, and of the integrator's.

Cover: the first three lines name the agent, the ticket and the task; the brief, the done-when, every file and the interface are in the worker's prompt; an empty interface and an empty instruction both read `none`; an instruction is in the prompt; the worker is told not to commit, merge, rebase, stash, reset or push, to change only its files, and to answer `blocked` with `blocked-by` for a wrong file of another task; a brief that holds `{{title}}` is kept as it is and not expanded; the integrator's prompt names the patch, each conflicting file and its owner, and the same ban on Git actions.

Build the tasks directly with `PlanTask(...)` of hscaffold.model.engine.orchestrator.run.graph.task.task.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (AI involvement, alternative flow 2, error flow 3), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [E-F5-04](docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md). Rules: AGENT.md, Tests.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/prompt/prompt.py:

class WorkerPrompt
- WORKER_FILE: ClassVar[str] = "template/worker.md"
- INTEGRATOR_FILE: ClassVar[str] = "template/integrator.md"
- NONE: ClassVar[str] = "none"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def worker(self, ticket_id: str, task: PlanTask, instruction: str = "") -> str
- def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str: patch is the path of the patch that does not apply, owners maps each conflicting path to the id of the task that owns it

The first three lines of both texts are exactly `Agent: <task.agent>` (`Agent: integrator` for the integrator), `Ticket: <ticket_id>` and `Task: <task.id>`. Both ask for one JSON object with the keys `status` (done, blocked or failed), `blocked-by` (a list of `<path>: <change>`), `assumptions` (a list) and `problem` (why it failed). The templates are beside the module and filled with TemplateRenderer().fill(path, values) of hscaffold.engine.managed.file.template.template, which raises SETemplateVariableMissing when a placeholder has no value.

### <a id="k04"></a>K04: Tests of the loading of the tests a worker wrote

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/load/test_load.py`
- `tests/module/ticket/run/load/stand_in_pack_set.py`

**Done when:** `uv run pytest --collect-only -q tests/module/ticket/run/load/test_load.py` reports no error but the import of hscaffold.module.ticket.run.load.load, which is not written yet.

**Brief:**

Write `TestTicketTestLoad`, the tests of the check that the tests a test-writer wrote load before their hand-off, and the helper class `StandInPackSet` in its own file.

`StandInPackSet(PackSet)` (PackSet is in src/hscaffold/module/setup/generation/pack/set.py) overrides `packs(config)` to give a subclass of `PythonPack` whose `TOOLCHAINS` run `(sys.executable, "-m", "pytest")` as the command `test`, so that no test calls uv or the network. One class per file: define the pack subclass with `type(...)` inside a method, or give the set ready-made packs by its constructor.

Cover `check`, on files written in tmp_path: a test file that loads gives an empty text; one that imports a module the interface names, and that is not written, gives an empty text; one that imports a module the interface does not name gives a text that names it; a syntax error gives a text; a file that holds no test is accepted; only the task's own files are loaded; with no language configured nothing runs and nothing is reported; a pack with no loading command, and a command that cannot start, give an empty text and one entry in `skipped`.

Cover `problem` on fixed outputs, for python and typescript: every error is an import the interface names; one error is not; an unknown name imported from a known module; TypeScript errors in files of other tasks are ignored; an output with no error line gives a text.

Specifications: [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md) (statement, examples and Configurable), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) acceptance criterion 4. Rules: AGENT.md, Tests (a coroutine runs through `asyncio.run`).

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/load/load.py:

class TicketTestLoad
- COMMANDS: ClassVar[Dict[str, Tuple[str, ...]]] = {"python": ("test",), "typescript": ("install", "typecheck")}: by pack id, the names of the commands of the pack's toolchain that load tests, in order
- ARGUMENTS: ClassVar[Dict[str, Tuple[str, ...]]] = {"python": ("--collect-only", "-q")}: by pack id, the arguments added to the last command, followed by the test files; a pack with no entry gets neither
- NO_TESTS_CODES: ClassVar[Dict[str, int]] = {"python": 5}: by pack id, the exit code that means the files loaded and hold no test
- def __init__(self, config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- skipped: Dict[str, str]: by task id, one sentence saying why its tests were not loaded; empty at first
- def problem(self, pack_id: str, output: str, files: List[str], interface: str) -> str: judges the output of a loading command that failed. An empty text when its only errors are imports the interface names, else a text that quotes the errors. python: an error line is a line starting with `E` whose text is an exception; the expected ones are `No module named 'x.y'` with x.y, or x/y, in the interface, and `cannot import name 'N' from 'x.y'` with N in the interface. typescript: an error line is `<path>(<line>,<column>): error TS<n>: <message>` of one of the files; the expected ones are `Cannot find module 'x'` and `has no exported member 'N'` with x (its leading dots and slashes removed) or N in the interface; errors of other files alone give an empty text. No error line at all gives a text with the last lines of the output
- async def check(self, folder: Path, task: PlanTask) -> str: loads the files of the task that exist in folder, per language pack of the configuration, by the pack's extensions. An empty text when they load, when the only errors are expected, or when the loading is skipped, else the problem

PackSet is hscaffold.module.setup.generation.pack.set.PackSet: packs(config) -> List[LanguagePack], toolchain(config, pack) -> str, folders(config, pack) -> List[str]. A command runs as FixedCommandFactory(argv, cwd).create() of hscaffold.engine.orchestrator.run.command.factory.factory, executed, then its `result.exit_code` and `result.output`. SEFixedCommandUnstartable (hscaffold.engine.orchestrator.run.command.exception) and an `install` that fails both end as an entry of `skipped`.

### <a id="k05"></a>K05: Tests of the gate of a run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/gate/test_gate.py`

**Done when:** `uv run pytest --collect-only -q tests/module/ticket/run/gate/test_gate.py` reports no error but the imports of hscaffold.module.ticket.run and of tests.module.ticket.run.helpers, which are not written yet.

**Brief:**

Write `TestTicketRunGate`, the tests of the gate that a run meets before any agent starts.

Cover: an approved plan with its paths and its tool gives the adapter; a plan not approved raises `SETicketPlanNotApproved`, and no file is changed; a missing plan raises `SETicketPlanMissing`; an approved plan edited so that two tasks of one wave own one file is refused, and the adapter ran nothing; a brief that links a page that is not in the tree raises `SETicketRunPathMissing`, whose text names the task and the path; a linked page that another task creates, one written relative to the ticket's folder, one with a fragment and a web address all pass; a tool that is not installed, and one with no headless mode, raise `SETicketToolMissing`; each refusal names the step that fails.

Use the helpers of the pinned interface (tests/module/ticket/run/helpers.py, written by K02) and `StandInAiToolAdapter` of tests/engine/orchestrator/run/agent/stand_in_ai_tool.py, whose constructor takes `executable` and `with_headless`.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (preconditions, main flow step 2, error flow 1), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md). TICKET.md criteria 3 and 6. Rules: AGENT.md, Tests.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/gate/gate.py:

class TicketRunGate(TicketFlow), TicketFlow being hscaffold.module.ticket.flow.TicketFlow
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None
- def missing_paths(self, ticket_id: str, tasks: List[PlanTask]) -> List[str]: one text `<task id>: <path>` per Markdown link of a brief whose target is in the tree neither from the project root nor from the ticket's folder, and that is not a file, nor below a folder, of any task's `files`. Web addresses, mailto links and bare fragments are left out, and a fragment is removed from a target
- async def check(self, ticket_id: str) -> AiToolAdapter: in order, PlanApprovalGate.check, the paths, the tool. Returns the adapter that runs the agents: the one given, else TicketAgent(root).adapter_for(config)

check raises what PlanApprovalGate.check raises (SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketPlanMissing, SETicketPlanNotApproved, SETicketPlanStale, SETicketPlanUnreadable, of hscaffold.module.ticket.exception), SETicketRunPathMissing (hscaffold.module.ticket.run.exception), and SETicketToolMissing (hscaffold.module.ticket.exception) when no tool is configured, or when `await adapter.check_available()` gives `installed` or `headless` false.

Helpers of the tests, in tests/module/ticket/run/helpers.py: TICKET = "T1.01"; a_task(task_id, agent="implementer", depends_on=None, files=None, brief="", interface="") -> PlanTask; write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, which writes harness.yaml and docs/tickets/T1.01/PLAN.md.

### <a id="k06"></a>K06: Tests of one worker in its worktree

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/worker/test_worker.py`
- `tests/module/ticket/run/worker/factory/test_factory.py`

**Done when:** `uv run pytest --collect-only -q tests/module/ticket/run/worker` reports no error but the imports of hscaffold.module.ticket.run and of the two helper modules of K02, which are not written yet.

**Brief:**

Write `TestTaskWorker` and `TestTaskWorkerFactory`: one worker agent, run in its own worktree, that ends with a hand-off or with a problem.

Use the sample Git repository of tests/core/git/sample_repository.py (`SampleRepository().create(tmp_path)`, whose path holds spaces and accents) and the stand-in AI tool of the pinned interface, written by K02.

Cover: the agent runs in a folder beside the checkout, never in it; the hand-off holds only the task's changes and the checkout is unchanged; the worktree starts with the uncommitted work of the checkout; an instruction reaches the prompt; each of the four agent kinds runs on its tier (parametrised: test-writer, implementer and frontend-implementer on mid, doc-writer on light), read from `requests`; a `blocked` answer gives a blocked hand-off with its entries, and one with no entry a problem; a `failed` answer, an unreadable answer and an agent that commits give a problem and no hand-off; a test-writer whose tests do not load gives a problem and leaves no pending hand-off, and an implementer's files are not loaded; after `execute()` no worktree is left, in every case, also when the run raises; `close()` is safe when `initialize()` never ran.

For the loading, subclass `TicketTestLoad` in the test to return a fixed text from `check`.

Specifications: [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [E-F5-04](docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md), [REQ-T06-04](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md). TICKET.md criteria 2, 5 and 7. Rules: AGENT.md, Tests.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/worker/worker.py:

class TaskWorker(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable
- TIMEOUT_S: ClassVar[int] = 3600
- TESTS_AGENT: ClassVar[str] = "test-writer"
- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = "", logger: Optional[Logger] = None) -> None
- worktree: Optional[Worktree]: None until initialize() creates it
- handoff: Optional[Handoff]: the saved hand-off, of status done or blocked, None otherwise
- problem: str: why there is no hand-off, empty when there is one
- async def initialize(self) -> None: creates the worktree with WorktreeFolder(root, ticket_id).create(task.id)
- async def run(self) -> None: runs the agent in the worktree, saves its hand-off with HandoffFile(root, ticket_id).save, then loads the tests of a TESTS_AGENT task that is done. Tests that do not load remove the hand-off again and become the problem
- async def close(self) -> None: removes the worktree; safe when there is none

An SEAgentRunError, a `failed` answer, an SEHandoffCommittedError and an SEInvalidHandoffException become `problem` and are not raised. An SEGitError is raised.

Module src/hscaffold/module/ticket/run/worker/factory/factory.py:

class TaskWorkerFactory(RunnableFactory[TaskWorker])
- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = "", logger: Optional[Logger] = None) -> None
- def create(self) -> TaskWorker

Used: TicketTestLoad of hscaffold.module.ticket.run.load.load, built with (config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None), with `skipped: Dict[str, str]` and `async def check(self, folder: Path, task: PlanTask) -> str` (empty when the tests load); WorkerPrompt of hscaffold.module.ticket.run.prompt.prompt, with `def worker(self, ticket_id: str, task: PlanTask, instruction: str = "") -> str`, whose text starts with the lines `Agent: <agent>`, `Ticket: <ticket>` and `Task: <id>`.

Helpers of the tests: tests/module/ticket/run/helpers.py with TICKET = "T1.01", a_task(task_id, agent="implementer", depends_on=None, files=None, brief="", interface="") -> PlanTask, a_config(languages=None) -> HarnessConfig, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({"event", "task", "agent", "folder"}). A step may hold "write" {path: text}, "checkout" {path: text}, "answer" {"status", "blocked-by", "assumptions", "problem"}, "commit" bool and "sleep-s" number. With no step, each file of the task is written and the answer is done.

### <a id="k07"></a>K07: Tests of the integration of the hand-offs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/integration/test_integration.py`

**Done when:** `uv run pytest --collect-only -q tests/module/ticket/run/integration/test_integration.py` reports no error but the imports of hscaffold.module.ticket.run and of the two helper modules of K02, which are not written yet.

**Brief:**

Write `TestTicketIntegration`: the patches of a wave integrated into the main checkout in task order, recorded in the journal, with the integrator agent called on a conflict.

Make the hand-offs with the engine itself, on the sample repository of tests/core/git/sample_repository.py: `WorktreeFolder(root, TICKET).create(id)`, write files in the worktree, `HandoffFile(root, TICKET).save(worktree, HandoffStatus.DONE)`, `WorktreeFolder.remove`. Begin the journal with `JournalRecorder(root / ".git", TICKET).begin(own_files, [task.model_dump(mode="json", by_alias=True) for task in tasks])`, then `task_started` and `task_ended(id, JournalTaskState.HANDED_OFF, handoff.patch)`.

Cover: two hand-offs end in the working tree, nothing is staged and HEAD has not moved; both are `integrated` in the journal and their pending files are gone; a patch that touches a file of no task, or of another task, is returned as refused with its files, is not applied, is not recorded, and its pending files are removed, while the next one is integrated; a new file beside an owned file is applied, added to the journal's `own_files` and to `ownership`, and logged as an event; a task whose journal state is `blocked` is applied and stays `blocked`; on a conflict (change the checkout after the worktree was made) the integrator agent runs in the main checkout, then the task and the ones after it are recorded; an integrator that answers `failed`, or that commits, raises `SETicketRunConflictUnresolved` and the tasks integrated before are kept; an empty list does nothing.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (step 7, alternative flow 3, error flows 2 and 3), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [E-F5-04](docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md). TICKET.md criteria 1 and 4. Rules: AGENT.md, Tests.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/integration/integration.py:

class TicketIntegration
- TIMEOUT_S: ClassVar[int] = 3600
- APPENDED_EVENT: ClassVar[str] = "{task} added {path}, appended to its files"
- CONFLICT_EVENT: ClassVar[str] = "{task} conflicted on {paths}, resolved by the integrator"
- def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: tasks are all the tasks of the plan
- ownership: Dict[str, List[str]]: the files of each task id, growing with the appended ones
- async def integrate(self, task_ids: List[str]) -> Dict[str, List[str]]: integrates the pending hand-offs in the order given and returns each refused task id with its files outside its task, whose pending hand-off it removes. Records as integrated only the tasks the journal holds as handed off. Raises SETicketRunConflictUnresolved (hscaffold.module.ticket.run.exception) when the integrator does not end `done` or moves HEAD

Used: HandoffFile(root, ticket_id).integrate(tasks: List[str], ownership: Dict[str, List[str]]) -> IntegrationResult with integrated, refused, appended, conflict_task, conflict_owners and pending; JournalRecorder of hscaffold.engine.orchestrator.run.journal.journal with journal(), save(journal) and task_integrated(task_id); TicketProgressFile(folder: Path) of hscaffold.module.ticket.progress.progress with add_event(text) and events(); WorkerPrompt of hscaffold.module.ticket.run.prompt.prompt, with `def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str`, whose first line is `Agent: integrator`.

Helpers of the tests: tests/module/ticket/run/helpers.py with TICKET = "T1.01", a_task(task_id, agent="implementer", depends_on=None, files=None, brief="", interface="") -> PlanTask, git(root, *arguments) -> str; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None) and `runs() -> List[Dict[str, JsonValue]]`. The steps of the integrator are under the key "integrator". A step may hold "write" {path: text}, "checkout" {path: text}, "answer" {"status", "blocked-by", "assumptions", "problem"}, "commit" bool and "sleep-s" number.

### <a id="k08"></a>K08: Tests of one wave: parallel workers, retries and blocked tasks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/wave/test_wave.py`
- `tests/module/ticket/run/wave/test_retry.py`

**Done when:** `uv run pytest --collect-only -q tests/module/ticket/run/wave` reports no error but the imports of hscaffold.module.ticket.run and of the two helper modules of K02, which are not written yet.

**Brief:**

Write the tests of one wave of a run: `TestTicketWave` in test_wave.py and `TestTicketWaveRetry` in test_retry.py. They use the sample repository of tests/core/git/sample_repository.py, the stand-in AI tool and the helpers of the pinned interface (written by K02), and a journal begun with `JournalRecorder(root / ".git", TICKET).begin(own_files, [task.model_dump(mode="json", by_alias=True) for task in tasks])`.

test_wave.py: the tasks of a wave overlap in time (give them "sleep-s" and read the order of `runs()`); with `a_limit(1)` no two ever overlap; every task is integrated in the journal and its files are in the checkout, uncommitted; a hand-off left `handed-off` by a killed run is integrated with no agent run; a task the journal says is handed off and whose pending files are gone is run again; the assumptions of a hand-off reach `PROGRESS.md`; a loading that was skipped is logged as an event; no worktree is left.

test_retry.py: a task that fails once is run again with the problem in its prompt and is integrated; one that fails twice raises `SETicketRunTaskFailed`, whose text names the task and why, and the other tasks of the wave stay integrated; a patch that touches a file outside its task goes back to its task with the files named, and a second refusal stops the run; a blocked task sends each file to its owner, whose fix is integrated, then runs once more and is integrated; what the blocked task had already written is kept; a file no integrated task owns, and a task blocked twice, stop the run with the file named; no task runs more than `ATTEMPTS_MAX` times.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (steps 5 to 7, alternative flow 2, error flows 2 and 4), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [REQ-T06-01](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md), [REQ-T06-05](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md). TICKET.md criteria 1, 4 and 7. Rules: AGENT.md, Tests.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/wave/wave.py:

class TicketWave
- ATTEMPTS_MAX: ClassVar[int] = 2
- POLL_INTERVAL_S: ClassVar[float] = 1.0
- RETRY_EVENT: ClassVar[str] = "{task} is run again: {problem}"
- FIX_EVENT: ClassVar[str] = "{owner} fixed {path} for {task}"
- def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, logger: Optional[Logger] = None) -> None: tasks are all the tasks of the plan
- async def complete(self, wave: List[PlanTask]) -> None: runs the tasks of one wave at once, within the limits, until each is integrated. Raises SETicketRunTaskFailed (hscaffold.module.ticket.run.exception) when a task failed, was refused or was blocked ATTEMPTS_MAX times, or is blocked by a file that no integrated task owns, once the other hand-offs of the wave are integrated

Used:
- TaskWorkerFactory(root, ticket_id, task, adapter, load, instruction="").create() -> TaskWorker of hscaffold.module.ticket.run.worker.factory.factory; after `await worker.execute()`, `worker.handoff: Optional[Handoff]` (status done or blocked) and `worker.problem: str`
- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration, with `ownership: Dict[str, List[str]]` and `async def integrate(self, task_ids: List[str]) -> Dict[str, List[str]]`, which returns the refused tasks with their files outside the task, removes their pending hand-offs and records as integrated the tasks the journal holds as handed off
- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load, with `skipped: Dict[str, str]` by task id and `async def check(self, folder: Path, task: PlanTask) -> str`
- JournalRecorder(git_dir, ticket) with journal(), begin, task_started, task_ended and task_integrated; LimitGate with may_start(running_agents: int) -> bool; TicketProgressFile(folder) with add_event, add_assumptions, events and assumptions

Helpers of the tests: tests/module/ticket/run/helpers.py with TICKET = "T1.01", a_task(task_id, agent="implementer", depends_on=None, files=None, brief="", interface="") -> PlanTask, a_config(languages=None) -> HarnessConfig, a_limit(max_agents=8) -> LimitGate, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({"event": "start" or "end", "task", "agent", "folder"}). Each run of a task takes its next step: "write" {path: text}, "checkout" {path: text}, "answer" {"status", "blocked-by": ["&lt;path>: &lt;change>"], "assumptions", "problem"}, "commit" bool, "sleep-s" number. With no step left, each file of the task is written and the answer is done.

### <a id="k09"></a>K09: Tests of a whole run: three waves end to end

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/run/test_waves.py`
- `tests/module/ticket/run/factory/test_factory.py`

**Done when:** `uv run pytest --collect-only -q tests/module/ticket/run/run/test_waves.py tests/module/ticket/run/factory/test_factory.py` reports no error but the imports of hscaffold.module.ticket.run and of the two helper modules of K02, which are not written yet.

**Brief:**

Write `TestTicketRunWaves` and `TestTicketRunFactory`: an approved plan run from its first wave to its last, with the stand-in AI tool and the helpers of the pinned interface (written by K02), on the sample repository of tests/core/git/sample_repository.py.

The sample plan has three waves: K01 test-writer, K02 implementer after K01, K03 doc-writer after K02.

Cover: the run ends with exit code 0, every file of the plan in the working tree, nothing staged, no new commit, and every task `integrated` in the journal of `.git`; the test-writer ended before the implementer started, read from `runs()`; two tasks that share a file, arranged by `PlanArrangement().arrange(tasks)` before the plan is written, never overlap; each agent's request is on the tier of its kind (`requests`: mid, mid, light); the journal's `own_files` start with the ticket's folder and hold the files of the plan; `PROGRESS.md` has one `Wave <n>: <done> of <total> done` event per wave; a later wave's worker sees the files of the wave before; `PLAN.md` is unchanged byte for byte; no worktree and no `*.patch` file is left beside the checkout or in the pending folder. For the factory: `create()` gives a new `TicketRun` each time, with the arguments given.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (main flow, acceptance criteria 1, 2 and 6), [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md) step 2, [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md). TICKET.md criteria 1, 2, 3, 5 and 7. Rules: AGENT.md, Tests.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/run.py:

class TicketRun(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable
- RESUMED_EVENT: ClassVar[str] = "Resumed: {done} of {total} tasks integrated"
- WAVE_EVENT: ClassVar[str] = "Wave {number}: {done} of {total} done"
- DONE_LINE: ClassVar[str] = "Every task of {ticket} is integrated. Its files are in the working tree, uncommitted."
- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None: the adapter of the configuration, a TicketTestLoad of the configuration and LimitGate(MachineMeter()) when None
- exit_code: ExitCode: ExitCode.FAILURE until run() has ended, then ExitCode.SUCCESS
- async def initialize(self) -> None: the gate, the journal, then the removal of the worktrees a killed run left
- async def run(self) -> None: the waves with work left, in order
- async def close(self) -> None: removes every worktree of the ticket; does nothing when the gate did not pass

Module src/hscaffold/module/ticket/run/factory/factory.py:

class TicketRunFactory(RunnableFactory[TicketRun])
- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None
- def create(self) -> TicketRun

`await TicketRunFactory(...).create().execute()` runs the three steps and always closes. The journal is JournalRecorder(&lt;common Git directory>, ticket_id) of hscaffold.engine.orchestrator.run.journal.journal, in hscaffold/&lt;ID>/state.json of the Git directory.

It raises what the gate raises (SETicketPlanNotApproved and the other errors of hscaffold.module.ticket.exception, SETicketRunPathMissing), and SETicketRunTaskFailed and SETicketRunConflictUnresolved of hscaffold.module.ticket.run.exception.

Used:
- TicketRunGate(root, console=None, adapter=None) of hscaffold.module.ticket.run.gate.gate, with `async def check(self, ticket_id: str) -> AiToolAdapter`
- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration
- TicketWave(root, ticket_id, tasks, adapter, recorder, integration, progress, load, limit) of hscaffold.module.ticket.run.wave.wave, with `async def complete(self, wave: List[PlanTask]) -> None`
- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load

Helpers of the tests: tests/module/ticket/run/helpers.py with TICKET = "T1.01", a_task(task_id, agent="implementer", depends_on=None, files=None, brief="", interface="") -> PlanTask, a_limit(max_agents=8) -> LimitGate, write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({"event": "start" or "end", "task", "agent", "folder"}). A step may hold "write", "checkout", "answer", "commit" and "sleep-s". With no step, each file of the task is written and the answer is done.

### <a id="k10"></a>K10: Tests of a run that is refused, stopped or run again

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/run/test_refusal.py`
- `tests/module/ticket/run/run/test_resume.py`

**Done when:** `uv run pytest --collect-only -q tests/module/ticket/run/run/test_refusal.py tests/module/ticket/run/run/test_resume.py` reports no error but the imports of hscaffold.module.ticket.run and of the two helper modules of K02, which are not written yet.

**Brief:**

Write `TestTicketRunRefusal` and `TestTicketRunResume`, with the stand-in AI tool and the helpers of the pinned interface (written by K02), on the sample repository of tests/core/git/sample_repository.py.

test_refusal.py: a plan not approved raises `SETicketPlanNotApproved`, no agent ran, no journal and no file was written; the same in a folder that is no Git repository, where closing is safe; a missing path of the plan raises `SETicketRunPathMissing` before any agent; a task that fails twice raises `SETicketRunTaskFailed`, keeps the files and the journal of the waves before it, starts no later wave, keeps `exit_code` at `ExitCode.FAILURE` and leaves no worktree.

test_resume.py: a second run of a finished ticket starts no agent, changes no file of the checkout (compare a snapshot of every file outside `.git`) and exits 0; after a stop in wave 2, the next run does not run wave 1 again, adds one `Resumed` event and ends with every task integrated; a worktree left by a killed run (made with `WorktreeFolder(root, TICKET).create("K02")`) is removed; a plan changed and approved again keeps the integrated tasks that did not change and runs the others; the files of the first run stay in the journal's `own_files`.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (postconditions, alternative flow 1, error flows 1, 4 and 6), [REQ-T06-05](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md). TICKET.md criteria 6, 7 and 8. Rules: AGENT.md, Tests.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/run.py:

class TicketRun(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable
- RESUMED_EVENT: ClassVar[str] = "Resumed: {done} of {total} tasks integrated"
- WAVE_EVENT: ClassVar[str] = "Wave {number}: {done} of {total} done"
- DONE_LINE: ClassVar[str] = "Every task of {ticket} is integrated. Its files are in the working tree, uncommitted."
- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None: the adapter of the configuration, a TicketTestLoad of the configuration and LimitGate(MachineMeter()) when None
- exit_code: ExitCode: ExitCode.FAILURE until run() has ended, then ExitCode.SUCCESS
- async def initialize(self) -> None: the gate, the journal, then the removal of the worktrees a killed run left
- async def run(self) -> None: the waves with work left, in order
- async def close(self) -> None: removes every worktree of the ticket; does nothing when the gate did not pass

Module src/hscaffold/module/ticket/run/factory/factory.py:

class TicketRunFactory(RunnableFactory[TicketRun])
- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None
- def create(self) -> TicketRun

`await TicketRunFactory(...).create().execute()` runs the three steps and always closes. The journal is JournalRecorder(&lt;common Git directory>, ticket_id) of hscaffold.engine.orchestrator.run.journal.journal, in hscaffold/&lt;ID>/state.json of the Git directory.

It raises what the gate raises (SETicketPlanNotApproved and the other errors of hscaffold.module.ticket.exception, SETicketRunPathMissing), and SETicketRunTaskFailed and SETicketRunConflictUnresolved of hscaffold.module.ticket.run.exception.

Used:
- TicketRunGate(root, console=None, adapter=None) of hscaffold.module.ticket.run.gate.gate, with `async def check(self, ticket_id: str) -> AiToolAdapter`
- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration
- TicketWave(root, ticket_id, tasks, adapter, recorder, integration, progress, load, limit) of hscaffold.module.ticket.run.wave.wave, with `async def complete(self, wave: List[PlanTask]) -> None`
- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load

Helpers of the tests: tests/module/ticket/run/helpers.py with TICKET = "T1.01", a_task(task_id, agent="implementer", depends_on=None, files=None, brief="", interface="") -> PlanTask, a_limit(max_agents=8) -> LimitGate, write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({"event": "start" or "end", "task", "agent", "folder"}). A step may hold "write", "checkout", "answer", "commit" and "sleep-s". With no step, each file of the task is written and the answer is done.

### <a id="k11"></a>K11: Tests of the command hscaffold ticket run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/command/ticket/test_run.py`

**Done when:** `uv run pytest --collect-only -q tests/command/ticket/test_run.py` collects the tests with no error. The test of the approved plan fails until K21 is done.

**Brief:**

Write `TestTicketRunCommand` in a new file: `hscaffold ticket run <ID>` called through the application, with the fixtures `project`, `invoke` and `snapshot` of tests/command/ticket/conftest.py, which you do not change.

That conftest puts a stand-in `claude` on the PATH, a script that answers the prompts of the ticket-writer and of the planner only. In your file, replace `stand_in.py` in the folder the fixture `stand_in_claude` gives by a script that answers `--version` as before, and for any other call reads the prompt, finds the line `Task: <id>`, writes the file of that task in its current folder and prints `{"result": "{\"status\": \"done\"}", "is_error": false}`. Write `harness.yaml` again with `languages: []` so that no test tool is called, make the project a Git repository with one commit, write the plan with `TicketPlanFile(...).write` and approve it on its first line. Set `MachineMeter.read` with pytest's `monkeypatch` to a low reading, so that a busy machine never makes the test wait.

Cover: an approved plan of two waves exits 0, its files are in the working tree and `git log` shows no new commit; a second call exits 0 and changes no file outside `.git`; a plan not approved exits 1 with `SETicketPlanNotApproved` and creates nothing; a ticket with no plan exits 1.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [repository layout](docs/specs/03-technical/repository-layout.md). TICKET.md criteria 1, 6 and 8. Rules: AGENT.md, Tests.

Interface (the tests and the code meet on it): Module src/hscaffold/command/ticket/ticket.py, class TicketCommand(LifecycleCommand), unchanged but for the body of one method:
- def run_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar="ID", help=TicketCommand.ID_HELP)]) -> None: builds the run with TicketRunFactory(self._roots().project, ticket_id).create(), executes it with asyncio.run(run.execute()), then leaves with self._leave(ctx, run.exit_code)

Used: class TicketRunFactory(RunnableFactory[TicketRun]) of hscaffold.module.ticket.run.factory.factory, `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None` and `def create(self) -> TicketRun`; class TicketRun(AsyncRunnable) of hscaffold.module.ticket.run.run with `exit_code: ExitCode`, FAILURE until the run has ended and SUCCESS then. A refusal is raised as an SETicketError of hscaffold.module.ticket.exception, with its exit code.

### <a id="k12"></a>K12: Tests of the approval gate without its placeholder answer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/approval/test_gate.py`

**Done when:** `uv run pytest tests/module/ticket/plan/approval/test_gate.py` collects with no error, and only the new test fails until K22 is done.

**Brief:**

`PlanApprovalGate.answer` and its constant `NOT_BUILT` said that running a plan was not built yet. T5.07 builds the run, so both go.

In tests/module/ticket/plan/approval/test_gate.py, remove `test_answering_for_an_approved_plan_fails_and_says_nothing_was_built`, and add one test that the gate has neither `answer` nor `NOT_BUILT`. Remove the imports and the helper code nothing uses any more (`ExitCode`, and the stream of `_gate` if it is no longer read). Change no other test: `check` stays as it is.

Specifications: [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) step 2. Rules: AGENT.md, Tests.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/plan/approval/gate.py, class PlanApprovalGate(TicketFlow):
- APPROVED_EVENT: ClassVar[str], DIGEST_MARK: ClassVar[str] and VOID_EVENT: ClassVar[str], unchanged
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None, unchanged
- def check(self, ticket_id: str) -> None, unchanged
- removed: NOT_BUILT and answer(ticket_id)

### <a id="k13"></a>K13: The errors of a ticket run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K14](#k14), [K15](#k15), [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/__init__.py`
- `src/hscaffold/module/ticket/run/exception/__init__.py`
- `src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`

**Done when:** `uv run pytest tests/module/ticket/run/exception -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.

**Brief:**

Create the package of the run and its error family, after the model of src/hscaffold/module/ticket/exception/ticket_errors.py and its `__init__.py`.

The family has a file of its own in the run's folder, and src/hscaffold/module/ticket/exception/ stays untouched, so that T5.08, which works beside this ticket, shares no Python file with it. `src/hscaffold/module/ticket/run/__init__.py` is empty. The base class comes first in the grouped file, the others sorted by name, each with its docstring (`Raised when ...`) and its `Attributes:`.

Specifications: the error flows of [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), the errors of [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), the [repository layout](docs/specs/03-technical/repository-layout.md). Rules: AGENT.md, Exceptions.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/exception/ticket_run_errors.py. The package hscaffold.module.ticket.run.exception re-exports the four names through a sorted `__all__`.

- class SETicketRunError(SETicketError): base of the family. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
- class SETicketRunConflictUnresolved(SETicketRunError): the integrator agent did not resolve a conflict. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
- class SETicketRunPathMissing(SETicketRunError): a path the plan reads as existing is missing. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
- class SETicketRunTaskFailed(SETicketRunError): a task failed twice. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE

Each is built as every SEError, with (cause: str, action: str), read back as `.cause` and `.action`. SETicketError comes from hscaffold.module.ticket.exception, ExitCode from hscaffold.core.exception.enums.

### <a id="k14"></a>K14: The prompts of the workers and of the integrator

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K13](#k13) | [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/prompt/__init__.py`
- `src/hscaffold/module/ticket/run/prompt/prompt.py`
- `src/hscaffold/module/ticket/run/prompt/template/worker.md`
- `src/hscaffold/module/ticket/run/prompt/template/integrator.md`

**Done when:** `uv run pytest tests/module/ticket/run/prompt -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.

**Brief:**

Write `WorkerPrompt` and its two templates, found beside the module as src/hscaffold/module/ticket/plan/planning.py finds its own (`Path(__file__).resolve().parent.joinpath(*FILE.split("/"))`). Use src/hscaffold/module/ticket/plan/template/planner.md as the model of tone.

The worker's template gives the title, the brief, the files as a list, the done-when, the interface and the instruction, which is `none` on a first run and else says what to correct. It tells the agent to: work only in its current folder; change only its files (a new file beside one of them is allowed); never commit, merge, rebase, stash, reset or push and leave its changes uncommitted; never work around a wrong file of another task, but do what it can and answer `blocked` with one `<path>: <what to change>` per file; for what the specifications do not answer, take the most conservative option and give it as an assumption; when it writes tests, load them before it ends, an import of code that the interface names being the only error allowed; answer with the one JSON object and nothing else.

The integrator's template gives the task, the path of the patch that does not apply and the conflicting files with their owners. It tells the agent to write the result of the patch into those files of the current folder, the main checkout, keeping what is there, to touch no other file, and never to take one of the Git actions above.

**The text of a brief is never logged.** Templates name no AI tool.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [E-F5-04](docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md). Rules: AGENT.md.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/prompt/prompt.py:

class WorkerPrompt
- WORKER_FILE: ClassVar[str] = "template/worker.md"
- INTEGRATOR_FILE: ClassVar[str] = "template/integrator.md"
- NONE: ClassVar[str] = "none"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def worker(self, ticket_id: str, task: PlanTask, instruction: str = "") -> str
- def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str: patch is the path of the patch that does not apply, owners maps each conflicting path to the id of the task that owns it

The first three lines of both texts are exactly `Agent: <task.agent>` (`Agent: integrator` for the integrator), `Ticket: <ticket_id>` and `Task: <task.id>`. Both ask for one JSON object with the keys `status` (done, blocked or failed), `blocked-by` (a list of `<path>: <change>`), `assumptions` (a list) and `problem` (why it failed). The templates are beside the module and filled with TemplateRenderer().fill(path, values) of hscaffold.engine.managed.file.template.template, which raises SETemplateVariableMissing when a placeholder has no value.

### <a id="k15"></a>K15: The loading of the tests a worker wrote

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K13](#k13) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/load/__init__.py`
- `src/hscaffold/module/ticket/run/load/load.py`

**Done when:** `uv run pytest tests/module/ticket/run/load -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.

**Brief:**

Write `TicketTestLoad`: the engine loads the tests of a test-writer in its worktree, with the commands of the project's language packs, and says whether they may be handed off.

For each pack of `PackSet.packs(config)`, take the task's files that exist in the worktree, end with one of `pack.describe().extensions` and are in a folder of `PackSet.folders(config, pack)`, written relative to that folder. No such file: nothing runs. Take the commands named by `COMMANDS` from `pack.commands(PackSet.toolchain(config, pack))`, and run each through `FixedCommandFactory`, in the pack's folder joined with the command's `working_folder`. Only the last command is judged: exit code 0, or the code of `NO_TESTS_CODES`, means loaded, else `problem` judges its output.

A pack with no entry in `COMMANDS`, a command that cannot start and an `install` that fails are no fault of the agent: log a WARNING, fill `skipped` and return an empty text. **The output of a command is never logged.** Keep the patterns as compiled `ClassVar`s. Say in `Notes:` that the table stands here until the language packs give the loading command themselves.

Specifications: [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) step 6 and acceptance criterion 4, [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). Rules: AGENT.md. Do not change the language packs: another open ticket holds their files.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/load/load.py:

class TicketTestLoad
- COMMANDS: ClassVar[Dict[str, Tuple[str, ...]]] = {"python": ("test",), "typescript": ("install", "typecheck")}: by pack id, the names of the commands of the pack's toolchain that load tests, in order
- ARGUMENTS: ClassVar[Dict[str, Tuple[str, ...]]] = {"python": ("--collect-only", "-q")}: by pack id, the arguments added to the last command, followed by the test files; a pack with no entry gets neither
- NO_TESTS_CODES: ClassVar[Dict[str, int]] = {"python": 5}: by pack id, the exit code that means the files loaded and hold no test
- def __init__(self, config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
- skipped: Dict[str, str]: by task id, one sentence saying why its tests were not loaded; empty at first
- def problem(self, pack_id: str, output: str, files: List[str], interface: str) -> str: judges the output of a loading command that failed. An empty text when its only errors are imports the interface names, else a text that quotes the errors. python: an error line is a line starting with `E` whose text is an exception; the expected ones are `No module named 'x.y'` with x.y, or x/y, in the interface, and `cannot import name 'N' from 'x.y'` with N in the interface. typescript: an error line is `<path>(<line>,<column>): error TS<n>: <message>` of one of the files; the expected ones are `Cannot find module 'x'` and `has no exported member 'N'` with x (its leading dots and slashes removed) or N in the interface; errors of other files alone give an empty text. No error line at all gives a text with the last lines of the output
- async def check(self, folder: Path, task: PlanTask) -> str: loads the files of the task that exist in folder, per language pack of the configuration, by the pack's extensions. An empty text when they load, when the only errors are expected, or when the loading is skipped, else the problem

PackSet is hscaffold.module.setup.generation.pack.set.PackSet: packs(config) -> List[LanguagePack], toolchain(config, pack) -> str, folders(config, pack) -> List[str]. A command runs as FixedCommandFactory(argv, cwd).create() of hscaffold.engine.orchestrator.run.command.factory.factory, executed, then its `result.exit_code` and `result.output`. SEFixedCommandUnstartable (hscaffold.engine.orchestrator.run.command.exception) and an `install` that fails both end as an entry of `skipped`.

### <a id="k16"></a>K16: The gate of a run: approval, paths and tool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K05](#k05), [K13](#k13) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/gate/__init__.py`
- `src/hscaffold/module/ticket/run/gate/gate.py`
- `src/hscaffold/module/ticket/plan/document/document.py`

**Done when:** `uv run pytest tests/module/ticket/run/gate -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.

**Brief:**

Write `TicketRunGate`, what a run meets before any agent starts. It calls the approval gate already built (`PlanApprovalGate(root, console).check(ticket_id)`, src/hscaffold/module/ticket/plan/approval/gate.py), then checks the paths, then the tool, and stops at the first failure with an error that names the step.

The approval gate already refuses a graph in which two tasks of one wave own one file, so write no second check of it. Read the tasks with `TicketPlanFile(self.folder(identifier)).tasks()`. The error on the paths names every missing one with its task and tells the person to correct the plan and approve it again. The tool is checked with `await adapter.check_available()`: `installed`, then `headless`.

The start rule and the verified assignee are other tickets (T5.11, T5.23) and are not checked here; say so in `Notes:`.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (preconditions, step 2, alternative flow 5, error flow 1), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md). Rules: AGENT.md; a class that logs stores its own logger and never hands it to its base.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/gate/gate.py:

class TicketRunGate(TicketFlow), TicketFlow being hscaffold.module.ticket.flow.TicketFlow
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None
- def missing_paths(self, ticket_id: str, tasks: List[PlanTask]) -> List[str]: one text `<task id>: <path>` per Markdown link of a brief whose target is in the tree neither from the project root nor from the ticket's folder, and that is not a file, nor below a folder, of any task's `files`. Web addresses, mailto links and bare fragments are left out, and a fragment is removed from a target
- async def check(self, ticket_id: str) -> AiToolAdapter: in order, PlanApprovalGate.check, the paths, the tool. Returns the adapter that runs the agents: the one given, else TicketAgent(root).adapter_for(config)

check raises what PlanApprovalGate.check raises (SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketPlanMissing, SETicketPlanNotApproved, SETicketPlanStale, SETicketPlanUnreadable, of hscaffold.module.ticket.exception), SETicketRunPathMissing (hscaffold.module.ticket.run.exception), and SETicketToolMissing (hscaffold.module.ticket.exception) when no tool is configured, or when `await adapter.check_available()` gives `installed` or `headless` false.

Helpers of the tests, in tests/module/ticket/run/helpers.py: TICKET = "T1.01"; a_task(task_id, agent="implementer", depends_on=None, files=None, brief="", interface="") -> PlanTask; write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, which writes harness.yaml and docs/tickets/T1.01/PLAN.md.

### <a id="k17"></a>K17: One worker in its worktree

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K02](#k02), [K06](#k06), [K14](#k14), [K15](#k15) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/worker/__init__.py`
- `src/hscaffold/module/ticket/run/worker/worker.py`
- `src/hscaffold/module/ticket/run/worker/factory/__init__.py`
- `src/hscaffold/module/ticket/run/worker/factory/factory.py`

**Done when:** `uv run pytest tests/module/ticket/run/worker -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.

**Brief:**

Write `TaskWorker`, one runnable per run of one task, and its factory. It only puts together what the engine already has, and changes none of it: `WorktreeFolder` (src/hscaffold/engine/orchestrator/worktree/worktree.py), `AgentRunRequestBuilder` and `AgentRunFactory` (src/hscaffold/engine/orchestrator/run/agent/), `HandoffFile` (src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py).

- The request is `AgentRunRequestBuilder().build(task.id, AgentKind(task.agent), prompt, str(worktree.path), TIMEOUT_S)`: the builder gives the tier of the kind (BR-F5-10), so nothing here chooses a model.
- The answer's `blocked-by` and `assumptions` are read from `result.output.result`, keeping only non-empty strings of a list. `AgentStatus` becomes the `HandoffStatus` of the same value with `match`/`case`.
- **Save the hand-off before the tests are loaded**: the loading leaves caches and environments in the worktree, which must never enter the patch. When the tests do not load, call `HandoffFile.remove(task.id)` and set `problem`.
- A `failed` answer's problem is its `problem` text, else a sentence that names the task.
- Two workers never share a worktree: its name holds the task id.
- **No prompt, answer or problem text is logged**, only ids, statuses and counts.

Specifications: [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [E-F5-04](docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md), [REQ-T06-04](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md). Rules: AGENT.md, Lifecycle and factories (a runnable is built only in a `factory/` folder).

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/worker/worker.py:

class TaskWorker(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable
- TIMEOUT_S: ClassVar[int] = 3600
- TESTS_AGENT: ClassVar[str] = "test-writer"
- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = "", logger: Optional[Logger] = None) -> None
- worktree: Optional[Worktree]: None until initialize() creates it
- handoff: Optional[Handoff]: the saved hand-off, of status done or blocked, None otherwise
- problem: str: why there is no hand-off, empty when there is one
- async def initialize(self) -> None: creates the worktree with WorktreeFolder(root, ticket_id).create(task.id)
- async def run(self) -> None: runs the agent in the worktree, saves its hand-off with HandoffFile(root, ticket_id).save, then loads the tests of a TESTS_AGENT task that is done. Tests that do not load remove the hand-off again and become the problem
- async def close(self) -> None: removes the worktree; safe when there is none

An SEAgentRunError, a `failed` answer, an SEHandoffCommittedError and an SEInvalidHandoffException become `problem` and are not raised. An SEGitError is raised.

Module src/hscaffold/module/ticket/run/worker/factory/factory.py:

class TaskWorkerFactory(RunnableFactory[TaskWorker])
- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = "", logger: Optional[Logger] = None) -> None
- def create(self) -> TaskWorker

Used: TicketTestLoad of hscaffold.module.ticket.run.load.load, built with (config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None), with `skipped: Dict[str, str]` and `async def check(self, folder: Path, task: PlanTask) -> str` (empty when the tests load); WorkerPrompt of hscaffold.module.ticket.run.prompt.prompt, with `def worker(self, ticket_id: str, task: PlanTask, instruction: str = "") -> str`, whose text starts with the lines `Agent: <agent>`, `Ticket: <ticket>` and `Task: <id>`.

Helpers of the tests: tests/module/ticket/run/helpers.py with TICKET = "T1.01", a_task(task_id, agent="implementer", depends_on=None, files=None, brief="", interface="") -> PlanTask, a_config(languages=None) -> HarnessConfig, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({"event", "task", "agent", "folder"}). A step may hold "write" {path: text}, "checkout" {path: text}, "answer" {"status", "blocked-by", "assumptions", "problem"}, "commit" bool and "sleep-s" number. With no step, each file of the task is written and the answer is done.

### <a id="k18"></a>K18: The integration of the hand-offs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K02](#k02), [K07](#k07), [K13](#k13), [K14](#k14) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/integration/__init__.py`
- `src/hscaffold/module/ticket/run/integration/integration.py`

**Done when:** `uv run pytest tests/module/ticket/run/integration -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.

**Brief:**

Write `TicketIntegration`, which puts the pending hand-offs into the main checkout through `HandoffFile.integrate` (src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py, not changed) and records what happened.

After each call of the engine's `integrate`:
- each integrated task that the journal holds as `handed-off` is recorded with `recorder.task_integrated(id)`. A task already integrated (a fix by its owner) and a blocked one (its partial work) are applied and not recorded;
- each appended file is added to `ownership`, to the journal's `own_files` (`recorder.save(journal.model_copy(update={"own_files": [...]}))`) and to the events. `PLAN.md` is never written, so the approval stays;
- each refused task is kept for the answer and its pending hand-off removed, since its task is run again;
- on a conflict, run the integrator in the main checkout: kind `AgentKind.INTEGRATOR`, prompt of `WorkerPrompt.integrator` with the path of the pending patch, `worktree=str(root)`. Read HEAD with `GitProcess` before and after: when it moved, or when the agent does not end `done`, raise `SETicketRunConflictUnresolved`, which names the task and the files. An SEAgentRunError becomes the same error, its cause kept. When it is resolved, remove the pending hand-off, record the task, write the event, then go on with the `pending` tasks of the result.

**Nothing here stages, commits or moves HEAD.**

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (step 7, alternative flow 3, error flows 2 and 3), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) (Exceptions), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-04](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md). Rules: AGENT.md.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/integration/integration.py:

class TicketIntegration
- TIMEOUT_S: ClassVar[int] = 3600
- APPENDED_EVENT: ClassVar[str] = "{task} added {path}, appended to its files"
- CONFLICT_EVENT: ClassVar[str] = "{task} conflicted on {paths}, resolved by the integrator"
- def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: tasks are all the tasks of the plan
- ownership: Dict[str, List[str]]: the files of each task id, growing with the appended ones
- async def integrate(self, task_ids: List[str]) -> Dict[str, List[str]]: integrates the pending hand-offs in the order given and returns each refused task id with its files outside its task, whose pending hand-off it removes. Records as integrated only the tasks the journal holds as handed off. Raises SETicketRunConflictUnresolved (hscaffold.module.ticket.run.exception) when the integrator does not end `done` or moves HEAD

Used: HandoffFile(root, ticket_id).integrate(tasks: List[str], ownership: Dict[str, List[str]]) -> IntegrationResult with integrated, refused, appended, conflict_task, conflict_owners and pending; JournalRecorder of hscaffold.engine.orchestrator.run.journal.journal with journal(), save(journal) and task_integrated(task_id); TicketProgressFile(folder: Path) of hscaffold.module.ticket.progress.progress with add_event(text) and events(); WorkerPrompt of hscaffold.module.ticket.run.prompt.prompt, with `def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str`, whose first line is `Agent: integrator`.

Helpers of the tests: tests/module/ticket/run/helpers.py with TICKET = "T1.01", a_task(task_id, agent="implementer", depends_on=None, files=None, brief="", interface="") -> PlanTask, git(root, *arguments) -> str; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None) and `runs() -> List[Dict[str, JsonValue]]`. The steps of the integrator are under the key "integrator". A step may hold "write" {path: text}, "checkout" {path: text}, "answer" {"status", "blocked-by", "assumptions", "problem"}, "commit" bool and "sleep-s" number.

### <a id="k19"></a>K19: One wave: parallel workers, retries and blocked tasks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K02](#k02), [K08](#k08), [K17](#k17), [K18](#k18) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/wave/__init__.py`
- `src/hscaffold/module/ticket/run/wave/wave.py`

**Done when:** `uv run pytest tests/module/ticket/run/wave -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.

**Brief:**

Write `TicketWave`, which takes the tasks of one wave from their start to their integration, in rounds.

1. A task the journal holds as `handed-off`, whose pending record loads and is `done`, is integrated without an agent. An SEHandoffMissingError or SEHandoffUnreadableError means it is run again.
2. The other tasks run at once. Each waits while `limit.may_start(running)` is false, sleeping `POLL_INTERVAL_S`, with no `await` between that check and the count. Around each worker: `recorder.task_started(id)`, then `task_ended` with `handed-off` and the patch, `blocked` or `failed`. Gather with `return_exceptions=True`, so that every worker has closed its worktree before an error is raised again.
3. The hand-offs are integrated in task order in one call, the partial work of the blocked tasks included. A refused task gets an instruction that names its files outside the task.
4. For each blocked task, group its entries `<path>: <change>` by the task whose `ownership` holds the path. An owner the journal holds as integrated runs once more with the entries as its instruction, then is integrated; its journal entry is left alone. An entry of its own file only makes the task run again. A path with no such owner stops the task.
5. A task that failed, was refused or was blocked runs again with the problem as its instruction, until it has run `ATTEMPTS_MAX` times. Then, once the other hand-offs are integrated, raise `SETicketRunTaskFailed`, naming each such task and why, its action being to correct the cause and run the ticket again.

Events go to `PROGRESS.md` through `progress`: a retry, a fix, and each sentence of `load.skipped` once. The assumptions of each hand-off go through `add_assumptions`. The class holds no `run` method, as it is no runnable.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (steps 5 to 7, alternative flows 2 and 4, error flows 2 and 4), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [REQ-T06-01](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md), [REQ-T06-05](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md). Rules: AGENT.md.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/wave/wave.py:

class TicketWave
- ATTEMPTS_MAX: ClassVar[int] = 2
- POLL_INTERVAL_S: ClassVar[float] = 1.0
- RETRY_EVENT: ClassVar[str] = "{task} is run again: {problem}"
- FIX_EVENT: ClassVar[str] = "{owner} fixed {path} for {task}"
- def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, logger: Optional[Logger] = None) -> None: tasks are all the tasks of the plan
- async def complete(self, wave: List[PlanTask]) -> None: runs the tasks of one wave at once, within the limits, until each is integrated. Raises SETicketRunTaskFailed (hscaffold.module.ticket.run.exception) when a task failed, was refused or was blocked ATTEMPTS_MAX times, or is blocked by a file that no integrated task owns, once the other hand-offs of the wave are integrated

Used:
- TaskWorkerFactory(root, ticket_id, task, adapter, load, instruction="").create() -> TaskWorker of hscaffold.module.ticket.run.worker.factory.factory; after `await worker.execute()`, `worker.handoff: Optional[Handoff]` (status done or blocked) and `worker.problem: str`
- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration, with `ownership: Dict[str, List[str]]` and `async def integrate(self, task_ids: List[str]) -> Dict[str, List[str]]`, which returns the refused tasks with their files outside the task, removes their pending hand-offs and records as integrated the tasks the journal holds as handed off
- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load, with `skipped: Dict[str, str]` by task id and `async def check(self, folder: Path, task: PlanTask) -> str`
- JournalRecorder(git_dir, ticket) with journal(), begin, task_started, task_ended and task_integrated; LimitGate with may_start(running_agents: int) -> bool; TicketProgressFile(folder) with add_event, add_assumptions, events and assumptions

Helpers of the tests: tests/module/ticket/run/helpers.py with TICKET = "T1.01", a_task(task_id, agent="implementer", depends_on=None, files=None, brief="", interface="") -> PlanTask, a_config(languages=None) -> HarnessConfig, a_limit(max_agents=8) -> LimitGate, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({"event": "start" or "end", "task", "agent", "folder"}). Each run of a task takes its next step: "write" {path: text}, "checkout" {path: text}, "answer" {"status", "blocked-by": ["&lt;path>: &lt;change>"], "assumptions", "problem"}, "commit" bool, "sleep-s" number. With no step left, each file of the task is written and the answer is done.

### <a id="k20"></a>K20: The whole run: gate, journal, waves and clean-up

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K02](#k02), [K09](#k09), [K10](#k10), [K16](#k16), [K19](#k19) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/run.py`
- `src/hscaffold/module/ticket/run/factory/__init__.py`
- `src/hscaffold/module/ticket/run/factory/factory.py`

**Done when:** `uv run pytest tests/module/ticket/run -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.

**Brief:**

Write `TicketRun`, the runnable behind `hscaffold ticket run`, and its factory.

`initialize()`:
1. `TicketFlow(root, console)` checks the ID, then `TicketRunGate(...).check(id)` gives the adapter. **Nothing but the approval event is written before the gate passes.**
2. Read the tasks and the waves of `TicketPlanFile`. Find the common Git directory from `await HandoffFile(root, id).folder()`, which is `<Git directory>/hscaffold/<ID>/pending`.
3. Begin the journal with the own files (`docs/tickets/<ID>/`, then each file of the plan once) and the tasks as `task.model_dump(mode="json", by_alias=True)`. On `SEJournalPlanChanged` the person has approved the new plan, since the gate passed: call `adopt_plan` with the own files of the old journal kept.
4. `WorktreeFolder(root, id).remove_all()` removes what a killed run left. When the journal existed and holds work left, add `RESUMED_EVENT`.

`run()`: for each wave in order, leave out the tasks the journal lists as integrated, skip a wave with none left, print its start, `await TicketWave(...).complete(left)`, then write `WAVE_EVENT` with the wave's number in the plan. At the end print `DONE_LINE` and set `exit_code` to `ExitCode.SUCCESS`. When every task was integrated already, print the line and write no file.

`close()`: `remove_all()` of the worktrees once the gate passed, else nothing. It must not hide the error of a failed run: log a WARNING when the clean-up itself fails during a failure.

The done check, the review and the commit are T5.08 to T5.10: call none. Print through `TerminalConsole.line` as the other flows of src/hscaffold/module/ticket/ do.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-05](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md). Rules: AGENT.md, Lifecycle and factories.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/run.py:

class TicketRun(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable
- RESUMED_EVENT: ClassVar[str] = "Resumed: {done} of {total} tasks integrated"
- WAVE_EVENT: ClassVar[str] = "Wave {number}: {done} of {total} done"
- DONE_LINE: ClassVar[str] = "Every task of {ticket} is integrated. Its files are in the working tree, uncommitted."
- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None: the adapter of the configuration, a TicketTestLoad of the configuration and LimitGate(MachineMeter()) when None
- exit_code: ExitCode: ExitCode.FAILURE until run() has ended, then ExitCode.SUCCESS
- async def initialize(self) -> None: the gate, the journal, then the removal of the worktrees a killed run left
- async def run(self) -> None: the waves with work left, in order
- async def close(self) -> None: removes every worktree of the ticket; does nothing when the gate did not pass

Module src/hscaffold/module/ticket/run/factory/factory.py:

class TicketRunFactory(RunnableFactory[TicketRun])
- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None
- def create(self) -> TicketRun

`await TicketRunFactory(...).create().execute()` runs the three steps and always closes. The journal is JournalRecorder(&lt;common Git directory>, ticket_id) of hscaffold.engine.orchestrator.run.journal.journal, in hscaffold/&lt;ID>/state.json of the Git directory.

It raises what the gate raises (SETicketPlanNotApproved and the other errors of hscaffold.module.ticket.exception, SETicketRunPathMissing), and SETicketRunTaskFailed and SETicketRunConflictUnresolved of hscaffold.module.ticket.run.exception.

Used:
- TicketRunGate(root, console=None, adapter=None) of hscaffold.module.ticket.run.gate.gate, with `async def check(self, ticket_id: str) -> AiToolAdapter`
- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration
- TicketWave(root, ticket_id, tasks, adapter, recorder, integration, progress, load, limit) of hscaffold.module.ticket.run.wave.wave, with `async def complete(self, wave: List[PlanTask]) -> None`
- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load

Helpers of the tests: tests/module/ticket/run/helpers.py with TICKET = "T1.01", a_task(task_id, agent="implementer", depends_on=None, files=None, brief="", interface="") -> PlanTask, a_limit(max_agents=8) -> LimitGate, write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({"event": "start" or "end", "task", "agent", "folder"}). A step may hold "write", "checkout", "answer", "commit" and "sleep-s". With no step, each file of the task is written and the answer is done.

### <a id="k21"></a>K21: The command hscaffold ticket run calls the run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K11](#k11), [K20](#k20) | [K22](#k22), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/ticket/ticket.py`

**Done when:** `uv run pytest tests/command -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.

**Brief:**

In src/hscaffold/command/ticket/ticket.py, make `run_ticket` build the run through its factory, execute it with `asyncio.run` and leave with its exit code, in place of `PlanApprovalGate(...).answer(ticket_id)`. Remove the import of the gate, and say in the docstring and in `RUN_HELP` what the command does: run the approved plan wave by wave and leave the files uncommitted.

The command class holds no logic: no branch, loop, `try`, `with` or comprehension. The names, the arguments and the other sub-commands stay. There is no `--force` option, since the start rule it lifts is T5.11.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (trigger, commands), the [repository layout](docs/specs/03-technical/repository-layout.md) (`command` calls `module`). Rules: the Harness-Scaffold section of AGENT.md on the command line.

Interface (the tests and the code meet on it): Module src/hscaffold/command/ticket/ticket.py, class TicketCommand(LifecycleCommand), unchanged but for the body of one method:
- def run_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar="ID", help=TicketCommand.ID_HELP)]) -> None: builds the run with TicketRunFactory(self._roots().project, ticket_id).create(), executes it with asyncio.run(run.execute()), then leaves with self._leave(ctx, run.exit_code)

Used: class TicketRunFactory(RunnableFactory[TicketRun]) of hscaffold.module.ticket.run.factory.factory, `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None` and `def create(self) -> TicketRun`; class TicketRun(AsyncRunnable) of hscaffold.module.ticket.run.run with `exit_code: ExitCode`, FAILURE until the run has ended and SUCCESS then. A refusal is raised as an SETicketError of hscaffold.module.ticket.exception, with its exit code.

### <a id="k22"></a>K22: Remove the placeholder answer of the approval gate

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 8 | [K12](#k12), [K21](#k21) | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/approval/gate.py`

**Done when:** `uv run pytest tests/module/ticket tests/command/ticket -n 2` and `uv run pytest tests/convention -n 2` pass, and no Python file of src/hscaffold names NOT_BUILT.

**Brief:**

Remove `PlanApprovalGate.answer`, its constant `NOT_BUILT`, its line under `Attributes:` and the imports nothing uses any more (`ExitCode`, `LineKind`). The run of T5.07 calls `check` only, through its own gate. Change nothing of `check`, of the events or of the fingerprint.

Specifications: [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) step 2. Rules: AGENT.md.

Interface (the tests and the code meet on it): Module src/hscaffold/module/ticket/plan/approval/gate.py, class PlanApprovalGate(TicketFlow):
- APPROVED_EVENT: ClassVar[str], DIGEST_MARK: ClassVar[str] and VOID_EVENT: ClassVar[str], unchanged
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None, unchanged
- def check(self, ticket_id: str) -> None, unchanged
- removed: NOT_BUILT and answer(ticket_id)

### <a id="k24"></a>K24: README and graph of the command layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K21](#k21) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update src/hscaffold/command/README.md for `hscaffold ticket run`, with the `readme` skill, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`.

The README says that the run of the approved plan comes with T5.07, draws `TicketCommand.run_ticket` calling `PlanApprovalGate.answer`, and describes that call in the section of the `ticket` command. Correct the three: `run_ticket` builds a `TicketRun` through `TicketRunFactory` of src/hscaffold/module/ticket/run/, executes it and leaves with its exit code: 0 when every task is integrated, 1 for a plan not approved or a task that failed twice, 2 for a configuration or a tool that cannot be used. Say that the files are left uncommitted. Read src/hscaffold/command/ticket/ticket.py first and change nothing else of the page.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), the [repository layout](docs/specs/03-technical/repository-layout.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md), AGENT.md, READMEs.

### <a id="k23"></a>K23: README and graph of the tickets module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 9 | [K22](#k22) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/module/ticket/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.

**Brief:**

Update src/hscaffold/module/ticket/README.md for the run, with the `readme` skill, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/ticket`.

Read the code of src/hscaffold/module/ticket/run/ first and state only what it does:
- the status note: the run is built by T5.07; the done check, the review, the commit, the groups, the claim and the plan questions come later;
- the overview table: rows for UC-F5-04, BR-F5-02, BR-F5-03, BR-F5-04 and BR-F5-10;
- the business logic: tests first and loaded before their hand-off, one worktree and one uncommitted patch per worker, the ticket's own files only, one retry, blocked files sent to their owner, nothing done twice;
- how it works: a section "Running a ticket" with its Mermaid diagram (gate, journal, waves, workers, integration, conflict, clean-up), and the gate diagram without the old `answer`;
- the structure tree, the usage, the files each class owns, the public methods, the new exceptions with their exit codes, and the tests.

Remove every sentence that says running a plan is not available. Another open ticket, T5.28, also edits this README: change only the lines this ticket needs and do not reflow the others.

Specifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md), AGENT.md, READMEs and Formatting and prose.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the errors of a ticket run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/exception/test_ticket_run_errors.py"
    ],
    "brief": "Write the tests of the error family of `hscaffold ticket run`, in one class `TestTicketRunErrors`, after the model of tests/module/ticket/exception/test_ticket_errors.py.\n\nCover: each of the three errors is a `SETicketRunError` and a `SETicketError`; each exits with `ExitCode.FAILURE`; the cause and the action given are kept; the package `__all__` is sorted and lists exactly the four names.\n\nSpecifications: the error flows of [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and the errors of [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md). Rules: AGENT.md, Exceptions and Tests. No `__init__.py` in tests.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/exception/ticket_run_errors.py. The package hscaffold.module.ticket.run.exception re-exports the four names through a sorted `__all__`.\n\n- class SETicketRunError(SETicketError): base of the family. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SETicketRunConflictUnresolved(SETicketRunError): the integrator agent did not resolve a conflict. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SETicketRunPathMissing(SETicketRunError): a path the plan reads as existing is missing. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SETicketRunTaskFailed(SETicketRunError): a task failed twice. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n\nEach is built as every SEError, with (cause: str, action: str), read back as `.cause` and `.action`. SETicketError comes from hscaffold.module.ticket.exception, ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run pytest --collect-only -q tests/module/ticket/run/exception/test_ticket_run_errors.py` reports no error but the import of hscaffold.module.ticket.run.exception, which is not written yet.",
    "interface": "Module src/hscaffold/module/ticket/run/exception/ticket_run_errors.py. The package hscaffold.module.ticket.run.exception re-exports the four names through a sorted `__all__`.\n\n- class SETicketRunError(SETicketError): base of the family. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SETicketRunConflictUnresolved(SETicketRunError): the integrator agent did not resolve a conflict. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SETicketRunPathMissing(SETicketRunError): a path the plan reads as existing is missing. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SETicketRunTaskFailed(SETicketRunError): a task failed twice. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n\nEach is built as every SEError, with (cause: str, action: str), read back as `.cause` and `.action`. SETicketError comes from hscaffold.module.ticket.exception, ExitCode from hscaffold.core.exception.enums.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Shared helpers and the stand-in AI tool of the run's tests",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/helpers.py",
      "tests/module/ticket/run/stand_in_worker.py"
    ],
    "brief": "Write what every test of the run shares: the helper functions and a stand-in AI tool that really starts a process, changes files in its working folder and answers as an agent. The other test tasks import both by the pinned interface.\n\nBuild the stand-in on `StandInAiToolAdapter` of tests/engine/orchestrator/run/agent/stand_in_ai_tool.py (its `_headless_command(executable, request, model)` returns `self._headless([executable, \"-c\", script, ...], request, request.prompt)`). It writes its scenario as a JSON file in `folder`, and its script, run by `sys.executable`, does this:\n- reads the prompt on the standard input and finds the lines `Agent: <kind>` and `Task: <id>`. For `Agent: integrator` the scenario key is `integrator`, else the task id;\n- takes the next step of that key, counting with one file per key in `folder`. When no step is left or given, the default step writes each file of the task with the text `# <id>` and a line end, and answers `{\"status\": \"done\"}`;\n- appends one JSON line to a log file in `folder` at its start and at its end, sleeps `sleep-s` between the two, writes the files of `write` below its working folder, writes the files of `checkout` below the main checkout, runs `git add -A` and `git commit` when `commit` is true, then prints `answer` as JSON.\n\nUse `encoding=\"utf-8\"` everywhere and paths that work with spaces and accents on Windows, macOS and Linux. The git calls of the helpers go through `subprocess.run`, as tests/core/git/sample_repository.py does.\n\nSpecifications: the stand-in AI tool of [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) acceptance criterion 1, the hand-off fields of [E-F5-04](docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md). Rules: AGENT.md, Tests (no unittest.mock, one class per file).\n\nInterface (the tests and the code meet on it): Module tests/module/ticket/run/helpers.py:\n- TICKET: str = \"T1.01\"\n- def a_task(task_id: str, agent: str = \"implementer\", depends_on: Optional[List[str]] = None, files: Optional[List[str]] = None, brief: str = \"\", interface: str = \"\") -> PlanTask: files default to [\"src/<id in lower case>.py\"], brief to \"Do the work of <id>.\", done_when to \"The work of <id> is done.\"\n- def a_config(languages: Optional[List[str]] = None) -> HarnessConfig: no language by default, tickets module on, ai-tools [claude-code, project]\n- def a_limit(max_agents: int = 8) -> LimitGate: a gate on a MachineMeter whose readers give 10 percent of CPU and little memory, so the real machine never makes a test wait\n- def write_approved_plan(root: Path, tasks: List[PlanTask], approved: bool = True) -> TicketPlanFile: writes harness.yaml (same content as a_config()) and docs/tickets/T1.01/PLAN.md with TicketPlanFile.write, then the approved status line when approved\n- def git(root: Path, *arguments: str) -> str: runs git in root and returns its output, stripped\n- def worktrees(root: Path) -> List[str]: the `worktree` lines of `git worktree list --porcelain`\n\nModule tests/module/ticket/run/stand_in_worker.py:\n- class StandInWorkerAdapter(StandInAiToolAdapter)\n  - def __init__(self, folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None) -> None; folder is outside the checkout\n  - requests: List[AgentRequest]: every request it was asked to run, in order\n  - def runs(self) -> List[Dict[str, JsonValue]]: the log lines in order, each {\"event\": \"start\" or \"end\", \"task\": str, \"agent\": str, \"folder\": str}; empty when nothing ran\n  - the keys of a step, all optional: \"write\" {relative path: text}, \"checkout\" {relative path: text}, \"answer\" {\"status\": \"done\" | \"blocked\" | \"failed\", \"blocked-by\": [\"<path>: <change>\"], \"assumptions\": [str], \"problem\": str}, \"commit\" bool, \"sleep-s\" number. The answer defaults to {\"status\": \"done\"}",
    "done_when": "`uv run python -c \"import tests.module.ticket.run.helpers, tests.module.ticket.run.stand_in_worker\"` exits 0, and `uv run ruff check tests/module/ticket/run` passes.",
    "interface": "Module tests/module/ticket/run/helpers.py:\n- TICKET: str = \"T1.01\"\n- def a_task(task_id: str, agent: str = \"implementer\", depends_on: Optional[List[str]] = None, files: Optional[List[str]] = None, brief: str = \"\", interface: str = \"\") -> PlanTask: files default to [\"src/<id in lower case>.py\"], brief to \"Do the work of <id>.\", done_when to \"The work of <id> is done.\"\n- def a_config(languages: Optional[List[str]] = None) -> HarnessConfig: no language by default, tickets module on, ai-tools [claude-code, project]\n- def a_limit(max_agents: int = 8) -> LimitGate: a gate on a MachineMeter whose readers give 10 percent of CPU and little memory, so the real machine never makes a test wait\n- def write_approved_plan(root: Path, tasks: List[PlanTask], approved: bool = True) -> TicketPlanFile: writes harness.yaml (same content as a_config()) and docs/tickets/T1.01/PLAN.md with TicketPlanFile.write, then the approved status line when approved\n- def git(root: Path, *arguments: str) -> str: runs git in root and returns its output, stripped\n- def worktrees(root: Path) -> List[str]: the `worktree` lines of `git worktree list --porcelain`\n\nModule tests/module/ticket/run/stand_in_worker.py:\n- class StandInWorkerAdapter(StandInAiToolAdapter)\n  - def __init__(self, folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None) -> None; folder is outside the checkout\n  - requests: List[AgentRequest]: every request it was asked to run, in order\n  - def runs(self) -> List[Dict[str, JsonValue]]: the log lines in order, each {\"event\": \"start\" or \"end\", \"task\": str, \"agent\": str, \"folder\": str}; empty when nothing ran\n  - the keys of a step, all optional: \"write\" {relative path: text}, \"checkout\" {relative path: text}, \"answer\" {\"status\": \"done\" | \"blocked\" | \"failed\", \"blocked-by\": [\"<path>: <change>\"], \"assumptions\": [str], \"problem\": str}, \"commit\" bool, \"sleep-s\" number. The answer defaults to {\"status\": \"done\"}",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the prompts of the workers and of the integrator",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/prompt/test_prompt.py"
    ],
    "brief": "Write `TestWorkerPrompt`, the tests of the prompt each worker agent of a run gets, and of the integrator's.\n\nCover: the first three lines name the agent, the ticket and the task; the brief, the done-when, every file and the interface are in the worker's prompt; an empty interface and an empty instruction both read `none`; an instruction is in the prompt; the worker is told not to commit, merge, rebase, stash, reset or push, to change only its files, and to answer `blocked` with `blocked-by` for a wrong file of another task; a brief that holds `{{title}}` is kept as it is and not expanded; the integrator's prompt names the patch, each conflicting file and its owner, and the same ban on Git actions.\n\nBuild the tasks directly with `PlanTask(...)` of hscaffold.model.engine.orchestrator.run.graph.task.task.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (AI involvement, alternative flow 2, error flow 3), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [E-F5-04](docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md). Rules: AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/prompt/prompt.py:\n\nclass WorkerPrompt\n- WORKER_FILE: ClassVar[str] = \"template/worker.md\"\n- INTEGRATOR_FILE: ClassVar[str] = \"template/integrator.md\"\n- NONE: ClassVar[str] = \"none\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def worker(self, ticket_id: str, task: PlanTask, instruction: str = \"\") -> str\n- def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str: patch is the path of the patch that does not apply, owners maps each conflicting path to the id of the task that owns it\n\nThe first three lines of both texts are exactly `Agent: <task.agent>` (`Agent: integrator` for the integrator), `Ticket: <ticket_id>` and `Task: <task.id>`. Both ask for one JSON object with the keys `status` (done, blocked or failed), `blocked-by` (a list of `<path>: <change>`), `assumptions` (a list) and `problem` (why it failed). The templates are beside the module and filled with TemplateRenderer().fill(path, values) of hscaffold.engine.managed.file.template.template, which raises SETemplateVariableMissing when a placeholder has no value.",
    "done_when": "`uv run pytest --collect-only -q tests/module/ticket/run/prompt/test_prompt.py` reports no error but the import of hscaffold.module.ticket.run.prompt.prompt, which is not written yet.",
    "interface": "Module src/hscaffold/module/ticket/run/prompt/prompt.py:\n\nclass WorkerPrompt\n- WORKER_FILE: ClassVar[str] = \"template/worker.md\"\n- INTEGRATOR_FILE: ClassVar[str] = \"template/integrator.md\"\n- NONE: ClassVar[str] = \"none\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def worker(self, ticket_id: str, task: PlanTask, instruction: str = \"\") -> str\n- def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str: patch is the path of the patch that does not apply, owners maps each conflicting path to the id of the task that owns it\n\nThe first three lines of both texts are exactly `Agent: <task.agent>` (`Agent: integrator` for the integrator), `Ticket: <ticket_id>` and `Task: <task.id>`. Both ask for one JSON object with the keys `status` (done, blocked or failed), `blocked-by` (a list of `<path>: <change>`), `assumptions` (a list) and `problem` (why it failed). The templates are beside the module and filled with TemplateRenderer().fill(path, values) of hscaffold.engine.managed.file.template.template, which raises SETemplateVariableMissing when a placeholder has no value.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the loading of the tests a worker wrote",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/load/test_load.py",
      "tests/module/ticket/run/load/stand_in_pack_set.py"
    ],
    "brief": "Write `TestTicketTestLoad`, the tests of the check that the tests a test-writer wrote load before their hand-off, and the helper class `StandInPackSet` in its own file.\n\n`StandInPackSet(PackSet)` (PackSet is in src/hscaffold/module/setup/generation/pack/set.py) overrides `packs(config)` to give a subclass of `PythonPack` whose `TOOLCHAINS` run `(sys.executable, \"-m\", \"pytest\")` as the command `test`, so that no test calls uv or the network. One class per file: define the pack subclass with `type(...)` inside a method, or give the set ready-made packs by its constructor.\n\nCover `check`, on files written in tmp_path: a test file that loads gives an empty text; one that imports a module the interface names, and that is not written, gives an empty text; one that imports a module the interface does not name gives a text that names it; a syntax error gives a text; a file that holds no test is accepted; only the task's own files are loaded; with no language configured nothing runs and nothing is reported; a pack with no loading command, and a command that cannot start, give an empty text and one entry in `skipped`.\n\nCover `problem` on fixed outputs, for python and typescript: every error is an import the interface names; one error is not; an unknown name imported from a known module; TypeScript errors in files of other tasks are ignored; an output with no error line gives a text.\n\nSpecifications: [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md) (statement, examples and Configurable), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) acceptance criterion 4. Rules: AGENT.md, Tests (a coroutine runs through `asyncio.run`).\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/load/load.py:\n\nclass TicketTestLoad\n- COMMANDS: ClassVar[Dict[str, Tuple[str, ...]]] = {\"python\": (\"test\",), \"typescript\": (\"install\", \"typecheck\")}: by pack id, the names of the commands of the pack's toolchain that load tests, in order\n- ARGUMENTS: ClassVar[Dict[str, Tuple[str, ...]]] = {\"python\": (\"--collect-only\", \"-q\")}: by pack id, the arguments added to the last command, followed by the test files; a pack with no entry gets neither\n- NO_TESTS_CODES: ClassVar[Dict[str, int]] = {\"python\": 5}: by pack id, the exit code that means the files loaded and hold no test\n- def __init__(self, config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- skipped: Dict[str, str]: by task id, one sentence saying why its tests were not loaded; empty at first\n- def problem(self, pack_id: str, output: str, files: List[str], interface: str) -> str: judges the output of a loading command that failed. An empty text when its only errors are imports the interface names, else a text that quotes the errors. python: an error line is a line starting with `E` whose text is an exception; the expected ones are `No module named 'x.y'` with x.y, or x/y, in the interface, and `cannot import name 'N' from 'x.y'` with N in the interface. typescript: an error line is `<path>(<line>,<column>): error TS<n>: <message>` of one of the files; the expected ones are `Cannot find module 'x'` and `has no exported member 'N'` with x (its leading dots and slashes removed) or N in the interface; errors of other files alone give an empty text. No error line at all gives a text with the last lines of the output\n- async def check(self, folder: Path, task: PlanTask) -> str: loads the files of the task that exist in folder, per language pack of the configuration, by the pack's extensions. An empty text when they load, when the only errors are expected, or when the loading is skipped, else the problem\n\nPackSet is hscaffold.module.setup.generation.pack.set.PackSet: packs(config) -> List[LanguagePack], toolchain(config, pack) -> str, folders(config, pack) -> List[str]. A command runs as FixedCommandFactory(argv, cwd).create() of hscaffold.engine.orchestrator.run.command.factory.factory, executed, then its `result.exit_code` and `result.output`. SEFixedCommandUnstartable (hscaffold.engine.orchestrator.run.command.exception) and an `install` that fails both end as an entry of `skipped`.",
    "done_when": "`uv run pytest --collect-only -q tests/module/ticket/run/load/test_load.py` reports no error but the import of hscaffold.module.ticket.run.load.load, which is not written yet.",
    "interface": "Module src/hscaffold/module/ticket/run/load/load.py:\n\nclass TicketTestLoad\n- COMMANDS: ClassVar[Dict[str, Tuple[str, ...]]] = {\"python\": (\"test\",), \"typescript\": (\"install\", \"typecheck\")}: by pack id, the names of the commands of the pack's toolchain that load tests, in order\n- ARGUMENTS: ClassVar[Dict[str, Tuple[str, ...]]] = {\"python\": (\"--collect-only\", \"-q\")}: by pack id, the arguments added to the last command, followed by the test files; a pack with no entry gets neither\n- NO_TESTS_CODES: ClassVar[Dict[str, int]] = {\"python\": 5}: by pack id, the exit code that means the files loaded and hold no test\n- def __init__(self, config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- skipped: Dict[str, str]: by task id, one sentence saying why its tests were not loaded; empty at first\n- def problem(self, pack_id: str, output: str, files: List[str], interface: str) -> str: judges the output of a loading command that failed. An empty text when its only errors are imports the interface names, else a text that quotes the errors. python: an error line is a line starting with `E` whose text is an exception; the expected ones are `No module named 'x.y'` with x.y, or x/y, in the interface, and `cannot import name 'N' from 'x.y'` with N in the interface. typescript: an error line is `<path>(<line>,<column>): error TS<n>: <message>` of one of the files; the expected ones are `Cannot find module 'x'` and `has no exported member 'N'` with x (its leading dots and slashes removed) or N in the interface; errors of other files alone give an empty text. No error line at all gives a text with the last lines of the output\n- async def check(self, folder: Path, task: PlanTask) -> str: loads the files of the task that exist in folder, per language pack of the configuration, by the pack's extensions. An empty text when they load, when the only errors are expected, or when the loading is skipped, else the problem\n\nPackSet is hscaffold.module.setup.generation.pack.set.PackSet: packs(config) -> List[LanguagePack], toolchain(config, pack) -> str, folders(config, pack) -> List[str]. A command runs as FixedCommandFactory(argv, cwd).create() of hscaffold.engine.orchestrator.run.command.factory.factory, executed, then its `result.exit_code` and `result.output`. SEFixedCommandUnstartable (hscaffold.engine.orchestrator.run.command.exception) and an `install` that fails both end as an entry of `skipped`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the gate of a run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/gate/test_gate.py"
    ],
    "brief": "Write `TestTicketRunGate`, the tests of the gate that a run meets before any agent starts.\n\nCover: an approved plan with its paths and its tool gives the adapter; a plan not approved raises `SETicketPlanNotApproved`, and no file is changed; a missing plan raises `SETicketPlanMissing`; an approved plan edited so that two tasks of one wave own one file is refused, and the adapter ran nothing; a brief that links a page that is not in the tree raises `SETicketRunPathMissing`, whose text names the task and the path; a linked page that another task creates, one written relative to the ticket's folder, one with a fragment and a web address all pass; a tool that is not installed, and one with no headless mode, raise `SETicketToolMissing`; each refusal names the step that fails.\n\nUse the helpers of the pinned interface (tests/module/ticket/run/helpers.py, written by K02) and `StandInAiToolAdapter` of tests/engine/orchestrator/run/agent/stand_in_ai_tool.py, whose constructor takes `executable` and `with_headless`.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (preconditions, main flow step 2, error flow 1), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md). TICKET.md criteria 3 and 6. Rules: AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/gate/gate.py:\n\nclass TicketRunGate(TicketFlow), TicketFlow being hscaffold.module.ticket.flow.TicketFlow\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n- def missing_paths(self, ticket_id: str, tasks: List[PlanTask]) -> List[str]: one text `<task id>: <path>` per Markdown link of a brief whose target is in the tree neither from the project root nor from the ticket's folder, and that is not a file, nor below a folder, of any task's `files`. Web addresses, mailto links and bare fragments are left out, and a fragment is removed from a target\n- async def check(self, ticket_id: str) -> AiToolAdapter: in order, PlanApprovalGate.check, the paths, the tool. Returns the adapter that runs the agents: the one given, else TicketAgent(root).adapter_for(config)\n\ncheck raises what PlanApprovalGate.check raises (SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketPlanMissing, SETicketPlanNotApproved, SETicketPlanStale, SETicketPlanUnreadable, of hscaffold.module.ticket.exception), SETicketRunPathMissing (hscaffold.module.ticket.run.exception), and SETicketToolMissing (hscaffold.module.ticket.exception) when no tool is configured, or when `await adapter.check_available()` gives `installed` or `headless` false.\n\nHelpers of the tests, in tests/module/ticket/run/helpers.py: TICKET = \"T1.01\"; a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask; write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, which writes harness.yaml and docs/tickets/T1.01/PLAN.md.",
    "done_when": "`uv run pytest --collect-only -q tests/module/ticket/run/gate/test_gate.py` reports no error but the imports of hscaffold.module.ticket.run and of tests.module.ticket.run.helpers, which are not written yet.",
    "interface": "Module src/hscaffold/module/ticket/run/gate/gate.py:\n\nclass TicketRunGate(TicketFlow), TicketFlow being hscaffold.module.ticket.flow.TicketFlow\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n- def missing_paths(self, ticket_id: str, tasks: List[PlanTask]) -> List[str]: one text `<task id>: <path>` per Markdown link of a brief whose target is in the tree neither from the project root nor from the ticket's folder, and that is not a file, nor below a folder, of any task's `files`. Web addresses, mailto links and bare fragments are left out, and a fragment is removed from a target\n- async def check(self, ticket_id: str) -> AiToolAdapter: in order, PlanApprovalGate.check, the paths, the tool. Returns the adapter that runs the agents: the one given, else TicketAgent(root).adapter_for(config)\n\ncheck raises what PlanApprovalGate.check raises (SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketPlanMissing, SETicketPlanNotApproved, SETicketPlanStale, SETicketPlanUnreadable, of hscaffold.module.ticket.exception), SETicketRunPathMissing (hscaffold.module.ticket.run.exception), and SETicketToolMissing (hscaffold.module.ticket.exception) when no tool is configured, or when `await adapter.check_available()` gives `installed` or `headless` false.\n\nHelpers of the tests, in tests/module/ticket/run/helpers.py: TICKET = \"T1.01\"; a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask; write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, which writes harness.yaml and docs/tickets/T1.01/PLAN.md.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of one worker in its worktree",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/worker/test_worker.py",
      "tests/module/ticket/run/worker/factory/test_factory.py"
    ],
    "brief": "Write `TestTaskWorker` and `TestTaskWorkerFactory`: one worker agent, run in its own worktree, that ends with a hand-off or with a problem.\n\nUse the sample Git repository of tests/core/git/sample_repository.py (`SampleRepository().create(tmp_path)`, whose path holds spaces and accents) and the stand-in AI tool of the pinned interface, written by K02.\n\nCover: the agent runs in a folder beside the checkout, never in it; the hand-off holds only the task's changes and the checkout is unchanged; the worktree starts with the uncommitted work of the checkout; an instruction reaches the prompt; each of the four agent kinds runs on its tier (parametrised: test-writer, implementer and frontend-implementer on mid, doc-writer on light), read from `requests`; a `blocked` answer gives a blocked hand-off with its entries, and one with no entry a problem; a `failed` answer, an unreadable answer and an agent that commits give a problem and no hand-off; a test-writer whose tests do not load gives a problem and leaves no pending hand-off, and an implementer's files are not loaded; after `execute()` no worktree is left, in every case, also when the run raises; `close()` is safe when `initialize()` never ran.\n\nFor the loading, subclass `TicketTestLoad` in the test to return a fixed text from `check`.\n\nSpecifications: [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [E-F5-04](docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md), [REQ-T06-04](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md). TICKET.md criteria 2, 5 and 7. Rules: AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/worker/worker.py:\n\nclass TaskWorker(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable\n- TIMEOUT_S: ClassVar[int] = 3600\n- TESTS_AGENT: ClassVar[str] = \"test-writer\"\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", logger: Optional[Logger] = None) -> None\n- worktree: Optional[Worktree]: None until initialize() creates it\n- handoff: Optional[Handoff]: the saved hand-off, of status done or blocked, None otherwise\n- problem: str: why there is no hand-off, empty when there is one\n- async def initialize(self) -> None: creates the worktree with WorktreeFolder(root, ticket_id).create(task.id)\n- async def run(self) -> None: runs the agent in the worktree, saves its hand-off with HandoffFile(root, ticket_id).save, then loads the tests of a TESTS_AGENT task that is done. Tests that do not load remove the hand-off again and become the problem\n- async def close(self) -> None: removes the worktree; safe when there is none\n\nAn SEAgentRunError, a `failed` answer, an SEHandoffCommittedError and an SEInvalidHandoffException become `problem` and are not raised. An SEGitError is raised.\n\nModule src/hscaffold/module/ticket/run/worker/factory/factory.py:\n\nclass TaskWorkerFactory(RunnableFactory[TaskWorker])\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", logger: Optional[Logger] = None) -> None\n- def create(self) -> TaskWorker\n\nUsed: TicketTestLoad of hscaffold.module.ticket.run.load.load, built with (config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None), with `skipped: Dict[str, str]` and `async def check(self, folder: Path, task: PlanTask) -> str` (empty when the tests load); WorkerPrompt of hscaffold.module.ticket.run.prompt.prompt, with `def worker(self, ticket_id: str, task: PlanTask, instruction: str = \"\") -> str`, whose text starts with the lines `Agent: <agent>`, `Ticket: <ticket>` and `Task: <id>`.\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_config(languages=None) -> HarnessConfig, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\", \"task\", \"agent\", \"folder\"}). A step may hold \"write\" {path: text}, \"checkout\" {path: text}, \"answer\" {\"status\", \"blocked-by\", \"assumptions\", \"problem\"}, \"commit\" bool and \"sleep-s\" number. With no step, each file of the task is written and the answer is done.",
    "done_when": "`uv run pytest --collect-only -q tests/module/ticket/run/worker` reports no error but the imports of hscaffold.module.ticket.run and of the two helper modules of K02, which are not written yet.",
    "interface": "Module src/hscaffold/module/ticket/run/worker/worker.py:\n\nclass TaskWorker(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable\n- TIMEOUT_S: ClassVar[int] = 3600\n- TESTS_AGENT: ClassVar[str] = \"test-writer\"\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", logger: Optional[Logger] = None) -> None\n- worktree: Optional[Worktree]: None until initialize() creates it\n- handoff: Optional[Handoff]: the saved hand-off, of status done or blocked, None otherwise\n- problem: str: why there is no hand-off, empty when there is one\n- async def initialize(self) -> None: creates the worktree with WorktreeFolder(root, ticket_id).create(task.id)\n- async def run(self) -> None: runs the agent in the worktree, saves its hand-off with HandoffFile(root, ticket_id).save, then loads the tests of a TESTS_AGENT task that is done. Tests that do not load remove the hand-off again and become the problem\n- async def close(self) -> None: removes the worktree; safe when there is none\n\nAn SEAgentRunError, a `failed` answer, an SEHandoffCommittedError and an SEInvalidHandoffException become `problem` and are not raised. An SEGitError is raised.\n\nModule src/hscaffold/module/ticket/run/worker/factory/factory.py:\n\nclass TaskWorkerFactory(RunnableFactory[TaskWorker])\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", logger: Optional[Logger] = None) -> None\n- def create(self) -> TaskWorker\n\nUsed: TicketTestLoad of hscaffold.module.ticket.run.load.load, built with (config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None), with `skipped: Dict[str, str]` and `async def check(self, folder: Path, task: PlanTask) -> str` (empty when the tests load); WorkerPrompt of hscaffold.module.ticket.run.prompt.prompt, with `def worker(self, ticket_id: str, task: PlanTask, instruction: str = \"\") -> str`, whose text starts with the lines `Agent: <agent>`, `Ticket: <ticket>` and `Task: <id>`.\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_config(languages=None) -> HarnessConfig, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\", \"task\", \"agent\", \"folder\"}). A step may hold \"write\" {path: text}, \"checkout\" {path: text}, \"answer\" {\"status\", \"blocked-by\", \"assumptions\", \"problem\"}, \"commit\" bool and \"sleep-s\" number. With no step, each file of the task is written and the answer is done.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the integration of the hand-offs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/integration/test_integration.py"
    ],
    "brief": "Write `TestTicketIntegration`: the patches of a wave integrated into the main checkout in task order, recorded in the journal, with the integrator agent called on a conflict.\n\nMake the hand-offs with the engine itself, on the sample repository of tests/core/git/sample_repository.py: `WorktreeFolder(root, TICKET).create(id)`, write files in the worktree, `HandoffFile(root, TICKET).save(worktree, HandoffStatus.DONE)`, `WorktreeFolder.remove`. Begin the journal with `JournalRecorder(root / \".git\", TICKET).begin(own_files, [task.model_dump(mode=\"json\", by_alias=True) for task in tasks])`, then `task_started` and `task_ended(id, JournalTaskState.HANDED_OFF, handoff.patch)`.\n\nCover: two hand-offs end in the working tree, nothing is staged and HEAD has not moved; both are `integrated` in the journal and their pending files are gone; a patch that touches a file of no task, or of another task, is returned as refused with its files, is not applied, is not recorded, and its pending files are removed, while the next one is integrated; a new file beside an owned file is applied, added to the journal's `own_files` and to `ownership`, and logged as an event; a task whose journal state is `blocked` is applied and stays `blocked`; on a conflict (change the checkout after the worktree was made) the integrator agent runs in the main checkout, then the task and the ones after it are recorded; an integrator that answers `failed`, or that commits, raises `SETicketRunConflictUnresolved` and the tasks integrated before are kept; an empty list does nothing.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (step 7, alternative flow 3, error flows 2 and 3), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [E-F5-04](docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md). TICKET.md criteria 1 and 4. Rules: AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/integration/integration.py:\n\nclass TicketIntegration\n- TIMEOUT_S: ClassVar[int] = 3600\n- APPENDED_EVENT: ClassVar[str] = \"{task} added {path}, appended to its files\"\n- CONFLICT_EVENT: ClassVar[str] = \"{task} conflicted on {paths}, resolved by the integrator\"\n- def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: tasks are all the tasks of the plan\n- ownership: Dict[str, List[str]]: the files of each task id, growing with the appended ones\n- async def integrate(self, task_ids: List[str]) -> Dict[str, List[str]]: integrates the pending hand-offs in the order given and returns each refused task id with its files outside its task, whose pending hand-off it removes. Records as integrated only the tasks the journal holds as handed off. Raises SETicketRunConflictUnresolved (hscaffold.module.ticket.run.exception) when the integrator does not end `done` or moves HEAD\n\nUsed: HandoffFile(root, ticket_id).integrate(tasks: List[str], ownership: Dict[str, List[str]]) -> IntegrationResult with integrated, refused, appended, conflict_task, conflict_owners and pending; JournalRecorder of hscaffold.engine.orchestrator.run.journal.journal with journal(), save(journal) and task_integrated(task_id); TicketProgressFile(folder: Path) of hscaffold.module.ticket.progress.progress with add_event(text) and events(); WorkerPrompt of hscaffold.module.ticket.run.prompt.prompt, with `def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str`, whose first line is `Agent: integrator`.\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, git(root, *arguments) -> str; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None) and `runs() -> List[Dict[str, JsonValue]]`. The steps of the integrator are under the key \"integrator\". A step may hold \"write\" {path: text}, \"checkout\" {path: text}, \"answer\" {\"status\", \"blocked-by\", \"assumptions\", \"problem\"}, \"commit\" bool and \"sleep-s\" number.",
    "done_when": "`uv run pytest --collect-only -q tests/module/ticket/run/integration/test_integration.py` reports no error but the imports of hscaffold.module.ticket.run and of the two helper modules of K02, which are not written yet.",
    "interface": "Module src/hscaffold/module/ticket/run/integration/integration.py:\n\nclass TicketIntegration\n- TIMEOUT_S: ClassVar[int] = 3600\n- APPENDED_EVENT: ClassVar[str] = \"{task} added {path}, appended to its files\"\n- CONFLICT_EVENT: ClassVar[str] = \"{task} conflicted on {paths}, resolved by the integrator\"\n- def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: tasks are all the tasks of the plan\n- ownership: Dict[str, List[str]]: the files of each task id, growing with the appended ones\n- async def integrate(self, task_ids: List[str]) -> Dict[str, List[str]]: integrates the pending hand-offs in the order given and returns each refused task id with its files outside its task, whose pending hand-off it removes. Records as integrated only the tasks the journal holds as handed off. Raises SETicketRunConflictUnresolved (hscaffold.module.ticket.run.exception) when the integrator does not end `done` or moves HEAD\n\nUsed: HandoffFile(root, ticket_id).integrate(tasks: List[str], ownership: Dict[str, List[str]]) -> IntegrationResult with integrated, refused, appended, conflict_task, conflict_owners and pending; JournalRecorder of hscaffold.engine.orchestrator.run.journal.journal with journal(), save(journal) and task_integrated(task_id); TicketProgressFile(folder: Path) of hscaffold.module.ticket.progress.progress with add_event(text) and events(); WorkerPrompt of hscaffold.module.ticket.run.prompt.prompt, with `def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str`, whose first line is `Agent: integrator`.\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, git(root, *arguments) -> str; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None) and `runs() -> List[Dict[str, JsonValue]]`. The steps of the integrator are under the key \"integrator\". A step may hold \"write\" {path: text}, \"checkout\" {path: text}, \"answer\" {\"status\", \"blocked-by\", \"assumptions\", \"problem\"}, \"commit\" bool and \"sleep-s\" number.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of one wave: parallel workers, retries and blocked tasks",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/wave/test_wave.py",
      "tests/module/ticket/run/wave/test_retry.py"
    ],
    "brief": "Write the tests of one wave of a run: `TestTicketWave` in test_wave.py and `TestTicketWaveRetry` in test_retry.py. They use the sample repository of tests/core/git/sample_repository.py, the stand-in AI tool and the helpers of the pinned interface (written by K02), and a journal begun with `JournalRecorder(root / \".git\", TICKET).begin(own_files, [task.model_dump(mode=\"json\", by_alias=True) for task in tasks])`.\n\ntest_wave.py: the tasks of a wave overlap in time (give them \"sleep-s\" and read the order of `runs()`); with `a_limit(1)` no two ever overlap; every task is integrated in the journal and its files are in the checkout, uncommitted; a hand-off left `handed-off` by a killed run is integrated with no agent run; a task the journal says is handed off and whose pending files are gone is run again; the assumptions of a hand-off reach `PROGRESS.md`; a loading that was skipped is logged as an event; no worktree is left.\n\ntest_retry.py: a task that fails once is run again with the problem in its prompt and is integrated; one that fails twice raises `SETicketRunTaskFailed`, whose text names the task and why, and the other tasks of the wave stay integrated; a patch that touches a file outside its task goes back to its task with the files named, and a second refusal stops the run; a blocked task sends each file to its owner, whose fix is integrated, then runs once more and is integrated; what the blocked task had already written is kept; a file no integrated task owns, and a task blocked twice, stop the run with the file named; no task runs more than `ATTEMPTS_MAX` times.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (steps 5 to 7, alternative flow 2, error flows 2 and 4), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [REQ-T06-01](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md), [REQ-T06-05](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md). TICKET.md criteria 1, 4 and 7. Rules: AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/wave/wave.py:\n\nclass TicketWave\n- ATTEMPTS_MAX: ClassVar[int] = 2\n- POLL_INTERVAL_S: ClassVar[float] = 1.0\n- RETRY_EVENT: ClassVar[str] = \"{task} is run again: {problem}\"\n- FIX_EVENT: ClassVar[str] = \"{owner} fixed {path} for {task}\"\n- def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, logger: Optional[Logger] = None) -> None: tasks are all the tasks of the plan\n- async def complete(self, wave: List[PlanTask]) -> None: runs the tasks of one wave at once, within the limits, until each is integrated. Raises SETicketRunTaskFailed (hscaffold.module.ticket.run.exception) when a task failed, was refused or was blocked ATTEMPTS_MAX times, or is blocked by a file that no integrated task owns, once the other hand-offs of the wave are integrated\n\nUsed:\n- TaskWorkerFactory(root, ticket_id, task, adapter, load, instruction=\"\").create() -> TaskWorker of hscaffold.module.ticket.run.worker.factory.factory; after `await worker.execute()`, `worker.handoff: Optional[Handoff]` (status done or blocked) and `worker.problem: str`\n- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration, with `ownership: Dict[str, List[str]]` and `async def integrate(self, task_ids: List[str]) -> Dict[str, List[str]]`, which returns the refused tasks with their files outside the task, removes their pending hand-offs and records as integrated the tasks the journal holds as handed off\n- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load, with `skipped: Dict[str, str]` by task id and `async def check(self, folder: Path, task: PlanTask) -> str`\n- JournalRecorder(git_dir, ticket) with journal(), begin, task_started, task_ended and task_integrated; LimitGate with may_start(running_agents: int) -> bool; TicketProgressFile(folder) with add_event, add_assumptions, events and assumptions\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_config(languages=None) -> HarnessConfig, a_limit(max_agents=8) -> LimitGate, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\": \"start\" or \"end\", \"task\", \"agent\", \"folder\"}). Each run of a task takes its next step: \"write\" {path: text}, \"checkout\" {path: text}, \"answer\" {\"status\", \"blocked-by\": [\"<path>: <change>\"], \"assumptions\", \"problem\"}, \"commit\" bool, \"sleep-s\" number. With no step left, each file of the task is written and the answer is done.",
    "done_when": "`uv run pytest --collect-only -q tests/module/ticket/run/wave` reports no error but the imports of hscaffold.module.ticket.run and of the two helper modules of K02, which are not written yet.",
    "interface": "Module src/hscaffold/module/ticket/run/wave/wave.py:\n\nclass TicketWave\n- ATTEMPTS_MAX: ClassVar[int] = 2\n- POLL_INTERVAL_S: ClassVar[float] = 1.0\n- RETRY_EVENT: ClassVar[str] = \"{task} is run again: {problem}\"\n- FIX_EVENT: ClassVar[str] = \"{owner} fixed {path} for {task}\"\n- def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, logger: Optional[Logger] = None) -> None: tasks are all the tasks of the plan\n- async def complete(self, wave: List[PlanTask]) -> None: runs the tasks of one wave at once, within the limits, until each is integrated. Raises SETicketRunTaskFailed (hscaffold.module.ticket.run.exception) when a task failed, was refused or was blocked ATTEMPTS_MAX times, or is blocked by a file that no integrated task owns, once the other hand-offs of the wave are integrated\n\nUsed:\n- TaskWorkerFactory(root, ticket_id, task, adapter, load, instruction=\"\").create() -> TaskWorker of hscaffold.module.ticket.run.worker.factory.factory; after `await worker.execute()`, `worker.handoff: Optional[Handoff]` (status done or blocked) and `worker.problem: str`\n- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration, with `ownership: Dict[str, List[str]]` and `async def integrate(self, task_ids: List[str]) -> Dict[str, List[str]]`, which returns the refused tasks with their files outside the task, removes their pending hand-offs and records as integrated the tasks the journal holds as handed off\n- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load, with `skipped: Dict[str, str]` by task id and `async def check(self, folder: Path, task: PlanTask) -> str`\n- JournalRecorder(git_dir, ticket) with journal(), begin, task_started, task_ended and task_integrated; LimitGate with may_start(running_agents: int) -> bool; TicketProgressFile(folder) with add_event, add_assumptions, events and assumptions\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_config(languages=None) -> HarnessConfig, a_limit(max_agents=8) -> LimitGate, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\": \"start\" or \"end\", \"task\", \"agent\", \"folder\"}). Each run of a task takes its next step: \"write\" {path: text}, \"checkout\" {path: text}, \"answer\" {\"status\", \"blocked-by\": [\"<path>: <change>\"], \"assumptions\", \"problem\"}, \"commit\" bool, \"sleep-s\" number. With no step left, each file of the task is written and the answer is done.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of a whole run: three waves end to end",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/run/test_waves.py",
      "tests/module/ticket/run/factory/test_factory.py"
    ],
    "brief": "Write `TestTicketRunWaves` and `TestTicketRunFactory`: an approved plan run from its first wave to its last, with the stand-in AI tool and the helpers of the pinned interface (written by K02), on the sample repository of tests/core/git/sample_repository.py.\n\nThe sample plan has three waves: K01 test-writer, K02 implementer after K01, K03 doc-writer after K02.\n\nCover: the run ends with exit code 0, every file of the plan in the working tree, nothing staged, no new commit, and every task `integrated` in the journal of `.git`; the test-writer ended before the implementer started, read from `runs()`; two tasks that share a file, arranged by `PlanArrangement().arrange(tasks)` before the plan is written, never overlap; each agent's request is on the tier of its kind (`requests`: mid, mid, light); the journal's `own_files` start with the ticket's folder and hold the files of the plan; `PROGRESS.md` has one `Wave <n>: <done> of <total> done` event per wave; a later wave's worker sees the files of the wave before; `PLAN.md` is unchanged byte for byte; no worktree and no `*.patch` file is left beside the checkout or in the pending folder. For the factory: `create()` gives a new `TicketRun` each time, with the arguments given.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (main flow, acceptance criteria 1, 2 and 6), [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md) step 2, [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md). TICKET.md criteria 1, 2, 3, 5 and 7. Rules: AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/run.py:\n\nclass TicketRun(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable\n- RESUMED_EVENT: ClassVar[str] = \"Resumed: {done} of {total} tasks integrated\"\n- WAVE_EVENT: ClassVar[str] = \"Wave {number}: {done} of {total} done\"\n- DONE_LINE: ClassVar[str] = \"Every task of {ticket} is integrated. Its files are in the working tree, uncommitted.\"\n- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None: the adapter of the configuration, a TicketTestLoad of the configuration and LimitGate(MachineMeter()) when None\n- exit_code: ExitCode: ExitCode.FAILURE until run() has ended, then ExitCode.SUCCESS\n- async def initialize(self) -> None: the gate, the journal, then the removal of the worktrees a killed run left\n- async def run(self) -> None: the waves with work left, in order\n- async def close(self) -> None: removes every worktree of the ticket; does nothing when the gate did not pass\n\nModule src/hscaffold/module/ticket/run/factory/factory.py:\n\nclass TicketRunFactory(RunnableFactory[TicketRun])\n- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> TicketRun\n\n`await TicketRunFactory(...).create().execute()` runs the three steps and always closes. The journal is JournalRecorder(<common Git directory>, ticket_id) of hscaffold.engine.orchestrator.run.journal.journal, in hscaffold/<ID>/state.json of the Git directory.\n\nIt raises what the gate raises (SETicketPlanNotApproved and the other errors of hscaffold.module.ticket.exception, SETicketRunPathMissing), and SETicketRunTaskFailed and SETicketRunConflictUnresolved of hscaffold.module.ticket.run.exception.\n\nUsed:\n- TicketRunGate(root, console=None, adapter=None) of hscaffold.module.ticket.run.gate.gate, with `async def check(self, ticket_id: str) -> AiToolAdapter`\n- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration\n- TicketWave(root, ticket_id, tasks, adapter, recorder, integration, progress, load, limit) of hscaffold.module.ticket.run.wave.wave, with `async def complete(self, wave: List[PlanTask]) -> None`\n- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_limit(max_agents=8) -> LimitGate, write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\": \"start\" or \"end\", \"task\", \"agent\", \"folder\"}). A step may hold \"write\", \"checkout\", \"answer\", \"commit\" and \"sleep-s\". With no step, each file of the task is written and the answer is done.",
    "done_when": "`uv run pytest --collect-only -q tests/module/ticket/run/run/test_waves.py tests/module/ticket/run/factory/test_factory.py` reports no error but the imports of hscaffold.module.ticket.run and of the two helper modules of K02, which are not written yet.",
    "interface": "Module src/hscaffold/module/ticket/run/run.py:\n\nclass TicketRun(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable\n- RESUMED_EVENT: ClassVar[str] = \"Resumed: {done} of {total} tasks integrated\"\n- WAVE_EVENT: ClassVar[str] = \"Wave {number}: {done} of {total} done\"\n- DONE_LINE: ClassVar[str] = \"Every task of {ticket} is integrated. Its files are in the working tree, uncommitted.\"\n- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None: the adapter of the configuration, a TicketTestLoad of the configuration and LimitGate(MachineMeter()) when None\n- exit_code: ExitCode: ExitCode.FAILURE until run() has ended, then ExitCode.SUCCESS\n- async def initialize(self) -> None: the gate, the journal, then the removal of the worktrees a killed run left\n- async def run(self) -> None: the waves with work left, in order\n- async def close(self) -> None: removes every worktree of the ticket; does nothing when the gate did not pass\n\nModule src/hscaffold/module/ticket/run/factory/factory.py:\n\nclass TicketRunFactory(RunnableFactory[TicketRun])\n- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> TicketRun\n\n`await TicketRunFactory(...).create().execute()` runs the three steps and always closes. The journal is JournalRecorder(<common Git directory>, ticket_id) of hscaffold.engine.orchestrator.run.journal.journal, in hscaffold/<ID>/state.json of the Git directory.\n\nIt raises what the gate raises (SETicketPlanNotApproved and the other errors of hscaffold.module.ticket.exception, SETicketRunPathMissing), and SETicketRunTaskFailed and SETicketRunConflictUnresolved of hscaffold.module.ticket.run.exception.\n\nUsed:\n- TicketRunGate(root, console=None, adapter=None) of hscaffold.module.ticket.run.gate.gate, with `async def check(self, ticket_id: str) -> AiToolAdapter`\n- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration\n- TicketWave(root, ticket_id, tasks, adapter, recorder, integration, progress, load, limit) of hscaffold.module.ticket.run.wave.wave, with `async def complete(self, wave: List[PlanTask]) -> None`\n- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_limit(max_agents=8) -> LimitGate, write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\": \"start\" or \"end\", \"task\", \"agent\", \"folder\"}). A step may hold \"write\", \"checkout\", \"answer\", \"commit\" and \"sleep-s\". With no step, each file of the task is written and the answer is done.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of a run that is refused, stopped or run again",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/run/test_refusal.py",
      "tests/module/ticket/run/run/test_resume.py"
    ],
    "brief": "Write `TestTicketRunRefusal` and `TestTicketRunResume`, with the stand-in AI tool and the helpers of the pinned interface (written by K02), on the sample repository of tests/core/git/sample_repository.py.\n\ntest_refusal.py: a plan not approved raises `SETicketPlanNotApproved`, no agent ran, no journal and no file was written; the same in a folder that is no Git repository, where closing is safe; a missing path of the plan raises `SETicketRunPathMissing` before any agent; a task that fails twice raises `SETicketRunTaskFailed`, keeps the files and the journal of the waves before it, starts no later wave, keeps `exit_code` at `ExitCode.FAILURE` and leaves no worktree.\n\ntest_resume.py: a second run of a finished ticket starts no agent, changes no file of the checkout (compare a snapshot of every file outside `.git`) and exits 0; after a stop in wave 2, the next run does not run wave 1 again, adds one `Resumed` event and ends with every task integrated; a worktree left by a killed run (made with `WorktreeFolder(root, TICKET).create(\"K02\")`) is removed; a plan changed and approved again keeps the integrated tasks that did not change and runs the others; the files of the first run stay in the journal's `own_files`.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (postconditions, alternative flow 1, error flows 1, 4 and 6), [REQ-T06-05](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md). TICKET.md criteria 6, 7 and 8. Rules: AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/run.py:\n\nclass TicketRun(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable\n- RESUMED_EVENT: ClassVar[str] = \"Resumed: {done} of {total} tasks integrated\"\n- WAVE_EVENT: ClassVar[str] = \"Wave {number}: {done} of {total} done\"\n- DONE_LINE: ClassVar[str] = \"Every task of {ticket} is integrated. Its files are in the working tree, uncommitted.\"\n- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None: the adapter of the configuration, a TicketTestLoad of the configuration and LimitGate(MachineMeter()) when None\n- exit_code: ExitCode: ExitCode.FAILURE until run() has ended, then ExitCode.SUCCESS\n- async def initialize(self) -> None: the gate, the journal, then the removal of the worktrees a killed run left\n- async def run(self) -> None: the waves with work left, in order\n- async def close(self) -> None: removes every worktree of the ticket; does nothing when the gate did not pass\n\nModule src/hscaffold/module/ticket/run/factory/factory.py:\n\nclass TicketRunFactory(RunnableFactory[TicketRun])\n- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> TicketRun\n\n`await TicketRunFactory(...).create().execute()` runs the three steps and always closes. The journal is JournalRecorder(<common Git directory>, ticket_id) of hscaffold.engine.orchestrator.run.journal.journal, in hscaffold/<ID>/state.json of the Git directory.\n\nIt raises what the gate raises (SETicketPlanNotApproved and the other errors of hscaffold.module.ticket.exception, SETicketRunPathMissing), and SETicketRunTaskFailed and SETicketRunConflictUnresolved of hscaffold.module.ticket.run.exception.\n\nUsed:\n- TicketRunGate(root, console=None, adapter=None) of hscaffold.module.ticket.run.gate.gate, with `async def check(self, ticket_id: str) -> AiToolAdapter`\n- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration\n- TicketWave(root, ticket_id, tasks, adapter, recorder, integration, progress, load, limit) of hscaffold.module.ticket.run.wave.wave, with `async def complete(self, wave: List[PlanTask]) -> None`\n- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_limit(max_agents=8) -> LimitGate, write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\": \"start\" or \"end\", \"task\", \"agent\", \"folder\"}). A step may hold \"write\", \"checkout\", \"answer\", \"commit\" and \"sleep-s\". With no step, each file of the task is written and the answer is done.",
    "done_when": "`uv run pytest --collect-only -q tests/module/ticket/run/run/test_refusal.py tests/module/ticket/run/run/test_resume.py` reports no error but the imports of hscaffold.module.ticket.run and of the two helper modules of K02, which are not written yet.",
    "interface": "Module src/hscaffold/module/ticket/run/run.py:\n\nclass TicketRun(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable\n- RESUMED_EVENT: ClassVar[str] = \"Resumed: {done} of {total} tasks integrated\"\n- WAVE_EVENT: ClassVar[str] = \"Wave {number}: {done} of {total} done\"\n- DONE_LINE: ClassVar[str] = \"Every task of {ticket} is integrated. Its files are in the working tree, uncommitted.\"\n- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None: the adapter of the configuration, a TicketTestLoad of the configuration and LimitGate(MachineMeter()) when None\n- exit_code: ExitCode: ExitCode.FAILURE until run() has ended, then ExitCode.SUCCESS\n- async def initialize(self) -> None: the gate, the journal, then the removal of the worktrees a killed run left\n- async def run(self) -> None: the waves with work left, in order\n- async def close(self) -> None: removes every worktree of the ticket; does nothing when the gate did not pass\n\nModule src/hscaffold/module/ticket/run/factory/factory.py:\n\nclass TicketRunFactory(RunnableFactory[TicketRun])\n- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> TicketRun\n\n`await TicketRunFactory(...).create().execute()` runs the three steps and always closes. The journal is JournalRecorder(<common Git directory>, ticket_id) of hscaffold.engine.orchestrator.run.journal.journal, in hscaffold/<ID>/state.json of the Git directory.\n\nIt raises what the gate raises (SETicketPlanNotApproved and the other errors of hscaffold.module.ticket.exception, SETicketRunPathMissing), and SETicketRunTaskFailed and SETicketRunConflictUnresolved of hscaffold.module.ticket.run.exception.\n\nUsed:\n- TicketRunGate(root, console=None, adapter=None) of hscaffold.module.ticket.run.gate.gate, with `async def check(self, ticket_id: str) -> AiToolAdapter`\n- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration\n- TicketWave(root, ticket_id, tasks, adapter, recorder, integration, progress, load, limit) of hscaffold.module.ticket.run.wave.wave, with `async def complete(self, wave: List[PlanTask]) -> None`\n- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_limit(max_agents=8) -> LimitGate, write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\": \"start\" or \"end\", \"task\", \"agent\", \"folder\"}). A step may hold \"write\", \"checkout\", \"answer\", \"commit\" and \"sleep-s\". With no step, each file of the task is written and the answer is done.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests of the command hscaffold ticket run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/ticket/test_run.py"
    ],
    "brief": "Write `TestTicketRunCommand` in a new file: `hscaffold ticket run <ID>` called through the application, with the fixtures `project`, `invoke` and `snapshot` of tests/command/ticket/conftest.py, which you do not change.\n\nThat conftest puts a stand-in `claude` on the PATH, a script that answers the prompts of the ticket-writer and of the planner only. In your file, replace `stand_in.py` in the folder the fixture `stand_in_claude` gives by a script that answers `--version` as before, and for any other call reads the prompt, finds the line `Task: <id>`, writes the file of that task in its current folder and prints `{\"result\": \"{\\\"status\\\": \\\"done\\\"}\", \"is_error\": false}`. Write `harness.yaml` again with `languages: []` so that no test tool is called, make the project a Git repository with one commit, write the plan with `TicketPlanFile(...).write` and approve it on its first line. Set `MachineMeter.read` with pytest's `monkeypatch` to a low reading, so that a busy machine never makes the test wait.\n\nCover: an approved plan of two waves exits 0, its files are in the working tree and `git log` shows no new commit; a second call exits 0 and changes no file outside `.git`; a plan not approved exits 1 with `SETicketPlanNotApproved` and creates nothing; a ticket with no plan exits 1.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [repository layout](docs/specs/03-technical/repository-layout.md). TICKET.md criteria 1, 6 and 8. Rules: AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/command/ticket/ticket.py, class TicketCommand(LifecycleCommand), unchanged but for the body of one method:\n- def run_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar=\"ID\", help=TicketCommand.ID_HELP)]) -> None: builds the run with TicketRunFactory(self._roots().project, ticket_id).create(), executes it with asyncio.run(run.execute()), then leaves with self._leave(ctx, run.exit_code)\n\nUsed: class TicketRunFactory(RunnableFactory[TicketRun]) of hscaffold.module.ticket.run.factory.factory, `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None` and `def create(self) -> TicketRun`; class TicketRun(AsyncRunnable) of hscaffold.module.ticket.run.run with `exit_code: ExitCode`, FAILURE until the run has ended and SUCCESS then. A refusal is raised as an SETicketError of hscaffold.module.ticket.exception, with its exit code.",
    "done_when": "`uv run pytest --collect-only -q tests/command/ticket/test_run.py` collects the tests with no error. The test of the approved plan fails until K21 is done.",
    "interface": "Module src/hscaffold/command/ticket/ticket.py, class TicketCommand(LifecycleCommand), unchanged but for the body of one method:\n- def run_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar=\"ID\", help=TicketCommand.ID_HELP)]) -> None: builds the run with TicketRunFactory(self._roots().project, ticket_id).create(), executes it with asyncio.run(run.execute()), then leaves with self._leave(ctx, run.exit_code)\n\nUsed: class TicketRunFactory(RunnableFactory[TicketRun]) of hscaffold.module.ticket.run.factory.factory, `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None` and `def create(self) -> TicketRun`; class TicketRun(AsyncRunnable) of hscaffold.module.ticket.run.run with `exit_code: ExitCode`, FAILURE until the run has ended and SUCCESS then. A refusal is raised as an SETicketError of hscaffold.module.ticket.exception, with its exit code.",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Tests of the approval gate without its placeholder answer",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/approval/test_gate.py"
    ],
    "brief": "`PlanApprovalGate.answer` and its constant `NOT_BUILT` said that running a plan was not built yet. T5.07 builds the run, so both go.\n\nIn tests/module/ticket/plan/approval/test_gate.py, remove `test_answering_for_an_approved_plan_fails_and_says_nothing_was_built`, and add one test that the gate has neither `answer` nor `NOT_BUILT`. Remove the imports and the helper code nothing uses any more (`ExitCode`, and the stream of `_gate` if it is no longer read). Change no other test: `check` stays as it is.\n\nSpecifications: [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) step 2. Rules: AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/plan/approval/gate.py, class PlanApprovalGate(TicketFlow):\n- APPROVED_EVENT: ClassVar[str], DIGEST_MARK: ClassVar[str] and VOID_EVENT: ClassVar[str], unchanged\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None, unchanged\n- def check(self, ticket_id: str) -> None, unchanged\n- removed: NOT_BUILT and answer(ticket_id)",
    "done_when": "`uv run pytest tests/module/ticket/plan/approval/test_gate.py` collects with no error, and only the new test fails until K22 is done.",
    "interface": "Module src/hscaffold/module/ticket/plan/approval/gate.py, class PlanApprovalGate(TicketFlow):\n- APPROVED_EVENT: ClassVar[str], DIGEST_MARK: ClassVar[str] and VOID_EVENT: ClassVar[str], unchanged\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None, unchanged\n- def check(self, ticket_id: str) -> None, unchanged\n- removed: NOT_BUILT and answer(ticket_id)",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "The errors of a ticket run",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/__init__.py",
      "src/hscaffold/module/ticket/run/exception/__init__.py",
      "src/hscaffold/module/ticket/run/exception/ticket_run_errors.py"
    ],
    "brief": "Create the package of the run and its error family, after the model of src/hscaffold/module/ticket/exception/ticket_errors.py and its `__init__.py`.\n\nThe family has a file of its own in the run's folder, and src/hscaffold/module/ticket/exception/ stays untouched, so that T5.08, which works beside this ticket, shares no Python file with it. `src/hscaffold/module/ticket/run/__init__.py` is empty. The base class comes first in the grouped file, the others sorted by name, each with its docstring (`Raised when ...`) and its `Attributes:`.\n\nSpecifications: the error flows of [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), the errors of [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), the [repository layout](docs/specs/03-technical/repository-layout.md). Rules: AGENT.md, Exceptions.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/exception/ticket_run_errors.py. The package hscaffold.module.ticket.run.exception re-exports the four names through a sorted `__all__`.\n\n- class SETicketRunError(SETicketError): base of the family. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SETicketRunConflictUnresolved(SETicketRunError): the integrator agent did not resolve a conflict. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SETicketRunPathMissing(SETicketRunError): a path the plan reads as existing is missing. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SETicketRunTaskFailed(SETicketRunError): a task failed twice. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n\nEach is built as every SEError, with (cause: str, action: str), read back as `.cause` and `.action`. SETicketError comes from hscaffold.module.ticket.exception, ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run pytest tests/module/ticket/run/exception -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.",
    "interface": "Module src/hscaffold/module/ticket/run/exception/ticket_run_errors.py. The package hscaffold.module.ticket.run.exception re-exports the four names through a sorted `__all__`.\n\n- class SETicketRunError(SETicketError): base of the family. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SETicketRunConflictUnresolved(SETicketRunError): the integrator agent did not resolve a conflict. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SETicketRunPathMissing(SETicketRunError): a path the plan reads as existing is missing. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SETicketRunTaskFailed(SETicketRunError): a task failed twice. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n\nEach is built as every SEError, with (cause: str, action: str), read back as `.cause` and `.action`. SETicketError comes from hscaffold.module.ticket.exception, ExitCode from hscaffold.core.exception.enums.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "The prompts of the workers and of the integrator",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/prompt/__init__.py",
      "src/hscaffold/module/ticket/run/prompt/prompt.py",
      "src/hscaffold/module/ticket/run/prompt/template/worker.md",
      "src/hscaffold/module/ticket/run/prompt/template/integrator.md"
    ],
    "brief": "Write `WorkerPrompt` and its two templates, found beside the module as src/hscaffold/module/ticket/plan/planning.py finds its own (`Path(__file__).resolve().parent.joinpath(*FILE.split(\"/\"))`). Use src/hscaffold/module/ticket/plan/template/planner.md as the model of tone.\n\nThe worker's template gives the title, the brief, the files as a list, the done-when, the interface and the instruction, which is `none` on a first run and else says what to correct. It tells the agent to: work only in its current folder; change only its files (a new file beside one of them is allowed); never commit, merge, rebase, stash, reset or push and leave its changes uncommitted; never work around a wrong file of another task, but do what it can and answer `blocked` with one `<path>: <what to change>` per file; for what the specifications do not answer, take the most conservative option and give it as an assumption; when it writes tests, load them before it ends, an import of code that the interface names being the only error allowed; answer with the one JSON object and nothing else.\n\nThe integrator's template gives the task, the path of the patch that does not apply and the conflicting files with their owners. It tells the agent to write the result of the patch into those files of the current folder, the main checkout, keeping what is there, to touch no other file, and never to take one of the Git actions above.\n\n**The text of a brief is never logged.** Templates name no AI tool.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [E-F5-04](docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md). Rules: AGENT.md.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/prompt/prompt.py:\n\nclass WorkerPrompt\n- WORKER_FILE: ClassVar[str] = \"template/worker.md\"\n- INTEGRATOR_FILE: ClassVar[str] = \"template/integrator.md\"\n- NONE: ClassVar[str] = \"none\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def worker(self, ticket_id: str, task: PlanTask, instruction: str = \"\") -> str\n- def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str: patch is the path of the patch that does not apply, owners maps each conflicting path to the id of the task that owns it\n\nThe first three lines of both texts are exactly `Agent: <task.agent>` (`Agent: integrator` for the integrator), `Ticket: <ticket_id>` and `Task: <task.id>`. Both ask for one JSON object with the keys `status` (done, blocked or failed), `blocked-by` (a list of `<path>: <change>`), `assumptions` (a list) and `problem` (why it failed). The templates are beside the module and filled with TemplateRenderer().fill(path, values) of hscaffold.engine.managed.file.template.template, which raises SETemplateVariableMissing when a placeholder has no value.",
    "done_when": "`uv run pytest tests/module/ticket/run/prompt -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.",
    "interface": "Module src/hscaffold/module/ticket/run/prompt/prompt.py:\n\nclass WorkerPrompt\n- WORKER_FILE: ClassVar[str] = \"template/worker.md\"\n- INTEGRATOR_FILE: ClassVar[str] = \"template/integrator.md\"\n- NONE: ClassVar[str] = \"none\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def worker(self, ticket_id: str, task: PlanTask, instruction: str = \"\") -> str\n- def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str: patch is the path of the patch that does not apply, owners maps each conflicting path to the id of the task that owns it\n\nThe first three lines of both texts are exactly `Agent: <task.agent>` (`Agent: integrator` for the integrator), `Ticket: <ticket_id>` and `Task: <task.id>`. Both ask for one JSON object with the keys `status` (done, blocked or failed), `blocked-by` (a list of `<path>: <change>`), `assumptions` (a list) and `problem` (why it failed). The templates are beside the module and filled with TemplateRenderer().fill(path, values) of hscaffold.engine.managed.file.template.template, which raises SETemplateVariableMissing when a placeholder has no value.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "The loading of the tests a worker wrote",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/load/__init__.py",
      "src/hscaffold/module/ticket/run/load/load.py"
    ],
    "brief": "Write `TicketTestLoad`: the engine loads the tests of a test-writer in its worktree, with the commands of the project's language packs, and says whether they may be handed off.\n\nFor each pack of `PackSet.packs(config)`, take the task's files that exist in the worktree, end with one of `pack.describe().extensions` and are in a folder of `PackSet.folders(config, pack)`, written relative to that folder. No such file: nothing runs. Take the commands named by `COMMANDS` from `pack.commands(PackSet.toolchain(config, pack))`, and run each through `FixedCommandFactory`, in the pack's folder joined with the command's `working_folder`. Only the last command is judged: exit code 0, or the code of `NO_TESTS_CODES`, means loaded, else `problem` judges its output.\n\nA pack with no entry in `COMMANDS`, a command that cannot start and an `install` that fails are no fault of the agent: log a WARNING, fill `skipped` and return an empty text. **The output of a command is never logged.** Keep the patterns as compiled `ClassVar`s. Say in `Notes:` that the table stands here until the language packs give the loading command themselves.\n\nSpecifications: [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) step 6 and acceptance criterion 4, [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). Rules: AGENT.md. Do not change the language packs: another open ticket holds their files.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/load/load.py:\n\nclass TicketTestLoad\n- COMMANDS: ClassVar[Dict[str, Tuple[str, ...]]] = {\"python\": (\"test\",), \"typescript\": (\"install\", \"typecheck\")}: by pack id, the names of the commands of the pack's toolchain that load tests, in order\n- ARGUMENTS: ClassVar[Dict[str, Tuple[str, ...]]] = {\"python\": (\"--collect-only\", \"-q\")}: by pack id, the arguments added to the last command, followed by the test files; a pack with no entry gets neither\n- NO_TESTS_CODES: ClassVar[Dict[str, int]] = {\"python\": 5}: by pack id, the exit code that means the files loaded and hold no test\n- def __init__(self, config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- skipped: Dict[str, str]: by task id, one sentence saying why its tests were not loaded; empty at first\n- def problem(self, pack_id: str, output: str, files: List[str], interface: str) -> str: judges the output of a loading command that failed. An empty text when its only errors are imports the interface names, else a text that quotes the errors. python: an error line is a line starting with `E` whose text is an exception; the expected ones are `No module named 'x.y'` with x.y, or x/y, in the interface, and `cannot import name 'N' from 'x.y'` with N in the interface. typescript: an error line is `<path>(<line>,<column>): error TS<n>: <message>` of one of the files; the expected ones are `Cannot find module 'x'` and `has no exported member 'N'` with x (its leading dots and slashes removed) or N in the interface; errors of other files alone give an empty text. No error line at all gives a text with the last lines of the output\n- async def check(self, folder: Path, task: PlanTask) -> str: loads the files of the task that exist in folder, per language pack of the configuration, by the pack's extensions. An empty text when they load, when the only errors are expected, or when the loading is skipped, else the problem\n\nPackSet is hscaffold.module.setup.generation.pack.set.PackSet: packs(config) -> List[LanguagePack], toolchain(config, pack) -> str, folders(config, pack) -> List[str]. A command runs as FixedCommandFactory(argv, cwd).create() of hscaffold.engine.orchestrator.run.command.factory.factory, executed, then its `result.exit_code` and `result.output`. SEFixedCommandUnstartable (hscaffold.engine.orchestrator.run.command.exception) and an `install` that fails both end as an entry of `skipped`.",
    "done_when": "`uv run pytest tests/module/ticket/run/load -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.",
    "interface": "Module src/hscaffold/module/ticket/run/load/load.py:\n\nclass TicketTestLoad\n- COMMANDS: ClassVar[Dict[str, Tuple[str, ...]]] = {\"python\": (\"test\",), \"typescript\": (\"install\", \"typecheck\")}: by pack id, the names of the commands of the pack's toolchain that load tests, in order\n- ARGUMENTS: ClassVar[Dict[str, Tuple[str, ...]]] = {\"python\": (\"--collect-only\", \"-q\")}: by pack id, the arguments added to the last command, followed by the test files; a pack with no entry gets neither\n- NO_TESTS_CODES: ClassVar[Dict[str, int]] = {\"python\": 5}: by pack id, the exit code that means the files loaded and hold no test\n- def __init__(self, config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\n- skipped: Dict[str, str]: by task id, one sentence saying why its tests were not loaded; empty at first\n- def problem(self, pack_id: str, output: str, files: List[str], interface: str) -> str: judges the output of a loading command that failed. An empty text when its only errors are imports the interface names, else a text that quotes the errors. python: an error line is a line starting with `E` whose text is an exception; the expected ones are `No module named 'x.y'` with x.y, or x/y, in the interface, and `cannot import name 'N' from 'x.y'` with N in the interface. typescript: an error line is `<path>(<line>,<column>): error TS<n>: <message>` of one of the files; the expected ones are `Cannot find module 'x'` and `has no exported member 'N'` with x (its leading dots and slashes removed) or N in the interface; errors of other files alone give an empty text. No error line at all gives a text with the last lines of the output\n- async def check(self, folder: Path, task: PlanTask) -> str: loads the files of the task that exist in folder, per language pack of the configuration, by the pack's extensions. An empty text when they load, when the only errors are expected, or when the loading is skipped, else the problem\n\nPackSet is hscaffold.module.setup.generation.pack.set.PackSet: packs(config) -> List[LanguagePack], toolchain(config, pack) -> str, folders(config, pack) -> List[str]. A command runs as FixedCommandFactory(argv, cwd).create() of hscaffold.engine.orchestrator.run.command.factory.factory, executed, then its `result.exit_code` and `result.output`. SEFixedCommandUnstartable (hscaffold.engine.orchestrator.run.command.exception) and an `install` that fails both end as an entry of `skipped`.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "The gate of a run: approval, paths and tool",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K05",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/gate/__init__.py",
      "src/hscaffold/module/ticket/run/gate/gate.py",
      "src/hscaffold/module/ticket/plan/document/document.py"
    ],
    "brief": "Write `TicketRunGate`, what a run meets before any agent starts. It calls the approval gate already built (`PlanApprovalGate(root, console).check(ticket_id)`, src/hscaffold/module/ticket/plan/approval/gate.py), then checks the paths, then the tool, and stops at the first failure with an error that names the step.\n\nThe approval gate already refuses a graph in which two tasks of one wave own one file, so write no second check of it. Read the tasks with `TicketPlanFile(self.folder(identifier)).tasks()`. The error on the paths names every missing one with its task and tells the person to correct the plan and approve it again. The tool is checked with `await adapter.check_available()`: `installed`, then `headless`.\n\nThe start rule and the verified assignee are other tickets (T5.11, T5.23) and are not checked here; say so in `Notes:`.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (preconditions, step 2, alternative flow 5, error flow 1), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md). Rules: AGENT.md; a class that logs stores its own logger and never hands it to its base.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/gate/gate.py:\n\nclass TicketRunGate(TicketFlow), TicketFlow being hscaffold.module.ticket.flow.TicketFlow\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n- def missing_paths(self, ticket_id: str, tasks: List[PlanTask]) -> List[str]: one text `<task id>: <path>` per Markdown link of a brief whose target is in the tree neither from the project root nor from the ticket's folder, and that is not a file, nor below a folder, of any task's `files`. Web addresses, mailto links and bare fragments are left out, and a fragment is removed from a target\n- async def check(self, ticket_id: str) -> AiToolAdapter: in order, PlanApprovalGate.check, the paths, the tool. Returns the adapter that runs the agents: the one given, else TicketAgent(root).adapter_for(config)\n\ncheck raises what PlanApprovalGate.check raises (SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketPlanMissing, SETicketPlanNotApproved, SETicketPlanStale, SETicketPlanUnreadable, of hscaffold.module.ticket.exception), SETicketRunPathMissing (hscaffold.module.ticket.run.exception), and SETicketToolMissing (hscaffold.module.ticket.exception) when no tool is configured, or when `await adapter.check_available()` gives `installed` or `headless` false.\n\nHelpers of the tests, in tests/module/ticket/run/helpers.py: TICKET = \"T1.01\"; a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask; write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, which writes harness.yaml and docs/tickets/T1.01/PLAN.md.",
    "done_when": "`uv run pytest tests/module/ticket/run/gate -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.",
    "interface": "Module src/hscaffold/module/ticket/run/gate/gate.py:\n\nclass TicketRunGate(TicketFlow), TicketFlow being hscaffold.module.ticket.flow.TicketFlow\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n- def missing_paths(self, ticket_id: str, tasks: List[PlanTask]) -> List[str]: one text `<task id>: <path>` per Markdown link of a brief whose target is in the tree neither from the project root nor from the ticket's folder, and that is not a file, nor below a folder, of any task's `files`. Web addresses, mailto links and bare fragments are left out, and a fragment is removed from a target\n- async def check(self, ticket_id: str) -> AiToolAdapter: in order, PlanApprovalGate.check, the paths, the tool. Returns the adapter that runs the agents: the one given, else TicketAgent(root).adapter_for(config)\n\ncheck raises what PlanApprovalGate.check raises (SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketPlanMissing, SETicketPlanNotApproved, SETicketPlanStale, SETicketPlanUnreadable, of hscaffold.module.ticket.exception), SETicketRunPathMissing (hscaffold.module.ticket.run.exception), and SETicketToolMissing (hscaffold.module.ticket.exception) when no tool is configured, or when `await adapter.check_available()` gives `installed` or `headless` false.\n\nHelpers of the tests, in tests/module/ticket/run/helpers.py: TICKET = \"T1.01\"; a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask; write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, which writes harness.yaml and docs/tickets/T1.01/PLAN.md.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "One worker in its worktree",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K06",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/worker/__init__.py",
      "src/hscaffold/module/ticket/run/worker/worker.py",
      "src/hscaffold/module/ticket/run/worker/factory/__init__.py",
      "src/hscaffold/module/ticket/run/worker/factory/factory.py"
    ],
    "brief": "Write `TaskWorker`, one runnable per run of one task, and its factory. It only puts together what the engine already has, and changes none of it: `WorktreeFolder` (src/hscaffold/engine/orchestrator/worktree/worktree.py), `AgentRunRequestBuilder` and `AgentRunFactory` (src/hscaffold/engine/orchestrator/run/agent/), `HandoffFile` (src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py).\n\n- The request is `AgentRunRequestBuilder().build(task.id, AgentKind(task.agent), prompt, str(worktree.path), TIMEOUT_S)`: the builder gives the tier of the kind (BR-F5-10), so nothing here chooses a model.\n- The answer's `blocked-by` and `assumptions` are read from `result.output.result`, keeping only non-empty strings of a list. `AgentStatus` becomes the `HandoffStatus` of the same value with `match`/`case`.\n- **Save the hand-off before the tests are loaded**: the loading leaves caches and environments in the worktree, which must never enter the patch. When the tests do not load, call `HandoffFile.remove(task.id)` and set `problem`.\n- A `failed` answer's problem is its `problem` text, else a sentence that names the task.\n- Two workers never share a worktree: its name holds the task id.\n- **No prompt, answer or problem text is logged**, only ids, statuses and counts.\n\nSpecifications: [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [E-F5-04](docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md), [REQ-T06-04](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md). Rules: AGENT.md, Lifecycle and factories (a runnable is built only in a `factory/` folder).\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/worker/worker.py:\n\nclass TaskWorker(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable\n- TIMEOUT_S: ClassVar[int] = 3600\n- TESTS_AGENT: ClassVar[str] = \"test-writer\"\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", logger: Optional[Logger] = None) -> None\n- worktree: Optional[Worktree]: None until initialize() creates it\n- handoff: Optional[Handoff]: the saved hand-off, of status done or blocked, None otherwise\n- problem: str: why there is no hand-off, empty when there is one\n- async def initialize(self) -> None: creates the worktree with WorktreeFolder(root, ticket_id).create(task.id)\n- async def run(self) -> None: runs the agent in the worktree, saves its hand-off with HandoffFile(root, ticket_id).save, then loads the tests of a TESTS_AGENT task that is done. Tests that do not load remove the hand-off again and become the problem\n- async def close(self) -> None: removes the worktree; safe when there is none\n\nAn SEAgentRunError, a `failed` answer, an SEHandoffCommittedError and an SEInvalidHandoffException become `problem` and are not raised. An SEGitError is raised.\n\nModule src/hscaffold/module/ticket/run/worker/factory/factory.py:\n\nclass TaskWorkerFactory(RunnableFactory[TaskWorker])\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", logger: Optional[Logger] = None) -> None\n- def create(self) -> TaskWorker\n\nUsed: TicketTestLoad of hscaffold.module.ticket.run.load.load, built with (config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None), with `skipped: Dict[str, str]` and `async def check(self, folder: Path, task: PlanTask) -> str` (empty when the tests load); WorkerPrompt of hscaffold.module.ticket.run.prompt.prompt, with `def worker(self, ticket_id: str, task: PlanTask, instruction: str = \"\") -> str`, whose text starts with the lines `Agent: <agent>`, `Ticket: <ticket>` and `Task: <id>`.\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_config(languages=None) -> HarnessConfig, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\", \"task\", \"agent\", \"folder\"}). A step may hold \"write\" {path: text}, \"checkout\" {path: text}, \"answer\" {\"status\", \"blocked-by\", \"assumptions\", \"problem\"}, \"commit\" bool and \"sleep-s\" number. With no step, each file of the task is written and the answer is done.",
    "done_when": "`uv run pytest tests/module/ticket/run/worker -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.",
    "interface": "Module src/hscaffold/module/ticket/run/worker/worker.py:\n\nclass TaskWorker(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable\n- TIMEOUT_S: ClassVar[int] = 3600\n- TESTS_AGENT: ClassVar[str] = \"test-writer\"\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", logger: Optional[Logger] = None) -> None\n- worktree: Optional[Worktree]: None until initialize() creates it\n- handoff: Optional[Handoff]: the saved hand-off, of status done or blocked, None otherwise\n- problem: str: why there is no hand-off, empty when there is one\n- async def initialize(self) -> None: creates the worktree with WorktreeFolder(root, ticket_id).create(task.id)\n- async def run(self) -> None: runs the agent in the worktree, saves its hand-off with HandoffFile(root, ticket_id).save, then loads the tests of a TESTS_AGENT task that is done. Tests that do not load remove the hand-off again and become the problem\n- async def close(self) -> None: removes the worktree; safe when there is none\n\nAn SEAgentRunError, a `failed` answer, an SEHandoffCommittedError and an SEInvalidHandoffException become `problem` and are not raised. An SEGitError is raised.\n\nModule src/hscaffold/module/ticket/run/worker/factory/factory.py:\n\nclass TaskWorkerFactory(RunnableFactory[TaskWorker])\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", logger: Optional[Logger] = None) -> None\n- def create(self) -> TaskWorker\n\nUsed: TicketTestLoad of hscaffold.module.ticket.run.load.load, built with (config: HarnessConfig, packs: Optional[PackSet] = None, logger: Optional[Logger] = None), with `skipped: Dict[str, str]` and `async def check(self, folder: Path, task: PlanTask) -> str` (empty when the tests load); WorkerPrompt of hscaffold.module.ticket.run.prompt.prompt, with `def worker(self, ticket_id: str, task: PlanTask, instruction: str = \"\") -> str`, whose text starts with the lines `Agent: <agent>`, `Ticket: <ticket>` and `Task: <id>`.\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_config(languages=None) -> HarnessConfig, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\", \"task\", \"agent\", \"folder\"}). A step may hold \"write\" {path: text}, \"checkout\" {path: text}, \"answer\" {\"status\", \"blocked-by\", \"assumptions\", \"problem\"}, \"commit\" bool and \"sleep-s\" number. With no step, each file of the task is written and the answer is done.",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "The integration of the hand-offs",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K07",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/integration/__init__.py",
      "src/hscaffold/module/ticket/run/integration/integration.py"
    ],
    "brief": "Write `TicketIntegration`, which puts the pending hand-offs into the main checkout through `HandoffFile.integrate` (src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py, not changed) and records what happened.\n\nAfter each call of the engine's `integrate`:\n- each integrated task that the journal holds as `handed-off` is recorded with `recorder.task_integrated(id)`. A task already integrated (a fix by its owner) and a blocked one (its partial work) are applied and not recorded;\n- each appended file is added to `ownership`, to the journal's `own_files` (`recorder.save(journal.model_copy(update={\"own_files\": [...]}))`) and to the events. `PLAN.md` is never written, so the approval stays;\n- each refused task is kept for the answer and its pending hand-off removed, since its task is run again;\n- on a conflict, run the integrator in the main checkout: kind `AgentKind.INTEGRATOR`, prompt of `WorkerPrompt.integrator` with the path of the pending patch, `worktree=str(root)`. Read HEAD with `GitProcess` before and after: when it moved, or when the agent does not end `done`, raise `SETicketRunConflictUnresolved`, which names the task and the files. An SEAgentRunError becomes the same error, its cause kept. When it is resolved, remove the pending hand-off, record the task, write the event, then go on with the `pending` tasks of the result.\n\n**Nothing here stages, commits or moves HEAD.**\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (step 7, alternative flow 3, error flows 2 and 3), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) (Exceptions), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-04](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md). Rules: AGENT.md.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/integration/integration.py:\n\nclass TicketIntegration\n- TIMEOUT_S: ClassVar[int] = 3600\n- APPENDED_EVENT: ClassVar[str] = \"{task} added {path}, appended to its files\"\n- CONFLICT_EVENT: ClassVar[str] = \"{task} conflicted on {paths}, resolved by the integrator\"\n- def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: tasks are all the tasks of the plan\n- ownership: Dict[str, List[str]]: the files of each task id, growing with the appended ones\n- async def integrate(self, task_ids: List[str]) -> Dict[str, List[str]]: integrates the pending hand-offs in the order given and returns each refused task id with its files outside its task, whose pending hand-off it removes. Records as integrated only the tasks the journal holds as handed off. Raises SETicketRunConflictUnresolved (hscaffold.module.ticket.run.exception) when the integrator does not end `done` or moves HEAD\n\nUsed: HandoffFile(root, ticket_id).integrate(tasks: List[str], ownership: Dict[str, List[str]]) -> IntegrationResult with integrated, refused, appended, conflict_task, conflict_owners and pending; JournalRecorder of hscaffold.engine.orchestrator.run.journal.journal with journal(), save(journal) and task_integrated(task_id); TicketProgressFile(folder: Path) of hscaffold.module.ticket.progress.progress with add_event(text) and events(); WorkerPrompt of hscaffold.module.ticket.run.prompt.prompt, with `def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str`, whose first line is `Agent: integrator`.\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, git(root, *arguments) -> str; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None) and `runs() -> List[Dict[str, JsonValue]]`. The steps of the integrator are under the key \"integrator\". A step may hold \"write\" {path: text}, \"checkout\" {path: text}, \"answer\" {\"status\", \"blocked-by\", \"assumptions\", \"problem\"}, \"commit\" bool and \"sleep-s\" number.",
    "done_when": "`uv run pytest tests/module/ticket/run/integration -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.",
    "interface": "Module src/hscaffold/module/ticket/run/integration/integration.py:\n\nclass TicketIntegration\n- TIMEOUT_S: ClassVar[int] = 3600\n- APPENDED_EVENT: ClassVar[str] = \"{task} added {path}, appended to its files\"\n- CONFLICT_EVENT: ClassVar[str] = \"{task} conflicted on {paths}, resolved by the integrator\"\n- def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: tasks are all the tasks of the plan\n- ownership: Dict[str, List[str]]: the files of each task id, growing with the appended ones\n- async def integrate(self, task_ids: List[str]) -> Dict[str, List[str]]: integrates the pending hand-offs in the order given and returns each refused task id with its files outside its task, whose pending hand-off it removes. Records as integrated only the tasks the journal holds as handed off. Raises SETicketRunConflictUnresolved (hscaffold.module.ticket.run.exception) when the integrator does not end `done` or moves HEAD\n\nUsed: HandoffFile(root, ticket_id).integrate(tasks: List[str], ownership: Dict[str, List[str]]) -> IntegrationResult with integrated, refused, appended, conflict_task, conflict_owners and pending; JournalRecorder of hscaffold.engine.orchestrator.run.journal.journal with journal(), save(journal) and task_integrated(task_id); TicketProgressFile(folder: Path) of hscaffold.module.ticket.progress.progress with add_event(text) and events(); WorkerPrompt of hscaffold.module.ticket.run.prompt.prompt, with `def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str`, whose first line is `Agent: integrator`.\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, git(root, *arguments) -> str; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None) and `runs() -> List[Dict[str, JsonValue]]`. The steps of the integrator are under the key \"integrator\". A step may hold \"write\" {path: text}, \"checkout\" {path: text}, \"answer\" {\"status\", \"blocked-by\", \"assumptions\", \"problem\"}, \"commit\" bool and \"sleep-s\" number.",
    "wave": 4
  },
  {
    "id": "K19",
    "title": "One wave: parallel workers, retries and blocked tasks",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/wave/__init__.py",
      "src/hscaffold/module/ticket/run/wave/wave.py"
    ],
    "brief": "Write `TicketWave`, which takes the tasks of one wave from their start to their integration, in rounds.\n\n1. A task the journal holds as `handed-off`, whose pending record loads and is `done`, is integrated without an agent. An SEHandoffMissingError or SEHandoffUnreadableError means it is run again.\n2. The other tasks run at once. Each waits while `limit.may_start(running)` is false, sleeping `POLL_INTERVAL_S`, with no `await` between that check and the count. Around each worker: `recorder.task_started(id)`, then `task_ended` with `handed-off` and the patch, `blocked` or `failed`. Gather with `return_exceptions=True`, so that every worker has closed its worktree before an error is raised again.\n3. The hand-offs are integrated in task order in one call, the partial work of the blocked tasks included. A refused task gets an instruction that names its files outside the task.\n4. For each blocked task, group its entries `<path>: <change>` by the task whose `ownership` holds the path. An owner the journal holds as integrated runs once more with the entries as its instruction, then is integrated; its journal entry is left alone. An entry of its own file only makes the task run again. A path with no such owner stops the task.\n5. A task that failed, was refused or was blocked runs again with the problem as its instruction, until it has run `ATTEMPTS_MAX` times. Then, once the other hand-offs are integrated, raise `SETicketRunTaskFailed`, naming each such task and why, its action being to correct the cause and run the ticket again.\n\nEvents go to `PROGRESS.md` through `progress`: a retry, a fix, and each sentence of `load.skipped` once. The assumptions of each hand-off go through `add_assumptions`. The class holds no `run` method, as it is no runnable.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (steps 5 to 7, alternative flows 2 and 4, error flows 2 and 4), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [REQ-T06-01](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md), [REQ-T06-05](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md). Rules: AGENT.md.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/wave/wave.py:\n\nclass TicketWave\n- ATTEMPTS_MAX: ClassVar[int] = 2\n- POLL_INTERVAL_S: ClassVar[float] = 1.0\n- RETRY_EVENT: ClassVar[str] = \"{task} is run again: {problem}\"\n- FIX_EVENT: ClassVar[str] = \"{owner} fixed {path} for {task}\"\n- def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, logger: Optional[Logger] = None) -> None: tasks are all the tasks of the plan\n- async def complete(self, wave: List[PlanTask]) -> None: runs the tasks of one wave at once, within the limits, until each is integrated. Raises SETicketRunTaskFailed (hscaffold.module.ticket.run.exception) when a task failed, was refused or was blocked ATTEMPTS_MAX times, or is blocked by a file that no integrated task owns, once the other hand-offs of the wave are integrated\n\nUsed:\n- TaskWorkerFactory(root, ticket_id, task, adapter, load, instruction=\"\").create() -> TaskWorker of hscaffold.module.ticket.run.worker.factory.factory; after `await worker.execute()`, `worker.handoff: Optional[Handoff]` (status done or blocked) and `worker.problem: str`\n- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration, with `ownership: Dict[str, List[str]]` and `async def integrate(self, task_ids: List[str]) -> Dict[str, List[str]]`, which returns the refused tasks with their files outside the task, removes their pending hand-offs and records as integrated the tasks the journal holds as handed off\n- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load, with `skipped: Dict[str, str]` by task id and `async def check(self, folder: Path, task: PlanTask) -> str`\n- JournalRecorder(git_dir, ticket) with journal(), begin, task_started, task_ended and task_integrated; LimitGate with may_start(running_agents: int) -> bool; TicketProgressFile(folder) with add_event, add_assumptions, events and assumptions\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_config(languages=None) -> HarnessConfig, a_limit(max_agents=8) -> LimitGate, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\": \"start\" or \"end\", \"task\", \"agent\", \"folder\"}). Each run of a task takes its next step: \"write\" {path: text}, \"checkout\" {path: text}, \"answer\" {\"status\", \"blocked-by\": [\"<path>: <change>\"], \"assumptions\", \"problem\"}, \"commit\" bool, \"sleep-s\" number. With no step left, each file of the task is written and the answer is done.",
    "done_when": "`uv run pytest tests/module/ticket/run/wave -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.",
    "interface": "Module src/hscaffold/module/ticket/run/wave/wave.py:\n\nclass TicketWave\n- ATTEMPTS_MAX: ClassVar[int] = 2\n- POLL_INTERVAL_S: ClassVar[float] = 1.0\n- RETRY_EVENT: ClassVar[str] = \"{task} is run again: {problem}\"\n- FIX_EVENT: ClassVar[str] = \"{owner} fixed {path} for {task}\"\n- def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, logger: Optional[Logger] = None) -> None: tasks are all the tasks of the plan\n- async def complete(self, wave: List[PlanTask]) -> None: runs the tasks of one wave at once, within the limits, until each is integrated. Raises SETicketRunTaskFailed (hscaffold.module.ticket.run.exception) when a task failed, was refused or was blocked ATTEMPTS_MAX times, or is blocked by a file that no integrated task owns, once the other hand-offs of the wave are integrated\n\nUsed:\n- TaskWorkerFactory(root, ticket_id, task, adapter, load, instruction=\"\").create() -> TaskWorker of hscaffold.module.ticket.run.worker.factory.factory; after `await worker.execute()`, `worker.handoff: Optional[Handoff]` (status done or blocked) and `worker.problem: str`\n- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration, with `ownership: Dict[str, List[str]]` and `async def integrate(self, task_ids: List[str]) -> Dict[str, List[str]]`, which returns the refused tasks with their files outside the task, removes their pending hand-offs and records as integrated the tasks the journal holds as handed off\n- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load, with `skipped: Dict[str, str]` by task id and `async def check(self, folder: Path, task: PlanTask) -> str`\n- JournalRecorder(git_dir, ticket) with journal(), begin, task_started, task_ended and task_integrated; LimitGate with may_start(running_agents: int) -> bool; TicketProgressFile(folder) with add_event, add_assumptions, events and assumptions\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_config(languages=None) -> HarnessConfig, a_limit(max_agents=8) -> LimitGate, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\": \"start\" or \"end\", \"task\", \"agent\", \"folder\"}). Each run of a task takes its next step: \"write\" {path: text}, \"checkout\" {path: text}, \"answer\" {\"status\", \"blocked-by\": [\"<path>: <change>\"], \"assumptions\", \"problem\"}, \"commit\" bool, \"sleep-s\" number. With no step left, each file of the task is written and the answer is done.",
    "wave": 5
  },
  {
    "id": "K20",
    "title": "The whole run: gate, journal, waves and clean-up",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09",
      "K10",
      "K16",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/run.py",
      "src/hscaffold/module/ticket/run/factory/__init__.py",
      "src/hscaffold/module/ticket/run/factory/factory.py"
    ],
    "brief": "Write `TicketRun`, the runnable behind `hscaffold ticket run`, and its factory.\n\n`initialize()`:\n1. `TicketFlow(root, console)` checks the ID, then `TicketRunGate(...).check(id)` gives the adapter. **Nothing but the approval event is written before the gate passes.**\n2. Read the tasks and the waves of `TicketPlanFile`. Find the common Git directory from `await HandoffFile(root, id).folder()`, which is `<Git directory>/hscaffold/<ID>/pending`.\n3. Begin the journal with the own files (`docs/tickets/<ID>/`, then each file of the plan once) and the tasks as `task.model_dump(mode=\"json\", by_alias=True)`. On `SEJournalPlanChanged` the person has approved the new plan, since the gate passed: call `adopt_plan` with the own files of the old journal kept.\n4. `WorktreeFolder(root, id).remove_all()` removes what a killed run left. When the journal existed and holds work left, add `RESUMED_EVENT`.\n\n`run()`: for each wave in order, leave out the tasks the journal lists as integrated, skip a wave with none left, print its start, `await TicketWave(...).complete(left)`, then write `WAVE_EVENT` with the wave's number in the plan. At the end print `DONE_LINE` and set `exit_code` to `ExitCode.SUCCESS`. When every task was integrated already, print the line and write no file.\n\n`close()`: `remove_all()` of the worktrees once the gate passed, else nothing. It must not hide the error of a failed run: log a WARNING when the clean-up itself fails during a failure.\n\nThe done check, the review and the commit are T5.08 to T5.10: call none. Print through `TerminalConsole.line` as the other flows of src/hscaffold/module/ticket/ do.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), [REQ-T06-05](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md). Rules: AGENT.md, Lifecycle and factories.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/run/run.py:\n\nclass TicketRun(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable\n- RESUMED_EVENT: ClassVar[str] = \"Resumed: {done} of {total} tasks integrated\"\n- WAVE_EVENT: ClassVar[str] = \"Wave {number}: {done} of {total} done\"\n- DONE_LINE: ClassVar[str] = \"Every task of {ticket} is integrated. Its files are in the working tree, uncommitted.\"\n- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None: the adapter of the configuration, a TicketTestLoad of the configuration and LimitGate(MachineMeter()) when None\n- exit_code: ExitCode: ExitCode.FAILURE until run() has ended, then ExitCode.SUCCESS\n- async def initialize(self) -> None: the gate, the journal, then the removal of the worktrees a killed run left\n- async def run(self) -> None: the waves with work left, in order\n- async def close(self) -> None: removes every worktree of the ticket; does nothing when the gate did not pass\n\nModule src/hscaffold/module/ticket/run/factory/factory.py:\n\nclass TicketRunFactory(RunnableFactory[TicketRun])\n- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> TicketRun\n\n`await TicketRunFactory(...).create().execute()` runs the three steps and always closes. The journal is JournalRecorder(<common Git directory>, ticket_id) of hscaffold.engine.orchestrator.run.journal.journal, in hscaffold/<ID>/state.json of the Git directory.\n\nIt raises what the gate raises (SETicketPlanNotApproved and the other errors of hscaffold.module.ticket.exception, SETicketRunPathMissing), and SETicketRunTaskFailed and SETicketRunConflictUnresolved of hscaffold.module.ticket.run.exception.\n\nUsed:\n- TicketRunGate(root, console=None, adapter=None) of hscaffold.module.ticket.run.gate.gate, with `async def check(self, ticket_id: str) -> AiToolAdapter`\n- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration\n- TicketWave(root, ticket_id, tasks, adapter, recorder, integration, progress, load, limit) of hscaffold.module.ticket.run.wave.wave, with `async def complete(self, wave: List[PlanTask]) -> None`\n- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_limit(max_agents=8) -> LimitGate, write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\": \"start\" or \"end\", \"task\", \"agent\", \"folder\"}). A step may hold \"write\", \"checkout\", \"answer\", \"commit\" and \"sleep-s\". With no step, each file of the task is written and the answer is done.",
    "done_when": "`uv run pytest tests/module/ticket/run -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.",
    "interface": "Module src/hscaffold/module/ticket/run/run.py:\n\nclass TicketRun(AsyncRunnable), AsyncRunnable being hscaffold.core.runnable.asynchronous.AsyncRunnable\n- RESUMED_EVENT: ClassVar[str] = \"Resumed: {done} of {total} tasks integrated\"\n- WAVE_EVENT: ClassVar[str] = \"Wave {number}: {done} of {total} done\"\n- DONE_LINE: ClassVar[str] = \"Every task of {ticket} is integrated. Its files are in the working tree, uncommitted.\"\n- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None: the adapter of the configuration, a TicketTestLoad of the configuration and LimitGate(MachineMeter()) when None\n- exit_code: ExitCode: ExitCode.FAILURE until run() has ended, then ExitCode.SUCCESS\n- async def initialize(self) -> None: the gate, the journal, then the removal of the worktrees a killed run left\n- async def run(self) -> None: the waves with work left, in order\n- async def close(self) -> None: removes every worktree of the ticket; does nothing when the gate did not pass\n\nModule src/hscaffold/module/ticket/run/factory/factory.py:\n\nclass TicketRunFactory(RunnableFactory[TicketRun])\n- def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None\n- def create(self) -> TicketRun\n\n`await TicketRunFactory(...).create().execute()` runs the three steps and always closes. The journal is JournalRecorder(<common Git directory>, ticket_id) of hscaffold.engine.orchestrator.run.journal.journal, in hscaffold/<ID>/state.json of the Git directory.\n\nIt raises what the gate raises (SETicketPlanNotApproved and the other errors of hscaffold.module.ticket.exception, SETicketRunPathMissing), and SETicketRunTaskFailed and SETicketRunConflictUnresolved of hscaffold.module.ticket.run.exception.\n\nUsed:\n- TicketRunGate(root, console=None, adapter=None) of hscaffold.module.ticket.run.gate.gate, with `async def check(self, ticket_id: str) -> AiToolAdapter`\n- TicketIntegration(root, ticket_id, tasks, recorder, progress, adapter) of hscaffold.module.ticket.run.integration.integration\n- TicketWave(root, ticket_id, tasks, adapter, recorder, integration, progress, load, limit) of hscaffold.module.ticket.run.wave.wave, with `async def complete(self, wave: List[PlanTask]) -> None`\n- TicketTestLoad(config, packs=None) of hscaffold.module.ticket.run.load.load\n\nHelpers of the tests: tests/module/ticket/run/helpers.py with TICKET = \"T1.01\", a_task(task_id, agent=\"implementer\", depends_on=None, files=None, brief=\"\", interface=\"\") -> PlanTask, a_limit(max_agents=8) -> LimitGate, write_approved_plan(root, tasks, approved=True) -> TicketPlanFile, git(root, *arguments) -> str, worktrees(root) -> List[str]; tests/module/ticket/run/stand_in_worker.py with class StandInWorkerAdapter(folder: Path, checkout: Path, tasks: List[PlanTask], steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None), its `requests: List[AgentRequest]` and `runs() -> List[Dict[str, JsonValue]]` ({\"event\": \"start\" or \"end\", \"task\", \"agent\", \"folder\"}). A step may hold \"write\", \"checkout\", \"answer\", \"commit\" and \"sleep-s\". With no step, each file of the task is written and the answer is done.",
    "wave": 6
  },
  {
    "id": "K21",
    "title": "The command hscaffold ticket run calls the run",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K20"
    ],
    "files": [
      "src/hscaffold/command/ticket/ticket.py"
    ],
    "brief": "In src/hscaffold/command/ticket/ticket.py, make `run_ticket` build the run through its factory, execute it with `asyncio.run` and leave with its exit code, in place of `PlanApprovalGate(...).answer(ticket_id)`. Remove the import of the gate, and say in the docstring and in `RUN_HELP` what the command does: run the approved plan wave by wave and leave the files uncommitted.\n\nThe command class holds no logic: no branch, loop, `try`, `with` or comprehension. The names, the arguments and the other sub-commands stay. There is no `--force` option, since the start rule it lifts is T5.11.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) (trigger, commands), the [repository layout](docs/specs/03-technical/repository-layout.md) (`command` calls `module`). Rules: the Harness-Scaffold section of AGENT.md on the command line.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/command/ticket/ticket.py, class TicketCommand(LifecycleCommand), unchanged but for the body of one method:\n- def run_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar=\"ID\", help=TicketCommand.ID_HELP)]) -> None: builds the run with TicketRunFactory(self._roots().project, ticket_id).create(), executes it with asyncio.run(run.execute()), then leaves with self._leave(ctx, run.exit_code)\n\nUsed: class TicketRunFactory(RunnableFactory[TicketRun]) of hscaffold.module.ticket.run.factory.factory, `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None` and `def create(self) -> TicketRun`; class TicketRun(AsyncRunnable) of hscaffold.module.ticket.run.run with `exit_code: ExitCode`, FAILURE until the run has ended and SUCCESS then. A refusal is raised as an SETicketError of hscaffold.module.ticket.exception, with its exit code.",
    "done_when": "`uv run pytest tests/command -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing new.",
    "interface": "Module src/hscaffold/command/ticket/ticket.py, class TicketCommand(LifecycleCommand), unchanged but for the body of one method:\n- def run_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar=\"ID\", help=TicketCommand.ID_HELP)]) -> None: builds the run with TicketRunFactory(self._roots().project, ticket_id).create(), executes it with asyncio.run(run.execute()), then leaves with self._leave(ctx, run.exit_code)\n\nUsed: class TicketRunFactory(RunnableFactory[TicketRun]) of hscaffold.module.ticket.run.factory.factory, `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, logger: Optional[Logger] = None) -> None` and `def create(self) -> TicketRun`; class TicketRun(AsyncRunnable) of hscaffold.module.ticket.run.run with `exit_code: ExitCode`, FAILURE until the run has ended and SUCCESS then. A refusal is raised as an SETicketError of hscaffold.module.ticket.exception, with its exit code.",
    "wave": 7
  },
  {
    "id": "K22",
    "title": "Remove the placeholder answer of the approval gate",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/approval/gate.py"
    ],
    "brief": "Remove `PlanApprovalGate.answer`, its constant `NOT_BUILT`, its line under `Attributes:` and the imports nothing uses any more (`ExitCode`, `LineKind`). The run of T5.07 calls `check` only, through its own gate. Change nothing of `check`, of the events or of the fingerprint.\n\nSpecifications: [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) step 2. Rules: AGENT.md.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/ticket/plan/approval/gate.py, class PlanApprovalGate(TicketFlow):\n- APPROVED_EVENT: ClassVar[str], DIGEST_MARK: ClassVar[str] and VOID_EVENT: ClassVar[str], unchanged\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None, unchanged\n- def check(self, ticket_id: str) -> None, unchanged\n- removed: NOT_BUILT and answer(ticket_id)",
    "done_when": "`uv run pytest tests/module/ticket tests/command/ticket -n 2` and `uv run pytest tests/convention -n 2` pass, and no Python file of src/hscaffold names NOT_BUILT.",
    "interface": "Module src/hscaffold/module/ticket/plan/approval/gate.py, class PlanApprovalGate(TicketFlow):\n- APPROVED_EVENT: ClassVar[str], DIGEST_MARK: ClassVar[str] and VOID_EVENT: ClassVar[str], unchanged\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None, unchanged\n- def check(self, ticket_id: str) -> None, unchanged\n- removed: NOT_BUILT and answer(ticket_id)",
    "wave": 8
  },
  {
    "id": "K24",
    "title": "README and graph of the command layer",
    "agent": "doc-writer",
    "depends_on": [
      "K21"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update src/hscaffold/command/README.md for `hscaffold ticket run`, with the `readme` skill, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`.\n\nThe README says that the run of the approved plan comes with T5.07, draws `TicketCommand.run_ticket` calling `PlanApprovalGate.answer`, and describes that call in the section of the `ticket` command. Correct the three: `run_ticket` builds a `TicketRun` through `TicketRunFactory` of src/hscaffold/module/ticket/run/, executes it and leaves with its exit code: 0 when every task is integrated, 1 for a plan not approved or a task that failed twice, 2 for a configuration or a tool that cannot be used. Say that the files are left uncommitted. Read src/hscaffold/command/ticket/ticket.py first and change nothing else of the page.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), the [repository layout](docs/specs/03-technical/repository-layout.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md), AGENT.md, READMEs.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 8
  },
  {
    "id": "K23",
    "title": "README and graph of the tickets module",
    "agent": "doc-writer",
    "depends_on": [
      "K22"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/module/ticket/.graphify/"
    ],
    "brief": "Update src/hscaffold/module/ticket/README.md for the run, with the `readme` skill, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/ticket`.\n\nRead the code of src/hscaffold/module/ticket/run/ first and state only what it does:\n- the status note: the run is built by T5.07; the done check, the review, the commit, the groups, the claim and the plan questions come later;\n- the overview table: rows for UC-F5-04, BR-F5-02, BR-F5-03, BR-F5-04 and BR-F5-10;\n- the business logic: tests first and loaded before their hand-off, one worktree and one uncommitted patch per worker, the ticket's own files only, one retry, blocked files sent to their owner, nothing done twice;\n- how it works: a section \"Running a ticket\" with its Mermaid diagram (gate, journal, waves, workers, integration, conflict, clean-up), and the gate diagram without the old `answer`;\n- the structure tree, the usage, the files each class owns, the public methods, the new exceptions with their exit codes, and the tests.\n\nRemove every sentence that says running a plan is not available. Another open ticket, T5.28, also edits this README: change only the lines this ticket needs and do not reflow the others.\n\nSpecifications: [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [FL-F5-02](docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), [BR-F5-02](docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md), AGENT.md, READMEs and Formatting and prose.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.",
    "interface": "",
    "wave": 9
  }
]
```

</details>
