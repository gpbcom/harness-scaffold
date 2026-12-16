<p align="center">
  <h1 align="center">🤖 <code>gemini/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Gemini CLI" src="https://img.shields.io/badge/AI%20tool-Gemini%20CLI-4285F4">
</p>

<p align="center">
  The <b>Gemini CLI adapter</b> tells the engine which files <b>Gemini CLI</b> reads, where they go at the <b>project</b>
  and the <b>global</b> scope, and how to run it headless with <code>gemini -p</code>. It writes nothing itself: the
  engine writes the files it lists, and it reads back the <b>JSON</b> that each run prints.
</p>

> [!NOTE]
> **Status:** the adapter is written by T1.08 (tasks K07 to K10). Its declarations, its templates and its output reader
> are in this folder, and T1.11 registers it under the `gemini` name of the `hscaffold.ai_tools` entry point of
> [`pyproject.toml`](../../../../../pyproject.toml). Its templates hold two placeholder agents
> (`planner`, `implementer`), one skill and two commands. The rules and hooks content comes with P3, and the agents'
> real work with P5 ([roadmap](../../../../../docs/specs/00-vision/roadmap/README.md)).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

Gemini CLI is the third AI coding tool of the first release ([D7](../../../../../docs/specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)).
This folder is the adapter that lets the engine install the harness for it and run its agents headless. It implements
the interface of AI coding tool adapters, [I-T05-01](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md),
through the base class [`AiToolAdapter`](../tool.py), which is described in the [`ai/` README](../README.md).

| Delivers | Specification |
| --- | --- |
| The Gemini CLI files of the harness, at project and at global scope | [REQ-T05-04](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md) |
| Every surface of the harness that Gemini CLI has, written in the repository | [REQ-T13-09](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) |
| The project and the global scopes, the project file winning over the global one | [REQ-T05-06](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md), [UC-F3-03](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md) |
| What Gemini CLI lacks, and what replaces it, reported and never dropped | [REQ-T05-07](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) |
| The choice of Gemini CLI among the first tools | [D7](../../../../../docs/specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md) |
| The scope of an installation | [D24](../../../../../docs/specs/06-decisions/product/d24-project-or-global-scope.md), [E-F3-03](../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md) |

The specification leaves one point open: the way Gemini CLI and Cursor changed in 2026
([Q14](../../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md)). The adapter follows the
CLI as its constants describe it, and the open question is the reason to check them again before a release.

## 💼 Business logic

- **The harness is meant to work with Gemini CLI as with the other tools.** A team that uses Gemini CLI is to get the
  same instructions, agents, skills, commands, hooks and permissions as a team that uses Claude Code or Codex
  ([REQ-T05-04](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md),
  [REQ-T13-09](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).
  Today the templates hold two placeholder agents (`planner` and `implementer`), one skill and two commands
  (`ticket-plan` and `ticket-run`), and two hooks in `settings.json` (the guard and the formatter). The full rules and
  hooks content comes with P3, and the agents' real work with P5.
- **The requirements interview is a skill at both scopes.** The adapter installs the `interview` skill at project
  scope, in `.gemini/skills/interview/SKILL.md`, and at global scope, in `~/.gemini/skills/interview/SKILL.md`
  ([REQ-T05-06](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md), [D30](../../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md)). The command that starts it is `/interview` in Claude Code ([UC-F11-01](../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), Proposed). The
  interface it implements is [I-T05-01](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- **A project file wins over a global one of the same name.** When a file exists at both scopes, Gemini CLI reads the
  project one first, so a repository's own rules are never overruled by a personal setting
  ([BR-F3-04](../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)).
  The adapter's `SCOPE_PRECEDENCE` holds that order: the project scope, then the global one.
- **What the engine owns here.** At project scope the engine owns the whole `.gemini/` folder (`tool_folders()`), and it
  has no folder exception. One file is merged key by key, `.gemini/settings.json` (`key_managed_paths()`): the engine
  sets its own keys and keeps the person's others, while the other files of the folder are written whole. A forbidden
  action is refused by the `tools.exclude` list of that file. The guard hook comes later with the hook catalogue
  ([REQ-T13-01](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), P3).
- **What belongs to one repository stays there.** The hooks and the permissions of the harness are written in the
  repository only, never in the global scope, because they hold the rules of one project
  ([BR-F3-05](../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
- **Git history is protected.** Commits, merges, rebases, stashes, resets and pushes are forbidden to every agent, both as
  a list of excluded shell commands in the settings and as the list of `FORBIDDEN_ACTIONS` that the base class returns
  ([TKT-5](../../../../../docs/harness/rules/tkt-5.md), [TKT-15](../../../../../docs/harness/rules/tkt-15.md)).
- **A limit of the tool is said, not hidden.** Gemini CLI cannot hold its answer to a JSON schema. The adapter names that
  lack, and the replacement: the orchestrator parses the answer text as the result
  ([REQ-T05-07](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- **The rules reach Gemini CLI in its own layout.** The rules of the harness are written into `GEMINI.md`, between the hscaffold rules markers, and the file declares no size limit ([BR-F7-04](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), [REQ-T05-01](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    engine[Engine: installation and runs] --> gemini[GeminiAdapter]
    gemini --> base[AiToolAdapter: the interface and the logic it shares]
    gemini --> templates[(templates/: GEMINI.md, .gemini files with the interview skill, templates.yaml)]
    templates --> files[Files written by the engine]
    gemini --> catalog[(catalog/data/google.yaml: model of each tier, thinking budgets with no option to pass them)]
    catalog --> cmd
    gemini --> cmd[gemini -p command line]
    cmd --> tool[gemini CLI]
    tool --> reader[GeminiOutputReader]
    reader --> output[AgentOutput: text, result, tokens]
    gemini --> rules[GeminiRuleLayout: the rules in GEMINI.md, with no size limit]
    rules --> files
```

The rules go into `GEMINI.md`. [`rule/layout.py`](rule/layout.py) names that path and the size limit of `GeminiRuleLayout`, and the base class [`RuleLayout`](../../../module/rule/render/layout/layout.py) writes the block between the rules markers.

1. **The adapter declares its scopes.** `GeminiAdapter.scopes()` returns two scopes. The project scope is rooted at `.`
   and holds every kind of file of the harness, `PROJECT_KINDS`. The global scope is rooted at `~/.gemini` and holds
   the instructions, the agents, the skills and the commands, `GLOBAL_KINDS`. The base class's `_files()` drops the
   repository-only files from the global scope, so the settings never leave the repository.
2. **It turns each kind into a path.** `_target_path()` maps each `FileKind` to its place: `GEMINI.md` at the root of
   the scope, `agents/<name>.md`, `skills/<name>/SKILL.md` and `command/<name>.toml` below the scope's folder, and
   `settings.json` in `.gemini/` for the hooks and the permissions. At the project scope the folder is `.gemini/`, and at
   the global one the root is `~/.gemini` itself. A kind that Gemini CLI does not hold raises `SEAdapterKindUnsupported`.
3. **The templates are read in place.** `TEMPLATES` names the template id, the file and the repository-only flag of each
   file, in the order of [`templates/`](templates/), at version `TEMPLATE_VERSION`. [`templates/templates.yaml`](templates/templates.yaml)
   mirrors `TEMPLATES` row for row: no engine code reads it yet. The tests of
   [`test_catalog.py`](../../../../../tests/adapter/ai/gemini/templates/test_catalog.py) check that the
   two agree, and that every file the catalogue names exists.
4. **The model of each tier comes from the catalogue.** `CATALOG_PROVIDER` is `google`, and the tiers of
   [`google.yaml`](../../../catalog/data/google.yaml) map the strong tier to `gemini-2.5-pro`, the mid tier to
   `gemini-2.5-flash` and the light tier to `gemini-2.5-flash-lite`. The base class's `_tier_models()` returns a copy.
5. **The headless command is built.** `_headless_command()` makes `gemini -p <prompt> --model <model> --output-format json`,
   with the working folder of the worktree and nothing on the standard input. When the request names tools, the command
   adds `--allowed-tools` with the Gemini CLI names of those tools, each name once, in the order of the request. The
   tool names come from `TOOL_NAMES`: `read_file`, `read_many_files` and `list_directory` for reading, `glob` and
   `search_file_content` for searching, `replace` for editing, `write_file` for writing and `run_shell_command` for the
   shell.
6. **The output is read back.** `read_output()` hands the standard output to [`GeminiOutputReader`](output/output.py), a [`JsonEnvelopeReader`](../json_envelope.py) like the reader of the other Gemini-family tool,,
   described below.
7. **The version is checked.** The base class runs `gemini --version` within `VERSION_TIMEOUT_S`, 10 seconds for this
   adapter, and returns the first non-empty line, or nothing with a warning.

### The files at each scope

| Scope | Root | Files |
| --- | --- | --- |
| Project | the repository, `.` | `GEMINI.md`, `.gemini/agents/*.md`, `.gemini/skills/<name>/SKILL.md`, `.gemini/commands/*.toml` and `.gemini/settings.json` |
| Global | `~/.gemini` | `GEMINI.md`, `agents/*.md`, `skills/<name>/SKILL.md` and `command/*.toml`, without the settings |

The settings of the project scope hold three things: the `tools.exclude` list, which removes the Git actions of
`FORBIDDEN_ACTIONS` from the shell, the `hooks` (a `BeforeTool` guard with `hscaffold hook guard` and an `AfterTool`
formatter with `hscaffold hook format-edited`), and the `mcpServers` table, empty for now. The global scope has no
settings, because the hooks belong to the repository ([BR-F3-05](../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).

### How the output is read

`GeminiOutputReader.read()` takes the standard output of `gemini -p --output-format json`, which is one JSON object:

1. A non-zero exit code is an unreadable output, and the standard error is never quoted.
2. The output must be one JSON object, and it must not hold an `error` key.
3. The `response` key is the text of the answer. Without a text, the output is unreadable.
4. If that text is itself a JSON object, it is the structured result. Otherwise the result is empty.
5. The tokens are the `total` of each model under `stats.models`, keyed by the model's name. When no model reports
   tokens, the tokens are empty.

### Models and reasoning

The models of the tiers come from the `google` catalogue ([REQ-T05-10](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)). Its reasoning levels are
thinking budgets, `1024` for `low`, `8192` for `medium` and `24576` for `high`, but the Gemini CLI has no option that
passes one. The command line sets only the `--model` of the tier, so the reasoning level is one of the lacks below.
The turn limit is not passed either, and the engine's time limit (`timeout_s`) stands in for the turns.

The budgets are the catalogue's, as the owner confirms them.

### What Gemini CLI lacks

| Capability | Lack | Replacement |
| --- | --- | --- |
| Structured output | Gemini CLI cannot hold its answer to a JSON schema | The orchestrator parses the answer text of the JSON envelope as the result |
| Reasoning levels | Gemini CLI has no option for a thinking budget | The level is ignored, and the Gemini CLI uses its own default |
| Turn limit | Gemini CLI has no turn-limit option | The engine's time limit, the `timeout_s` of the request, stands in for the turns |

## 🕸️ Code graph

![graphify graph of the Gemini CLI adapter](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.
The most connected nodes are `GeminiAdapter` (12 edges), `GeminiOutputReader` (9 edges) and the `templates` group of the
template catalogue. The [graph report](.graphify/GRAPH_REPORT.md) lists the communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/adapter/ai/gemini
```

## 📁 Structure

```text
src/hscaffold/adapter/ai/gemini/
├── .graphify/                  # The code graph of this folder, drawn by readmes.py
├── README.md                   # This page
├── __init__.py                 # Package marker, no code
├── gemini.py                   # GeminiAdapter: the scopes, the files, the command and the lacks
├── output/                     # The reader of the JSON output of gemini -p
│   ├── __init__.py             # Package marker, no code
│   └── output.py               # GeminiOutputReader: reads the envelope into an agent output
├── rule/                       # The layout of the rules, where the tool reads them
│   ├── __init__.py             # Package marker, no code
│   └── layout.py               # GeminiRuleLayout: the rules in GEMINI.md, with no size limit
└── templates/                  # The files the engine writes, with their catalogue
    ├── GEMINI.md               # The instructions of the harness at both scopes
    ├── settings.json           # The tools, the hooks and the MCP servers of the project scope
    ├── templates.yaml          # Mirrors TEMPLATES: the id, version, kind, file, repository-only flag and scopes of each template
    ├── agents/                 # The agents: planner and implementer so far
    ├── commands/               # The custom commands, as TOML: ticket-plan and ticket-run
    └── skills/
        ├── interview/          # The requirements interview skill, SKILL.md
        └── hscaffold/          # The skill of the harness, SKILL.md
```

## 🔧 Configuration

The adapter has no configuration file of its own. Its constants are in
[`gemini.py`](gemini.py): the executable (`gemini`), the root and the folder of each scope, the models
of the tiers, the tool names, the options of the command line and the time allowed to read the version. The scopes
themselves are the two of [D24](../../../../../docs/specs/06-decisions/product/d24-project-or-global-scope.md).

## 📖 Related documentation

- [REQ-T05-10, one model catalogue per provider](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), the models of the tiers and their reasoning levels.
- [REQ-T05-07, what a tool lacks](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), the capabilities this adapter reports as lacks.
- [I-T05-01, the adapter interface](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), which every adapter implements.
- [BR-F5-10, each agent kind runs on its tier](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), the tier of each agent.
- [D43, workflows as provider-neutral data](../../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), why the tiers are not names of models.

- [`ai/`](../README.md): the AI coding tool adapters, and the base class every adapter extends.
- [`codex/`](../codex/README.md) and [`claude/`](../claude/README.md): the two adapters of the first release
  that are already delivered.
- [T5 capability, AI coding tool adapters](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md),
  the specification this adapter delivers.
- [Q14, Gemini CLI and Cursor changed in 2026](../../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md),
  the open question on the current form of the CLI.
