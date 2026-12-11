<p align="center">
  <h1 align="center">🕸️ <code>orchestrator/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
</p>

<p align="center">
  <b>The orchestrator</b> turns a ticket's plan into a <b>task graph</b> split into <b>waves</b>, and runs the
  <b>fixed commands</b> the engine itself must run, with no agent and no shell, its exit code deciding the outcome.
  It is the part of Harness-Scaffold that decides what runs, in which order, and what counts as done.
</p>

> [!NOTE]
> **Status:** the task graph (`graphs/`), the fixed commands (`fixed_commands/`) and their error families
> (`exceptions/`) exist, built from the plan model of T5.01. Agent runs, worktrees, hand-offs, the journal, the limits
> and the progress come next, in T5.02 to T5.05.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The orchestrator is the layer of `src/hscaffold/` that runs a ticket. It sits above the models and the runnables, and
the `commands/` layer calls it. It imports `hscaffold.models` (the plan's tasks and agent roles, the fixed command
results), `hscaffold.exceptions` and `hscaffold.runnables`, and nothing above it imports it except the commands. The
layout is set in [the repository layout](../../../docs/specs/03-technical/repository-layout.md) (D438).

| Delivers | Specification |
| --- | --- |
| A plan's tasks, with their agent, their dependencies and their files | [E-F5-02](../../../docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) |
| A task graph checked and split into waves | [REQ-T06-01](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md) |
| Fixed commands run by the engine, their exit code deciding | [REQ-T06-03](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) |
| Planning a ticket as a task graph | [UC-F5-02](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) |
| Running a ticket in waves | [UC-F5-04](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) |

The orchestrator of the T6 capability is specified in [t06-orchestrator](../../../docs/specs/03-technical/t06-orchestrator/README.md).

## 💼 Business logic

Each rule protects the ticket from a plan that would give wrong or unsafe work. A refused graph names its tasks and
its plan field, and exits with the usage code, so the person sees what to fix before any agent starts.

| Rule | Why it matters | Source |
| --- | --- | --- |
| Tests come first: each code task depends directly on a tests task | The code is written against tests that already fail, so the work is checked, not guessed | [BR-F5-02](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md) |
| A file belongs to one task per wave | Two agents never write one file at the same time, so no change is lost | [BR-F5-03](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md) |
| A fixed command decides by its exit code only | A check passes or fails on evidence the engine keeps, never on an agent's word | [REQ-T06-03](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) |
| The waves depend on the dependencies only | The same plan always runs in the same waves, on every machine and every run | [REQ-T06-01](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md) |

## ⚙️ How it works

```mermaid
flowchart LR
    plan[PlanTask list] --> graph[TaskGraph]
    roles[AgentRole by agent kind] --> graph
    graph --> checks{Seven checks}
    checks -->|refused| graph_errors[SEGraphError]
    checks -->|valid| waves[Waves]
    command[FixedCommand] --> result[FixedCommandResult]
    factory[FixedCommandFactory] -->|create| command
    command -->|unstartable| fixed_errors[SEFixedCommandError]
```

**Task graph.** [`TaskGraph`](graphs/graph.py) takes the plan's tasks in plan order and the agent kinds with their
roles. Its `validate()` runs the checks in this order, and raises the first one that fails:

1. **Empty.** A plan with no task is refused.
2. **Duplicated id.** Two tasks with one id are refused, naming the field `id`.
3. **Unknown agent.** A task that names an agent kind the project does not define is refused, naming the field `agent`.
4. **Unknown dependency.** A task that depends on an id no task has is refused, naming the field `depends-on`.
5. **Cycle.** Tasks that lie on a dependency cycle are refused, naming the field `depends-on`.
6. **Shared file.** Two tasks of one wave that list the same file are refused, naming the field `files`.
7. **Tests first.** A code task with no tests task among its direct dependencies is refused, naming the field
   `depends-on`.

Each refusal is an [`SEGraphError`](exceptions/graph_errors.py) subclass. It keeps the ids of the tasks it is about
and the plan field it names, and its `EXIT_CODE` is the usage code.

**Waves.** `waves()` validates the graph, then gives each task a wave: 1 for a task with no dependency, and
1 + the highest wave of its dependencies otherwise. The tasks of one wave keep their plan order. The computation only
reads the dependencies, so the same plan gives the same waves on every run.

**Fixed commands.** [`FixedCommand`](fixed_commands/fixed_command.py) is a `Runnable`. Its lifecycle is:

1. **Check.** `initialize()` refuses an empty argument list, a folder that does not exist, or an executable that
   cannot be found, with `SEFixedCommandUnstartable`.
2. **Run.** `run()` starts the process with no shell, its input closed, and its output and error captured into one
   stream. The outcome is kept as a [`FixedCommandResult`](../models/fixed_commands/results/result.py), with the exit
   code and the output as evidence.
3. **Decide.** The status is `done` for exit code 0 and `failed` otherwise. A non-zero exit raises nothing: the
   evidence is kept for the report.
4. **Release.** `close()` kills the process if it still runs, and waits for it.

[`FixedCommandFactory`](fixed_commands/factories/fixed_command_factory.py) builds the commands, as every runnable is
built by a factory of its layer (`RunnableFactory[FixedCommand]`).

## 🕸️ Code graph

![graphify graph of orchestrator](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `TaskGraph` (12 edges),
`SEGraphError` (11 edges), `FixedCommand` (10 edges) and `FixedCommandFactory` (6 edges); the
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/orchestrator
```

## 📁 Structure

```text
orchestrator/
├── README.md                          # This page
├── __init__.py                        # The orchestrator package
├── exceptions/                        # The two error families
│   ├── fixed_command_errors.py        # SEFixedCommandError and SEFixedCommandUnstartable
│   ├── graph_errors.py                # SEGraphError and its seven refusals
│   └── __init__.py                    # Re-exports every error, sorted in __all__
├── fixed_commands/                    # One entity: a fixed command
│   ├── fixed_command.py               # FixedCommand, a Runnable
│   └── factories/
│       └── fixed_command_factory.py   # FixedCommandFactory, a RunnableFactory
└── graphs/                            # One entity: a task graph
    └── graph.py                       # TaskGraph: checks and waves
```

## 🚀 Usage

The orchestrator is used from Python, by the commands of `src/hscaffold/commands/` (T5.02 onwards), in this order:

```python
from pathlib import Path

from hscaffold.orchestrator.fixed_commands.factories.fixed_command_factory import FixedCommandFactory
from hscaffold.orchestrator.graphs.graph import TaskGraph

waves = TaskGraph(tasks, agent_roles).waves()
command = FixedCommandFactory(["uv", "run", "pytest", "tests/orchestrator", "-n", "2"], Path(".")).create()
command.initialize()
command.run()
print(command.result.status)
```

`tasks` is a list of `PlanTask` and `agent_roles` maps each agent kind to its `AgentRole`. A caller that needs the
outcome reads `result` after `run()`, then calls `close()` in every case.

## ✅ Testing

```bash
uv run pytest tests/orchestrator -n 2
```

The tests of this folder live in `tests/orchestrator/`, and mirror its layout. A refused graph and a failing command
are tested with real plans and real processes, never with mocks.

## 📖 Related documentation

- [t06-orchestrator](../../../docs/specs/03-technical/t06-orchestrator/README.md): the capability this folder builds.
- [E-F5-02, a plan and its task](../../../docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md).
- [BR-F5-02, the tests come first](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md).
- [BR-F5-03, a file is owned by one task per wave](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md).
- [UC-F5-02, plan a ticket as a task graph](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md).
- [UC-F5-04, run a ticket in waves](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md).
- [Platforms budget](../../../docs/specs/05-non-functional/platforms.md).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
