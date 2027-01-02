# Configuration

The configuration of a project is one file, `harness.yaml`. The engine validates it against the `HarnessConfig` model
and refuses a file that breaks one of its rules, with a message that says what to change. This page gives a complete example, then what each top-level key holds, its default and the model that reads
it. The specification is [REQ-T11-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md),
criterion 1.

## Example

The block below is a complete `harness.yaml` of a Python project hosted on GitHub. It loads with `yaml.safe_load` and
validates with `HarnessConfig.model_validate`.

```yaml
project:
  name: harness-scaffold
  description: The generic engine of the ticket harness.
languages:
  - python
git:
  host: github
  main-branch: main
  development-branch: develop
  repository: gpbcom/harness-scaffold
  automerge-label: automerge
project-management:
  tool: github-projects
  project: Harness-Scaffold roadmap
  columns:
    backlog: Backlog
    ready: Ready
    planned: Planned
    running: Running
    in-review: In review
    done: Done
ai-tools:
  - id: claude-code
    scope: project
modules:
  tickets: true
  specs: true
  board: true
  rules: true
  qa: false
board:
  close-done: true
telemetry: false
```

## Top-level keys

The model is `HarnessConfig` in
[`hscaffold.model.core.config.harness.config.config`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/harness/config/config.py).
Its keys are the sections below. Five are required, and the others are absent or take a default when the file does not
write them. Each section model is a `HarnessSection`, so its own docstring lists its attributes.

### `project`

Holds the project's name and an optional one-line description. It is required. The model is `ProjectConfig`, in
[`project/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/project/config.py).
`name` is required, and `description` defaults to none.

### `languages`

Lists the language packs the project uses, as bare ids such as `python`, or as mappings with an `id`. It is required,
but may be an empty list. Each id may appear once. The model is `LanguageConfig`, in
[`language/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/language/config.py),
whose optional `toolchain` and `commands` default to none. Its commands are the `install`, `format`, `lint`,
`typecheck` and `test` of `LanguageCommand`.

### `git`

Holds the repository host and its branches. It is required, and its `host` is required too. The model is `GitConfig`, in
[`git/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/git/config.py).
Its values are:

- `host`: one of `github`, `gitlab`, `bitbucket` or `plain`, from `GitHost`. It is required.
- `main-branch`: the branch that holds the releases. The default is `main`.
- `development-branch`: the branch that integrates the work. The default is `develop`. It must differ from the main
  branch.
- `site`, `repository` and `automerge-label`: the address of a self-hosted instance, the repository on the host and the
  label that asks the host to merge a pull request once its checks pass. Each defaults to none.
- `test-shards` (Proposed key, [REQ-T03-10](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md),
  [D67](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md),
  [D47](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)):
  a whole number of at least 1, refused with `SEGitConfigInvalidTestShards` otherwise. The default is 1. Leaving it out
  or setting 1 gives today's pipeline byte for byte, and a written `harness.yaml` leaves the key out while it is 1. Above
  1, the test step of each language pack runs in that number of parallel jobs, a check compares what the shards ran with
  the whole suite, and the automerge gate waits for every shard and the check. The key waits for the owner's
  confirmation before it is final.

### `project-management`

Names the project management tool. It is required, and its `tool` is required too. The model is
`ProjectManagementConfig`, in
[`pm/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/pm/config.py).
`tool` is one of the values of `ProjectManagementTool`, from `github-projects` to `none`. `site` and `project`, the
address of the tool and the name of the project in it, default to none.

`columns` is an optional section that maps each ticket state to the column of the tool that shows it. Its keys are
`backlog`, `ready`, `planned`, `running`, `in-review` and `done`, and each value is a non-empty column name. The
defaults are `Backlog`, `Ready`, `Planned`, `Running`, `In review` and `Done`, used when the section is absent or a key
is not written. Two states may share one column, and a key that names no state is refused. The model is
`ProjectManagementColumnsConfig`, in
[`pm/column/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/pm/column/config.py).

### `ai-tools`

Lists the AI coding tools the engine sets up, each as a mapping with an `id` and a `scope`. It is required, but may be
an empty list, and each id may appear once. The model is `AiToolConfig`, in
[`ai/tool/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/ai/tool/config.py).
`id` is one of the values of `AiToolId`, and `scope` is `project` or `global`, from `AiToolScope`. Both are required.

### `modules`

Switches the modules of the engine on or off. It defaults to every module on except the QA module. The model is
`ModulesConfig`, in
[`module/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/module/config.py).
Its keys are:

- `tickets`, `specs`, `board` and `rules`: each defaults to `true`.
- `qa`: defaults to `false`.

### `board`

Holds the settings of the board, the tool's view of the tickets. It is absent unless the file writes it, and the model is
`BoardConfig`, in
[`board/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/board/config.py).
Its keys are:

- `close-done`: whether the items of what is done are closed on the tool, `true` by default. It must be `true` or
  `false` ([UC-F6-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)).
- `watch`: the settings of the watch of the open pull requests, absent unless the file writes it. Its model is
  `BoardWatchConfig`, in
  [`board/watch/watch.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/board/watch/watch.py).
  Its keys are:
  - `review-bots`: the logins of the review bots whose comments the watch reads, none by default. Each login is
    written once, whatever its case.
  - `max-comments`: the most comments of one pull request the watch classifies, `5` by default, at most `10`.
  - `max-files`: the most files a fix may change, `2` by default, at most `5`. The fix is checked against it by T9.33.
  - `max-lines`: the most lines a fix may change, `20` by default, at most `50`. The fix is checked against it by T9.33.

  Only the comments of the team's people are acted on, and a comment is simple only when it asks for one change
  ([BR-F6-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md)).
  The watch that reads them is specified by
  [E-F6-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-04-pull-request-watch.md).

  | Key | Default | Bounds |
  | --- | --- | --- |
  | `review-bots` | none, an empty list | Logins, none empty, each once |
  | `max-comments` | `5` | From 1 to 10 |
  | `max-files` | `2` | From 1 to 5 |
  | `max-lines` | `20` | From 1 to 50 |

### `rules`

Holds the settings of the rules module: where the index, the pages and the enforcement registry are, the prefix of a
rule id, the most lines of a statement in the index, what the hooks do, and the budget of bytes the rules may load. It
is absent unless the file writes it, and then the model is `RulesConfig`, in
[`rule/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/rule/config.py).
Its defaults are `.harness/rules/index.md` for the index, `.harness/rules/pages` for the pages,
`.harness/rules/enforcement.json` for the registry, `RULE` for the id prefix and 3 for the statement lines.

The budget of `rules` is the most bytes every session loads of the rules. The session budget in force is the smallest of
`rules.budget.session-bytes` and the documented cap of every chosen tool (for instance the 32,768 bytes Codex loads), so a
tool's cap binds when it is the lower. A project over a cap is refused with the file, its size and the cap, and is never
cut. A project with none of the chosen tools keeps today's budget ([D47](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
The check is written in [`RuleBudget`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/module/rule/budget/budget.py)
([BR-F7-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).

The `efficiency` key of `rules` is the efficiency report gate. It holds one key:

- `required-before-next-phase`: whether the next phase is held until the efficiency report of the phase before it is
  written, `true` by default ([UC-F7-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)).
  It must be `true` or `false`. The model is `RuleEfficiencyConfig`, in
  [`rule/efficiency/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/rule/efficiency/config.py).

### `specs`

Holds the owner of each code folder and the settings of the retro-specification. It is absent unless the file writes it.
The model is `SpecsConfig`, in
[`spec/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/spec/config.py).
`owners` defaults to an empty mapping, and `retro` to the defaults of its own model.

### `telemetry`

Says whether telemetry is on. It is absent unless the file writes it, and then it must be `true` or `false`. The check is
in `HarnessConfig` itself, which refuses any other value.

### `orchestrator`

Sets the limits of the orchestrator: the most agents that run at once, the CPU and memory use, in percent, above which no
agent starts, and the seconds between two progress reports. It is absent unless the file writes it. The model is
`OrchestratorConfig`, in
[`orchestrator/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/orchestrator/config.py).
Its defaults are 8 agents, 85 percent of CPU, 80 percent of memory and 120 seconds.

The section also holds three optional keys: the first two are Proposed names of [D43](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
(`orchestrator.workflow` and `orchestrator.routing`), which pin the workflow the project's tickets run, and the third is
`orchestrator.sandbox`:

- **`workflow`** names the workflow pack that the project's tickets run, in kebab-case, such as `default`, `quick` or
  `thorough`. The pack is one of the shipped packs of [`app.yaml`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/conf/app.yaml)
  (`workflow-pack`). When the key is absent, the pack `default` runs ([REQ-T06-14](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md)).
  The model is `OrchestratorConfig`, in
  [`orchestrator/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/orchestrator/config.py).
- **`routing`** maps each agent kind to the AI coding tool that serves it, as a mapping from the kind's name to the tool's
  name, optionally with its model in parentheses. Its shape is checked when the file is read; its behaviour, the choice of
  the tool for each agent, comes with T5.20 of [P5](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

- **`sandbox`** is the third optional key. Its one value, `required`, makes a writing Claude Code run go through the
  sandbox of the AI coding tool: a run is refused when the sandbox cannot run. It is left out by default
  (`SandboxRequirement` in [`orchestrator/enums.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/orchestrator/enums.py)):

  ```yaml
  orchestrator:
    sandbox: required
  ```

  An absent key keeps writing runs going under today's guards where the sandbox cannot run, and any other value is refused
  with a message that says it must be `required` or left out. The rule is
  [REQ-T13-15](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md),
  and the choice behind the optional keys is [D61](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

All three keys are optional. A `harness.yaml` that writes none of them behaves as today: the `default` pack runs on the tool the
project chose, as [D47](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) requires.

### `tickets`

Says how the tickets of a group are started. It is absent unless the file writes it. The model is `TicketsConfig`, in
[`ticket/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/ticket/config.py).
Its keys are:

- `max-running`: the most tickets that run at once, a whole number of at least 1. It has no cap by default, so the
  largest set of tickets that can run together starts ([BR-F5-17](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md)).
- `pilots`: whether a group that opens a phase starts one pilot ticket of each new kind first, `true` by default.

`max-running`, `pilots` and the order by the work after a ticket are Proposed in
[BR-F5-17](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md)
and [BR-F5-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).

### `gui`

Holds the graphical interfaces of the project, the states of a screen, the default language of the mock-ups and the
folders of the mock-ups and the screenshots. It is absent unless the file writes it. The model is `GuiConfig`, in
[`interface/gui/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/interface/gui/config.py),
and each interface is an `InterfaceConfig`, in
[`interface/config.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/model/core/config/interface/config.py).
The default language is `en`.

#### `gui.capture.driver`

Names the capture driver that photographs the screens: the mock-up renders, the screenshots and the screen drive of an
adoption. The default is `playwright`. The value is the name of an entry point of the group `hscaffold.captures`, which a
package registers by declaring its class under that name ([capture interface](interfaces/capture.md)). The name must
match the pattern `^[A-Za-z0-9][A-Za-z0-9._-]*$`, or the model refuses the file.

When no installed package registers the name, the engine refuses the capture with `SECaptureDriverUnknownError`. It
names the key, the name it was given, the installed drivers, and the package to install, and writes nothing. The error
exits with the usage code. `hscaffold doctor` reports the same problem in its Capture section.

## Notes

- Every section model subclasses `HarnessSection`, so a value is checked when the file is read, not when the engine
  uses it.
- The model checks the file, not the environment: it does not check that a language pack is installed. That check is
  made by `HarnessConfig.check_toolchains`, against the toolchains the packs declare.
