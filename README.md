<div align="center">

<img src="assets/logo.svg" alt="Harness-Scaffold logo (placeholder until the owner provides the logo)" width="760">

# 🧰 Harness-Scaffold

[![CI](https://github.com/gpbcom/harness-scaffold/actions/workflows/ci.yml/badge.svg)](https://github.com/gpbcom/harness-scaffold/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Licence: Apache-2.0](https://img.shields.io/badge/Licence-Apache--2.0-blue)
![uv](https://img.shields.io/badge/uv-package%20manager-261230)
![Typer](https://img.shields.io/badge/Typer-CLI-009688)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063)

**Battle-tested** AI-agent harness and **full SDLC** for **spec-driven development**, **used to build SimpleERP**: a **requirements interview**, **specifications**, **rules** and their enforcers, **tickets** run by **parallel agents**, a **review**, a **board**, **GitFlow**, a **release** and a **QA fleet**, for Claude Code, Codex, Gemini CLI, Antigravity CLI and Cursor / Grok Build.

</div>

> [!NOTE]
> **Status: the engine is being built, and it is in P0.** The [specifications](docs/specs/README.md) say what it will do,
> and the [roadmap](docs/specs/00-vision/roadmap/README.md) says when. Commands marked *coming in P<n>* do not exist yet.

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

- **Requirements interview.** A skill for the AI coding tool that writes `INTERVIEW.md` (coming in P2).
- **Specifications.** One page per item, each with its ID, kept in `docs/specs/` (coming in P3).
- **Rules and enforcers.** Every rule names what checks it, so that a rule is never only a sentence (coming in P3).
- **Tickets run by parallel agents.** A task graph, isolated worktrees, hand-offs and one commit per ticket (coming in P5).
- **Board and GitFlow.** The project board, the branches and the release, managed by the harness (coming in P6).
- **QA persona fleet.** Black-box agents that test the product from the outside (coming in P8).
- **Language packs and adapters.** A Python pack and a TypeScript pack first, and adapters for the AI coding tools, Git
  hosts and project managers (coming in P2, P4 and P1).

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

The layout is described in [the repository layout](docs/specs/03-technical/repository-layout.md).

## 🚀 Quick start

### Prerequisites

- Python 3.11 or newer, and [uv](https://docs.astral.sh/uv/).
- Git. The engine works in a Git repository, and it never needs a Git host to run.

### Install

From a clone of this repository, install the project and its development tools:

```bash
uv sync
```

Other install channels come in P9, as the distribution requirements say:

- [Frozen binaries for every platform](docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)
- [PyPI package](docs/specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md)
- [Homebrew tap](docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md)
- [winget and Scoop](docs/specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md)
- [Install scripts](docs/specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md)

### First run

Check the installed version, and list the commands:

```bash
uv run hscaffold --version
uv run hscaffold --help
```

The output today:

```text
hscaffold 0.1.0.dev0
```

Setting up a project with `hscaffold init` comes in P2 ([the roadmap](docs/specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)).

## 🗺️ Roadmap

The roadmap has eleven phases, each with its epics, sprints and tickets. The phases are in
[docs/specs/00-vision/roadmap/phases/](docs/specs/00-vision/roadmap/phases/README.md):

| Phase | Goal | Status |
| --- | --- | --- |
| [P0: Foundations](docs/specs/00-vision/roadmap/phases/01-p0-foundations.md) | The repository, its rules, its CI and the engine's core | 🔄 In progress |
| [P1: Managed files and AI coding tools](docs/specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md) | Managed files and the AI coding tools (coming) | Later |
| [P2: Language packs and project setup](docs/specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md) | Language packs, and `hscaffold init` (coming) | Later |
| [P3: Rules and specifications](docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md) | Rules, enforcers and specifications (coming) | Later |
| [P4: Git hosts, project management and credentials](docs/specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md) | Git hosts, project managers and credentials (coming) | Later |
| [P5: Orchestrator and tickets](docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) | The agent graph that runs tickets (coming) | Later |
| [P6: Board, GitFlow and release](docs/specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md) | The board, GitFlow and the release (coming) | Later |
| [P7: Project adoption](docs/specs/00-vision/roadmap/phases/08-p7-project-adoption.md) | Adopting an existing project (coming) | Later |
| [P8: QA persona fleet](docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md) | The black-box QA agents (coming) | Later |
| [P9: Distribution, documentation and 1.0](docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md) | Install channels, documentation and 1.0 (coming) | Later |
| [P10: SimpleERP on Harness-Scaffold](docs/specs/00-vision/roadmap/phases/11-p10-simpleerp-on-harness-scaffold.md) | SimpleERP runs on the engine (coming) | Later |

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
├── tests/                      the tests, mirroring src/hscaffold/
├── packaging/                  the frozen binaries and the install scripts (P9)
├── docs/                       the manual, the technical documentation, the specifications and the tickets
├── assets/                     the logo (a placeholder until the owner provides it)
├── .claude/                    the bootstrap harness (removed in P5)
└── .github/                    the CI workflows and their scripts
```

## 🧪 Testing and quality

The CI workflow, `.github/workflows/ci.yml`, runs on every push and pull request. It checks the engine on Windows,
macOS and Linux with Python 3.11, and on Linux with Python 3.14. Run the same checks locally:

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

- [The manual](docs/manual/README.md) for the people who use the tool.
- [The technical documentation](docs/technical/README.md) for the people who change it.
- [The specifications](docs/specs/README.md), read-only, for what the engine does.

The documentation site is built from `docs/` by `mkdocs.yml` at the root (D18), and it is served while you write:

```bash
uv run mkdocs build --strict
uv run mkdocs serve
```

The site comes with the documentation work of P9. Until then, the commands above name the setup it will use.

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

No credential is ever written to a file or a log. Secrets will be read from the system keyring or from environment
variables (coming in P4), as [the credentials and safety specifications](docs/specs/03-technical/t08-credentials-and-safety/README.md)
set out. The engine has no reporting address of its own yet.

## 📜 Licence

Harness-Scaffold is licensed under the [Apache License 2.0](LICENSE).

<div align="center">

Built with the harness it describes. Logo: placeholder until the owner provides it ([D23](docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md)).

</div>
