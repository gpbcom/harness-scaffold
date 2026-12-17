<p align="center">
  <h1 align="center">🤖 <code>cursor/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  The <b>Cursor adapter</b> tells the engine which files <b>Cursor</b>, renamed <b>Grok Build</b>, reads for the harness,
  where they go and how its <b>command-line agent</b> runs a headless task. It writes nothing itself: the engine writes
  the files the adapter lists, at the <b>project scope</b> only.
</p>

> [!NOTE]
> **Status:** the adapter is written by T1.09, on the interface of [`tool.py`](../tool.py). Its
> files and its templates are in place, and the adapter builds the `grok -p` command for the runs of P5, when the `grok`
> executable is installed. It is registered under `hscaffold.ai_tools` as `cursor` in
> [`pyproject.toml`](../../../../../../pyproject.toml). The question of its command line, [Q9](../../../../../../docs/specs/07-questions/q9-cursor-headless-runs.md),
> is open, and so is [Q14](../../../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md), on the
> change of Cursor in 2026.

> [!WARNING]
> **Hooks that do not exist yet.** The engine's hook catalogue (`HookName`) holds only `check-touched` and `format-edited`. `.cursor/hooks.json` and `.grok/hooks/hscaffold.json` call `hscaffold hook guard-git` before every shell command, with `failClosed` set, and `guard-git` does not exist: the call exits with code `2` and the hook is set to refuse the command when its guard fails. `format-edited` and `check-touched` work. `hscaffold hook <name>` with any other name exits with code `2` (checked: `hscaffold hook guard-git` prints that the name is not one of `check-touched` and `format-edited`). Criterion 1 of REQ-T05-05 asks for `hooks.json` with the guards refusing on failure: the file does so, and with `guard-git` missing it refuses every shell command. The missing hooks are built by T3.13 ([REQ-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [roadmap](../../../../../../docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

Cursor keeps its settings in two places: the editor reads `.cursor/`, and the command line, `grok`, reads `.grok/`.
The adapter covers both, so a team that chooses Cursor gets the same harness as a team that chooses another tool. It
declares 15 files, listed in [`CursorAdapter`](cursor.py):

- `AGENTS.md`, the instructions, which both surfaces read;
- `.cursor/` for the editor: a rule, two agents (planner and implementer), two skills (`hscaffold` and `interview`),
  two commands (`ticket-plan` and `ticket-run`), the hooks of `hooks.json` and the MCP settings of `mcp.json`;
- `.grok/` for the `grok` command line: a rule, two skills (`hscaffold` and `interview`), the hooks of
  `hooks/hscaffold.json` and the settings of `config.toml`.

The contents of those files are the templates of the [`templates/`](templates/) folder. Its
[`templates.yaml`](templates/templates.yaml) lists each one with its identifier, version, path, kind and whether it is
written only in a repository (`repository-only`). The adapter declares the same paths in `TEMPLATES`, and its tests keep the two
in step.

The requirements interview is a skill of both surfaces: the editor finds it at `.cursor/skills/interview/SKILL.md`,
and the command line at `.grok/skills/interview/SKILL.md`. Cursor declares no global scope
([REQ-T05-06](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md), [D30](../../../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md)). Cursor has no structured question, so each question comes as numbered options in plain text,
the recommended one first ([S-F11-01](../../../../../../docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)). The command that starts it is `/interview` in Claude Code ([UC-F11-01](../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), Proposed),
and the interface it implements is [I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).

The adapter delivers the interface of the [T5 capability, AI coding tool adapters](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md),
[I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md),
and the requirement that [Cursor is configured](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md).

## 💼 Business logic

- **Project scope only** ([REQ-T05-06](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md),
  [D24](../../../../../../docs/specs/06-decisions/product/d24-project-or-global-scope.md)). Cursor is configured for one
  repository, never for the global scope of the person's machine. A request for the global scope is refused, and the
  error names the project scope as the one supported.
- **Every chosen tool is configured fully** ([REQ-T13-09](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).
  The 15 files cover the editor, the command line and the shared instructions, so no surface is left out.
- **A managed file belongs to the tool** ([BR-F3-01](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)).
  The engine installs the files listed here, and only those.
- **What belongs to one repository never goes to the global scope** ([BR-F3-05](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
  The adapter flags the rules, the hooks and the permissions and MCP files `repository_only`. The instructions, agents, skills and commands carry no flag, but Cursor declares no global scope, so none of them could be written outside the project anyway.
- **A lack is reported, never dropped silently** ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
  Cursor lacks three things, listed below, and each one has a stated replacement.
- **The guard hook refuses on failure.** In both hook files the `guard-git` hook, run before a shell command, sets
  `failClosed`, so when the guard cannot run, the command is refused rather than allowed. The formatter and the
  check at stop do not set it. The forbidden actions are `git commit`, `git merge`, `git rebase`, `git stash`,
  `git reset` and `git push`: the same six as the other adapters (the list is `FORBIDDEN_ACTIONS`, which nothing enforces yet).
  The `guard-git` hook they call does not exist yet (see the warning above).
- **What the engine owns here.** At project scope the engine owns the `.cursor/` and `.grok/` folders
  (`tool_folders()`), and it has no folder exception and no key-managed file. The editor's rule is
  `.cursor/rules/hscaffold.mdc`, from the template `cursor-rule-hscaffold`, and the command line's is
  `.grok/rules/hscaffold.md`.
- **The rules reach Cursor in its own layout.** The rules of the harness are written into `.cursor/rules/index.mdc`, between the hscaffold rules markers, and the file declares no size limit ([BR-F7-04](../../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), [REQ-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)).

## ⚙️ How it works

```mermaid
classDiagram
    class AiToolAdapter {
        <<abstract>>
    }
    class CursorAdapter {
        +ID = "cursor"
        +EXECUTABLE = "grok"
        +PROJECT_ROOT = "."
        +TEMPLATES
        +LACKS
        +scopes() List~ScopeSpec~
        +instruction_files(root) List~Path~
        +lacks() List~Lack~
        +read_output(stdout, stderr, exit_code) AgentOutput
        +_target_path(kind, name, scope) str
        +_headless_command(executable, request, model) HeadlessCommand
    }
    class CursorOutputReader {
        +ADAPTER_ID = "cursor"
        +read(stdout, stderr, exit_code) AgentOutput
    }
    class CursorRuleLayout {
        +TOOL_ID = "cursor"
        +PATH = ".cursor/rules/index.mdc"
        +BYTES_MAX = None
    }
    AiToolAdapter <|-- CursorAdapter
    CursorAdapter ..> ProviderCatalogFile : catalog() of CATALOG_PROVIDER, "cursor"
    ProviderCatalogFile ..> ProviderCatalog : reads extension/catalog/data/cursor.yaml, one model for every tier
    CursorAdapter --> CursorOutputReader : output_reader
    CursorAdapter --> CursorRuleLayout : rule_layout()
```

The rules go into `.cursor/rules/index.mdc`. [`rule/layout.py`](rule/layout.py) names that path and the size limit of `CursorRuleLayout`, and the base class [`RuleLayout`](../layout.py) writes the block between the rules markers.

The adapter runs in four steps, each one a method of [`cursor.py`](cursor.py):

1. **Declare the scope.** `scopes()` returns the project scope with the root `.` and the seven kinds the project holds
   (instructions, rules, agents, skills, commands, hooks and permissions). No global scope is declared, so a global
   request has no scope to match.
2. **List the files.** The base class's `_files()` turns each row of `TEMPLATES` into a `FileSpec` with the template
   identifier and `TEMPLATE_VERSION`. `_target_path()` gives the path of one file, from `PATHS`, and raises
   `SEAdapterKindUnsupported` for a kind the adapter does not declare.
3. **Find the instructions already present.** `instruction_files()` reads, without writing, `AGENTS.md`, the rules of
   `.cursor/` and `.grok/`, and the agents of `.cursor/`, in name order.
4. **Run a headless task.** `headless_command()` builds the command `grok -p`, with the prompt on its standard input and
   no model or tool option written, as [Q9](../../../../../../docs/specs/07-questions/q9-cursor-headless-runs.md) is open
   (Proposed, [REQ-T05-05](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md)).
   `_version()` gives no version for the same reason. When the executable is missing, `check_available` reports it,
   and the headless command refuses with `SEAdapterHeadlessUnavailable`, saying why, so a ticket run that names Cursor
   refuses to start ([REQ-T06-02](../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)).
   Every surface of the tool stays listed in that case.

The output of the run is read by [`CursorOutputReader`](output/output.py). It reads the standard output as
plain text, and never logs or quotes the standard output or the error output, as they may hold secrets. When the text
is one JSON object, it becomes the structured result; otherwise there is none.

### Every template, file by file

[`templates.yaml`](templates/templates.yaml) holds the same 15 rows as `TEMPLATES`, and `PATHS` gives the path of each. The
engine fills each template with the values of `harness.yaml` (`{{ project.name }}` is the project's name). The adapter
has no global scope, so each file is written at the project scope only. "Repository only" is the flag of the row.

| Template (in `templates/`) | Id | Kind | Written to | Repository only | What it holds |
| --- | --- | --- | --- | --- | --- |
| [`AGENTS.md`](templates/AGENTS.md) | `cursor-instructions` | Instructions | `AGENTS.md` | No | The project name as the title, where the harness files live (`.cursor/` for the editor, `.grok/` for `grok`), a note that a manifest file is managed and rewritten by the next `hscaffold` run, and the ban on `git commit`, `merge`, `rebase`, `stash`, `reset` and `push` |
| [`cursor/rules/hscaffold.mdc`](templates/cursor/rules/hscaffold.mdc) | `cursor-rule-hscaffold` | Rule | `.cursor/rules/hscaffold.mdc` | Yes | A front matter with `alwaysApply: true` and five working rules: read `AGENTS.md`, work on the files of your task only, never commit or push, run the checks of the task, invent no fact |
| [`grok/rules/hscaffold.md`](templates/grok/rules/hscaffold.md) | `grok-rule-hscaffold` | Rule | `.grok/rules/hscaffold.md` | Yes | The same working rules for `grok`, without the first one and with no front matter |
| [`cursor/agents/planner.md`](templates/cursor/agents/planner.md) | `cursor-agent-planner` | Agent | `.cursor/agents/planner.md` | No | `readonly: true`. Plans a ticket as a graph of small tasks, each with its files, brief and check, and changes no file |
| [`cursor/agents/implementer.md`](templates/cursor/agents/implementer.md) | `cursor-agent-implementer` | Agent | `.cursor/agents/implementer.md` | No | `readonly: false`. Carries out one task, changes only its files, runs its check until it passes, never commits or pushes |
| [`cursor/skills/hscaffold/SKILL.md`](templates/cursor/skills/hscaffold/SKILL.md) | `cursor-skill-hscaffold` | Skill | `.cursor/skills/hscaffold/SKILL.md` | No | How to call the engine: run `hscaffold` from the project root, use `--help`, never edit a file the manifest lists |
| [`grok/skills/hscaffold/SKILL.md`](templates/grok/skills/hscaffold/SKILL.md) | `grok-skill-hscaffold` | Skill | `.grok/skills/hscaffold/SKILL.md` | No | The same text, for `grok` |
| [`cursor/skills/interview/SKILL.md`](templates/cursor/skills/interview/SKILL.md) | `cursor-skill-interview` | Skill | `.cursor/skills/interview/SKILL.md` | No | The requirements interview, answers written to `docs/INTERVIEW.md` |
| [`grok/skills/interview/SKILL.md`](templates/grok/skills/interview/SKILL.md) | `grok-skill-interview` | Skill | `.grok/skills/interview/SKILL.md` | No | The same interview text as the editor's, byte for byte |
| [`cursor/commands/ticket-plan.md`](templates/cursor/commands/ticket-plan.md) | `cursor-command-ticket-plan` | Command | `.cursor/commands/ticket-plan.md` | No | Read the ticket and the specifications it links, write its plan as a graph of tasks, and stop for the person's approval |
| [`cursor/commands/ticket-run.md`](templates/cursor/commands/ticket-run.md) | `cursor-command-ticket-run` | Command | `.cursor/commands/ticket-run.md` | No | Run the approved plan wave by wave, each task changing only its own files, and stop for the person's code review without committing or pushing |
| [`cursor/hooks.json`](templates/cursor/hooks.json) | `cursor-hooks` | Hook | `.cursor/hooks.json` | Yes | `beforeShellExecution` runs `hscaffold hook guard-git` and fails closed, `afterFileEdit` runs `format-edited`, `stop` runs `check-touched` |
| [`grok/hooks/hscaffold.json`](templates/grok/hooks/hscaffold.json) | `grok-hooks` | Hook | `.grok/hooks/hscaffold.json` | Yes | The same three hooks as the editor's file |
| [`cursor/mcp.json`](templates/cursor/mcp.json) | `cursor-mcp` | Permissions | `.cursor/mcp.json` | Yes | `{"mcpServers": {}}`: no MCP server yet |
| [`grok/config.toml`](templates/grok/config.toml) | `grok-config` | Permissions | `.grok/config.toml` | Yes | A `[permission]` table denying the six Git commands, and an empty `[mcp_servers]` table |

The skill and rule names in `TEMPLATES` carry the surface (`cursor-hscaffold`, `grok-hscaffold`, `cursor-interview`),
so that two files of one kind do not share a name; `_target_path` reads the path from `PATHS` by kind and name. For a
name `PATHS` does not list it falls back to the editor's folder (`.cursor/rules/<name>.mdc`, `.cursor/agents/<name>.md`,
`.cursor/skills/<name>/SKILL.md`, `.cursor/commands/<name>.md`, `.cursor/hooks.json`), and to `.grok/config.toml` for
permissions. A kind outside the seven raises `SEAdapterKindUnsupported`. The rules file that `CursorRuleLayout` fills,
`.cursor/rules/index.mdc`, is not one of the 15 templates.

### Classes and methods

| Class | File | Role |
| --- | --- | --- |
| `CursorAdapter` | [`cursor.py`](cursor.py) | The adapter. Subclasses `AiToolAdapter[CursorOutputReader]`. Its executable is `grok`, its capabilities are the instructions, agents, skills, commands, hooks, permissions and headless mode, and its `LACKS` are the structured output, the tiers and the tool limits |
| `CursorOutputReader` | [`output/output.py`](output/output.py) | Strips the standard output, refuses an empty one with `SEAdapterOutputUnreadable`, and takes it as the answer text. It reads no tokens. The structured result is the text when it parses as a JSON object |
| `CursorRuleLayout` | [`rule/layout.py`](rule/layout.py) | The rules go in `.cursor/rules/index.mdc`. A new file starts with the front matter `description: The rules of this project, rendered by hscaffold.` and `alwaysApply: true`, then the block |

`CursorAdapter` adds `rule_layout()` (a new `CursorRuleLayout`) to the public methods of [`AiToolAdapter`](../README.md).
It overrides `_version` to return `None` without running anything, so `check_available` reports an installed tool with no
version. `INSTRUCTION_PATHS` is `AGENTS.md`, and `INSTRUCTION_GLOBS` the `*.mdc` rules of `.cursor/rules`, the `*.md` rules
of `.grok/rules` and the `*.md` agents of `.cursor/agents`. The actions an agent never takes, in `FORBIDDEN_ACTIONS`, are
`git commit`, `git merge`, `git rebase`, `git stash`, `git reset` and `git push`.

### Models and reasoning

The `cursor` catalogue, [`cursor.yaml`](../../../catalog/data/cursor.yaml), maps the strong, mid and light tiers all to
`default`, and holds no reasoning setting ([REQ-T05-10](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)). The command line passes neither a reasoning
level nor a turn limit, so the base class reports both as lacks, and the engine's time limit (`timeout_s`) stands in
for the turns.

### What Cursor lacks

| Lack | What replaces it |
| --- | --- |
| Structured output: Cursor cannot hold its answer to a JSON schema while its command line is not settled ([Q9](../../../../../../docs/specs/07-questions/q9-cursor-headless-runs.md)). | The orchestrator reads the answer text and parses it as the result when it is one JSON object. |
| Tiers: Cursor has no model per tier in the harness while its model names are not settled ([BR-F5-10](../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)). | Every tier runs on the model chosen in Cursor itself (`default`). |
| Tool limits: Cursor has no tool list per agent or per run. | The permissions of `.grok/config.toml` and the guard hooks refuse the forbidden actions, and the checks at hand-back catch the rest. |
| Reasoning levels: Cursor has no reasoning option on its command line. | The level is ignored, and Cursor uses the model's own default. |
| Turn limit: Cursor has no turn-limit option on its command line. | The engine's time limit, the `timeout_s` of the request, stands in for the turns. |

The first three lacks are declared in `LACKS`. The reasoning and turn-limit lacks are added by the base class, because
`CAPABILITIES` leaves those two out. `lacks()` returns all five, so the engine reports them to the person.

## 🕸️ Code graph

![graphify graph of the Cursor adapter](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/ai/cursor
```

## 📁 Structure

```text
src/hscaffold/extension/adapter/ai/cursor/
├── .graphify/                  # The code graph of this folder, drawn by readmes.py
├── README.md                   # This page
├── __init__.py                 # Package marker, no code
├── cursor.py                   # CursorAdapter: the scope, the 15 files, the headless command and the lacks
├── output/                     # The reader of a headless run's output
│   ├── __init__.py             # Package marker, no code
│   └── output.py               # CursorOutputReader: the text, and the structured result when it is JSON
├── rule/                       # The layout of the rules, where the tool reads them
│   ├── __init__.py             # Package marker, no code
│   └── layout.py               # CursorRuleLayout: the always-applied rule index, with no size limit
└── templates/                  # The 15 files Cursor is given, and their catalogue
    ├── AGENTS.md               # The shared instructions, read by both surfaces
    ├── templates.yaml          # Each template: identifier, version, path, kind, scope and repository-only flag
    ├── cursor/                 # The editor's files, written under .cursor/
    │   ├── hooks.json          # The hooks, the guard failing closed
    │   ├── mcp.json            # The MCP settings
    │   ├── agents/
    │   │   ├── implementer.md  # Carries out one task
    │   │   └── planner.md      # Plans a ticket, read only
    │   ├── commands/
    │   │   ├── ticket-plan.md  # Plan a ticket
    │   │   └── ticket-run.md   # Run an approved plan
    │   ├── rules/
    │   │   └── hscaffold.mdc   # The rule of the editor
    │   └── skills/
    │       ├── hscaffold/SKILL.md  # How to call the engine
    │       └── interview/SKILL.md  # The requirements interview
    └── grok/                   # The command line's files, written under .grok/
        ├── config.toml         # The permissions of the command line
        ├── hooks/
        │   └── hscaffold.json  # The hooks, the guard failing closed
        ├── rules/
        │   └── hscaffold.md    # The rule of the command line
        └── skills/
            ├── hscaffold/SKILL.md  # How to call the engine
            └── interview/SKILL.md  # The requirements interview
```

## 📖 Related documentation

- [REQ-T05-10, one model catalogue per provider](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), the models of the tiers and their reasoning levels.
- [REQ-T05-07, what a tool lacks](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), the capabilities this adapter reports as lacks.
- [I-T05-01, the adapter interface](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), which every adapter implements.
- [BR-F5-10, each agent kind runs on its tier](../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), the tier of each agent.
- [D43, workflows as provider-neutral data](../../../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), why the tiers are not names of models.

- [AI coding tool adapters](../README.md): the folder holding every adapter and the base class `AiToolAdapter`.
- [UC-F5-04](../../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md): running a ticket in waves,
  which starts each agent through the adapter of the chosen tool.
- [`claude/`](../claude/README.md) and [`codex/`](../codex/README.md): the adapters of the first release.
- [T5 capability, AI coding tool adapters](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md),
  the specification this adapter delivers.
- [UC-F3-03](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md):
  installing the files at project or global scope.
- [D7](../../../../../../docs/specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md) and
  [D24](../../../../../../docs/specs/06-decisions/product/d24-project-or-global-scope.md): the tools of the first release and
  the scope choice.
