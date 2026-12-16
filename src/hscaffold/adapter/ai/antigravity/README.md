<p align="center">
  <h1 align="center">🛰️ <code>antigravity/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  The <b>Antigravity CLI adapter</b> tells the engine which files <b>Antigravity CLI</b> (<code>agy</code>) reads, where
  they go, and how a <b>headless run</b> is started with <code>agy -p</code>. It says what to write and writes nothing
  itself.
</p>

> [!NOTE]
> **Status:** the adapter is **Proposed**, pending [Q14](../../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md),
> which asks whether it is added beside Gemini CLI. Its code is written by T1.12 and registered by T1.11 under
> `hscaffold.ai_tools` as `antigravity`, checked by the contract suite.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

Antigravity CLI replaced Gemini CLI for most users. This adapter lets a team that runs the harness with Antigravity CLI
have every file the tool reads, at project scope and at global scope, and lets the engine start its headless runs. The
class is `AntigravityAdapter` in [`antigravity.py`](antigravity.py), a subclass of
[`AiToolAdapter`](../tool.py) that sets its constants and writes the scope-specific methods.

It delivers [REQ-T05-08, Antigravity CLI](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md),
which implements the interface [I-T05-01](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
and is found through the registry of [I-T01-03](../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).
The use case [UC-F3-03](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)
installs its files, and the scopes are decided by [D24](../../../../../docs/specs/06-decisions/product/d24-project-or-global-scope.md).

## 💼 Business logic

A team that chooses Antigravity CLI gets the same harness as the other tools, with its limits named.

- **Two scopes** ([REQ-T05-06](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)).
  The project scope writes `AGENTS.md` and the `.agents/` folder in the repository. The global scope writes the user's
  shared files in `~/.gemini/config/`, and never in `~/.gemini/`.
- **What belongs to one repository stays there** ([BR-F3-05](../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
  The rules, `rules.json`, the hooks and `mcp_config.json` are written at project scope only, because each names this
  repository's paths and commands.
- **Every surface is configured** ([REQ-T13-09](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).
  Each file of the table below is listed in the project's manifest, so no chosen tool is left half configured.
- **A lack is reported, never dropped** ([REQ-T05-07](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
  Antigravity CLI has no commands folder, no project permissions file, no structured output, no tool list for one run,
  and no setting for a reasoning level and no turn limit.
  Each lack names its replacement, listed under [How it works](#️-how-it-works).
- **A broken run is a failed run.** A headless run whose output is lost, for example when it is piped, is reported as
  failed, never as done.
- **The user's settings are not the adapter's.** `~/.gemini/antigravity-cli/settings.json` holds the user's own choices,
  so the adapter never writes it. The adapter has no key-managed file (`key_managed_paths()` is empty), and it owns the
  `.agents/` folder at project scope (`tool_folders()`) with no folder exception.

### The files written at each scope

| File | Project scope | Global scope |
| --- | --- | --- |
| `AGENTS.md` | Yes, at the root of the repository | Yes, as `~/.gemini/config/AGENTS.md` |
| `.agents/rules/hscaffold.md` and `.agents/rules.json` | Yes, repository only | No |
| `.agents/agents/planner.md` and `implementer.md` | Yes | Yes, as `~/.gemini/config/agents/` |
| `.agents/skills/hscaffold`, `ticket-plan` and `ticket-run` (`SKILL.md`) | Yes | Yes, as `~/.gemini/config/skills/` |
| `.agents/hooks.json` | Yes, repository only | No |
| `.agents/mcp_config.json` | Yes, repository only | No |

## ⚙️ How it works

```mermaid
flowchart LR
    engine[Engine] --> adapter[AntigravityAdapter]
    adapter --> scopes{Scope}
    scopes -->|project| project[AGENTS.md and .agents/]
    scopes -->|global| global[~/.gemini/config/]
    adapter --> templates[(templates/ and templates.yaml)]
    adapter --> headless[agy -p --output-format json]
    headless --> reader[AntigravityOutputReader]
    reader --> output[AgentOutput]
    adapter --> lacks[lacks and ci_lacks]
    adapter --> check[AntigravityRuleCheck]
```

1. **Declare the scopes.** `scopes()` in [`antigravity.py`](antigravity.py) returns the project scope
   at `.`, with every kind of `PROJECT_KINDS`, and the global scope at `~/.gemini/config`, with the instructions, the
   agents and the skills (`GLOBAL_KINDS`).
2. **Name each file.** The base class's `_files()` lists one `FileSpec` per row of `TEMPLATES`, with its kind, its path and its template,
   from [`templates/templates.yaml`](templates/templates.yaml). `_target_path()` gives the path: `.agents/` below the
   project, and nothing below the global root.
3. **Build the headless command.** `_headless_command()` returns `agy -p <prompt> --model <tier model>
   --output-format json`, run in the request's worktree with no tool option. The tier models are `TIER_MODELS`:
   `gemini-2.5-pro`, `gemini-2.5-flash` and `gemini-2.5-flash-lite`.
4. **Read the output.** `read_output()` hands the run to [`output/output.py`](output/output.py), a [`JsonEnvelopeReader`](../json_envelope.py) like the reader of the other Gemini-family tool,. An exit
   code other than zero, an empty output, an output that is not a JSON object, an error in the envelope or no text
   response raises `SEAdapterOutputUnreadable` with the advice to run the agent again.
5. **Name the lacks.** `lacks()` lists six lacks, each with its replacement: the four rows of `LACKS`, then the two
   that the base class adds (the reasoning levels and the turn limit):

   | Lack | Replacement |
   | --- | --- |
   | Commands | The commands are installed as skills in `.agents/skills/`. |
   | Permissions | The guards are hooks in `.agents/hooks.json` that refuse through their JSON answer, and the Git hooks that refuse the pushes to long-lived branches come later with the hook catalogue (REQ-T13-01, P3). |
   | Structured output | The orchestrator reads the JSON envelope and parses the answer text as the result. |
   | Tool limits | Each agent lists its tools, and the hand-back checks catch a change an agent was not allowed to make. |
   | Reasoning levels | The tier's model alone, with the provider's default reasoning. |
   | Turn limit | The engine's time limit, the `timeout_s` of the request, stands in for the turns. |

   `ci_lacks()` adds one lack for CI: Antigravity CLI has no documented sign-in for CI, so no agent of this tool is
   started there, and the pipeline runs its checks without it.
6. **Check the rule front matter.** [`rule/rule.py`](rule/rule.py) holds `AntigravityRuleCheck`. It reads
   each file of `.agents/rules/` and names, as a warning, any file whose front matter Antigravity CLI would drop
   silently: a front matter that is not closed, not valid YAML, not a mapping, or that holds a key the tool does not
   read (REQ-T05-08, acceptance criterion 2).

### The templates

The [`templates/`](templates) folder holds the text of each file: `AGENTS.md`, `rule/hscaffold.md`, `rules.json`,
`hooks.json`, `mcp-config.json`, the two agents, and the three skills. [`templates.yaml`](templates/templates.yaml) lists
them, each with its ID, its version, its kind, its file name, whether it is repository only, and its scopes. The managed-file
generation of [`../../../managed/`](../../../managed/README.md) writes the files from them.

### Registration and contract

T1.11 registers the adapter in [`pyproject.toml`](../../../../../pyproject.toml) under the `hscaffold.ai_tools` entry
point as `antigravity`. The contract suite of I-T05-01 then runs against it, with a stand-in `agy` executable, a
temporary project and a temporary home folder.

## 🕸️ Code graph

![graphify graph of the Antigravity CLI adapter](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out. Each node is a module, a class, a function or a method, and each colour a community of code that works together. The [graph report](.graphify/GRAPH_REPORT.md) lists the communities and the most connected functions.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/adapter/ai/antigravity
```

## 📁 Structure

```text
src/hscaffold/adapter/ai/antigravity/
├── .graphify/                  # The code graph of this folder, drawn by readmes.py
├── README.md                   # This page
├── __init__.py                 # Package marker, no code
├── antigravity.py              # AntigravityAdapter: scopes, files, headless command, lacks
├── output/                     # The reader of the JSON envelope of agy -p
│   └── output.py               # AntigravityOutputReader: the output into an AgentOutput
├── rule/                       # The front matter check of the rule files
│   └── rule.py                 # AntigravityRuleCheck: names the rules that lose their front matter
└── templates/                  # The text of each file the adapter writes
    ├── templates.yaml          # The index of the templates: ID, version, kind, file, scopes
    ├── AGENTS.md               # The instructions file
    ├── mcp-config.json         # The MCP configuration, repository only
    ├── hooks.json              # The guards, repository only
    ├── rules.json              # The rules index, repository only
    ├── rules/
    │   └── hscaffold.md        # The rule of the harness, repository only
    ├── agents/                 # planner.md and implementer.md
    └── skills/                 # hscaffold, ticket-plan and ticket-run, each a SKILL.md
```

## 📖 Related documentation

- [`../README.md`](../README.md): the AI coding tool adapters this one belongs to, and the base class it extends.
- [`../../../managed/README.md`](../../../managed/README.md): the templates and the generation that write the files.
- [REQ-T05-08, Antigravity CLI](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md),
  the specification this adapter delivers, and [Q14](../../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md),
  which decides its status.
