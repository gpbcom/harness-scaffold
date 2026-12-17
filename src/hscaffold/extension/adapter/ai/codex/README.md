<p align="center">
  <h1 align="center">🤖 <code>codex/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Codex CLI" src="https://img.shields.io/badge/AI%20tool-Codex-412991">
</p>

<p align="center">
  The <b>Codex adapter</b> tells the engine which files <b>Codex</b> reads, where they go and how to run it headless: a
  <b>project-scope</b> installation of the harness, and <b>one</b> <code>codex exec</code> command line per run, with the
  <b>sandbox</b> and the <b>model</b> of the tier asked for. It writes nothing itself.
</p>

> [!NOTE]
> **Status:** the adapter is registered under the `codex` name of the `hscaffold.ai_tools` entry point in
> [`pyproject.toml`](../../../../../../pyproject.toml), and it passes the contract suite of the AI coding tool adapters
> (T1.07). It declares its files, its scope, its tier models, its lacks and its output reader.

> [!WARNING]
> **Hooks that do not exist yet.** The engine's hook catalogue (`HookName`) holds only `check-touched` and `format-edited`. `.codex/hooks.json` calls `hscaffold hook guard` before a tool runs, a name that is not in the catalogue of REQ-T13-01 either (the guard of that catalogue is `guard-git`), so it exits with code `2` on a generated project. Its `hscaffold hook format-edited` works. `hscaffold hook <name>` with any other name exits with code `2` (checked: `hscaffold hook guard-git` prints that the name is not one of `check-touched` and `format-edited`). Criterion 1 of REQ-T05-03 lists the hooks among the files written: the file is written, but its guard cannot run. The missing hooks are built by T3.13 ([REQ-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [roadmap](../../../../../../docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

Codex is the second AI coding tool of the first release ([D7](../../../../../../docs/specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)).
This folder is the adapter that lets the engine install the harness for it and run its agents. It implements the
interface of AI coding tool adapters, [I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md),
and is found through the registry of adapters, [I-T01-03](../../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).

| Delivers | Specification |
| --- | --- |
| The Codex files of the harness, at project scope | [REQ-T05-03](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md) |
| Every surface of the harness that Codex has, written in the repository | [REQ-T13-09](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) |
| Project scope only, the global scope refused with the scopes named | [REQ-T05-06](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md), [E-F3-03](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md) |
| What Codex lacks, and what replaces it, reported and never dropped | [REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) |
| The choice of Codex among the first tools | [D7](../../../../../../docs/specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md) |

## 💼 Business logic

- **The harness works with Codex as with Claude Code.** A team that uses Codex gets the same instructions, agents,
  skills, permissions, hooks and rules, so that the engine's behaviour does not depend on the tool
  ([REQ-T05-03](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md)).
- **Nothing is written outside the project by default.** Codex is installed in the repository only. A global
  installation, under `~/.codex/`, is refused, because the specification does not yet list it as a supported scope
  ([REQ-T05-06](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md),
  [E-F3-03](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)).
- **A limit of the tool is said, not hidden.** Codex has no custom commands, no structured output and no per-agent
  tool limits. Each gap is named with what replaces it, so that a team knows what the harness guarantees with Codex
  ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- **Git history is protected.** Commits, merges, rebases, stashes, resets and pushes are forbidden to every agent, as a
  Codex rule and as a list of forbidden actions (TKT-5, TKT-15).
- **The requirements interview is a skill at project scope.** The adapter installs the `interview` skill in
  `.agents/skills/interview/SKILL.md`. Codex has no global scope here, so the skill lives in the repository
  ([REQ-T05-06](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md), [D30](../../../../../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md)). The command that starts it is `/interview` in Claude Code ([UC-F11-01](../../../../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), Proposed). Codex has no
  structured question, so each question comes as numbered options in plain text, the recommended one first
  ([S-F11-01](../../../../../../docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)).
- **What the engine owns here.** At project scope the engine owns the whole `.codex/` folder (`tool_folders()`), and it
  has no folder exception. No file is merged key by key (`key_managed_paths()` is empty): `.codex/config.toml` is a
  managed file written whole. A forbidden push is refused by the prefix rules of `.codex/rules/hscaffold.rules`. The guard
  hook of `.codex/hooks.json` does not exist yet (see the warning above).
- **The rules reach Codex in its own layout.** The rules of the harness are written into `AGENTS.md`, between the hscaffold rules markers, and the file declares no size limit ([BR-F7-04](../../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), [REQ-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    engine[Engine: installation and runs] --> codex[CodexAdapter]
    codex --> base[AiToolAdapter: the interface, and the version, tier and forbidden-action logic it shares]
    codex --> reader[CodexOutputReader]
    codex --> templates[(templates/: AGENTS.md, agents, skills with interview, config, hooks, rules)]
    templates --> files[Files written in the repository]
    codex --> catalog[(extension/catalog/data/openai.yaml: model of each tier and effort setting)]
    catalog --> cmd
    codex --> cmd[codex exec command line]
    cmd --> tool[codex CLI]
    tool --> reader
    reader --> output[AgentOutput: text, result, tokens]
    codex --> rules[CodexRuleLayout: the rules in AGENTS.md, with no size limit]
    rules --> files
```

The rules go into `AGENTS.md`. [`rule/layout.py`](rule/layout.py) names that path and the size limit of `CodexRuleLayout`, and the base class [`RuleLayout`](../layout.py) writes the block between the rules markers.

1. **The adapter declares its scope.** `CodexAdapter.scopes()` returns the project scope only, rooted at `.`, with the
   kinds of file it holds: instructions, agents, skills, permissions, hooks and rules, in
   [`codex.py`](codex.py).
2. **It lists the files of the scope.** `_entries()` gives one template id and one template file for each file: the
   instruction file, one agent per name of `AGENT_TIERS`, three skills, the configuration, the hooks and the rules.
   `_target_path()` turns each kind into its path, so the adapter never writes a file itself.
3. **The templates are read in place.** `templates()` returns the template of each file from the
   [`templates/`](templates/) folder, at version `TEMPLATE_VERSION`.
4. **The model of each tier comes from the catalogue.** `CATALOG_PROVIDER` is `openai`, and the tiers of
   [`openai.yaml`](../../../catalog/data/openai.yaml) map the strong, mid and light tiers to a Codex model. The base
   class's `_tier_models()` returns a copy of them, and `REASONING_ARGUMENTS` turns a reasoning level into its
   `-c model_reasoning_effort=<value>` option. The tier of each agent is in `AGENT_TIERS`.
5. **The headless command is built.** `_headless_command()` makes `codex exec --model <model> --sandbox <sandbox> --json -`,
   with the prompt on the standard input and the worktree as the working folder. The sandbox is `read-only` for a run
   that writes nothing, and `workspace-write` when the request asks for the `edit` or `write` tools.
6. **The output is read back.** `read_output()` hands the JSON Lines to [`CodexOutputReader`](output/output.py),
   which reads the last agent message and the tokens (see below).
7. **The version is checked.** The base class's `_version()` runs `codex --version`, the option of `VERSION_OPTION`,
   through a `ToolVersionProbe`, with the time limit of `VERSION_TIMEOUT_S` seconds that `CodexAdapter` sets to 10,
   and returns the first non-empty line, or nothing with a warning. The adapter only sets the two constants, as [`ai/README.md`](../README.md) explains.

### Models and reasoning

The models of the tiers come from the `openai` catalogue, [`openai.yaml`](../../../catalog/data/openai.yaml), and not
from a constant of the adapter ([REQ-T05-10](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)). The strong tier runs on `gpt-5-codex`, the mid tier on
`gpt-5` and the light tier on `gpt-5-codex-mini`, as the table below shows. The catalogue maps the levels `low`,
`medium` and `high` to the same values.

- **The reasoning level** of a request is passed as `-c model_reasoning_effort=<value>`, with the value of the
  catalogue for that level. It is added only when the request sets a level.
- **The turn limit** is not passed: `codex exec` has no option the adapter sets for it, so the turn limit is one
  of the lacks below, and the engine's time limit (`timeout_s`) stands in for the turns.

The values of the levels are the catalogue's, as the owner confirms them.

### Headless run

| Tier | Codex model | Used by |
| --- | --- | --- |
| Strong | `gpt-5-codex` | `planner`, `reviewer`, `efficiency-analyst` |
| Mid | `gpt-5` | `implementer`, `test-writer`, `frontend-implementer`, `integrator`, `ticket-writer`, `explainer` |
| Light | `gpt-5-codex-mini` | `doc-writer`, `scribe`, `verifier`, `runner` |

| Sandbox | When | Writes |
| --- | --- | --- |
| `read-only` | No edit and no write tool in the request | Nothing in the worktree |
| `workspace-write` | The request holds the `edit` or the `write` tool | The worktree only |

### How the output is read

`CodexOutputReader.read()` takes the standard output of `codex exec --json`, one JSON object per line:

1. A non-zero exit code is an unreadable output, and the standard error is never quoted.
2. Each non-blank line must be a JSON object. An event of type `turn.failed` or `error` is a failure.
3. The text is the text of the **last** `item.completed` event whose item is an `agent_message`.
4. If that text is a JSON object, it is the structured result. Otherwise the result is empty.
5. The tokens are the sum of the input and output tokens of every `turn.completed` event, under the key `codex`.

### What Codex lacks

| Capability | Lack | Replacement |
| --- | --- | --- |
| Commands | Codex has no custom commands | Each command is a skill in `.agents/skills/` |
| Structured output | Codex returns text only | A JSON object read from the last agent message |
| Tool limits | Codex cannot limit the tools of one agent | The read-only or workspace-write sandbox, the checks at hand-back and the Git hooks |
| Turn limit | The adapter passes no turn limit to `codex exec` | The engine's time limit, the `timeout_s` of the request, stands in for the turns |

### Every template, file by file

The adapter lists 20 files at the project scope, the only scope. The template ids are `codex-<name>`, and the engine
fills each template with the values of `harness.yaml` (`{{ project.name }}` is the project's name). `_templates()` flags as
repository only the kinds of `ScopeSpec.REPOSITORY_ONLY_KINDS` (rule, hook, CI and skeleton), which here are the hooks and
the rules file. Codex declares no global scope, so nothing is written outside the project.

| Template (in `templates/`) | Kind | Written to | What it holds |
| --- | --- | --- | --- |
| [`AGENTS.md`](templates/AGENTS.md) | Instructions | `AGENTS.md` | The project name as the title, a note that the harness manages the file, and where the Codex settings (`.codex/`) and the skills (`.agents/skills/`) are. The rule block is placed in it by `CodexRuleLayout` |
| [`config.toml`](templates/config.toml) | Permissions | `.codex/config.toml` | `approval_policy = "on-request"`, `sandbox_mode = "workspace-write"` and an empty `[mcp_servers]` table. Written whole, never merged |
| [`hooks.json`](templates/hooks.json) | Hook | `.codex/hooks.json` | `PreToolUse` runs `hscaffold hook guard`, `PostToolUse` runs `hscaffold hook format-edited` |
| [`rules/hscaffold.rules`](templates/rules/hscaffold.rules) | Rule | `.codex/rules/hscaffold.rules` | One `prefix_rule(..., decision = "forbidden")` for each of `git commit`, `git merge`, `git rebase`, `git stash`, `git reset` and `git push` |
| [`agents/<name>.toml`](templates/agents/) (13) | Agent | `.codex/agents/<name>.toml` | `name`, `description`, the `model` of the agent's tier, and a placeholder `developer_instructions` that the harness replaces with the real ones |
| [`skills/board/SKILL.md`](templates/skills/board/SKILL.md) | Skill | `.agents/skills/board/SKILL.md` | A front matter and one sentence: a placeholder to show the ticket board |
| [`skills/release/SKILL.md`](templates/skills/release/SKILL.md) | Skill | `.agents/skills/release/SKILL.md` | A front matter and one sentence: a placeholder to prepare a release |
| [`skills/interview/SKILL.md`](templates/skills/interview/SKILL.md) | Skill | `.agents/skills/interview/SKILL.md` | The requirements interview of the project, one topic after another: one question at a time with two to four options, the recommended one first; without structured questions the options are numbered, `0` for a free answer, with `later`, `not applicable` and `back` accepted; only the person answers; each answer is written at once, with the person's name and the date, to `docs/INTERVIEW.md`; the generation of the specifications is never started |

The 13 agents, with the `model` each template names (the `openai` catalogue gives the same models to the tiers):

| Tier | Model | Agents |
| --- | --- | --- |
| Strong | `gpt-5-codex` | `planner`, `reviewer`, `efficiency-analyst` |
| Mid | `gpt-5` | `implementer`, `test-writer`, `frontend-implementer`, `integrator`, `ticket-writer`, `explainer` |
| Light | `gpt-5-codex-mini` | `doc-writer`, `scribe`, `verifier`, `runner` |

The model names are written in the templates, and the catalogue is read for a headless run: changing a tier in
`openai.yaml` does not rewrite the agent files.

### Classes and methods

| Class | File | Role |
| --- | --- | --- |
| `CodexAdapter` | [`codex.py`](codex.py) | The adapter. Subclasses `AiToolAdapter[CodexOutputReader]`. Its capabilities are the instructions, agents, skills, hooks, permissions, headless mode, tiers and reasoning levels. Its `LACKS` are the commands, the structured output and the tool limits |
| `CodexOutputReader` | [`output/output.py`](output/output.py) | Reads the JSON Lines of `codex exec --json` |
| `CodexRuleLayout` | [`rule/layout.py`](rule/layout.py) | The rules go in `AGENTS.md`, with no size limit and no front matter: a new file is the block alone |

Public methods of `CodexAdapter` beyond those of [`AiToolAdapter`](../README.md): `templates()` returns the 20
`Template`s, in the order of the files, at version `1`; `rule_layout()` returns a new `CodexRuleLayout`. A kind the
adapter has no file for (`command`, `ci`, `skeleton`) raises `SEAdapterKindUnsupported` from `_target_path`.

The headless command is `codex exec --model <model> --sandbox <sandbox> --json`, then `-c model_reasoning_effort=<value>`
when the request sets a level, then `-` so that the prompt is read from the standard input. The turn limit is never
passed (`TURN_ARGUMENTS` is empty), and the version is read with a limit of 10 seconds.

The actions an agent never takes, in `FORBIDDEN_ACTIONS`: `git-commit`, `git-merge`, `git-rebase`, `git-stash`,
`git-reset` and `git-push`.

## 🕸️ Code graph

![graphify graph of the Codex adapter](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/ai/codex
```

## 📁 Structure

```text
src/hscaffold/extension/adapter/ai/codex/
├── .graphify/               # Code graph of this folder, drawn by readmes.py
├── README.md                # This page
├── __init__.py              # Package marker, no code
├── codex.py                 # CodexAdapter: scopes, files, templates, lacks, headless command
├── output/
│   ├── __init__.py          # Package marker, no code
│   └── output.py            # CodexOutputReader: JSON Lines of codex exec into an AgentOutput
├── rule/                    # The layout of the rules, where the tool reads them
│   ├── __init__.py          # Package marker, no code
│   └── layout.py            # CodexRuleLayout: the rules in AGENTS.md, with no size limit
└── templates/
    ├── AGENTS.md            # Instructions of the harness for Codex
    ├── config.toml          # Approval policy, sandbox and MCP servers
    ├── hooks.json           # Guard before a tool runs, format after an edit
    ├── agents/              # One TOML template per agent, thirteen in all
    │   ├── doc-writer.toml          # gpt-5-codex-mini
    │   ├── efficiency-analyst.toml  # gpt-5-codex
    │   ├── explainer.toml           # gpt-5
    │   ├── frontend-implementer.toml # gpt-5
    │   ├── implementer.toml         # gpt-5
    │   ├── integrator.toml          # gpt-5
    │   ├── planner.toml             # gpt-5-codex
    │   ├── reviewer.toml            # gpt-5-codex
    │   ├── runner.toml              # gpt-5-codex-mini
    │   ├── scribe.toml              # gpt-5-codex-mini
    │   ├── test-writer.toml         # gpt-5
    │   ├── ticket-writer.toml       # gpt-5
    │   └── verifier.toml            # gpt-5-codex-mini
    ├── rules/
    │   └── hscaffold.rules  # Forbidden Git prefix rules
    └── skills/
        ├── board/SKILL.md      # Placeholder
        ├── interview/SKILL.md  # The requirements interview
        └── release/SKILL.md    # Placeholder
```

## 🔧 Configuration

The adapter has no configuration file of its own. What it writes into a repository is set by the templates in
`templates/`. Its only scope is the project scope: a request for another scope is refused, with the supported scope
named, as [REQ-T05-06](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
asks. The approval policy and the sandbox of Codex are written in `templates/config.toml`.

## 📖 Related documentation

- [REQ-T05-10, one model catalogue per provider](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), the models of the tiers and their reasoning levels.
- [REQ-T05-07, what a tool lacks](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), the capabilities this adapter reports as lacks.
- [I-T05-01, the adapter interface](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), which every adapter implements.
- [BR-F5-10, each agent kind runs on its tier](../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), the tier of each agent.
- [D43, workflows as provider-neutral data](../../../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), why the tiers are not names of models.

- [REQ-T05-03 Codex](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md),
  the requirement this adapter delivers.
- [REQ-T13-09](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md),
  the surfaces every chosen tool is configured on.
- [I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md),
  the interface this adapter implements, and [I-T01-03](../../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md),
  the registry that finds it.
- [D7](../../../../../../docs/specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md), the AI coding tools of the first release.
- The adapter folder above this one, [`ai/`](../README.md), which holds the other AI coding tool adapters.

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP harness · Apache-2.0</sub></p>
