<div align="center">

<img src="assets/logo.svg" alt="Harness-Scaffold logo, provided by the owner (D23)" width="760">

# 🧰 Harness-Scaffold

[![CI](https://github.com/gpbcom/harness-scaffold/actions/workflows/ci.yml/badge.svg)](https://github.com/gpbcom/harness-scaffold/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Licence: Apache-2.0](https://img.shields.io/badge/Licence-Apache--2.0-blue)
![uv](https://img.shields.io/badge/uv-package%20manager-261230)
![Typer](https://img.shields.io/badge/Typer-CLI-009688)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063)

**Battle-tested** AI-agent harness and **full SDLC** for **spec-driven development**, **used to build SimpleERP**:
**requirements interview**, **specifications**, **rules**, **tickets run by parallel agents**, **review**, **board**,
**GitFlow**, **release** and a **QA fleet**, for Claude Code, Codex, Gemini CLI and Cursor, in any language and on any
Git host.

[📖 User manual](docs/manual/index.md) · [🎬 Watch the demo](docs/demo/index.md) · [📊 Benchmark](docs/benchmark/index.md)

<a href="https://gpbcom.github.io/harness-scaffold/demo/" title="Watch the full video on the site, coming with the 1.0.0 release"><img src="assets/demo/hscaffold-demo.gif" alt="Terminal session of Harness-Scaffold that checks its version, runs the doctor, checks the specifications and explains a workflow" width="760"></a>

</div>

> [!NOTE]
> **Status: the engine is being built.** Its eleven phases are proposed and wait for the owner's confirmation, and
> their tickets are merged one by one. The [specifications](docs/specs/README.md) say what it will do, and the
> [roadmap](docs/specs/00-vision/roadmap/README.md) says when. Commands and features marked *coming in P<n>* do not
> exist yet; the rest already ship in the engine.

## 🧭 Table of contents

- [Overview](#-overview)
- [Key features](#-key-features)
- [Architecture](#-architecture)
- [Quick start](#-quick-start)
- [Roadmap](#-roadmap)
- [How it is built](#-how-it-is-built)
- [Project structure](#-project-structure)
- [Testing and quality](#-testing-and-quality)
- [Documentation](#-documentation)
- [Contributing](#-contributing)
- [Security](#-security)
- [Licence](#-licence)

## 🔭 Overview

Harness-Scaffold sets up, and keeps up to date, the whole harness of a project. It is the generic engine that
[SimpleERP](docs/specs/06-decisions/distribution/d31-repository-description-and-topics.md) was proven on: the harness
of SimpleERP, its rules, its tickets and its agents were written there first, and are being made generic here.

The engine is one command line, `hscaffold`, and one package, `src/hscaffold/`. Packs and adapters for each language,
Git host, project manager and AI coding tool plug into it. The engine's full design is in the
[specifications](docs/specs/README.md).

## ✨ Key features

- **Requirements interview.** A skill for the AI coding tool that writes `INTERVIEW.md`, through the `interview` command.
- **Specifications.** One page per item, each with its ID, kept in `docs/specs/`, through the `spec` command.
- **Rules and enforcers.** Every rule names what checks it, so that a rule is never only a sentence, through the `rule` command.
- **Tickets run by parallel agents.** A task graph, isolated worktrees, hand-offs and one commit per ticket
  through the `ticket` command.
- **Board and GitFlow.** The project board, through the `board` command, and the claims of tickets, through `claim`. The branches and their pruning, through `branches` and `prune`, publishing with automerge, through `publish`, and the release, through `release`.
- **QA persona fleet.** Black-box agents that test the product from the outside, through the `qa` command.
- **Read-only MCP server.** `hscaffold mcp serve` lets an AI coding tool read the board, a ticket's status and progress,
  and the diagnosis of the installation, over standard input and output, and changes nothing. It needs the optional
  extra `harness-scaffold[mcp]`, and the plugin bundle of T9.36 declares it to the AI coding tools.
- **Language packs and adapters.** A Python pack and a TypeScript pack, and adapters for the AI coding tools, Git hosts
  and project managers, all in the engine today.

## 🏗️ Architecture

The engine is one Python package, `hscaffold`, in layers: its commands call its modules, and each layer uses only the
ones below it. The language packs and the adapters are plugged in through the engine's interfaces only, and a pack or
an adapter never imports another one.

```mermaid
flowchart TD
    CLI["command/: the hscaffold command line"] --> MOD["module/: setup, lifecycle, specifications, tickets, rules"]
    MOD --> ENG["engine/: managed files, orchestrator"]
    ENG --> EXT["extension/: registry, catalogue, packs and adapters"]
    EXT --> PACKS["Language packs: python, typescript"]
    EXT --> ADAPTERS["Adapters: AI tools, Git hosts, project managers"]
    EXT --> CORE["core/: configuration, files, Git, credentials, terminal"]
    CORE --> MODELS["model/: the Pydantic models"]
```

The MCP server is the read side of the engine for an AI coding tool, and its module is described in
[`module/mcp/`](src/hscaffold/module/mcp/README.md).

The layout is described in [the repository layout](docs/specs/03-technical/repository-layout.md).

## 🚀 Quick start

### Prerequisites

- Python 3.11 or newer, and [uv](https://docs.astral.sh/uv/).
- Git. The engine works in a Git repository, and it never needs a Git host to run.

### Install

Each channel below installs the same `hscaffold` command. A channel marked *coming with the 1.0 release* is not
published yet, and its command works once that release is out.

**From a clone of this repository**, which works today. Install the project and its development tools, then prefix
each command with `uv run`:

```bash
uv sync
uv run hscaffold --version
```

**The MCP server** (optional): from the same clone, install the extra, then serve the read-only tools to an AI coding tool
over standard input and output:

```bash
uv sync --extra mcp
uv run hscaffold mcp serve
```

Without the extra, the command stops at once with one message that names `harness-scaffold[mcp]`. The plugin bundle
(T9.36) declares this command to the AI coding tools, so that they start it themselves.

**The graphical interface drivers** (optional): a project with a graphical interface photographs its screens through a
capture driver, Playwright by default. It needs the optional extra `harness-scaffold[gui]`, which no other project needs:

```bash
uv sync --extra gui
pipx install 'harness-scaffold[gui]'
```

`hscaffold doctor` reports the installed capture drivers, with their interface version, and says which one the project
uses. A project without a graphical interface installs without the extra, and nothing fails.

**Frozen binaries for every platform** (coming with the 1.0 release). Download the archive of your system from the
[releases page](https://github.com/gpbcom/harness-scaffold/releases) and unpack it.

**PyPI package** (coming with the 1.0 release):

```bash
uv tool install harness-scaffold
pipx install harness-scaffold
```

**Homebrew tap** (coming with the 1.0 release):

```bash
brew install gpbcom/tap/hscaffold
```

**winget** (coming with the 1.0 release):

```powershell
winget install --id Gpbcom.HarnessScaffold
```

**Scoop** (coming with the 1.0 release). The bucket address is set when the release pipeline publishes it:

```powershell
scoop bucket add hscaffold <bucket address>
scoop install hscaffold/hscaffold
```

**Install scripts** (coming with the 1.0 release). On Linux and macOS:

```bash
curl -fsSL https://github.com/gpbcom/harness-scaffold/releases/latest/download/install.sh | sh
```

On Windows:

```powershell
irm https://github.com/gpbcom/harness-scaffold/releases/latest/download/install.ps1 | iex
```

### First run

Check the installed version:

```bash
hscaffold --version
```

The output today:

```text
hscaffold 1.0.0
```

Then set up a project, from its folder, with `hscaffold init`:

```bash
hscaffold init
```

`hscaffold mcp serve` is the command an AI coding tool starts for the read-only MCP server. A person does not normally run it
by hand: it waits on standard input until that input closes.

`hscaffold init` sets up the harness and the skeleton of a new project. Its language packs come with P2
([the roadmap](docs/specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)).

The next step is to set up the project, as the user manual explains in [Project setup](docs/manual/f01-project-setup.md).

## 🗺️ Roadmap

The roadmap has eleven phases, each with its epics, sprints and tickets. The phases are in
[docs/specs/00-vision/roadmap/phases/](docs/specs/00-vision/roadmap/phases/README.md). A phase is *under way* when some
of its tickets are merged on `develop`, and *coming* when none is.

| Phase | Goal | Status |
| --- | --- | --- |
| [P0: Foundations](docs/specs/00-vision/roadmap/phases/01-p0-foundations.md) | The repository, its rules, its CI and the engine's core | 🔄 Under way |
| [P1: Managed files and AI coding tools](docs/specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md) | Managed files and the AI coding tools | 🔄 Under way |
| [P2: Language packs and project setup](docs/specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md) | Language packs, and `hscaffold init` | 🔄 Under way |
| [P3: Rules and specifications](docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md) | Rules, enforcers and specifications | 🔄 Under way |
| [P4: Git hosts, project management and credentials](docs/specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md) | Git hosts, project managers and credentials | 🔄 Under way |
| [P5: Orchestrator and tickets](docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) | The agent graph that runs tickets | 🔄 Under way |
| [P6: Board, GitFlow and release](docs/specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md) | The board, GitFlow and the release | 🔄 Under way |
| [P7: Project adoption](docs/specs/00-vision/roadmap/phases/08-p7-project-adoption.md) | Adopting an existing project | 🔄 Under way |
| [P8: QA persona fleet](docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md) | The black-box QA agents | 🔄 Under way |
| [P9: Distribution, documentation and 1.0](docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md) | Install channels, documentation and 1.0 | 🔄 Under way |
| [P10: SimpleERP on Harness-Scaffold](docs/specs/00-vision/roadmap/phases/11-p10-simpleerp-on-harness-scaffold.md) | SimpleERP runs on the engine | Coming |

## 🛠️ How it is built

Until the engine runs its own tickets (P5), it is built with a bootstrap harness copied from SimpleERP (D34). That
harness lives in `.claude/`, its tests in `tests/harness/`, and its CI scripts in `.github/scripts/bootstrap_ci/`. It
is removed once P5 is done.

Each ticket of the roadmap is worked in its own folder, `docs/tickets/<ID>/`, with its `TICKET.md`, its `PLAN.md`
and its review. The rules are in [docs/harness/rules/](docs/harness/rules/README.md).

## 📁 Project structure

```text
harness-scaffold/
├── pyproject.toml, uv.lock     the uv project and the console script
├── src/hscaffold/             the engine, in layers: command, module, engine, extension, core, model
│                               (its MCP server is in module/mcp/, its conf/ holds app.yaml)
├── tests/                      the tests, mirroring src/hscaffold/
├── packaging/                  the frozen binaries and the install scripts (P9)
├── docs/                       the manual, the technical documentation, the specifications and the tickets
├── assets/                     the logo, provided by the owner (D23)
├── .claude/                    the bootstrap harness (removed in P5)
└── .github/                    the CI workflows and their scripts
```

## 🧪 Testing and quality

The CI workflow, `.github/workflows/ci.yml`, runs on every push and pull request. Run the same checks locally:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests --exclude "^tests/(harness|ci)/"
uv run pytest -n 2 --ignore=tests/harness --ignore=tests/ci
```

mypy reads its settings from `[tool.mypy]` of `pyproject.toml`. Besides typed definitions, they turn on the error
codes `truthy-bool` and `unused-awaitable`, so that a coroutine used as a condition without its `await`, which is
always true, and an awaitable whose value is dropped fail the type check.

The convention tests of `tests/convention/` enforce the code shape of [AGENT.md](AGENT.md). Run one folder at a time,
for instance:

```bash
uv run pytest tests/convention -n 2
```

The bootstrap harness has its own tests, run in a job of their own on Python 3.13:

```bash
uv run pytest -n 2 tests/harness tests/ci
```

## 📚 Documentation

- The user manual, for the people who use the tool: [the manual](docs/manual/index.md) in the repository, and
  [the manual on the site](https://gpbcom.github.io/harness-scaffold/manual/), coming with the 1.0.0 release
  ([REQ-T11-03](docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md)).
- The benchmark: [the benchmark](docs/benchmark/index.md) in the repository, and
  [the benchmark on the site](https://gpbcom.github.io/harness-scaffold/benchmark/), coming with the 1.0.0 release.
- The screencast: [the demo page](docs/demo/index.md) in the repository, [the demo on the site](https://gpbcom.github.io/harness-scaffold/demo/),
  coming with the 1.0.0 release, and [the video file](https://github.com/gpbcom/harness-scaffold/releases/latest/download/hscaffold-demo.mp4),
  coming with the 1.0.0 release.
- [The technical documentation](docs/technical/README.md) for the people who change the tool.
- [The specifications](docs/specs/README.md), read-only, for what the engine does.

The [documentation site](https://gpbcom.github.io/harness-scaffold/), coming with the 1.0.0 release, is built from `docs/`
by `mkdocs.yml` at the root (D18), and it is published at each release
([REQ-T11-02](docs/specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md)).
The site also publishes the head-to-head result with BMAD and OpenSpec, in its Head-to-head section
([REQ-T11-06](docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)),
which lists every criterion the engine does not strictly win as a gap.

## 🤝 Contributing

Read [AGENT.md](AGENT.md) and [CLAUDE.md](CLAUDE.md) before you change code, and the
[specifications](docs/specs/README.md) before you change behaviour.

### 🎫 Working on tickets

Until the engine runs its own tickets (P5), Harness-Scaffold is built with a bootstrap harness copied from SimpleERP
(D34). The commands a maintainer uses, from Claude Code in the main checkout:

| Step | Command | What it does |
|---|---|---|
| 🗂️ See the board | `/board` | What is ready, planned, running, in review and done, phase by phase, and what may start next |
| 📝 Plan one ticket | `/ticket-plan T0.05` | Writes `TICKET.md` and the task graph in `PLAN.md`, then stops for approval |
| 📝 Plan a group | `/issue-plan E0.2` or `/issue-plan #46 T0.07` | Plans every ticket of an epic, a phase or a list, in parallel, then stops once for all of them |
| 🟢 Approve a group | `/tickets-approve E0.2` | Approves every plan of the group that passes `check_plan.py` (one approval for the group) |
| ⚡ Run one ticket | `/ticket-run T0.05` | Runs the approved plan; run it again after setting `**Push:** 🟢 Approved` to push the reviewed code |
| ⚡ Run a group | `/issue-run E0.2` | Starts every approved ticket the start rule allows, each other one as soon as its prerequisites are merged |
| 🔎 Check the start rule | `/tickets-check --ticket T0.05` | Prints nothing when the ticket may start |
| 🧹 Clean up | `/tickets-prune` | Removes the worktrees and branches of merged tickets (`--dry-run` shows them first) |

Once per clone, `/tickets-setup` turns on the git hooks of GitFlow. Every harness command the person runs is a skill
like these, called from the chat (D40, TKT-34): [`.claude/rules/command-skills.json`](.claude/rules/command-skills.json)
lists them with the command each one runs.

## 🔐 Security

No credential is ever written to a file or a log. Secrets are read from the system keyring or from environment
variables, through the `credentials` command, as [the credentials and safety specifications](docs/specs/03-technical/t08-credentials-and-safety/README.md)
set out. The engine has no reporting address of its own yet.

## 📜 Licence

Harness-Scaffold is licensed under the [Apache License 2.0](LICENSE).

<div align="center">

Built with the harness it describes. Logo provided by the owner ([D23](docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md)).

</div>
