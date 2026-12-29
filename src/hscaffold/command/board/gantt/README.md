<p align="center">
  <h1 align="center">🧰 <code>command/board/gantt/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Typer" src="https://img.shields.io/badge/cli-Typer-009688">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The gantt command of the board group of <code>hscaffold</code></b> draws the <b>parallel plan of the roadmap</b>: which
  tickets can run at the same time, and when the software tickets can be built. It checks the two outputs it writes,
  calibrates the agent hours of a phase from the time measured on its merged tickets, and lists the pilot tickets of a
  phase. The command class holds <b>no logic</b>: it calls
  <a href="../../../module/ticket/schedule/gantt/gantt.py"><code>RoadmapGantt</code></a> once, through
  <code>asyncio.run</code>.
</p>

> [!NOTE]
> **Status:** built by T9.58, the ticket that gives the board group its `gantt` command. The plan it draws follows
> [REQ-T04-12](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md).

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

This folder is the command `hscaffold board gantt`, one of the sub-commands of the `board` group. It sits between the
terminal and [`module/ticket/schedule/gantt/`](../../../module/ticket/README.md#drawing-the-parallel-plan), in the layers of
[`command/`](../../README.md) (see [the six layers](../../../../../docs/technical/architecture.md#the-six-layers)).
The command line is the contract of
[I-T01-01](../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): its output and
its exit codes are what a person, a script or an agent reads.

The command is registered on the `board` group by its own class, `GanttCommand`, in [`gantt.py`](gantt.py). The
requirement it serves is [REQ-T04-12](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md),
and the engine it belongs to is decided in [D63](../../../../../docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

## 💼 Business logic

- **One plan, drawn from the roadmap.** The plan reads the phase pages of the roadmap and the ticket graph, and works out
  which tickets can run together and when each software ticket starts and is merged. Its page and its chart are never
  edited by hand.
- **Two outputs, and nothing else.** The command writes the plan page, `docs/specs/00-vision/roadmap/phases/parallel-plan.md`,
  and the interactive chart, `docs/specs/00-vision/roadmap/phases/gantt/parallel-plan.html`. It writes no other file, and
  its page keeps the text between its markers as the only generated part.
- **A check writes nothing.** With `--check` the command compares both outputs with what it would draw, and fails when
  one of them is out of date. It writes nothing.
- **A calibration is measured, not guessed.** With `--calibrate P<n>` the command works out the agent hours of each size
  from the time measured on the merged tickets of the phase `P<n>`. It prints them. With `--write` it also writes them into
  the ticket graph, and only when the graph does not already hold them.
- **Pilots come first.** With `--pilots P<n>` the command lists the pilot tickets of the phase: one per kind of new area,
  run first so that the harness gaps of that area are met before the rest of the phase.
- **A refused input writes nothing.** Every input is read and every output is built before a file is written, so a
  missing page or a mistyped graph leaves the repository as it was.

## ⚙️ How it works

The command class holds no logic. Its `gantt` method takes the four options, runs `RoadmapGantt.dispatch` once through
`asyncio.run`, then leaves with the exit code the flow returned.

```mermaid
flowchart LR
    H["hscaffold board gantt"] --> G["GanttCommand.gantt"]
    G --> R["RoadmapGantt.dispatch, run by asyncio.run"]
    R --> W["write_outputs: the page and the chart"]
    R --> C["check_outputs: the stale outputs"]
    R --> K["calibrate_sizes: the hours of a phase"]
    R --> P["list_pilots: the pilots of a phase"]
    W --> F["docs/specs/00-vision/roadmap/phases/"]
    C --> F
    K --> T["ticket-graph.json"]
```

1. **The command is registered.** [`GanttCommand.register`](gantt.py) adds the `gantt` command to the `board` group, with
   its help line, and [`GanttCommand.callback`](gantt.py) gives Typer the method to run.
2. **The options are read.** [`GanttCommand.gantt`](gantt.py) takes `--check`, `--calibrate P<n>`, `--pilots P<n>` and
   `--write`. They are passed on unchanged.
3. **The flow dispatches once.** [`RoadmapGantt.dispatch`](../../../module/ticket/schedule/gantt/gantt.py) refuses the
   options that cannot go together, then runs the one branch they select: the outputs are written, checked, calibrated or
   listed.
4. **The inputs are read first.** `_inputs` reads the phase pages through `Roadmap` and the ticket graph through
   `TicketGraphFile`. The merge history and the measured times are read from the development branch only when a branch
   needs them.
5. **The outputs are compared.** `_differs` compares each output without regard to its line ends, so a CRLF checkout is
   not reported as stale.
6. **The command leaves.** [`GanttCommand._leave`](../../lifecycle/lifecycle.py) ends the process with the code.

### Exit codes

| Command | `0` | `1` | `2` |
| --- | --- | --- | --- |
| `board gantt` | The outputs are written, or are up to date, or a calibration or a pilot list is printed | A stale output under `--check` | A phase page or the graph is missing or mistyped, a phase is unknown, the options cannot go together, or a phase has no measured ticket |

### The two outputs

| Output | Holds |
| --- | --- |
| `docs/specs/00-vision/roadmap/phases/parallel-plan.md` | The plan page: its head, and the text between its markers, written by the command |
| `docs/specs/00-vision/roadmap/phases/gantt/parallel-plan.html` | The interactive Gantt chart, drawn from the template `templates/ticket/schedule/chart.html` |

A second run of `hscaffold board gantt` after a successful one changes nothing: both outputs already hold what it would
draw, so it prints that the plan is up to date and writes no file.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
gantt/
├── __init__.py    # Makes the folder a package
├── gantt.py       # GanttCommand: the gantt command, with its four options, calling RoadmapGantt once
└── README.md      # This page
```

## 🚀 Usage

Draw the plan, then check it:

```bash
uv run hscaffold board gantt
uv run hscaffold board gantt --check
```

Calibrate a phase from its measured tickets, print the hours, and write them into the ticket graph:

```bash
uv run hscaffold board gantt --calibrate P5
uv run hscaffold board gantt --calibrate P5 --write
```

List the pilot tickets of a phase:

```bash
uv run hscaffold board gantt --pilots P6
```

`--calibrate` and `--pilots` each take one phase, and cannot be given together with `--check` or with each other.
`--write` is only meaningful with `--calibrate`.

## ✅ Testing

The tests of the command are in [`tests/command/board/gantt/`](../../../../../tests/command/board/gantt/). Run them from
the repository root:

```bash
uv run pytest tests/command/board/gantt -n 2
```

## 📖 Related documentation

- [`command/board/`](../board.py), the group this command belongs to.
- [`module/ticket/schedule/`](../../../module/ticket/README.md#drawing-the-parallel-plan), the module the command calls.
- [`command/board/sync/`](../sync/README.md), the sibling command of the same group.
- [REQ-T04-12](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md),
  [I-T01-01](../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) and
  [D63](../../../../../docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

<p align="center"><sub>Part of <code>hscaffold</code>, the generic engine of the ticket harness.</sub></p>
