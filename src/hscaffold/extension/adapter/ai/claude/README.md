<p align="center">
  <h1 align="center">🤖 <code>ai/claude/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The Claude Code adapter</b> says which files <b>Claude Code</b> reads, where they go, and how a <b>headless run</b>
  is started, and it writes nothing itself. The engine fills its templates and records each file in a <b>manifest</b>,
  so the <b>same harness</b> installs in the same way at project and at global scope.
</p>

> [!NOTE]
> **Status:** T1.06 delivers `ClaudeCodeAdapter`, its templates and its scopes, paths, tier models and headless command.
> T1.10 delivered the upgrade, the uninstall and the `doctor` command, and T1.11 the settings key by key, the permissions,
> the CI settings, the MCP file and the folder rules of the adapter.
> T9.50 adds the Bash sandbox of writing headless runs, in [`sandbox/`](sandbox/sandbox.py).
> The rules come with P3, and the runs of the harness with P5, of the
> [roadmap](../../../../../../docs/specs/00-vision/roadmap/README.md). The command `hscaffold hook <name>` (T3.03) has a
> name that is **Proposed**: it waits for the answer to [Q10](../../../../../../docs/specs/07-questions/q10-hooks-on-windows.md).

> [!WARNING]
> **Hooks that do not exist yet.** The engine's hook catalogue (`HookName`) holds only `check-touched` and `format-edited`. The generated `.claude/settings.json` calls `guard-git`, `guard-ownership` and `sync-branches`, and `.claude/ci/settings.json` calls `guard-role`: none of the four exists, so on a generated project each of those hooks fails with exit code 2, which Claude Code reads as a refusal of the tool call. Its `statusLine` runs `hscaffold status-line`, a command the engine does not have either (`No such command 'status-line'`). Only `format-edited` and `check-touched` work today. `hscaffold hook <name>` with any other name exits with code `2` (checked: `hscaffold hook guard-git` prints that the name is not one of `check-touched` and `format-edited`).Until then, criterion 7 of REQ-T05-02 (each hook calls a working `hscaffold hook <name>`) is not met, and criteria 1 to 6 concern the files, not the hooks. The missing hooks are built by T3.13 ([REQ-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [roadmap](../../../../../../docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)).


## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

Claude Code reads its instructions from `CLAUDE.md`, its agents, skills and commands from `.claude/`, and its hooks and
permissions from `.claude/settings.json`. This folder is the one place that knows those paths. It implements
`ClaudeCodeAdapter`, a subclass of `AiToolAdapter` (see [`../tool.py`](../tool.py)), which the
engine calls for three things:

- the list of files to write at each scope, each with the template it is rendered from;
- the command line of a headless run, `claude -p`, with the model of the tier and the tools the agent may use;
- the reading of the JSON output that the run returns.

In short, the adapter:

- installs the harness in the files Claude Code reads, at project scope (`CLAUDE.md` and `.claude/`) and at global scope
  (`~/.claude/`, agents and skills only);
- never writes what belongs to one repository at global scope;
- makes the project file win over the global file of the same name;
- builds the `claude -p` command line of a headless run, with the model of the tier, the allowed tools and the JSON output;
- reports a missing `claude` instead of crashing;
- has its hooks call `hscaffold hook <name>` (**Proposed**, waiting for [Q10](../../../../../../docs/specs/07-questions/q10-hooks-on-windows.md)).

The adapter never writes a file, never runs a command by itself and never reads a secret. The engine does the writing,
through [`managed/`](../../../../engine/managed/README.md), and the run, through the headless command it gets from the adapter.

The adapter is found through the `hscaffold.ai_tools` entry point of [`pyproject.toml`](../../../../../../pyproject.toml),
under the name `claude-code`. It delivers the following specifications of the
[T5 capability, AI coding tool adapters](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md):

| Delivers | Specification |
| --- | --- |
| Claude Code files installed at project and at global scope | [REQ-T05-02](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md) |
| The project and the global scopes, and what each one holds | [REQ-T05-06](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md) |
| The interface every adapter implements | [I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) |
| The installation scope of a file | [E-F3-03](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md) |
| Installing the AI coding tool files at project or global scope | [UC-F3-03](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md) |

## 💼 Business logic

The adapter enforces the rules below, which keep a team's work in its repository and let a person set a default for
every project once.

- **What belongs to one repository never goes to the global scope** ([BR-F3-05](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
  The instructions, the settings with the hooks and the permissions, and the rules are written at project scope only,
  so a repository's own rules never reach another project. The adapter marks them `repository_only`.
- **The project file wins over the global one of the same name** ([BR-F3-04](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)).
  When both exist, `file_in_force` returns the project file, so the global default never overrides a project's choice.
- **Global scope holds agents and skills only.** A person gets the same agents and skills in every project, without the
  files that describe one repository.
- **The requirements interview is a skill at both scopes.** The adapter installs the `interview` skill at project
  scope, in `.claude/skills/interview/SKILL.md`, and at global scope, in `~/.claude/skills/interview/SKILL.md`, so
  a person can start it in any project ([REQ-T05-06](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md), [D30](../../../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md)). Claude Code starts it with `/interview`
  ([UC-F11-01](../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), Proposed), and shows each question as a structured choice, as [S-F11-01](../../../../../../docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md) describes. The interface is
  [I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- **A missing tool is reported, never a crash.** When `claude` is not on the `PATH`, `check_available` reports the tool
  as not installed, and the headless command is refused with `SEAdapterHeadlessUnavailable`, which says to install Claude
  Code and sign in. The files of the install do not depend on the tool, so the install itself still runs.
- **The model follows the tier.** The tiers come from the `anthropic` catalogue ([REQ-T05-10](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)), where
  the strong tier is `opus`, the mid tier `sonnet` and the light tier `haiku`, so the cost of a run follows the work it does ([TKT-7](../../../../../../docs/harness/rules/tkt-7.md)).
- **An agent never takes a forbidden action.** The adapter sets the actions an agent never takes, in its
  `FORBIDDEN_ACTIONS` constant, such as a commit, a merge, a push or a release. The base class returns them, and the
  adapter only declares them: no code reads the list yet. The generated `settings.json` denies the six Git commands on its own, and the guards that would enforce the rest are those of T3.13.
- **The rules reach Claude Code in its own layout.** The rules of the harness are written into `.claude/rules/index.md`, between the hscaffold rules markers, and the file declares no size limit ([BR-F7-04](../../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), [REQ-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)).

## ⚙️ How it works

```mermaid
classDiagram
    class AiToolAdapter~OutputReaderT~ {
        <<abstract>>
        +scopes() List~ScopeSpec~
        +files(config, scope) List~FileSpec~
        +headless_command(request) HeadlessCommand
        +read_output(stdout, stderr, exit_code) AgentOutput
        +forbidden_actions() List~str~
        +_version(executable) Optional~str~
        +_tier_models() Dict~AgentTier, str~
    }
    class ClaudeCodeAdapter {
        +ID = "claude-code"
        +CATALOG_PROVIDER = "anthropic"
        +REASONING_ARGUMENTS
        +TURN_ARGUMENTS
        +FORBIDDEN_ACTIONS
        +TOOL_NAMES
        +HOOK_EVENTS
        +templates() List~Template~
        +scope_folder(scope, project_root, home_root) Path
        +file_in_force(kind, name, project_root, home_root) Path
        +_templates() List~Tuple~
    }
    class ClaudeCodeOutputReader {
        +read(stdout, stderr, exit_code) AgentOutput
    }
    class Template {
        +id
        +version
        +path
    }
    class TemplateRenderer
    class Generation
    class ManifestFile
    class Registry
    class ClaudeCodeSandbox {
        +ADAPTER_ID = "claude-code"
        +SETTINGS_OPTION = "--settings"
        +WRITING_TOOLS
        +writes(request) bool
        +available() bool
        +settings(request) str
        +arguments(request) List~str~
        +lack() Lack
        +lacks_for(request) List~Lack~
        +check(request)
        +interactive_on(project_root, home_root) bool
    }
    class ClaudeCodeRuleLayout {
        +TOOL_ID = "claude-code"
        +PATH = ".claude/rules/index.md"
        +BYTES_MAX = None
    }
    AiToolAdapter <|-- ClaudeCodeAdapter
    AiToolAdapter ..> ProviderCatalogFile : catalog() of CATALOG_PROVIDER
    ProviderCatalogFile ..> ProviderCatalog : reads model-catalog.anthropic of app.yaml
    AiToolAdapter ..> ReasoningSetting : setting_for_reasoning() builds it from the catalogue, for --effort
    ClaudeCodeAdapter --> ClaudeCodeOutputReader : output_reader
    ClaudeCodeAdapter --> ClaudeCodeRuleLayout : rule_layout()
    ClaudeCodeAdapter ..> Template : lists the files of conf/templates/adapter/ai/claude/
    TemplateRenderer ..> Template : renders each one
    Generation ..> ManagedFile : writes the rendered texts
    Generation ..> ManifestFile : records what was written
    ClaudeCodeAdapter --> ClaudeCodeSandbox : sandbox, for the runs that write
    ClaudeCodeSandbox ..> AgentRequest : settings() and arguments() read its sandbox and tools
    ClaudeCodeSandbox ..> Lack : lack() reports TOOL_LIMITS where it cannot run
    Registry ..> ClaudeCodeAdapter : finds it by hscaffold.ai_tools
```

The rules go into `.claude/rules/index.md`. [`rule/layout.py`](rule/layout.py) names that path and the line limit of `ClaudeCodeRuleLayout`: `INSTRUCTION_LINES_MAX` is 200 lines, from Claude Code's advice to keep its instruction files short. The layout sets no byte cap (`SESSION_CAP_BYTES` is none), and the base class [`RuleLayout`](../layout.py) writes the block between the rules markers.

The adapter works in four steps, in [`claude.py`](claude.py) and the base class
[`AiToolAdapter`](../tool.py):

1. **Declare the scopes.** The base class's `scopes` returns, from `GLOBAL_ROOT` and the kinds, the project scope, rooted at `.`, with every project kind, and the global
   scope, rooted at `~/.claude`, with the instructions, agents, skills and commands kinds. The global kinds are
   declared, but only agents and skills have files there today: the agent files and the command skills.
2. **List the files of a scope.** `_templates` gives one row per file, with its template id `claude-code/<name>`:
   the instructions, one agent file per name of `AGENT_NAMES`, one skill file per name of `SKILL_NAMES`, then the
   settings, the rule index, the CI settings and the MCP servers. The base class's `_files` turns each row into a
   `FileSpec`, leaves out the repository-only ones at global scope, and asks `_target_path` for each path (see the
   table below).
3. **Declare the templates.** `templates` maps each template id to its file in [`conf/templates/adapter/ai/claude/`](../../../../conf/templates/adapter/ai/claude/), and sorts
   them by id. The engine renders them through [`TemplateRenderer`](../../../../engine/managed/file/template/template.py),
   with the values of `harness.yaml`, and writes them through [`Generation`](../../../../engine/managed/generation/generation.py),
   which creates a missing scope folder and its parents, so that a first global install writes `~/.claude`.
4. **Run and read a headless command.** `_headless_command` builds `claude -p --model <model> --output-format json`,
   adds `--settings` with the settings file of the request when it names one (the CI settings in CI), adds `--allowedTools` with the tool names of the request, and sends the prompt on the standard input, in the
   worktree of the request. `read_output` hands the output to
   [`ClaudeCodeOutputReader`](output/output.py), an `AgentOutputReader` that reads the JSON object: the `result` text, the `structured_output` when it is
   there, and the tokens of each model from `modelUsage`. An error reported by the tool, or an output that is not JSON,
   raises `SEAdapterOutputUnreadable` with the advice to run the agent again. A failed exit code with a readable result
   is only a warning. The standard error is never logged.

`file_in_force` answers which file counts for a kind and a name: the project file when it exists, otherwise the global
one, and only for the kinds the global scope holds ([BR-F3-04](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)).

The hooks of [`settings.json`](../../../../conf/templates/adapter/ai/claude/settings.json) call the engine's `hscaffold hook <name>` command. The
adapter maps each hook name to the Claude Code event it fires on, in `HOOK_EVENTS`.

### Agents and skills from the neutral packs

The agents and the skills are not written by hand for Claude Code. The neutral agent pack and the neutral skill pack are
rendered into each tool's files ([REQ-T05-15](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [REQ-T13-10](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)):

- `agent_files()` lists one file per copy of each agent of the pack, and `render_agent()` writes its Markdown with a
  YAML front matter: the name, the description, the model of the agent's tier (`model_for_tier()`) and the tool names
  of its generic tools (`agent_tools()`, from `TOOL_NAMES`).
- `skill_files()` lists one file per copy of each skill of the pack, and the command skills of
  [`I-T05-01`](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) come with them.
- `finish_file()` shapes the text of each skill and command file: it drops the `side-effects` line of the neutral
  front matter, then adds the tool's invocation setting to a file with side effects.
- The neutral overrides apply first, and the tool's own overrides after them, so a tool's file keeps what it needs.



Claude Code agents sit at `.claude/agents/<kind>.md`, and a skill with side effects gets `disable-model-invocation: true` in its front matter, so that only a person starts it.

```mermaid
flowchart LR
    pack[Neutral agent and skill packs] --> files[agent_files and skill_files]
    files --> render[render_agent: front matter from the tier and the generic tools]
    render --> finish[finish_file: side-effects line dropped, invocation setting added]
    finish --> out[Claude Code files at the scope]
    lacks[lacks: what the tool cannot do] -.-> out
```

What Claude Code lacks is reported by `lacks()` with what replaces it, never dropped silently
([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). The generated files follow the vendor's published practice
([REQ-T13-13](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)).


### 🗂️ Paths, models and tools

Paths of the files, relative to the root of each scope:

| Kind | Project scope (`.`) | Global scope (`~/.claude`) |
| --- | --- | --- |
| Instructions | `CLAUDE.md` | not written |
| Agent | `.claude/agents/<name>.md` | `~/.claude/agents/<name>.md` |
| Skill | `.claude/skills/<name>/SKILL.md` | `~/.claude/skills/<name>/SKILL.md` |
| Command | `.claude/commands/<name>.md` | `~/.claude/commands/<name>.md` (declared, none written: each command is a skill, below) |
| Hooks and permissions | `.claude/settings.json` | not written |
| Hooks and permissions of the agents in CI | `.claude/ci/settings.json` | not written |
| MCP servers | `.mcp.json` | not written |
| Rule | `.claude/rules/index.md` | not written |

### Every template, file by file

The adapter lists 22 files, each from one template of [`conf/templates/adapter/ai/claude/`](../../../../conf/templates/adapter/ai/claude/) with the id `claude-code/<name>`,
and 14 command skills, each from one shared template of [`conf/templates/adapter/ai/command/`](../../../../conf/templates/adapter/ai/command/) with the id
`claude-code-command-<name>`. The engine fills a template with the values of `harness.yaml` (`{{ project.name }}` is the
project's name) and writes it at the path below. A file marked **repository only** is never written at global scope.

| Template (in `conf/templates/adapter/ai/claude/`) | Kind | Project scope | Global scope (`~/.claude`) | What it holds |
| --- | --- | --- | --- | --- |
| [`instructions.md`](../../../../conf/templates/adapter/ai/claude/instructions.md) | Instructions | `CLAUDE.md`, repository only | Not written | The project name as the title, and one sentence: the files of the harness are managed by `hscaffold`, so change them through the overrides folder |
| [`rules/index.md`](../../../../conf/templates/adapter/ai/claude/rules/index.md) | Rule | `.claude/rules/index.md`, repository only | Not written | The title `Rules` and one sentence saying the rules are rendered by `hscaffold` from the rule index and the language packs. The rule block is placed in it by `ClaudeCodeRuleLayout` |
| [`settings.json`](../../../../conf/templates/adapter/ai/claude/settings.json) | Permissions (also the hooks) | `.claude/settings.json`, repository only, merged key by key | Not written | The allow and deny lists, the six hooks, the environment and the status line, described under [Settings, permissions and hooks](#settings-permissions-and-hooks) |
| [`ci/settings.json`](../../../../conf/templates/adapter/ai/claude/ci/settings.json) | CI | `.claude/ci/settings.json`, repository only | Not written | The `guard-role` hook on every tool and the CI deny list |
| [`mcp.json`](../../../../conf/templates/adapter/ai/claude/mcp.json) | Permissions | `.mcp.json`, repository only, merged key by key | Not written | `{"mcpServers": {}}`: no MCP server yet |
| [`agents/<name>.md`](../../../../conf/templates/adapter/ai/claude/agents/) (13) | Agent | `.claude/agents/<name>.md` | `agents/<name>.md` | A front matter with `name`, `description` and `model` (the tier's model, see below), then one sentence: the instructions of the agent come with P5 |
| [`skills/board.md`](../../../../conf/templates/adapter/ai/claude/skills/board.md) | Skill | `.claude/skills/board/SKILL.md` | `skills/board/SKILL.md` | A front matter (`name`, `description`: show the board in the terminal) and one sentence: the skill runs `hscaffold board` |
| [`skills/release.md`](../../../../conf/templates/adapter/ai/claude/skills/release.md) | Skill | `.claude/skills/release/SKILL.md` | `skills/release/SKILL.md` | The front matter, and one sentence: the skill runs `hscaffold release`, only after the person asked for a release |
| [`skills/interview.md`](../../../../conf/templates/adapter/ai/claude/skills/interview.md) | Skill | `.claude/skills/interview/SKILL.md` | `skills/interview/SKILL.md` | The requirements interview of the project: one question at a time through the `AskUserQuestion` tool with two to four options, the recommended one first; only the person answers; a proposal is marked `(Proposed)`; a topic can be left open or not applicable with a reason; each answer is written at once, with the person's name and the date, to `docs/INTERVIEW.md`; the generation of the specifications is never started |
| [`skills/rule-add.md`](../../../../conf/templates/adapter/ai/claude/skills/rule-add.md) | Skill | `.claude/skills/rule-add/SKILL.md` | `skills/rule-add/SKILL.md` | The front matter, and the steps that add a rule from the chat: the draft is proved with `hscaffold rule add` on a broken and a clean example, and the person approves it before `hscaffold upgrade` renders it for each tool |
| `command/<name>.md` (14, shared) | Skill | `.claude/skills/<name>/SKILL.md` | `skills/<name>/SKILL.md` | The front matter, with the person command's summary, and the one command line `hscaffold <words> <arguments>` the skill runs, with the arguments passed through and its output shown in the chat |

The 13 agents, with the `model` each one names in its front matter. The same tiers run through the other adapters:

| Tier | Model | Agents |
| --- | --- | --- |
| Strong | `opus` | `planner`, `reviewer`, `efficiency-analyst` |
| Mid | `sonnet` | `implementer`, `test-writer`, `frontend-implementer`, `integrator`, `ticket-writer`, `explainer` |
| Light | `haiku` | `doc-writer`, `scribe`, `verifier`, `runner` |

The tiers of the agent kinds come from the `agent-kinds` section of [`app.yaml`](../../../../conf/app.yaml), which names the tier of each kind. A headless run takes its kind's tier from there, but no agent definition is rendered for the other 11 kinds: the engine starts them headless with their brief ([REQ-T06-21](../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)).


The `board` and `release` skills and the agents are placeholders: they name what they do, and their real instructions
come with P5. The adapter lists no file of the `command` kind: each person command is a skill of the table, as
[REQ-T13-10](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) asks.

Hooks, and the Claude Code event each one fires on:

| Hook | Event | Command |
| --- | --- | --- |
| `guard-git` | `PreToolUse` | `hscaffold hook guard-git` |
| `guard-confirm` | `PreToolUse` | `hscaffold hook guard-confirm` |
| `guard-ownership` | `PreToolUse` | `hscaffold hook guard-ownership` |
| `format-edited` | `PostToolUse` | `hscaffold hook format-edited` |
| `check-touched` | `SubagentStop` | `hscaffold hook check-touched` |
| `sync-branches` | `SessionStart` | `hscaffold hook sync-branches` |

The tier models come from the `anthropic` catalogue, as [the models and reasoning](#models-and-reasoning) section
explains. The table below shows them with the tool names.

Tier models and tool names:

| Tier | Model | | Generic tool | Claude Code tool names |
| --- | --- | --- | --- | --- |
| Strong | `opus` | | Read | `Read` |
| Mid | `sonnet` | | Search | `Grep`, `Glob` |
| Light | `haiku` | | Edit | `Edit` |
| | | | Write | `Write` |
| | | | Shell | `Bash` |

The output of a headless run is `json`. The version of the tool is read by the base class, with the default option
`--version` and the default time limit of 30 seconds (`VERSION_TIMEOUT_S`), as [`ai/README.md`](../README.md) explains.

### Reading the instruction files

`ClaudeCodeInstructionReader` is the claude member of the reading of instruction files, the common interface of
[REQ-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md) (one interface for every AI coding tool), specified by [I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) and used by the
extraction of [UC-F2-02](../../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md). It overrides `instruction_reader()` of the adapter, which gives a new reader, and it
reads `CLAUDE.md` at the project root and every Markdown file of `.claude/`, and follows the `@path` includes of those files.
Its `setting_reader()` gives a `ClaudeCodeSettingReader`, which reads `.claude/settings.json` for the denied actions
(`permissions.deny`) and the hook commands (`hooks`), so that the rules and the guards of one tool are read by that tool's
own class ([UC-F2-02](../../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), [REQ-T13-09](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).

The instruction files are the rules a person writes for the agent. Claude Code loads `CLAUDE.md`, and every `@path` line of it or of the files it includes is loaded too, so the reader follows those includes as the tool does. Its base, [`core/instruction/`](../../../../core/instruction/README.md), does the expansion, the sorting and the reading, so this class only names the files and the include pattern.

```mermaid
flowchart LR
    A[CLAUDE.md] -->|@path include| B[included Markdown]
    C[.claude/ Markdown] --> D[ClaudeCodeInstructionReader]
    A --> D
    B --> D
    D --> E[rules of the project]
    F[.claude/settings.json] --> G[ClaudeCodeSettingReader]
    G --> H[permissions.deny and hooks commands]
```

### Classes and methods

| Class | File | Role |
| --- | --- | --- |
| `ClaudeCodeAdapter` | [`claude.py`](claude.py) | The adapter. Subclasses `AiToolAdapter[ClaudeCodeOutputReader]`, has every capability but the rate-limit answer (its `LACKS` row), and takes the executable (`claude` by default) and a logger |
| `ClaudeCodeOutputReader` | [`output/output.py`](output/output.py) | Reads the JSON object of `claude -p --output-format json`: the `result` text, the `structured_output` object when there is one (else the text when it is a JSON object), and the tokens of each model from `modelUsage` (`inputTokens` plus `outputTokens`, `None` when any entry is malformed). A non-zero exit code is only a warning, since the object has its own `is_error`: `true` raises `SEAdapterOutputUnreadable`, as does a missing `result` |
| `ClaudeCodeInstructionReader` | [`instruction/reader.py`](instruction/reader.py) | Reads `CLAUDE.md` and the Markdown of `.claude/`, following the `@path` includes, and gives its setting reader |
| `ClaudeCodeSettingReader` | [`instruction/setting.py`](instruction/setting.py) | Reads `.claude/settings.json`: the list `permissions.deny[]` of denied actions, and the hook commands at `hooks.*[].hooks[].command` |
| `ClaudeCodeRuleLayout` | [`rule/layout.py`](rule/layout.py) | The rules go in `.claude/rules/index.md`, with no size limit and no front matter: a new file is the block alone |

Public methods of `ClaudeCodeAdapter` beyond those of [`AiToolAdapter`](../README.md):

| Method | What it does |
| --- | --- |
| `templates()` | One `Template` per file of `conf/templates/adapter/ai/claude/`: 13 agents, 4 skills, the instructions, the settings, the CI settings, the MCP file and the rule index, with the id `claude-code/<name>` (for example `claude-code/agents/planner`, `claude-code/ci-settings`), the version `1` and the path, sorted by id |
| `rule_layout()` | A new `ClaudeCodeRuleLayout` |
| `settings_problems(settings)` | Checks a settings object already read, opening no file, and returns the problems sorted: an allow entry equal to, or starting with, a wide pattern of `WIDE_ALLOW_PATTERNS` (`Bash` is refused only when it is the whole entry), and a `hscaffold hook <name>` command whose name is neither in `HOOK_EVENTS` nor `guard-role` |
| `scope_folder(scope, project_root, home_root)` | The folder a scope is written in: the project root, or `<home>/.claude`. Refuses an undeclared scope |
| `file_in_force(kind, name, project_root, home_root)` | The project file when it exists, else the global file of the kinds the global scope holds, else `None` ([BR-F3-04](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)) |

The headless command is `claude -p --model <model> --output-format json`, then `--effort <value>` when the request sets
a reasoning level, `--max-turns <n>` when it sets a turn limit, `--settings <file>` when it names a settings file, and
`--allowedTools <names>` (comma separated) when it names tools. The prompt goes on the standard input, and the command
runs in the request's worktree.

The `--settings <file>` option is added when the request names a settings file (`settings_file`), and the adapter passes
that file as it is given. The CI settings file is `.claude/ci/settings.json` (`CI_SETTINGS_PATH`), which holds the
`guard-role` hook and the CI deny list. No code yet builds a request with it: the engine starts no agent in CI, and the
ticket that starts agents in CI will set `settings_file` to that path. A local session never loads that file, because
Claude Code reads only `.claude/settings.json` and the personal settings of the person
([REQ-T13-05](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)).

The actions an agent never takes, in `FORBIDDEN_ACTIONS`: `git-commit`, `git-merge`, `git-rebase`, `git-stash`,
`git-reset`, `git-push`, `write-plan-approval`, `write-push-approval`, `remove-approval-label`, `start-release` and
`set-bypass-variable`.

### Models and reasoning

The models of the tiers come from the `anthropic` entry of `model-catalog`, in [`app.yaml`](../../../../conf/app.yaml),
and not from a constant of the adapter ([REQ-T05-10](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)). The adapter reads it once, through
`catalog()`, and `_tier_models()` returns its tiers: the strong tier runs on `opus`, the mid tier on `sonnet` and the
light tier on `haiku`. The catalogue also gives each reasoning level its effort value: `low`, `medium` and `high`.

- **The reasoning level** of a request is passed as `--effort <value>`, the value of the catalogue for that level, such
  as `--effort high`. It is added only when the request sets a level.
- **The turn limit** of a request is passed as `--max-turns <n>`. It is added only when the request sets one.
- **The lacks.** Claude Code has every capability of the interface ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) but the rate-limit
  answer. It records no rate-limit answer, so a rate-limited run ends as a failed run, and no hold is reported from the
  tool. `lacks()` reports that lack with that replacement.

The effort values are the catalogue's, as the owner confirms them.

### Hook mapping

The guards of the settings template carry `"onFailure": "block"`, the `FAIL_CLOSED` form of the mapping: when a guard
hook fails or times out, Claude Code refuses the action rather than carrying it out. The guard of the CI settings,
`guard-role`, carries it too. Because Claude Code has this form, `fail_closed_lack()` reports no lack for it.

[`ClaudeCodeHookMapping`](hook/mapping.py) gives the Claude Code event and matcher of each hook of the contract
([I-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md),
[REQ-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).
It sets its `WIRINGS` only. The shared base class [`HookMapping`](../hook.py) reads each event and writes each answer.

| Hook | Event | Matcher | Time limit written | File that wires it |
| --- | --- | --- | --- | --- |
| `guard-git` | `PreToolUse` | `Bash` | 10 s | [`settings.json`](../../../../conf/templates/adapter/ai/claude/settings.json) |
| `guard-confirm` | `PreToolUse` | `Bash` | 10 s | `settings.json`, beside `guard-git`, not in CI |
| `guard-ownership` | `PreToolUse` | `Edit\|Write\|MultiEdit\|NotebookEdit` | 10 s | `settings.json` |
| `format-edited` | `PostToolUse` | `Write\|Edit` | none, so the default of Claude Code applies | `settings.json` |
| `check-touched` | `SubagentStop` | none | 300 s | `settings.json` |
| `sync-branches` | `SessionStart` | none | 10 s | `settings.json` |
| `guard-role` | `PreToolUse` | `*`, every tool | 10 s | [`ci/settings.json`](../../../../conf/templates/adapter/ai/claude/ci/settings.json), CI only |

- **Lacks.** Claude Code has every hook of the contract, so no hook has a replacement. It has a status line too, so
  `STATUS_LINE_LACK` is empty ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- **Refusal.** The base class answers a refusal with exit code `2` (`REFUSAL_CODE`), and the messages of the decision
  go to the standard error, one per line. An allowed call exits with `0` and writes nothing. The engine's answer is
  written in this way for every tool ([REQ-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).
- **Time limits.** The `timeout` of each hook is in seconds, as the table shows. The shell limits of `env` are
  `BASH_DEFAULT_TIMEOUT_MS` and `BASH_MAX_TIMEOUT_MS`, both 7200000 ms (two hours).
- **CI.** The agents of CI read `.claude/ci/settings.json`, which holds only `guard-role` and the CI deny list. It has
  no `env` block and no `statusLine`, so an agent in CI gets no status line
  ([REQ-T13-05](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)).
- **Status line.** Claude Code shows a status line: the `statusLine` of `.claude/settings.json` runs
  `hscaffold status-line`, which the engine does not have yet (see the note above).

### The Bash sandbox of writing runs

A headless run that may edit, write or run a shell command is started in Claude Code's Bash sandbox, and a run that
only reads is not (REQ-T13-15, [the requirement](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md)).
[`ClaudeCodeSandbox`](sandbox/sandbox.py) holds the whole rule, and `ClaudeCodeAdapter` asks it in `headless_command`:

- **Which runs.** `writes` is true when the request's tools hold `edit`, `write` or `shell`. The planner and the
  reviewer are read-only, so their command is unchanged: no `--settings` for the sandbox, and their tool list alone
  limits them.
- **The settings.** A writing run gets `--settings` with one JSON object, built by `settings`:
  `{"sandbox":{"allowUnsandboxedCommands":false,"enabled":true,"network":{"allowedDomains":[...]}}}`. Commands can never
  leave the sandbox, and the domains are the `request.sandbox.hosts` that `SandboxPolicyReader` puts there: the Git
  host, `git.site` and the packs' package indexes, or none when the request names no sandbox policy.
- **The writes.** No filesystem setting is written. The sandbox's default write access is the worktree of the run and
  the tool's temporary folder, so those are the only places a writing run can change.
- **The machine.** `available` looks up the programs the sandbox needs: `bwrap` and `socat` on Linux and WSL2,
  `sandbox-exec` on macOS. Any other platform, or a missing program, means no sandbox.
- **Where it cannot run.** `lacks_for` reports one `tool-limits` lack (REQ-T05-07, see
  [the lacks](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
  at the start of the run, and the run goes on with its tool list and hooks only. The lack names that replacement.
- **The refusal.** When the request's `orchestrator.sandbox` is `required`, `check` refuses a writing run that cannot
  be sandboxed, with `SEAdapterHeadlessUnavailable` and the advice to install the programs or stop requiring the
  sandbox. A read-only run is never refused by it.
- **Denials.** The output reader turns each shell command that Claude Code lists in `permission_denials` into a
  refusal of the `sandbox` hook, so the run records what the sandbox stopped ([`output.py`](output/output.py)).
- **The person's own sessions.** `interactive_on` reads `sandbox.enabled` in `~/.claude/settings.json`, then in
  `.claude/settings.local.json` of the project; the last file that sets it decides, and it is on only when that value
  is `true`. Its docstring says it answers for the person's own sessions. `hscaffold doctor` calls it through
  `SandboxCheck`, which reports whether the person's own sessions are sandboxed.

The scope of the decision is the one of [D61](../../../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md):
the team's settings stay in `.claude/settings.json`, and the personal level is the one the sandbox reads through
`interactive_on`, never written by the engine.

### Settings, permissions and hooks

The file `.claude/settings.json` is the one the engine manages key by key (REQ-T13-03): the team's own keys stay, and
only the harness part is merged in. Its template, [`settings.json`](../../../../conf/templates/adapter/ai/claude/settings.json), holds four
parts:

- **`permissions.allow`**, only the read-only entry `Bash(hscaffold doctor)`, listed in `READ_ONLY_ALLOW`. An allow
  entry wider than that list is refused, as `settings_problems` reports.
- **`permissions.deny`**, the git commands an agent never runs: `git commit`, `git merge`, `git rebase`, `git stash`,
  `git reset` and `git push`.
- **`hooks`**, the six hooks of `HOOK_EVENTS`, each on the Claude Code event shown in the table above, with its
  matcher: `guard-git` and `guard-confirm` before a shell command runs (`guard-confirm` refuses an agent's `--yes` on a
  command of `hscaffold`, [REQ-T08-07](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), as [D49](../../../../../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) requires),
  `guard-ownership` before a tool runs, `format-edited` after an edit, `check-touched` when a
  subagent stops, and `sync-branches` at the start of a session.
- **`env`**, the shell time limits, `BASH_DEFAULT_TIMEOUT_MS` and `BASH_MAX_TIMEOUT_MS`, both set to two hours
  (7200000 ms), and `HSCAFFOLD_WORKTREE_BASE`, set to `.claude/worktrees`, where the worktrees of the harness are made.
- **`statusLine`**, a command of type `command` that runs `hscaffold status-line`.

The file `.claude/ci/settings.json`, from [`ci/settings.json`](../../../../conf/templates/adapter/ai/claude/ci/settings.json), is the one the
agents of CI read (REQ-T13-05). It holds a single hook, `guard-role` (`GUARD_ROLE_HOOK`), on every tool, and the CI
deny list `CI_DENY`. An agent in CI may not merge a pull request, mark one ready, edit a project item, delete a label,
run a workflow, create a release, apply or delete a Kubernetes object, upgrade or uninstall a Helm release, or apply or
destroy a Terraform plan.

The file `.mcp.json`, from [`mcp.json`](../../../../conf/templates/adapter/ai/claude/mcp.json), declares the MCP servers of the project, and is
empty (`mcpServers: {}`) in the template. It is key-managed as well.

`settings_problems(settings)` checks a settings object that has already been read, without opening any file
(REQ-T13-07). It reports two kinds of problem, sorted:

- an allow entry wider than the read-only list, such as `Bash`, `Bash(*)`, `Bash(git push` or `Bash(gh:`;
- a hook command with the `hscaffold hook ` prefix whose name is not in the catalogue of `HOOK_EVENTS` and `guard-role`.

### Folders, exceptions and key-managed files

The adapter names the folders the tool owns and the files the engine does not write (REQ-T13-08):

- **`tool_folders`**, at project scope, is `.claude`, which the engine sets up as a whole: every file of it is managed or
  is an exception. At global scope, nothing.
- **`folder_exceptions`**, at project scope, is `.claude/settings.local.json` and `.claude/worktrees/`. The personal
  settings of a person are never written into the project (REQ-T13-04), and the worktrees are made by the harness
  itself, so the engine leaves both alone. They are the paths that `.gitignore` lists.
- **`key_managed_paths`**, at project scope, is `.claude/settings.json` and `.mcp.json`. The engine merges their harness
  keys with the team's keys. The CI settings file is not in the list: `key_managed_paths` names only the two files above.

At global scope the adapter names no folder, no exception and no key-managed file: it writes agents and skills only.

The agents and the skills come from the neutral agent and skill packs, rendered into this tool's files by the base class: `agent_files()` and `skill_files()` list them, and `render_agent()` writes each agent with its model from the tier (`model_for_tier()`) and its tools from the generic tools (`agent_tools()`). The neutral overrides apply first and this tool's overrides after ([REQ-T05-15](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [REQ-T13-13](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)). `finish_file()` removes the neutral `side-effects` line of each skill's front matter and, for a command with side effects, adds `disable-model-invocation: true`, so only the person can start it ([REQ-T13-10](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).

### The desktop capabilities

Claude Code's desktop profile, returned by `desktop_profile()` of `claude.py`, says what the Claude desktop app has.
It gives the plugin manifest at `.claude-plugin/plugin.json` and its marketplace file, the MCP file `.mcp.json` with the
`mcpServers` key, and the pull request hint `claude --from-pr {number}`. It also names the `Notification` event as the
notify event, which the hook mapping wires to `hscaffold hook notify`, so the notify capability is present.

The two capabilities it lacks come from its `DESKTOP_LACKS`: the scheduled run and the conversation. Each lack has its
replacement, the command skills and the terminal run, and a message that names Claude Code. Because the plugin bundle
and the MCP client are declared and present, `lacks()` lists only the two desktop lacks, and `desktop_gaps()` returns
nothing when the declared capabilities match the profile
([REQ-T05-13](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md),
[REQ-T05-14](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-14-a-conversation-per-ticket-in-the-desktop-apps.md)).

```mermaid
flowchart LR
    profile[desktop_profile of Claude Code] --> plugin[plugin bundle: present]
    profile --> mcp[MCP client: present]
    profile --> notify[notify: Notification event, present]
    profile --> scheduled[scheduled run: lack]
    profile --> conversation[conversation: lack]
```

### The scheduler and its steps

Claude Code's profile names the scheduler `Claude desktop app scheduled tasks`, so `rendered_commands()` keeps
`board-schedule` for this tool. Its steps, from `SCHEDULER_STEPS` of `claude.py`, are the ones the skill shows the
person: make the task in the form of the Scheduled page or describe it in a local Desktop session, schedule it at most
once an hour, keep the app open and the computer awake, and change it through the Edit form or by asking Claude.
The scheduled run stays a lack: no run is created by file or API, and the replacement is `board-schedule`, which asks
the app's chat only after the person's yes.

```mermaid
flowchart LR
    claude[Claude Code] --> scheduler[Claude desktop app scheduled tasks]
    scheduler --> steps[four steps of the form]
    claude --> lack[scheduled run: lack]
    lack --> replace[board-schedule replaces it]
```

## 🕸️ Code graph

![graphify graph of the Claude Code adapter](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/ai/claude
```

## 📁 Structure

```text
src/hscaffold/extension/adapter/ai/claude/
├── .graphify/                  # The code graph of this folder, drawn by readmes.py
├── README.md                   # This page
├── __init__.py                 # Makes the package importable
├── claude.py                   # ClaudeCodeAdapter: the paths, templates, settings check and headless command of Claude Code
├── instruction/                # The reader of the instruction files of Claude Code: CLAUDE.md and .claude/, with @path includes
│   ├── __init__.py             # Makes the package importable
│   ├── reader.py               # ClaudeCodeInstructionReader: follows the @path includes of CLAUDE.md
│   └── setting.py              # ClaudeCodeSettingReader: the denied actions and the hook commands of settings.json
├── sandbox/                    # The Bash sandbox of the writing headless runs of Claude Code
│   ├── __init__.py             # Makes the package importable
│   └── sandbox.py              # ClaudeCodeSandbox: the settings, the programs, the lack and the refusal of the sandbox
├── output/                     # The reader of the JSON output of claude -p
│   ├── __init__.py             # Makes the package importable
│   └── output.py               # ClaudeCodeOutputReader: the JSON object into an AgentOutput
└── rule/                       # The layout of the rules, where Claude Code reads them
    ├── __init__.py             # Makes the package importable
    └── layout.py               # ClaudeCodeRuleLayout: the rule index, which Claude Code loads with CLAUDE.md, with no size limit
```

## ✅ Testing

```bash
uv run pytest tests/extension/adapter/ai -n 2
uv run pytest tests/contract -n 2
```

The first command runs the tests of the adapter interface and of its Claude Code adapter. The second runs the contract
suite that every adapter must pass. Run them one folder at a time.

## 📖 Related documentation

- [REQ-T13-15, writing Claude Code runs go through the tool's sandbox](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md), the sandbox of the writing runs.
- [REQ-T05-10, one model catalogue per provider](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), the models of the tiers and their reasoning levels.
- [REQ-T05-07, what a tool lacks](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), the capabilities this adapter reports as lacks.
- [I-T05-01, the adapter interface](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), which every adapter implements.
- [D61, extensible at every level](../../../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md), the team's files and the personal level the sandbox reads.
- [BR-F5-10, each agent kind runs on its tier](../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), the tier of each agent.
- [D43, workflows as provider-neutral data](../../../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), why the tiers are not names of models.

- [`../README.md`](../README.md): the AI coding tool adapters, one folder per tool.
- [`../tool.py`](../tool.py): the abstract base class the adapter extends.
- [`../../../managed/README.md`](../../../../engine/managed/README.md): the templates, the generation and the manifest that write
  the files.
- [T5 capability, AI coding tool adapters](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md),
  the specification this adapter delivers.
- [Q10, hooks on Windows](../../../../../../docs/specs/07-questions/q10-hooks-on-windows.md), which decides the hook command.
