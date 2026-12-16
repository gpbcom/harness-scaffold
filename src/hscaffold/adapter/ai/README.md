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
> **Status:** `AiToolAdapter` and the two adapters of the first release, [`claude/`](claude/README.md) and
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
[`tool.py`](tool.py), and one sub-folder per tool. The engine never knows a tool's paths: it asks
the adapter.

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
    `openai`, `google` or `cursor`, the files of `src/hscaffold/catalog/data/`), `REASONING_ARGUMENTS` and
    `TURN_ARGUMENTS`, the argument templates of a reasoning level and of a turn limit;
  - `TIER_MODELS`, only for an adapter with no catalogue (Antigravity CLI), `TOOL_NAMES` and `FORBIDDEN_ACTIONS`, the
    model of each tier, the tool's names of each generic tool, and the actions an agent never takes;
  - `VERSION_OPTION` and `VERSION_TIMEOUT_S`, the option that prints the version and the time allowed to read it (the
    defaults are `--version` and 30 seconds).
- `AgentOutputReader[PayloadT]`, the reader of a headless run, in [`agent_output.py`](agent_output.py). Each adapter's
  `output/` folder holds one subclass, which parses the tool's output into its payload (a JSON object, JSON Lines or
  plain text) and takes the text and the tokens from it. [`json_envelope.py`](json_envelope.py) holds
  `JsonEnvelopeReader`, the reader of the envelope that Gemini CLI and Antigravity CLI both print.

The shared bases sit in this folder, beside the sub-folders and never inside one, because an adapter never imports
another adapter.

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
- **The model follows the tier.** Each adapter maps the strong, mid and light tiers to its own models: the models come
  from its provider's catalogue ([REQ-T05-10](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)),
  or from `TIER_MODELS` for an adapter with no catalogue. The cost of a run follows the work it does
  ([TKT-7](../../../../docs/harness/rules/tkt-7.md)).
- **An agent never takes a forbidden action.** Each adapter lists the actions an agent never takes, such as a commit, a
  merge, a push or a release, and the base class returns that list. Nothing enforces it yet.
- **What belongs to one repository stays there** ([BR-F3-05](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)),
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
    ProviderCatalogFile --> ProviderCatalog : reads catalog/data/<provider>.yaml
    ProviderCatalog --> ReasoningSetting : the value of each level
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
    AiToolAdapter <|-- ClaudeCodeAdapter
    AiToolAdapter <|-- CodexAdapter
    AiToolAdapter <|-- CursorAdapter
    AiToolAdapter <|-- GeminiAdapter
    AiToolAdapter <|-- AntigravityAdapter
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
   `forbidden_actions()` reads `FORBIDDEN_ACTIONS`.
4. **Read the run.** `read_output()` hands the output to the adapter's reader. `AgentOutputReader.read` checks the
   exit code (Claude Code only warns, as its object says whether the run failed), parses the payload, takes the text,
   the structured result and the tokens, and refuses an output that is no valid agent output. No content of the
   output is logged.

## 🕸️ Code graph

![graphify graph of the AI coding tool adapters](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.
The largest hub is `AiToolAdapter`, which every adapter extends. The [graph report](.graphify/GRAPH_REPORT.md) lists the
communities and the most connected functions.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/adapter/ai
```

## 📁 Structure

```text
src/hscaffold/adapter/ai/
├── .graphify/                  # The code graph of this folder, drawn by readmes.py
├── README.md                   # This page
├── __init__.py                 # Package marker, no code
├── agent_output.py             # AgentOutputReader[PayloadT]: the reader every adapter's output reader extends
├── tool.py                     # AiToolAdapter[OutputReaderT]: the interface and the logic every adapter shares
├── json_envelope.py            # JsonEnvelopeReader: the JSON envelope of Gemini CLI and Antigravity CLI
├── version/                    # ToolVersionProbe, one AsyncRunnable per version read, and its factory
├── antigravity/                # The Antigravity CLI adapter (Proposed, pending Q14), with its templates
├── claude/                     # The Claude Code adapter, with its templates and output reader
├── codex/                      # The Codex adapter, with its templates and output reader
├── cursor/                     # The Cursor adapter, with its templates and output reader
└── gemini/                     # The Gemini CLI adapter, with its templates and output reader
```

## 📖 Related documentation

- [`../../catalog/README.md`](../../catalog/README.md): the provider catalogues the adapters read their models and
  reasoning settings from.
- [`claude/`](claude/README.md): the Claude Code adapter.
- [`codex/`](codex/README.md): the Codex adapter.
- [`gemini/`](gemini/README.md): the Gemini CLI adapter.
- [`cursor/`](cursor/README.md): the Cursor adapter.
- [`antigravity/`](antigravity/README.md): the Antigravity CLI adapter, Proposed until Q14 is answered.
- [T5 capability, AI coding tool adapters](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md),
  the specification these adapters deliver.
- [`../../managed/README.md`](../../managed/README.md): the templates and the generation that write the files.
