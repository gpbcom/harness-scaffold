<p align="center">
  <h1 align="center">🤖 <code>ai/claude/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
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
> T1.10 adds the upgrade, the uninstall and the `doctor` command, and T1.11 the settings key by key, the permissions,
> the CI settings, the MCP file and the folder rules of the adapter.
> The rules and the hook content come with P3, and the runs of the harness with P5, of the
> [roadmap](../../../../../../docs/specs/00-vision/roadmap/README.md). The hooks call `hscaffold hook <name>`, a command
> whose name is **Proposed**: it waits for the answer to [Q10](../../../../../../docs/specs/07-questions/q10-hooks-on-windows.md).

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
  adapter only declares them: nothing enforces the list yet, and enforcing it comes with T1.11, REQ-T08-04 or P5.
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
    class EntryPointScanner
    class ClaudeCodeRuleLayout {
        +TOOL_ID = "claude-code"
        +PATH = ".claude/rules/index.md"
        +BYTES_MAX = None
    }
    AiToolAdapter <|-- ClaudeCodeAdapter
    AiToolAdapter ..> ProviderCatalogFile : catalog() of CATALOG_PROVIDER
    ProviderCatalogFile ..> ProviderCatalog : reads extension/catalog/data/anthropic.yaml
    ProviderCatalog ..> ReasoningSetting : the effort value of each level
    ClaudeCodeAdapter ..> ReasoningSetting : --effort and --max-turns in the command
    ClaudeCodeAdapter --> ClaudeCodeOutputReader : output_reader
    ClaudeCodeRuleLayout ..> ClaudeCodeAdapter : TOOL_ID
    ClaudeCodeAdapter ..> Template : lists the templates/ files
    TemplateRenderer ..> Template : renders each one
    Generation ..> TemplateRenderer : writes the batch
    Generation ..> ManifestFile : records what was written
    EntryPointScanner ..> ClaudeCodeAdapter : finds it by hscaffold.ai_tools
```

The rules go into `.claude/rules/index.md`. [`rule/layout.py`](rule/layout.py) names that path and the size limit of `ClaudeCodeRuleLayout`, and the base class [`RuleLayout`](../layout.py) writes the block between the rules markers.

The adapter works in four steps, in [`claude_code.py`](claude.py) and the base class
[`AiToolAdapter`](../tool.py):

1. **Declare the scopes.** The base class's `scopes` returns, from `GLOBAL_ROOT` and the kinds, the project scope, rooted at `.`, with every project kind, and the global
   scope, rooted at `~/.claude`, with the instructions, agents, skills and commands kinds. The global kinds are
   declared, but only agents and skills have files there today.
2. **List the files of a scope.** `_templates` gives one row per file, with its template id `claude-code/<name>`:
   the instructions, one agent file per name of `AGENT_NAMES`, one skill file per name of `SKILL_NAMES`, then the
   settings, the rule index, the CI settings and the MCP servers. The base class's `_files` turns each row into a
   `FileSpec`, leaves out the repository-only ones at global scope, and asks `_target_path` for each path (see the
   table below).
3. **Declare the templates.** `templates` maps each template id to its file in [`templates/`](templates/), and sorts
   them by id. The engine renders them through [`TemplateRenderer`](../../../../engine/managed/file/template/template.py),
   with the values of `harness.yaml`, and writes them through [`Generation`](../../../../engine/managed/generation/generation.py),
   which creates a missing scope folder and its parents, so that a first global install writes `~/.claude`.
4. **Run and read a headless command.** `_headless_command` builds `claude -p --model <model> --output-format json`,
   adds `--allowedTools` with the tool names of the request, and sends the prompt on the standard input, in the
   worktree of the request. `read_output` hands the output to
   [`ClaudeCodeOutputReader`](output/output.py), an `AgentOutputReader` that reads the JSON object: the `result` text, the `structured_output` when it is
   there, and the tokens of each model from `modelUsage`. An error reported by the tool, or an output that is not JSON,
   raises `SEAdapterOutputUnreadable` with the advice to run the agent again. A failed exit code with a readable result
   is only a warning. The standard error is never logged.

`file_in_force` answers which file counts for a kind and a name: the project file when it exists, otherwise the global
one, and only for the kinds the global scope holds ([BR-F3-04](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)).

The hooks of [`templates/settings.json`](templates/settings.json) call the engine's `hscaffold hook <name>` command. The
adapter maps each hook name to the Claude Code event it fires on, in `HOOK_EVENTS`.

### 🗂️ Paths, models and tools

Paths of the files, relative to the root of each scope:

| Kind | Project scope (`.`) | Global scope (`~/.claude`) |
| --- | --- | --- |
| Instructions | `CLAUDE.md` | not written |
| Agent | `.claude/agents/<name>.md` | `~/.claude/agents/<name>.md` |
| Skill | `.claude/skills/<name>/SKILL.md` | `~/.claude/skills/<name>/SKILL.md` |
| Command | `.claude/commands/<name>.md` | `~/.claude/commands/<name>.md` (declared, none written) |
| Hooks and permissions | `.claude/settings.json` | not written |
| Hooks and permissions of the agents in CI | `.claude/ci/settings.json` | not written |
| MCP servers | `.mcp.json` | not written |
| Rule | `.claude/rules/index.md` | not written |

The templates of [`templates/`](templates/) are `instructions.md`, `settings.json`, `rule/index.md`, the thirteen agents
of `AGENT_NAMES` in `agents/`, and the three skills of `SKILL_NAMES`, `board`, `interview` and `release`, in `skills/`.

Hooks, and the Claude Code event each one fires on:

| Hook | Event | Command |
| --- | --- | --- |
| `guard-git` | `PreToolUse` | `hscaffold hook guard-git` |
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

### Models and reasoning

The models of the tiers come from the `anthropic` catalogue, [`anthropic.yaml`](../../../catalog/data/anthropic.yaml),
and not from a constant of the adapter ([REQ-T05-10](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)). The adapter reads it once, through
`catalog()`, and `_tier_models()` returns its tiers: the strong tier runs on `opus`, the mid tier on `sonnet` and the
light tier on `haiku`. The catalogue also gives each reasoning level its effort value: `low`, `medium` and `high`.

- **The reasoning level** of a request is passed as `--effort <value>`, the value of the catalogue for that level, such
  as `--effort high`. It is added only when the request sets a level.
- **The turn limit** of a request is passed as `--max-turns <n>`. It is added only when the request sets one.
- **The lacks.** Claude Code has every capability of the interface ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)), so the adapter
  reports no lack.

The effort values are the catalogue's, as the owner confirms them.

### Settings, permissions and hooks

The file `.claude/settings.json` is the one the engine manages key by key (REQ-T13-03): the team's own keys stay, and
only the harness part is merged in. Its template, [`templates/settings.json`](templates/settings.json), holds four
parts:

- **`permissions.allow`**, only the read-only entry `Bash(hscaffold doctor)`, listed in `READ_ONLY_ALLOW`. An allow
  entry wider than that list is refused, as `settings_problems` reports.
- **`permissions.deny`**, the git commands an agent never runs: `git commit`, `git merge`, `git rebase`, `git stash`,
  `git reset` and `git push`.
- **`hooks`**, the five hooks of `HOOK_EVENTS`, each on the Claude Code event shown in the table above, with its
  matcher: `guard-git` and `guard-ownership` before a tool runs, `format-edited` after an edit, `check-touched` when a
  subagent stops, and `sync-branches` at the start of a session.
- **`env`**, the shell time limits, `BASH_DEFAULT_TIMEOUT_MS` and `BASH_MAX_TIMEOUT_MS`, both set to two hours
  (7200000 ms), and `HSCAFFOLD_WORKTREE_BASE`, set to `.claude/worktrees`, where the worktrees of the harness are made.
- **`statusLine`**, a command of type `command` that runs `hscaffold status-line`.

The file `.claude/ci/settings.json`, from [`templates/ci/settings.json`](templates/ci/settings.json), is the one the
agents of CI read (REQ-T13-05). It holds a single hook, `guard-role` (`GUARD_ROLE_HOOK`), on every tool, and the CI
deny list `CI_DENY`. An agent in CI may not merge a pull request, mark one ready, edit a project item, delete a label,
run a workflow, create a release, apply or delete a Kubernetes object, upgrade or uninstall a Helm release, or apply or
destroy a Terraform plan.

The file `.mcp.json`, from [`templates/mcp.json`](templates/mcp.json), declares the MCP servers of the project, and is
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

## 🕸️ Code graph

![graphify graph of claude_code](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.
The largest hub is `ClaudeCodeAdapter`, which holds the constants and most methods of the adapter. Its neighbours are the
`AiToolAdapter` it extends, and the models of the file specs, the scopes and the headless command it builds. The
[graph report](.graphify/GRAPH_REPORT.md) lists the communities and the most connected functions.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/ai/claude
```

## 📁 Structure

```text
src/hscaffold/extension/adapter/ai/claude/
├── .graphify/             # The code graph of this folder, drawn by readmes.py
├── README.md              # This page
├── __init__.py            # Makes the package importable
├── claude.py              # ClaudeCodeAdapter: the paths, templates and headless command of Claude Code
├── output/                # The reader of the JSON output of claude -p
│   ├── __init__.py        # Makes the package importable
│   └── output.py          # ClaudeCodeOutputReader: the JSON object into an AgentOutput
├── rule/                  # The layout of the rules, where Claude Code reads them
│   ├── __init__.py        # Makes the package importable
│   └── layout.py          # ClaudeCodeRuleLayout: the rule index, which Claude Code loads with CLAUDE.md, with no size limit
└── templates/             # The files written into a project or a global scope
    ├── instructions.md    # The CLAUDE.md of the project scope
    ├── mcp.json           # The MCP servers of the project, empty in the template
    ├── settings.json      # The hooks, permissions and environment of the project scope
    ├── agents/            # One template per agent, thirteen in all
    ├── ci/
    │   └── settings.json  # The hook and the deny list of the agents in CI
    ├── rules/
    │   └── index.md       # The index of the rules, filled in by P3
    └── skills/            # One template per skill: board, interview and release
```

## ✅ Testing

```bash
uv run pytest tests/extension/adapter/ai -n 2
uv run pytest tests/contract -n 2
```

The first command runs the tests of the adapter interface and of its Claude Code adapter. The second runs the contract
suite that every adapter must pass. Run them one folder at a time.

## 📖 Related documentation

- [REQ-T05-10, one model catalogue per provider](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), the models of the tiers and their reasoning levels.
- [REQ-T05-07, what a tool lacks](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), the capabilities this adapter reports as lacks.
- [I-T05-01, the adapter interface](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), which every adapter implements.
- [BR-F5-10, each agent kind runs on its tier](../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), the tier of each agent.
- [D43, workflows as provider-neutral data](../../../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), why the tiers are not names of models.

- [`../README.md`](../README.md): the AI coding tool adapters, one folder per tool.
- [`../tool.py`](../tool.py): the abstract base class the adapter extends.
- [`../../../managed/README.md`](../../../../engine/managed/README.md): the templates, the generation and the manifest that write
  the files.
- [T5 capability, AI coding tool adapters](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md),
  the specification this adapter delivers.
- [Q10, hooks on Windows](../../../../../../docs/specs/07-questions/q10-hooks-on-windows.md), which decides the hook command.
