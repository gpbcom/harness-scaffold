<p align="center">
  <h1 align="center">🧭 <code>adoption/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Status: to come" src="https://img.shields.io/badge/status-to%20come-lightgrey">
  <img alt="Phase P7" src="https://img.shields.io/badge/roadmap-P7-6f42c1">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The adoption module</b> will install the harness on a project that <b>already has code</b>: it scans the folder,
  extracts the <b>rules the project already follows</b> from four sources, lets the maintainer <b>confirm each one</b>,
  then installs with <b>backups</b>. <b>It is not built yet</b>: this folder holds its package file only.
</p>

> [!NOTE]
> **Status: to come, in phase [P7](../../../../docs/specs/00-vision/roadmap/phases/08-p7-project-adoption.md).** The
> tickets T7.01 to T7.11 build it, in the sprints S19 and S20. `hscaffold adopt` does not exist: the
> [command line](../../command/README.md) registers no `adopt` command, and its README lists it among the commands of
> later phases. Everything below the overview describes what the specifications and the roadmap say, not what the code
> does.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`adoption/` is one of the eight [modules](../README.md), the feature of
[F2 Project adoption](../../../../docs/specs/02-functional/f02-project-adoption/README.md). It will sit in the
`module/` layer: it may use [`engine/`](../../engine/README.md), [`extension/`](../../extension/README.md),
[`core/`](../../core/README.md) and [`model/`](../../model/README.md), and only [`command/`](../../command/README.md)
will call it. Its answer to a maintainer of an existing project is the counterpart of
[`setup/`](../setup/README.md), which starts from an empty folder: `init` refuses a folder that holds a project
([BR-F1-04](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)),
and `adopt` is what such a folder uses.

### What the roadmap will deliver

| Ticket | Delivers | Planned place under `src/hscaffold/` | Specification |
| --- | --- | --- | --- |
| T7.01 | The scan: languages, package managers, Git host (from the remote), CI files, AI tool files and specifications, changing nothing | `module/adoption/scan/`, `model/adoption/scan/`, `model/adoption/rule/`, `command/adopt.py` | [UC-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) |
| T7.02 | One proposed rule per instruction of `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursor/rules`, `.claude/` and `.codex/` | `module/adoption/instruction/`, `extension/adapter/ai/<tool>/instruction/` | [UC-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md) |
| T7.03 | One rule per enforced setting of ruff, mypy, ESLint, Prettier and `tsconfig`, the setting being its enforcer | `module/adoption/linter/`, `extension/pack/<pack>/linter/` | [UC-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md) |
| T7.04 | Rules from CI files, pre-commit and Git hooks, CODEOWNERS and the branch protection a host adapter can read | `module/adoption/pipeline/`, `extension/adapter/git/<host>/protection/` | [UC-F2-04](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md) |
| T7.05 | Conventions inferred by a read-only agent, each "(Proposed)" with the files that show it | `module/adoption/inference/` | [UC-F2-05](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md) |
| T7.06 | The review: rules grouped by source, one rule merged from several sources, unenforced ones marked, confirm, edit or reject | `module/adoption/review/` | [UC-F2-06](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md) |
| T7.07 | The installation with backups, the manifest and the adoption report | `module/adoption/install/`, `model/adoption/report/`, `tests/e2e/adoption/` | [UC-F2-07](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) |
| T7.08 | For a graphical application only: the screens found from the routes the packs scan | `module/adoption/screen/`, `extension/pack/<pack>/route/` | [UC-F10-06](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/README.md), [REQ-T12-07](../../../../docs/specs/03-technical/t12-rendering-and-capture/README.md) |
| T7.09 | A screenshot per screen, state, device and theme, with test accounts and test data | `module/adoption/capture/` | [UC-F10-07](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/README.md) |
| T7.10 | A screen specification per screen, every statement "(Proposed)" and citing its source | `module/adoption/screen/spec/` | [UC-F10-08](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/README.md) |
| T7.11 | The import of a BMAD or OpenSpec project into the specifications, every source ID kept as an alias | `module/adoption/import/` | [UC-F2-08](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md) |

The test folders named in the table, such as `tests/e2e/adoption/` (T7.07), are planned by their tickets and do not exist yet.

The paths are those of the roadmap, and each ticket's own plan may name them differently. The data it will move around
are the extracted rule, its source and the adoption report
([E-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md),
[E-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md),
[E-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md)), and the three
screens are the scan results, the rule review and the report
([S-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md),
[S-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md),
[S-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md)).

### What already exists for it

Some of what adoption will call is built, and has no caller yet:

- `AiToolAdapter.instruction_files(root)` of [`adapter/ai/tool.py`](../../extension/adapter/ai/tool.py) lists, read-only,
  the instruction and agent files a tool already holds, from its `INSTRUCTION_PATHS` and `INSTRUCTION_GLOBS`. No code
  of `src/` calls it yet.
- `LanguagePack.recognise(folder)`, `read_settings(file)` and `scan(path, source)` of [`pack/pack.py`](../../extension/pack/pack.py)
  are the hooks for T7.01, T7.03 and T7.08. The TypeScript pack implements all three, with its ESLint, Prettier and `tsconfig`
  readers and its code scanner. The Python pack's versions return nothing yet (`None` and empty lists), so its
  adoption support is to come. No code outside the packs calls these hooks yet.
- The registry and `AdapterLookup` find the packs and adapters a scan will name.
- `Generation` and the manifest of [`engine/managed/`](../../engine/managed/README.md) write files with a manifest, which is
  how adoption will install ([REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)).

## 💼 Business logic

What F2 requires of the module, and why a company needs it:

| Rule | Why it matters | Source |
| --- | --- | --- |
| No existing file is changed without a backup and a confirmation | A team's own files are never lost to a tool | [BR-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) |
| Every extracted rule cites its source file and line | A maintainer can check where a rule comes from | [BR-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md) |
| An inferred convention stays "(Proposed)" until confirmed | A guess of an agent never passes for a decision of the team | [BR-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md) |
| A rule with no enforcer is listed as unenforced | The team sees which of its rules nothing checks | [BR-F2-04](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md) |
| The same rule from several sources is one rule with all its sources | The review does not ask twice | [BR-F2-05](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md) |
| The inference agent only reads the code | A scan of a project never edits it | [BR-F2-06](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md) |
| The four sources of rules are fixed | Instructions, linter configuration, CI with hooks and branch protection, and inference | [D11](../../../../docs/specs/06-decisions/product/d11-adopt-extracts-from-four-sources.md) |
| Screens are reverse-engineered for a graphical interface only, and stay "(Proposed)" | A command-line project is told it has none, and no screenshot shows real personal data | [D28](../../../../docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md) |
| Without the import flag, `adopt` does what it did | The import of BMAD or OpenSpec is opt-in | [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) |

## ⚙️ How it works

Nothing runs yet. The flow the specification gives
([FL-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md)) is:

```mermaid
flowchart LR
    cmd[hscaffold adopt, T7.01] --> scan[Scan, T7.01]
    scan --> ins[Instructions, T7.02]
    scan --> lin[Linter and formatter, T7.03]
    scan --> pip[CI, hooks, protection, T7.04]
    scan --> inf[Inference by a read-only agent, T7.05]
    ins --> rev[Review, T7.06]
    lin --> rev
    pip --> rev
    inf --> rev
    rev --> ins2[Install with backups, T7.07]
    ins2 --> rep[Adoption report]
    scan -. graphical interface only .-> scr[Screens, captures and screen specs, T7.08 to T7.10]
    cmd -. with an import flag .-> imp[BMAD or OpenSpec import, T7.11]
```

In the order it will run:

1. **Scan.** The folder is read through the registries of packs and adapters, and the findings are shown, with nothing written.
2. **Extract.** Each of the four sources gives rules in one model, each with its file and line.
3. **Review.** The maintainer confirms, edits or rejects each rule. In non-interactive mode nothing is asked, and no rule
   that was not confirmed is installed.
4. **Install.** Every file the harness would replace is copied to a backup first and replaced only after a confirmation. New
   files go in the manifest, and the adoption report lists the rules, their sources, the backups and the unenforced rules.
5. **Again.** A second `adopt` changes no file, and `uninstall` removes only the files of the manifest.

## 🕸️ Code graph

![graphify graph of this folder](.graphify/graph.svg)

The graph is empty: this folder holds only its empty package file, so graphify finds no class to draw.

## 📁 Structure

```text
adoption/
├── .graphify/       # The graph of this folder, which holds one node: the package
├── README.md        # This page
└── __init__.py      # The package, with no code of its own
```

## 📖 Related documentation

- [P7, project adoption](../../../../docs/specs/00-vision/roadmap/phases/08-p7-project-adoption.md) and
  [F2, project adoption](../../../../docs/specs/02-functional/f02-project-adoption/README.md).
- [D11, adopt extracts from four sources](../../../../docs/specs/06-decisions/product/d11-adopt-extracts-from-four-sources.md).
- [The modules](../README.md), [the setup module](../setup/README.md) and
  [the repository layout](../../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
