<p align="center">
  <h1 align="center">📄 <code>common/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="AGENTS.md" src="https://img.shields.io/badge/AI%20tool-AGENTS.md-555555">
</p>

<p align="center">
  The <b>common layer</b> is the adapter of every AI coding tool that has <b>no adapter</b> of its own. It writes
  <b>nothing</b>: it says which files the harness puts in the repository, where they go and what the tool cannot do,
  and the tool reads <code>AGENTS.md</code> and the skills of <code>.agents/skills/</code>. It is the
  <b>fallback</b> that lets a project name any tool with the id <code>agents-md</code>.
</p>

> [!NOTE]
> **Status:** the layer is built by `AdapterLookup` when a project names `agents-md` in `ai-tools`, and it is not in the
> registry. It declares its seven files, its project scope, its lacks and its rule layout. It starts no program and
> reads no output.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The common layer is for the AI coding tools that the engine has no adapter for. A tool with a full adapter, such as
[Codex](../codex/README.md), gets its own agents, commands, hooks and headless runs. A tool without one gets only what
any agent-reading tool can use: the instructions of `AGENTS.md` and the skills of `.agents/skills/`. The layer implements
the interface of AI coding tool adapters, [I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).

| Delivers | Specification |
| --- | --- |
| One common layer for any AI coding tool with no adapter, writing nothing itself | [REQ-T05-11](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md) |
| What the tool lacks is degraded and reported, never silently dropped | [REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) |
| Every harness command is a skill of each AI coding tool | [REQ-T13-10](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) |
| What every session loads stays under its byte budget | [BR-F7-02](../../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md) |

## 💼 Business logic

- **Any tool can be used, with the harness's instructions.** A team that uses a tool without an adapter still gets the
  project's `AGENTS.md`, with its rules, and the skills of the harness, so that its agents follow the same process
  ([REQ-T05-11](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md)).
- **A lack is said, with what replaces it.** The layer lists the capabilities it does not give, such as agents,
  hooks and headless runs, and for each one says what the project does instead
  ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- **Every command is a skill.** The six skills (`hscaffold`, `board`, `interview`, `release`, `ticket-plan` and
  `ticket-run`) are the commands of the harness, and each person command of the catalogue has its own skill too, as
  [REQ-T13-10](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) asks.
- **The instructions stay under their budget.** The rules are written into `AGENTS.md` between the rule markers, and
  the file may hold at most 12,000 UTF-8 bytes. A rule that does not fit is left out, and the block says which ones
  ([BR-F7-02](../../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).
- **Git history is protected in the text.** `AGENTS.md` lists the git actions an agent never takes: commit, merge,
  rebase, stash, reset and push.

## ⚙️ How it works

```mermaid
flowchart TD
    harness["harness.yaml: ai-tools, id agents-md"] --> lookup["AdapterLookup.ai_tool"]
    lookup --> layer["AgentsMdAdapter, built with no registry"]
    lookup --> full["Full adapters of the same scope"]
    full --> leave["AgentsMdAdapter.leave: the paths they write"]
    leave --> layer
    layer --> files["AGENTS.md, six skills and fourteen command skills"]
    layer --> templates["conf/templates/adapter/ai/common/"]
    templates --> files
    layer --> rules["AgentsMdRuleLayout: block in AGENTS.md, 12,000 bytes"]
    files --> manifest["Manifest of the project"]
    rules --> manifest
```

1. **The lookup builds the layer.** `AdapterLookup._ai_tool()` returns a new
   [`AgentsMdAdapter`](md.py) when the configured id is `agents-md`, and asks the registry for every other id.
2. **The layer leaves out what the full adapters write.** `AdapterLookup._leave_to_full()` collects the paths that every
   full adapter of the same scope would write, and `AgentsMdAdapter.leave()` keeps them. `AgentsMdAdapter._files()` then
   drops those paths, so that a file is never written twice. If a full adapter writes `AGENTS.md`, the layer has no rule
   layout (`rule_layout()` returns nothing).
3. **The layer names its files.** `AgentsMdAdapter._entries()` lists the instructions file, `AGENTS.md`, and one skill
   per name of `SKILL_NAMES`, each with its template id. `AgentsMdAdapter._target_path()` gives `AGENTS.md` and
   `.agents/skills/<name>/SKILL.md`, and raises `SEAdapterKindUnsupported` for any other kind. Then `command_files()`
   adds one skill per person command, at `.agents/skills/<name>/SKILL.md`, and drops the paths the full adapters of the
   scope write.
4. **The templates are read in place.** `AgentsMdAdapter.templates()` returns one `Template` per file, found in
   [`conf/templates/adapter/ai/common/`](../../../../conf/templates/adapter/ai/common), at the template version of
   the layer.
5. **The rules go in `AGENTS.md`.** `AgentsMdRuleLayout` names the path `AGENTS.md`, and its `BYTES_MAX` is 12,000. The
   block is the whole file, with no front matter. The rule renderer, in
   [`module/rule/render/render.py`](../../../../module/rule/render/render.py), cuts the rules that do not fit and
   writes the line `Shortened to fit the limit of 12000 bytes of agents-md: N rules left out: ...` inside the block.
6. **No run is started.** `AgentsMdAdapter._headless_command()` logs an error and raises
   `SEAdapterHeadlessUnavailable`, and `AgentsMdOutputReader` refuses every output with an unreadable-output error. A
   ticket run needs a tool with a full adapter.

### Agents and skills from the neutral packs

The agents and the skills are not written by hand for AGENTS.md and Agent Skills. The neutral agent and skill packs are rendered into its files ([REQ-T05-15](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [REQ-T13-10](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)):

- `agent_files()` is empty: the layer has the instructions and skills capabilities but no agents, so no agent file is written for it.
- `skill_files()` lists one file per copy of each skill of the pack, and the command skills of [`I-T05-01`](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) come with them.
- `finish_file()` drops the `side-effects` line of each skill and command file. The layer has no invocation setting, so a skill with side effects gets none, and the base class reports that lack.

```mermaid
flowchart LR
    pack[Neutral skill pack] --> files[skill_files]
    files --> finish[finish_file: side-effects line dropped]
    finish --> out[AGENTS.md and Agent Skills files at the scope]
    lacks[lacks: what the tool cannot do] -.-> out
```

What AGENTS.md and Agent Skills lacks is reported by `lacks()` with what replaces it, never dropped silently ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). The generated files follow the vendor's published practice ([REQ-T13-13](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)).

### The seven files

| Template (in `conf/templates/adapter/ai/common/`) | Written to | What it holds |
| --- | --- | --- |
| [`AGENTS.md`](../../../../conf/templates/adapter/ai/common/AGENTS.md) | `AGENTS.md` | The project name as the title, a note that the harness manages the file, and where the skills are. The rule block is placed in it by `AgentsMdRuleLayout` |
| [`skills/hscaffold/SKILL.md`](../../../../conf/templates/adapter/ai/common/skills/hscaffold/SKILL.md) | `.agents/skills/hscaffold/SKILL.md` | The skill that calls the `hscaffold` command line to manage the harness |
| [`skills/board/SKILL.md`](../../../../conf/templates/adapter/ai/common/skills/board/SKILL.md) | `.agents/skills/board/SKILL.md` | The skill that runs the board command of `hscaffold`, when this version has one |
| [`skills/interview/SKILL.md`](../../../../conf/templates/adapter/ai/common/skills/interview/SKILL.md) | `.agents/skills/interview/SKILL.md` | The requirements interview, whose answers are written to `docs/INTERVIEW.md` |
| [`skills/release/SKILL.md`](../../../../conf/templates/adapter/ai/common/skills/release/SKILL.md) | `.agents/skills/release/SKILL.md` | The skill that runs the release command of `hscaffold`, when this version has one |
| [`skills/ticket-plan/SKILL.md`](../../../../conf/templates/adapter/ai/common/skills/ticket-plan/SKILL.md) | `.agents/skills/ticket-plan/SKILL.md` | The skill that runs `hscaffold ticket plan <ID>` for a ticket |
| [`skills/ticket-run/SKILL.md`](../../../../conf/templates/adapter/ai/common/skills/ticket-run/SKILL.md) | `.agents/skills/ticket-run/SKILL.md` | The skill that runs `hscaffold ticket run <ID>` for a ticket |
| [`command/<name>.md`](../../../../conf/templates/adapter/ai/command/) (14, shared) | `.agents/skills/<name>/SKILL.md` | The skill of one person command: the one command line `hscaffold <words> <arguments>` it runs, with the output shown in the chat |

### What the layer lacks

| Capability | Lack | Replacement |
| --- | --- | --- |
| Agents | The common layer has no agents | The session does the work itself, following the skills in `.agents/skills/` |
| Commands | The common layer has no commands | Skills in `.agents/skills/` replace the commands |
| Hooks | The common layer has no hooks | `AGENTS.md` asks the session to run the project's format and check commands before it ends its work |
| Permissions | The common layer writes no permissions | `AGENTS.md` lists the actions kept for a person, and the tool's own approval questions stay in force |
| Headless mode | The common layer has no headless mode | The skills are run from the tool's chat, and a ticket run needs a tool with a full adapter |
| Tiers | The common layer has no model tiers | The model chosen in the tool is used for every tier |
| Tool limits | The common layer cannot limit the tools of an agent | `AGENTS.md` lists what an agent never does |
| Structured output | The common layer has no structured output | No run is started, so no answer is read |
| Reasoning levels | The common layer sets no reasoning level | The tool's own default reasoning is used |
| Rate-limit answer | The common layer tells no rate-limit answer | No run is started, so no rate-limit answer is met |
| Turn limit | The common layer has no turn limit | No run is started, so there are no turns to limit |

### Why there is a path to a full adapter

`AgentsMdAdapter.leave()` lets the lookup tell the layer which paths a full adapter of the same project writes, so that
the layer never duplicates a file. `AdapterLookup` does this for every scope it works on, and only for the full adapters
that declare that scope. The layer is therefore a fallback that gives way to the full adapters, not a rival of them.

### Why it is not in the registry

The layer is built by `AdapterLookup._ai_tool()` for the id `agents-md` and is not registered under the
`hscaffold.ai_tools` entry point of [`pyproject.toml`](../../../../../../pyproject.toml). It serves every tool that has
no adapter, and the registry only holds the classes of the installed packages. The layer is never a plugin, and the
lookup needs no change for a new tool with an adapter.

This layer writes no agent of its own. Its skills are rendered by the base class from the neutral skill pack, with the shared rules of `tool.py`.

## 🕸️ Code graph

![graphify graph of the common layer](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/ai/common
```

## 📁 Structure

```text
src/hscaffold/extension/adapter/ai/common/
├── .graphify/               # Code graph of this folder, drawn by readmes.py
├── README.md                # This page
├── __init__.py              # Package marker, no code
├── md.py                    # AgentsMdAdapter: the seven files, the lacks, the leave list
├── output/
│   ├── __init__.py          # Package marker, no code
│   └── output.py            # AgentsMdOutputReader: refuses every output, as no run is started
└── rule/
    ├── __init__.py          # Package marker, no code
    └── layout.py            # AgentsMdRuleLayout: the rules in AGENTS.md, within 12,000 bytes
```

## 🔧 Configuration

The layer has no configuration of its own. A project uses it by naming `agents-md` as the id of an entry of `ai-tools`
in `harness.yaml`, with the scope `project`. Its templates are the files of
[`conf/templates/adapter/ai/common/`](../../../../conf/templates/adapter/ai/common), and its byte limit is set by
`AgentsMdRuleLayout.BYTES_MAX`.

## 📖 Related documentation

- [REQ-T05-11, a common layer for any AI coding tool](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), the requirement this layer delivers.
- [REQ-T05-07, what a tool lacks](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), the lacks listed above.
- [REQ-T13-10, every harness command is a skill](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), the skills of the layer.
- [BR-F7-02, the byte budget](../../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), the limit of `AGENTS.md`.
- [I-T05-01, the adapter interface](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), which the layer implements.
- [`ai/`](../README.md), the AI coding tool adapters, and [Codex](../codex/README.md), an example of a full adapter.

<p align="center"><sub>Part of <a href="../../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP harness · Apache-2.0</sub></p>
