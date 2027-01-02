<p align="center">
  <h1 align="center">🤖 <code>gemini/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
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
> are in this folder, and it is registered under the `gemini` name of the `hscaffold.ai_tools` entry point of
> [`pyproject.toml`](../../../../../../pyproject.toml). Its agents and skills come from the neutral packs
> and its own templates hold the instructions, the settings and two commands. The rules come with P3, and the agents'
> real work with P5 ([roadmap](../../../../../../docs/specs/00-vision/roadmap/README.md)).

> [!WARNING]
> **Hooks.** Gemini CLI wires four of the seven hooks of the catalogue, `guard-git`, `guard-confirm`, `guard-ownership` and `format-edited`. The other three are lacks, listed under [The hooks](#the-hooks).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

Gemini CLI is the third AI coding tool of the first release ([D7](../../../../../../docs/specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)).
This folder is the adapter that lets the engine install the harness for it and run its agents headless. It implements
the interface of AI coding tool adapters, [I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md),
through the base class [`AiToolAdapter`](../tool.py), which is described in the [`ai/` README](../README.md).

| Delivers | Specification |
| --- | --- |
| The Gemini CLI files of the harness, at project and at global scope | [REQ-T05-04](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md) |
| Every surface of the harness that Gemini CLI has, written in the repository | [REQ-T13-09](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) |
| The project and the global scopes, the project file winning over the global one | [REQ-T05-06](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md), [UC-F3-03](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md) |
| What Gemini CLI lacks, and what replaces it, reported and never dropped | [REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) |
| The choice of Gemini CLI among the first tools | [D7](../../../../../../docs/specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md) |
| The scope of an installation | [D24](../../../../../../docs/specs/06-decisions/product/d24-project-or-global-scope.md), [E-F3-03](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md) |

The specification leaves one point open: the way Gemini CLI and Cursor changed in 2026
([Q14](../../../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md)). The adapter follows the
CLI as its constants describe it, and the open question is the reason to check them again before a release.

## 💼 Business logic

- **The harness is meant to work with Gemini CLI as with the other tools.** A team that uses Gemini CLI is to get the
  same instructions, agents, skills, commands, hooks and permissions as a team that uses Claude Code or Codex
  ([REQ-T05-04](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md),
  [REQ-T13-09](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).
  Today the agents and the skills come from the neutral packs, rendered by `render_agent()` and `agent_files()`, and
  the templates hold the instructions, the settings and two commands (`ticket-plan` and `ticket-run`), and four hooks in `settings.json` (`guard-git` and `guard-confirm` before a shell command, `guard-ownership` before a write, `format-edited` after one). The rules come with
  P3, and the agents' real work with P5.
- **The requirements interview is a skill at both scopes.** The adapter installs the `interview` skill at project
  scope, in `.gemini/skills/interview/SKILL.md`, and at global scope, in `~/.gemini/skills/interview/SKILL.md`
  ([REQ-T05-06](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md), [D30](../../../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md)). The command that starts it is `/interview` in Claude Code ([UC-F11-01](../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), Proposed). The
  interface it implements is [I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- **A project file wins over a global one of the same name.** When a file exists at both scopes, Gemini CLI reads the
  project one first, so a repository's own rules are never overruled by a personal setting
  ([BR-F3-04](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)).
  The adapter declares that order in `SCOPE_PRECEDENCE` (the project scope, then the global one), but no code reads it yet: [BR-F3-04](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md) leaves the merge to the tool and to the contract tests. Unlike the Claude Code adapter, this one has no `file_in_force`.
- **What the engine owns here.** At project scope the engine owns the whole `.gemini/` folder (`tool_folders()`), and it
  has no folder exception. One file is merged key by key, `.gemini/settings.json` (`key_managed_paths()`): the engine
  sets its own keys and keeps the person's others, while the other files of the folder are written whole. A forbidden
  action is refused by the `tools.exclude` list of that file and by the `guard-git` hook, which runs before each
  shell command.
- **What belongs to one repository stays there.** The hooks and the permissions of the harness are written in the
  repository only, never in the global scope, because they hold the rules of one project
  ([BR-F3-05](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
- **Git history is protected.** Commits, merges, rebases, stashes, resets and pushes are forbidden to every agent, both as
  a list of excluded shell commands in the settings and as the list of `FORBIDDEN_ACTIONS` that the base class returns
  ([TKT-5](../../../../../../docs/harness/rules/tkt-5.md), [TKT-15](../../../../../../docs/harness/rules/tkt-15.md)).
- **A limit of the tool is said, not hidden.** Gemini CLI cannot hold its answer to a JSON schema. The adapter names that
  lack, and the replacement: the orchestrator parses the answer text as the result
  ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- **The rules reach Gemini CLI in its own layout.** The rules of the harness are written into `GEMINI.md`, between the hscaffold rules markers, and the file declares no size limit ([BR-F7-04](../../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), [REQ-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    engine[Engine: installation and runs] --> gemini[GeminiAdapter]
    gemini --> base[AiToolAdapter: the interface and the logic it shares]
    gemini --> templates[(conf/templates/adapter/ai/gemini/)]
    templates --> files[Files written by the engine]
    gemini --> catalog[(conf/app.yaml model-catalog.google: model of each tier, thinking budgets with no option to pass them)]
    catalog --> cmd
    gemini --> cmd[gemini -p command line]
    cmd --> tool[gemini CLI]
    tool --> reader[GeminiOutputReader]
    reader --> output[AgentOutput: text, result, tokens]
    gemini --> rules[GeminiRuleLayout: the rules in GEMINI.md, with no size limit]
    rules --> files
```

The rules go into `GEMINI.md`. [`rule/layout.py`](rule/layout.py) names that path and the size limit of `GeminiRuleLayout`, and the base class [`RuleLayout`](../layout.py) writes the block between the rules markers.

1. **The adapter declares its scopes.** `GeminiAdapter.scopes()` returns two scopes. The project scope is rooted at `.`
   and holds every kind of file of the harness, `PROJECT_KINDS`. The global scope is rooted at `~/.gemini` and holds
   the instructions, the agents, the skills and the commands, `GLOBAL_KINDS`. The base class's `_files()` drops the
   repository-only files from the global scope, so the settings never leave the repository.
2. **It turns each kind into a path.** `_target_path()` maps each `FileKind` to its place: `GEMINI.md` at the root of
   the scope, `agents/<name>.md`, `skills/<name>/SKILL.md` and `commands/<name>.toml` below the scope's folder, and
   `settings.json` in `.gemini/` for the hooks and the permissions. At the project scope the folder is `.gemini/`, and at
   the global one the root is `~/.gemini` itself. A kind that Gemini CLI does not hold raises `SEAdapterKindUnsupported`.
3. **The templates are read in place.** `TEMPLATES` names the template id, the file and the repository-only flag of each
   file, in the order of [`conf/templates/adapter/ai/gemini/`](../../../../conf/templates/adapter/ai/gemini/), at version `TEMPLATE_VERSION`. The catalogue `adapter.ai.gemini.templates` of [`app.yaml`](../../../../conf/app.yaml)
   mirrors `TEMPLATES` row for row, and the upgrade renderer [`render.py`](../../../../module/lifecycle/upgrade/render/render.py) reads it to find the file of a template id (the adapter has no `templates()` method). The tests of
   [`test_catalog.py`](../../../../../../tests/extension/adapter/ai/gemini/templates/test_catalog.py) check that the
   two agree, and that every file the catalogue names exists.
4. **The model of each tier comes from the catalogue.** `CATALOG_PROVIDER` is `google`, and the tiers of
   the `google` entry of [`app.yaml`](../../../../conf/app.yaml) maps the strong tier to `gemini-2.5-pro`, the mid tier to
   `gemini-2.5-flash` and the light tier to `gemini-2.5-flash-lite`. The base class's `_tier_models()` returns a copy.
5. **The headless command is built.** `_headless_command()` makes `gemini -p <prompt> --model <model> --output-format json`,
   with the working folder of the worktree and nothing on the standard input. When the request names tools, the command
   adds `--allowed-tools` with the Gemini CLI names of those tools, each name once, in the order of the request. The
   tool names come from `TOOL_NAMES`: `read_file`, `read_many_files` and `list_directory` for reading, `glob` and
   `search_file_content` for searching, `replace` for editing, `write_file` for writing and `run_shell_command` for the
   shell.
6. **The output is read back.** `read_output()` hands the standard output to [`GeminiOutputReader`](output/output.py), a [`JsonEnvelopeReader`](../envelope.py) like the reader of the other Gemini-family tool,
   described below.
7. **The version is checked.** The base class runs `gemini --version` within `VERSION_TIMEOUT_S`, 10 seconds for this
   adapter, and returns the first non-empty line, or nothing with a warning.

### Agents and skills from the neutral packs

The agents and the skills are not written by hand for Gemini CLI. The neutral agent and skill packs are rendered into its files ([REQ-T05-15](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [REQ-T13-10](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)):

- `agent_files()` lists one file per copy of each agent of the pack, and `render_agent()` writes each agent as Markdown with a YAML front matter: the name, the description, the model of the agent's tier (`model_for_tier()`) and the tool names of its generic tools (`agent_tools()`, from `TOOL_NAMES`), one item of a YAML list.
- `skill_files()` lists one file per copy of each skill of the pack, and the command skills of [`I-T05-01`](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) come with them.
- `finish_file()` drops the `side-effects` line of each skill and command file. Gemini CLI has no setting that leaves a skill to the person, so a skill with side effects gets no invocation setting, and the base class reports that lack.

```mermaid
flowchart LR
    pack[Neutral agent and skill packs] --> files[agent_files and skill_files]
    files --> render[render_agent: the tools as a YAML list]
    render --> finish[finish_file: side-effects line dropped]
    finish --> out[Gemini CLI files at the scope]
    lacks[lacks: what the tool cannot do] -.-> out
```

What Gemini CLI lacks is reported by `lacks()` with what replaces it, never dropped silently ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). The generated files follow the vendor's published practice ([REQ-T13-13](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)).

### The files at each scope

| Scope | Root | Files |
| --- | --- | --- |
| Project | the repository, `.` | `GEMINI.md`, `.gemini/agents/*.md`, `.gemini/skills/<name>/SKILL.md`, `.gemini/commands/*.toml` and `.gemini/settings.json` |
| Global | `~/.gemini` | `GEMINI.md`, `agents/*.md`, `skills/<name>/SKILL.md` and `commands/*.toml`, without the settings |

The settings of the project scope hold three things: the `tools.exclude` list, which removes the Git actions of
`FORBIDDEN_ACTIONS` from the shell, the `hooks` (`BeforeTool` hooks with `hscaffold hook guard-git` and `hscaffold hook guard-confirm` on `run_shell_command` and
`hscaffold hook guard-ownership` on `write_file|replace`, and an `AfterTool` formatter with
`hscaffold hook format-edited` on `write_file|replace`), and the `mcpServers` table, empty for now. The global scope has no
settings, because the hooks belong to the repository ([BR-F3-05](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).

### The hooks

The hook contract ([I-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)) gives every tool the same catalogue of hooks ([REQ-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).
The mapping of this adapter, [`hook/mapping.py`](hook/mapping.py), wires the hooks that Gemini CLI has an event for, and
reports each other hook as a lack ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). Its settings file is the template
[`settings.json`](../../../../conf/templates/adapter/ai/gemini/settings.json).

| Hook | Gemini CLI event | Matcher | Command written to `settings.json` |
| --- | --- | --- | --- |
| `guard-git` | `BeforeTool` | `run_shell_command` | `hscaffold hook guard-git --tool gemini` |
| `guard-confirm` | `BeforeTool` | `run_shell_command` | `hscaffold hook guard-confirm --tool gemini`, which refuses an agent's `--yes` on a command of `hscaffold` ([REQ-T08-07]((../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md))) |
| `guard-ownership` | `BeforeTool` | `write_file\|replace` | `hscaffold hook guard-ownership --tool gemini` |
| `format-edited` | `AfterTool` | `write_file\|replace` | `hscaffold hook format-edited --tool gemini` |

The three hooks that Gemini CLI has no event for are lacks, each with its replacement:

| Hook | Why it is a lack | What replaces it |
| --- | --- | --- |
| `guard-role` | Gemini CLI has no event that tells the role of the agent that calls a tool. | The role's limits are passed on the command line where Gemini CLI allows it. |
| `check-touched` | Gemini CLI has no event that fires when an agent stops. | The orchestrator runs the checks at hand-back. |
| `sync-branches` | Gemini CLI has no event that fires when a session starts. | The person prunes the branches by command. |

The hook reads the event as a JSON object with `cwd`, `tool_name` and `tool_input`. When a hook refuses, the mapping
answers with exit code `2` and writes the messages of the decision on the standard error, which is the answer the
contract expects ([I-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)). The mapping does not write anything on the standard output for a refusal.

Gemini CLI does not show the status line: it has no status line that a command can fill, so the person runs
`hscaffold status-line` instead.

### Every template, file by file

The adapter lists 9 files, and the catalogue `adapter.ai.gemini.templates` of [`app.yaml`](../../../../conf/app.yaml) holds the same 9 rows. The template ids are
`gemini-<name>`. The engine fills each template with the values of `harness.yaml` (`{{ project.name }}` is the
project's name). At the global scope the root is `~/.gemini` and the `.gemini/` folder name is dropped from the path.

| Template (in `conf/templates/adapter/ai/gemini/`) | Kind | Project scope | Global scope | What it holds |
| --- | --- | --- | --- | --- |
| [`GEMINI.md`](../../../../conf/templates/adapter/ai/gemini/GEMINI.md) | Instructions | `GEMINI.md` | `~/.gemini/GEMINI.md` | Generic instructions for every Gemini CLI session: read a file before changing it, keep changes small, never commit, merge, rebase, stash, reset or push, and call `hscaffold` for what the harness manages. The rule block is placed in it by `GeminiRuleLayout` |
| [`settings.json`](../../../../conf/templates/adapter/ai/gemini/settings.json) | Permissions (also the hooks) | `.gemini/settings.json`, repository only, merged key by key | Not written | `tools.exclude`: the six Git commands as `run_shell_command(git ...)`; a `BeforeTool` hook on `run_shell_command` running `hscaffold hook guard-git` and another running `hscaffold hook guard-confirm`, and one on `write_file\|replace` running `hscaffold hook guard-ownership`; an `AfterTool` hook on `write_file\|replace` running `hscaffold hook format-edited`; and an empty `mcpServers` |
| [`skills/hscaffold/SKILL.md`](../../../../conf/templates/adapter/ai/gemini/skills/hscaffold/SKILL.md) | Skill | `.gemini/skills/hscaffold/SKILL.md` | `~/.gemini/skills/hscaffold/SKILL.md` | Run `hscaffold --help`, call the command the work needs, and report its output as it is |
| [`skills/interview/SKILL.md`](../../../../conf/templates/adapter/ai/gemini/skills/interview/SKILL.md) | Skill | `.gemini/skills/interview/SKILL.md` | `~/.gemini/skills/interview/SKILL.md` | The requirements interview: one question at a time with two to four options, the recommended one first; without structured questions the options are numbered, `0` for a free answer, with `later`, `not applicable` and `back` accepted; only the person answers; a proposal is marked `(Proposed)`; each answer is written to `docs/INTERVIEW.md` with the person's name and the date; the generation of the specifications is never started |
| [`skills/rule-add/SKILL.md`](../../../../conf/templates/adapter/ai/gemini/skills/rule-add/SKILL.md) | Skill | `.gemini/skills/rule-add/SKILL.md` | `~/.gemini/skills/rule-add/SKILL.md` | The front matter, and the steps that add a rule from the chat: the draft is proved with `hscaffold rule add` on a broken and a clean example, and the person approves it before `hscaffold upgrade` renders it for each tool |
| [`commands/ticket-plan.toml`](../../../../conf/templates/adapter/ai/gemini/commands/ticket-plan.toml) | Command | `.gemini/commands/ticket-plan.toml` | `~/.gemini/commands/ticket-plan.toml` | A `description` and a `prompt`: plan the ticket given after the prompt, write its plan, and stop for a person's approval |
| [`commands/ticket-run.toml`](../../../../conf/templates/adapter/ai/gemini/commands/ticket-run.toml) | Command | `.gemini/commands/ticket-run.toml` | `~/.gemini/commands/ticket-run.toml` | A `description` and a `prompt`: run the approved plan of the ticket given, and stop for a person's code review |

The agents come from the neutral agent pack, rendered with the model of their tier and Gemini CLI's tool list. Their
files are listed in the table of the scope's files above, under `.gemini/agents/`. The
instructions file is not repository only, so unlike Claude Code's it is also written at the global scope.

### Reading the instruction files

`GeminiInstructionReader` is the gemini member of the reading of instruction files, the common interface of
[REQ-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md) (one interface for every AI coding tool), specified by [I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) and used by the
extraction of [UC-F2-02](../../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md). It overrides `instruction_reader()` of the adapter, which gives a new reader, and it
reads `GEMINI.md` at the project root, `.gemini/GEMINI.md` and the Markdown of `.gemini/agents/`, and follows the `@path` includes.

Gemini CLI loads `GEMINI.md`, the `GEMINI.md` of `.gemini/` and the agent files of `.gemini/agents/`. Like Claude Code, it follows the `@path` includes of those files, so the reader does too. Its base, [`core/instruction/`](../../../../core/instruction/README.md), does the expansion, the sorting and the reading, so this class only names the files and the include pattern.

```mermaid
flowchart LR
    A[GEMINI.md] -->|@path include| B[included Markdown]
    C[.gemini/GEMINI.md] --> D[GeminiInstructionReader]
    E[.gemini/agents/ Markdown] --> D
    A --> D
    B --> D
    D --> F[rules of the project]
    F[.gemini/settings.json] --> G[GeminiSettingReader]
    G --> H[tools.exclude and hook commands]
```

The reader's `setting_reader()` gives a `GeminiSettingReader`, which reads `.gemini/settings.json`: the list `tools.exclude[]` of excluded actions and the hook commands at `hooks.*[].hooks[].command`.

### Classes and methods

| Class | File | Role |
| --- | --- | --- |
| `GeminiAdapter` | [`gemini.py`](gemini.py) | The adapter. Subclasses `AiToolAdapter[GeminiOutputReader]`. It has every capability but the structured output, the rate-limit answer, the reasoning levels and the turn limit. Its own `LACKS` rows are the structured output and the rate-limit answer, and the base class adds the other two. It has no `templates()` method: its files come from `TEMPLATES` |
| `GeminiOutputReader` | [`output/output.py`](output/output.py) | A `JsonEnvelopeReader` that only names its tool |
| `GeminiRuleLayout` | [`rule/layout.py`](rule/layout.py) | The rules go in `GEMINI.md`, with no size limit and no front matter: a new file is the block alone |

`GeminiAdapter` adds one public method to those of [`AiToolAdapter`](../README.md): `rule_layout()`, which returns a new
`GeminiRuleLayout`. `INSTRUCTION_PATHS` are `GEMINI.md` and `.gemini/GEMINI.md`, and `INSTRUCTION_GLOBS` the
`*.md` files of `.gemini/agents`. A kind with no file here (`rule`, `ci`, `skeleton`) raises
`SEAdapterKindUnsupported` from `_target_path`. The actions an agent never takes, in `FORBIDDEN_ACTIONS`, are written
as `git commit`, `git merge`, `git rebase`, `git stash`, `git reset` and `git push`.

### How the output is read

`GeminiOutputReader.read()` takes the standard output of `gemini -p --output-format json`, which is one JSON object:

1. A non-zero exit code is an unreadable output, and the standard error is never quoted.
2. The output must be one JSON object, and it must not hold an `error` key.
3. The `response` key is the text of the answer. Without a text, the output is unreadable.
4. If that text is itself a JSON object, it is the structured result. Otherwise the result is empty.
5. The tokens are the `total` of each model under `stats.models`, keyed by the model's name. When no model reports
   tokens, the tokens are empty.

### Models and reasoning

The models of the tiers come from the `google` catalogue ([REQ-T05-10](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)). Its reasoning levels are
thinking budgets, `1024` for `low`, `8192` for `medium` and `24576` for `high`, but the Gemini CLI has no option that
passes one. The command line sets only the `--model` of the tier, so the reasoning level is one of the lacks below.
The turn limit is not passed either, and the engine's time limit (`timeout_s`) stands in for the turns.

The budgets are the catalogue's, as the owner confirms them.

### What Gemini CLI lacks

| Capability | Lack | Replacement |
| --- | --- | --- |
| Structured output | Gemini CLI cannot hold its answer to a JSON schema | The orchestrator parses the answer text of the JSON envelope as the result |
| Rate-limit answer | Gemini CLI does not tell a rate-limit answer | A rate-limited run ends as a failed run, and no hold is reported from the tool |
| Reasoning levels | Gemini CLI has no option for a thinking budget | The level is ignored, and the Gemini CLI uses its own default |
| Turn limit | Gemini CLI has no turn-limit option | The engine's time limit, the `timeout_s` of the request, stands in for the turns |
| `GeminiSettingReader` | [`instruction/setting.py`](instruction/setting.py) | Reads `.gemini/settings.json`: the list `tools.exclude[]` of excluded actions, and the hook commands at `hooks.*[].hooks[].command` |

Gemini CLI has no fail-closed form, so a guard hook that fails or times out lets its action through. The mapping sets no
`FAIL_CLOSED`, and `fail_closed_lack()` reports that lack for the hooks capability and logs it at `WARNING`. It is kept
apart from `hook_lacks()`.

Gemini CLI's agents come only from the agent pack, through `agent_files()` and `render_agent()`: no per-tool agent template remains, so no `gemini-agent-*` template id is looked up.

### The desktop capabilities

Gemini CLI has no desktop profile of its own, so it keeps the default one of the base class, which lacks all five
desktop capabilities: the plugin bundle, the MCP client, notify, the scheduled run and the conversation. Each lack has
the default replacement and a message that names Gemini CLI. `lacks()` reports the five with the other lacks of the
tool, and `hscaffold doctor` shows them. `desktop_gaps()` returns nothing, because the declared capabilities of
Gemini CLI are also none of the five
([REQ-T05-13](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md)).

```mermaid
flowchart LR
    profile[default desktop_profile] --> plugin[plugin bundle: lack]
    profile --> mcp[MCP client: lack]
    profile --> notify[notify: lack]
    profile --> scheduled[scheduled run: lack]
    profile --> conversation[conversation: lack]
```

## 🕸️ Code graph

![graphify graph of the Gemini CLI adapter](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/ai/gemini
```

## 📁 Structure

```text
src/hscaffold/extension/adapter/ai/gemini/
├── .graphify/          # The code graph of this folder, drawn by readmes.py
├── README.md           # This page
├── __init__.py         # Package marker, no code
├── gemini.py           # GeminiAdapter: the scopes, the files, the command and the lacks
├── instruction/        # The reader of the instruction files of Gemini CLI: GEMINI.md, .gemini/ and its agents, with @path includes
│   ├── __init__.py     # Package marker, no code
│   ├── reader.py       # GeminiInstructionReader: follows the @path includes of GEMINI.md
│   └── setting.py     # GeminiSettingReader: the excluded actions and the hook commands of settings.json
├── output/             # The reader of the JSON output of gemini -p
│   ├── __init__.py     # Package marker, no code
│   └── output.py       # GeminiOutputReader: reads the envelope into an agent output
└── rule/               # The layout of the rules, where the tool reads them
    ├── __init__.py     # Package marker, no code
    └── layout.py       # GeminiRuleLayout: the rules in GEMINI.md, with no size limit
```

## 🔧 Configuration

The adapter has no configuration file of its own. Its constants are in
[`gemini.py`](gemini.py): the executable (`gemini`), the root and the folder of each scope, the models
of the tiers, the tool names, the options of the command line and the time allowed to read the version. The scopes
themselves are the two of [D24](../../../../../../docs/specs/06-decisions/product/d24-project-or-global-scope.md).

## 📖 Related documentation

- [REQ-T05-10, one model catalogue per provider](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), the models of the tiers and their reasoning levels.
- [REQ-T05-07, what a tool lacks](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), the capabilities this adapter reports as lacks.
- [I-T05-01, the adapter interface](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), which every adapter implements.
- [BR-F5-10, each agent kind runs on its tier](../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), the tier of each agent.
- [D43, workflows as provider-neutral data](../../../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), why the tiers are not names of models.

- [`ai/`](../README.md): the AI coding tool adapters, and the base class every adapter extends.
- [`codex/`](../codex/README.md) and [`claude/`](../claude/README.md): the two adapters of the first release
  that are already delivered.
- [T5 capability, AI coding tool adapters](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md),
  the specification this adapter delivers.
- [Q14, Gemini CLI and Cursor changed in 2026](../../../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md),
  the open question on the current form of the CLI.
