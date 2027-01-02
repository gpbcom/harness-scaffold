<p align="center">
  <h1 align="center">🧾 <code>core/config/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of <code>harness.yaml</code></b>: one <b>Pydantic model</b> per section of the file, which
  <b>refuses</b> an unknown key, a credential or a missing required key, and says <b>what to do</b> about it.
</p>

> [!NOTE]
> **Status:** T0.06 writes the models of every section of `harness.yaml`, with their enums and their exceptions. T2.06
> adds the `languages` entry, a bare pack id or `{id, toolchain}`, and its toolchain checks. T5.05 adds the
> `orchestrator` section, and `HarnessConfig` reads it as an optional field. No run reads its limits from `harness.yaml`
> yet: the progress report and its runs keep the defaults. The key `orchestrator.ci-roles` (Proposed) is read by the
> `guard-role` hook, which refuses a CI agent a tool its role does not hold. T3.03 adds the `hooks` keys of `rules` (`format`, `check` and `max-fix-rounds`), with their model
> [`RuleHooksConfig`](rule/hook/config.py). T3.04 adds the `budget` keys of `rules` (`session-bytes`, `index-bytes` and
> `reason`), with their model [`RuleBudgetConfig`](rule/budget/config.py). T3.08 documents the `specs` section, with its owners of the code folders ([`SpecsConfig`](spec/config.py)) and its
> `retro` settings, folder and gate ([`SpecsRetroConfig`](spec/retro/config.py)). T3.26 documents the optional keys `packs`, `dir` and `start-severity` of `rules`, in [`RulesConfig`](rule/config.py). The loader that reads the file and the commands that write it come with the
> tickets that use them. The configuration is
> specified by [E-F1-01](../../../../../docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)
> and [I-T01-02](../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).
> Proposed: the optional root key `telemetry`, true or false and absent unless the file writes it, is checked by
> `SEHarnessConfigInvalidTelemetry`, as [REQ-T01-08](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) requires.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🚨 Exceptions](#-exceptions)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

T6.02 documents the `columns` section of `project-management`, which maps each ticket state (`backlog`, `ready`, `planned`, `running`, `in-review` and `done`) to a column of the tool, with the defaults Backlog, Ready, Planned, Running, In review and Done ([`ProjectManagementColumnsConfig`](pm/column/config.py)). Two states may share one column, and an unknown state is refused. It documents the `board` section and its `close-done` key, `true` by default, which closes the items of what is done ([`BoardConfig`](board/config.py)). Its `watch` key holds the settings of the watch of the open pull requests, and is read by
[`BoardWatchConfig`](board/watch/watch.py) beside `BoardConfig`: `review-bots` (empty by default), `max-comments`
(5, at most 10), `max-files` (2, at most 5) and `max-lines` (20, at most 50). `max-files` and `max-lines` bound the
fix that the watch proposes, which T9.33 checks. Only the comments of the team's people are acted on
([BR-F6-08](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md)),
as [E-F6-04](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-04-pull-request-watch.md) sets out.

T3.37 documents the `change-format` key of `specs`, which chooses how a change to the specifications is proposed: `in-place`, the default, or `delta` ([`SpecChangeFormat`](spec/enums.py)).

The key `orchestrator.stall-after-s` (Proposed, 1,200 seconds by default) is the delay after which the watch calls a run with no agent working stalled, as [REQ-T06-29](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) sets it, beside `report-interval-s`.

T9.57 documents the `tickets` section, with its `max-running` cap, which has no cap by default, and its `pilots` switch, `true` by default ([`TicketsConfig`](ticket/config.py)). It also documents the `efficiency` key of `rules`, with its `required-before-next-phase` switch, `true` by default ([`RuleEfficiencyConfig`](rule/efficiency/config.py)). `max-running`, `pilots` and the order by the work after a ticket are Proposed in [BR-F5-17](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md) and [BR-F5-08](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).

T3.09 documents the `gui` section, with its `interfaces` and their `devices`, its `states` and its `default-language`, and the folders of its mock-ups and screenshots ([`GuiConfig`](interface/gui/config.py)). T3.11 documents the `engine` key of each interface ([`InterfaceEngine`](interface/enums.py)) and the `capture` section, which pins the clock, the locale, the time zone and the timeout of a screenshot ([`CaptureConfig`](interface/capture/config.py)). The loader that reads the file and the commands that write it come with the tickets that use them.

`harness.yaml` is the one file in which a project declares how the harness works on it: its name, its repository, its
project management tool, the AI tools that read its rules, and the modules switched on. This folder holds the models
that read that file. Each section of the file has its own folder, and one entity per folder, as the
"one class and one file per entity" and "entity folders" rules of [`AGENT.md`](../../../../../AGENT.md) ask:

| Folder | Entity | Section of `harness.yaml` |
| --- | --- | --- |
| [`harness/config/`](harness/config/) | `HarnessConfig`, the whole file | the root |
| [`project/`](project/) | `ProjectConfig` | `project` |
| [`git/`](git/) | `GitConfig` | `git` |
| [`pm/`](pm/) | `ProjectManagementConfig` | `project-management` |
| [`pm/column/`](pm/column/) | `ProjectManagementColumnsConfig`, the tool's column of each ticket state | `project-management.columns`, optional |
| [`board/`](board/) | `BoardConfig`, the settings of the board | `board`, optional |
| [`board/watch/`](board/watch/) | `BoardWatchConfig`, the watch settings of the open pull requests | `board.watch`, optional |
| [`release/`](release/) | `ReleaseConfig`, the whole release section, with `ArtefactKind` | `release`, optional |
| [`release/artefact/`](release/artefact/) | `ReleaseArtefactConfig`, one artefact a release builds | `release.artefacts` (each entry) |
| [`language/`](language/) | `LanguageConfig`, one per language pack, and `LanguageCommandConfig`, one per command it sets | `languages` (each entry) |
| [`language/toolchain/`](language/toolchain/) | `PackToolchains`, the toolchains one language pack declares, its default first | the packs' toolchains, checked against `languages` |
| [`ai/tool/`](ai/tool/) | `AiToolConfig`, one per AI tool | `ai-tools` |
| [`module/`](module/) | `ModulesConfig` | `modules` |
| [`orchestrator/`](orchestrator/) | `OrchestratorConfig` | `orchestrator`, optional (Proposed), with `ci-roles` |
| [`orchestrator/notify/`](orchestrator/notify/config.py) | `OrchestratorNotifyConfig`, `NotifySinkConfig`, `NotifySinkKind` and `NotifyEvent` | `orchestrator.notify`, optional (Proposed), with its `sinks` |
| [`rule/`](rule/) | `RulesConfig` | `rules`, optional |
| [`rule/hook/`](rule/hook/) | `RuleHooksConfig` | `rules.hooks`, optional |
| [`rule/budget/`](rule/budget/) | `RuleBudgetConfig` | `rules.budget`, optional (Proposed) |
| [`rule/efficiency/`](rule/efficiency/) | `RuleEfficiencyConfig`, the switch of the efficiency report gate | `rules.efficiency`, optional |
| [`ticket/`](ticket/) | `TicketsConfig`, the cap on the tickets running at once and the pilot switch | `tickets`, optional (Proposed) |
| [`spec/`](spec/) | `SpecsConfig`, with `SpecsRetroConfig` and `SpecChangeFormat` | `specs` |
| [`interface/`](interface/) | `InterfaceConfig`, one per graphical interface, with `InterfaceKind` and `InterfaceEngine` | `gui.interfaces` (each entry) |
| [`interface/device/`](interface/device/) | `DeviceConfig`, one per device a screen is drawn on | `gui.interfaces.devices` (each entry) |
| [`interface/capture/`](interface/capture/) | `CaptureConfig`, the settings that pin what a screenshot shows | `gui.capture` |
| [`interface/gui/`](interface/gui/) | `GuiConfig`, the whole gui section, optional | `gui` |
| [`interface/picture/`](interface/picture/) | `PictureConfig`, the folder base of the pictures, with `MockupConfig` and `ScreenshotConfig` | `gui.mockups`, `gui.screenshots` |
| [`team/`](team/) | `TeamConfig`, the whole section, with `TeamPerson`, `TeamRole` and `TeamApprovers` | `team` |
| [`team/person/`](team/person/) | `TeamPerson`, one person of the team | `team.people` (each entry) |
| [`team/role/`](team/role/) | `TeamRole`, one role of the team | `team.roles` (each entry) |
| [`team/approver/`](team/approver/) | `TeamApprovers`, the roles that approve a plan, a push and a release, and `by_kind()`, which lists them as `ApprovalStep`s | `team.approvers` |
| [`team/step/`](team/step/) | `ApprovalStep`, one kind of step and the roles that approve it | returned by `TeamApprovers.by_kind()`, never read from the file |
| [`personal/`](personal/) | `PersonalSettings`, the personal settings file of a machine | the whole `settings.yaml` |
| [`personal/team/`](personal/team/) | `PersonalTeam`, the id of the person at the machine | `team` of `settings.yaml` |
| [`personal/method/`](personal/method/) | `PersonalMethod`, the personal `method` section: the workflow pack, the overrides folder and the rule files | `method` of `settings.yaml` |
| [`personal/variant/`](personal/variant/) | `PersonalVariant`, the resolved variant of the person, with its `VariantPart`s, `VariantBrief`s and `VariantPartKind` | never read from the file, resolved from `method` |

[`harness_section.py`](harness_section.py) holds `HarnessSection`, the base class that every section shares. It is the
only file of this folder about no entity.

The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| The keys, their values and their defaults of `harness.yaml` | [E-F1-01](../../../../../docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) |
| The schema of the file, section by section | [I-T01-02](../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) |
| A file validated, with a clear error for each problem | [REQ-T01-02](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md) |
| No credential written to the file | [BR-F1-06](../../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md) |
| The AI tools a file may name, the Antigravity CLI included (Proposed) | [REQ-T05-08](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md) |
| A language's toolchain chosen per pack, in the wizard | [D39](../../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) |
| The sinks that tell the person once, with no address or secret in the file (Proposed) | [REQ-T06-25](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md), [REQ-T08-03](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), [REQ-T08-08](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md) |
| The limits on agents, CPU and memory, and the progress report every two minutes (Proposed) | [REQ-T06-08](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md), [REQ-T06-06](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) |
| The tools of each agent role in CI, read by `guard-role` (Proposed) | [REQ-T13-05](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md) |
| The machine is never saturated (Proposed) | [BR-F5-09](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) |
| How a change to a specification is proposed, in place or as a delta (Proposed) | [BR-F4-11](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md), [UC-F4-11](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md) |
| The owners of the code folders, and the retro-spec folder and gate | [UC-F4-05](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [UC-F4-06](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md), [UC-F4-07](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md) |
| The graphical interfaces a project declares, with their devices, themes and owner | [E-F10-01](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), [UC-F10-01](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md) |
| The states a screen is specified in | [UC-F10-02](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md) |
| Only a project with a graphical interface has mock-ups and screenshots | [BR-F10-01](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md) |
| The column of each ticket state in the tool, and the closing of the done items | [REQ-T04-05](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md), [BR-F6-06](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [UC-F6-02](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) |
| The optional release section, its artefacts and the page that defines the releases | [E-F6-05](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md), [REQ-T02-07](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md), [D62](../../../../../docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md), [I-T01-02](../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) |
| The cap on the tickets running at once, and the pilot tickets of a new kind (Proposed) | [BR-F5-17](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md), [BR-F5-08](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) |
| The efficiency report of a phase is written before the next phase starts | [UC-F7-06](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), [D63](../../../../../docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) |
| The layer rule of the models | [D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |

## 💼 Business logic

- **A project declares its setup in one file.** A person sets the name, the repository, the tool and the AI tools once,
  and every command reads the same answer ([E-F1-01](../../../../../docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)).
- **No credential is ever written to the file** ([BR-F1-06](../../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
  A key whose name holds a credential word (`credential`, `key`, `passphrase`, `password`, `secret` or `token`) is
  refused. A key ending in `-key` is allowed, because it only names an entry of the keyring that holds the secret.
- **An AI tool is named by its id,** and the files of each tool are installed at the scope the entry gives, as
  [UC-F3-03](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)
  describes. The ids the file may name are `claude-code`, `codex`, `gemini`, `cursor`, `antigravity`, `opencode` and `agents-md`, the common layer of [`extension/adapter/ai/common/`](../../../extension/adapter/ai/common/README.md) for any tool with no adapter. The
  Antigravity CLI id is **Proposed**: it stays until [Q14](../../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md)
  is answered, and [REQ-T05-08](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md)
  describes its adapter.
- **Languages are added by a pack, never by the engine.** `languages` holds only the ids of the installed language
  packs, which the registry finds ([REQ-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md),
  [REQ-T01-05](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
  The engine names no language, so an invalid list asks for "the ids of the installed language packs" and never
  names one.
- **A language can pin its toolchain.** An entry is either a bare pack id, or `{id, toolchain}` when the person chose a
  toolchain other than the pack's default in the wizard ([D39](../../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)).
  A toolchain the pack does not declare is refused, and the error names the toolchains the pack does declare.
- **A generic language sets its own commands.** An entry may hold an optional `commands` key, a mapping from any of
  `install`, `format`, `lint`, `typecheck` and `test` to a command line and an optional working folder
  ([REQ-T02-06](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md)).
  The key is optional: an entry without it is written as before, as a bare id or as `{id, toolchain}`, and a file without
  it behaves as today ([I-T01-02](../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)).
  Each entry is written back as it was read: a default toolchain is written as the bare id, so the file stays short
  ([E-F1-01](../../../../../docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)).
- **A project's rules are found where it says.** The optional `rules` section names the index of the rules, the folder
  of their pages and the enforcement registry, and the prefix of a rule id. Its defaults are the paths of a project that
  does not write the section. Every key is Proposed until [UC-F7-01](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)
  is built, and a path that leaves the repository is refused, so a rule file never sits outside the project.
- **A project chooses its rule packs and the rules it turns off.** The optional `packs` key of `rules` lists the packs
  the project uses, each with its name, version and source, the ids of the rules that are on and the `off` entries, each
  a rule id with the reason it is off ([E-F7-04](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md)).
  A pack name is given once. The optional `dir` key sets the folder where a pack's files and the backlogs are kept, and
  `.harness/rules` by default. The optional `start-severity` key sets the severity a new rule starts with, `warning` by
  default, so that a rule added to existing code does not fail it at once
  ([D47](../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
  A harness.yaml without these three keys is read and written as before: each stays absent until the file writes it.
- **A project chooses what the hooks do after an edit.** The optional `hooks` key of `rules` switches on the formatting
  of each edited file (`format`) and the check of the touched parts before hand-back (`check`), and sets how many rounds
  a worker is sent back to fix a failed check (`max-fix-rounds`). A hook that finds its tool missing never fails the
  edit ([BR-F7-03](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)),
  and the hook use case is [UC-F7-04](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md).
- **What every session loads stays under a byte budget.** The optional `budget` key of `rules` sets the most bytes that
  every session loads of the rules (`session-bytes`) and the most bytes of the rules index (`index-bytes`), and records
  the reason of a raised limit (`reason`). The defaults are the limits of a project that does not write the section, and
  are an assumption for the owner to confirm. A person raises a limit with a reason, and no agent raises it alone
  ([BR-F7-02](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md),
  [UC-F7-07](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md)).
- **A person is told through the sinks they set, and no sink means nothing is sent.** The optional `notify`
  section of `orchestrator` lists the sinks: a `command` sink runs a program with the notification, and a
  `webhook` sink posts it to the address that its `url-key` names in the keyring, never to an address written
  in the file. Each sink is told only the events it lists, and with no `notify` key no program starts and no
  network call is made ([REQ-T06-25](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md), [REQ-T08-03](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), [REQ-T08-08](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)).
- **The machine is never saturated.** The optional `orchestrator` section sets how many agents run at once, and the
  CPU and memory use above which no new agent starts, and the seconds between two progress reports. A running agent is
  never stopped for a limit, only no new one starts ([BR-F5-09](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md),
  [REQ-T06-08](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)).
  The defaults are 8 agents, 85 percent of CPU, 80 percent of memory and a report every 120 seconds, all Proposed
  ([REQ-T06-06](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md)).
- **An agent in CI acts only as its role.** The optional `ci-roles` key of `orchestrator` lists, for each agent role, the
  tools it may call, so that the `guard-role` hook refuses any other call and names the role and the tool
  ([REQ-T13-05](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)).
  With no `ci-roles` the hook refuses every call, so a project that does not write the key runs no CI agent.
- **A writing run goes through the sandbox when the project requires it.** The optional `sandbox` key of `orchestrator`
  takes one value, `required`, which makes a writing Claude Code run go through the sandbox of the AI coding tool. A run
  is refused when the sandbox cannot run. Left out, as by default, the run keeps going under today's guards
  ([REQ-T13-15](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md),
  [D61](../../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).
- **Only a project that declares a graphical interface has mock-ups and screenshots.** The optional `gui` section holds the
  interfaces of the project, each a desktop, mobile or web interface with its devices, its themes, its design tokens and
  the capability or ticket that owns its screens. Declaring one interface is the switch of the capability
  ([BR-F10-01](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md),
  [UC-F10-01](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md)).
  With no `gui` section, or an empty `interfaces` list, the project has none, and `GuiConfig.is_declared` is `False`.
- **A screen is specified in each of its states.** `gui.states` lists the states a screen is drawn in, by default normal,
  empty, loading, error, read-only and offline, and `gui.default-language` is the language of the mock-ups
  ([UC-F10-02](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md)).
- **A device takes its size from the model when it is named by a default.** A device named `mobile`, `tablet` or `desktop`
  gets its width and height from the model when it gives none. Any other device must give both, so that a screen is
  never drawn at an unknown size.
- **The capture settings pin what a screenshot shows.** `gui.capture` holds the frozen clock, the locale, the time
  zone, the seconds a capture may take and the name of the capture driver, `playwright` by default, which is an entry
  point of the group `hscaffold.captures` ([REQ-T12-08](../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md)).
  Each has its default, and `CaptureConfig` checks each with its own pattern and refuses a bad value with its own
  exception, `SECaptureConfigInvalidDriver` for the driver. `GuiConfig.capture` is `None` when the file does not write
  the section, and the capture then keeps its defaults.
- **Two keys are refused until the tickets that read them add them.** `gui.adopt` is not a key of the model yet, so
  it is refused as an unknown key, and it is added with the ticket that reads it.
- **An unknown key is refused,** so that a typing mistake never passes unnoticed, and a missing required key is refused
  too ([REQ-T01-02](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).

The fields, their values and their defaults:

| Section | Field | Rule and values | Default |
| --- | --- | --- | --- |
| root | `project` | Required, a `project` section | none |
| root | `languages` | A list, possibly empty, of entries each either a non-empty id of an installed language pack or `{id, toolchain}`, with each id once, found through the registry ([REQ-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), [REQ-T01-05](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)) | none, required |
| root | `git` | Required, a `git` section | none |
| root | `project-management` | Required, a `project-management` section | none |
| root | `ai-tools` | A list, possibly empty, each AI tool id once | none, required |
| root | `modules` | A `modules` section | all modules on, but `qa` |
| root | `telemetry` | Proposed, optional: a boolean, true or false, and absent unless the file writes it, so that telemetry is off by default ([REQ-T01-08](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md)) | off, the key is absent |
| `project` | `name` | Required, from 1 to 100 characters | none |
| `project` | `description` | One line of 1 to 200 characters, stripped; empty is refused | none |
| `git` | `host` | One of `github`, `gitlab`, `bitbucket`, `plain` | none, required |
| `git` | `main-branch` | A valid branch name, the branch that holds the releases | `main` |
| `git` | `development-branch` | A valid branch name, different from `main-branch`, that integrates the work | `develop` |
| `git` | `site` | An `http` or `https` address of a self-hosted instance, with no space; a trailing `/` is dropped | none |
| `git` | `repository` | Two or more non-empty segments joined by `/`, such as `owner/name`, with no `..`, space or `.git` ending | none |
| `git` | `automerge-label` | A non-empty label with no comma, the label that asks for a merge once the checks pass | none |
| `git` | `rebase-after-merge` | A boolean: `true` makes the generated pipeline rebase every open pull request onto the development branch after a merge. Left out of a dump while false (Proposed key, [REQ-T03-06](../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)) | `false` |
| `git` | `test-shards` | A whole number of at least 1: the number of parallel jobs the test step of each language pack runs in. Left out of a dump while 1, which gives today's pipeline byte for byte (Proposed key, [REQ-T03-10](../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md)) | `1` |
| `project-management` | `tool` | One of `github-projects`, `jira`, `gitlab`, `linear`, `notion`, `shortcut`, `trello`, `none` | none, required |
| `project-management` | `site` | An `http` or `https` address with no space | none |
| `project-management` | `project` | The name of the project in the tool, one non-empty line, stripped. For `notion`, the database the integration is shared with (Proposed, [REQ-T04-10](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md)) | none |
| `project-management` | `columns` | An optional mapping from `backlog`, `ready`, `planned`, `running`, `in-review` and `done` to a non-empty column name of the tool. Two states may share one column, and an unknown key is refused ([REQ-T04-05](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md), [BR-F6-06](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)) | `Backlog`, `Ready`, `Planned`, `Running`, `In review`, `Done` |
| `board` | `close-done` | A boolean. When true, the items of what is done are closed on the tool ([UC-F6-02](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)) | `true` |
| `release` | `artefacts` | A list of artefacts, each name once. Each artefact takes the keys of the `release.artefacts` rows below, and each kind reads its own keys, see [the release section](#the-release-section) | `[]` |
| `release` | `artefacts-dir` | A relative POSIX folder inside the project, with no `..`, no leading `/` or `~` and no drive letter, that the built artefacts are written to | `artefacts` |
| `release` | `definitions-file` | A relative POSIX path inside the project ending in `.md`, the page that defines the releases ([D62](../../../../../docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md)). The model checks its form only and does not read the page | `docs/specs/00-vision/roadmap/releases.md` |
| `release.artefacts` item | `name` | Required. Letters, digits, dots, underscores and hyphens, starting with a letter or a digit. `all` and `none` are reserved, and two artefacts may not share a name | none, required |
| `release.artefacts` item | `kind` | Required. One of `package`, `image`, `binary` or `archive` ([`ArtefactKind`](release/enums.py)) | none, required |
| `release.artefacts` item | `pack` | The id of the language pack that builds a `package`. Required for a `package`, refused for the other kinds | none |
| `release.artefacts` item | `folder` | A relative POSIX folder inside the project, read for every kind | `.` |
| `release.artefacts` item | `publish-to` | A non-empty index or registry address, read by the publication and not by the build, for any kind. Absent, the artefact is not published | none |
| `release.artefacts` item | `credential-key` | The name of a keyring entry of the host, never the secret itself. A key ending in `-key` names a keyring entry rather than a credential | none |
| `languages` item | `release` | A mapping with the commands of a pack's release: `version`, `build`, `files` (the patterns of the files the build makes) and `publish`, each `version`, `build` and `publish` a command with an optional `working-folder`. Only a pack that takes commands accepts it, the `generic` pack; the Python and TypeScript packs give their own | none |
| `languages` item | `id`, `toolchain` | A bare pack id, or a mapping with `id` and an optional `toolchain`, a non-empty name the pack declares ([D39](../../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)) | none, `toolchain` defaults to the pack's first |
| `ai-tools` item | `id` | One of `claude-code`, `codex`, `gemini`, `cursor`, `opencode` (OpenCode, which runs any provider, [REQ-T05-12](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md)), `antigravity` (Antigravity CLI, Proposed until [Q14](../../../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md) is answered, see [REQ-T05-08](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md)), or `agents-md`, the common layer for any other tool | none, required |
| `ai-tools` item | `scope` | `project` (in the project) or `global` (in the user's home), as [E-F3-03](../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md) sets them | none, required |
| `modules` | `tickets`, `specs`, `board`, `rules` | A boolean | `true` |
| `modules` | `qa` | A boolean | `false` |
| root | `rules` | An optional `rules` section, absent unless the file writes it | none, absent |
| `rules` | `index-path` | A relative path inside the repository, with no `..`, no backslash and no drive letter (Proposed key, [UC-F7-01](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)) | `.harness/rules/index.md` |
| `rules` | `pages-dir` | A relative path inside the repository, as `index-path` (Proposed key) | `.harness/rules/pages` |
| `rules` | `registry-path` | A relative path inside the repository, as `index-path` (Proposed key) | `.harness/rules/enforcement.json` |
| `rules` | `id-prefix` | Upper-case letters and digits, starting with a letter, such as `RULE` (Proposed key) | `RULE` |
| `rules` | `lessons-file` | A relative path inside the repository, as `index-path`, the lessons page that only `rule lesson` writes ([REQ-T07-12](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md)) | `docs/tickets/LESSONS.md` |
| `orchestrator` | `max-agents` | An integer of at least 1, the most agents that run at once (Proposed key) | `8` |
| `orchestrator` | `max-cpu-percent` | An integer from 1 to 100, the CPU load above which no agent starts (Proposed key) | `85` |
| `orchestrator` | `max-memory-percent` | An integer from 1 to 100, the memory use above which no agent starts (Proposed key) | `80` |
| `orchestrator` | `report-interval-s` | An integer of at least 1, the seconds between two progress reports (Proposed key) | `120` |
| `orchestrator` | `stall-after-s` | An integer of at least 1, the seconds without a change of the journal after which a run in which no agent works is stalled (Proposed key, [`OrchestratorConfig`](orchestrator/config.py), [REQ-T06-29](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md)) | `1200` |
| `orchestrator` | `workflow` | A kebab-case name of a workflow pack, such as `default`, the pack the project's tickets run (T5.15 key, [REQ-T06-14](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md)) | none, absent: the engine's shipped `default` pack runs |
| `orchestrator` | `routing` | A non-empty mapping of each agent kind (`planner`, `reviewer`...) to a kebab-case AI tool, read by the adapters (T5.15 key, [D43](../../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)) | none, absent: the adapters choose the tool |
| `orchestrator` | `ci-roles` | A non-empty mapping of each kebab-case role (`[a-z0-9]+(-[a-z0-9]+)*`) to a non-empty list of tools. A tool is a name starting with a letter, such as `Read`, or a name followed by a command prefix in brackets, such as `Bash(git status)` (Proposed key, [REQ-T13-05](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)). Each tool is stripped | none, absent: the `guard-role` hook then refuses every call |
| `orchestrator` | `sandbox` | `required`, the one value of `SandboxRequirement` ([`orchestrator/enums.py`](orchestrator/enums.py)), which makes a writing Claude Code run go through the sandbox (Proposed key, [REQ-T13-15](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md)) | none, absent unless written |
| `orchestrator` | `credit` | A mapping of each provider to its budget in the credit check, read by `CreditPolicy` (Proposed key, [REQ-T06-09](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [REQ-T06-22](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md), criterion 1) | absent: the calls take no budget |
| `orchestrator` | `hand-back-wait-s` | An integer of at least 1, the seconds a hand-back check waits, `1200` when unset (Proposed key, [`OrchestratorConfig`](orchestrator/config.py)) | absent, read as `1200` |
| `orchestrator.throttle` | `max-running` | An integer of at least 0, the most agents running at once on the machine, 0 for no cap ([`OrchestratorThrottleConfig`](orchestrator/throttle/config.py), Proposed key, [REQ-T06-28](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)) | `10` |
| `orchestrator.throttle` | `max-starts-per-minute` | An integer of at least 0, the most agents started in one window, 0 for no cap (Proposed key) | `10` |
| `orchestrator.throttle` | `start-window-s` | An integer of at least 1, the length of the window of starts, in seconds (Proposed key) | `60` |
| `orchestrator.throttle` | `max-hold-s` | An integer of at least 1, the longest an agent holds its slot, in seconds (Proposed key) | `7200` |
| `orchestrator.throttle` | `wait-limit-s` | An integer of at least 1, the longest an agent waits for a slot, in seconds (Proposed key) | `1500` |
| `orchestrator.notify` | `sinks` | A non-empty list of sinks, each told the events it names, each a command or a webhook ([`OrchestratorNotifyConfig`](orchestrator/notify/config.py), Proposed key) | absent: no sink, nothing is sent |
| `orchestrator.notify.sinks[]` | `kind` | `command` or `webhook` ([`NotifySinkKind`](orchestrator/notify/enums.py)) | none, required |
| `orchestrator.notify.sinks[]` | `command` | A non-empty list of non-empty strings: the program and its arguments, where `{summary}`, `{event}` and `{ticket}` are placeholders. Only for a `command` sink, never with `url-key` | none, required for `command` |
| `orchestrator.notify.sinks[]` | `url-key` | The kebab-case name of a keyring entry that holds a webhook's address, never the address. Only for a `webhook` sink, never with `command` | none, required for `webhook` |
| `orchestrator.notify.sinks[]` | `events` | A non-empty list of `NotifyEvent` values, each once: `checks-failed`, `code-to-review`, `comments-reported`, `fix-plan-to-approve`, `fix-pushed`, `fix-to-review`, `plan-to-approve`, `run-capped`, `run-deadlocked`, `run-failed`, `run-stopped` and `tool-needs-input` | none, required |
| `rules.hooks` | `format` | A boolean, whether a hook formats each edited file | `true` |
| `rules.hooks` | `check` | A boolean, whether a hook checks the touched parts before hand-back | `true` |
| `rules.hooks` | `max-fix-rounds` | An integer from 0 to 10, the most rounds a worker is sent back to fix a failed check (Proposed key) | `2` |
| `rules` | `statement-lines-max` | A whole number from 1 to 20, the most lines of a rule's statement in the index (default 3, Proposed key) | `3` |
| `rules` | `packs` | A list of packs, each with a unique `name`, a `version`, a `source`, an optional `signature`, the `rules` that are on and `off` entries of `rule` and `reason` (Proposed key, [E-F7-04](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md)) | none, absent |
| `rules` | `dir` | A relative path inside the repository, as `index-path` (Proposed key) | `.harness/rules` |
| `rules` | `start-severity` | `warning` or `error`, the severity a new rule starts with (Proposed key, [D47](../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)) | `warning` |
| `rules.budget` | `session-bytes` | A whole number of at least 1, the most bytes every session loads of the rules (Proposed key, [BR-F7-02](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md); the default is an assumption for the owner to confirm) | `48500` |
| `rules.budget` | `index-bytes` | A whole number of at least 1, the most bytes of the rules index (Proposed key, as `session-bytes`; the default is an assumption for the owner to confirm) | `12000` |
| `rules.budget` | `reason` | A non-blank text that says why a limit was raised, stripped (Proposed key, [UC-F7-07](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md)) | none, absent |
| `specs` | `owners` | A mapping of code folders, relative to the project root, with `/` separators and no trailing `/`, each folder once and none absolute, with a drive letter or a `..` segment, to an owner: `F` and a number not starting with zero, such as `F3`, or `T` and two digits, such as `T07` | empty mapping |
| `specs.retro` | `folder` | A relative path inside the repository, with no `..`, no backslash, no drive letter and no trailing `/` | `docs/harness/retro-specs` |
| `specs.retro` | `gate` | A boolean, whether the code a change adds must be specified | `true` |
| `specs` | `change-format` | `in-place` or `delta`, how a change to a specification is proposed (Proposed key, [BR-F4-11](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md)) | `in-place` |
| root | `gui` | An optional `gui` section, absent unless the file writes it | none, absent |
| `gui` | `interfaces` | A list, possibly absent or empty, of interfaces, each name once. An absent or empty list means no interface | `[]` |
| `gui.interfaces` item | `name` | Required, letters, digits and hyphens, such as `backoffice`, and unique in the list | none, required |
| `gui.interfaces` item | `kind` | Required, one of `desktop`, `mobile` or `web` | none, required |
| `gui.interfaces` item | `engine` | Optional, one of `browser`, `electron`, `native` or `tauri`, the engine that shows its screens | none, absent |
| `gui.interfaces` item | `devices` | A non-empty list, each a device or a bare name, each name once | `mobile` (390 by 844 px), `tablet` (768 by 1024 px) and `desktop` (1440 by 900 px) |
| `gui.interfaces.devices` item | `name` | Letters, digits and hyphens | none, required |
| `gui.interfaces.devices` item | `width-px`, `height-px` | Whole numbers of at least 1. A device named `mobile`, `tablet` or `desktop` takes its size from the model when it gives none; any other device must give both | the default size of a default name, none otherwise |
| `gui.interfaces.devices` item | `scale-factor` | A number greater than zero | `1.0` |
| `gui.interfaces.devices` item | `mobile` | A boolean, whether the device is a touch device | `false` |
| `gui.interfaces` item | `themes` | A non-empty list of distinct names | `light`, `dark` |
| `gui.interfaces` item | `design-tokens` | A relative path inside the repository, with no `..`, no backslash and no drive letter | none, absent |
| `gui.interfaces` item | `screens-owner` | `F` and a number not starting with zero, such as `F10`, or `T` and two digits, such as `T09` | none, absent |
| `gui` | `states` | A non-empty list of distinct state names, in letters, digits and hyphens | `normal`, `empty`, `loading`, `error`, `read-only`, `offline` |
| `gui` | `default-language` | A language code, such as `en` or `fr-CA` | `en` |
| `gui.capture` | `clock` | A UTC instant, such as `2026-01-15T09:00:00Z`, the instant the page clock is frozen at | `2026-01-15T09:00:00Z` |
| `gui.capture` | `locale` | A locale code, such as `en` or `fr-CA` | `en` |
| `gui.capture` | `timezone` | A time zone name, such as `UTC` or `Europe/Paris` | `UTC` |
| `gui.capture` | `timeout-s` | A whole number of seconds, at least 1, that a capture may take | `30` |
| `gui.capture` | `driver` | The name of an installed capture driver, letters, digits, dots, underscores and hyphens, starting with a letter or a digit, such as `playwright`, the entry point of the group `hscaffold.captures` | `playwright` |
| `gui.mockups`, `gui.screenshots` | `folder` | A relative path inside the repository, with no `..`, no backslash and no drive letter | none, the folder below the specifications |

The `gui` section, with one interface and its devices written out. `gui.adopt` is refused, as an unknown key, until
the ticket that reads it adds it:

```yaml
gui:
  states: [normal, empty, loading, error, read-only, offline]
  default-language: en
  interfaces:
    - name: backoffice
      kind: web
      devices:
        - name: desktop
        - name: mobile
          mobile: true
          scale-factor: 2.0
      themes: [light, dark]
      design-tokens: design/tokens.json
      screens-owner: F10
```

The `specs` section, with its defaults written out and an example of its owners:

```yaml
specs:
  owners:
    src/billing: F3
  retro:
    folder: docs/harness/retro-specs
    gate: true
  change-format: in-place
```

A branch name is refused when it is empty, holds `..`, a space or one of `~^:?*[\`, starts with `-` or `/`, or ends with
`/`, `.` or `.lock`. The order of the fields in the models is the order of the written file.

- **Every code folder has one owner.** The `specs` section maps each code folder, relative to the project root, to the
  feature (`F3`) or the technical capability (`T07`) that owns it, so that an unowned folder is found and the pages of its
  code are written by the right owner ([UC-F4-05](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md)).
- **The retro-spec settings say where the reports go and whether they gate.** `specs.retro.folder` is where the retro-specs
  of the project are written, and `specs.retro.gate` says whether the code a change adds must be specified
  ([UC-F4-06](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md),
  [UC-F4-07](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md)).
- **A project chooses how a change to its specifications is proposed.** The optional `change-format` key of `specs`
  is `in-place` or `delta`, and `in-place` by default. With `in-place`, a person edits the specification pages
  directly, as today. With `delta`, a change is written apart from the pages, as ADDED, MODIFIED and REMOVED items,
  as [UC-F4-11](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md) describes. Any other value is refused with `SESpecsConfigInvalidChangeFormat`, which asks for
  `in-place` or `delta`. The key is Proposed ([BR-F4-11](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md)). A file that does not write the `specs` section
  leaves it absent, and nothing is written back for it.

## ⚙️ How it works

The models form one tree. The root, `HarnessConfig`, holds one model per section, and each section model derives from
`HarnessSection`, which checks the keys before any field is read.

```mermaid
classDiagram
    direction TB
    class HarnessSection {
        +SECTION str
        +CREDENTIAL_WORDS tuple
        +KEYRING_SUFFIX str
        +is_credential(key) bool
        +validate_keys(value) JsonValue
    }
    class HarnessConfig {
        +project ProjectConfig
        +languages list
        +language_ids list
        +check_toolchains(pack_toolchains) None
        +without_default_toolchains(pack_toolchains) HarnessConfig
        +git GitConfig
        +project_management ProjectManagementConfig
        +board BoardConfig
        +ai_tools list
        +modules ModulesConfig
        +orchestrator OrchestratorConfig
        +rules RulesConfig
        +gui GuiConfig
        +release ReleaseConfig
    }
    class GuiConfig {
        +interfaces list
        +states list
        +default_language str
        +capture CaptureConfig
        +mockups MockupConfig
        +screenshots ScreenshotConfig
        +is_declared bool
    }
    class InterfaceConfig {
        +name str
        +kind InterfaceKind
        +devices list
        +themes list
        +design_tokens str
        +screens_owner str
        +engine InterfaceEngine
    }
    class ReleaseConfig {
        +artefacts list
        +artefacts_dir str
        +definitions_file str
        +DEFINITIONS_FILE_DEFAULT str
        +artefact_names() list
    }
    class ReleaseArtefactConfig {
        +name str
        +kind ArtefactKind
        +pack str
        +folder str
        +publish_to str
        +credential_key str
        +command_arguments list
    }
    class CaptureConfig {
        +clock str
        +locale str
        +timezone str
        +timeout_s int
        +driver str
    }
    class DeviceConfig {
        +name str
        +width_px int
        +height_px int
        +scale_factor float
        +mobile bool
        +validate_size(value) JsonValue
    }
    class PictureConfig {
        +folder str
    }
    class OrchestratorConfig {
        +max_agents int
        +max_cpu_percent int
        +max_memory_percent int
        +report_interval_s int
        +ci_roles dict
        +validate_ci_roles(value) dict
        +workflow str
        +routing dict
        +validate_routing(value) dict
    }
    class LanguageConfig {
        +id str
        +toolchain str
        +commands dict
        +check_toolchain(toolchains) None
        +without_default_toolchain(toolchains) LanguageConfig
        +serialize_entry() str
    }
    class LanguageCommandConfig {
        +command str
        +working_folder str
        +arguments list
    }
    class PackToolchains {
        +pack_id str
        +toolchains list
        +validate_pack_id(value) str
        +validate_toolchains(value) list
    }
    class TeamApprovers {
        +plan list
        +push list
        +release list
        +by_kind() list
    }
    class ApprovalStep {
        +kind str
        +roles list
    }
    HarnessConfig ..> PackToolchains : checks each language's toolchain
    TeamApprovers ..> ApprovalStep : by_kind returns one per kind
    class SpecsConfig {
        +owners dict
        +retro SpecsRetroConfig
        +change_format SpecChangeFormat
    }
    class SpecsRetroConfig {
        +folder str
        +gate bool
    }
    class ProjectConfig
    class GitConfig {
        +rebase_after_merge bool
        +test_shards int
    }
    class ProjectManagementConfig
    class ProjectManagementColumnsConfig {
        +backlog str
        +ready str
        +planned str
        +running str
        +in_review str
        +done str
    }
    class BoardConfig {
        +close_done bool
        +watch BoardWatchConfig
    }
    class BoardWatchConfig {
        +review_bots list
        +max_comments int
        +max_files int
        +max_lines int
    }
    class AiToolConfig
    class ModulesConfig
    class RulesConfig
    class RuleHooksConfig {
        +format bool
        +check bool
        +fix_rounds int
    }
    class RuleBudgetConfig {
        +session_bytes int
        +index_bytes int
        +reason str
    }
    HarnessSection <|-- HarnessConfig
    HarnessSection <|-- ReleaseConfig
    HarnessSection <|-- ReleaseArtefactConfig
    HarnessSection <|-- OrchestratorConfig
    HarnessSection <|-- ProjectConfig
    HarnessSection <|-- GitConfig
    HarnessSection <|-- ProjectManagementConfig
    HarnessSection <|-- ProjectManagementColumnsConfig
    HarnessSection <|-- BoardConfig
    ProjectManagementConfig o-- ProjectManagementColumnsConfig : columns, optional
    HarnessConfig *-- BoardConfig
    BoardConfig o-- BoardWatchConfig : watch, optional
    HarnessSection <|-- BoardWatchConfig
    HarnessSection <|-- AiToolConfig
    HarnessSection <|-- ModulesConfig
    HarnessSection <|-- RulesConfig
    HarnessSection <|-- LanguageConfig
    HarnessSection <|-- LanguageCommandConfig
    LanguageConfig o-- LanguageCommandConfig : commands, optional
    HarnessConfig *-- ProjectConfig
    HarnessConfig *-- ReleaseConfig
    ReleaseConfig *-- ReleaseArtefactConfig
    HarnessConfig *-- LanguageConfig
    HarnessConfig *-- GitConfig
    HarnessConfig *-- ProjectManagementConfig
    HarnessConfig *-- AiToolConfig
    HarnessConfig *-- ModulesConfig
    HarnessConfig *-- OrchestratorConfig
    HarnessConfig *-- RulesConfig
    RulesConfig *-- RuleHooksConfig
    HarnessSection <|-- RuleHooksConfig
    RulesConfig *-- RuleBudgetConfig
    HarnessSection <|-- RuleBudgetConfig
    HarnessSection <|-- GuiConfig
    HarnessSection <|-- SpecsConfig
    HarnessSection <|-- SpecsRetroConfig
    HarnessConfig o-- SpecsConfig : specs, optional
    SpecsConfig *-- SpecsRetroConfig
    HarnessSection <|-- InterfaceConfig
    HarnessSection <|-- DeviceConfig
    HarnessSection <|-- PictureConfig
    PictureConfig <|-- MockupConfig
    PictureConfig <|-- ScreenshotConfig
    HarnessConfig o-- GuiConfig : gui, optional
    GuiConfig *-- InterfaceConfig
    InterfaceConfig *-- DeviceConfig
    GuiConfig o-- PictureConfig : mockups and screenshots
```

The mechanism, in the order it runs:

1. **The keys are checked first.** `HarnessSection.validate_keys` is a `mode="before"` model validator. It accepts an
   instance of the model as it is, and otherwise requires a mapping. It refuses, in this order, a credential key
   (`SEHarnessConfigCredential`), an unknown key (`SEHarnessConfigUnknownKey`) and a missing required field
   (`SEHarnessConfigMissingKey`). It is the only place these checks happen, so every section gets them the same way
   ([`harness_section.py`](harness_section.py)).
   The keys of the file are kebab-case ([D38](../../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md)) while
   the fields keep their snake_case names: `HarnessSection` sets an alias generator that turns `_` into `-`, validates by
   alias only and serialises by alias, so `main-branch` is read and written, and `main_branch` is refused as an unknown
   key.
2. **Each field is validated by its own validator.** A `@field_validator` named `validate_<field>` checks the value and
   raises its model's own exception, for example `SEGitConfigInvalidHost` for `git.host`. Every such exception derives
   from the model's `SEInvalid<Model>Exception`, which derives from `SEInvalidHarnessConfigException`, so a caller can
   catch the whole file or one section ([`harness/config/exception/`](harness/config/exception/),
   [`git/exception/`](git/exception/) and the other `exception/` folders).
3. **The rules across fields are checked last.** `GitConfig` refuses equal branches, and `HarnessConfig` refuses an AI
   tool named twice in its `ai-tools` list and a `languages` list with a repeated id. Each check is a
   `@model_validator(mode="after")`, or a validator that sees the whole value.
4. **A language entry keeps its shape.** `HarnessConfig.validate_languages` turns each bare id into an `{id}` mapping,
   and `LanguageConfig` validates `id` and `toolchain` with their own exceptions
   (`SELanguageConfigInvalidId`, `SELanguageConfigInvalidToolchain`). Its `serialize_entry` writes an entry without a
   toolchain as the bare id, and one with a toolchain as `{id, toolchain}`, so a file read and written again keeps its
   form ([`language/config.py`](language/config.py)). The optional `commands` key is checked the same way: its names
   must be the five `LanguageCommand` values, and each `LanguageCommandConfig` refuses a command with a line break, an
   unclosed quote or a shell operator, and a working folder that is not a relative POSIX folder
   ([`language/command/config.py`](language/command/config.py)). A refusal never quotes the command.
5. **The toolchains are checked against the packs.** `HarnessConfig.check_toolchains` takes a list of
   `PackToolchains`, one per pack, each holding the pack id and the toolchains the pack declares, its default first
   ([`language/toolchain/toolchain.py`](language/toolchain/toolchain.py)). Each `LanguageConfig.check_toolchain`
   refuses a toolchain its pack does not declare with `SELanguageConfigUnknownToolchain`, which names the pack's
   toolchains. A pack that is not in the list is not checked here. `HarnessConfig.without_default_toolchains` takes
   the same list and returns a copy in which a toolchain that is its pack's first is dropped, so the default is
   written as the bare id ([D39](../../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)).
6. **The orchestrator section is read when it is written.** `HarnessConfig.orchestrator` is an optional field, absent
   unless the file writes the section, and its validator hands the raw section to `OrchestratorConfig`, which follows the
   same steps. Each limit is an integer, a boolean is refused, and `None` takes the default. `ci_roles` is checked
   role by role: a role must be kebab-case, its tools a non-empty list, and each tool must match the tool pattern
   (`SEOrchestratorConfigInvalidCiRoles` names the faulty role or tool). `workflow` names the workflow pack the
   project's tickets run, a kebab-case name, absent unless written (`SEOrchestratorConfigInvalidWorkflow`). `routing`
   maps each agent kind to a kebab-case AI tool, absent unless written, and a key or tool of the wrong shape is refused
   (`SEOrchestratorConfigInvalidRouting`). `sandbox` takes the one value of `SandboxRequirement`
   ([`orchestrator/enums.py`](orchestrator/enums.py)), `required`, absent unless written, and `validate_sandbox` refuses
   any other value (`SEOrchestratorConfigInvalidSandbox`). Only the shape is checked here: the check of each tool against `ai-tools`
   and the behaviour of the routing belong to the adapters. Its exceptions derive from
   `SEInvalidOrchestratorConfigException` ([`orchestrator/exception/`](orchestrator/exception/)).
   The two Proposed keys below are read the same way and stay out of `harness.yaml` while unset:
   - **`orchestrator.throttle`** ([`OrchestratorThrottleConfig`](orchestrator/throttle/config.py)) caps the agents of the
     machine across every session: `max-running`, `max-starts-per-minute`, `start-window-s`, `max-hold-s` and
     `wait-limit-s`, each an integer with its own minimum, a boolean refused. Its defaults are 10 running, 10 starts in
     a 60-second window, a 7,200-second hold and a 1,500-second wait, as the bootstrap harness uses them
     ([REQ-T06-28](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)).
     `stricter(other)` combines two settings into the stricter value of each cap and window, where 0 means no cap, so
     a project setting and a stricter local one can be applied together. The throttle models that use it are in
     [`engine/orchestrator/limit/throttle/`](../../engine/orchestrator/limit/throttle/README.md).
   - **`orchestrator.hand-back-wait-s`** is the seconds a hand-back check waits, an integer of at least 1. When it is
     unset, `effective_hand_back_wait_s` returns the default of 1,200 seconds.
   - **`orchestrator.credit`** (Proposed) is the budget of each provider that the one credit check of every session reads
     ([REQ-T06-09](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).
     `validate_credit` hands the mapping to `CreditPolicy` ([`policy.py`](../../engine/orchestrator/limit/credit/policy/policy.py)),
     and a value that is neither a mapping nor a policy, or that the policy refuses, raises
     `SEOrchestratorConfigInvalidCredit`. It is absent unless written. The one-off agent calls wait in the check, as [REQ-T06-22](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md) criterion 1 sets.
   Two runs read these keys from the nearest `harness.yaml`: `AgentRunFactory.create()` reads `orchestrator.throttle`
   through [`ThrottleSettingsReader`](../../../engine/orchestrator/limit/throttle/setting/setting.py) for every run that
   is given no throttle, and the check hook reads `orchestrator.hand-back-wait-s`, through
   `effective_hand_back_wait_s`, when it is given no wait ([`check.py`](../../../module/rule/hook/check/check.py)).
   **No run reads the limits from `harness.yaml` yet.** The progress report builds `OrchestratorConfig()` with the defaults
   when it has no config ([`progress.py`](../../../engine/orchestrator/run/progress/progress.py)). Only the `guard-role` hook
   reads `ci-roles`, by loading the file itself, and it refuses every call when the file is unusable or holds no
   `ci-roles` ([`role.py`](../../../module/rule/hook/guard/role/role.py)).
7. **The hooks section is checked alone.** `RuleHooksConfig` follows the same steps. `format` and `check` are booleans,
   and `fix_rounds` is an integer from `FIX_ROUNDS_MIN` to `FIX_ROUNDS_MAX`, read under the key `max-fix-rounds`, with
   the default 2. `RulesConfig.validate_hooks` accepts it as a mapping or as a model
   ([`rule/hook/config.py`](rule/hook/config.py)).
8. **The budget section is checked alone.** `RuleBudgetConfig` follows the same steps. `session-bytes` and `index-bytes`
   are integers of at least `SESSION_BYTES_MIN` and `INDEX_BYTES_MIN`, a boolean is refused, and `None` takes the
   default, 48,500 and 12,000 bytes, both an assumption for the owner to confirm. `reason` is a non-blank text, stripped,
   and `None` keeps it absent. No check runs across the two limits and the reason, so a raised limit without a reason is
   valid in the model. `RulesConfig.validate_budget` accepts the section as a mapping or as a model
   ([`rule/budget/config.py`](rule/budget/config.py)).
9. **The gui section is checked last, interface by interface.** `HarnessConfig.validate_gui` leaves the section to
   `GuiConfig`, which checks each `states` item against `STATE_PATTERN` and refuses a repeated one, checks
   `default-language` against `LANGUAGE_PATTERN` and refuses two interfaces with the same name. Each `InterfaceConfig`
   checks its name, its kind, its themes, its design tokens and its screens owner with its own exception. Its `devices`
   are a `DeviceConfig` each: `DeviceConfig.validate_size` runs before the key check and fills the width and the height of
   a default device from `DEFAULTS_PX`, so the missing size of `mobile` is not reported. A device of any other name that
   gives no size is refused with `SEDeviceConfigNoSize`. `GuiConfig.is_declared` is `True` when one interface is listed,
   which is the switch of the capability. Its `mockups` and `screenshots` are `PictureConfig` subsections, each with a
   folder that is a safe relative path, or the default below the specifications
   ([`interface/gui/config.py`](interface/gui/config.py), [`interface/config.py`](interface/config.py),
   [`interface/device/config.py`](interface/device/config.py), [`interface/picture/config.py`](interface/picture/config.py)).
10. **The models never log.** They raise, and the code that calls them logs the error at `ERROR` before it exits
   ([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)). They import
   only `hscaffold.model` and `hscaffold.core.exception`, and no `@classmethod` is written: validators take `cls` as the
   first argument of `field_validator`, which the project's ruff configuration allows.

The enums of each section sit in its folder's `enums.py`: [`git/enums.py`](git/enums.py),
[`ai/tool/enums.py`](ai/tool/enums.py) and [`pm/enums.py`](pm/enums.py), each a
`StrEnum` marked `@unique`.

### The optional git.pipeline section

`git.pipeline` is an optional section of `git`, read by [`PipelineConfig`](git/pipeline/config.py). Leaving it out keeps
today's pipeline: the model's `is_empty()` is true, and the render adds no job (D47). It has these keys:

| Key | Type | Rule |
| --- | --- | --- |
| `images` | a list of `name`, `file` and `context` ([`PipelineImage`](git/pipeline/image/image.py)) | Each `file` and `context` is a relative path with no `..` segment. A bad list is refused. |
| `sign-command` | a command | Set only with an image: without one, `SEPipelineConfigNoImage` is raised. |
| `scan-command` | a command | Set only with an image, as `sign-command` is. |
| `api-documents` | a list of `path`, `export-command` and `seed-variable` ([`ApiDocument`](git/pipeline/document/document.py)) | Each path is relative, and the variable names the seed the export reads. |
| `front-ends` | a list of relative folders | Comes together with `playwright-command`, or `SEPipelineConfigNoPlaywright` is raised. |
| `stack-files` | a list of relative paths | Each one has no `..` segment, and a change to one runs Playwright. |
| `playwright-command` | a command | Set with `front-ends`, and never on its own. |

**The rules.**

- A section that turns on no safeguard (no image, no API document and no front end) is the same as no section.
- A command is stripped, and an empty one is refused.
- A path is a relative POSIX path. Absolute paths and `..` are refused, so a project cannot point the pipeline outside
  its own files.
- The two dependencies are checked together in one `model_validator`, so a file that sets a command with no image, or
  Playwright with no front end, is refused before anything is rendered.

### The gui.adopt section (Proposed)

The `gui.adopt` section of `harness.yaml` tells `adopt` how to start and drive a graphical application so that its screens
can be found (UC-F10-06). It is read by `AdoptConfig` ([`interface/adopt/config.py`](interface/adopt/config.py)) and
its accounts by `AccountConfig` ([`interface/adopt/account/config.py`](interface/adopt/account/config.py)). Its keys are
Proposed, and the section is optional: without `start-command` the screen step has nothing to start.

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `start-command` | Text | none | The command that starts the application, a non-empty text |
| `base-url` | Text | none | The address of the application |
| `accounts[]` | List | none | The test accounts the screens are reached with, each a mapping with the keys below |
| `accounts[].name` | Text | none | The name of the account, unique in the list |
| `accounts[].role` | Text | none | The role the account has in the application, optional |
| `accounts[].kind` | `test` or `real` | none | Whether the account is a test account (`AccountKind`) |
| `accounts[].credential-key` | Text | none | The keyring entry or environment variable that holds the credential of the account |
| `max-screens` | Whole number | `50` | The most screens to find, and so the most links to follow. At least one |
| `start-timeout-s` | Seconds | `120` | The seconds the application may take to start |

**Business logic**

- **A credential-key names an entry, never a secret.** The value of `credential-key` is the name of an entry of the
  keyring or of a variable, and the secret itself is never written in `harness.yaml`, never logged and never shown
  ([REQ-T08-03](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
  A value that is not the name of an entry is refused with `SEAccountConfigInvalidCredentialKey`.
- **Test accounts only.** An account is driven only when its `kind` is `test`
  ([BR-F10-06](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- **The limit is a whole number.** `max-screens` must be a whole number of at least one, and `start-command` a non-empty
  text, as their exceptions say .

### The orchestrator.notify section (Proposed)

The `notify` section of `orchestrator` is `OrchestratorNotifyConfig`. It holds one key, `sinks`, a non-empty
list, and the constant `TIMEOUT_S`, the 10 seconds the engine waits for a sink. Each sink is a
`NotifySinkConfig` whose keys depend on its kind, and `sinks_for(event)` returns, in the order written, the
sinks that list the event. The models only describe the section: the engine runs the sinks, as [REQ-T06-25](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md) sets.

```mermaid
flowchart TD
    A[orchestrator.notify in harness.yaml] --> B[OrchestratorNotifyConfig: sinks, at least one]
    B --> C[sinks_for: the sinks that list the event]
    C --> D{kind}
    D -->|command| E[command: a program and its arguments]
    D -->|webhook| F[url-key: a keyring entry holding the address]
    E --> G[The engine waits at most 10 seconds]
    F --> G
```

1. **The section is checked.** `validate_sinks` refuses an empty or non-list value and names only its type,
   since a misplaced value may be a webhook address ([`orchestrator/notify/config.py`](orchestrator/notify/config.py)).
2. **A sink's keys match its kind.** `validate_kind_keys` requires a `command` sink to have a `command` and no
   `url-key`, and a `webhook` sink a `url-key` and no `command`. Its serialiser leaves out the keys of the other
   kind ([`orchestrator/notify/sink/config.py`](orchestrator/notify/sink/config.py)).
3. **The address is never in the file.** `url-key` must be a kebab-case keyring entry name, and a refused value
   is never quoted, since it may be an address ([REQ-T08-03](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
4. **The events are fixed.** `events` lists each `NotifyEvent` once. The twelve events are the moments of a
   ticket or a run that need the person ([`orchestrator/notify/enums.py`](orchestrator/notify/enums.py)).

### The release section

`release` describes what a release builds: the artefacts of the project and the folder they are written to. It is read by
the artefact steps of [`module/board/release/artefact/`](../../../module/board/release/artefact/), which render the build
steps of each artefact, archive the files and write their checksums. The release flow that calls those steps comes with
T9.66.
([REQ-T02-07](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md),
[BR-F6-11](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)).
The section is optional: without it a release builds nothing. A file without `release` is read as before: `HarnessConfig.release`
is `None`, and no other key changes. Its model is [`release/config.py`](release/config.py), and each artefact is a
[`ReleaseArtefactConfig`](release/artefact/config.py).

`definitions-file` names the Markdown page that defines the releases, [`ReleaseConfig.DEFINITIONS_FILE_DEFAULT`](release/config.py),
which is `docs/specs/00-vision/roadmap/releases.md` when the key is left out. The page is a page of the project's
specifications, as [D62](../../../../../docs/specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md)
sets it, and the model only checks that the path is a relative `.md` file inside the project.

The artefacts are checked when the file is read: no two share a name, and each one's kind-specific keys are checked by
[`ReleaseArtefactConfig`](release/artefact/config.py), which refuses a `package` without a `pack` and any key that
another kind takes. The model's shape is in [E-F6-05](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md),
and the artefacts a language pack builds are in [REQ-T02-07](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md).

```yaml
release:
  artefacts-dir: artefacts
  artefacts:
    - name: harness-scaffold
      kind: package
      pack: python
      folder: .
    - name: harness-image
      kind: image
      image: harness-scaffold
      dockerfile: docker/Dockerfile
      context: .
    - name: harness-tool
      kind: binary
      command: make dist
      outputs: [dist/harness-tool]
    - name: docs
      kind: archive
      paths: [docs/**/*.md, README.md]

languages:
  - id: generic
    release:
      version:
        command: uv version --bump patch
      build:
        command: uv build
      files: ["dist/*.whl", "dist/*.tar.gz"]
```

The keys of each kind of artefact:

| Kind | Keys it reads | What the build step runs |
| --- | --- | --- |
| `package` | `pack` (the id of the language pack that builds it), `folder` | The build command of the pack, in `folder`. The pack is required |
| `image` | `image`, `registry`, `dockerfile`, `context` | `docker buildx build --file <dockerfile> --tag <image>:<version> <context>`, with `Dockerfile` and `.` by default |
| `binary` | `command`, `outputs`, `folder` | `command` in `folder`, then `outputs` copied under their versioned names |
| `archive` | `paths` | No step: a `.tar.gz` and a `.zip` of the files the `paths` match |

Every artefact also takes `name` and `kind`, and may take `publish-to` (the index or registry it is published to) and
`credential-key` (the name of a secret of the host, never the secret itself). Publication is T9.66's: these two keys are
read there, not by the build.

A `languages` entry takes a `release` mapping, next to its `id` and `toolchain`, and the commands of its pack's release:
`version` writes the version into the packages of the pack, `build` builds the package and `publish` publishes its
files. A command is one command line, run in `working-folder`, `.` by default; `files` lists the patterns of the files
the build makes, which the checksums then cover.

Only a pack that takes commands accepts a `release` mapping: the `generic` pack does, so the example above uses it. The
Python and TypeScript packs give their own commands, and an entry of theirs with a `release` mapping is refused with
`SELanguagePackCommandsRefusedError`.

### The qa section

`qa` configures the QA module of [`module/qa/`](../../../module/qa/README.md), the fleet that plays the scenarios of a
release and of a fix. It is read by the commit run, which starts the test environment of each commit it judges
(UC-F6-09, BR-F6-09). The section is optional, and the module is on only when `modules.qa` is `true`. Without the
`build-environment` key the commit run is not set up, so its verdict does not pass. Its model is
[`QaConfig`](module/qa/config.py), and the keys follow
[I-T01-02](../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).

```yaml
modules:
  qa: true
qa:
  build-environment: [python, env.py]
```

- **`build-environment`** is the command, given as a list of arguments, that starts the test environment of a commit.
  It must be a non-empty list of non-blank strings. The commit is appended last to the arguments, so the command above
  runs as `python env.py <commit>`, and the commit is also given as the environment variable
  `HSCAFFOLD_COMMIT`. The command runs in the project folder, and it must print one JSON line with `address` and `build`,
  and optionally `contract`, as described in [`module/qa/`](../../../module/qa/README.md).

Other values than a list of strings are refused with `SEQaConfigInvalidBuildEnvironment`, which names the key and
gives an example of the form to write.

### The optional packs section

`packs` lists the pack indexes of the project, in the order they are read. A pack named without its Git URL is looked up
in them, and the first index that holds the name answers ([REQ-T01-11](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md),
[D61](../../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).
The section is optional, and its model is [`PacksConfig`](harness/pack/config.py). Each entry of its `index` list is a
[`PackIndexConfig`](harness/pack/index/index.py), and the keys follow
[I-T01-02](../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).

```yaml
packs:
  index:
    - url: https://example.com/team/pack-index.git
      tag: v1.0.0
```

- **`url`** is the Git URL or the path of the index repository. It must have no whitespace and no credential, and a
  credential is refused without being quoted.
- **`tag`** is the pinned tag of the index. It is a non-empty string without whitespace, and the index is read at this
  tag only. A tag that is unsigned or does not verify is refused.
- **Each URL is listed once.** A repeated URL is refused with `SEPacksConfigInvalidIndex`, so an index is never read twice.
- **The order is the resolution order.** The first index of the list that holds a name answers for it, and the
  indexes after it are not read for that name.

Its entries are refused with `SEPackIndexConfigInvalidUrl` and `SEPackIndexConfigInvalidTag`, which name the key.

## 🚨 Exceptions

Every exception of a section is in the `exception/` folder of its entity, in one grouped file whose first class is the base of the section. Each base derives from `SEInvalidHarnessConfigException`, which derives from `SEInvalidModelException`, so a caller catches the whole file, one section or one field. The exit code of each is `2`, a usage error. Each message says what was given and what to do.

| Exception | File | Raised when |
| --- | --- | --- |
| `SEInvalidAiToolConfigException` | [`ai_tool_config_exceptions.py`](ai/tool/exception/ai_tool_config_exceptions.py) | Base of the section: base class of every exception raised while validating an entry of `ai-tools`. |
| `SEAiToolConfigInvalidId` | [`ai_tool_config_exceptions.py`](ai/tool/exception/ai_tool_config_exceptions.py) | Raised when `ai-tools.id` is invalid. |
| `SEAiToolConfigInvalidScope` | [`ai_tool_config_exceptions.py`](ai/tool/exception/ai_tool_config_exceptions.py) | Raised when `ai-tools.scope` is invalid. |
| `SEInvalidGitConfigException` | [`git_config_exceptions.py`](git/exception/git_config_exceptions.py) | Base of the section: base class of every exception raised while validating the git section of harness.yaml. |
| `SEGitConfigInvalidAutomergeLabel` | [`git_config_exceptions.py`](git/exception/git_config_exceptions.py) | Raised when the `git.automerge-label` of harness.yaml is invalid. |
| `SEGitConfigInvalidDevelopmentBranch` | [`git_config_exceptions.py`](git/exception/git_config_exceptions.py) | Raised when the `git.development-branch` of harness.yaml is invalid. |
| `SEGitConfigInvalidHost` | [`git_config_exceptions.py`](git/exception/git_config_exceptions.py) | Raised when the `git.host` of harness.yaml is invalid. |
| `SEInvalidReleaseConfigException` | [`release_config_exceptions.py`](release/exception/release_config_exceptions.py) | Base of the section: base class of every exception raised while validating the release section of harness.yaml. |
| `SEReleaseConfigInvalidArtefacts` | [`release_config_exceptions.py`](release/exception/release_config_exceptions.py) | Raised when `release.artefacts` is not a list, or when two artefacts share a name. |
| `SEReleaseConfigInvalidArtefactsDir` | [`release_config_exceptions.py`](release/exception/release_config_exceptions.py) | Raised when `release.artefacts-dir` is not a relative folder inside the project. |
| `SEReleaseConfigInvalidDefinitionsFile` | [`release_config_exceptions.py`](release/exception/release_config_exceptions.py) | Raised when `release.definitions-file` is not a relative `.md` path inside the project. |
| `SEInvalidReleaseArtefactConfigException` | [`release_artefact_config_exceptions.py`](release/artefact/exception/release_artefact_config_exceptions.py) | Base of the section: base class of every exception raised while validating an item of `release.artefacts`. |
| `SEReleaseArtefactConfigInvalidCommand` | [`release_artefact_config_exceptions.py`](release/artefact/exception/release_artefact_config_exceptions.py) | Raised when `release.artefacts.command` is not one command line, or holds a line break, an unclosed quote or a shell operator. |
| `SEReleaseArtefactConfigInvalidKind` | [`release_artefact_config_exceptions.py`](release/artefact/exception/release_artefact_config_exceptions.py) | Raised when `release.artefacts.kind` is not `package`, `image`, `binary` or `archive`. |
| `SEReleaseArtefactConfigInvalidName` | [`release_artefact_config_exceptions.py`](release/artefact/exception/release_artefact_config_exceptions.py) | Raised when `release.artefacts.name` is empty, does not match the pattern, or is `all` or `none`. |
| `SEReleaseArtefactConfigInvalidPath` | [`release_artefact_config_exceptions.py`](release/artefact/exception/release_artefact_config_exceptions.py) | Raised when `folder`, `dockerfile` or `context` is not a relative path inside the project. |
| `SEReleaseArtefactConfigInvalidPaths` | [`release_artefact_config_exceptions.py`](release/artefact/exception/release_artefact_config_exceptions.py) | Raised when `outputs` or `paths` is not a list of relative paths inside the project. |
| `SEReleaseArtefactConfigInvalidText` | [`release_artefact_config_exceptions.py`](release/artefact/exception/release_artefact_config_exceptions.py) | Raised when `pack`, `publish-to`, `credential-key`, `image` or `registry` is not a non-empty string. |
| `SEReleaseArtefactConfigKindMismatch` | [`release_artefact_config_exceptions.py`](release/artefact/exception/release_artefact_config_exceptions.py) | Raised when an artefact lacks a setting its kind needs, or holds a setting of another kind. |
| `SEInvalidSpecsConfigException` | [`specs_config_exceptions.py`](spec/exception/specs_config_exceptions.py) | Base of the section: base class of every exception raised while validating the specs section of harness.yaml. |
| `SESpecsConfigInvalidChangeFormat` | [`specs_config_exceptions.py`](spec/exception/specs_config_exceptions.py) | Raised when `specs.change-format` is neither `in-place` nor `delta`. |
| `SESpecsConfigInvalidOwners` | [`specs_config_exceptions.py`](spec/exception/specs_config_exceptions.py) | Raised when `specs.owners` is not a mapping of code folders to feature or technical owners. |
| `SESpecsConfigInvalidRetro` | [`specs_config_exceptions.py`](spec/exception/specs_config_exceptions.py) | Raised when `specs.retro` is not a mapping. |
| `SEGitConfigInvalidMainBranch` | [`git_config_exceptions.py`](git/exception/git_config_exceptions.py) | Raised when the `git.main-branch` of harness.yaml is invalid. |
| `SEGitConfigInvalidRebaseAfterMerge` | [`git_config_exceptions.py`](git/exception/git_config_exceptions.py) | Raised when the `git.rebase-after-merge` of harness.yaml is neither `true` nor `false`. |
| `SEGitConfigInvalidRepository` | [`git_config_exceptions.py`](git/exception/git_config_exceptions.py) | Raised when the `git.repository` of harness.yaml is invalid. |
| `SEGitConfigInvalidTestShards` | [`git_config_exceptions.py`](git/exception/git_config_exceptions.py) | Raised when the `git.test-shards` of harness.yaml is not a whole number of at least 1. |
| `SEGitConfigInvalidSite` | [`git_config_exceptions.py`](git/exception/git_config_exceptions.py) | Raised when the `git.site` of harness.yaml is invalid. |
| `SEGitConfigSameBranches` | [`git_config_exceptions.py`](git/exception/git_config_exceptions.py) | Raised when the main and development branches of harness.yaml are the same. |
| `SEInvalidHarnessConfigException` | [`harness_config_exceptions.py`](harness/config/exception/harness_config_exceptions.py) | Base of the section: base class of every exception raised while validating harness.yaml. |
| `SEHarnessConfigCredential` | [`harness_config_exceptions.py`](harness/config/exception/harness_config_exceptions.py) | Raised when harness.yaml holds a credential instead of a keyring entry name. |
| `SEHarnessConfigInvalidAiTools` | [`harness_config_exceptions.py`](harness/config/exception/harness_config_exceptions.py) | Raised when the `ai-tools` of harness.yaml is invalid. |
| `SEHarnessConfigInvalidLanguages` | [`harness_config_exceptions.py`](harness/config/exception/harness_config_exceptions.py) | Raised when the `languages` of harness.yaml is invalid. |
| `SEHarnessConfigInvalidSection` | [`harness_config_exceptions.py`](harness/config/exception/harness_config_exceptions.py) | Raised when a section of harness.yaml is not a mapping. |
| `SEInvalidCaptureConfigException` | [`capture_config_exceptions.py`](interface/capture/exception/capture_config_exceptions.py) | Base of the section: base class of every exception raised while validating `gui.capture`. |
| `SECaptureConfigInvalidClock` | [`capture_config_exceptions.py`](interface/capture/exception/capture_config_exceptions.py) | Raised when `gui.capture.clock` is not a UTC instant such as `2026-01-15T09:00:00Z`. |
| `SECaptureConfigInvalidDriver` | [`capture_config_exceptions.py`](interface/capture/exception/capture_config_exceptions.py) | Raised when `gui.capture.driver` is not the name of a capture driver. |
| `SECaptureConfigInvalidLocale` | [`capture_config_exceptions.py`](interface/capture/exception/capture_config_exceptions.py) | Raised when `gui.capture.locale` is not a locale code. |
| `SECaptureConfigInvalidTimeoutS` | [`capture_config_exceptions.py`](interface/capture/exception/capture_config_exceptions.py) | Raised when `gui.capture.timeout-s` is not a whole number of seconds of at least 1. |
| `SECaptureConfigInvalidTimezone` | [`capture_config_exceptions.py`](interface/capture/exception/capture_config_exceptions.py) | Raised when `gui.capture.timezone` is not a time zone name. |
| `SEInvalidInterfaceConfigException` | [`interface_config_exceptions.py`](interface/exception/interface_config_exceptions.py) | Base of the section: base class of every exception raised while validating a `gui.interfaces` entry. |
| `SEInterfaceConfigInvalidDesignTokens` | [`interface_config_exceptions.py`](interface/exception/interface_config_exceptions.py) | Raised when `gui.interfaces.design-tokens` is not a safe relative path. |
| `SEInterfaceConfigInvalidDevices` | [`interface_config_exceptions.py`](interface/exception/interface_config_exceptions.py) | Raised when `gui.interfaces.devices` is not a non-empty list of devices with distinct names. |
| `SEInterfaceConfigInvalidEngine` | [`interface_config_exceptions.py`](interface/exception/interface_config_exceptions.py) | Raised when `gui.interfaces.engine` is not `browser`, `electron`, `native` or `tauri`. |
| `SEInterfaceConfigInvalidKind` | [`interface_config_exceptions.py`](interface/exception/interface_config_exceptions.py) | Raised when `gui.interfaces.kind` is not `desktop`, `mobile` or `web`. |
| `SEInterfaceConfigInvalidName` | [`interface_config_exceptions.py`](interface/exception/interface_config_exceptions.py) | Raised when `gui.interfaces.name` is not letters, digits and hyphens. |
| `SEInterfaceConfigInvalidScreensOwner` | [`interface_config_exceptions.py`](interface/exception/interface_config_exceptions.py) | Raised when `gui.interfaces.screens-owner` is not a capability or a ticket. |
| `SEInterfaceConfigInvalidThemes` | [`interface_config_exceptions.py`](interface/exception/interface_config_exceptions.py) | Raised when `gui.interfaces.themes` is not a non-empty list of distinct names. |
| `SEInvalidDeviceConfigException` | [`device_config_exceptions.py`](interface/device/exception/device_config_exceptions.py) | Base of the section: base class of every exception raised while validating a `gui.interfaces.devices` entry. |
| `SEDeviceConfigInvalidHeightPx` | [`device_config_exceptions.py`](interface/device/exception/device_config_exceptions.py) | Raised when `gui.interfaces.devices.height-px` is not a whole number of at least one. |
| `SEDeviceConfigInvalidMobile` | [`device_config_exceptions.py`](interface/device/exception/device_config_exceptions.py) | Raised when `gui.interfaces.devices.mobile` is not a boolean. |
| `SEDeviceConfigInvalidName` | [`device_config_exceptions.py`](interface/device/exception/device_config_exceptions.py) | Raised when `gui.interfaces.devices.name` is not letters, digits and hyphens. |
| `SEDeviceConfigInvalidScaleFactor` | [`device_config_exceptions.py`](interface/device/exception/device_config_exceptions.py) | Raised when `gui.interfaces.devices.scale-factor` is not a number greater than zero. |
| `SEDeviceConfigInvalidWidthPx` | [`device_config_exceptions.py`](interface/device/exception/device_config_exceptions.py) | Raised when `gui.interfaces.devices.width-px` is not a whole number of at least one. |
| `SEDeviceConfigNoSize` | [`device_config_exceptions.py`](interface/device/exception/device_config_exceptions.py) | Raised when a device that is not `mobile`, `tablet` or `desktop` gives no width or no height. |
| `SEInvalidGuiConfigException` | [`gui_config_exceptions.py`](interface/gui/exception/gui_config_exceptions.py) | Base of the section: base class of every exception raised while validating `gui`. |
| `SEGuiConfigInvalidDefaultLanguage` | [`gui_config_exceptions.py`](interface/gui/exception/gui_config_exceptions.py) | Raised when `gui.default-language` is not a language code. |
| `SEGuiConfigInvalidInterfaces` | [`gui_config_exceptions.py`](interface/gui/exception/gui_config_exceptions.py) | Raised when `gui.interfaces` is not a list of interfaces with distinct names. |
| `SEGuiConfigInvalidStates` | [`gui_config_exceptions.py`](interface/gui/exception/gui_config_exceptions.py) | Raised when `gui.states` is not a non-empty list of distinct state names. |
| `SEInvalidPictureConfigException` | [`picture_config_exceptions.py`](interface/picture/exception/picture_config_exceptions.py) | Base of the section: base class of every exception raised while validating a picture folder. |
| `SEPictureConfigInvalidFolder` | [`picture_config_exceptions.py`](interface/picture/exception/picture_config_exceptions.py) | Raised when the `folder` of `gui.mockups` or `gui.screenshots` is not a safe relative path. |
| `SEHarnessConfigInvalidTelemetry` | [`harness_config_exceptions.py`](harness/config/exception/harness_config_exceptions.py) | Raised when the `telemetry` of harness.yaml is not true or false. |
| `SEHarnessConfigMissingKey` | [`harness_config_exceptions.py`](harness/config/exception/harness_config_exceptions.py) | Raised when a required key of harness.yaml is absent. |
| `SEHarnessConfigUnknownKey` | [`harness_config_exceptions.py`](harness/config/exception/harness_config_exceptions.py) | Raised when harness.yaml holds a key the schema does not know. |
| `SEInvalidLanguageConfigException` | [`language_config_exceptions.py`](language/exception/language_config_exceptions.py) | Base of the section: base class of every exception raised while validating an entry of `languages`. |
| `SELanguageCommandConfigInvalidCommand` | [`language_command_config_exceptions.py`](language/command/exception/language_command_config_exceptions.py) | Raised when `languages.commands.command` is invalid. |
| `SELanguageCommandConfigInvalidWorkingFolder` | [`language_command_config_exceptions.py`](language/command/exception/language_command_config_exceptions.py) | Raised when `languages.commands.working-folder` is invalid. |
| `SEInvalidLanguageCommandConfigException` | [`language_command_config_exceptions.py`](language/command/exception/language_command_config_exceptions.py) | Base of the command section: base class of every exception raised while validating a command of `languages`. |
| `SELanguageConfigInvalidCommands` | [`language_config_exceptions.py`](language/exception/language_config_exceptions.py) | Raised when `languages.commands` is not a mapping of known command names. |
| `SELanguageConfigInvalidId` | [`language_config_exceptions.py`](language/exception/language_config_exceptions.py) | Raised when `languages.id` is invalid. |
| `SELanguageConfigInvalidToolchain` | [`language_config_exceptions.py`](language/exception/language_config_exceptions.py) | Raised when `languages.toolchain` is invalid. |
| `SEPackToolchainsInvalidPackId` | [`pack_toolchains_exceptions.py`](language/toolchain/exception/pack_toolchains_exceptions.py) | Raised when the pack id of a pack's toolchains is invalid. |
| `SEPackToolchainsInvalidToolchains` | [`pack_toolchains_exceptions.py`](language/toolchain/exception/pack_toolchains_exceptions.py) | Raised when the toolchains of a pack are not a non-empty list of names. |
| `SEApprovalStepInvalidKind` | [`approval_step_exceptions.py`](team/step/exception/approval_step_exceptions.py) | Raised when the kind of an approval step is not `plan`, `push` or `release`. |
| `SEApprovalStepInvalidRoles` | [`approval_step_exceptions.py`](team/step/exception/approval_step_exceptions.py) | Raised when the roles of an approval step are not a non-empty list of names. |
| `SELanguageConfigUnknownToolchain` | [`language_config_exceptions.py`](language/exception/language_config_exceptions.py) | Raised when `languages.toolchain` is not one of the toolchains its pack declares. |
| `SEInvalidModulesConfigException` | [`modules_config_exceptions.py`](module/exception/modules_config_exceptions.py) | Base of the section: base class of every exception raised while validating `modules`. |
| `SEModulesConfigInvalidFlag` | [`modules_config_exceptions.py`](module/exception/modules_config_exceptions.py) | Raised when a flag of `modules` is neither true nor false. |
| `SEInvalidOrchestratorConfigException` | [`orchestrator_config_exceptions.py`](orchestrator/exception/orchestrator_config_exceptions.py) | Base of the section: base class of every exception raised while validating the orchestrator section of harness.yaml. |
| `SEOrchestratorConfigInvalidCredit` | [`orchestrator_config_exceptions.py`](orchestrator/exception/orchestrator_config_exceptions.py) | Raised when the `orchestrator.credit` of harness.yaml is invalid. |
| `SEOrchestratorConfigInvalidCiRoles` | [`orchestrator_config_exceptions.py`](orchestrator/exception/orchestrator_config_exceptions.py) | Raised when the `orchestrator.ci-roles` of harness.yaml is invalid. |
| `SEOrchestratorConfigInvalidMaxAgents` | [`orchestrator_config_exceptions.py`](orchestrator/exception/orchestrator_config_exceptions.py) | Raised when the `orchestrator.max-agents` of harness.yaml is invalid. |
| `SEOrchestratorConfigInvalidMaxCpuPercent` | [`orchestrator_config_exceptions.py`](orchestrator/exception/orchestrator_config_exceptions.py) | Raised when the `orchestrator.max-cpu-percent` of harness.yaml is invalid. |
| `SEOrchestratorConfigInvalidMaxMemoryPercent` | [`orchestrator_config_exceptions.py`](orchestrator/exception/orchestrator_config_exceptions.py) | Raised when the `orchestrator.max-memory-percent` of harness.yaml is invalid. |
| `SEOrchestratorConfigInvalidReportInterval` | [`orchestrator_config_exceptions.py`](orchestrator/exception/orchestrator_config_exceptions.py) | Raised when the `orchestrator.report-interval-s` of harness.yaml is invalid. |
| `SEOrchestratorConfigInvalidStallAfter` | [`orchestrator_config_exceptions.py`](orchestrator/exception/orchestrator_config_exceptions.py) | Raised when the `orchestrator.stall-after-s` of harness.yaml is invalid. |
| `SEOrchestratorConfigInvalidRouting` | [`orchestrator_config_exceptions.py`](orchestrator/exception/orchestrator_config_exceptions.py) | Raised when the `orchestrator.routing` of harness.yaml is invalid. |
| `SEOrchestratorConfigInvalidSandbox` | [`orchestrator_config_exceptions.py`](orchestrator/exception/orchestrator_config_exceptions.py) | Raised when the `orchestrator.sandbox` of harness.yaml is not `required`. |
| `SEOrchestratorConfigInvalidWorkflow` | [`orchestrator_config_exceptions.py`](orchestrator/exception/orchestrator_config_exceptions.py) | Raised when the `orchestrator.workflow` of harness.yaml is invalid. |
| `SEOrchestratorConfigInvalidHandBackWait` | [`orchestrator_config_exceptions.py`](orchestrator/exception/orchestrator_config_exceptions.py) | Raised when the `orchestrator.hand-back-wait-s` of harness.yaml is invalid. |
| `SEInvalidProjectManagementConfigException` | [`project_management_config_exceptions.py`](pm/exception/project_management_config_exceptions.py) | Base of the section: base class of every exception raised while validating `project-management`. |
| `SEProjectManagementConfigInvalidProject` | [`project_management_config_exceptions.py`](pm/exception/project_management_config_exceptions.py) | Raised when `project-management.project` is invalid. |
| `SEProjectManagementConfigInvalidSite` | [`project_management_config_exceptions.py`](pm/exception/project_management_config_exceptions.py) | Raised when `project-management.site` is invalid. |
| `SEProjectManagementConfigInvalidTool` | [`project_management_config_exceptions.py`](pm/exception/project_management_config_exceptions.py) | Raised when `project-management.tool` is invalid. |
| `SEInvalidProjectConfigException` | [`project_config_exceptions.py`](project/exception/project_config_exceptions.py) | Base of the section: base class of every exception raised while validating the project section of harness.yaml. |
| `SEProjectConfigInvalidDescription` | [`project_config_exceptions.py`](project/exception/project_config_exceptions.py) | Raised when the `project.description` of harness.yaml is invalid. |
| `SEProjectConfigInvalidName` | [`project_config_exceptions.py`](project/exception/project_config_exceptions.py) | Raised when the `project.name` of harness.yaml is invalid. |
| `SEInvalidRulesConfigException` | [`rules_config_exceptions.py`](rule/exception/rules_config_exceptions.py) | Base of the section: base class of every exception raised while validating `rules`. |
| `SERulesConfigInvalidHooks` | [`rules_config_exceptions.py`](rule/exception/rules_config_exceptions.py) | Raised when `rules.hooks` is not a mapping. |
| `SERulesConfigInvalidIdPrefix` | [`rules_config_exceptions.py`](rule/exception/rules_config_exceptions.py) | Raised when `rules.id-prefix` is not upper-case letters and digits starting with a letter. |
| `SERulesConfigInvalidLessonsFile` | [`rules_config_exceptions.py`](rule/exception/rules_config_exceptions.py) | Raised when `rules.lessons-file` is not a relative path inside the repository. |
| `SERulesConfigInvalidIndexPath` | [`rules_config_exceptions.py`](rule/exception/rules_config_exceptions.py) | Raised when `rules.index-path` is not a relative path inside the repository. |
| `SERulesConfigInvalidPagesDir` | [`rules_config_exceptions.py`](rule/exception/rules_config_exceptions.py) | Raised when `rules.pages-dir` is not a relative path inside the repository. |
| `SERulesConfigInvalidRegistryPath` | [`rules_config_exceptions.py`](rule/exception/rules_config_exceptions.py) | Raised when `rules.registry-path` is not a relative path inside the repository. |
| `SERulesConfigInvalidDir` | [`rules_config_exceptions.py`](rule/exception/rules_config_exceptions.py) | Raised when `rules.dir` is not a relative path inside the repository. |
| `SERulesConfigInvalidPacks` | [`rules_config_exceptions.py`](rule/exception/rules_config_exceptions.py) | Raised when `rules.packs` is not a list of valid packs with distinct names. |
| `SERulesConfigInvalidStartSeverity` | [`rules_config_exceptions.py`](rule/exception/rules_config_exceptions.py) | Raised when `rules.start-severity` is neither `warning` nor `error`. |
| `SERulesConfigInvalidStatementLinesMax` | [`rules_config_exceptions.py`](rule/exception/rules_config_exceptions.py) | Raised when `rules.statement-lines-max` is not an integer within its bounds. |
| `SEInvalidRuleHooksConfigException` | [`rule_hooks_config_exceptions.py`](rule/hook/exception/rule_hooks_config_exceptions.py) | Base of the section: base class of every exception raised while validating `rules.hooks`. |
| `SERuleHooksConfigInvalidCheck` | [`rule_hooks_config_exceptions.py`](rule/hook/exception/rule_hooks_config_exceptions.py) | Raised when `rules.hooks.check` is not a boolean. |
| `SERuleHooksConfigInvalidFixRounds` | [`rule_hooks_config_exceptions.py`](rule/hook/exception/rule_hooks_config_exceptions.py) | Raised when `rules.hooks.max-fix-rounds` is not an integer within its bounds. |
| `SERuleHooksConfigInvalidFormat` | [`rule_hooks_config_exceptions.py`](rule/hook/exception/rule_hooks_config_exceptions.py) | Raised when `rules.hooks.format` is not a boolean. |
| `SEInvalidRuleBudgetConfigException` | [`rule_budget_config_exceptions.py`](rule/budget/exception/rule_budget_config_exceptions.py) | Base of the section: base class of every exception raised while validating `rules.budget`. |
| `SERuleBudgetConfigInvalidIndexBytes` | [`rule_budget_config_exceptions.py`](rule/budget/exception/rule_budget_config_exceptions.py) | Raised when `rules.budget.index-bytes` is not an integer of at least its minimum. |
| `SERuleBudgetConfigInvalidReason` | [`rule_budget_config_exceptions.py`](rule/budget/exception/rule_budget_config_exceptions.py) | Raised when `rules.budget.reason` is not a non-blank text. |
| `SERuleBudgetConfigInvalidSessionBytes` | [`rule_budget_config_exceptions.py`](rule/budget/exception/rule_budget_config_exceptions.py) | Raised when `rules.budget.session-bytes` is not an integer of at least its minimum. |

`AiToolConfig.validate_id` accepts every `AiToolId`, `antigravity` included, but its error hint reads "Use one of: claude-code, codex, gemini, cursor." (`ai/tool/config.py`, line 51), which omits `antigravity`.

The two rules across the list of the root are also `SEHarnessConfigInvalidAiTools` and `SEHarnessConfigInvalidLanguages`, raised when an id is listed twice. A toolchain that its pack does not declare raises `SELanguageConfigUnknownToolchain`, from `check_toolchain`, never from the field validators. `HarnessSection.validate_keys` also raises `SEHarnessConfigInvalidSection` for a section that is no mapping.

### The team section

`team` names the people of the project, their roles and the approvers of each kind of step. It is shared, in
`harness.yaml`, and it changes only through a pull request. Two people, two roles and the approvers, as the file writes
them:

```yaml
team:
  people:
    - id: ada-l
      name: Ada Lovelace
      git-account: ada
      roles: [developer, approver]
    - id: alan-t
      name: Alan Turing
      git-account: alan
      roles: [developer]
      pm-account: alan.t
      email: alan@example.org
      active: false
  roles:
    - name: developer
      description: Writes and reviews the code.
    - name: approver
  approvers:
    plan: [approver]
    push: [approver]
    release: [approver]
```

Here `alan-t` has left the project (`active: false`): he is kept in the file, and no check asks for his account. The
roles of a person must be roles of `team.roles`, and each approving role must be one too.

The file is refused when:

- the list of people or of roles is empty, or a role name is given twice;
- an id is not lower-case letters, digits and hyphens, or it is given twice, and so is a git account, whatever its case;
- a person or an approver names a role that `team.roles` does not define;
- an approver list is empty or names a role twice, or an email holds no `@`.

Each refusal names the file, the line and the location of the item, so that a wrong person is found at once.

`TeamApprovers.by_kind()` returns the approving roles as a list of `ApprovalStep` models, one for each kind of step in
the order `plan`, `push` and `release`. Each `ApprovalStep` holds the kind and its roles, so a caller reads the
approvers without a dictionary ([`team/step/step.py`](team/step/step.py)).

### The personal settings

`PersonalSettings` is the personal settings file of the person at a machine. It lives outside every project, under the
person's own configuration folder, so that nothing of it is shared. It has two sections. `team.me` is the id of the
person at this machine, which must be an id of `team.people`. `method` is the person's own level of the method, read
by [`PersonalMethod`](personal/method/method.py): the name of the workflow pack (`workflow`), the folder of the personal
overrides (`overrides-dir`), and the personal rule files (`rules`). Each path of `method` is absolute or starts with
`~`, and each rule file is a YAML file. Credentials never go into it, and no value of it is logged
([BR-F9-06](../../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md),
[E-F9-05](../../../../../docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)).

Each personal method is one level of the method on the person's own tickets, as decided by
[D61](../../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
and [REQ-T01-14](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md).
A resolved variant is what that level changes, as a set of models that never hold a raw dictionary:

- [`PersonalVariant`](personal/variant/variant.py) gathers the parts, the briefs and the workflow pack of the variant.
  It is frozen and forbids extra keys, and its `empty` property tells whether the variant changes nothing.
- [`VariantPart`](personal/variant/part/part.py) is one part, of the kind [`VariantPartKind`](personal/variant/enums.py)
  gives: an `override` of a file of the project's method, a `rule`, or the `workflow` pack the person chose. A part
  names a file below the overrides folder with `/`, never an absolute, home or `..` path. It carries a `sha256` hash
  of the file, except for an installed workflow pack, and a `version` only for a workflow pack.
- [`VariantBrief`](personal/variant/brief/brief.py) is the personal text added to the brief of one agent kind.

The errors of these models are under [`personal/`](personal/exception/personal_settings_exceptions.py),
[`personal/method/`](personal/method/exception/personal_method_exceptions.py) and
[`personal/variant/`](personal/variant/exception/personal_variant_exceptions.py), each a subclass of its family's
invalid exception: an invalid method (`SEPersonalMethodInvalidWorkflow`, `SEPersonalMethodInvalidOverridesDir`,
`SEPersonalMethodInvalidRules`), an invalid part (`SEVariantPartInvalidKind`, `SEVariantPartInvalidName`,
`SEVariantPartMissingHash`...) and an invalid brief (`SEVariantBriefInvalidKind`, `SEVariantBriefInvalidText`).

### Company models

`CompanyReference` names a company repository and the commit or version it is pinned to. `CompanyConfig` is the parsed
company `harness.yaml`, with its `locked` keys. `HarnessConfig.extends` holds the reference of the company the project
extends, when it extends one (D61, [`REQ-T01-13`](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md), [`E-F3-04`](../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)).

## 🕸️ Code graph

![Code graph of model/config](.graphify/graph.svg)

The graph draws every class and function of this folder as a node, grouped by community. A solid edge is a call or an
inheritance, and a dashed edge is a link the analysis infers. The most connected nodes are
`SEInvalidHarnessConfigException`, `HarnessSection`, `RulesConfig` and `HarnessConfig`. Redraw it with:

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/core/config
```

## 📁 Structure

```text
config/
├── __init__.py         # Package marker, no code
├── harness_section.py  # HarnessSection, the base of every section and its key checks
├── ai/
│   └── tool/           # AiToolConfig, one entry of the ai-tools list
│       ├── config.py   # Id and scope
│       ├── enums.py    # AiToolId and AiToolScope
│       └── exception/  # The errors of an AI tool entry
├── git/                # GitConfig, the git section
│   ├── config.py       # Host, branches, their name rules and the test shards
│   ├── enums.py        # GitHost, the hosts the engine knows
│   └── exception/      # The errors of the git section
├── harness/
│   └── config/         # HarnessConfig, the whole of harness.yaml
│       ├── config.py   # The root model and its list and rule checks
│       └── exception/  # The errors of the root, grouped by family
├── interface/          # InterfaceConfig, one graphical interface of the gui section
│   ├── config.py       # Name, kind, themes, design tokens and screens owner, with their checks
│   ├── enums.py        # InterfaceEngine, the engines that show a screen, and InterfaceKind, desktop, mobile or web
│   ├── capture/        # CaptureConfig, the gui.capture section
│   │   ├── config.py   # The clock, locale, time zone and timeout, with their checks
│   │   └── exception/  # The errors of the capture settings
│   ├── device/         # DeviceConfig, one device a screen is drawn on
│   │   ├── config.py   # Name, size, scale factor and touch flag, with the default sizes
│   │   └── exception/  # The errors of a device
│   ├── exception/      # The errors of an interface
│   ├── gui/            # GuiConfig, the gui section
│   │   ├── config.py   # Interfaces, states and default language
│   │   └── exception/  # The errors of the gui section
│   └── picture/        # PictureConfig, the folder of the mock-ups and the screenshots
│       ├── config.py   # The folder, a safe relative path or the default
│       ├── exception/  # The errors of a picture folder
│       ├── mockup/     # MockupConfig, the gui.mockups section
│       │   └── config.py
│       └── screenshot/ # ScreenshotConfig, the gui.screenshots section
│           └── config.py
├── team/               # TeamConfig, the team section, with its people, roles and approvers
│   ├── config.py       # The people, the roles and the approvers, with their checks
│   ├── approver/       # TeamApprovers, the roles that approve each kind of step
│   │   ├── approver.py # The approvers, and by_kind as ApprovalStep models
│   │   └── exception/  # The errors of the approvers
│   ├── step/           # ApprovalStep, one kind of step and its approving roles
│   │   ├── step.py     # The kind and the roles, with their checks
│   │   └── exception/  # The errors of an approval step
│   ├── person/         # TeamPerson, one person of the team
│   └── role/           # TeamRole, one role of the team
├── board/              # BoardConfig, the board section
│   ├── config.py       # The close-done flag, true by default, and the watch section
│   ├── exception/      # The errors of the board section
│   └── watch/          # BoardWatchConfig, the board.watch section
│       ├── watch.py    # The review bots and the bounds of the watch's comments and fixes
│       └── exception/  # The errors of the board.watch section
├── release/            # ReleaseConfig, the release section, and ReleaseArtefactConfig, one artefact of it
│   ├── artefact/       # ReleaseArtefactConfig: the name, kind and keys of one artefact
│   ├── enums.py        # ArtefactKind: package, image, binary or archive
│   └── exception/      # The errors of the release section
├── language/           # LanguageConfig, one entry of the languages list
│   ├── config.py       # Pack id, toolchain and commands, their checks and their written form
│   ├── enums.py        # LanguageCommand, the five commands a generic language sets
│   ├── command/        # LanguageCommandConfig, one command of a language entry
│   │   ├── config.py   # Command line and working folder, with their checks
│   │   └── exception/  # The errors of a language command
│   ├── toolchain/      # PackToolchains, the toolchains one pack declares
│   │   ├── toolchain.py # The pack id and its toolchains, with their checks
│   │   └── exception/  # The errors of a pack's toolchains
│   └── exception/      # The errors of a language entry
├── module/             # ModulesConfig, the modules switched on or off
│   ├── config.py       # The five flags and their defaults
│   └── exception/      # The errors of the modules section
├── orchestrator/       # OrchestratorConfig, the orchestrator section (Proposed)
│   ├── config.py       # The agent, CPU, memory and report limits, the CI roles, the workflow, the routing and the sandbox
│   ├── enums.py        # SandboxRequirement, whether a writing run goes through the sandbox
│   ├── exception/      # The errors of the orchestrator section
│   ├── notify/         # The notify section (Proposed): its sinks, events and kinds
│   │   ├── config.py   # OrchestratorNotifyConfig, the sinks and the ten-second wait
│   │   ├── enums.py    # NotifyEvent and NotifySinkKind
│   │   ├── exception/  # The errors of the notify section
│   │   └── sink/       # NotifySinkConfig, one sink, with exception/
│   └── throttle/       # OrchestratorThrottleConfig, the caps on the agents of the machine (Proposed)
├── pm/                 # ProjectManagementConfig, the project management section
│   ├── config.py       # Tool, site, project and columns
│   ├── enums.py        # ProjectManagementTool, the tools the engine knows
│   ├── column/         # ProjectManagementColumnsConfig, the columns section under project-management
│   │   ├── config.py   # The column of each ticket state, with its defaults
│   │   └── exception/  # The errors of the columns section
│   └── exception/      # The errors of the project management section
├── project/            # ProjectConfig, the project section
│   ├── config.py       # Name and description, with their bounds
│   └── exception/      # The errors of the project section
├── rule/               # RulesConfig, the optional rules section
│   ├── config.py       # The index, pages folder, registry, id prefix and line limit
│   ├── exception/      # The errors of the rules section
│   ├── budget/         # RuleBudgetConfig, the budget section under rules (Proposed)
│   │   ├── config.py   # The session and index byte limits, and the reason
│   │   └── exception/  # The errors of the budget section
│   ├── efficiency/     # RuleEfficiencyConfig, the efficiency section under rules
│   │   ├── config.py   # The required-before-next-phase switch
│   │   └── exception/  # The errors of the efficiency section
│   └── hook/           # RuleHooksConfig, the hooks section under rules
│       ├── config.py   # Format, check and the fix rounds
│       └── exception/  # The errors of the hooks section
├── ticket/             # TicketsConfig, the tickets section: the cap on tickets at once and the pilot switch
│   ├── config.py       # The max-running cap and the pilots switch, with their checks
│   └── exception/      # The errors of the tickets section
└── spec/               # SpecsConfig, the specs section: the owners of the code folders
    ├── config.py       # The owners map, its checks and its folder normalising
    ├── enums.py        # SpecChangeFormat, in-place or delta
    ├── exception/      # The errors of the specs section
    └── retro/          # SpecsRetroConfig, the retro-spec settings under specs
        ├── config.py   # The folder and the gate
        └── exception/  # The errors of the retro-spec section
```

## 📖 Related documentation

- [`src/hscaffold/model/README.md`](../../README.md): the model layer, which this folder is part of.
- [`src/hscaffold/core/exception/README.md`](../../../core/exception/README.md): the roots every error derives from.
- [Repository layout](../../../../../docs/specs/03-technical/repository-layout.md): where the package sits in the engine.
