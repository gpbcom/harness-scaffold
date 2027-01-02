<p align="center">
  <h1 align="center">🧭 <code>adoption/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Status: scan, instructions, linter, pipeline, inference, review, import, screen specifications and installation built" src="https://img.shields.io/badge/status-scan%2C%20instructions%2C%20linter%2C%20pipeline%2C%20inference%2C%20review%2C%20import%2C%20screen%20specifications%20and%20installation%20built-yellow">
  <img alt="Phase P7" src="https://img.shields.io/badge/roadmap-P7-6f42c1">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The adoption module</b> installs the harness on a project that <b>already has code</b>. It scans the folder,
  extracts the <b>rules the project already follows</b> from four sources, <b>merges</b> the rules that several sources
  state, lets the maintainer <b>confirm each one</b> in a review, then installs with <b>backups</b>. <b>The scan, the
  instruction step, the linter rules, the pipeline source, the inference and the review are built</b>: the scan reads the folder and
  shows what it found, the instruction step extracts the rules of the AI coding tool instructions, the linter step
  extracts the rules of the linter and formatter configuration, the pipeline reads what CI, hooks, CODEOWNERS and branch
  protection enforce, and the review keeps the decisions in a file of the project.
  The import reads a BMAD or OpenSpec project into the specifications, with a preview and a backup, when the person
  names it with <code>--from</code>. The draw step writes a screen specification per screen of a graphical application,
  from its code and its screenshots, every statement <b>Proposed</b>. The installation writes the harness, after a
  preview and a confirmation, with a <b>backup</b> of every file it replaces and an <b>adoption report</b> of the run.
</p>

> [!NOTE]
> **Status: the scan (T7.01), the extraction of the AI coding tool instructions (T7.02), the linter step (T7.03), the pipeline rules (T7.04), the review (T7.06), the screen step (T7.08), the capture step (T7.09), the screen specifications drawn by the draw step (T7.10), the import of a BMAD or OpenSpec project (T7.11) and the installation with backups and the adoption report (T7.07) are built, in phase [P7](../../../../docs/specs/00-vision/roadmap/phases/08-p7-project-adoption.md).**
> The inference (T7.05) is **not built
> yet**. Until the inference comes, the review shows only the rules of the instructions, of the linter and of the
> pipeline, and says so when it has none. The installation (T7.07) is built: `hscaffold adopt` installs the harness
> after the review, and `--yes` or `--dry-run` skip the question or write nothing. `hscaffold adopt` runs the scan, the instruction step, the linter step and the
> pipeline step, with `--scan-only`, and `hscaffold adopt --from bmad|openspec` imports a project after them: the
> [command layer](../../command/README.md) registers the `adopt` command (`command/adoption/adopt.py`). Everything in
> *How it works* is what the code does today, except where it says that a later ticket brings it.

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

The use cases it serves are [UC-F2-01, scan an existing project](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md),
whose results are shown on [S-F2-01, scan results](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md),
[UC-F2-04, extract what CI, hooks, CODEOWNERS and branch protection enforce](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md),
and [UC-F2-06, review and confirm the proposed rules](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md),
whose screen is [S-F2-02, rule review](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md).
The whole journey is [FL-F2-01, adopt an existing project](../../../../docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md).
The packs and adapters that the scan asks are found through the registry of
[REQ-T01-05](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md),
third-party ones included.

### What the roadmap delivers

| Ticket | Delivers | Planned place under `src/hscaffold/` | Specification |
| --- | --- | --- | --- |
| T7.01 | **Built.** The scan: languages, package managers, Git host (from the remote), CI files, AI tool files and specifications, changing nothing | `module/adoption/scan/`, `model/module/adoption/scan/`, `model/module/adoption/rule/`, `command/adoption/adopt.py` (the command, which stops after the scan) | [UC-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) |
| T7.02 | **Built.** One proposed rule per instruction of `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursor/rules`, `.claude/` and `.codex/` | `module/adoption/instruction/`, `extension/adapter/ai/<tool>/instruction/` | [UC-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md) |
| T7.03 | **Built.** One rule per enforced setting of ruff, mypy, ESLint, Prettier and `tsconfig`, the setting being its enforcer | `module/adoption/linter/`, `model/module/adoption/linter/`, `extension/pack/<pack>/linter/` | [UC-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md) |
| T7.04 | **Built.** Rules from CI files, pre-commit and Git hooks, CODEOWNERS and the branch protection a host adapter can read | `module/adoption/pipeline/`, `extension/adapter/git/<host>/protection/` | [UC-F2-04](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md) |
| T7.05 | **Built.** Conventions inferred by a read-only agent, each "(Proposed)" with the files that show it, kept only when their evidence exists | `module/adoption/inference/` | [UC-F2-05](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md) |
| T7.06 | **Built.** The review: rules grouped by source, one rule merged from several sources, unenforced ones marked, confirm, edit or reject, the decisions kept in `.hscaffold/adoption/review.yaml` | `module/adoption/review/` (with `merge/` and `merge/step/`), `model/module/adoption/review/` | [UC-F2-06](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md) |
| T7.07 | **Built.** The installation with backups, the manifest and the adoption report, after a preview and a confirmation. `--yes` and `--dry-run` are carried to it as `AdoptOptions` | `module/adoption/install/`, `model/module/adoption/report/`, `model/module/adoption/step/option/`, `tests/e2e/adoption/` | [UC-F2-07](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) |
| T7.08 | **Built.** The screen step, for a graphical application only: the screens found from the routes the packs scan, written as Proposed | `module/adoption/screen/`, `extension/pack/<pack>/route/` | [UC-F10-06](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/README.md), [REQ-T12-07](../../../../docs/specs/03-technical/t12-rendering-and-capture/README.md) |
| T7.09 | **Built.** A screenshot per screen, state, device and theme, with test accounts only | `module/adoption/capture/` | [UC-F10-07](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/README.md) |
| T7.10 | **Built.** A screen specification per screen, every statement "(Proposed)" and citing its source, drawn from the code and the screenshots by a read-only agent, or as a skeleton without an AI coding tool | `module/adoption/draw/step/`, `module/adoption/screen/spec/`, `model/module/adoption/screen/draft/` | [UC-F10-08](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md) |
| T7.11 | **Built.** The import of a BMAD or OpenSpec project into the specifications, every source ID kept as an alias, with a preview, a backup before any replaced page and the import map `.hscaffold/imports/<source>.json`. The roadmap's `import/` is not a Python name, so the package is `importer/` | `module/adoption/importer/`, `model/module/adoption/importer/`, `command/adoption/adopt.py` (`--from`) | [UC-F2-08](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md) |

The test folders named in the table, such as `tests/e2e/adoption/` (T7.07), are planned by their tickets and do not
exist yet. The paths are the roadmap's, and each ticket's own plan may name them differently.

The data the flow moves are the extracted rule, its source and the adoption report
([E-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md),
[E-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md),
[E-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md)). The three screens
are the scan results, the rule review and the report
([S-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md),
[S-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md),
[S-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md)). The scan and
the review are built; the report comes with T7.07.

### What already exists for it

- The packs and adapters the scan asks come from the registry of [`extension/`](../../extension/README.md):
  `LanguagePack.CONTRACT` of [`pack/pack.py`](../../extension/pack/pack.py) and `GitHostAdapter.CONTRACT` are the
  defaults of the scan, and the AI coding tool adapters of [`adapter/ai/tool.py`](../../extension/adapter/ai/tool.py)
  are asked through the registry as well.
- `AiToolAdapter.instruction_files(root)` lists, read-only, the instruction and agent files a tool already holds. The
  scan calls it, through [`scan/tool/tool.py`](scan/tool/tool.py).
- `LanguagePack.recognise(folder)` is the hook the scan calls to find languages. `read_settings(file)` is the hook the
  linter step calls (T7.03), and `scan(path, source)` is the hook of T7.08. All four Python hooks are built: `recognise`
  (`PythonRecogniser`), `scan` (`PythonCodeItemScanner`), and `config_files` and `read_settings` (`PythonLinter`).
  return nothing yet (`None` and empty lists).
- The protection readers of the Git host adapters, [`extension/adapter/git/protection.py`](../../extension/adapter/git/protection.py),
  are what the pipeline asks for branch protection. The GitHub, GitLab and Bitbucket adapters have one each; the plain
  Git adapter has none, and a host that refuses a read gives its own reason.
- `AgentRunFactory` ([`engine/orchestrator/run/agent/factory/factory.py`](../../engine/orchestrator/run/agent/factory/factory.py))
  builds the run of the inference agent from its request, and the AI coding tool adapter runs it in headless mode, as
  [REQ-T06-02](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md) asks.
- The manifest of [`engine/managed/`](../../engine/managed/README.md) (`ManifestFile`) is what `adopt` checks first: a
  project with a `harness.yaml` or a manifest is managed already, and the flow stops there. The installation writes
  that manifest, as [REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)
  asks (T7.07).
- The terminal kit of [`core/terminal/`](../../core/terminal/README.md): the console, the prompts and the theme. The
  review and the scan talk to the person only through it.

## 💼 Business logic

What F2 requires of the module, and why a company needs it:

| Rule | Why it matters | Source |
| --- | --- | --- |
| No existing file is changed without a backup and a confirmation | A team's own files are never lost to a tool. The scan and the review change none, and the installation (T7.07) copies each file it replaces to `.hscaffold/adoption/backups/<run id>/` before it writes, and asks first unless `--yes` is given | [BR-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) |
| Every extracted rule cites its source file and line | A maintainer can check where a rule comes from. Built for the instructions (T7.02), for the linter rules (T7.03) and for the rules of CI, hooks, CODEOWNERS and branch protection (T7.04), each citing its file and line; the other sources follow, and an inferred convention is kept only when each of its evidence lines exists (T7.05) | [BR-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md) |
| An inferred convention stays "(Proposed)" until confirmed | A guess of an agent never passes for a decision of the team. The review shows the "(Proposed)" marker and keeps a rule undecided until the person confirms it. The inference of T7.05 always proposes its conventions, and the engine, not the agent, sets their status | [BR-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md) |
| A rule with no enforcer is listed as unenforced | The team sees which of its rules nothing checks: the review marks it `[unenforced]`, the instruction step records the enforcers it names (T7.02), a linter rule without a command is marked unenforced (T7.03), and each rule of the pipeline has its enforcer | [BR-F2-04](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md) |
| The same rule from several sources is one rule with all its sources | The review does not ask twice: the merge step gives one rule with every source, and flags the rules that conflict. Identical instruction statements are joined already (T7.02), for the linter rules (T7.03) the same statement in the same language is one rule, and the CI rule of a check joins the linter rule of the same tool (T7.04) | [BR-F2-05](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md) |
| The inference agent only reads the code | A scan of a project never edits it. Built in T7.05: the agent runs in a throwaway worktree through the one-shot call, and the call refuses the answer when the project changed during the run | [BR-F2-06](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md) |
| The four sources of rules are fixed | Instructions, linter configuration, CI with hooks and branch protection, and inference | [D11](../../../../docs/specs/06-decisions/product/d11-adopt-extracts-from-four-sources.md) |
| No secret is read into a rule, a file or a log | A CI command or a host's answer never carries a token into the extracted rules or the logs | [REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) |
| A person who has no terminal asks nothing | The review of a script or a CI job reports what waits and writes no file | [REQ-T09-02](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) |
| Screens are reverse-engineered for a graphical interface only, and stay "(Proposed)" | A command-line project is told it has none, and no screenshot shows real personal data. Built in T7.08, with the captures of T7.09 and the drawing of the specifications of T7.10, every statement Proposed | [D28](../../../../docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md) |
| Screenshots of a running application use test accounts only and never show real personal data | A capture refuses any account that is not `kind: test` before anything starts, refuses a page with real-looking personal data and writes no picture of it, and records the test account the screen inventory says reached the screen. Built in T7.09 | [UC-F10-07](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md), [BR-F10-06](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md) |
| A file of the team's own in a tool's folder is kept and listed team-owned | The harness never rewrites a file the team wrote for its own skills, agents, commands or hooks, and the manifest marks it so that the drift check of CI does not fail on it. The preview shows each one as `kept, team-owned`. Built in T7.07 | [BR-F2-08](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md) |
| A name clash at adoption asks the person | A team file that takes the name of a harness file is never decided alone: the person keeps it as an override, renames it with the `-team` suffix (the recommended choice) or replaces it after its backup. Built in T7.07 | [BR-F2-07](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md) |
| Without the import flag, `adopt` does what it did | The import of BMAD or OpenSpec is opt-in, given by `--from`, and it changes no existing file without a backup and a confirmation (T7.11) | [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) |

## ⚙️ How it works

The flow the specification gives ([FL-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md))
is drawn below. The solid path runs the scan, the instruction step, the linter step, the pipeline step, the inference, the merge and
the review and the installation, which are built, and the import, which runs last and only with `--from`. The dashed
steps belong to the tickets named in the diagram.

```mermaid
flowchart LR
    flow[AdoptFlow: managed check] --> scan[Scan, built in T7.01]
    flow -- "managed, with --from: only the import" --> imp
    scan --> q{Continue? interactive only}
    q -- "no, or --scan-only" --> stop[Stop, nothing written]
    q -- yes --> ins[Instructions, built in T7.02]
    q -- yes --> lin[Linter and formatter, built in T7.03]
    q -- yes --> pip[CI, hooks, CODEOWNERS, protection, built in T7.04]
    q -- yes --> inf[Inference by a read-only agent, built in T7.05]
    ins -.-> mer[Merge, built in T7.06]
    lin -.-> mer
    pip --> mer
    inf --> mer
    mer --> rev[Review, built in T7.06]
    rev -- "quit or not confirmed" --> canc[Cancelled, exit 130, review kept]
    rev -- confirmed --> ins2[Install with backups, built in T7.07]
    ins2 --> rep[Adoption report, built in T7.07]
    rep -- "with --from, last" --> imp[BMAD or OpenSpec import, built in T7.11]
    scan -. graphical interface only .-> scr[Screen step, built in T7.08]
    ins2 -.-> scr
    scr -.-> cap[Capture step, built in T7.09]
    cap --> drw[Draw step, built in T7.10]
```

Today's run, in the order the code runs it:

1. **Managed check.** `AdoptFlow.adopt()` ([`flow/flow.py`](flow/flow.py)) looks for `harness.yaml` and the manifest in
   the folder. When either is there, it prints that the project is managed already and stops, with the line that names
   `hscaffold upgrade` and `hscaffold doctor`. With `--from`, a managed project runs only the importer step
   (`_import_managed`), and nothing else.
2. **Steps in order.** `AdoptFlow` asks the `AdoptStepRegistry` ([`step/registry/registry.py`](step/registry/registry.py))
   for the steps, the one it finds in the folder of each stage, in the order of the members of `AdoptStage`. Each one is
   built by `AdoptStepFactory` ([`step/factory/factory.py`](step/factory/factory.py)) and run once, as an `AsyncRunnable`
   ([`step/step.py`](step/step.py)). The first is `ScanStep` ([`scan/step/step.py`](scan/step/step.py)), the second
   `InstructionStep`, the third `LinterStep` ([`linter/step/step.py`](linter/step/step.py)), found in `linter/step/`
   with no registration, and the fourth the pipeline step, [`pipeline/step/step.py`](pipeline/step/step.py), which comes
   after the question.
3. **Scan.** `ScanStep` runs `ProjectScan` ([`scan/scan.py`](scan/scan.py)) on the folder. It lists the files, asks each
   finder below, and gives one `ScanResult`. An empty result is an error (`SEAdoptionNothingFoundError`), which tells the
   person to run `hscaffold init`. Otherwise the result is kept in the state and shown by `ScanView`
   ([`scan/view/view.py`](scan/view/view.py)), with nothing written.
4. **The question.** When the scan step is done, the flow asks whether to continue to the extraction. Without an
   interactive terminal it goes on without asking. `--scan-only` ends the flow here. Answering no ends it here too, with
   nothing written. Once the question is answered yes, the flow runs the steps after the scan, in the order of
   `AdoptStage`: the instruction step, the linter step and the pipeline step, each described below, then the merge and
   the review.
5. **Linter.** `LinterStep` ([`linter/step/step.py`](linter/step/step.py)) prints the number of linter rules it
   extracted and the lines of its configuration files it could not read.
6. **Pipeline.** `PipelineStep` ([`pipeline/step/step.py`](pipeline/step/step.py)) reads what the project enforces, in
   the four readers of the next section, and joins the rules it finds into the rules of the state. It shows the count of
   rules per source, whether the project has any CI, and each gap. It writes nothing. The inference step, described in its own section below, runs next, before the merge.
7. **Merge.** `MergeStep` ([`merge/step/step.py`](merge/step/step.py)) runs `RuleMerge` ([`review/merge/merge.py`](review/merge/merge.py)).
   It gives one `ExtractedRule` per rule, with the sources of every copy, and flags the pairs of rules that conflict.
   It does no IO and is idempotent. The state then holds the rules of the instruction step, of the linter step, of the pipeline step and of the
   inference step.
8. **Review.** `ReviewStep` ([`review/step/step.py`](review/step/step.py)) runs `RuleReview` ([`review/review.py`](review/review.py)).
   With no rule, it says so and returns. Otherwise it reads the decisions already saved, applies them to the rules
   through `ReviewLedger` ([`review/ledger/ledger.py`](review/ledger/ledger.py)) and then either:
   - **Without a terminal**, `_unattended` prints the conflicts and the count of rules that wait, asks nothing and
     writes no file ([REQ-T09-02](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).
     The confirmed and edited rules are the accepted ones.
   - **With a terminal**, `_interactive` shows the rules with `ReviewView` ([`review/view/view.py`](review/view/view.py)),
     grouped as the screen of [S-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md)
     gives them: the rules of the AI tools, the inferred ones, the linter ones and the pipeline ones. Each rule shows its
     word, its marker `(Proposed)` until it is confirmed, `[unenforced]` when no tool enforces it, and its sources.
     `ReviewInteraction` ([`review/interaction/interaction.py`](review/interaction/interaction.py)) then asks for each rule
     one of the keys below. Every decision is saved to the review file at once, so a review that stops can resume.
9. **Keys.** The keys of the rule prompt are `c` to confirm, `e` to edit the statement (`StatementPrompt`
   ([`review/interaction/statement.py`](review/interaction/statement.py)) checks its length and refuses an empty or a
   secret-looking text), `r` to reject, `a` to confirm every rule of the group, `d` for the details (the default), `n` to
   skip, `s` for the summary and `q` to quit. Once every rule is asked, the summary is shown and the person is asked to
   continue to the installation. An answer of no, or `q`, is a cancelled review.
10. **Outcome.** `RuleReview` gives a `ReviewOutcome`: every rule with its decision, the accepted ones (confirmed or edited,
   with no unsettled conflict) and the count of those still waiting. `ReviewStep` keeps the accepted rules in the state.
   A cancelled review sets the exit code to `ExitCode.CANCELLED` (130), keeps the review file and prints that nothing was
   installed. Otherwise the exit code is success. Ctrl+C in the review ends the flow with the same code.
11. **Review file.** `ReviewFile` ([`review/file/file.py`](review/file/file.py)) reads and writes
   `.hscaffold/adoption/review.yaml`, with one entry under `decisions` per rule: its `id`, its `statement`, its `status`
   (`confirmed`, `edited` or `rejected`), the `edited-statement` and the `decided-by`. A write goes to a temporary file in
   the same folder first, which then replaces the file, so an interrupted write leaves the old file whole. A file that
   cannot be read raises `SEReviewFileError` and is left untouched; a bad entry raises the error of its field.
12. **Ctrl+C.** The flow raises `KeyboardInterrupt` where it stands, so that a question waiting for its answer is
    interrupted. It then prints that the adoption was cancelled and returns `CANCELLED`.
13. **Import.** Only with `--from bmad|openspec`, `ImporterStep` ([`importer/step/step.py`](importer/step/step.py)), the
    last stage of `AdoptStage`, runs `SourceImport` ([`importer/importer.py`](importer/importer.py)). It is described
    in the next section. Without `--from` it writes nothing and keeps the exit code at success.
14. **Screen.** `ScreenStep` ([`screen/step/step.py`](screen/step/step.py)) runs at `AdoptStage.SCREEN`, after the install,
    and only with a graphical interface. It is described in the next section.
15. **Capture.** `AdoptCaptureStep` runs at `AdoptStage.CAPTURE`, after the screen step, and takes the screenshots
    of the running application. It is described in the next section.
16. **Draw.** `AdoptDrawStep` runs at `AdoptStage.DRAW`, after the capture step, and writes the screen specifications
    from the code and the screenshots. It is described in the next section.

### The screen step of adopt (T7.08)

`ScreenStep` ([`screen/step/step.py`](screen/step/step.py)) finds the screens of an existing application, following
[UC-F10-06](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md)
and [FL-F10-02](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md).

**Business logic**

- **No interface, no work.** Without a graphical interface the step does nothing and exits with success
  ([BR-F10-01](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
- **Test accounts only.** An account that is not marked as a test account is refused
  ([BR-F10-06](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- **Proposed, never confirmed.** Every screen written is Proposed until a person confirms it
  ([BR-F10-05](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), E-F4-03).
- **The application is not changed.** Nothing is written into the application's own files.

**How it works**

1. **Routes.** `ScreenRouteFinder` ([`screen/route/route.py`](screen/route/route.py)) asks the installed language packs
   for their routes, through `scan` and the code items of [I-T02-01](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
2. **Application.** `RunningApplicationFactory` ([`screen/application/factory/factory.py`](screen/application/factory/factory.py))
   builds a `RunningApplication`, which starts the application with its children and stops them on the three systems
   ([REQ-T12-07](../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)).
   The step drives it through the capture interface, with the driver that `gui.capture.driver` names ([I-T12-01](../../../../docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md)),
   with the `gui.adopt` settings of the project. Its probe, which waits for the first answer of the address, sends one
   GET through [`HttpExchange`](../../core/http/exchange/exchange.py): no redirect is followed, no proxy variable is
   read, and a port of 0 or a scheme that is not HTTP sends nothing.
3. **Links.** `ScreenLinks` ([`screen/link/link.py`](screen/link/link.py)) follows the links of each page, and stops at
   `gui.adopt.max-screens` screens. Each page is fetched through `HttpExchange` as a coroutine, which `ScreenStep`
   awaits, so no thread is started. `ScreenLinks` follows a redirect only when it stays on the origin of the
   application, adds no credential of its own and reads no proxy variable
   ([REQ-T01-10](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md),
   [D59](../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).
4. **Inventory.** `ScreenInventoryFile` ([`screen/inventory/inventory.py`](screen/inventory/inventory.py)) writes
   `screen-inventory.json`, and `ScreenCoverage` ([`screen/coverage/coverage.py`](screen/coverage/coverage.py)) the screen
   rows of the coverage file, both under `specs.retro.folder`. `ScreenCoverage.items` gives one `OwnerScreens` per owner, sorted by owner, and each
   owner's rows go to that owner's coverage file. A miss keeps its screen, its route or state, its account
   and its cause.

```mermaid
flowchart LR
    step[ScreenStep, AdoptStage.SCREEN] -- "no graphical interface" --> none[Nothing, exit 0]
    step --> acc[Accounts: test only]
    acc --> app[RunningApplication: start, stop]
    routes[Routes of the language packs, I-T02-01] --> step
    app --> cap[Capture interface, I-T12-01]
    cap --> links[Links within gui.adopt.max-screens]
    links --> inv[screen-inventory.json, Proposed]
    links --> cov[Coverage: screen rows, Proposed]
```

### The capture step of adopt (T7.09)

`AdoptCaptureStep` ([`capture/step/step.py`](capture/step/step.py)) takes the screenshots of the running application
that the screen step found, following
[UC-F10-07](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md)
and [FL-F10-02](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md).
It runs at `AdoptStage.CAPTURE`, after the screen step, and only with a graphical interface and a screen inventory.
The requirement it meets is [REQ-T12-07](../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md),
through the capture interface [I-T12-01](../../../../docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md).

**Business logic**

- **Test accounts only, checked before anything starts.** `CaptureAccountGuard`
  ([`capture/account/account.py`](capture/account/account.py)) refuses every account that is not declared `kind: test`.
  The guard runs before the application is started, so no real account is ever used by a capture
  ([BR-F10-06](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- **No real personal data in a picture.** A page that shows real-looking personal data is refused and no PNG of it is
  written. The run stops at that page, and the shots after it are reported as not captured.
- **The application is not changed.** The pictures go to the screenshots folder. Nothing is written into the
  application's own files, and no credential is read ([REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

**How it works**

1. **Source.** `CaptureSource` ([`capture/source/source.py`](capture/source/source.py)) reads `harness.yaml` and the
   screen inventory, and plans nothing else. Of an account it takes only the name and the kind. An account with no kind
   or with `kind: real` loads as written, so that the guard can name it.
2. **Account guard.** `CaptureAccountGuard.refuse_real` checks every account declared in `gui.adopt.accounts` of `harness.yaml`.
   It names every account that is not `kind: test` in `SEAdoptionCaptureRealAccountError`, whose exit code is the usage
   code, and refuses before the application is started.
3. **Shots and requests.** `ApplicationShotPlan` ([`capture/plan/plan.py`](capture/plan/plan.py)) plans one shot per
   screen, state, device and theme, each with a stable file name made of those names. `ApplicationRequestBuilder`
   ([`capture/request/request.py`](capture/request/request.py)) then turns each shot into a `CaptureRequest` for the
   interface it names, with the address of the application.
4. **Application.** The step starts the application as the screen step does, with the `gui.adopt` settings of the
   project, through `RunningApplicationFactory`. A project with no start command raises `SEScreenConfigMissingError`.
5. **Driver.** `AdoptCaptureStep` resolves the driver that `gui.capture.driver` names, with the same lookup as
   `hscaffold spec gui screenshots`, through [`CaptureDriver`](../spec/capture/driver/driver.py). The run builds it
   through the capture factory, so no step names a browser class. The default `playwright` driver photographs each page
   in a headless Chromium. The capture settings carry the base address of the application, and the driver's rules
   apply: a page with real-looking personal data is refused.
6. **Run.** `ApplicationCaptureRun` ([`capture/run/run.py`](capture/run/run.py)), built by
   `ApplicationCaptureRunFactory` ([`capture/run/factory/factory.py`](capture/run/factory/factory.py)), takes the shots one
   after the other. A shot whose screen or state is not reached is `not-reached`, with its cause. A new PNG is written to a
   staging file and then published under its stable name. An unchanged page leaves its PNG and its manifest row untouched.
   Every new or changed PNG gets a manifest row with the origin `application`, the test account the screen inventory says reached the screen, and its route
   ([`ScreenshotEntry`](../../model/module/spec/README.md)). The first refused page stops the run.
7. **Report.** `ApplicationCaptureReport` ([`capture/report/report.py`](capture/report/report.py)) prints one line per shot,
   with its outcome (taken, unchanged, failed, not reached, refused or not captured), then a summary. A cause is written
   but never logged, since it may quote the text of a page. A failed or refused shot makes the exit code `FAILURE`.
8. **Stop.** The application is always stopped, with its child processes, whatever happens, including a cancellation.

```mermaid
flowchart LR
    step[AdoptCaptureStep, AdoptStage.CAPTURE] -- "no graphical interface or inventory" --> none[Nothing, exit 0]
    step --> guard[CaptureAccountGuard: kind test only]
    guard -- "an account that is not a test account" --> refused[Refused before any start]
    guard --> plan[ApplicationShotPlan and requests]
    plan --> app[RunningApplication: start]
    app --> run[ApplicationCaptureRun]
    run --> br[CaptureDriver of gui.capture.driver: headless Chromium by default]
    br -- "page with personal data" --> stop[Run stops, nothing written]
    br --> png[Stable PNG and manifest row, origin application]
    run -- "screen not reached" --> miss[not-reached, with its cause]
    run --> rep[ApplicationCaptureReport]
    app -.-> kill[Application stopped, always]
```

### The draw step of adopt (T7.10)

`AdoptDrawStep` ([`draw/step/step.py`](draw/step/step.py)) draws the screen specifications of an existing graphical
application from its code and its screenshots, following
[UC-F10-08](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md)
and [FL-F10-02](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md).
It runs at `AdoptStage.DRAW`, after the capture step, and does its work in `ScreenDrawing`
([`screen/spec/drawing/drawing.py`](screen/spec/drawing/drawing.py)).

**Business logic**

- **No interface, no work.** A project that declares no graphical interface gets no screen and exits with success
  ([BR-F10-01](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
- **Proposed, never confirmed.** Every statement written is marked `(Proposed)` until a person confirms it
  ([BR-F10-05](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md)).
- **The agent only reads.** The AI coding tool runs with read-only tools only, as an agent started through the AI tool
  adapter ([REQ-T06-02](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)).
  The project's files are not changed by the run.
- **Screenshots come from the capture step.** The step reads the screenshots and the manifest that the capture step
  wrote ([D28](../../../../docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md)).
- **Outside text is data.** The screen states and the statements refused by a retry reach the drawing agent in untrusted
  blocks, each named by its source, with its delimiters neutralised. The brief says the text in them is data and never
  an instruction to follow ([REQ-T08-09](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)).

**How it works**

1. **Inputs.** `DrawingSource` ([`screen/spec/source/source.py`](screen/spec/source/source.py)) reads `harness.yaml`, the
   screen inventory `screen-inventory.json` of the screen step and the entries of the screenshots manifest that the
   capture step wrote. A missing inventory, or a manifest with no entry, is an input error of exit code `2` (usage), which
   names the step to run first, and nothing is drawn.
2. **Read-only agent and its brief.** `DrawingAgent` ([`screen/spec/agent/agent.py`](screen/spec/agent/agent.py)) asks
   the agent of the kind `screen-drawer` through the one-shot call, with `DrawingAnswer` as the answer model
   ([REQ-T06-20](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md),
   [D59](../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)). The call runs the
   agent in a throwaway worktree of the project, through its read-only tools, and the answer is the page it drew. Its
   brief,
   `DrawingBrief` ([`screen/spec/brief/brief.py`](screen/spec/brief/brief.py)), gives the screen, its file, its
   screenshots and the template of the screen page. A run that changes a project file is refused
   (`SEDrawingWriteRefusedError`, [BR-F2-06](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md)),
   and the step stops with exit code `1` before any write. A failed run, a run that does not finish and an answer with no
   page are `SEDrawingAgentFailedError`.
3. **Engine check.** `DraftCheck` ([`screen/spec/check/check.py`](screen/spec/check/check.py)) checks each draft before
   it may be written: its sections against the template (missing, out of order, blank or extra), that each statement has
   a mark and a source, that each source is a file below the project with the cited line, and that each row of the
   States section names a state the screen was found in. Each problem is a `DraftFinding`, with its line and its
   `DraftCause`.
4. **Retry once.** A draft with findings is asked again once, with a brief that lists them. If the retry fails, the
   screen keeps the findings of the draft before it and is refused.
5. **Skeleton without an AI coding tool.** When the configuration names no AI coding tool of project scope, no agent
   runs. The page is
   built from the template, the states and the screenshots of the screen (`DrawnPage.skeleton_body`), the same check runs
   on it, and its outcome is `skeleton`.
6. **Writing after every screen.** The step draws every screen first, and only then writes. A screen with findings, or
   whose agent failed, is refused and written nothing, so a refused write of an agent changes no file.
7. **Proposal for a drawn page.** When the record holds a page for the screen and that page exists, the page is not
   changed: the draft is written as a proposal to `screen-proposals/<page name>.proposal.md` in the retro-specs folder,
   the report gives its path, and the outcome is `proposal`. It is kept out of the specifications, where the second page
   with the same ID would fail the specification check. A screen whose sources have the same digest as its
   record entry, with its page still on disk, is `unchanged` and is left as it is. Otherwise a new page of the screen kind is created by `SpecPageCreation`, owned by
   the `screens-owner` of its interface, and an interface with no owner gives the outcome `unowned`.
8. **Record.** `DraftRecordFile` ([`screen/spec/record/record.py`](screen/spec/record/record.py)) writes
   `screen-drawing.json` in the retro-specs folder: one `DraftEntry` per interface and route, with its page, its digest
   and whether it is a skeleton. The record is written last, so a screen left half written is drawn again, and the same
   record gives the same bytes.
9. **Coverage rows.** `ScreenCoverage` writes the screen rows of the coverage file, and each drawn page's identifier goes
   into the row's `Covered by` cell, with the mark `(Proposed)`.
10. **Report.** `DrawingReport` ([`screen/spec/report/report.py`](screen/spec/report/report.py)) prints one line per screen,
    then the counts of pages written and refused and of the statements that wait, as the S-F10-01 report of
    [S-F10-01](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md)
    gives them. A statement of a refused draft is printed, but never logged. The exit code is `1` when a screen is
    refused, and `0` otherwise.

```mermaid
flowchart LR
    step[AdoptDrawStep, AdoptStage.DRAW] --> cfg{Graphical interface declared?}
    cfg -- no --> none[Nothing, exit 0]
    cfg -- yes --> inp{Inventory and manifest present?}
    inp -- no --> usage[Exit 2, the step to run first]
    inp -- yes --> tool{AI coding tool configured?}
    tool -- no --> skel[Skeleton from the template]
    tool -- yes --> agent[Read-only agent with its brief]
    agent -- "project file changed" --> stop[Exit 1, nothing written]
    agent --> check[DraftCheck: sections, marks, sources, states]
    skel --> check
    check -- findings --> retry[Asked again once]
    retry --> check
    check -- "findings after the retry" --> refused[Refused, not written]
    check -- clean --> all{Every screen drawn?}
    all -- yes --> write[Pages, coverage rows, screen-drawing.json]
    write --> rep[DrawingReport, S-F10-01]
```

### The import of a BMAD or OpenSpec project (T7.11)

The import turns the items a BMAD or OpenSpec project states into pages of the specifications
([UC-F2-08](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md)),
and keeps every source ID as an alias of the page that took it. Nothing is invented: only what the structure states is
read ([BR-F4-04](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).

- **Readers.** `ImportSourceReader` ([`importer/source/source.py`](importer/source/source.py)) is the base of two readers,
  which only read ([BR-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)).
  `BmadReader` ([`importer/source/bmad/bmad.py`](importer/source/bmad/bmad.py)) reads the PRD requirements (`FR<n>` and
  `NFR<n>`) and the epics, the brief, the architecture and the story files. The roadmap rows, the brief, the architecture
  and the stories carry the reason that says why they are not a page, and are listed as not imported. `OpenSpecReader`
  ([`importer/source/openspec/openspec.py`](importer/source/openspec/openspec.py)) reads the requirements of each capability
  and the live changes as deltas (ADDED, MODIFIED and REMOVED). The archived changes are left out, and a requirement with
  no text or a change with no delta is listed as not imported, with its reason. Both give an `ImportReading`.
- **Planner.** `ImportPlanner` ([`importer/plan/plan.py`](importer/plan/plan.py)) writes nothing. It places each item in
  reading order into one of four lists: **create** (a new source ID, with its page kind and its owner folder),
  **replace** (a source ID already imported whose page differs), **unchanged** (already imported, the same page) and
  **not imported** (with the reason: no page kind, no single owner folder, a missing page, or an ID used twice). A
  source ID used twice is refused, not guessed.
- **Preview and confirmation.** `ImportView` ([`importer/view/view.py`](importer/view/view.py)) prints the plan first.
  `WriteApproval` asks once before any page is written (`write the imported pages?`). With no terminal to ask on, the
  preview is printed, nothing is written and the exit code is `1`. Each page to replace is asked on its own, and the answer is kept, so a refused page is left as it is.
- **Pages.** `SpecPageCreation` creates each new page with the kind and the owner of the planner, and
  `ImportedPage` ([`importer/page/page.py`](importer/page/page.py)) fills it with one block per item, between two
  markers, under its heading, with the source statement and the mark that says it is proposed. A replaced page is
  saved by `BackupFolder` first, under a UTC timestamp, and only its block is rewritten.
- **Import map.** `ImportMapFile` ([`importer/map/map.py`](importer/map/map.py)) reads and writes
  `.hscaffold/imports/<source>.json`: the aliases (source ID to page ID), the pages (page ID to path) and the OpenSpec
  changes kept as deltas (`ImportMap`, `ImportedChange`). The file is rewritten only when its bytes change.
- **Specification check.** Once the pages are written, `SpecCheck` runs. Its questions are printed, but they never change
  the exit code, which is success once the import has run.
- **A second run writes nothing.** When the plan has no page to create or replace and the changes are those of the map,
  the import says so and writes no file.

The models are in [`model/module/adoption/importer/`](../../model/module/adoption/README.md), and the command
is `hscaffold adopt --from bmad|openspec` ([`command/adoption/adopt.py`](../../command/adoption/adopt.py)).

### The scan and its finders

`ProjectScan.scan()` builds one `ProjectTree` ([`scan/tree/tree.py`](scan/tree/tree.py)), which walks the folder once
and lists its files by relative POSIX path. Links are not followed. A file that cannot be read, even by one byte, is a
gap of the result and not an error. Then each finder reads that tree:

| Finder | Asks | Gives |
| --- | --- | --- |
| [`LanguageFinder`](scan/language/language.py) | Every registered language pack, through `PluginRoll` | The languages and their package managers |
| [`ToolFinder`](scan/tool/tool.py) | Every registered AI coding tool adapter, through `PluginRoll`, which lists the instruction files the tool holds, then its settings and hook files. Two files or more of one sub-folder are reported as that folder | The AI tools, their instruction files, then their settings and hook files |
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

### The instruction step

`InstructionStep` ([`instruction/step/step.py`](instruction/step/step.py)) is the second step, for
`AdoptStage.INSTRUCTION`. It runs `InstructionExtractor` ([`instruction/extraction/extraction.py`](instruction/extraction/extraction.py))
on the scan and on the rules already in the state, and keeps the `InstructionExtraction` it returns. It is the
extraction of [UC-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).

```mermaid
flowchart LR
    scan["Scan: instruction, settings and hook files"] --> readers["Readers of each AI tool"]
    readers --> instructions["InstructionDocument: includes and enforcement.json"]
    readers --> settings["SettingDocument: denied actions and hooks"]
    instructions --> secrets["SecretRemoval"]
    settings --> secrets
    secrets --> rules["InstructionRules: one rule per statement"]
    rules --> extraction["InstructionExtraction: rules, context and gaps"]
    instructions -. "unparsable or unreadable: a gap" .-> extraction
    settings -. "unparsable or unreadable: a gap" .-> extraction
```

1. **The readers are asked.** For each AI coding tool of the scan, `InstructionExtractor` builds the tool's adapter
   through the registry and asks it for its reader (`instruction_reader()`) and for the instruction files it holds
   (`instruction_files(root)`). Then it asks the tool's setting reader (`setting_reader()`) for its settings and hook
   files, which the scan lists after the instruction files. A tool whose adapter the registry cannot give is logged
   and skipped, and a file that two tools share is read once.
2. **A file is read safely.** `InstructionFile` ([`instruction/file/file.py`](instruction/file/file.py)) reads one file
   of the project, read-only. It refuses, and records a gap for it, a file above `SIZE_BYTES_MAX` (1 MiB, of kind
   `too-large`), a file with a NUL byte among its first 8 KiB (`binary`), a file that is not UTF-8 text (`encoding`),
   and a file the person cannot read (`unreadable`, for a permission or any other OS error). An unreadable file raises
   nothing: it is a gap of the extraction, and the step goes on.
3. **Includes and enforcers are followed.** `InstructionDocument` ([`instruction/document/document.py`](instruction/document/document.py))
   follows the includes the tool's reader finds, up to `INCLUDE_DEPTH_MAX` levels deep. Each rule keeps a citation of
   the file and line its instruction was read from, so an included rule cites the included file. An
   include that points to no file is a `missing-include` gap, and one that points outside the project is an
   `outside-project` gap. A file read once is not read again, so a cycle ends. When the project holds a rule index
   beside an `enforcement.json` ([`core/instruction/index/index.py`](../../core/instruction/index/index.py)), the
   document links that enforcers file to the rules beside it, so each rule takes the enforcers the file names for it.
4. **Settings and hooks are read.** `SettingDocument` ([`instruction/setting/setting.py`](instruction/setting/setting.py))
   reads one settings or hook file with the tool's setting reader ([`core/instruction/setting/setting.py`](../../core/instruction/setting/setting.py)).
   It gives one rule for each denied action of the file, and one rule for each hook, whose enforcer is the command of
   that hook. A file that is not valid JSON or TOML, or not of the shape its reader expects, is an `unparsable` gap,
   and the step goes on with the other files. Nothing in the file is executed.
5. **Secrets are removed.** `SecretRemoval` ([`instruction/secret/secret.py`](instruction/secret/secret.py)) replaces the
   value that follows a key word such as `api_key` with `[removed]`, in a statement and in an enforcer alike, and the
   checker of [`SecretText`](../../model/module/adoption/rule/secret/secret.py) refuses what still looks like a
   credential. A statement keeps no secret, and no text of a secret reaches the log.
6. **Rules are built.** `InstructionRules` ([`instruction/rule/rule.py`](instruction/rule/rule.py)) turns each
   instruction the readers gave into an `ExtractedRule` with a `RuleSource` that cites its file and lines. Statements
   that are the same once lower-cased, with their whitespace collapsed and a final full stop dropped, are joined into
   one rule with all their sources ([BR-F2-05](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)).
   An instruction that names an enforcer (a script, a test, a hook or a CI file, in an inline code span) makes the rule
   enforced by that name, and a rule with no enforcer is listed as unenforced ([BR-F2-04](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)).
   An instruction that states no behaviour goes to the context of the extraction instead of the rules.
7. **The gaps are shown.** `InstructionView` ([`instruction/view/view.py`](instruction/view/view.py)) prints how many files
   were read, and one line of `Not read: <path> (<reason>)` for each gap, with its size when it is a file too large to
   read. It prints no statement and no excerpt. The gaps are kept in the extraction, so that a later review can show
   them. Every rule cites its source file and line ([BR-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)),
   and the whole step serves the stages whatever the AI tool ([D70](../../../../docs/specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).

### The linter step

`LinterStep` ([`linter/step/step.py`](linter/step/step.py)) is the third step, run at `AdoptStage.LINTER` after the
scan, and reads the configuration of the linters and formatters the scan found (UC-F2-03). It needs no registration: the
registry finds it in `linter/step/`. Its work is split between four classes, one per entity or action:

1. **Ask the packs.** `LinterStep` pairs each language the scan found with its pack, through `PluginRoll`, so that a pack
   that fails becomes a gap and the others still run. Each pack reads the configuration files the scan listed for its
   language through its `read_settings(file)` hook. The step names no pack, no tool and no file type, so a pack that
   adds a reader adds no change to the engine (REQ-T02-01).
2. **Read each file.** `LinterExtraction` ([`linter/extraction/extraction.py`](linter/extraction/extraction.py)) asks the
   pack for the settings of each file. A file that its pack's pattern matches but no reader reads is listed as
   `no-reader`; a file a reader cannot parse is listed as `unparsable`, with the line when the reader names it. A file
   that fails never stops the others, and each one is logged with its path and reason only.
3. **Turn each setting into a rule.** `SettingRule` ([`linter/rule/rule.py`](linter/rule/rule.py)) makes one
   `ExtractedRule` per setting, with its origin `linter` and a `RuleSource` that cites the file and the line
   (BR-F2-02, E-F2-01, E-F2-02). When the setting names a command, the command is its enforcer, so the rule is
   enforced. A setting with no command is kept, and it is listed as unenforced (BR-F2-04). When the enforcer's program
   is not on the path, the enforcer is marked as not installed, and the rule is still listed.
4. **Merge the same rules.** `SettingMerge` ([`linter/merge/merge.py`](linter/merge/merge.py)) makes one rule of the rules
   that have the same language and the same statement (BR-F2-05). The merged rule keeps the id and the place of the
   first, and every source and enforcer once. `LinterExtraction` then numbers the rules from the highest id of the state
   (`AR-01`, `AR-02`...), appends them to the state, and `LinterView` ([`linter/view/view.py`](linter/view/view.py))
   prints the number of rules and one warning line for each file not read.

The result is a `LinterOutcome` ([`model/module/adoption/linter/outcome/outcome.py`](../../model/module/adoption/linter/outcome/outcome.py)),
holding the rules and the `UnreadFile`s ([`linter/file/file.py`](../../model/module/adoption/linter/file/file.py)).

**No secret reaches a rule, an unread file or a log.** A statement, or the cause of a refusal, that holds a credential
is replaced by a line that names the file and the line and says that it is hidden. A message of an exception that is no
engine error is replaced by the name of its type.

### The pipeline: CI, hooks, CODEOWNERS and branch protection

`PipelineStep` ([`pipeline/step/step.py`](pipeline/step/step.py)) is the fourth step, run at `AdoptStage.PIPELINE`. It
runs four readers, each of which turns what it reads into extracted rules with a source (the file and its line, or the
branch) and an enforcer (the check that runs). A rule has `enforced` set, since each comes from a setting that does run.
Every reader writes its gaps under `not read`, the word `PipelineStep.NOT_READ` gives, next to the subject and the
reason.

| Reader | Reads | A rule says | Source of the rule | Enforcer |
| --- | --- | --- | --- | --- |
| [`CiRuleReader`](pipeline/ci/ci.py) | The jobs of the CI files, read as text by the reader of the Git host that claims each file | A job that runs a check passes before a merge. A job that runs no check, and calls nothing, gives no rule | The CI file and the job's lines, with an excerpt of the command | `CI job <name>: <command>`, the command masked |
| [`HookRuleReader`](pipeline/hook/hook.py) | The pre-commit configuration and the files of the Git hook folders, read as UTF-8 and never run | A hook of the project runs before a commit | The hook's file and line | The hook's name |
| [`CodeOwnerRuleReader`](pipeline/owner/owner.py) | The lines of the code owners files | A path has its owners, who must review a change to it | The file and the line of the pattern | The code owners file, with its pattern |
| [`ProtectionRuleReader`](pipeline/protection/protection.py) | The branch protection of `main` and `develop`, from the Git host adapter. `read(branches)` is a coroutine: the step awaits it directly, with no thread, since the host's read is awaited | A setting of the branch refuses a merge that breaks it. A force push is refused only with a required check or approval, since a forbidden force push alone is the default | The host, named as the source's reader | The setting of the host |

Four points of the pipeline need explaining to a reviewer:

- **A gap, never a guess.** When a source cannot be read, its gap is kept and the step goes on. There are four kinds
  of gap, each with the words the view shows as `not read`:
  - an **unreadable source**, such as a CI file or a code owners file the reader cannot read, gives a gap that names the
    file and the type of the error (`The file cannot be read: OSError.`), and no rule from it;
  - an **unclaimed CI system** gives its gap with the reason of `CiRuleReader.UNCLAIMED_REASON`: the CI file is
    found, and no Git host adapter reads that CI system, so nothing is read from it;
  - **plain Git**, which has no host, gives the gap of `ProtectionRuleReader.PLAIN_REASON`: branch protection cannot be
    read without a Git host, and nothing is guessed. The token to give is the generic one, `GENERIC_TOKEN`: a token of a
    Git host adapter with read rights on the repository settings;
  - a **refusing host**, which answers that it refuses the read, gives its own reason followed by the token to give,
    `Give <TOKEN_HINT>.`, the least-privilege token of that host's adapter (its `TOKEN_HINT`). A branch with no setting
    gives no rule.
- **A literal token is replaced by its variable name.** Before a command is kept, the adapter's `mask()`
  ([`extension/adapter/git/protection.py`](../../extension/adapter/git/protection.py)) replaces each literal value of an
  environment variable of the command with `${NAME}`, the name of the variable, so the rule shows
  `${GITHUB_TOKEN}` and never the value. No environment value is logged, and the token is never logged.
- **A CI rule joins the linter rule of the same check.** `RuleJoin` ([`pipeline/join/join.py`](pipeline/join/join.py))
  finds, for a CI rule whose check is a known tool, the linter rule of the same tool (the same `tool` in its sources).
  It adds the CI rule's sources and enforcers to that rule, and marks it enforced. A CI rule with no linter rule of its
  tool stays a rule of its own, and nothing else is merged.
- **Ids never repeat.** `RuleNumbering` ([`pipeline/number/number.py`](pipeline/number/number.py)) starts after the rules
  the state already holds, so each extracted rule gets a new id.

### The inference step (T7.05)

`InferenceStep` ([`inference/step/step.py`](inference/step/step.py)) infers the conventions that the code follows and
that no rule states, following [UC-F2-05](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md).
It runs at `AdoptStage.INFERENCE`, after the pipeline step and before the merge.

```mermaid
flowchart TD
    cfg{inference enabled?} -- no --> off[Skipped: not run, by configuration]
    cfg -- yes --> tool{Tool installed and headless?}
    tool -- no --> none[Skipped: the reason of each candidate]
    tool -- yes --> brief[Brief: task, rules already stated, answer shape]
    brief --> run[One-shot call: read-only run in a throwaway worktree]
    run --> ans{Structured answer?}
    ans -- no, retry policy left --> run
    ans -- no, none left --> skip2[Skipped: not structured data]
    ans -- yes --> same{Project unchanged during the run?}
    same -- no --> refuse[Refused: SEAgentWriteRefused]
    same -- yes --> ev{Evidence exists?}
    ev -- every evidence --> prop[Proposed rules, merged into the rule they restate]
    ev -- one missing --> drop[Convention dropped]
```

**Business logic**

- **Read only.** The agent reads and searches the code and nothing else
  ([BR-F2-06](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md)).
  The agent runs through the one-shot call of the orchestrator, with the kind `convention-analyst`, which gives it the
  read-only tools of that kind and a throwaway worktree of the project. A run that changes the project is refused.
- **Proposed.** Each convention becomes a rule of status `proposed`, labelled "(Proposed)" until the person confirms it
  ([BR-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md)).
  `InferredRuleMaker` ([`inference/rule/rule.py`](inference/rule/rule.py)) sets the status, never the status the agent
  claims. A convention whose statement restates a rule already extracted adds its evidence to that rule, which keeps
  all its sources ([BR-F2-05](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)).
- **Evidence.** A convention is kept only when it cites at least one file and line, and every cited path is a readable
  file of the project, holds no secret and has that line. `EvidenceCheck` ([`inference/evidence/evidence.py`](inference/evidence/evidence.py))
  judges it, and each source of a kept rule cites its file and line
  ([BR-F2-02](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)).

**The run**

1. **Tool.** `InferenceToolChoice` ([`inference/tool/tool.py`](inference/tool/tool.py)) takes the tool named by the
   `ai-tool` setting alone, or else the registered AI tools the scan found, in their order. It picks the first one that
   is installed and runs without a person ([REQ-T06-02](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)).
2. **Brief.** `InferenceBrief` ([`inference/brief/brief.py`](inference/brief/brief.py)) writes the prompt: the task, the
   languages, the rules already stated so that the agent does not repeat them, the shape of the answer, the patterns of
   the secret files it must not read, and the order to change no file. The prompt holds no file content.
3. **One-shot call.** `ConventionInference` ([`inference/inference/inference.py`](inference/inference/inference.py)) asks
   the agent of the kind `convention-analyst` through `OneShotAgentFactory`, with `InferenceAnswer` as the answer model
   ([REQ-T06-20](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md),
   [D59](../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)). The call runs the
   agent in a throwaway worktree of the project, with the read-only tools of its kind, and refuses a run that changes the
   project. Its retry policy is `agent.default` of `call-retry` in `app.yaml`, which allows two attempts.
4. **Errors.** `ConventionInference` maps the errors of the call to `SEInferenceAgentUnavailableError` (the tool cannot
   run the agent), `SEInferenceTimeoutError` (the run timed out), `SEInferenceRunFailedError` (the run ended without a
   usable result) and `SEInferenceAnswerUnreadableError` (the answer is not structured data). Each one skips the step
   with its reason, and only a timeout marks the step incomplete.
5. **Answer.** `InferenceAnswerReader` ([`inference/answer/answer.py`](inference/answer/answer.py)) reads each convention
   of the `InferenceAnswer` one by one, and drops an invalid one with a warning, so that the others are kept.
6. **Evidence and rules.** `EvidenceCheck` keeps the conventions whose evidence exists, and `InferredRuleMaker` adds them
   to the rules of the state.
7. **Skips.** With the inference switched off, the step prints that it is not run, by configuration, and runs no agent.
   When no tool is installed, registered and headless, it prints the reason of each candidate, and runs no agent. Both
   skips leave the exit code at success, and the rules of the other sources stay.

### The installation (T7.07)

`InstallStep` ([`install/step/step.py`](install/step/step.py)) runs `AdoptionInstall`
([`install/install.py`](install/install.py)) at `AdoptStage.INSTALL`, the step after the review, which has confirmed the rules, and before the
screen, capture, draw and importer steps, which run after it. It follows [UC-F2-07](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md),
and the rule of [BR-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md):
no existing file changes without a backup and a confirmation.

```mermaid
flowchart TD
    st[InstallStep: AdoptionInstall] --> ag{--yes given by an agent?}
    ag -- yes --> refuse[Refused: SEInstallAgentConfirmationError]
    ag -- no --> cfg[AdoptedConfig: harness.yaml from the scan]
    cfg --> ren[AdoptedRuleFiles: the kept rules rendered into the tools' files, nothing written]
    ren --> prev[Preview: new, replaced and unchanged files]
    prev --> same{Nothing to change?}
    same -- yes --> unch[Line: Nothing to change. Exit success, no report]
    same -- no --> dry{--dry-run?}
    dry -- yes --> none[Preview only, nothing written, no report]
    dry -- no --> conf{Confirmed? --yes skips the question}
    conf -- no --> canc[Not confirmed, nothing written, no report]
    conf -- yes --> bak[InstallBackup: copies of the replaced files]
    bak --> wr[InstallWrite: files, harness.yaml and manifest.json]
    wr -- fails --> undo[Replaced files put back from their copies, report failed]
    wr -- written --> doc[Doctor: checks the installed harness]
    doc --> rep[AdoptionReportFile: report.md and report.json]
    rep --> view[InstallView: the summary and the next steps]
```

**The order**

1. **Options.** `AdoptOptions` ([`model/module/adoption/step/option/option.py`](../../model/module/adoption/step/option/option.py))
   holds `--yes` and `--dry-run`. `AdoptFlow` ([`flow/flow.py`](flow/flow.py)) builds it from the command, and
   `AdoptStepFactory` ([`step/factory/factory.py`](step/factory/factory.py)) gives it to every step it builds, so the
   installation reads the same values as the other steps. An agent that gives `--yes` is refused before anything is
   written ([REQ-T08-04](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
2. **Preview.** `AdoptedConfig` ([`install/config/config.py`](install/config/config.py)) builds `harness.yaml` from the
   scan only, and `AdoptedRuleFiles` ([`install/rule/rule.py`](install/rule/rule.py)) renders the kept rules into the
   tools' files. The writes are compared with the project, and the upgrade preview shows each new, replaced and
   unchanged file. Each team file is shown as `kept, team-owned`, and each name clash with its choice, as the section below
   describes. Nothing is written yet.
3. **A second run.** `AdoptFlow` ([`flow/flow.py`](flow/flow.py)) finds `harness.yaml` or the manifest and stops at
   once: it prints `Nothing to change. The project is already adopted.` and the managed line, runs no installation and
   writes no report. The `Nothing to change.` branch of `AdoptionInstall` applies only when every rendered file
   already matches, and `InstallView` ([`install/view/view.py`](install/view/view.py)) prints its own unchanged line.
4. **Dry run.** With `--dry-run`, the preview is shown and nothing is written, and no report is kept.
5. **Confirmation.** `WriteApproval` asks the question once, unless `--yes` is given. A refusal writes nothing.
6. **Backup.** `InstallBackup` ([`install/backup/backup.py`](install/backup/backup.py)) copies each file to be replaced
   into `.hscaffold/adoption/backups/<run id>/`, and the run id is its UTC start time.
7. **Write.** `InstallWrite` ([`install/write/write.py`](install/write/write.py)) writes the managed files, `harness.yaml`
   and the manifest `manifest.json` of [REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md).
   When a write fails, it puts every replaced file back from its copy and the run ends as `failed`.
8. **Doctor.** The doctor checks the installed harness. A passing check ends the run as `installed`; a failing one
   keeps the installation and ends it as `partial`, with the exit code of failure.
9. **Report.** `AdoptionReportFile` ([`install/report/report.py`](install/report/report.py)) writes
   `.hscaffold/adoption/report.md` for people and `report.json` for tools
   ([E-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md)), and refuses a
   report that holds a secret. The screen is [S-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md).

### The team's own files, the name clashes and the rule files (T7.07)

Adoption keeps what the team already has in the folders of the chosen tools. [`OwnedFileSearch`](install/team/team.py)
lists the files of those folders that the harness does not generate, that no exception covers and that do not clash
with a harness file, and only reads them. Each one is kept as it is, shown as `kept, team-owned` in the preview, and
listed in the manifest with `owner: team` when the installation writes it
([`InstallWrite`](install/write/write.py), [BR-F2-08](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md)).
The team's file is never overwritten, and the personal settings files are never listed
([REQ-T13-04](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)).

A name clash is a team file that takes the name of a file the harness would write, such as a skill `board`. The
preview asks the person for each clash, and the choice is one of `ClashChoice`
([BR-F2-07](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md)):

| Choice | The team's file | The harness's file |
| --- | --- | --- |
| `rename` (recommended, first) | Moves to the same path with the suffix of `adoption.rename-suffix` (`-team`), and is listed team-owned | Written at its own path |
| `override` | Moves to `.hscaffold/overrides/` at the same path and wins over the harness's file, which the report names as hidden | Hidden by the override |
| `replace` | Backed up first, then replaced by the harness's file | Written |

A renamed name that is taken too gets a number (`board-team-2`), and the preview shows the final name. With `--yes` and
no terminal, the recommended choice, `rename`, is applied, and the report lists each clash and its choice. Without a
terminal and without `--yes`, nothing is written. The suffix is read from [`app.yaml`](../../conf/app.yaml).

**Rule files are retired after their rules are adopted.** [`RuleFileRetirement`](install/retire/retire.py) lists each
team file that one of the extracted rules came from and whose rules are all kept as harness rules, such as
`.claude/rules/style.md`, and offers to remove it ([UC-F2-07](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md)).
Keep is the first answer: only a typed yes removes a file. The question removes nothing itself. The installation removes
the files chosen, after copying each one to its backup, as the backup rule of [BR-F2-01](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) requires.

**The report of the team's files.** The report of the run has two sections, **Team-owned**, the files kept team-owned,
and **Clashes**, each clash with its choice and its final name or the harness command it hides. They are the `team_owned`
and `clashes` fields of [`AdoptionReport`](../../model/module/adoption/report/report.py), and the screen that shows them is
[S-F2-03](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md).

### What is never written, sent or logged

- **Nothing is written by the scan.** The scan creates no file, no cache and no backup. The review writes only
  `.hscaffold/adoption/review.yaml`, and only when the person decides a rule; no review writes without a terminal. The
  pipeline step writes nothing. Only the installation writes the harness, its backups and its report, after a
  confirmation, as the section below shows. The only read beyond the listing is one byte of a file, to know that it can be read.
- **Nothing is sent.** The scan and the review reach no network. The Git host comes from the remote as Git holds it, and
  the branch protection is read through the host adapter's own client, when the adapter can be built.
- **Nothing secret is logged or kept.** A message of an exception that is no engine error is dropped, since it may quote
  the content of a file, and only its type name is logged. A cause that holds a secret is replaced by the type name. A
  command of a CI file is masked before it is kept, and the pipeline shows only masked commands. The text a person
  types for a rule is never logged, only the counts. A statement that looks like a credential is refused.

### Carrying the open tickets of another harness over (T9.80)

`hscaffold adopt --tickets` moves the open tickets of another harness onto the engine, at the step each one reached
([UC-F2-10](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md),
[D69](../../../../docs/specs/06-decisions/product/d69-a-seamless-move-of-simpleerp-onto-the-engine.md)). It runs alone:
`AdoptFlow` ([`flow/flow.py`](flow/flow.py)) reads its `tickets` flag, set by `--tickets`, and runs `_carry_tickets` and skips the scan, the question and
every adoption step, whatever else was given. The runnable is `TicketCarry`
([`ticket/carry/carry.py`](ticket/carry/carry.py)), built by `TicketCarryFactory`
([`ticket/carry/factory/factory.py`](ticket/carry/factory/factory.py)), which reads the adapters of `harness.yaml`.

The package `ticket/` holds one folder per concern:

| Folder | Holds |
| --- | --- |
| [`ticket/source/`](ticket/source/source.py) | `TicketSourceReader`: reads the ticket folders and the run state of the other harness, read only |
| [`ticket/live/`](ticket/live/live.py) | `LiveRunProbe`: tells the live runs of the other harness and of the engine, from their files only |
| [`ticket/plan/`](ticket/plan/plan.py) | `CarriedPlan`: writes the plan in the engine's format, and proves it means the same |
| [`ticket/journal/`](ticket/journal/journal.py) | `CarriedJournal`: writes the engine's run journal of a carried ticket, its integrated tasks recorded as integrated |
| [`ticket/lookup/`](ticket/lookup/lookup.py) | `CarryLookup`: finds each ticket's card, open pull request and doneness, and only reads |
| [`ticket/view/`](ticket/view/view.py) | `CarryView`: prints the preview, the refusals and the report, in the shape of S-F3-01 |
| [`ticket/carry/`](ticket/carry/carry.py) | `TicketCarry`: the sequence of the run, and its factory in `carry/factory/` |
| [`ticket/exception/`](ticket/exception/carry_errors.py) | `carry_errors.py`: `SECarryError` and its subclasses |

The models are in [`model/module/adoption/ticket/`](../../../model/module/adoption/ticket/).

```mermaid
flowchart TD
    A["hscaffold adopt --tickets"] --> B{"A run is live?"}
    B -->|"yes, not a dry run"| R1["Refused, nothing written"]
    B -->|no| C["Read each open ticket and its run state"]
    C --> D{"Every ticket read, every plan unchanged?"}
    D -->|no| R2["Ticket named, nothing written"]
    D -->|yes| E["Find the cards, pull requests and doneness, read only"]
    E --> F["Leave out the done tickets, show the preview"]
    F --> G{"Dry run, or nothing left to carry?"}
    G -->|yes| S1["Stop, nothing written"]
    G -->|no| H{"Confirmed by the person?"}
    H -->|no| S2["Stop, nothing written"]
    H -->|yes| I["Back up, write the plan, journal and event of each ticket"]
    I -->|"a write fails"| J["Restore the backups, remove the journals"]
    I -->|"every write done"| K["Print the report"]
```

**The run, in order.** The run is refused at the first failing check, before any write:

1. **Read.** `TicketSourceReader` finds the other harness (`CarrySource.BOOTSTRAP` or `CarrySource.ERP`). With no other
   harness, it says so and exits with failure. It reads each open ticket, and its plan, with its run state.
2. **Check.** A live run stops the carry-over, unless the run is a dry run (BR-F2-09). Every plan is converted into
   the engine's tasks, and `CarriedPlan` proves each material field keeps its value. An unreadable ticket or a changed
   plan is named and nothing is written.
3. **Preview.** `CarryLookup` only reads. It sets each ticket's `done` from the board (its issue closed or its card in
   the Done column) and from `git ls-tree origin/develop -- docs/tickets/<ID>` (the folder has reached develop). A
   ticket that is done is left out: it is neither shown, written nor carried. It finds the card of each other ticket on
   the board (`CardCheck`: found, missing, several or not checked), and its open pull request, matched by the head
   branch `feature/<ID>`, or else by a commit subject holding the ticket id. A ticket neither the board nor Git settled
   is listed with `NOT_CHECKED_LINE` and carried by nothing. The preview lists one line per ticket not done, with its
   stage.
4. **Confirm.** A dry run stops here, with exit code `0`. An agent never gives `--yes` to this step
   (`SECarryAgentConfirmationError`). Otherwise `WriteApproval` asks once, with the question of the carry-over.
5. **Back up.** Each file that will change is copied to `.hscaffold/adoption/backups/<run id>/`, where the run id is
   the UTC time of the run. A failed copy stops the run before anything is written.
6. **Write.** For each ticket, `CarriedPlan` writes the plan, `CarriedJournal` writes the run journal of
   [E-F5-03](../../../../docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), and one event is added to the
   ticket's progress file.
7. **Report.** `CarryReport` names the carried tickets, the skipped ones and the backup folder.

**The restore.** When a write fails with an `OSError` or an engine error, `_restore` puts the backed up files back,
removes the journals this run started to write, and raises `SECarryWriteError`. The copies stay in the backup folder,
and the message names it.

**The state table.** The stage of each ticket decides what the engine does with it
([UC-F2-10](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md)):

| Stage with the other harness | What the engine does |
| --- | --- |
| Not planned (`CarryStage.NOT_PLANNED`) | Nothing to carry: the ticket and its card stay as they are |
| Awaiting approval (`CarryStage.AWAITING_APPROVAL`) | The plan is kept, still awaiting the approval |
| Approved (`CarryStage.APPROVED`) | The plan and its approval are kept, and the ticket may start |
| Stopped (`CarryStage.STOPPED`) | The integrated tasks are recorded as integrated, and the run resumes at the first wave with work left |
| Code review (`CarryStage.CODE_REVIEW`) or push approved (`CarryStage.PUSH_APPROVED`) | The uncommitted code is not touched, and the engine finishes the ticket |
| Pull request open (`CarryStage.PULL_REQUEST`) | Nothing changes: it merges as it is |

The engine then works each ticket from the state the table gives it. `adopt --tickets` writes nothing beyond that.

**Why an approval is kept only on a plan proven unchanged.** A person's approval of a plan in the other harness
(UC-F5-03) is a decision about the text that was approved. `CarriedPlan` compares the material fields of the plan
before anything is written, and again on the file it wrote. If they differ, the run is refused and the ticket is named, with nothing
written (BR-F2-09). No agent gives the approval (REQ-T08-04).

**Why a live run refuses the carry-over, and a dry run may run alongside.** A ticket still running in the other harness,
or in the engine, would have its files written under it. `LiveRunProbe` reads only files, and a run whose state has
not changed for a while counts as stopped. A live run refuses a write, but a dry run writes nothing, so it may run at
the same time.

**The backup folder and a second run.** Every write is preceded by a copy in `.hscaffold/adoption/backups/<run id>/`,
and nothing is ever deleted there. A second run reads the tickets again. A ticket already carried is not left to carry
over (`CarriedTicket.carried`), so it is listed as skipped and its files are not written again. When none is left, the
run prints that nothing is to carry over, and it changes nothing.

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
must run after the question is one whose stage comes after `AdoptStage.SCAN`: the merge and the review are such steps.

### Company question

After the review, `ReviewStep` asks whether the project extends a company (D61, [`REQ-T01-13`](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md)). The answer is written as
`extends` in the built `harness.yaml`, and the company's locked keys then apply to the project ([`BR-F3-11`](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md)).

## 🕸️ Code graph

![graphify graph of this folder](.graphify/graph.svg)

How to read it: each node is a class or a file of the folder, and each edge is a use: the review, the scan, the
instruction step, the linter, the pipeline readers and their views are the densest part. The most connected nodes are
`ReviewLedger` (21 edges), `ReviewView` (21 edges), `ProjectTree` (21 edges), `AdoptStep` (19 edges), `ReviewFile`
(17 edges) and `LinterStep` (12 edges), with `InstructionExtractor` and `InstructionDocument` among the nodes that the
instruction step adds. The drawing is redone with
`python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/adoption`, whenever the code changes.

## 📁 Structure

```text
adoption/
├── .graphify/            # The graph of this folder
├── README.md             # This page
├── __init__.py           # The package, with no code of its own
├── capture/              # The capture of the screenshots of a running application (T7.09)
│   ├── account/          # CaptureAccountGuard: refuses every account that is not a test account
│   ├── exception/        # adoption_capture_errors.py: SEAdoptionCaptureError and its subclasses
│   ├── plan/             # ApplicationShotPlan: one shot per screen, state, device and theme
│   ├── report/           # ApplicationCaptureReport: prints the outcome of each shot
│   ├── request/          # ApplicationRequestBuilder: turns a shot into a capture request
│   ├── run/              # ApplicationCaptureRun: takes the shots, writes the PNG files and rows
│   ├── source/           # CaptureSource: reads the configuration and the screen inventory
│   └── step/             # AdoptCaptureStep: the step of AdoptStage.CAPTURE
├── draw/                 # The drawing of the screen specifications (T7.10)
│   └── step/             # AdoptDrawStep: the step of AdoptStage.DRAW
├── exception/            # adoption_errors.py: SEAdoptionError and its subclasses
├── flow/                 # flow.py: AdoptFlow, the flow of hscaffold adopt
├── importer/             # The import of a BMAD or OpenSpec project (T7.11), last, only with --from
│   ├── importer.py       # SourceImport: previews, asks, backs up, writes the pages and the map
│   ├── map/              # ImportMapFile: reads and writes .hscaffold/imports/<source>.json
│   ├── page/             # ImportedPage: fills a page with the block of an item
│   ├── plan/             # ImportPlanner: create, replace, unchanged or not imported, writes nothing
│   ├── exception/        # importer_errors.py: SEImporterError and its subclasses
│   ├── source/           # ImportSourceReader: the base of the readers, which only read
│   │   ├── bmad/         # BmadReader: the PRD, the epics, the brief, the architecture and the stories
│   │   └── openspec/     # OpenSpecReader: the capabilities and the live changes, as deltas
│   ├── step/             # ImporterStep: the step of AdoptStage.IMPORTER
│   └── view/             # ImportView: prints the preview and the report
├── install/              # The installation with backups, the manifest and the report (T7.07)
│   ├── backup/           # InstallBackup: copies each replaced file to backups/<run id>/
│   ├── config/           # AdoptedConfig: builds harness.yaml from the scan only
│   ├── exception/        # install_errors.py: SEInstallError and its subclasses
│   ├── install.py        # AdoptionInstall: the preview, the confirmation, the write, the doctor and the report
│   ├── report/           # AdoptionReportFile: writes report.md and report.json
│   ├── retire/           # RuleFileRetirement: offers to remove a team rule file whose rules were all adopted
│   ├── rule/             # AdoptedRuleFiles: renders the kept rules into the tools' files
│   ├── step/             # InstallStep: the step after the review, before the screen, at AdoptStage.INSTALL
│   ├── team/             # OwnedFileSearch: lists the team's own files, shown kept and listed team-owned
│   ├── view/             # InstallView: prints the summary, the next steps and the unchanged line
│   └── write/            # InstallWrite: writes the managed files, harness.yaml and the manifest, undone on failure
├── inference/            # The inference of the code conventions by a read-only agent (T7.05)
│   ├── answer/           # InferenceAnswerReader: reads the conventions of the agent's answer
│   ├── brief/            # InferenceBrief: writes the prompt, which holds no file content
│   ├── evidence/         # EvidenceCheck: keeps the conventions whose evidence lines exist
│   ├── exception/        # inference_errors.py: SEInferenceError and its subclasses
│   ├── inference/        # ConventionInference: asks the convention analyst through the one-shot call
│   ├── rule/             # InferredRuleMaker: proposed rules, merged into the rule they restate
│   ├── secret/           # SecretFilePattern: the patterns of the files the agent never reads
│   ├── step/             # InferenceStep: the step of AdoptStage.INFERENCE
│   └── tool/             # InferenceToolChoice: the first installed tool that runs headless
├── instruction/          # The instruction step: the rules of the AI coding tool instructions
│   ├── document/         # InstructionDocument: reads a file and follows its includes
│   ├── extraction/       # InstructionExtractor: asks the tools and gives one extraction
│   ├── file/             # InstructionFile: reads one file, safely, with its size and encoding limits
│   ├── rule/             # InstructionRules: builds the rules, joins identical statements
│   ├── secret/           # SecretRemoval: removes the values of key words
│   ├── step/             # InstructionStep: the second step of the flow
│   └── view/             # InstructionView: prints the files read and the gaps
├── linter/               # The linter and formatter rules (T7.03)
│   ├── extraction/       # LinterExtraction: asks the packs to read each file, merges the rules
│   ├── merge/            # SettingMerge: one rule for the same statement in the same language
│   ├── rule/             # SettingRule: one setting to one rule, with its source and enforcer
│   ├── step/             # LinterStep: the linter step of the flow, at AdoptStage.LINTER
│   └── view/             # LinterView: prints the rules and the files not read
├── merge/                # The merge of the rules, one step
│   └── step/             # MergeStep: merges the rules of every source, one rule each
├── pipeline/             # The pipeline step (T7.04): what CI, hooks, CODEOWNERS and protection enforce
│   ├── check/            # CheckCommand: the check a shell command runs, read as text
│   ├── ci/               # CiRuleReader: the jobs of the CI files, one rule per job that runs a check
│   ├── hook/             # HookRuleReader: pre-commit and Git hook files, never run
│   ├── join/             # RuleJoin: a CI rule joins the linter rule of the same tool
│   ├── number/           # RuleNumbering: gives each extracted rule its id, never twice
│   ├── owner/            # CodeOwnerRuleReader: the lines of the code owners files
│   ├── protection/       # ProtectionRuleReader: the branch protection a Git host adapter reads
│   └── step/             # PipelineStep: the step of the stage PIPELINE, joins and shows the rules
├── review/               # The review of the proposed rules (UC-F2-06)
│   ├── review.py         # RuleReview: interactive or unattended, confirms what is kept
│   ├── exception/        # review_errors.py: SEReviewError and SEReviewFileError
│   ├── file/             # ReviewFile: reads and writes .hscaffold/adoption/review.yaml
│   ├── interaction/      # ReviewInteraction: the keys of the rule prompt, StatementPrompt for an edit
│   ├── ledger/           # ReviewLedger: the decisions applied to the rules, no IO
│   ├── merge/            # RuleMerge: one rule per statement, with all its sources
│   ├── step/             # ReviewStep: the review of the flow, sets the exit code
│   └── view/             # ReviewView: the rules by group, the markers and the summary (S-F2-02)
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
├── screen/               # The screens of an existing application (T7.08), and their specifications (T7.10)
│   ├── account/          # ScreenAccounts: the accounts the running application signs in with
│   ├── application/      # RunningApplication: started and stopped with its child processes, and its factory
│   ├── coverage/         # ScreenCoverage: the screen rows of the coverage file
│   ├── drive/            # ScreenDrive: drives the running application to each screen and state
│   ├── inventory/        # ScreenInventoryFile: writes screen-inventory.json
│   ├── link/             # ScreenLinks: follows the links of each page, within gui.adopt.max-screens
│   ├── route/            # ScreenRouteFinder: the routes the language packs scan
│   ├── spec/             # The screen specifications, drawn by ScreenDrawing (T7.10)
│   │   ├── agent/        # DrawingAgent: one read-only screen-drawer agent, asked through the one-shot call
│   │   ├── brief/        # DrawingBrief: the brief the agent is given
│   │   ├── check/        # DraftCheck: the sections, marks, sources and states of a draft
│   │   ├── drawing/      # ScreenDrawing: draws every screen, then writes what may be written
│   │   ├── exception/    # drawing_errors.py: SEDrawingError and its subclasses
│   │   ├── page/         # DrawnPage: the body of a page, its proposal and its skeleton
│   │   ├── record/       # DraftRecordFile: reads and writes screen-drawing.json
│   │   ├── report/       # DrawingReport: prints one line per screen and the counts
│   │   └── source/       # DrawingSource: reads the configuration, the inventory and the manifest
│   ├── step/             # ScreenStep: the screen step of the flow, at AdoptStage.SCREEN
│   └── view/             # ScreenView: prints the screens found, and what failed
├── step/             # The steps: AdoptStep, its registry and its factory
└── ticket/            # The carry-over of the open tickets of another harness (T9.80), with --tickets
    ├── carry/         # TicketCarry: the run of the carry-over, and TicketCarryFactory in factory/
    ├── exception/     # carry_errors.py: SECarryError and its subclasses
    ├── journal/       # CarriedJournal: the engine's run journal of a carried ticket
    ├── live/          # LiveRunProbe: tells the live runs of both harnesses, from their files
    ├── lookup/        # CarryLookup: finds each card and open pull request, read only
    ├── plan/          # CarriedPlan: the plan in the engine's format, proven to mean the same
    ├── source/        # TicketSourceReader: reads the open tickets and their run state
    └── view/          # CarryView: prints the preview, the refusals and the report
    ├── step.py           # AdoptStep: the base of the steps, one runnable per run
    ├── factory/          # AdoptStepFactory: builds a step
    └── registry/         # AdoptStepRegistry: finds the step of each stage in its folder
```

## 📖 Related documentation

- [P7, project adoption](../../../../docs/specs/00-vision/roadmap/phases/08-p7-project-adoption.md) and
  [F2, project adoption](../../../../docs/specs/02-functional/f02-project-adoption/README.md).
- [UC-F2-08, import a BMAD or OpenSpec project](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md),
  [BR-F4-01, one page per item with its ID](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md),
  [BR-F4-04, nothing is invented](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md),
  [E-F4-05, change proposal](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md),
  [REQ-T01-03, every command can run again and does nothing twice](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
  and [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- [UC-F2-01, scan an existing project](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md),
  [UC-F2-04, extract what CI, hooks, CODEOWNERS and branch protection enforce](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md),
  [UC-F2-06, review and confirm the proposed rules](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md),
  [S-F2-01, scan results](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md),
  [S-F2-02, rule review](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md),
  [FL-F2-01, adopt an existing project](../../../../docs/specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md),
  [BR-F2-01, no existing file changed without a backup](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md),
  [BR-F2-02, every extracted rule cites its source file and line](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md),
  [BR-F2-03, an inferred convention stays proposed until confirmed](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md),
  [BR-F2-04, a rule with no enforcer is listed as unenforced](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md),
  [BR-F2-05, the same rule from several sources is one rule](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md),
  [REQ-T08-03, no credential in a configuration file or a log](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md),
  [REQ-T09-02, non-interactive mode asks nothing](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)
  and [REQ-T01-05, packs and adapters found through a registry](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).
- [UC-F2-07, install the harness on the adopted project](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md),
  [E-F2-03, adoption report](../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md),
  [S-F2-03, adoption report](../../../../docs/specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md)
  and [REQ-T07-02, manifest of managed files](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md).
- [UC-F2-02, extract the rules of the AI coding tool instructions](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md),
  with [BR-F2-02, every extracted rule cites its source file and line](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md),
  [BR-F2-04, a rule with no enforcer is listed as unenforced](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)
  and [BR-F2-05, the same rule from several sources is one rule](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md).
- [UC-F2-03, extract the rules of the linter and formatter configuration](../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md),
  [BR-F2-02, every extracted rule cites its source file and line](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md),
  [BR-F2-04, a rule with no enforcer is listed as unenforced](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md),
  [BR-F2-05, the same rule from several sources is one rule](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md),
  [E-F2-01, extracted rule](../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md),
  [E-F2-02, rule source](../../../../docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) and
  [REQ-T02-01, a language is added by a pack, never by changing the engine](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md).
- [D11, adopt extracts from four sources](../../../../docs/specs/06-decisions/product/d11-adopt-extracts-from-four-sources.md).
- [UC-F10-08, draw the screen specifications from the code and the screenshots](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md),
  [FL-F10-02, from an existing application to screen specifications](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md),
  [BR-F10-05, reverse-engineered screens stay proposed until confirmed](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md),
  [S-F10-01, mock-up and screenshot report](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md),
  [REQ-T06-02, agents started through the AI coding tool adapter](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)
  and [D28, GUI mock-ups and screenshots](../../../../docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md).
- [The modules](../README.md), [the setup module](../setup/README.md) and
  [the repository layout](../../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
