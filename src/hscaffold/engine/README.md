<p align="center">
  <h1 align="center">⚙️ <code>engine/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The engine</b> of <code>hscaffold</code>: what <b>writes</b> the files of a project and keeps them up to date, and
  what <b>runs</b> the agents of a ticket.
</p>

> [!NOTE]
> **Status:** `managed/` is complete for `init`, `upgrade` and `uninstall`. `orchestrator/` holds the agent runs, the
> task graph, the worktrees, the hand-offs and the limits; running a ticket from end to end comes with the next
> tickets of [P5](../../../docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`engine/` holds the two mechanisms that the [features](../module/README.md) share. It uses the
[packs and adapters](../extension/README.md) through their interfaces, and the [foundations](../core/README.md). It
knows no feature, so `init`, `upgrade` and a ticket all go through the same code. It sits in the `hscaffold` package
of the [repository layout](../../../docs/specs/03-technical/repository-layout.md).

| Folder | Holds | Specification |
| --- | --- | --- |
| [`managed/`](managed/README.md) | The files the engine writes: templates, manifest, overrides, drift | [T7](../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md) |
| [`orchestrator/`](orchestrator/README.md) | The agents the engine runs: runs, worktrees, hand-offs, limits | [T6](../../../docs/specs/03-technical/t06-orchestrator/README.md) |

## 💼 Business logic

- **The team's changes are never lost.** A managed file that the team changed is reported or merged, never silently
  replaced ([D15](../../../docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md)).
- **The engine orchestrates the agents.** The order of the tasks, the limits and the hand-offs are code, not a request
  made to an agent ([D13](../../../docs/specs/06-decisions/technical/d13-engine-orchestrator.md)).
- **One credit check for every session.** Two runs on one machine share what the provider allows
  ([D41](../../../docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    MOD["module/: init, upgrade, tickets"] --> GEN["managed/generation/: write one batch"]
    GEN --> TPL["managed/file/template/: render"]
    GEN --> OVR["managed/override/: merge the team's overrides"]
    GEN --> MAN["managed/file/manifest/: record each hash"]
    MAN --> DRIFT["managed/drift/: compare later"]
    MOD --> RUN["orchestrator/run/: agents and commands"]
    LIM["orchestrator/limit/: credit and machine"] --> RUN
    RUN --> WT["orchestrator/worktree/: one worktree per worker"]
    WT --> HAND["orchestrator/worktree/handoff/: integrate the work"]
```

1. **A batch of files is written.** [`generation.py`](managed/generation/generation.py) takes the rendered files, writes
   them and saves the manifest, so that an interrupted step is recovered the next time.
2. **The team's overrides are applied.** [`override.py`](managed/override/override.py) reads the overrides folder and
   merges each file into its target.
3. **A later change is seen.** [`drift.py`](managed/drift/drift.py) compares each managed file with the hash of the
   manifest.
4. **An agent may start.** [`gate.py`](orchestrator/limit/gate.py) says how many agents may start, from the machine's
   load and the limits of the configuration.
5. **An agent works apart.** [`worktree.py`](orchestrator/worktree/worktree.py) gives each worker its own worktree, and
   `worktree/handoff/` brings the work back, wave by wave.

## 🕸️ Code graph

![graphify graph of engine](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. The [graph report](.graphify/GRAPH_REPORT.md) lists its
communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/engine
```

## 📁 Structure

```text
src/hscaffold/engine/
├── .graphify/              # The code graph of this folder, drawn by readmes.py
├── README.md               # This page
├── __init__.py             # Makes the package importable
├── managed/
│   ├── drift/              # What changed since the files were written
│   ├── exception/          # The errors of the managed files
│   ├── file/               # The kinds of file: template, manifest, settings and .gitignore
│   ├── generation/         # The writing of one batch, its safety scan and the folders of each pack
│   └── override/           # The team's overrides, extended or merged
└── orchestrator/
    ├── limit/              # What may start: the shared credit and the machine
    ├── run/                # Agents, fixed commands, the task graph, the journal and the progress
    └── worktree/           # The worktrees, their guard and the hand-offs
```

## ✅ Testing

The tests are in `tests/engine/`, with the same folders. They write in temporary folders and run the real `git`.

```bash
uv run pytest tests/engine -n 2
```

## 📖 Related documentation

- [D54, the engine's code in layers](../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md) and [D13, the engine orchestrates the agents](../../../docs/specs/06-decisions/technical/d13-engine-orchestrator.md).
- [T6 Orchestrator](../../../docs/specs/03-technical/t06-orchestrator/README.md) and [T7 Templates and managed files](../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md).
- [The repository layout](../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
