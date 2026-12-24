<p align="center">
  <h1 align="center">🧰 <code>command/qa/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Typer" src="https://img.shields.io/badge/cli-Typer-009688">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The qa group of <code>hscaffold</code></b> runs the <b>QA persona fleet</b> of a project from the command line: its
  <b>personas</b>, the <b>isolation checks</b> of its runner, and the <b>replay</b> of a reported bug. Each command class
  holds <b>no logic</b>: it parses the arguments and calls a module of <a href="../../module/qa/README.md"><code>module/qa/</code></a>.
</p>

> [!NOTE]
> **Status:** the group holds three commands. `qa personas` (T8.02) and `qa doctor` (T8.04) are built. `qa replay`
> (T8.07) replays a reported bug from its fingerprint or its filed item. Their names are Proposed in the specifications
> and may change before the roadmap settles them. The command `qa judge` (T8.05) is still to come.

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

This folder is the command line of the QA persona fleet, the group `hscaffold qa`. It sits between the terminal and the
modules of [`module/qa/`](../../module/qa/README.md), in the layers of [`command/`](../README.md) (see
[the six layers](../../../../docs/technical/architecture.md#the-six-layers)). The command line is the contract of
[I-T01-01](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): the output and the
exit codes are what a person, a script or an agent reads.

The group is registered by `QaCommand` in [`qa.py`](qa.py), with one class per sub-command:

| Sub-command | Class | File | Module it calls | Specification |
| --- | --- | --- | --- | --- |
| `hscaffold qa personas` | `QaPersonasCommand` | [`personas.py`](personas.py) | `PersonaFlow` | [UC-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md) |
| `hscaffold qa doctor` | `QaDoctorCommand` | [`doctor.py`](doctor.py) | `QaDoctor` | [UC-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md) |
| `hscaffold qa replay` | `QaReplayCommand` | [`replay.py`](replay.py) | `QaReplay` | [UC-F8-06](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md) |

## 💼 Business logic

- **The fleet never sees the code.** The personas are drawn from the specifications, read-only ([BR-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)).
- **The runner is isolated before any run.** `qa doctor` checks the egress allowlist, the spec canary and the container
  runtime, and every run is refused without them ([BR-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)).
- **A bug is replayed by its script, never by an agent.** `qa replay` plays the stored script of a finding once, and the
  script alone decides the outcome ([BR-F8-02](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)).
- **The project tool is only read.** A replay given an item reads its fingerprint through the project-management adapter, and
  writes nothing to it ([BR-F8-05](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md)).

## ⚙️ How it works

Each command class is registered on a Typer group, and calls one module. Its callback, `personas`, `doctor` or `replay`,
reads the arguments, calls the module, and leaves with the exit code of the result. `QaCommand` builds the group and
adds the three sub-commands, then the group joins the application.

```mermaid
flowchart LR
    H["hscaffold qa"] --> Q["QaCommand: builds the group"]
    Q --> P["QaPersonasCommand"]
    Q --> D["QaDoctorCommand"]
    Q --> R["QaReplayCommand"]
    P --> PF["PersonaFlow"]
    D --> QD["QaDoctor"]
    R --> QR["QaReplay"]
    PF --> M["module/qa/"]
    QD --> M
    QR --> M
```

1. **The group is built.** [`QaCommand.register`](qa.py) creates the Typer group `qa` with its help, registers
   `QaPersonasCommand` and `QaReplayCommand`, and the doctor command through `QaDoctorCommand.register`, then adds the
   group to the application.
2. **`qa personas`** ([`personas.py`](personas.py)) takes `--dry-run`, which prints the table of personas and writes
   nothing. It calls `PersonaFlow`.
3. **`qa doctor`** ([`doctor.py`](doctor.py)) takes `--allowlist <file>`, and uses the shipped allowlist when the option is
   omitted. It calls `QaDoctor`, which runs the three isolation checks with the settings of the `qa-runner` section of
   [`conf/`](../../conf/README.md).
4. **`qa replay`** ([`replay.py`](replay.py)) takes the fingerprint or `--item <ref>`, with `--target <url>`,
   `--build <name>` and `--local`. It calls `QaReplay(...).replay()` through `asyncio.run`, then leaves with the exit code. The module
   reads the finding, plays its script once and records the replay, as [`module/qa/`](../../module/qa/README.md) explains.

> [!WARNING]
> **A replay does not run in the isolated runner yet.** `qa replay` refuses to play a script unless `--local` is given,
> the exception of [BR-F8-04](../../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md).
> With it, the script runs on this machine, with its files and its network, and a warning line says so. Only the
> credential variables of the `qa-runner` settings are removed from its environment. Read the script before you run it.

### Exit codes

| Command | `0` | `1` | `2` |
| --- | --- | --- | --- |
| `qa personas` | The personas are written or unchanged, or a dry run accepts every record | The module `qa` is off in `harness.yaml`, or a record was refused | `harness.yaml` is missing or invalid, or the usage is wrong |
| `qa doctor` | The three isolation checks pass | One of the checks fails | Not stated in its docstring |
| `qa replay` | Not reproduced on this build | Reproduced, or a replay failure: an unknown fingerprint, a missing script or scenario, an aborted environment, an unreadable item or script output | Neither or both of a fingerprint and `--item`, or no `--local` |

## 🕸️ Code graph

![graphify graph of qa](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command/qa
```

## 📁 Structure

```text
qa/
├── __init__.py    # Makes the folder a package
├── doctor.py      # QaDoctorCommand: the doctor command, with --allowlist, calling QaDoctor
├── personas.py    # QaPersonasCommand: the personas command, with --dry-run, calling PersonaFlow
├── qa.py          # QaCommand: the qa group, which registers personas, doctor and replay
├── replay.py      # QaReplayCommand: the replay command, with --item, --target, --build and --local, calling QaReplay
└── README.md      # This page
```

## 🚀 Usage

```bash
uv run hscaffold qa personas
uv run hscaffold qa personas --dry-run
uv run hscaffold qa doctor
uv run hscaffold qa doctor --allowlist ./egress-allowlist.txt
uv run hscaffold qa replay bug-5c0d2f19a7e3b641 --local
uv run hscaffold qa replay --item <reference> --local
uv run hscaffold qa replay bug-5c0d2f19a7e3b641 --target <url> --build <name> --local
```

Give exactly one of the fingerprint and `--item`. The fingerprint of a bug starts with `bug-`, as the bug reports of the
ledger name it.

## ✅ Testing

The tests mirror this folder in [`tests/command/qa/`](../../../../tests/command/qa/): `test_qa.py` for the group,
`test_personas.py`, `test_doctor.py` and `test_replay.py` for the commands. The end-to-end replay is in
[`tests/e2e/qa/replay/`](../../../../tests/e2e/qa/replay/).

## 📖 Related documentation

- [command](../README.md), the command line of `hscaffold`, which registers this group.
- [module/qa](../../module/qa/README.md), the modules that the three commands call.
- [model/module/qa](../../model/module/qa/README.md), the models that the modules read and write.
- [I-T01-01](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), the command line contract.
- [UC-F8-01](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md), [UC-F8-03](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md) and [UC-F8-06](../../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md): the use cases of the three commands.

---

<p align="center">⬅️ <a href="../README.md">command</a></p>
