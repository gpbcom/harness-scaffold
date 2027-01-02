<p align="center">
  <h1 align="center">🤖 <code>opencode/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="OpenCode" src="https://img.shields.io/badge/AI%20tool-OpenCode-212121">
</p>

<p align="center">
  The <b>OpenCode adapter</b> tells the engine which files <b>OpenCode</b> reads, where they go at the <b>project</b>
  and the <b>global</b> scope, and how to run it headless with <code>opencode run --format json</code>. OpenCode runs
  the models of any provider, so the adapter names none of them. It writes nothing itself: the engine writes the files
  it lists, and it reads back the <b>JSON events</b> that each run prints.
</p>

> [!NOTE]
> **Status:** the adapter is written by ticket T5.26 (tasks K01 to K11), the sixth adapter, as
> [Q17](../../../../../../docs/specs/07-questions/q17-open-multi-provider-coding-agent-of-the-sixth-adapter.md) answers.
> It is registered under the `opencode` name of the `hscaffold.ai_tools` entry point of
> [`pyproject.toml`](../../../../../../pyproject.toml), and its templates hold two placeholder agents (`planner`,
> `implementer`) and the permissions file. Its tests are in
> [`tests/contract/ai/opencode/`](../../../../../../tests/contract/ai/opencode/).

> [!WARNING]
> **Hooks and skills.** OpenCode wires no hook and no skill: the engine's own checks of each run and the permissions of
> `opencode.json` stand in for them, as listed under [What OpenCode lacks](#what-opencode-lacks).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The adapter is one class, `OpenCodeAdapter`, a subclass of `AiToolAdapter` (see [`tool.py`](../tool.py)). It answers
four questions for the engine: where each file of OpenCode goes, which headless command runs an agent, which model
catalogue applies when no provider is named, and which capabilities OpenCode lacks. Its reader,
`OpenCodeOutputReader`, turns the events of a run into the answer of the agent.

Unlike the other adapters, OpenCode does not fix a provider. Its headless run takes an optional `--model` of the form
`<provider>/<model>`, and the provider is only a constructor argument of `OpenCodeAdapter`. No setting of `harness.yaml`
names one yet, so an installed project runs on the model OpenCode is set up to use, and every tier is reported as a
lack.

## 💼 Business logic

- **The files of the tool** are the instructions, `AGENTS.md`, at both scopes; the agents, `.opencode/agent/<name>.md`,
  and the commands, `.opencode/command/<name>.md`, at the project scope and beside `~/.config/opencode` at the global
  scope; and the permissions, `opencode.json`, at the project scope only.
- **The permissions are merged, never replaced.** `opencode.json` is a key-managed file: the engine writes its own keys
  and keeps every key the person wrote, so a configured provider or model survives an install.
- **A headless run** is `opencode run --format json`, with `--model <provider>/<model>` for a named provider and
  `--auto` when the run may edit. Its prompt is the last argument.
- **The lacks are reported, never silently dropped** ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
  Each lack names its replacement.
- **No credential is written or logged** ([REQ-T08-03](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
  A run adds no environment variable: OpenCode reads the credential it already holds, and the adapter never copies it
  into a file or a log line.
- **Models come from one catalogue per provider** ([REQ-T05-10](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)),
  read from `model-catalog.opencode` when no provider is named, as the adapter's catalogue provider.
- **Any provider's API or a local model** runs through OpenCode, so the workflows stay provider-neutral
  ([D43](../../../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    entry[pyproject.toml: hscaffold.ai_tools] --> adapter[OpenCodeAdapter]
    adapter -->|_target_path| files[AGENTS.md, .opencode/agent, .opencode/command, opencode.json]
    adapter -->|_headless_command| run[opencode run --format json]
    run -->|stdout| reader[OpenCodeOutputReader]
    reader --> answer[the agent's answer]
    adapter -->|catalog| catalogue[model-catalog.opencode]
    adapter -->|lacks_for| lacks[the lacks of the request]
```

### Agents and skills from the neutral packs

The agents and the skills are not written by hand for OpenCode. The neutral agent and skill packs are rendered into its files ([REQ-T05-15](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [REQ-T13-10](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)):

- `agent_files()` lists one file per copy of each agent of the pack, and `render_agent()` writes each agent as Markdown with a YAML front matter: the description, the sub-agent mode (`AGENT_MODE`) and, under `permission`, a `deny` for each group of generic tools the agent does not hold (`AGENT_DENIALS`). It writes no name, no model and no tool list.
- `skill_files()` is empty, because OpenCode is given no skills by this adapter. Its harness commands are written as its custom commands, and `finish_file()` drops the `side-effects` line of each of them. OpenCode has no invocation setting, so a command with side effects gets none.

```mermaid
flowchart LR
    pack[Neutral agent pack] --> files[agent_files]
    files --> render[render_agent: description, sub-agent mode and the denied permissions]
    render --> finish[finish_file: side-effects line dropped]
    finish --> out[OpenCode files at the scope]
    lacks[lacks: what the tool cannot do] -.-> out
```

What OpenCode lacks is reported by `lacks()` with what replaces it, never dropped silently ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). The generated files follow the vendor's published practice ([REQ-T13-13](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)).

### The files at each scope

`_target_path` gives the relative path of each file. At the project scope the agents and commands sit under
`.opencode/`, and `AGENTS.md` and `opencode.json` sit at the root. At the global scope the agents and commands sit at
the root of `~/.config/opencode`. `KEY_MANAGED_PATHS` lists `opencode.json` for the project scope, so the engine merges
its keys one by one and leaves the others alone.

### The headless command

`_headless_command` builds `opencode run --format json`, then `--model <provider>/<model>` when a provider is named,
then `--auto` when the request edits (`EDITING_TOOLS`: edit, write and shell). The prompt comes last. The version is
read with a timeout of `VERSION_TIMEOUT_S` seconds.

### Which provider and which model

- The constructor's `provider` names the provider, and a blank value is no provider. Nothing else sets it: no key of
  `harness.yaml` or of `conf/` does, since the `catalogues` key is still Proposed
  ([REQ-T05-10](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)).
- With a provider, `catalog()` reads its tiers from `model-catalog.<provider>` and the model of each tier is written
  as `<provider>/<model>`.
- With no provider, the tiers are not set, and `lacks_for` reports `TIER_LACK`: every tier runs on the model OpenCode
  is configured to use.

### The reader of the JSON events

`OpenCodeOutputReader` parses the JSON Lines that `opencode run --format json` prints, skipping blank lines. Each event
is a dictionary. The answer is the last text of the run, and the tokens are read from the events that carry them.

### What OpenCode lacks

| Capability | Replacement the adapter names |
| --- | --- |
| Skills | The harness commands are written as OpenCode custom commands. |
| Hooks | The permissions of `opencode.json` and the engine's own checks of each run. |
| Tool limits | The permissions of `opencode.json` deny the forbidden actions, since OpenCode takes no list of allowed tools on its command line. |
| Structured output | The reader takes the last text of the events, and OpenCode cannot hold its answer to a JSON schema. |
| Rate-limit answer | A rate-limited run ends as a failed run, and no hold is reported from the tool. |
| Tiers with no named provider | Every tier runs on OpenCode's configured model. |

The reasoning levels and the turn limit are reported by the base adapter as lacks as well. `AgentRun` reports the lacks
of the adapter and those of the request, keeping the run capabilities, so a run never drops one silently.

### Reading the instruction files

`OpenCodeInstructionReader` reads the Markdown instruction files of the tool, `AGENTS.md` at both scopes, and follows no include. It overrides `instruction_reader()` of the adapter, which therefore gives a reader and no longer `None` ([UC-F2-02](../../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), [REQ-T13-09](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).

```mermaid
flowchart LR
    A[AGENTS.md] --> D[OpenCodeInstructionReader]
    D --> E[rules of the project]
    F[opencode.json] --> G[OpenCodeSettingReader]
    G --> H[permission table]
```

The reader's `setting_reader()` gives an `OpenCodeSettingReader`, which reads `opencode.json`: its `permission` table of denied actions, and no hook, since OpenCode has none.

### Classes and methods

| Class | Role |
| --- | --- |
| `OpenCodeAdapter` | The adapter: paths, headless command, catalogue and lacks |
| `OpenCodeOutputReader` | The reader of the JSON events of a run |
| `OpenCodeSettingReader` | Reads `opencode.json`: the `permission` table of denied actions, and no hook |

OpenCode has no generic tool names (`TOOL_NAMES` is empty), so `agent_tools()` lists nothing: the limits of an agent are the `permission` denials of its file instead.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
opencode/
├── __init__.py     # Package marker
├── opencode.py     # OpenCodeAdapter: paths, headless command, catalogue and lacks
├── instruction/    # The reader of the instruction files of OpenCode: AGENTS.md, with no include
│   ├── __init__.py # Package marker
│   ├── reader.py   # OpenCodeInstructionReader: reads the Markdown files, follows no include
│   └── setting.py  # OpenCodeSettingReader: the permission table of opencode.json
└── output/         # OpenCodeOutputReader: the JSON events of a run
```

## 🔧 Configuration

The adapter reads its templates from `templates/adapter/ai/opencode/` and its model catalogue, `model-catalog.opencode`,
from [`conf/`](../../../../conf/README.md). `ai-tools[].id` names the tool, `opencode`, and does not name a provider.
The adapter is built without a provider, so an installed run has no named provider and its tiers are reported as a lack. Nothing is read from the environment, and
no credential is stored in these files.

## 📖 Related documentation

- [Adapter folder](../README.md): the other five adapters and the common interface.
- [T5 capability, AI coding tool adapters](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/README.md).
- [I-T05-01, the AI coding tool adapter interface](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- [REQ-T05-12, an adapter for an open multi-provider coding agent](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md).
- [Q17, open multi-provider coding agent of the sixth adapter](../../../../../../docs/specs/07-questions/q17-open-multi-provider-coding-agent-of-the-sixth-adapter.md).
