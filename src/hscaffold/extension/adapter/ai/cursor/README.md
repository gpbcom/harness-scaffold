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
declares 17 files, listed in [`CursorAdapter`](cursor.py):

- `AGENTS.md`, the instructions, which both surfaces read;
- `.cursor/` for the editor: a rule, two agents (planner and implementer), three skills (`hscaffold`, `interview` and `rule-add`),
  two commands (`ticket-plan` and `ticket-run`), the hooks of `hooks.json` and the MCP settings of `mcp.json`;
- `.grok/` for the `grok` command line: a rule, three skills (`hscaffold`, `interview` and `rule-add`), the hooks of
  `hooks/hscaffold.json` and the settings of `config.toml`.

Each person command of the harness is also a skill of both surfaces: `.cursor/skills/<name>/SKILL.md` for the editor and
`.grok/skills/<name>/SKILL.md` for `grok`, so fourteen commands make 28 more files, two copies each
([REQ-T13-10](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
They are listed by `command_files()` from the shared templates of [`conf/templates/adapter/ai/command/`](../../../../conf/templates/adapter/ai/command/),
not in `TEMPLATES`: `_command_names()` gives the copies `cursor-<name>` and `grok-<name>`, and each template id is `cursor-command-` followed by the copy: `cursor-command-cursor-<name>` and `cursor-command-grok-<name>`.

The contents of those files are the templates of the [`conf/templates/adapter/ai/cursor/`](../../../../conf/templates/adapter/ai/cursor/) folder. Its
The catalogue `adapter.ai.cursor.templates` of [`app.yaml`](../../../../conf/app.yaml) lists each one with its identifier, version, path, kind and whether it is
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
  The 17 files and the 28 command skills cover the editor, the command line and the shared instructions, so no surface is left out.
- **A managed file belongs to the tool** ([BR-F3-01](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)).
  The engine installs the files listed here, and only those.
- **What belongs to one repository never goes to the global scope** ([BR-F3-05](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
  The adapter flags the rules, the hooks and the permissions and MCP files `repository_only`. The instructions, agents, skills and commands carry no flag, but Cursor declares no global scope, so none of them could be written outside the project anyway.
- **A lack is reported, never dropped silently** ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
  Cursor lacks three things, listed below, and each one has a stated replacement.
- **The guard hook refuses on failure.** The `guard-git` hook, run before a shell command, is marked `failClosed`,
  so when the guard cannot run, the command is refused rather than allowed. The mapping's `FAIL_CLOSED` is this
  `failClosed` key, which Cursor and Grok Build both read. The formatter and the check at stop
  do not set it. The forbidden actions are `git commit`, `git merge`, `git rebase`, `git stash`, `git reset` and
  `git push`: the same six as the other adapters (the list is `FORBIDDEN_ACTIONS`, which nothing enforces yet).
- **What the engine owns here.** At project scope the engine owns the `.cursor/` and `.grok/` folders
  (`tool_folders()`), and it has no folder exception. Its two key-managed files are `.cursor/mcp.json` and
  `.grok/config.toml` (`key_managed_paths()`): the JSON and TOML settings are merged key by key with the team's keys, so
  the team's own entries survive a run. The editor's rule is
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
    ProviderCatalogFile ..> ProviderCatalog : reads model-catalog.cursor of app.yaml, one model for every tier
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

### Agents and skills from the neutral packs

The agents and the skills are not written by hand for Cursor. The neutral agent and skill packs are rendered into its files ([REQ-T05-15](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [REQ-T13-10](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)):

- `agent_files()` lists one file per copy of each agent of the pack, and `render_agent()` writes each agent as Markdown with a YAML front matter: the name, the description and `readonly`, set from the agent's read-only flag. It writes no model and no tool list, so the model of a tier and the tools of an agent are not written into its file.
- `skill_files()` lists one file per copy of each skill of the pack, and the command skills of [`I-T05-01`](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) come with them.
- `finish_file()` drops the `side-effects` line of each skill and command file's neutral front matter. Cursor has no setting that leaves a skill to the person, so a skill with side effects gets none, and the base class reports that lack.

```mermaid
flowchart LR
    pack[Neutral agent and skill packs] --> files[agent_files and skill_files]
    files --> render[render_agent: front matter with the name, the description and readonly]
    render --> finish[finish_file: side-effects line dropped]
    finish --> out[Cursor files at the scope]
    lacks[lacks: what the tool cannot do] -.-> out
```

What Cursor lacks is reported by `lacks()` with what replaces it, never dropped silently ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). The generated files follow the vendor's published practice ([REQ-T13-13](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)).

### The hooks

The hook contract ([I-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)) gives every tool the same catalogue of hooks ([REQ-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).
The mapping of this adapter, [`hook/mapping.py`](hook/mapping.py), wires the four hooks that Cursor has an event for,
and reports each other hook as a lack ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

Cursor has two hooks files, written from two templates with the same four hooks:

| File | Template | Used by |
| --- | --- | --- |
| `.cursor/hooks.json` | [`cursor/hooks.json`](../../../../conf/templates/adapter/ai/cursor/cursor/hooks.json) (`cursor-hooks`) | The Cursor editor |
| `.grok/hooks/hscaffold.json` | [`grok/hooks/hscaffold.json`](../../../../conf/templates/adapter/ai/cursor/grok/hooks/hscaffold.json) (`grok-hooks`) | The `grok` command line |

| Hook | Cursor event | Matcher | Command | Fails closed |
| --- | --- | --- | --- | --- |
| `guard-git` | `beforeShellExecution` | none | `hscaffold hook guard-git --tool cursor` | Yes (`failClosed`) |
| `guard-confirm` | `beforeShellExecution` | none | `hscaffold hook guard-confirm --tool cursor` | Yes (`failClosed`), refuses an agent's `--yes` on a command of `hscaffold` ([REQ-T08-07]((../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md))) |
| `format-edited` | `afterFileEdit` | none | `hscaffold hook format-edited --tool cursor` | No |
| `check-touched` | `stop` | none | `hscaffold hook check-touched --tool cursor` | No |

Cursor has no matcher for these events, so each one runs for every shell command, file edit or stop. The three hooks
that Cursor has no event for are lacks, each with its replacement:

| Hook | Why it is a lack | What replaces it |
| --- | --- | --- |
| `guard-ownership` | Cursor has no event that guards the files a task owns. | The integration refuses a patch outside the task's files ([BR-F5-03](../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)). |
| `guard-role` | Cursor has no event that guards the tools a role may use. | The role's limits are passed on the command line where the tool allows it. |
| `sync-branches` | Cursor has no event that runs when a session starts. | The person prunes the branches by command. |

The event carries its values at the top level, so the mapping reads `command` and `file_path` directly. The working
folder is `cwd`, or else the first string of `workspace_roots`. When a hook refuses, the mapping answers with exit code
`2` and writes the messages of the decision on the standard error ([I-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)). Cursor's `guard-git` hook is
marked `failClosed`, so a shell command is refused when the guard cannot run.

Cursor does not show the status line: it has no status line, so the person runs `hscaffold status-line` instead.

### Every template, file by file

The catalogue `adapter.ai.cursor.templates` of [`app.yaml`](../../../../conf/app.yaml) holds the same 17 rows as `TEMPLATES`, and `PATHS` gives the path of each. The
engine fills each template with the values of `harness.yaml` (`{{ project.name }}` is the project's name). The adapter
has no global scope, so each file is written at the project scope only. "Repository only" is the flag of the row.

| Template (in `conf/templates/adapter/ai/cursor/`) | Id | Kind | Written to | Repository only | What it holds |
| --- | --- | --- | --- | --- | --- |
| [`AGENTS.md`](../../../../conf/templates/adapter/ai/cursor/AGENTS.md) | `cursor-instructions` | Instructions | `AGENTS.md` | No | The project name as the title, where the harness files live (`.cursor/` for the editor, `.grok/` for `grok`), a note that a manifest file is managed and rewritten by the next `hscaffold` run, and the ban on `git commit`, `merge`, `rebase`, `stash`, `reset` and `push` |
| [`cursor/rules/hscaffold.mdc`](../../../../conf/templates/adapter/ai/cursor/cursor/rules/hscaffold.mdc) | `cursor-rule-hscaffold` | Rule | `.cursor/rules/hscaffold.mdc` | Yes | A front matter with `alwaysApply: true` and five working rules: read `AGENTS.md`, work on the files of your task only, never commit or push, run the checks of the task, invent no fact |
| [`grok/rules/hscaffold.md`](../../../../conf/templates/adapter/ai/cursor/grok/rules/hscaffold.md) | `grok-rule-hscaffold` | Rule | `.grok/rules/hscaffold.md` | Yes | The same working rules for `grok`, without the first one and with no front matter |
| [`cursor/agents/planner.md`](../../../../conf/templates/adapter/ai/cursor/cursor/agents/planner.md) | `cursor-agent-planner` | Agent | `.cursor/agents/planner.md` | No | `readonly: true`. Plans a ticket as a graph of small tasks, each with its files, brief and check, and changes no file |
| [`cursor/agents/implementer.md`](../../../../conf/templates/adapter/ai/cursor/cursor/agents/implementer.md) | `cursor-agent-implementer` | Agent | `.cursor/agents/implementer.md` | No | `readonly: false`. Carries out one task, changes only its files, runs its check until it passes, never commits or pushes |
| [`cursor/skills/hscaffold/SKILL.md`](../../../../conf/templates/adapter/ai/cursor/cursor/skills/hscaffold/SKILL.md) | `cursor-skill-hscaffold` | Skill | `.cursor/skills/hscaffold/SKILL.md` | No | How to call the engine: run `hscaffold` from the project root, use `--help`, never edit a file the manifest lists |
| [`grok/skills/hscaffold/SKILL.md`](../../../../conf/templates/adapter/ai/cursor/grok/skills/hscaffold/SKILL.md) | `grok-skill-hscaffold` | Skill | `.grok/skills/hscaffold/SKILL.md` | No | The same text, for `grok` |
| [`cursor/skills/interview/SKILL.md`](../../../../conf/templates/adapter/ai/cursor/cursor/skills/interview/SKILL.md) | `cursor-skill-interview` | Skill | `.cursor/skills/interview/SKILL.md` | No | The requirements interview, answers written to `docs/INTERVIEW.md` |
| [`grok/skills/interview/SKILL.md`](../../../../conf/templates/adapter/ai/cursor/grok/skills/interview/SKILL.md) | `grok-skill-interview` | Skill | `.grok/skills/interview/SKILL.md` | No | The same interview text as the editor's, byte for byte |
| [`cursor/skills/rule-add/SKILL.md`](../../../../conf/templates/adapter/ai/cursor/cursor/skills/rule-add/SKILL.md) | `cursor-skill-rule-add` | Skill | `.cursor/skills/rule-add/SKILL.md` | No | Add a rule from the chat, proved on a broken and a clean example before the person approves it |
| [`grok/skills/rule-add/SKILL.md`](../../../../conf/templates/adapter/ai/cursor/grok/skills/rule-add/SKILL.md) | `grok-skill-rule-add` | Skill | `.grok/skills/rule-add/SKILL.md` | No | The same text, for `grok` |
| [`command/<name>.md`](../../../../conf/templates/adapter/ai/command/) (14, shared, each written twice) | `cursor-command-cursor-<name>`, `cursor-command-grok-<name>` (not in `TEMPLATES`) | Skill | `.cursor/skills/<name>/SKILL.md` and `.grok/skills/<name>/SKILL.md` | No | The skill of one person command: the one command line `hscaffold <words> <arguments>` it runs, with the output shown in the chat |
| [`cursor/commands/ticket-plan.md`](../../../../conf/templates/adapter/ai/cursor/cursor/commands/ticket-plan.md) | `cursor-command-ticket-plan` | Command | `.cursor/commands/ticket-plan.md` | No | Read the ticket and the specifications it links, write its plan as a graph of tasks, and stop for the person's approval |
| [`cursor/commands/ticket-run.md`](../../../../conf/templates/adapter/ai/cursor/cursor/commands/ticket-run.md) | `cursor-command-ticket-run` | Command | `.cursor/commands/ticket-run.md` | No | Run the approved plan wave by wave, each task changing only its own files, and stop for the person's code review without committing or pushing |
| [`cursor/hooks.json`](../../../../conf/templates/adapter/ai/cursor/cursor/hooks.json) | `cursor-hooks` | Hook | `.cursor/hooks.json` | Yes | `beforeShellExecution` runs `hscaffold hook guard-git` and `hscaffold hook guard-confirm`, both failing closed, `afterFileEdit` runs `format-edited`, `stop` runs `check-touched` |
| [`grok/hooks/hscaffold.json`](../../../../conf/templates/adapter/ai/cursor/grok/hooks/hscaffold.json) | `grok-hooks` | Hook | `.grok/hooks/hscaffold.json` | Yes | The same four hooks as the editor's file |
| [`cursor/mcp.json`](../../../../conf/templates/adapter/ai/cursor/cursor/mcp.json) | `cursor-mcp` | Permissions | `.cursor/mcp.json` | Yes | `{"mcpServers": {}}`: no MCP server yet |
| [`grok/config.toml`](../../../../conf/templates/adapter/ai/cursor/grok/config.toml) | `grok-config` | Permissions | `.grok/config.toml` | Yes | A `[permission]` table denying the six Git commands, and an empty `[mcp_servers]` table |

The skill and rule names in `TEMPLATES` carry the surface (`cursor-hscaffold`, `grok-hscaffold`, `cursor-interview`),
so that two files of one kind do not share a name; `_target_path` reads the path from `PATHS` by kind and name. For a
name `PATHS` does not list it falls back to the editor's folder (`.cursor/rules/<name>.mdc`, `.cursor/agents/<name>.md`,
`.cursor/skills/<name>/SKILL.md`, `.cursor/commands/<name>.md`, `.cursor/hooks.json`), and to `.grok/config.toml` for
permissions. A kind outside the seven raises `SEAdapterKindUnsupported`. The rules file that `CursorRuleLayout` fills,
`.cursor/rules/index.mdc`, is not one of the 17 templates.

### Reading the instruction files

`CursorInstructionReader` is the cursor member of the reading of instruction files, the common interface of
[REQ-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md) (one interface for every AI coding tool), specified by [I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) and used by the
extraction of [UC-F2-02](../../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md). It overrides `instruction_reader()` of the adapter, which gives a new reader, and it
reads `AGENTS.md` at the project root, the `.mdc` rule files of `.cursor/rules/`, the rules of `.grok/rules` and the agent files of `.cursor/agents`.

Cursor reads `AGENTS.md`, its `.mdc` rule files, the rules of `.grok/rules` and the agents of `.cursor/agents`. Each `.mdc` rule file starts with a front matter block, which the reader skips, and the tool follows no include. Its base, [`core/instruction/`](../../../../core/instruction/README.md), does the expansion, the sorting and the reading, so this class only names the files and the include pattern.

```mermaid
flowchart LR
    A[AGENTS.md] --> D[CursorInstructionReader]
    B[.cursor/rules/*.mdc] -->|front matter skipped| D
    C[.grok/rules] --> D
    E[.cursor/agents] --> D
    D -->|no include followed| F[rules of the project]
    F[.cursor and .grok settings] --> G[CursorSettingReader]
    G --> H[permission.deny and hook commands]
```

The reader's `setting_reader()` gives a `CursorSettingReader`, which reads `.cursor/hooks.json`, `.grok/hooks` and `.grok/config.toml`: the list `permission.deny[]` of denied actions and the hook commands at `hooks.*[].command`.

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

The `cursor` entry of `model-catalog`, in [`app.yaml`](../../../../conf/app.yaml), maps the strong, mid and light tiers all to
`default`, and holds no reasoning setting ([REQ-T05-10](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)). The command line passes neither a reasoning
level nor a turn limit, so the base class reports both as lacks, and the engine's time limit (`timeout_s`) stands in
for the turns.

### What Cursor lacks

| Lack | What replaces it |
| --- | --- |
| Structured output: Cursor cannot hold its answer to a JSON schema while its command line is not settled ([Q9](../../../../../../docs/specs/07-questions/q9-cursor-headless-runs.md)). | The orchestrator reads the answer text and parses it as the result when it is one JSON object. |
| Tiers: Cursor has no model per tier in the harness while its model names are not settled ([BR-F5-10](../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)). | Every tier runs on the model chosen in Cursor itself (`default`). |
| Tool limits: Cursor has no tool list per agent or per run. | The permissions of `.grok/config.toml` and the guard hooks refuse the forbidden actions, and the checks at hand-back catch the rest. |
| Rate-limit answer: Cursor does not tell a rate-limit answer. | A rate-limited run ends as a failed run, and no hold is reported from the tool. |
| Reasoning levels: Cursor has no reasoning option on its command line. | The level is ignored, and Cursor uses the model's own default. |
| Turn limit: Cursor has no turn-limit option on its command line. | The engine's time limit, the `timeout_s` of the request, stands in for the turns. |
| `CursorSettingReader` | [`instruction/setting.py`](instruction/setting.py) | Reads `.cursor/hooks.json`, `.grok/hooks` and `.grok/config.toml`: the list `permission.deny[]` of denied actions, and the hook commands at `hooks.*[].command` |

The first four lacks are declared in `LACKS`. The reasoning and turn-limit lacks are added by the base class, because
`CAPABILITIES` leaves those two out. `lacks()` returns all six, so the engine reports them to the person.

Cursor's agents keep the format of its own `render_agent()`, which writes neither the tier's model nor the tool names.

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
├── cursor.py                   # CursorAdapter: the scope, the 17 files, the headless command and the lacks
├── instruction/                # The reader of the instruction files of Cursor: AGENTS.md, .mdc rules and agents, no include
│   ├── __init__.py             # Package marker, no code
│   ├── reader.py               # CursorInstructionReader: reads .md and .mdc files, skips the front matter
│   └── setting.py             # CursorSettingReader: the denied actions and the hook commands of .cursor and .grok
├── output/                     # The reader of a headless run's output
│   ├── __init__.py             # Package marker, no code
│   └── output.py               # CursorOutputReader: the text, and the structured result when it is JSON
└── rule/                       # The layout of the rules, where the tool reads them
    ├── __init__.py             # Package marker, no code
    └── layout.py               # CursorRuleLayout: the always-applied rule index, with no size limit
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
