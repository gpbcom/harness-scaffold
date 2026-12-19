<p align="center">
  <h1 align="center">🧭 <code>adoption/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Status: scan built" src="https://img.shields.io/badge/status-scan%20built-yellow">
  <img alt="Phase P7" src="https://img.shields.io/badge/roadmap-P7-6f42c1">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The adoption module</b> installs the harness on a project that <b>already has code</b>. It scans the folder,
  extracts the <b>rules the project already follows</b> from four sources, lets the maintainer <b>confirm each one</b>,
  then installs with <b>backups</b>. <b>Only the scan is built</b>: it reads the folder and shows what it found, and
  writes nothing.
</p>

> [!NOTE]
> **Status: the scan is built (T7.01), in phase [P7](../../../../docs/specs/00-vision/roadmap/phases/08-p7-project-adoption.md).**
> The extraction of the rules, their review and the installation are **not built yet**: they come with T7.02 to T7.07,
> and the screens, captures and imports with T7.08 to T7.11, in the sprints S19 and S20. The flow stops after the scan
> and says so. `hscaffold adopt` runs the scan, with `--scan-only`: the [command layer](../../command/README.md)
> registers the `adopt` command (`command/adoption/adopt.py`), which stops after the scan. Everything in *How it works*
> is what the code does today, except where it says that a later ticket brings it.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`adoption/` is one of the eight [modules](../README.md), the feature of
[F2 Project adoption](../../../../docs/specs/02-functional/f02-project-adoption/README.md). It sits in the `module/`
layer: it uses [`engine/`](../../engine/README.md), [`extension/`](../../extension/README.md),
[`core/`](../../core/README.md) and [`model/`](../../model/README.md), and only [`command/`](../../command/README.md)
calls it. Its answer to a maintainer of an existing project is the counterpart of
[`setup/`](../setup/README.md), which starts from an empty folder: `init` refuses a folder that holds a project
([BR-F1-04](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)),
and `adopt` is what such a folder uses.

The use case it serves is [UC-F2-01, scan an existing project](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md),
whose results are shown on [S-F2-01, scan results](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md).
The whole journey is [FL-F2-01, adopt an existing project](../../../../docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md).
The packs and adapters that the scan asks are found through the registry of
[REQ-T01-05](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md),
third-party ones included.

### What the roadmap delivers

| Ticket | Delivers | Planned place under `src/hscaffold/` | Specification |
| --- | --- | --- | --- |
| T7.01 | **Built.** The scan: languages, package managers, Git host (from the remote), CI files, AI tool files and specifications, changing nothing | `module/adoption/scan/`, `model/adoption/scan/`, `model/adoption/rule/`, `command/adoption/adopt.py` (the command, which stops after the scan) | [UC-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) |
| T7.02 | To come. One proposed rule per instruction of `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursor/rules`, `.claude/` and `.codex/` | `module/adoption/instruction/`, `extension/adapter/ai/<tool>/instruction/` | [UC-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md) |
| T7.03 | To come. One rule per enforced setting of ruff, mypy, ESLint, Prettier and `tsconfig`, the setting being its enforcer | `module/adoption/linter/`, `extension/pack/<pack>/linter/` | [UC-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md) |
| T7.04 | To come. Rules from CI files, pre-commit and Git hooks, CODEOWNERS and the branch protection a host adapter can read | `module/adoption/pipeline/`, `extension/adapter/git/<host>/protection/` | [UC-F2-04](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md) |
| T7.05 | To come. Conventions inferred by a read-only agent, each "(Proposed)" with the files that show it | `module/adoption/inference/` | [UC-F2-05](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md) |
| T7.06 | To come. The review: rules grouped by source, one rule merged from several sources, unenforced ones marked, confirm, edit or reject | `module/adoption/review/` | [UC-F2-06](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md) |
| T7.07 | To come. The installation with backups, the manifest and the adoption report | `module/adoption/install/`, `model/adoption/report/`, `tests/e2e/adoption/` | [UC-F2-07](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) |
| T7.08 | To come, for a graphical application only. The screens found from the routes the packs scan | `module/adoption/screen/`, `extension/pack/<pack>/route/` | [UC-F10-06](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/README.md), [REQ-T12-07](../../../../docs/specs/03-technical/t12-rendering-and-capture/README.md) |
| T7.09 | To come. A screenshot per screen, state, device and theme, with test accounts and test data | `module/adoption/capture/` | [UC-F10-07](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/README.md) |
| T7.10 | To come. A screen specification per screen, every statement "(Proposed)" and citing its source | `module/adoption/screen/spec/` | [UC-F10-08](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/README.md) |
| T7.11 | To come. The import of a BMAD or OpenSpec project into the specifications, every source ID kept as an alias | `module/adoption/import/` | [UC-F2-08](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md) |

The test folders named in the table, such as `tests/e2e/adoption/` (T7.07), are planned by their tickets and do not
exist yet. The paths are the roadmap's, and each ticket's own plan may name them differently.

The data the flow moves are the extracted rule, its source and the adoption report
([E-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md),
[E-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md),
[E-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md)). The three screens
are the scan results, the rule review and the report
([S-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md),
[S-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md),
[S-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md)). Only the first
is built, with the scan.

### What already exists for it

- The packs and adapters the scan asks come from the registry of [`extension/`](../../extension/README.md):
  `LanguagePack.CONTRACT` of [`pack/pack.py`](../../extension/pack/pack.py) and `GitHostAdapter.CONTRACT` are the
  defaults of the scan, and the AI coding tool adapters of [`adapter/ai/tool.py`](../../extension/adapter/ai/tool.py)
  are asked through the registry as well.
- `AiToolAdapter.instruction_files(root)` lists, read-only, the instruction and agent files a tool already holds. The
  scan calls it, through [`scan/tool/tool.py`](scan/tool/tool.py).
- `LanguagePack.recognise(folder)` is the hook the scan calls to find languages. `read_settings(file)` and `scan(path,
  source)` are the hooks for T7.03 and T7.08: no code outside the packs calls them yet, and the Python pack's versions
  return nothing yet (`None` and empty lists).
- The manifest of [`engine/managed/`](../../engine/managed/README.md) (`ManifestFile`) is what `adopt` checks first: a
  project with a `harness.yaml` or a manifest is managed already, and the flow stops there. The write that adoption
  will do with it is [REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md),
  for T7.07.

## 💼 Business logic

What F2 requires of the module, and why a company needs it:

| Rule | Why it matters | Source |
| --- | --- | --- |
| No existing file is changed without a backup and a confirmation | A team's own files are never lost to a tool. The scan changes none, and the installation of T7.07 keeps this rule | [BR-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) |
| Every extracted rule cites its source file and line | A maintainer can check where a rule comes from. Not yet built (T7.02 onwards) | [BR-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md) |
| An inferred convention stays "(Proposed)" until confirmed | A guess of an agent never passes for a decision of the team. Not yet built (T7.05) | [BR-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md) |
| A rule with no enforcer is listed as unenforced | The team sees which of its rules nothing checks. Not yet built (T7.06) | [BR-F2-04](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md) |
| The same rule from several sources is one rule with all its sources | The review does not ask twice. Not yet built (T7.06) | [BR-F2-05](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md) |
| The inference agent only reads the code | A scan of a project never edits it. Not yet built (T7.05) | [BR-F2-06](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md) |
| The four sources of rules are fixed | Instructions, linter configuration, CI with hooks and branch protection, and inference | [D11](../../../../docs/specs/06-decisions/product/d11-adopt-extracts-from-four-sources.md) |
| Screens are reverse-engineered for a graphical interface only, and stay "(Proposed)" | A command-line project is told it has none, and no screenshot shows real personal data. Not yet built (T7.08 to T7.10) | [D28](../../../../docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md) |
| Without the import flag, `adopt` does what it did | The import of BMAD or OpenSpec is opt-in. Not yet built (T7.11) | [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) |

## ⚙️ How it works

The flow the specification gives ([FL-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md))
is drawn below. Only the solid path to the scan is built today: the dashed steps and every box after the scan belong to
the tickets named in the diagram.

```mermaid
flowchart LR
    flow[AdoptFlow: managed check] --> scan[Scan, built in T7.01]
    scan --> q{Continue? interactive only}
    q -- "no, or --scan-only" --> stop[Stop, nothing written]
    q -- yes --> ins[Instructions, T7.02]
    q -- yes --> lin[Linter and formatter, T7.03]
    q -- yes --> pip[CI, hooks, protection, T7.04]
    q -- yes --> inf[Inference by a read-only agent, T7.05]
    ins --> rev[Review, T7.06]
    lin --> rev
    pip --> rev
    inf --> rev
    rev --> ins2[Install with backups, T7.07]
    ins2 --> rep[Adoption report]
    scan -. graphical interface only .-> scr[Screens, captures and screen specs, T7.08 to T7.10]
    flow -. with an import flag .-> imp[BMAD or OpenSpec import, T7.11]
```

Today's run, in the order the code runs it:

1. **Managed check.** `AdoptFlow.adopt()` ([`flow/flow.py`](flow/flow.py)) looks for `harness.yaml` and the manifest in
   the folder. When either is there, it prints that the project is managed already and stops, with the line that names
   `hscaffold upgrade` and `hscaffold doctor`.
2. **Steps in order.** `AdoptFlow` asks the `AdoptStepRegistry` ([`step/registry/registry.py`](step/registry/registry.py))
   for the steps, the one it finds in the folder of each stage, in the order of the members of `AdoptStage`. Each one is built by `AdoptStepFactory`
   ([`step/factory/factory.py`](step/factory/factory.py)) and run once, as an `AsyncRunnable`
   ([`step/step.py`](step/step.py)). The first is `ScanStep` ([`scan/step/step.py`](scan/step/step.py)).
3. **Scan.** `ScanStep` runs `ProjectScan` ([`scan/scan.py`](scan/scan.py)) on the folder. It lists the files, asks each
   finder below, and gives one `ScanResult`. An empty result is an error (`SEAdoptionNothingFoundError`), which tells the
   person to run `hscaffold init`. Otherwise the result is kept in the state and shown by `ScanView`
   ([`scan/view/view.py`](scan/view/view.py)), with nothing written.
4. **The question.** When the scan step is done, the flow asks whether to continue to the extraction. Without an
   interactive terminal it goes on without asking. `--scan-only` ends the flow here. Answering no ends it here too.
   Once the steps after the scan are built, the flow runs them. Today there are none, so the flow prints that the
   extraction is not built yet and that nothing was written.
5. **Ctrl+C.** The flow raises `KeyboardInterrupt` where it stands, so that a question waiting for its answer is
   interrupted. It then prints that the adoption was cancelled and returns `CANCELLED`.

### The scan and its finders

`ProjectScan.scan()` builds one `ProjectTree` ([`scan/tree/tree.py`](scan/tree/tree.py)), which walks the folder once
and lists its files by relative POSIX path. Links are not followed. A file that cannot be read, even by one byte, is a
gap of the result and not an error. Then each finder reads that tree:

| Finder | Asks | Gives |
| --- | --- | --- |
| [`LanguageFinder`](scan/language/language.py) | Every registered language pack, through `PluginRoll` | The languages and their package managers |
| [`ToolFinder`](scan/tool/tool.py) | Every registered AI coding tool adapter, through `PluginRoll`, which lists the instruction files the tool holds. Two files or more of one sub-folder are reported as that folder | The AI tools and their files |
| [`HostFinder`](scan/host/host.py) | Every registered Git host adapter, for the host the remote of [`scan/host/remote/remote.py`](scan/host/remote/remote.py) names, and for the CI files each adapter knows | The Git host and its CI files. A host is never guessed |
| [`PlaceFinder`](scan/place/place.py) | Nothing registered: the places that belong to no pack or adapter | The Git hooks that are no sample, the code owners files, the folders of specifications and the front ends among the languages |

`ProjectScan` joins the gaps of the tree, the languages, the tools and the hosts, and keeps each gap once. The result
([`model/module/adoption/scan/result/result.py`](../../model/module/adoption/scan/result/result.py)) holds what was
found, its duration and its gaps.

**A pack, an adapter or a file that fails becomes a gap.** `PluginRoll` ([`scan/plugin/plugin.py`](scan/plugin/plugin.py))
calls one question on every plugin of a kind, in the order of the registry. When a plugin raises, its name is left out
for the rest of the scan and one gap is recorded for it, of kind `not-scanned`, with the cause of the error when it is an
engine error that holds no secret, and otherwise only the name of the exception's type. When the registry cannot list
its names, the kind itself is one gap. The scan goes on with the others, so one broken third-party pack never ends it.
A file that cannot be read is a gap of kind `not-read`. Each gap names the part of the project it concerns, so the view
can show it under "what was not read".

### What is never written, sent or logged

- **Nothing is written.** The scan creates no file, no cache and no backup, and the flow writes nothing before the
  steps of T7.07. The only read beyond the listing is one byte of a file, to know that it can be read.
- **Nothing is sent.** The scan reaches no network. The Git host comes from the remote as Git holds it, and no host
  service is asked.
- **Nothing secret is logged or kept.** A message of an exception that is no engine error is dropped, since it may quote
  the content of a file, and only its type name is logged. A cause that holds a secret is replaced by the type name.

### How a later ticket adds its step

A later ticket adds one step, and changes no other part of the flow:

1. It writes one class that subclasses `AdoptStep` ([`step/step.py`](step/step.py)), declares its `STAGE` as one member of
   `AdoptStage` (in [`model/module/adoption/step/enums.py`](../../model/module/adoption/step/enums.py)), and writes its
   work in `perform()`.
2. It writes that class in the folder of its stage, `<stage>/step/step.py` (`linter/step/step.py` for
   `AdoptStage.LINTER`), where `AdoptStepRegistry` ([`step/registry/registry.py`](step/registry/registry.py)) finds
   it. No other file changes, so tickets that add steps share none.

The registry leaves out a stage whose folder does not exist yet, refuses a module of a stage that holds no step of it
(`SEAdoptionMissingStepError`) and a second step for one stage (`SEAdoptionDuplicateStepError`), and runs the steps in
the order of `AdoptStage`. The flow itself, the scan and the other steps do not change. A step that
must run after the question is one whose stage comes after `AdoptStage.SCAN`.

## 🕸️ Code graph

![graphify graph of this folder](.graphify/graph.svg)

How to read it: each node is a class or a file of the folder, and each edge is a use: the scan, its finders and the
view are the densest part. The most connected nodes are `ProjectTree` (21 edges), `ScanView` (16 edges), `HostFinder`
(15 edges), `AdoptStep` (15 edges) and `AdoptFlow` (11 edges). The drawing is redone with
`python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/adoption`, whenever the code changes.

## 📁 Structure

```text
adoption/
├── .graphify/            # The graph of this folder
├── README.md             # This page
├── __init__.py           # The package, with no code of its own
├── exception/            # adoption_errors.py: SEAdoptionError and its subclasses
├── flow/                 # flow.py: AdoptFlow, the flow of hscaffold adopt
├── scan/                 # The scan, one sub-folder per finder
│   ├── scan.py           # ProjectScan: runs the finders and gives one result
│   ├── host/             # HostFinder, with remote/ for the Git remote
│   ├── language/         # LanguageFinder
│   ├── place/            # PlaceFinder: hooks, code owners, specifications, front ends
│   ├── plugin/           # PluginRoll: asks every plugin, turns a failure into a gap
│   ├── step/             # ScanStep: the first step of the flow
│   ├── tool/             # ToolFinder
│   ├── tree/             # ProjectTree: the files of the project, walked once
│   └── view/             # ScanView: prints the result through the terminal kit
└── step/                 # The steps: AdoptStep, its registry and its factory
    ├── step.py           # AdoptStep: the base of the steps, one runnable per run
    ├── factory/          # AdoptStepFactory: builds a step
    └── registry/         # AdoptStepRegistry: finds the step of each stage in its folder
```

## 📖 Related documentation

- [P7, project adoption](../../../../docs/specs/00-vision/roadmap/phases/08-p7-project-adoption.md) and
  [F2, project adoption](../../../../docs/specs/02-functional/f02-project-adoption/README.md).
- [UC-F2-01, scan an existing project](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md),
  [S-F2-01, scan results](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md),
  [FL-F2-01, adopt an existing project](../../../../docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md),
  [BR-F2-01, no existing file changed without a backup](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)
  and [REQ-T01-05, packs and adapters found through a registry](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).
- [D11, adopt extracts from four sources](../../../../docs/specs/06-decisions/product/d11-adopt-extracts-from-four-sources.md).
- [The modules](../README.md), [the setup module](../setup/README.md) and
  [the repository layout](../../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
