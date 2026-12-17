<p align="center">
  <h1 align="center">🤖 <code>cursor/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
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
> files and its templates are in place, and the orchestrator runs agents through `grok -p` when the `grok` executable is installed. It is
> registered under `hscaffold.ai_tools` as `cursor` by T1.11, which also names it in the
> [AI adapters](../README.md) folder. The question of its command line, [Q9](../../../../../../docs/specs/07-questions/q9-cursor-headless-runs.md),
> is open, and so is [Q14](../../../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md), on the
> change of Cursor in 2026.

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
declares 13 files, listed in [`CursorAdapter`](cursor.py):

- `AGENTS.md`, the instructions, which both surfaces read;
- `.cursor/` for the editor: a rule, two agents (planner and implementer), a skill, two commands (`ticket-plan` and
  `ticket-run`), the hooks of `hooks.json` and the MCP settings of `mcp.json`;
- `.grok/` for the `grok` command line: a rule, a skill, the hooks of `hooks/hscaffold.json` and the settings of
  `config.toml`.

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
  The 13 files cover the editor, the command line and the shared instructions, so no surface is left out.
- **A managed file belongs to the tool** ([BR-F3-01](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)).
  The engine installs the files listed here, and only those.
- **What belongs to one repository never goes to the global scope** ([BR-F3-05](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
  The rules, agents and hooks name this repository's tickets, so they stay with it.
- **A lack is reported, never dropped silently** ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
  Cursor lacks three things, listed below, and each one has a stated replacement.
- **The guard hooks refuse on failure.** Both hook files set `failClosed`, so when a guard cannot run, the action is
  refused rather than allowed. The forbidden actions are `git commit`, `git merge`, `git rebase`, `git stash`,
  `git reset` and `git push`, as [D7](../../../../../../docs/specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md) sets for the tools of the first release.
  The `hscaffold hook <name>` commands these files call come later with the hook catalogue
  ([REQ-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), P3).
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
    ProviderCatalog ..> ReasoningSetting : none, so the reasoning level is a lack
    CursorAdapter --> CursorOutputReader : output_reader
    CursorRuleLayout ..> CursorAdapter : TOOL_ID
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
The largest hub is `CursorAdapter`, which the adapter's methods and the output reader connect to. The
[graph report](.graphify/GRAPH_REPORT.md) lists the communities and the most connected functions.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/ai/cursor
```

## 📁 Structure

```text
src/hscaffold/extension/adapter/ai/cursor/
├── .graphify/                  # The code graph of this folder, drawn by readmes.py
├── README.md                   # This page
├── __init__.py                 # Package marker, no code
├── cursor.py                   # CursorAdapter: the scope, the 13 files, the headless command and the lacks
├── output/                     # The reader of a headless run's output
│   ├── __init__.py             # Package marker, no code
│   └── output.py               # CursorOutputReader: the text, and the structured result when it is JSON
├── rule/                       # The layout of the rules, where the tool reads them
│   ├── __init__.py             # Package marker, no code
│   └── layout.py               # CursorRuleLayout: the always-applied rule index, with no size limit
└── templates/                  # The 13 files Cursor is given, and their catalogue
    ├── AGENTS.md               # The shared instructions, read by both surfaces
    ├── templates.yaml          # Each template: identifier, version, path, kind, scope and repository-only flag
    ├── cursor/                 # The editor's files, written under .cursor/
    │   ├── hooks.json          # The guard hooks, failing closed
    │   ├── mcp.json            # The MCP settings
    │   ├── agents/             # The planner and the implementer
    │   ├── commands/           # The ticket-plan and ticket-run commands
    │   ├── rules/
    │   │   └── hscaffold.mdc   # The rule of the editor
    │   └── skills/
    │       ├── hscaffold/      # The skill of the editor
    │       └── interview/      # The requirements interview skill of the editor
    └── grok/                   # The command line's files, written under .grok/
        ├── config.toml         # The permissions of the command line
        ├── hooks/
        │   └── hscaffold.json  # The guard hooks, failing closed
        ├── rules/
        │   └── hscaffold.md    # The rule of the command line
        └── skills/
            ├── hscaffold/      # The skill of the command line
            └── interview/      # The requirements interview skill of the command line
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
