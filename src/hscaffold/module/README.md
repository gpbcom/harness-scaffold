<p align="center">
  <h1 align="center">📦 <code>module/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The features of <code>hscaffold</code></b>, one folder each: what <code>init</code>, <code>upgrade</code>,
  <code>spec</code>, <code>ticket</code> and the others <b>do</b>. A module holds the rules of its feature and calls
  <b>the engine, the packs and adapters and the foundations</b> to carry them out. The command line only calls a module.
</p>

> [!NOTE]
> **Status:** six of the nine modules are built: [`setup/`](setup/README.md), [`lifecycle/`](lifecycle/README.md),
> [`rule/`](rule/README.md), [`spec/`](spec/README.md), [`document/`](document/README.md) and [`ticket/`](ticket/README.md),
> the last one through the run of a ticket, its review, its explanation and its done check, and [`board/`](board/README.md) gives the branch verdicts and prunes them. [`adoption/`](adoption/README.md)
> holds the scan (T7.01), with the rest to come in P7, and only [`qa/`](qa/README.md) (P8) holds its package file only,
> its README saying what is to come.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`module/` is the second layer from the top of the code, below [`command/`](../command/README.md) and above
[`engine/`](../engine/README.md), [`extension/`](../extension/README.md), [`core/`](../core/README.md) and
[`model/`](../model/README.md) ([D54](../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)).
A module may import every layer below it and none above it, so no module imports `command/`.

| Module | Feature | Commands that call it | Status | Specification |
| --- | --- | --- | --- | --- |
| [`setup/`](setup/README.md) | The setup wizard, its checks, the generation of a new project, the replay of a saved `harness.yaml` and the requirements interview | `init`, `interview` | Built | [F1](../../../docs/specs/02-functional/f01-project-setup/README.md), [F11](../../../docs/specs/02-functional/f11-requirements-interview/README.md) |
| [`adoption/`](adoption/README.md) | Installing the harness on a project that already has code | `adopt` | Scan built (T7.01), the rest to come, P7 | [F2](../../../docs/specs/02-functional/f02-project-adoption/README.md) |
| [`lifecycle/`](lifecycle/README.md) | Upgrade, diagnose and uninstall the managed files of a scope, the MCP and settings files merged key by key | `upgrade`, `doctor`, `uninstall` | Built | [F3](../../../docs/specs/02-functional/f03-harness-lifecycle/README.md) |
| [`spec/`](spec/README.md) | The specifications folder: create it, add a page with its next free ID, check it | `spec init`, `spec new`, `spec check` | Built | [F4](../../../docs/specs/02-functional/f04-specifications/README.md) |
| [`ticket/`](ticket/README.md) | Open a ticket from the roadmap, plan it as a task graph, check its approval, run it, review it and check it done | `ticket open`, `ticket plan`, `ticket run` | Built through the run, the review and the done check | [F5](../../../docs/specs/02-functional/f05-tickets/README.md) |
| [`board/`](board/README.md) | The branch verdicts and the prune, built; the board, GitFlow publication and release to come | `board branches`, `board prune`; later `board`, `release`, `claim` | Partly built, P6 | [F6](../../../docs/specs/02-functional/f06-board-gitflow-and-release/README.md) |
| [`document/`](document/README.md) | The icon list of every specification and ticket document, its legend, its placeholders and the comparison of headings | Built, called by the document writers (no command of its own) | [REQ-T07-09](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) |
| [`rule/`](rule/README.md) | Rules with their pages, their enforcers, the check, and the hooks | `rule new`, `rule enforce`, `rule check`, `hook` | Built | [F7](../../../docs/specs/02-functional/f07-rules-and-enforcement/README.md) |
| [`qa/`](qa/README.md) | The QA persona fleet | `qa` | To come, P8 | [F8](../../../docs/specs/02-functional/f08-qa-persona-fleet/README.md) |

The sub-command `credentials` has no module: it calls [`core/credential/`](../core/credential/README.md) directly.
`harness.yaml` has a `modules` section with five switches: `tickets`, `specs`, `board` and `rules`, on by default, and `qa`,
off by default. The flows of `spec/`, `rule/` and `ticket/` read their switch and raise `SESpecModuleOff`,
`SERuleModuleOffError` or `SETicketModuleOff` when it is false. `setup/` and `lifecycle/` have none, and neither has
`adoption/`.

### How the modules share code

Modules do not form a tree: D54 forbids an upward import, not a sideways one. Today the sideways imports are these,
and each reuses a finished class rather than rewriting it:

| From | Uses | For |
| --- | --- | --- |
| `lifecycle/upgrade/render/render.py` | `RuleRender` of `rule/`, `PackSet` of `setup/` | Placing the rules and the pack files in the render of a scope |
| `rule/index/page/page.py`, `rule/render/render.py` | `PackSet` of `setup/` (render), `DocumentIcons` and `DocumentHeading` of `document/` (index page) | Reading the packs a configuration lists, and writing the rule pages with the shared icons |
| `setup/check/verification/verification.py` | `Doctor` of `lifecycle/` | Verifying what a setup generated with the checks of `doctor` |
| `setup/generation/step/file/file.py` | `RuleRender` of `rule/` | Writing the rules of a new project |
| `setup/interview/skill/install.py` | `ScopeRender` of `lifecycle/` | Rendering the interview skill of each AI tool |
| `spec/folder/folder.py`, `spec/flow.py` | `BackupFolder`, `UpgradeDiff`, `UpgradePreview` and `LifecycleFlow` of `lifecycle/` | Previewing and writing the specifications folder as an upgrade does |
| `spec/` (page templates and navigation, the structure check, the change, clarification and coverage reports, and the folder) | `DocumentIcons` and `DocumentHeading` of `document/` | Writing the icons and the navigation of every specification page and index, and matching their headings |
| `setup/wizard/wizard.py`, `lifecycle/doctor/capture/capture.py`, `adoption/screen/drive/drive.py`, `adoption/capture/step/step.py` | `CaptureDriver` and `CaptureFactory` of `spec/capture/` | Choosing the capture driver that `gui.capture.driver` names, found through the registry, and building its captures |
| `ticket/` (opening and its check, plan document and question detection, progress) | `DocumentIcons` and `DocumentHeading` of `document/` | Writing `TICKET.md`, `PLAN.md` and `PROGRESS.md` with the shared icons, and matching their headings |

So `lifecycle`, `rule` and `setup` call one another: `lifecycle` uses `setup`'s `PackSet` while `setup` uses `lifecycle`'s
`Doctor`. The two uses are of different classes, so no import is circular, but a change to one of them reaches the others.

## 💼 Business logic

- **A module holds the rule, the command only calls it.** The same rule gives the same answer whether a person, a hook
  or a CI job runs the command ([REQ-T01-01](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md)).
- **A module asks the packs and adapters through their interfaces.** It never names a language, a Git host or an AI
  tool: `AdapterLookup` and the registry give it the class the configuration chose
  ([REQ-T01-05](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
- **Nothing is written without the person's approval.** `upgrade` shows its changes first, `init` shows a summary
  first, and `spec new` creates no page when a step fails
  ([D49](../../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)).
- **A second run changes nothing.** Every module that writes goes through `Generation`, which rewrites a file only when its
  bytes change ([REQ-T01-03](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- **A module that is switched off refuses to run.** The spec, rule and ticket flows check their switch of `modules` first, so a team uses only the features it chose.
- **One class per entity or action.** A module's folders are the entities it works on (`upgrade/diff/`, `rule/index/`), and
  its flow base class holds what its commands share ([D54](../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)).

## ⚙️ How it works

A request enters through `command/`, which builds the Typer application, calls one module and leaves with the exit code
the module returns. Here is what `hscaffold upgrade` does, read from the code of each step:

```mermaid
sequenceDiagram
    autonumber
    participant Person
    participant Cmd as command/ UpgradeCommand
    participant Mod as module/lifecycle Upgrade
    participant Ext as extension/ AdapterLookup and the AI adapters
    participant Eng as engine/managed
    participant Core as core/ and model/

    Person->>Cmd: hscaffold upgrade --scope --dry-run --yes
    Cmd->>Mod: Upgrade(...).upgrade()
    Mod->>Core: HarnessConfigFile.load, harness.yaml validated
    Mod->>Ext: lookup.scopes(config), then ai_tools(config, scope)
    Ext-->>Mod: one adapter per configured AI tool
    Mod->>Ext: adapter.files(config, scope) and templates_folder
    Mod->>Eng: TemplateRenderer.render, OverrideFolder.merge_all
    Mod->>Mod: RuleRender of module/rule, then UpgradeDiff.compare with the disk and the manifest
    Mod->>Person: the preview, the three-way merges, then the questions
    Person-->>Mod: yes, no or nothing at all
    Mod->>Mod: BackupFolder.save
    Mod->>Eng: Generation.generate, which saves the manifest
    Mod-->>Cmd: ExitCode
    Cmd-->>Person: the process leaves with that code
```

1. **The command.** [`UpgradeCommand.upgrade`](../command/lifecycle/upgrade.py) takes `--scope`, `--dry-run` and `--yes`,
   builds `Upgrade` with the roots of the scopes, the engine's version and an `AdapterLookup`, and calls `upgrade()`. It
   holds no branch: it passes the returned `ExitCode` to `ctx.exit`.
2. **The flow.** `Upgrade` subclasses [`LifecycleFlow`](lifecycle/flow.py), which loads `harness.yaml` through
   `HarnessConfigFile` and reads the manifest of a scope. `upgrade()` asks the lookup for the scopes, and for each one
   previews, asks and writes. With no AI tool configured it says so and returns success.
3. **The render.** `ScopeRender` asks each adapter for the files of its tool, renders each template with
   `TemplateRenderer`, places the rules, and merges the team's overrides.
4. **The diff.** `UpgradeDiff` compares the render with the disk and the manifest. A file edited by hand is a drifted
   one, and an overridden file with a recorded base becomes a three-way merge. A key-managed file (an MCP or settings
   file) is merged key by key by `KeyManagedFile`: the harness's keys are written and the team's keys kept, and a file
   that was managed whole and is now key-managed is listed as switched in the preview. `doctor` checks the same files
   key by key, and reads the team's MCP servers in them without writing.
5. **The questions.** Without `--yes`, each drifted file asks whether to replace it, each overlap asks which side to keep,
   and a last question asks whether to write, defaulting to No. Without a terminal nothing is written, and the code is
   `FAILURE`.
6. **The write.** `BackupFolder` saves the drifted files that were replaced, removed files are deleted, then `Generation`
   writes the batch and the manifest.
7. **The exit code.** The highest code of the scopes: `FAILURE` when a drifted file was skipped, when nothing was written for
   lack of a terminal, or when `--yes` kept the team's text at an overlap.

The other modules cross the layers in the same way. `init` goes through `SetupWizard` to `SetupGeneration`, which writes
every file through `Generation`. `rule check` reads the rule index and the enforcement registry. The orchestrator is
reached only by the ticket module (an `AgentRun` through `TicketAgent`, a `TaskGraph` through `PlanArrangement`) and by the
rule module's hooks (a `FixedCommand`).

## 🕸️ Code graph

![graphify graph of module](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder and its sub-folders,
its tests left out: each node is a module, a class, a function or a method, each colour a community of code that works
together, and a dashed edge a link graphify inferred rather than read. The three folders with no code add one node each.
The graphs of the modules are in their own READMEs.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module
```

## 📁 Structure

```text
src/hscaffold/module/
├── .graphify/        # The code graph of this folder, drawn by readmes.py
├── README.md         # This page
├── __init__.py       # Makes the package importable
├── adoption/         # Scan built (T7.01), the rest to come, P7: extract, review and install on a project that has code (F2)
├── board/            # Built: branch verdicts and prune (T6.05); the board, publication and release to come, P6 (F6)
├── document/         # Built: the shared icon list, its legend, the placeholders and the heading comparison (T5.30)
├── lifecycle/        # Built: Upgrade, Doctor and Uninstall on the base LifecycleFlow, with BackupFolder
├── qa/               # To come, P8: the QA persona fleet (F8)
├── rule/             # Built: rule index and pages, enforcers, RuleCheck, RuleRender and the hooks
├── setup/            # Built: the wizard, the checks, the generation, the replay and the interview
├── spec/             # Built: SpecFolder, SpecPageCreation, the id allocator, SpecCheck and the capture driver lookup
└── ticket/           # Built: TicketOpening, TicketPlanning, PlanApprovalGate, TicketRun, TicketReview, TicketExplanation, DoneCheck and TicketAgent
```

## ✅ Testing

The tests are in [`tests/module/`](../../../tests/module), with the same folders. The modules still to come have none.

```bash
uv run pytest tests/module -n 2
```

## 📖 Related documentation

- [D54, the engine's code in layers](../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)
  and [the repository layout](../../../docs/specs/03-technical/repository-layout.md).
- [The functional capabilities](../../../docs/specs/02-functional/README.md), one per module.
- [The command line](../command/README.md), which calls the modules.

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
