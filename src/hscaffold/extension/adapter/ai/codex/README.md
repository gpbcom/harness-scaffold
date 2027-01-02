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
  has no folder exception. Its one key-managed file is `.codex/config.toml` (`key_managed_paths()`), a TOML file merged
  key by key with the team's keys, so the team's own Codex settings survive a run. A forbidden push is refused by the prefix rules of `.codex/rules/hscaffold.rules`. The guard
  hook of `.codex/hooks.json` does not exist yet (see the warning above).
- **The rules reach Codex in its own layout.** The rules of the harness are written into `AGENTS.md`, between the hscaffold rules markers, and the file declares no size limit ([BR-F7-04](../../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), [REQ-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    engine[Engine: installation and runs] --> codex[CodexAdapter]
    codex --> base[AiToolAdapter: the interface, and the version, tier and forbidden-action logic it shares]
    codex --> reader[CodexOutputReader]
    codex --> templates[(conf/templates/adapter/ai/codex/)]
    templates --> files[Files written in the repository]
    codex --> catalog[(conf/app.yaml model-catalog.openai: model of each tier and effort setting)]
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
   instruction file, one agent per name of `AGENT_TIERS`, four skills, the configuration, the hooks and the rules, then
   one skill per person command (`_templates()` appends `command_templates()`, from the shared folder
   [`conf/templates/adapter/ai/command/`](../../../../conf/templates/adapter/ai/command/)).
   `_target_path()` turns each kind into its path, so the adapter never writes a file itself.
3. **The templates are read in place.** `templates()` returns the template of each file from the
   [`conf/templates/adapter/ai/codex/`](../../../../conf/templates/adapter/ai/codex/) folder, at version `TEMPLATE_VERSION`.
4. **The model of each tier comes from the catalogue.** `CATALOG_PROVIDER` is `openai`, and the tiers of
   the `openai` entry of [`app.yaml`](../../../../conf/app.yaml) maps the strong, mid and light tiers to a Codex model. The base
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

### Agents and skills from the neutral packs

The agents and the skills are not written by hand for Codex. The neutral agent and skill packs are rendered into its files ([REQ-T05-15](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md), [REQ-T13-10](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)):

- `agent_files()` lists one file per copy of each agent of the pack, and `render_agent()` writes each agent as TOML: the name, the description, the model of the agent's tier (`model_for_tier()`) and the body as `developer_instructions`. It writes no tool list, so the tools of an agent are not written into its file.
- `skill_files()` lists one file per copy of each skill of the pack, and the command skills of [`I-T05-01`](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) come with them.
- `finish_file()` drops the `side-effects` line of each skill and command file's neutral front matter. Codex has no invocation setting in the front matter, so `finish_file()` adds nothing else.
- `files()` adds one policy file, `agents/openai.yaml` beside the `SKILL.md`, for each skill with side effects, so that only the person starts it. The policy is a file of its own: `finish_file()` does not add it.

Codex reads its skills from `.agents/skills/<name>/SKILL.md`, and its agents from the TOML files of `render_agent()`.

```mermaid
flowchart LR
    pack[Neutral agent and skill packs] --> files[agent_files, skill_files and policy files]
    files --> render[render_agent: TOML with the name, the description, the model and the instructions]
    render --> finish[finish_file: side-effects line dropped]
    finish --> out[Codex files at the scope]
    policy[files: agents/openai.yaml for each skill with side effects] --> out
    lacks[lacks: what the tool cannot do] -.-> out
```

What Codex lacks is reported by `lacks()` with what replaces it, never dropped silently ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). The generated files follow the vendor's published practice ([REQ-T13-13](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)).

### Models and reasoning

The models of the tiers come from the `openai` entry of `model-catalog`, in [`app.yaml`](../../../../conf/app.yaml), and not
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
| Strong | `gpt-5-codex` | `planner`, `reviewer`, `efficiency-analyst`, `spec-reviewer` |
| Mid | `gpt-5` | `implementer`, `test-writer`, `frontend-implementer`, `integrator`, `ticket-writer`, `explainer`, `screen-drawer`, `mockup-drawer`, `data-modeller`, `interviewer`, `persona-writer`, `scenario-writer`, `qa-triager`, `convention-analyst` |
| Light | `gpt-5-codex-mini` | `doc-writer`, `scribe`, `verifier`, `runner`, `spec-writer`, `spec-judge` |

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
| Commands | Codex has no custom commands | Each person command is a skill in `.agents/skills/<name>/SKILL.md` |
| Structured output | Codex returns text only | A JSON object read from the last agent message |
| Rate-limit answer | Codex does not tell a rate-limit answer | A rate-limited run ends as a failed run, and no hold is reported from the tool |
| Tool limits | Codex cannot limit the tools of one agent | The read-only or workspace-write sandbox, the checks at hand-back and the Git hooks |
| Turn limit | The adapter passes no turn limit to `codex exec` | The engine's time limit, the `timeout_s` of the request, stands in for the turns |

### Hook mapping

[`CodexHookMapping`](hook/mapping.py) gives the Codex event of each hook that Codex can run, and the replacement of each
hook it lacks ([I-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md),
[REQ-T13-01](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).
The shared base class [`HookMapping`](../hook.py) reads each event and writes each answer.

| Hook | Event | Matcher | Written in [`hooks.json`](../../../../conf/templates/adapter/ai/codex/hooks.json) |
| --- | --- | --- | --- |
| `guard-git` | `PreToolUse` | none, so it comes for every tool | `hscaffold hook guard-git --tool codex` |
| `guard-confirm` | `PreToolUse` | none, so it comes for every tool | `hscaffold hook guard-confirm --tool codex`, which refuses an agent's `--yes` on a command of `hscaffold` ([REQ-T08-07]((../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md))) |
| `format-edited` | `PostToolUse` | none | `hscaffold hook format-edited --tool codex` |

`SHELL_EVENTS_ONLY` is `False`: the `PreToolUse` event of Codex has no matcher, so `guard-git` and `guard-confirm` also see the tools that
are no shell.

Codex has no fail-closed form, so a guard hook that fails or times out lets its action through. `fail_closed_lack()`
reports that lack for the hooks capability and logs it at `WARNING`; it is kept apart from `hook_lacks()`.

The hooks Codex lacks, each with its replacement ([REQ-T05-07](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)):

| Hook or line | Replacement | Lack |
| --- | --- | --- |
| `guard-ownership` | The integration refuses a patch outside the task's files (BR-F5-03) | No event before a file is written |
| `guard-role` | The limits of the role are passed on the command line where Codex allows it | No event tells which role calls a tool |
| `check-touched` | The orchestrator runs the checks at hand-back | No event when an agent stops |
| `sync-branches` | The person prunes the branches by command | No event at the start of a session |
| Status line | The person runs `hscaffold status-line` | Codex has no status line, so none is shown |

- **Refusal.** The base class answers a refusal with exit code `2` (`REFUSAL_CODE`), and the messages of the decision go
  to the standard error, one per line. An allowed call exits with `0` and writes nothing.
- **Time limits.** `hooks.json` writes no time limit for any hook, so none is set by the harness.
- **CI.** The adapter writes no CI settings file. Its agents in CI get no hook for the role, the replacement of
  `guard-role` above being the only limit on the role.

### Every template, file by file

The adapter lists 21 files at the project scope, the only scope. The template ids are `codex-<name>`, and the engine
fills each template with the values of `harness.yaml` (`{{ project.name }}` is the project's name). `_templates()` flags as
repository only the kinds of `ScopeSpec.REPOSITORY_ONLY_KINDS` (rule, hook, CI and skeleton), which here are the hooks and
the rules file. Codex declares no global scope, so nothing is written outside the project.

| Template (in `conf/templates/adapter/ai/codex/`) | Kind | Written to | What it holds |
| --- | --- | --- | --- |
| [`AGENTS.md`](../../../../conf/templates/adapter/ai/codex/AGENTS.md) | Instructions | `AGENTS.md` | The project name as the title, a note that the harness manages the file, and where the Codex settings (`.codex/`) and the skills (`.agents/skills/`) are. The rule block is placed in it by `CodexRuleLayout` |
| [`config.toml`](../../../../conf/templates/adapter/ai/codex/config.toml) | Permissions | `.codex/config.toml` | `approval_policy = "on-request"`, `sandbox_mode = "workspace-write"` and an empty `[mcp_servers]` table. Key-managed: the harness's keys are merged into the file, and the team's other keys are kept |
| [`hooks.json`](../../../../conf/templates/adapter/ai/codex/hooks.json) | Hook | `.codex/hooks.json` | `PreToolUse` runs `hscaffold hook guard-git --tool codex` then `hscaffold hook guard-confirm --tool codex`, `PostToolUse` runs `hscaffold hook format-edited --tool codex` |
| [`rules/hscaffold.rules`](../../../../conf/templates/adapter/ai/codex/rules/hscaffold.rules) | Rule | `.codex/rules/hscaffold.rules` | One `prefix_rule(..., decision = "forbidden")` for each of `git commit`, `git merge`, `git rebase`, `git stash`, `git reset` and `git push` |
| [`agents/<name>.toml`](../../../../conf/templates/adapter/ai/codex/agents/) (13) | Agent | `.codex/agents/<name>.toml` | `name`, `description`, the `model` of the agent's tier, and a placeholder `developer_instructions` that the harness replaces with the real ones |
| [`skills/board/SKILL.md`](../../../../conf/templates/adapter/ai/codex/skills/board/SKILL.md) | Skill | `.agents/skills/board/SKILL.md` | A front matter and one sentence: a placeholder to show the ticket board |
| [`skills/release/SKILL.md`](../../../../conf/templates/adapter/ai/codex/skills/release/SKILL.md) | Skill | `.agents/skills/release/SKILL.md` | A front matter and one sentence: a placeholder to prepare a release |
| [`skills/interview/SKILL.md`](../../../../conf/templates/adapter/ai/codex/skills/interview/SKILL.md) | Skill | `.agents/skills/interview/SKILL.md` | The requirements interview of the project, one topic after another: one question at a time with two to four options, the recommended one first; without structured questions the options are numbered, `0` for a free answer, with `later`, `not applicable` and `back` accepted; only the person answers; each answer is written at once, with the person's name and the date, to `docs/INTERVIEW.md`; the generation of the specifications is never started |
| [`skills/rule-add/SKILL.md`](../../../../conf/templates/adapter/ai/codex/skills/rule-add/SKILL.md) | Skill | `.agents/skills/rule-add/SKILL.md` | The front matter, and the steps that add a rule from the chat: the draft is proved with `hscaffold rule add` on a broken and a clean example, and the person approves it before `hscaffold upgrade` renders it for each tool |
| [`command/<name>.md`](../../../../conf/templates/adapter/ai/command/) (14, shared) | Skill | `.agents/skills/<name>/SKILL.md` | The person command's skill: its front matter, and the one command line `hscaffold <words> <arguments>` it runs, with the arguments passed through and the output shown in the chat ([REQ-T13-10](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)) |

The 13 agents, with the `model` each template names (the `openai` catalogue gives the same models to the tiers):

| Tier | Model | Agents |
| --- | --- | --- |
| Strong | `gpt-5-codex` | `planner`, `reviewer`, `efficiency-analyst` |
| Mid | `gpt-5` | `implementer`, `test-writer`, `frontend-implementer`, `integrator`, `ticket-writer`, `explainer` |
| Light | `gpt-5-codex-mini` | `doc-writer`, `scribe`, `verifier`, `runner` |

The tiers of the agent kinds come from the `agent-kinds` section of [`app.yaml`](../../../../conf/app.yaml), which names the tier of each kind. A headless run takes its kind's tier from there, but no agent definition is rendered for the other 11 kinds: the engine starts them headless with their brief ([REQ-T06-21](../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)).

The model names are written in the templates, and the catalogue is read for a headless run: changing a tier in
The `openai` entry does not rewrite the agent files.

### Reading the instruction files

`CodexInstructionReader` is the codex member of the reading of instruction files, the common interface of
[REQ-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md) (one interface for every AI coding tool), specified by [I-T05-01](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) and used by the
extraction of [UC-F2-02](../../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md). It overrides `instruction_reader()` of the adapter, which gives a new reader, and it
reads `AGENTS.md` at the project root and every Markdown file of `.codex/`.

Codex reads its rules from `AGENTS.md` and the Markdown of `.codex/`. It follows no include, so the reader takes each file as it is written, with no `@path` line expanded. Its base, [`core/instruction/`](../../../../core/instruction/README.md), does the expansion, the sorting and the reading, so this class only names the files and the include pattern.

```mermaid
flowchart LR
    A[AGENTS.md] --> D[CodexInstructionReader]
    C[.codex/ Markdown] --> D
    D -->|no include followed| E[rules of the project]
    F[.codex/config.toml, hooks.json] --> G[CodexSettingReader]
    G --> H[hook commands]
```

The reader's `setting_reader()` gives a `CodexSettingReader`, which reads `.codex/config.toml` and `.codex/hooks.json`. Codex writes no list of denied actions, so the reader takes the hook commands at `hooks.*[].command` only.

### Rule size

The `AGENTS.md` of Codex has a session cap of `SESSION_CAP_BYTES`, 32,768 bytes: the most Codex loads at a session
start, from its `project_doc_max_bytes` ([REQ-T13-13](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)).
The value is proposed until it is checked against the vendor's page. The layout's `BYTES_MAX` is none, so the rules
are never cut to the cap: the budget refuses instead. `INSTRUCTION_LINES_MAX` is none too.

### Classes and methods

| Class | File | Role |
| --- | --- | --- |
| `CodexAdapter` | [`codex.py`](codex.py) | The adapter. Subclasses `AiToolAdapter[CodexOutputReader]`. Its capabilities are the instructions, agents, skills, hooks, permissions, headless mode, tiers and reasoning levels. Its `LACKS` are the commands, the structured output, the tool limits and the rate-limit answer |
| `CodexOutputReader` | [`output/output.py`](output/output.py) | Reads the JSON Lines of `codex exec --json` |
| `CodexRuleLayout` | [`rule/layout.py`](rule/layout.py) | The rules go in `AGENTS.md`, with no size limit and no front matter: a new file is the block alone |
| `CodexSettingReader` | [`instruction/setting.py`](instruction/setting.py) | Reads `.codex/config.toml` and `.codex/hooks.json`: no list of denied actions, and the hook commands at `hooks.*[].command` |

Public methods of `CodexAdapter` beyond those of [`AiToolAdapter`](../README.md): `templates()` returns the 20
`Template`s, in the order of the files, at version `1`; `rule_layout()` returns a new `CodexRuleLayout`. A kind the
adapter has no file for (`command`, `ci`, `skeleton`) raises `SEAdapterKindUnsupported` from `_target_path`.

The headless command is `codex exec --model <model> --sandbox <sandbox> --json`, then `-c model_reasoning_effort=<value>`
when the request sets a level, then `-` so that the prompt is read from the standard input. The turn limit is never
passed (`TURN_ARGUMENTS` is empty), and the version is read with a limit of 10 seconds.

The actions an agent never takes, in `FORBIDDEN_ACTIONS`: `git-commit`, `git-merge`, `git-rebase`, `git-stash`,
`git-reset` and `git-push`.

Codex's agents and skills are written by its own `render_agent()` (TOML) and `files()` (the policy files), on top of the base class of `tool.py`.

### The desktop capabilities

Codex's desktop profile, returned by `desktop_profile()` of `codex.py`, gives the plugin manifest `plugin.json`, the
marketplace file `.claude-plugin/marketplace.json`, and the MCP servers under `mcp_servers` in its `config.toml`. It
records as unknown whether the ChatGPT desktop app reads the project's `.codex/` folder, because the vendor does not
document it.

Three desktop capabilities are lacks, from its `DESKTOP_LACKS`: the notification, the scheduled run and the
conversation. The notification lack is the default hook one: Codex has no event that the mapping wires to
`hscaffold hook notify`, so the progress report and the engine's sinks replace it. For the notification, the person
may add a line to their own `~/.codex/config.toml`:

```toml
notify = ["hscaffold", "hook", "notify", "--tool", "codex"]
```

This line is the `NOTIFY_LINE` constant of `codex.py`. The engine never writes it ([REQ-T13-04](../../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)):
it is only printed for the person, who decides whether to add it. The scheduled run and the conversation are lacks with
their replacements, and `lacks()` reports the three, with the other lacks of Codex
([REQ-T05-13](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md)).

```mermaid
flowchart LR
    profile[desktop_profile of Codex] --> plugin[plugin bundle: present]
    profile --> mcp[MCP client: present]
    profile --> notify[notify: lack, NOTIFY_LINE printed]
    profile --> scheduled[scheduled run: lack]
    profile --> conversation[conversation: lack]
```

### The scheduler and its steps

Codex's profile names the scheduler `ChatGPT desktop app scheduled tasks`, so `rendered_commands()` keeps
`board-schedule` for this tool. Its steps, from `SCHEDULER_STEPS` of `codex.py`, are the ones the skill shows the
person: ask a ChatGPT or Codex chat to create the task or update it later, choose to run it in the project directory
rather than an isolated worktree, and do not look for it in the Codex command line, which has no Scheduled management
interface. The scheduled run stays a lack, with `board-schedule` as its replacement, as for Claude Code.

```mermaid
flowchart LR
    codex[Codex] --> scheduler[ChatGPT desktop app scheduled tasks]
    scheduler --> steps[three steps of the chat]
    codex --> lack[scheduled run: lack]
    lack --> replace[board-schedule replaces it]
```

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
├── instruction/             # The reader of the instruction files of Codex: AGENTS.md and .codex/, with no include
│   ├── __init__.py          # Package marker, no code
│   ├── reader.py            # CodexInstructionReader: reads the Markdown files, follows no include
│   └── setting.py          # CodexSettingReader: the hook commands of .codex/hooks.json, and the settings file
├── output/
│   ├── __init__.py          # Package marker, no code
│   └── output.py            # CodexOutputReader: JSON Lines of codex exec into an AgentOutput
└── rule/                    # The layout of the rules, where the tool reads them
    ├── __init__.py          # Package marker, no code
    └── layout.py            # CodexRuleLayout: the rules in AGENTS.md, with no size limit
```

## 🔧 Configuration

The adapter has no configuration file of its own. What it writes into a repository is set by the templates in
`conf/templates/adapter/ai/codex/`. Its only scope is the project scope: a request for another scope is refused, with the supported scope
named, as [REQ-T05-06](../../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
asks. The approval policy and the sandbox of Codex are set in `config.toml`, which is merged key by key rather than written whole.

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
