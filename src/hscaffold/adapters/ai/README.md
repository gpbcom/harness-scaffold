<p align="center">
  <h1 align="center">🤖 <code>ai/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  The <b>AI coding tool adapters</b> tell the engine which files each <b>AI coding tool</b> reads, where they go and how
  a <b>headless run</b> is started. The base class <b>AiToolAdapter</b> gives every adapter the same logic, and each
  adapter only sets its constants.
</p>

> [!NOTE]
> **Status:** `AiToolAdapter` and the two adapters of the first release, [`claude_code/`](claude_code/README.md) and
> [`codex/`](codex/README.md), are delivered by T1.06 and T1.07. The [`gemini/`](gemini/README.md) adapter, Gemini CLI,
> is delivered by T1.08, and the [`cursor/`](cursor/README.md) adapter, Cursor, by T1.09. The
> [`antigravity/`](antigravity/README.md) adapter, Antigravity CLI, is written by T1.12 and is Proposed until
> [Q14](../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md) is answered.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

Each AI coding tool keeps its instructions, agents, skills and settings in its own files and paths. This folder holds
the one interface the engine calls for all of them, `AiToolAdapter` in
[`ai_tool_adapter.py`](ai_tool_adapter.py), and one sub-folder per tool. The engine never knows a tool's paths: it asks
the adapter.

The base class is abstract. It holds the logic every adapter shares, and each adapter subclasses it and sets constants:

- `ID`, `DISPLAY_NAME` and `EXECUTABLE`, the name the adapter is known by and the command it runs;
- `TIER_MODELS`, the model of each agent tier (strong, mid, light);
- `FORBIDDEN_ACTIONS`, the actions an agent never takes;
- `VERSION_OPTION` and `VERSION_TIMEOUT_S`, the option that prints the version and the time allowed to read it (the
  defaults are `--version` and 30 seconds).

Besides these constants, the base class declares the folders each tool owns, and the files the engine manages key by
key:

- `tool_folders(scope)`, the folders the tool owns entirely at a scope, whose every file must be managed or an
  exception (`.claude` for Claude Code at project scope, none at global scope in the base class);
- `folder_exceptions(scope)`, the paths of those folders the engine never writes and `.gitignore` lists at project
  scope (`settings.local.json` and `worktrees/` for Claude Code);
- `key_managed_paths(scope)`, the JSON settings files whose harness part is merged key by key with the team's keys.

The adapters are found through the `hscaffold.ai_tools` entry point of [`pyproject.toml`](../../../../pyproject.toml),
under the names `claude-code` and `codex`, and beside them `gemini`, `cursor` and `antigravity`. They deliver the
interface of the [T5 capability, AI coding tool adapters](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md),
[I-T05-01](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md),
which every adapter implements. The registry of packs and adapters,
[I-T01-03](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md),
finds each of them by its entry point name.

## 💼 Business logic

The adapters keep the harness the same whichever tool a team chooses, and keep each tool's limits visible.

- **Every tool gets the same harness** ([REQ-T13-09](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).
  Each adapter declares the files of every surface the tool has, so no chosen tool is left half configured.
- **The model follows the tier.** Each adapter maps the strong, mid and light tiers to its own models, so the cost of a
  run follows the work it does ([TKT-7](../../../../docs/harness/rules/tkt-7.md)).
- **An agent never takes a forbidden action.** Each adapter lists the actions an agent never takes, such as a commit, a
  merge, a push or a release, and the base class returns that list. Nothing enforces it yet.
- **What belongs to one repository stays there** ([BR-F3-05](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)),
  and the adapter says which scopes a tool supports.

## ⚙️ How it works

```mermaid
classDiagram
    class AiToolAdapter {
        <<abstract>>
        +ID, DISPLAY_NAME, EXECUTABLE
        +TIER_MODELS, FORBIDDEN_ACTIONS
        +VERSION_OPTION, VERSION_TIMEOUT_S
        +scopes() List~ScopeSpec~
        +files(config, scope) List~FileSpec~
        +tool_folders(scope) List~str~
        +folder_exceptions(scope) List~str~
        +key_managed_paths(scope) List~str~
        +forbidden_actions() List~str~
        +headless_command(request) HeadlessCommand
        +read_output(stdout, stderr, exit_code) AgentOutput
        +_version(executable) Optional~str~
        +_tier_models() Dict~AgentTier, str~
    }
    class ClaudeCodeAdapter {
        +ID = "claude-code"
    }
    class CodexAdapter {
        +ID = "codex"
    }
    class AntigravityAdapter {
        +ID = "antigravity"
    }
    AiToolAdapter <|-- ClaudeCodeAdapter
    AiToolAdapter <|-- CodexAdapter
    AiToolAdapter <|-- AntigravityAdapter
```

The base class works in three steps, each one a method of [`ai_tool_adapter.py`](ai_tool_adapter.py):

1. **Read the tool's version.** `_version()` runs the executable with `VERSION_OPTION`, within `VERSION_TIMEOUT_S`
   seconds, and returns the first non-empty line of its output. A failure is logged as a warning and gives nothing.
2. **Map the tiers and list the actions.** `_tier_models()` returns a copy of `TIER_MODELS`, and `forbidden_actions()`
   returns a copy of `FORBIDDEN_ACTIONS`. The adapter never changes those constants at run time.
3. **Leave the rest to each adapter.** The scopes, the files, the headless command and the output reader are abstract,
   so each subfolder writes them for its own tool: [`claude_code/`](claude_code/README.md), [`codex/`](codex/README.md)
   and [`antigravity/`](antigravity/README.md).

An adapter therefore needs only its constants and its own paths. It never repeats the version reading, the tier lookup
or the list of forbidden actions.

## 🕸️ Code graph

![graphify graph of the AI coding tool adapters](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.
The largest hub is `AiToolAdapter`, which every adapter extends. The [graph report](.graphify/GRAPH_REPORT.md) lists the
communities and the most connected functions.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/adapters/ai
```

## 📁 Structure

```text
src/hscaffold/adapters/ai/
├── .graphify/                  # The code graph of this folder, drawn by readmes.py
├── README.md                   # This page
├── __init__.py                 # Package marker, no code
├── ai_tool_adapter.py          # AiToolAdapter: the interface and the logic every adapter shares
├── antigravity/                # The Antigravity CLI adapter (Proposed, pending Q14), with its templates
├── claude_code/                # The Claude Code adapter, with its templates
├── codex/                      # The Codex adapter, with its templates and output reader
├── cursor/                     # The Cursor adapter, with its templates and output reader
└── gemini/                     # The Gemini CLI adapter, with its templates and output reader
```

## 📖 Related documentation

- [`claude_code/`](claude_code/README.md): the Claude Code adapter.
- [`codex/`](codex/README.md): the Codex adapter.
- [`gemini/`](gemini/README.md): the Gemini CLI adapter.
- [`cursor/`](cursor/README.md): the Cursor adapter.
- [`antigravity/`](antigravity/README.md): the Antigravity CLI adapter, Proposed until Q14 is answered.
- [T5 capability, AI coding tool adapters](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md),
  the specification these adapters deliver.
- [`../../managed/README.md`](../../managed/README.md): the templates and the generation that write the files.
