<p align="center">
  <h1 align="center">🛰️ <code>antigravity/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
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
> **Status:** the adapter is **Proposed**, pending [Q14](../../../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md),
> which asks whether it is added beside Gemini CLI. Its code is written by T1.12 and registered under
> `hscaffold.ai_tools` as `antigravity` in [`pyproject.toml`](../../../../../../pyproject.toml), checked by the contract suite.

> [!WARNING]
> **Hooks that do not exist yet.** The engine's hook catalogue (`HookName`) holds only `check-touched` and `format-edited`. `.agents/hooks.json` calls `hscaffold hook guard` before every tool, a name that is not in the catalogue of REQ-T13-01 either (the guard of that catalogue is `guard-git`), so it exits with code `2` on a generated project. Its `format-edited` hook works. `hscaffold hook <name>` with any other name exits with code `2` (checked: `hscaffold hook guard-git` prints that the name is not one of `check-touched` and `format-edited`). The file is written, but its guard cannot run. The missing hooks are built by T3.13 ([REQ-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [roadmap](../../../../../../docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)).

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

It delivers [REQ-T05-08, Antigravity CLI](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md),
which implements the interface [I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
and is found through the registry of [I-T01-03](../../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).
The use case [UC-F3-03](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)
installs its files, and the scopes are decided by [D24](../../../../../../docs/specs/06-decisions/product/d24-project-or-global-scope.md).

## 💼 Business logic

A team that chooses Antigravity CLI gets the same harness as the other tools, with its limits named.

- **Two scopes** ([REQ-T05-06](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)).
  The project scope writes `AGENTS.md` and the `.agents/` folder in the repository. The global scope writes the user's
  shared files in `~/.gemini/config/`, and never in `~/.gemini/`.
- **What belongs to one repository stays there** ([BR-F3-05](../../../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
  The rules, `rules.json`, the hooks and `mcp_config.json` are written at project scope only, because each names this
  repository's paths and commands.
- **Every surface is configured** ([REQ-T13-09](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).
  Each file of the table below is listed in the project's manifest, so no chosen tool is left half configured.
- **A lack is reported, never dropped** ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
  Antigravity CLI has no commands folder, no project permissions file, no structured output, no tool list for one run,
  and no setting for a reasoning level and no turn limit.
  Each lack names its replacement, listed under [How it works](#️-how-it-works).
- **A broken run is a failed run.** A headless run whose output is lost, for example when it is piped, is reported as
  failed, never as done.
- **The user's settings are not the adapter's.** `~/.gemini/antigravity-cli/settings.json` holds the user's own choices,
  so the adapter does not write it today: `USER_SETTINGS_PATH` is declared only to say it is never a target, and the code comment says another task merges it key by key. [REQ-T05-08](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md), criterion 3, asks for the harness's own keys in the user's settings at global scope, which is not built. Its one key-managed file is `.agents/mcp_config.json` (`key_managed_paths()`), a JSON file merged key by key with the team's keys, and it owns the
  `.agents/` folder at project scope (`tool_folders()`) with no folder exception.

### The files written at each scope

| File | Project scope | Global scope |
| --- | --- | --- |
| `AGENTS.md` | Yes, at the root of the repository | Yes, as `~/.gemini/config/AGENTS.md` |
| `.agents/rules/hscaffold.md` and `.agents/rules.json` | Yes, repository only | No |
| `.agents/agents/planner.md` and `implementer.md` | Yes | Yes, as `~/.gemini/config/agents/` |
| `.agents/skills/hscaffold`, `ticket-plan`, `ticket-run` and `rule-add` (`SKILL.md`) | Yes | Yes, as `~/.gemini/config/skills/` |
| `.agents/hooks.json` | Yes, repository only | No |
| `.agents/mcp_config.json` | Yes, repository only | No |

## ⚙️ How it works

```mermaid
flowchart LR
    engine[Engine] --> adapter[AntigravityAdapter]
    adapter --> scopes{Scope}
    scopes -->|project| project[AGENTS.md and .agents/]
    scopes -->|global| global[~/.gemini/config/]
    adapter --> templates[(conf/templates/adapter/ai/antigravity/ and app.yaml)]
    adapter --> headless[agy -p --output-format json]
    headless --> reader[AntigravityOutputReader]
    reader --> output[AgentOutput]
    adapter --> lacks[lacks and ci_lacks]
```

1. **Declare the scopes.** `scopes()` in [`antigravity.py`](antigravity.py) returns the project scope
   at `.`, with every kind of `PROJECT_KINDS`, and the global scope at `~/.gemini/config`, with the instructions, the
   agents and the skills (`GLOBAL_KINDS`).
2. **Name each file.** The base class's `_files()` lists one `FileSpec` per row of `TEMPLATES`, with its kind, its path and its template id.
   `_target_path()` gives the path: `.agents/` below the project for the agents and
   skills, and nothing below the global root. The instructions are `AGENTS.md` at both scopes, and the rules index,
   the hooks and the MCP file are always `.agents/rules.json`, `.agents/hooks.json` and `.agents/mcp_config.json`. The adapter has no
   `templates()` method: the upgrade renderer ([`render.py`](../../../../module/lifecycle/upgrade/render/render.py)) reads
   the catalogue `adapter.ai.antigravity.templates` of [`app.yaml`](../../../../conf/app.yaml) to find the file of each id.
3. **Build the headless command.** `_headless_command()` returns `agy -p <prompt> --model <tier model>
   --output-format json`, run in the request's worktree with no tool option. The tier models are `TIER_MODELS`:
   `gemini-2.5-pro`, `gemini-2.5-flash` and `gemini-2.5-flash-lite`.
4. **Read the output.** `read_output()` hands the run to [`output/output.py`](output/output.py), a [`JsonEnvelopeReader`](../envelope.py) like the reader of the other Gemini-family tool. An exit
   code other than zero, an empty output, an output that is not a JSON object, an error in the envelope or no text
   response raises `SEAdapterOutputUnreadable` with the advice to run the agent again.
5. **Name the lacks.** `lacks()` lists seven lacks, each with its replacement: the five rows of `LACKS`, then the two
   that the base class adds (the reasoning levels and the turn limit):

   | Lack | Replacement |
   | --- | --- |
   | Commands | The commands are installed as skills in `.agents/skills/`. |
   | Permissions | The guards are hooks in `.agents/hooks.json` that refuse through their JSON answer, and the guard hook does not exist yet (see the warning above). |
   | Structured output | The orchestrator reads the JSON envelope and parses the answer text as the result. |
   | Tool limits | Each agent lists its tools, and the hand-back checks catch a change an agent was not allowed to make. |
   | Rate-limit answer | A rate-limited run ends as a failed run, and no hold is reported from the tool. |
   | Reasoning levels | The tier's model alone, with the provider's default reasoning. |
   | Turn limit | The engine's time limit, the `timeout_s` of the request, stands in for the turns. |

   `ci_lacks()` adds one lack for CI: Antigravity CLI has no documented sign-in for CI, so no agent of this tool is
   started there, and the pipeline runs its checks without it.
6. **Check the rule front matter.** [`rule/check.py`](rule/check.py) holds `AntigravityRuleCheck`. It reads
   each file of `.agents/rules/` and names, as a warning, any file whose front matter Antigravity CLI would drop
   silently: a front matter that is not closed, not valid YAML, not a mapping, or that holds a key the tool does not
   read (REQ-T05-08, acceptance criterion 2). The adapter does not call it: no code of `src/` does yet, and only the
   tests run it. `ACCEPTED_KEYS` is empty, so a front matter with any key is named.

### Agents and skills from the neutral packs

The agents and the skills are not written by hand for Antigravity CLI. The neutral agent and skill packs are rendered into its files ([REQ-T05-15](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [REQ-T13-10](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)):

- `agent_files()` lists one file per copy of each agent of the pack, and `render_agent()` writes each agent as Markdown with a YAML front matter: the name, the description, the model of the agent's tier from its own `TIER_MODELS`, and the tool names of its generic tools (`agent_tools()`) as a YAML list, where the base class joins them into one string.
- `skill_files()` lists one file per copy of each skill of the pack, and the command skills of [`I-T05-01`](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) come with them.
- `finish_file()` drops the `side-effects` line of each skill and command file. Antigravity CLI has no setting that leaves a skill to the person, so a skill with side effects gets none, and the base class reports that lack.

```mermaid
flowchart LR
    pack[Neutral agent and skill packs] --> files[agent_files and skill_files]
    files --> render[render_agent: the tools as a YAML list]
    render --> finish[finish_file: side-effects line dropped]
    finish --> out[Antigravity CLI files at the scope]
    lacks[lacks: what the tool cannot do] -.-> out
```

What Antigravity CLI lacks is reported by `lacks()` with what replaces it, never dropped silently ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). The generated files follow the vendor's published practice ([REQ-T13-13](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)).

### Every template, file by file

The catalogue `adapter.ai.antigravity.templates` of [`app.yaml`](../../../../conf/app.yaml) holds the 11 rows of `TEMPLATES`, with the ids `antigravity-<name>`. The
engine fills each template with the values of `harness.yaml` (`{{ project.name }}` is the project's name). The global
root is `~/.gemini/config`, and a path with no `.agents/` prefix is written straight under it.

| Template (in `conf/templates/adapter/ai/antigravity/`) | Kind | Project scope | Global scope | What it holds |
| --- | --- | --- | --- | --- |
| [`AGENTS.md`](../../../../conf/templates/adapter/ai/antigravity/AGENTS.md) | Instructions | `AGENTS.md` | `~/.gemini/config/AGENTS.md` | Generic instructions for every Antigravity CLI session: read a file before changing it, keep changes small, never commit, merge, rebase, stash, reset or push, call `hscaffold` for what the harness manages, and where the rules (`.agents/rules/`) and agents (`.agents/agents/`) are |
| [`rules/hscaffold.md`](../../../../conf/templates/adapter/ai/antigravity/rules/hscaffold.md) | Rule | `.agents/rules/hscaffold.md`, repository only | Not written | A title with the project name, a note that Harness-Scaffold manages the repository, four rules (read before changing, never commit or push, call `hscaffold`, change the template and not the generated file) |
| [`rules.json`](../../../../conf/templates/adapter/ai/antigravity/rules.json) | Rule | `.agents/rules.json`, repository only | Not written | The index of the rules: `{"rules": ["rules/hscaffold.md"]}` |
| [`agents/planner.md`](../../../../conf/templates/adapter/ai/antigravity/agents/planner.md) | Agent | `.agents/agents/planner.md` | `~/.gemini/config/agents/planner.md` | Model `gemini-2.5-pro`, read and search tools. Reads the ticket and the files it touches and writes its plan as a task graph, changing no file |
| [`agents/implementer.md`](../../../../conf/templates/adapter/ai/antigravity/agents/implementer.md) | Agent | `.agents/agents/implementer.md` | `~/.gemini/config/agents/implementer.md` | Model `gemini-2.5-flash`, every tool. Does one task, changes only the files it lists, runs its check until it passes, never commits or pushes |
| [`skills/hscaffold/SKILL.md`](../../../../conf/templates/adapter/ai/antigravity/skills/hscaffold/SKILL.md) | Skill | `.agents/skills/hscaffold/SKILL.md` | `~/.gemini/config/skills/hscaffold/SKILL.md` | Run `hscaffold --help`, call the command the work needs, report its output as it is |
| [`skills/ticket-plan/SKILL.md`](../../../../conf/templates/adapter/ai/antigravity/skills/ticket-plan/SKILL.md) | Skill | `.agents/skills/ticket-plan/SKILL.md` | `~/.gemini/config/skills/ticket-plan/SKILL.md` | In place of a plan command: find the `hscaffold` command that plans a ticket, call it, report the plan, stop for approval |
| [`skills/ticket-run/SKILL.md`](../../../../conf/templates/adapter/ai/antigravity/skills/ticket-run/SKILL.md) | Skill | `.agents/skills/ticket-run/SKILL.md` | `~/.gemini/config/skills/ticket-run/SKILL.md` | In place of a run command: find the command that runs a ticket, call it for the approved ticket, report its result, stop for the code review |
| [`skills/rule-add/SKILL.md`](../../../../conf/templates/adapter/ai/antigravity/skills/rule-add/SKILL.md) | Skill | `.agents/skills/rule-add/SKILL.md` | `~/.gemini/config/skills/rule-add/SKILL.md` | The front matter, and the steps that add a rule from the chat: the draft is proved with `hscaffold rule add` on a broken and a clean example, and the person approves it before `hscaffold upgrade` renders it for each tool |
| [`hooks.json`](../../../../conf/templates/adapter/ai/antigravity/hooks.json) | Hook | `.agents/hooks.json`, repository only | Not written | `BeforeTool` on every tool runs `hscaffold hook guard`; `AfterTool` on `write_file\|replace` runs `hscaffold hook format-edited` |
| [`mcp-config.json`](../../../../conf/templates/adapter/ai/antigravity/mcp-config.json) | Skeleton | `.agents/mcp_config.json`, repository only | Not written | `{"mcpServers": {}}`: no MCP server yet. The template is named with a hyphen and the file with an underscore |

### Reading the instruction files

`AntigravityInstructionReader` reads the Markdown instruction files of the tool, `AGENTS.md` at both scopes, and follows no include. It overrides `instruction_reader()` of the adapter, which therefore gives a reader and no longer `None` ([UC-F2-02](../../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), [REQ-T13-09](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).

```mermaid
flowchart LR
    A[AGENTS.md] --> D[AntigravityInstructionReader]
    D --> E[rules of the project]
    F[.agents/hooks.json] --> G[AntigravitySettingReader]
    G --> H[hook commands]
```

The reader's `setting_reader()` gives an `AntigravitySettingReader`, which reads `.agents/hooks.json`: it has no list of denied actions, and the hook commands at `hooks.*[].hooks[].command`.

### Classes and methods

| Class | File | Role |
| --- | --- | --- |
| `AntigravityAdapter` | [`antigravity.py`](antigravity.py) | The adapter. Subclasses `AiToolAdapter[AntigravityOutputReader]`. Capabilities: instructions, agents, skills, hooks, headless mode and tiers. It has no catalogue, so `TIER_MODELS` holds the models. It sets the five `LACKS` and the one `CI_LACKS`, and reads its version with a limit of 10 seconds. It declares `USER_SETTINGS_PATH` (`~/.gemini/antigravity-cli/settings.json`) only to say it is never a target |
| `AntigravityOutputReader` | [`output/output.py`](output/output.py) | A `JsonEnvelopeReader` that only names its tool |
| `AntigravityRuleCheck` | [`rule/check.py`](rule/check.py) | `unread_rules(root)` lists, sorted and as POSIX paths, the `*.md` files below `<root>/.agents/rules` whose front matter would be dropped, and logs each as a warning. A file with no front matter, or an empty one, is fine. A file that cannot be read is listed too |
| `AntigravitySettingReader` | [`instruction/setting.py`](instruction/setting.py) | Reads `.agents/hooks.json`: no list of denied actions, and the hook commands at `hooks.*[].hooks[].command` |

The adapter has no `rule_layout()`: the base class returns `None`, since the rules are a template file and an index, not
a block placed in an existing file. The actions an agent never takes, in `FORBIDDEN_ACTIONS`, are `git commit`,
`git merge`, `git rebase`, `git stash`, `git reset` and `git push`. The tool names `TOOL_NAMES` maps to are the same as
Gemini CLI's, but the headless command passes none of them.

### Registration and contract

The adapter is registered in [`pyproject.toml`](../../../../../../pyproject.toml) under the `hscaffold.ai_tools` entry
point as `antigravity`. The contract suite of I-T05-01 then runs against it, with a stand-in `agy` executable, a
temporary project and a temporary home folder.

Antigravity CLI has no catalogue, so its tier models are its own `TIER_MODELS`, and its agents and skills are written from the same neutral packs.

## 🕸️ Code graph

![graphify graph of the Antigravity CLI adapter](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out. Each node is a module, a class, a function or a method, and each colour a community of code that works together.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/ai/antigravity
```

## 📁 Structure

```text
src/hscaffold/extension/adapter/ai/antigravity/
├── .graphify/            # The code graph of this folder, drawn by readmes.py
├── README.md             # This page
├── __init__.py           # Package marker, no code
├── antigravity.py        # AntigravityAdapter: scopes, files, headless command, lacks
├── instruction/          # The reader of the instruction files of Antigravity CLI: AGENTS.md, with no include
│   ├── __init__.py       # Package marker, no code
│   ├── reader.py         # AntigravityInstructionReader: reads the Markdown files, follows no include
│   └── setting.py        # AntigravitySettingReader: the hook commands of .agents/hooks.json
├── output/               # The reader of the JSON envelope of agy -p
│   ├── __init__.py       # Package marker, no code
│   └── output.py         # AntigravityOutputReader: the output into an AgentOutput
└── rule/                 # The front matter check of the rule files
    ├── __init__.py       # Package marker, no code
    └── check.py          # AntigravityRuleCheck: names the rules that lose their front matter
```

## 📖 Related documentation

- [`../README.md`](../README.md): the AI coding tool adapters this one belongs to, and the base class it extends.
- [`../../../managed/README.md`](../../../../engine/managed/README.md): the templates and the generation that write the files.
- [REQ-T05-08, Antigravity CLI](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md),
  the specification this adapter delivers, and [Q14](../../../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md),
  which decides its status.
