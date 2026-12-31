<p align="center">
  <h1 align="center">🤖 <code>ai/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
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
> **Status:** `AiToolAdapter` and the two adapters of the first release, [`claude/`](claude/README.md) and
> [`codex/`](codex/README.md), are delivered by T1.06 and T1.07. The [`gemini/`](gemini/README.md) adapter, Gemini CLI,
> is delivered by T1.08, and the [`cursor/`](cursor/README.md) adapter, Cursor, by T1.09. The
> [`antigravity/`](antigravity/README.md) adapter, Antigravity CLI, is written by T1.12 and is Proposed until
> [Q14](../../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md) is answered.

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
[`tool.py`](tool.py), and one sub-folder per tool. The engine never knows a tool's paths: it asks
the adapter.

The agents and the skills are not written per tool. The neutral agent pack and the neutral skill pack are rendered
into each tool's files: `agent_files()` and `skill_files()` list them, `render_agent()` writes an agent's front matter
from its tier (`model_for_tier()`) and its generic tools (`agent_tools()`), and `finish_file()` shapes each skill or
command file, adding the tool's invocation setting to a skill with side effects. The neutral overrides apply first and
the per-tool overrides after ([REQ-T05-15](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md)).

```mermaid
flowchart LR
    pack[Neutral agent and skill packs] --> list[agent_files and skill_files]
    list --> render[render_agent and finish_file]
    render --> tool[Each tool's files, project or global]
    lacks[lacks: what a tool cannot do, reported] -.-> tool
```

Two generic bases hold everything the tools share, so that each sub-folder writes only what its tool does
differently:

- `AiToolAdapter[OutputReaderT]`, the interface, in [`tool.py`](tool.py). Each adapter subclasses it, names its
  reader type, and declares its tool in class variables, which the base class turns into the answers of the
  interface:
  - `ID`, `DISPLAY_NAME` and `EXECUTABLE`, the name the adapter is known by and the command it runs;
  - `PROJECT_ROOT`, `GLOBAL_ROOT`, `PROJECT_KINDS` and `GLOBAL_KINDS`, the scopes (`scopes()`), with no global scope
    when `GLOBAL_ROOT` is `None`;
  - `TEMPLATES`, the kind, name, template id and repository-only flag of each file (`files()`, which asks the
    adapter's own `_target_path` for each path);
  - `TOOL_FOLDERS`, `FOLDER_EXCEPTIONS` and `KEY_MANAGED_PATHS`, by scope: the folders the tool owns entirely, the
    paths of those folders the engine never writes, and the JSON settings files merged key by key
    (`tool_folders(scope)`, `folder_exceptions(scope)`, `key_managed_paths(scope)`);
  - `INSTRUCTION_PATHS` and `INSTRUCTION_GLOBS`, the instruction and agent files the tool already holds
    (`instruction_files(root)`);
  - `LACKS` and `CI_LACKS`, what the tool lacks and what replaces it (`lacks()` returns the rows of `LACKS`, then adds
    the reasoning-levels and turn-limit lacks by itself when the capability is not in `CAPABILITIES` and not already a
    row; `ci_lacks()` returns the rows of `CI_LACKS`);
  - `CATALOG_PROVIDER`, the provider whose catalogue gives the tier models and the reasoning settings (`anthropic`,
    `openai`, `google` or `cursor`, the entries of `model-catalog` in [`app.yaml`](../../../conf/app.yaml)), `REASONING_ARGUMENTS` and
    `TURN_ARGUMENTS`, the argument templates of a reasoning level and of a turn limit;
  - `TIER_MODELS`, only for an adapter with no catalogue (Antigravity CLI), `TOOL_NAMES` and `FORBIDDEN_ACTIONS`, the
    model of each tier, the tool's names of each generic tool, and the actions an agent never takes;
  - `VERSION_OPTION` and `VERSION_TIMEOUT_S`, the option that prints the version and the time allowed to read it (the
    defaults are `--version` and 30 seconds).
- `AgentOutputReader[PayloadT]`, the reader of a headless run, in [`output.py`](output.py). Each adapter's
  `output/` folder holds one subclass, which parses the tool's output into its payload (a JSON object, JSON Lines or
  plain text) and takes the text and the tokens from it. [`envelope.py`](envelope.py) holds
  `JsonEnvelopeReader`, the reader of the envelope that Gemini CLI and Antigravity CLI both print.
- `RuleLayout`, in [`layout.py`](layout.py), says where the rules of the harness go in a tool's own file and how a
  block of rules is placed in it. Each adapter that has such a file returns its own subclass from `rule_layout()`.

The shared bases sit in this folder, beside the sub-folders and never inside one, because an adapter never imports
another adapter.

The adapters are found through the `hscaffold.ai_tools` entry point of [`pyproject.toml`](../../../../../pyproject.toml),
under the names `claude-code`, `codex`, `gemini`, `cursor`, `antigravity` and `opencode`. They deliver the
interface of the [T5 capability, AI coding tool adapters](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md),
[I-T05-01](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md),
which every adapter implements. The registry of packs and adapters,
[I-T01-03](../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md),
finds each of them by its entry point name.

## 💼 Business logic

The adapters keep the harness the same whichever tool a team chooses, and keep each tool's limits visible.

- **Every tool gets the same harness** ([REQ-T13-09](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).
  Each adapter declares the files of every surface the tool has, so no chosen tool is left half configured.
- **The model follows the tier.** Each adapter maps the strong, mid and light tiers to its own models: the models come
  from its provider's catalogue ([REQ-T05-10](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)),
  or from `TIER_MODELS` for an adapter with no catalogue. The cost of a run follows the work it does
  ([TKT-7](../../../../../docs/harness/rules/tkt-7.md)).
- **An agent never takes a forbidden action.** Each adapter lists the actions an agent never takes, such as a commit, a
  merge, a push or a release, and the base class returns that list. Nothing enforces it yet.
- **Every harness command is a skill** ([REQ-T13-10](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
  Each person command of the catalogue (`harness-commands` of [`app.yaml`](../../../conf/app.yaml), fourteen today) is
  written in the form the tool offers: a skill, or else a custom command. A tool with neither has the command
  listed as a lack of the `skills` capability, with the replacement and message of `COMMAND_LACK` ([REQ-T05-07](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- **What belongs to one repository stays there** ([BR-F3-05](../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)),
  and the adapter says which scopes a tool supports.

## ⚙️ How it works

```mermaid
classDiagram
    class AiToolAdapter~OutputReaderT~ {
        <<abstract>>
        +ID, DISPLAY_NAME, EXECUTABLE
        +TEMPLATES, TOOL_FOLDERS, LACKS, CATALOG_PROVIDER
        +output_reader OutputReaderT
        +scopes() List~ScopeSpec~
        +files(config, scope) List~FileSpec~
        +instruction_files(root) List~Path~
        +catalog() ProviderCatalog
        +model_for_tier(tier) str
        +setting_for_reasoning(level) ReasoningSetting
        +lacks() List~Lack~
        +lacks_for(request) List~Lack~
        +headless_command(request) HeadlessCommand
        +read_output(stdout, stderr, exit_code) AgentOutput
        #_target_path(kind, name, scope)*
        #_headless_command(executable, request, model)*
    }
    class ProviderCatalogFile {
        +read(provider) ProviderCatalog
    }
    class ProviderCatalog {
        +tiers, reasoning, models
    }
    class ReasoningSetting
    AiToolAdapter --> ProviderCatalogFile : catalog()
    ProviderCatalogFile --> ProviderCatalog : reads model-catalog.<provider> of app.yaml
    AiToolAdapter ..> ReasoningSetting : setting_for_reasoning() builds it from catalog.reasoning
    class AgentOutputReader~PayloadT~ {
        <<abstract>>
        +read(stdout, stderr, exit_code) AgentOutput
        #_parse(stdout)* PayloadT
        #_text(payload)* str
        #_result(payload, text)
        #_tokens(payload)
    }
    class JsonEnvelopeReader
    AgentOutputReader <|-- JsonEnvelopeReader
    AgentOutputReader <|-- ClaudeCodeOutputReader
    AgentOutputReader <|-- CodexOutputReader
    AgentOutputReader <|-- CursorOutputReader
    JsonEnvelopeReader <|-- GeminiOutputReader
    JsonEnvelopeReader <|-- AntigravityOutputReader
    AgentOutputReader <|-- OpenCodeOutputReader
    AiToolAdapter <|-- ClaudeCodeAdapter
    AiToolAdapter <|-- CodexAdapter
    AiToolAdapter <|-- CursorAdapter
    AiToolAdapter <|-- GeminiAdapter
    AiToolAdapter <|-- AntigravityAdapter
    AiToolAdapter <|-- OpenCodeAdapter
    AiToolAdapter --> AgentOutputReader : output_reader
```

The base classes work in four steps:

1. **Declare.** An adapter sets its class variables and writes two methods: `_target_path`, the path of one file at
   one scope, and `_headless_command`, the command of one run, built with `_tool_names()` and `_headless()`. A kind
   it has no file for raises through `_unsupported()`, which logs the error.
2. **Answer the engine.** `scopes()`, `files()`, `tool_folders()`, `folder_exceptions()`, `key_managed_paths()`,
   `instruction_files()` and `lacks()` read those class variables, check the scope where one is asked, and return new
   lists. An adapter whose file list is not a fixed table, such as Claude Code or Codex, overrides `_templates()`.
3. **Read the tool.** `check_available()` is a coroutine: it looks the executable up on the `PATH`, then awaits
   `_version()`, which builds one [`ToolVersionProbe`](version/probe.py) through its
   [`ToolVersionProbeFactory`](version/factory/factory.py) and executes it. The probe is an `AsyncRunnable`: it starts
   the executable with `VERSION_OPTION` through `asyncio.create_subprocess_exec`, never a shell, waits at most
   `VERSION_TIMEOUT_S` seconds, and keeps in `version` the first non-empty line of the output, then of the error
   output. A non-zero exit code, a timeout (the process is killed) or a tool that cannot start leaves `version` at
   `None`, with a warning, so a broken tool is reported and never raised. `catalog()` reads the provider's catalogue
   once per adapter, and `model_for_tier()` takes the model of the tier from it, or from `TIER_MODELS` for an adapter
   with no catalogue. `setting_for_reasoning(level)` gives the provider's setting for the level, or `None`.
   `lacks_for(request)` lists the lacks of what one request asks for and the tool cannot take.
   `forbidden_actions()` reads `FORBIDDEN_ACTIONS`. `rule_layout()` gives the tool's `RuleLayout`, or `None`.
4. **Read the run.** `read_output()` first marks a rate-limit answer: when the output matches one of the adapter's
   `RATE_LIMIT_PATTERNS`, the `rate_limited` field of the agent output is set, before the exit code is read. An adapter
   that cannot tell a rate-limit answer (`tells_rate_limit()` is false) lists the `RATE_LIMIT_ANSWER` lack in `LACKS`,
   and its run then ends as a failed run, with no hold reported from the tool. The back-off of `CreditPolicy` applies
   only to a marked answer that gives no delay. `AgentOutputReader.read` does both steps: on a match it returns an
   `AgentOutput` that holds only the rate-limit mark, with no exit-code check and no parse. Otherwise it checks the exit
   code (Claude Code only warns, as its object says whether the run failed), parses the payload, takes the text, the
   structured result and the tokens, and refuses an output that is no valid agent output. No content of the output is
   logged.

```mermaid
flowchart TD
    run[Headless run ends] --> match{Output matches RATE_LIMIT_PATTERNS?}
    match -- yes --> marked[AgentOutput with rate_limited set to true]
    match -- no --> code{Exit code zero?}
    code -- no --> reader[Reader warns or refuses the output]
    code -- yes --> parse[Reader parses the payload, text and tokens]
    parse --> output[AgentOutput returned]
    reader --> output
    marked --> output
    lack[RATE_LIMIT_ANSWER lack when tells_rate_limit is false] -.-> match
```

### What each adapter gives its tool

| Adapter | Name | Executable | Scopes | Instructions | Rule layout (the rules go in) | Output read as |
| --- | --- | --- | --- | --- | --- | --- |
| [`claude/`](claude/README.md) | `claude-code` | `claude` | project, global `~/.claude` | `CLAUDE.md`, project only | `.claude/rules/index.md` | One JSON object |
| [`codex/`](codex/README.md) | `codex` | `codex` | project | `AGENTS.md` | `AGENTS.md` | JSON Lines |
| [`gemini/`](gemini/README.md) | `gemini` | `gemini` | project, global `~/.gemini` | `GEMINI.md`, both scopes | `GEMINI.md` | The JSON envelope |
| [`cursor/`](cursor/README.md) | `cursor` | `grok` | project | `AGENTS.md` | `.cursor/rules/index.mdc` | Plain text |
| [`antigravity/`](antigravity/README.md) | `antigravity` | `agy` | project, global `~/.gemini/config` | `AGENTS.md`, both scopes | None: `rule_layout()` returns `None` | The JSON envelope |
| [`opencode/`](opencode/README.md) | `opencode` | `opencode` | project, global `~/.config/opencode` | `AGENTS.md`, both scopes | `AGENTS.md` | JSON events of `opencode run --format json` |
| [`common/`](common/README.md) | `agents-md` | None: no headless run | project | `AGENTS.md`, with six skills in `.agents/skills/` | `AGENTS.md`, within 12,000 bytes | Refused: every output is unreadable |

Each adapter's README says, template by template, which file it writes, where, in which scope and what it holds. The
hooks that the templates call are `hscaffold hook <name>` commands. The hook catalogue of the engine
(`HookName` in [`model/module/rule/hook/enums.py`](../../../model/module/rule/hook/enums.py)) holds only
`check-touched` and `format-edited` today. The other names the templates call (`guard-git`, `guard-ownership`,
`sync-branches` and the CI hook `guard-role` for Claude Code, `guard-git` for Cursor, and `guard` for Codex, Gemini CLI and
Antigravity CLI, a name the catalogue of REQ-T13-01 does not list at all) do not exist: on a generated project `hscaffold hook guard-git`
exits with code `2`. Claude Code's `statusLine` runs `hscaffold status-line`, which does not exist either. T3.13 builds the hooks
and the status line.

### The interface, method by method

The public methods of `AiToolAdapter`, all in [`tool.py`](tool.py). An adapter writes the two abstract helpers and, when its tool
has a rule file, `rule_layout`; Claude Code and Codex also override `_templates`, and Cursor `_version`. Every other
method is the base class's.

| Method | What it does | Raises |
| --- | --- | --- |
| `describe()` | An `AdapterDescription`: id, display name, scopes and capabilities sorted by value | Nothing |
| `scopes()` | The project scope, then the global one when `GLOBAL_ROOT` is set | Nothing |
| `scope(name)` | The spec of one declared scope | `SEAdapterScopeUnsupported`, naming the supported scopes |
| `target_path(kind, name, scope)` | The path of one file, relative to the scope root, with `/` separators | `SEAdapterKindUnsupported` when the scope does not hold the kind |
| `files(config, scope)` | The `FileSpec` of every file to generate at a scope, without writing any. A repository-only file never appears at the global scope | `SEAdapterKindUnsupported` for a kind the scope lacks or a repository-only file at the global scope |
| `tool_folders(scope)` | The folders the tool owns entirely, whose every file must be managed or an exception | `SEAdapterScopeUnsupported` |
| `folder_exceptions(scope)` | The paths the engine never writes, a trailing `/` marking a folder | `SEAdapterScopeUnsupported` |
| `key_managed_paths(scope)` | The JSON or TOML files merged key by key with the team's keys | `SEAdapterScopeUnsupported` |
| `instruction_files(root)` | The instruction and agent files the tool already holds in a folder, read-only: the existing `INSTRUCTION_PATHS`, then each `INSTRUCTION_GLOBS` folder sorted by name | Nothing |
| `rule_layout()` | The `RuleLayout` of the tool, `None` in the base class | Nothing |
| `catalog()` | The provider's `ProviderCatalog`, read once and cached, `None` without a `CATALOG_PROVIDER` | `SECatalogMissing`, `SECatalogUnreadable`, `SECatalogUnparsable` and `SECatalogInvalid` of [`catalog/`](../../catalog/README.md) |
| `setting_for_reasoning(level)` | The provider's `ReasoningSetting` for a level, `None` with a warning when the catalogue has none | The same four catalogue errors |
| `model_for_tier(tier)` | The model of a tier, from the catalogue or from `TIER_MODELS` | `SEAdapterTierUnknown` |
| `lacks()` | The rows of `LACKS`, plus the reasoning-levels and turn-limit lacks the adapter's `CAPABILITIES` leaves out | Nothing |
| `lacks_for(request)` | The lacks one request meets: a reasoning level it cannot set, a turn limit it cannot pass | Nothing |
| `ci_lacks()` | The rows of `CI_LACKS` | Nothing |
| `capability_gaps()` | The capabilities neither implemented nor replaced by a lack, sorted by value, each logged as a warning | Nothing |
| `headless_command(request)` | The `HeadlessCommand` of one request, built with the executable found on the `PATH` and the model of the request's tier | `SEAdapterHeadlessUnavailable` without the `HEADLESS` capability or without the executable |
| `read_output(stdout, stderr, exit_code)` | The `AgentOutput` read by the adapter's reader | `SEAdapterOutputUnreadable` |
| `forbidden_actions()` | A copy of `FORBIDDEN_ACTIONS` | Nothing |
| `commands()` | The catalogue of the harness commands, read once from `harness-commands` of `app.yaml` | `SESkillCatalogInvalid` |
| `command_form()` | `SKILL` when the tool has the skills capability and a project skill kind, else `COMMAND` under the same test, else `None` | Nothing |
| `command_files(scope)` | One `FileSpec` per copy of each person command, at the form's path, from the template `<tool>-command-<copy>`; empty when the tool has no form or the scope does not hold it | `SEAdapterScopeUnsupported`, `SESkillCatalogInvalid` |
| `command_paths(command, scope)` | The relative paths of the copies of one command's skill, listed in the catalogue or not | `SEAdapterScopeUnsupported` |
| `command_templates()` | One `Template` per copy of each person command, from the shared folder `conf/templates/adapter/ai/command/<name>.md` | `SESkillCatalogInvalid` |
| `check_available()` (async) | A `ToolAvailability`: installed or not, the version when readable, and whether the tool has a headless mode. A missing executable is a result, not an error | Nothing: an `OSError` while reading the version leaves the version empty |

The protected helpers an adapter relies on: `_target_path` and `_headless_command` (abstract, one per adapter),
`_templates` (the rows of `TEMPLATES`, overridden by Claude Code and Codex), `_files`, `_tier_models`,
`_tool_names(request)` (the tool's names of the request's generic tools, each once), `_reasoning_arguments(request)` and
`_turn_arguments(request)` (the argument templates filled in, empty when the request sets nothing or the capability is
missing), `_headless(arguments, request, stdin_text)` (the `HeadlessCommand` run in the request's worktree with an empty
environment), `_unsupported(kind, scope)`, `_templates_folder()` (the adapter's folder of `conf/templates/adapter/ai/<tool>/` for a shipped adapter, the `templates/` folder beside the module of a third-party one),
`_resolve_executable()` (a lookup on the `PATH`), `_command_names(command)` (the file names of the copies of one command's
skill, the command's name alone by default; Cursor writes two copies) and the async `_version(executable)`.

### The command skills

Every person command of the harness is a skill of each tool that has the form, so a person runs it from the tool's chat
(D40). The shared templates are in [`conf/templates/adapter/ai/command/`](../../../conf/templates/adapter/ai/command/),
one `<name>.md` per command (`tickets-approve.md`, `board-show.md`...). Each holds the front matter and the one command
line the skill runs, with the arguments passed through. The base class writes the copies, so no adapter repeats the list.

| Adapter | Form | Project scope | Global scope | Copies per command |
| --- | --- | --- | --- | --- |
| [`claude/`](claude/README.md) | Skill | `.claude/skills/<name>/SKILL.md` | `~/.claude/skills/<name>/SKILL.md` | 1 |
| [`codex/`](codex/README.md) | Skill | `.agents/skills/<name>/SKILL.md` | Not declared | 1 |
| [`cursor/`](cursor/README.md) | Skill | `.cursor/skills/<name>/SKILL.md` and `.grok/skills/<name>/SKILL.md` | Not declared | 2 |
| [`common/`](common/README.md) | Skill | `.agents/skills/<name>/SKILL.md`, without the paths the layer leaves | Not declared | 1 |

A tool that offers neither form has the commands listed as a lack of the `skills` capability, with the replacement and
message of `COMMAND_LACK`, so no command is dropped silently.

### The readers of a headless run

| Class | File | Payload | What it checks |
| --- | --- | --- | --- |
| `AgentOutputReader` | [`output.py`](output.py) | The tool's own | `read` runs `_check_exit_code` (a non-zero code is unreadable), `_parse`, `_text`, then builds an `AgentOutput` from the text, `_result` (the text parsed as a JSON object, else `None`) and `_tokens` (`None` by default). A text that is no valid output is unreadable. It logs no content |
| `JsonEnvelopeReader` | [`envelope.py`](envelope.py) | One JSON object | An empty output, a non-object or an `error` key is unreadable. The text is the `response` string. The tokens are the `stats.models.<name>.tokens.total` integers, keyed by model name |
| `ClaudeCodeOutputReader` | [`claude/output/output.py`](claude/output/output.py) | One JSON object | Warns on a non-zero code and reads the object anyway. Refuses `is_error: true` and a missing `result` |
| `CodexOutputReader` | [`codex/output/output.py`](codex/output/output.py) | JSON Lines | Refuses a `turn.failed` or `error` event. The text is the last `agent_message` |
| `GeminiOutputReader`, `AntigravityOutputReader` | [`gemini/output/output.py`](gemini/output/output.py), [`antigravity/output/output.py`](antigravity/output/output.py) | The envelope | Only name their tool |
| `CursorOutputReader` | [`cursor/output/output.py`](cursor/output/output.py) | Stripped text | An empty output is unreadable. No tokens |
| `AgentsMdOutputReader` | [`common/output/output.py`](common/output/output.py) | Stripped text | Refuses every output: the common layer runs no agent, so no output is read |

### Rule layouts

`RuleLayout`, in [`layout.py`](layout.py), builds texts and writes no file. The block of rules sits between the lines
`<!-- hscaffold:rules:start -->` and `<!-- hscaffold:rules:end -->` (`START_MARKER`, `END_MARKER`).

| Method | What it does |
| --- | --- |
| `place(existing, block)` | With no file, `_frame(block)` builds the whole text. With a file that holds the markers, the span between them (and the newline after the end marker) is replaced. With a file that has none, the block is appended after one blank line. Placing a block twice gives the text of placing it once |
| `fits(text)` | `True` when `BYTES_MAX` is `None`, or the UTF-8 size of the text is within it |
| `_frame(block)` | Abstract: the text of a new file |

Only the common layer sets a size limit: `AgentsMdRuleLayout.BYTES_MAX` is 12,000 bytes, the budget of what `AGENTS.md`
loads in every session (BR-F7-02), and a rule that does not fit is left out, the last first, and the block names the rules left out. The other adapters set none.
`ClaudeCodeRuleLayout`, `CodexRuleLayout` and `GeminiRuleLayout` frame a new file as the block alone; `CursorRuleLayout`
puts the front matter `alwaysApply: true` before it.

### The version probe

`ToolVersionProbe`, in [`version/probe.py`](version/probe.py), is an `AsyncRunnable`: `initialize` forgets any version,
`run` starts the executable with the version option (stdin closed, both outputs piped) and keeps the first non-empty
line of the standard output, then of the error output, and `close` kills a process still running. `ToolVersionProbeFactory`
([`version/factory/factory.py`](version/factory/factory.py)) builds a new probe from the executable, the option and the
time limit; `create()` takes no argument. One probe is one run.

### Errors the base classes raise

| Error | Raised when |
| --- | --- |
| `SEAdapterScopeUnsupported` | A scope the adapter does not declare is asked for |
| `SEAdapterKindUnsupported` | The scope has no file of a kind, or a repository-only file would go to the global scope |
| `SEAdapterTierUnknown` | The tool has no model for a tier |
| `SEAdapterHeadlessUnavailable` | The adapter has no headless mode, or its executable is not on the `PATH` |
| `SEAdapterOutputUnreadable` | A reader refuses an output, with the advice to run the agent again |

Each error carries a cause and an action, and each is logged at `ERROR` just before it is raised.

### The desktop capabilities

Each AI coding tool has a desktop side, such as a desktop application or a chat app, that may or may not do what the
command line does. The base class describes five of them, in the order of `DesktopProfile.CAPABILITIES`:

| Capability | What it is |
| --- | --- |
| Plugin bundle | A plugin the tool installs from a bundle or a marketplace |
| MCP client | Servers of the Model Context Protocol read from a file |
| Notify | A notification event that the harness maps to `hscaffold hook notify` |
| Scheduled run | Runs of an agent on a schedule, from the desktop |
| Conversation | A conversation per ticket, opened from the desktop |

```mermaid
flowchart LR
    tool[AI tool adapter] --> profile[desktop_profile]
    profile --> has[capabilities it has]
    profile --> lacks[lacks, one per default row]
    lacks --> report[lacks, reported by hscaffold doctor]
```

`desktop_profile()` returns a `DesktopProfile`. The default one lacks all five capabilities, one lack per row of
`DESKTOP_LACKS`, each with its replacement and a message that names the tool. An adapter overrides it to describe what
its tool really has, as the Claude Code and Codex adapters do. `desktop_gaps()` compares the capabilities the adapter
declares with those its profile has, and returns the ones that differ, sorted by value, with a warning for each. An
empty list means the two agree.

`lacks()` joins the desktop lacks that are neither implemented nor already listed, in the order of the capabilities, so
that `hscaffold doctor` and the setup wizard show them with the other lacks of the tool
([REQ-T05-13](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md)).
The hook mapping has its own default: a tool whose mapping does not wire `notify` lacks the notification hook, with the
replacement that the progress report and the engine's own sinks give
([I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md),
[REQ-T06-25](../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md)).
The desktop choices come from [D60](../../../../../../docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md).

### Rendered commands and the scheduler

`rendered_commands()` lists the person commands that the tool gets a skill or a command file for, in catalogue order.
A command marked `needs-scheduler` (the `board-schedule` skill of
[REQ-T13-12](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md))
is left out when the desktop profile names no scheduler. The command files, their templates and their paths all
follow this one list, so a tool without a scheduler never gets the file, and no path is written for it.

```mermaid
flowchart LR
    catalog[person commands] --> rendered[rendered_commands]
    profile[desktop_profile] --> scheduler{names a scheduler?}
    scheduler -->|yes| rendered
    scheduler -->|no| left[board-schedule left out]
    rendered --> files[command files and templates]
```

A tool that names no scheduler still lacks `scheduled-run`, reported with its replacement: the person calls
`board-babysit` by hand ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
Where a profile names a scheduler, its steps tell the person how to schedule the task once in the app, as
[REQ-T05-13](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md)
says. The Claude Code and Codex adapters name their apps' schedulers, and their lack stays reported.

## 🕸️ Code graph

![graphify graph of the AI coding tool adapters](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/ai
```

## 📁 Structure

```text
src/hscaffold/extension/adapter/ai/
├── .graphify/    # The code graph of this folder, drawn by readmes.py
├── README.md     # This page
├── __init__.py   # Package marker, no code
├── envelope.py   # JsonEnvelopeReader: the JSON envelope of Gemini CLI and Antigravity CLI
├── layout.py     # RuleLayout: where the rules of a tool go in its file, and how a block is placed
├── output.py     # AgentOutputReader[PayloadT]: the reader every adapter's output reader extends
├── tool.py       # AiToolAdapter[OutputReaderT]: the interface and the logic every adapter shares
├── antigravity/  # The Antigravity CLI adapter (Proposed, pending Q14), with its templates
├── claude/       # The Claude Code adapter, with its templates and output reader
├── codex/        # The Codex adapter, with its templates and output reader
├── common/       # The common layer agents-md: AGENTS.md and six skills, with its rule layout and output reader
├── cursor/       # The Cursor adapter, with its templates and output reader
├── gemini/       # The Gemini CLI adapter, with its templates and output reader
└── version/      # ToolVersionProbe, one AsyncRunnable per version read
    ├── probe.py      # ToolVersionProbe
    └── factory/      # ToolVersionProbeFactory
```

## 📖 Related documentation

- [`../../catalog/README.md`](../../catalog/README.md): the provider catalogues the adapters read their models and
  reasoning settings from.
- [`claude/`](claude/README.md): the Claude Code adapter.
- [`codex/`](codex/README.md): the Codex adapter.
- [`common/`](common/README.md): the common layer `agents-md`, for any AI coding tool with no adapter of its own.
- [`gemini/`](gemini/README.md): the Gemini CLI adapter.
- [`cursor/`](cursor/README.md): the Cursor adapter.
- [`antigravity/`](antigravity/README.md): the Antigravity CLI adapter, Proposed until Q14 is answered.
- [`opencode/`](opencode/README.md): the OpenCode adapter, the sixth, which runs any provider's model ([Q17](../../../../../docs/specs/07-questions/q17-open-multi-provider-coding-agent-of-the-sixth-adapter.md), [REQ-T05-12](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md)).
- [T5 capability, AI coding tool adapters](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md),
  the specification these adapters deliver.
- [`../../managed/README.md`](../../../engine/managed/README.md): the templates and the generation that write the files.
