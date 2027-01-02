🏠 [Harness-Scaffold specifications](../../../README.md) › 🎯 [Vision](../../README.md) › 🛣️ [Roadmap](../README.md) › 🗓️ [Phases](README.md) › 🛣️ P7: Project adoption

# 🛣️ P7: Project adoption

**Status:** ✅ specified

> [!NOTE]
> P7 builds `hscaffold adopt`: the scan of an existing project, the extraction of its rules from the four sources of [D11](../../../06-decisions/product/d11-adopt-extracts-from-four-sources.md), the review by the maintainer and the installation of the harness with backups, and, for an application with a graphical interface only, the screens found, captured and specified ([D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md)).
> It leaves specifying the existing code to the retro-specs of [F4](../../../02-functional/f04-specifications/README.md) (P3), generating mock-ups from specifications to P3, and the board, release and QA modules to P6 and P8.

## <a id="goal"></a>🎯 Goal

At the end of P7, a [maintainer of an existing project](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) runs `hscaffold adopt` in a repository that already has code, CI and written instructions, and gets the harness installed beside what exists, with the rules the project already follows confirmed one by one:

- **A scan** that names the languages, package managers, Git host, CI, AI coding tool files and specifications found ([F2](../../../02-functional/f02-project-adoption/README.md), UC-F2-01).
- **Rules from four sources**, each citing its file and line ([D11](../../../06-decisions/product/d11-adopt-extracts-from-four-sources.md), BR-F2-02): the AI coding tool instructions, the linter and formatter configuration, CI with hooks and branch protection, and the conventions a read-only agent infers from the code.
- **Honest labels.** An inferred rule stays "(Proposed)" until confirmed (BR-F2-03), a rule with no enforcer is listed as unenforced (BR-F2-04), and the same rule found twice is one rule with all its sources (BR-F2-05).
- **A review** where the maintainer confirms, edits or rejects each rule before anything is installed ([S-F2-02](../../../02-functional/f02-project-adoption/README.md)).
- **Screens of an existing application, for a graphical interface only.** The screens of a running application are found from the routes the language packs scan, captured with test accounts and test data, and drawn into screen specifications marked "(Proposed)" until confirmed ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), UC-F10-06 to UC-F10-08, BR-F10-05, BR-F10-06, [D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md)). An application without a graphical interface has none of this (BR-F10-01).
- **An import of a BMAD or OpenSpec project** into the specifications, every ID kept as an alias, nothing overwritten without a backup and a confirmation ([UC-F2-08](../../../02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md)). It is opt-in: without it, `adopt` does what it did.
- **An installation** that changes no existing file without a backup and a confirmation (BR-F2-01), as managed files with a manifest ([T7](../../../03-technical/t07-templates-and-managed-files/README.md)), and an adoption report ([E-F2-03](../../../02-functional/f02-project-adoption/README.md)).

## <a id="scope"></a>🧺 Scope

**Capabilities.** [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md) and the reverse-engineering part of [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), built on [T2 Language packs](../../../03-technical/t02-language-packs/README.md), [T3 Git host adapters](../../../03-technical/t03-git-host-adapters/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md), [T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md) and [T7 Templates and managed files](../../../03-technical/t07-templates-and-managed-files/README.md), all built in P1 to P5. For graphical applications it adds [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) and [T12 Rendering and capture](../../../03-technical/t12-rendering-and-capture/README.md), whose capture P3 builds.

| Item | What P7 builds | Closed in |
| --- | --- | --- |
| UC-F2-01 ([F2](../../../02-functional/f02-project-adoption/README.md)) | The scan of languages, package managers, Git host, CI, AI tool files and specifications, shown on S-F2-01 | P7 |
| UC-F2-02 ([F2](../../../02-functional/f02-project-adoption/README.md)) | One proposed rule per instruction of `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursor/rules`, `.claude/` and `.codex/` | P7 |
| UC-F2-03 ([F2](../../../02-functional/f02-project-adoption/README.md)) | One rule per enforced setting of the linter and formatter configuration, with the setting as its enforcer | P7 |
| UC-F2-04 ([F2](../../../02-functional/f02-project-adoption/README.md)) | Rules from CI, pre-commit and Git hooks, CODEOWNERS and branch protection | P7 |
| UC-F2-05 ([F2](../../../02-functional/f02-project-adoption/README.md)) | Conventions inferred by a read-only agent, proposed as "(Proposed)" | P7 |
| UC-F2-06 ([F2](../../../02-functional/f02-project-adoption/README.md)) | The rule review: confirm, edit, reject (S-F2-02) | P7 |
| UC-F2-07 ([F2](../../../02-functional/f02-project-adoption/README.md)) | The installation with backups and the adoption report (S-F2-03) | P7 |
| UC-F2-08 ([F2](../../../02-functional/f02-project-adoption/README.md)) | The import of a BMAD or OpenSpec project into the specifications, every ID kept as an alias, nothing overwritten without backup and confirmation, today's `adopt` unchanged | P7 (T7.11) |
| FL-F2-01 ([F2](../../../02-functional/f02-project-adoption/README.md)) | The whole flow, scan to report | P7 |
| BR-F2-01 to BR-F2-06 ([F2](../../../02-functional/f02-project-adoption/README.md)) | Backups, citations, "(Proposed)" status, unenforced rules, merged sources, read-only inference | P7 |
| E-F2-01 to E-F2-03 ([F2](../../../02-functional/f02-project-adoption/README.md)) | The extracted rule, the rule source and the adoption report models | P7 |
| UC-F10-06 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | Find the screens of a running application from the routes the packs scan | P7 (T7.08) |
| UC-F10-07 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | Take the screenshots of an existing application with test accounts and test data | P7 (T7.09) |
| UC-F10-08 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | Draw the screen specifications from the code and the screenshots, as "(Proposed)" | P7 (T7.10) |
| FL-F10-02 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | From an existing application to screen specifications | P7 |
| BR-F10-01, BR-F10-05, BR-F10-06 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | Only a graphical application is concerned, reverse-engineered screens stay "(Proposed)" until confirmed, screenshots never show real personal data | P7 |
| REQ-T12-07 ([T12](../../../03-technical/t12-rendering-and-capture/README.md)) | A running application driven to each screen and state | P7 (T7.08) |
| REQ-T12-02 to REQ-T12-06 ([T12](../../../03-technical/t12-rendering-and-capture/README.md)) | The captures per device and theme and their stability, built in P3 and used on the running application | P3 (T3.11), exercised in P7 |
| REQ-T02-04 ([T2](../../../03-technical/t02-language-packs/README.md)) | Adoption of a repository that mixes packs, such as Python and TypeScript. The choice still waits for [Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) | P2 (T2.04), exercised in P7 |
| REQ-T07-02, REQ-T07-04 ([T7](../../../03-technical/t07-templates-and-managed-files/README.md)) | The manifest of what adoption installs and the drift check on it | P1 (T1.02, T1.04), exercised in P7 |
| REQ-T08-03 ([T8](../../../03-technical/t08-credentials-and-safety/README.md)) | No secret found in a scanned file is copied into a proposed rule or the report | P4, exercised in P7 |

## <a id="epics"></a>🪜 Epics

| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |
| --- | --- | --- | --- | --- | --- |
| E7.1 | Extraction | The scan, then one extractor per source of [D11](../../../06-decisions/product/d11-adopt-extracts-from-four-sources.md), all producing the same extracted-rule model with its sources | `src/hscaffold/module/adoption/{scan,instruction,linter,pipeline,inference,importer}/`, `src/hscaffold/model/module/adoption/{scan,rule}/`, the readers in `src/hscaffold/extension/adapter/ai/<tool>/instructions/`, `src/hscaffold/extension/pack/<pack>/linters/` and `src/hscaffold/extension/adapter/git/<host>/protections/`, `tests/module/adoption/` | 6: T7.01 to T7.05, T7.11 | The scan model and its report; the AI-tool instruction reader per adapter; the linter and formatter readers per pack; the CI, hook and branch-protection reader per Git host adapter; the inference agent and its read-only guard; the importers of BMAD and OpenSpec projects |
| E7.2 | Adoption | The review of the proposed rules and the installation with backups, ending in the adoption report | `src/hscaffold/module/adoption/{review,install}/`, `src/hscaffold/model/module/adoption/report/`, `src/hscaffold/command/adoption/adopt.py`, `tests/module/adoption/`, `tests/e2e/adoption/` | 2: T7.06 to T7.07 | The review screen and its decisions; the backup store; the installation through the manifest; the end-to-end run on sample projects |
| E7.3 | Screens of an existing application | For a graphical interface only: the screens of a running application found, their screenshots with test data, and the screen specifications drawn from the code and the screenshots, as "(Proposed)" ([D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md)) | `src/hscaffold/module/adoption/{screen,capture,screen/spec}/`, `src/hscaffold/extension/pack/<pack>/routes/`, `tests/module/adoption/` | 3: T7.08 to T7.10 | The route scanner per pack; the capture driver and the test accounts; the screen specification drawing |

**Total: 3 epics, 11 tickets.**

## <a id="sprints"></a>🗓️ Sprint plan

A sprint groups tickets for reading, with no fixed length or dates. A ticket starts as soon as its own prerequisites (the ticket graph) are merged and the start rule allows it, as many at once as possible, under the team's cap ([D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md), [D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)). Sprint numbers continue across the whole roadmap: P7 holds S19 and S20.

| Sprint | Tickets | Sprint goal | What can be shown |
| --- | --- | --- | --- |
| [🗓️ S19](#s19) | T7.01 Scan of an existing project · T7.02 Rules of the AI coding tool instructions · T7.03 Rules of the linter and formatter configuration · T7.04 What CI, hooks and branch protection enforce · T7.08 Screens of a running application found · T7.09 Screenshots of an existing application | The scan, three deterministic extractors and the screens | `hscaffold adopt --scan-only` on a sample project lists what it found and the rules of three sources, each with its file and line, and, on a sample web application, its screens found and photographed |
| [🗓️ S20](#s20) | T7.05 Code conventions inferred by an agent · T7.06 Review and confirmation of the proposed rules · T7.07 Installation on the adopted project, with backups · T7.10 Screen specifications drawn from the code and the screenshots · T7.11 Importers from BMAD and OpenSpec | The inference, the review, the installation, the screen specifications and the importers | The [demo](#demo) of this page |

**Total: 11 tickets** (S19 6, S20 5).

### <a id="s19"></a>S19: the scan, three deterministic extractors and the screens found

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T7.01 Scan of an existing project | `hscaffold adopt` starts by scanning the folder: languages, package managers, Git host (from the remote), CI files, AI coding tool files and specifications if any, through the registries of packs and adapters ([UC-F2-01](../../../02-functional/f02-project-adoption/README.md), [REQ-T01-05](../../../03-technical/t01-engine-core/README.md)). The scan changes nothing and is shown as S-F2-01. The extracted-rule and rule-source models the other tickets of the epic fill ([E-F2-01](../../../02-functional/f02-project-adoption/README.md), [E-F2-02](../../../02-functional/f02-project-adoption/README.md)) and the registry of steps of the `adopt` flow, through which the later tickets add their step, are built here. | `src/hscaffold/module/adoption/scan/`, `src/hscaffold/model/module/adoption/scan/`, `src/hscaffold/model/module/adoption/rule/`, `src/hscaffold/command/adoption/adopt.py`, `tests/module/adoption/scan/` | On a sample project of each pack, `hscaffold adopt --scan-only` (a flag proposed here) prints what the sample holds and writes no file (the folder's hash is the same before and after). The scan runs on Windows, macOS and Linux in CI. |
| T7.02 Rules of the AI coding tool instructions | One proposed rule per instruction found in `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursor/rules`, `.claude/` and `.codex/`, each with its file and line, read through each AI coding tool adapter ([UC-F2-02](../../../02-functional/f02-project-adoption/README.md), BR-F2-02). | `src/hscaffold/module/adoption/instruction/`, `src/hscaffold/extension/adapter/ai/claude/instruction/`, `src/hscaffold/extension/adapter/ai/codex/instruction/`, `src/hscaffold/extension/adapter/ai/gemini/instruction/`, `src/hscaffold/extension/adapter/ai/cursor/instruction/`, `tests/module/adoption/instruction/` | A sample with a `CLAUDE.md` and a `.cursor/rules` file gives one rule per instruction, each citing file and line. A sample with none of the files gives no rule and no error. |
| T7.03 Rules of the linter and formatter configuration | One rule per enforced setting of ruff, mypy, ESLint, Prettier and `tsconfig`, with the setting as its enforcer, read through each language pack ([UC-F2-03](../../../02-functional/f02-project-adoption/README.md), [REQ-T02-01](../../../03-technical/t02-language-packs/README.md)). | `src/hscaffold/module/adoption/linter/`, `src/hscaffold/extension/pack/python/linter/`, `src/hscaffold/extension/pack/typescript/linter/`, `tests/module/adoption/linter/` | A sample whose `pyproject.toml` enables a ruff rule gives a rule whose enforcer is that setting and whose citation is its line. Adding a reader for a new tool needs no change to the engine. |
| T7.04 What CI, hooks and branch protection enforce | Rules from the CI files, pre-commit and Git hooks, CODEOWNERS and the branch protection the Git host adapter can read, as rules with the check as their enforcer ([UC-F2-04](../../../02-functional/f02-project-adoption/README.md), [REQ-T03-01](../../../03-technical/t03-git-host-adapters/README.md)). | `src/hscaffold/module/adoption/pipeline/`, `src/hscaffold/extension/adapter/git/github/protection/`, `src/hscaffold/extension/adapter/git/gitlab/protection/`, `src/hscaffold/extension/adapter/git/bitbucket/protection/`, `tests/module/adoption/pipeline/` | A sample with a CI job that runs a linter and a CODEOWNERS file gives a rule for each. Branch protection that cannot be read (plain Git, no credential) is listed as not read, never guessed ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/README.md)). |
| T7.08 Screens of a running application found | For an application that declares a graphical interface, the screens found from the routes the language packs scan and by driving the running application to each screen and state ([UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [REQ-T12-07](../../../03-technical/t12-rendering-and-capture/README.md), [BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)). The application is started with a command given in the adoption configuration, and the key of that command is set in the ticket. An application with no graphical interface is reported as having none | `src/hscaffold/module/adoption/screen/`, `src/hscaffold/extension/pack/python/route/`, `src/hscaffold/extension/pack/typescript/route/`, `tests/module/adoption/screen/` | On a sample web application with three routes, the list of screens has three entries, each with its route and its states. A sample command-line project reports no graphical interface and writes nothing. Nothing is written to the application's folder |
| T7.09 Screenshots of an existing application | A screenshot of each screen and state found, taken with test accounts and test data, per device and theme, through the capture of P3 ([UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [REQ-T12-02](../../../03-technical/t12-rendering-and-capture/README.md), [REQ-T12-05](../../../03-technical/t12-rendering-and-capture/README.md), [REQ-T12-06](../../../03-technical/t12-rendering-and-capture/README.md), [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)). The test accounts and data are given in the adoption configuration and never real ones | `src/hscaffold/module/adoption/capture/`, `tests/module/adoption/capture/` | On the sample application, one screenshot per screen, state, device and theme exists, and taking them twice gives the same files. A run with an account marked as real refuses to start and says so. The run's outputs hold no secret ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/README.md)) |

### <a id="s20"></a>S20: inference, review, installation and screen specifications

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T7.05 Code conventions inferred by an agent | A read-only agent, started through the AI coding tool adapter, that proposes the conventions the code follows without a written rule, each marked "(Proposed)" with the files that show it ([UC-F2-05](../../../02-functional/f02-project-adoption/README.md), BR-F2-03, BR-F2-06, [REQ-T06-02](../../../03-technical/t06-orchestrator/README.md)). | `src/hscaffold/module/adoption/inference/`, `tests/module/adoption/inference/` | The agent run has no write tool: a test that makes it try to write fails the run and leaves the folder unchanged. Every inferred rule carries "(Proposed)" and at least one file. The run's cost limits wait for [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md). |
| T7.06 Review and confirmation of the proposed rules | The review screen: rules grouped by source, the same rule from several sources merged into one with all its sources, unenforced rules marked, and the maintainer's confirm, edit or reject saved ([UC-F2-06](../../../02-functional/f02-project-adoption/README.md), BR-F2-04, BR-F2-05, S-F2-02). Non-interactive mode asks nothing and installs no rule that was not confirmed (from [REQ-T09-02](../../../03-technical/t09-terminal-experience/README.md)). | `src/hscaffold/module/adoption/review/`, `tests/module/adoption/review/` | A rule found by two sources shows once with both. A rejected rule is not in the result. With no TTY, the run keeps every "(Proposed)" rule out and exits with a message naming what waits for review. |
| T7.07 Installation on the adopted project, with backups | The installation of the harness on the project: every existing file the harness would replace is copied to a backup first and replaced only after confirmation, the new files go in the manifest, and the adoption report lists rules, sources, backups and unenforced rules ([UC-F2-07](../../../02-functional/f02-project-adoption/README.md), BR-F2-01, E-F2-03, S-F2-03, [REQ-T07-02](../../../03-technical/t07-templates-and-managed-files/README.md)). | `src/hscaffold/module/adoption/install/`, `src/hscaffold/model/module/adoption/report/`, `src/hscaffold/command/adoption/adopt.py`, `tests/module/adoption/install/`, `tests/e2e/adoption/` | The end-to-end test, on temporary copies of a Python sample and a TypeScript sample, on the three systems: every replaced file has its backup with the same bytes, `hscaffold doctor` passes, and running `adopt` again changes nothing ([REQ-T01-03](../../../03-technical/t01-engine-core/README.md)). |
| T7.10 Screen specifications drawn from the code and the screenshots | A screen specification page per screen found, from the code and its screenshots, with its states, every statement marked "(Proposed)" and citing the file or the screenshot that shows it ([UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [FL-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [BR-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)), and a coverage row for each ([E-F4-03](../../../02-functional/f04-specifications/README.md)) | `src/hscaffold/module/adoption/screen/spec/`, `tests/module/adoption/screen/spec/` | On the sample application, one page per screen exists, each statement marked "(Proposed)" with its source, and the specification check of P3 passes on them. A page with a statement that cites no source fails a test. The agent that draws them has no write tool outside the specifications folder |
| T7.11 Importers from BMAD and OpenSpec | The import of a BMAD project (its brief, PRD, architecture and ticket tree) and of an OpenSpec project (its specifications and changes) into the specifications of the project: one page per item with its next free ID, every ID of the source kept as an alias, changes read as the deltas of [T3.37](04-p3-rules-and-specifications.md), run as a step of the `adopt` flow with a flag (`--from bmad` or `--from openspec`) ([UC-F2-08](../../../02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md), BR-F2-01, [D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)). A file of the source is read, never changed. | `src/hscaffold/module/adoption/importer/`, `tests/module/adoption/importer/` | On a sample BMAD project and a sample OpenSpec project, the import writes pages that pass the specification check, each source ID is found as an alias, and the sample's own files are byte-identical afterwards. A page that would replace an existing one is backed up and asked about (BR-F2-01). Without the flag, `hscaffold adopt` behaves as before and the existing tests pass unchanged. A finding of the import is a clarification question, the exit code unchanged. |

## <a id="demo"></a>📽️ Demo

A [maintainer of an existing project](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) shows, on a sample repository with a `CLAUDE.md`, a ruff and ESLint configuration, a CI file and a CODEOWNERS file:

1. **The scan.** `hscaffold adopt --scan-only` lists the languages, package manager, Git host, CI and AI tool files found, and writes nothing.
2. **The proposed rules.** `hscaffold adopt` shows the rules by source, each with its file and line. The ruff setting is a rule with an enforcer, a sentence of `CLAUDE.md` with no check is listed as unenforced.
3. **The inference.** The conventions the agent found are marked "(Proposed)", and the run could not write a file.
4. **The review.** The maintainer confirms most rules, edits one and rejects one. The summary is shown before anything is written.
5. **The installation.** The files the harness replaces are copied to the backup folder first. `hscaffold doctor` passes and the adoption report lists the rules, their sources and the backups.
6. **The screens.** On a sample web application, `hscaffold adopt` lists its screens, takes their screenshots with test data and draws one screen specification per screen, every statement "(Proposed)" with its source. On a command-line project it says there is no graphical interface.
7. **The import.** On a sample BMAD project, `hscaffold adopt --from bmad` writes its brief, PRD and tickets as specification pages with their IDs kept as aliases, and changes none of its files.
8. **Again.** `hscaffold adopt` a second time changes no file.

## <a id="exit"></a>🚪 Exit criteria

**Extraction**

- [x] The scan of the sample projects of each pack lists their languages, package managers, Git host, CI and AI tool files, and changes no file.
- [x] Each of the four sources gives rules that cite their file and line (BR-F2-02), checked by a test that fails on a rule without a citation.
- [x] The same rule found in several sources is one rule with all its sources (BR-F2-05).
- [x] A rule with no enforcer is listed as unenforced (BR-F2-04).

**Inference**

- [x] The inference agent has no write tool and a test proves it (BR-F2-06).
- [x] An inferred rule is "(Proposed)" until confirmed (BR-F2-03).

**Review and installation**

- [ ] No existing file is replaced without a backup and a confirmation (BR-F2-01), shown by the end-to-end test on the three systems. _(not met: the end-to-end test passes on Linux, but no nightly CI run has passed on Windows and macOS since P7 merged, the last one failing on 28 Dec 2026)_
- [x] Non-interactive mode installs no unconfirmed rule.
- [x] A second `hscaffold adopt` changes nothing, and `hscaffold uninstall` removes only the files of the manifest ([BR-F3-06](../../../02-functional/f03-harness-lifecycle/README.md)).
- [x] No secret read from a scanned file appears in a rule, a report or a log ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/README.md)).

**Import**

- [x] The sample BMAD and OpenSpec projects are imported, each source ID is an alias of its page, and the source files are unchanged (UC-F2-08).
- [x] Without the import flag, today's behaviour of `adopt` is unchanged and its tests pass as they are (D47).

**Screens (graphical interfaces only)**

- [x] The screens of the sample web application are found, each with its route and its states, and an application with no graphical interface reports none (BR-F10-01).
- [x] A screenshot exists per screen, state, device and theme, taken with test data, and a run with real data is refused (BR-F10-06).
- [x] Each drawn screen specification is "(Proposed)", cites its source, and passes the specification check of P3 (BR-F10-05).

**Quality**

- [x] The code follows [D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md): `tests/convention/` passes on `src/hscaffold/module/adoption/`.
- [ ] CI is green on Windows, macOS and Linux. _(not met: no nightly CI run has passed on Windows and macOS since P7 merged, the last one failing on 28 Dec 2026)_

## <a id="dependencies"></a>⛓️ Dependencies

**Previous phases.** P3 (the rule index, rule pages and enforcement registry that adoption writes into, [F7](../../../02-functional/f07-rules-and-enforcement/README.md)), with its change proposals as deltas ([T3.37](04-p3-rules-and-specifications.md)) for the importers and P5 (the orchestrator that starts the inference agent). For the screens, P3 gives the declared interfaces, the screen templates and the capture of [F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) and [T12](../../../03-technical/t12-rendering-and-capture/README.md). P1 gives the managed files and the AI coding tool adapters, P2 the language packs, and P4 the Git host adapters and the credentials.

**Decisions.** [D11](../../../06-decisions/product/d11-adopt-extracts-from-four-sources.md), [D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md), [D24](../../../06-decisions/product/d24-project-or-global-scope.md), [D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md).

**Open questions.** [Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (adopting a mixed repository), [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) (limits on the inference run), [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md) (capture of native desktop applications).

**What P7 hands to the next phases**

| Phase | Takes from P7 |
| --- | --- |
| P9 Distribution, documentation and 1.0 | The `adopt` command, with its screen reverse engineering, to document in the user manual and to include in the install smoke tests |
| P10 The source project on Harness-Scaffold | The adoption run on the source project ([T10.02](11-p10-simpleerp-on-harness-scaffold.md)), the proof that the extraction reads a harness of this size |

## <a id="risks"></a>🎲 Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| The agent invents conventions the code does not follow | A wrong rule enters the harness | Every inferred rule is "(Proposed)", cites files, and waits for the maintainer; a test rejects an inferred rule with no file |
| The extraction is wrong on a rarely used configuration format | Rules are missed without notice | Each reader lists what it could not read, and the report shows it; a reader for a new tool is added through the pack or adapter, not the engine |
| Adoption overwrites a file the team cares about | Lost work | Backup before every replacement, confirmation, a test on the bytes of each backup, and a second run that changes nothing |
| Branch protection cannot be read without a token | An incomplete rule list | It is listed as not read, with the least-privilege token to give ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/README.md)); no guess |
| A secret sits in a scanned file | It leaks into a proposed rule or a report | Citations give file and line, never the secret's value, and a test plants one and greps the outputs |
| A repository that mixes languages | Two packs claim one file | The choice waits for [Q7](../../../07-questions/q7-several-language-packs-in-one-project.md); until then the adoption of a mixed sample is tested with the "(Proposed)" answer, each pack owning its folders |
| The application cannot be started or driven to a screen | Screens are missing from the list | The screens found from the routes are listed apart from the ones reached by driving the application, and a screen not reached is reported, never invented ([REQ-T12-07](../../../03-technical/t12-rendering-and-capture/README.md)) |
| Screenshots show real personal data | Personal data in committed images | Only test accounts and test data are accepted, the run refuses real ones, and a test plants real-looking data and expects the run to fail ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) |
| A drawn screen specification states what the code does not show | A wrong specification enters the project | Every statement is "(Proposed)", cites its source, and waits for confirmation ([BR-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) |
| Native desktop toolkits cannot be captured | Desktop screens have no screenshot | They are reported as not captured until [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md) is answered |

---

⬅️ [P6: Board, GitFlow and release](07-p6-board-gitflow-and-release.md) · ⬆️ [Up](README.md) · ➡️ [P8: QA persona fleet](09-p8-qa-persona-fleet.md)
