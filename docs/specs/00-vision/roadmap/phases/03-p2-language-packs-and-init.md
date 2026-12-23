🏠 [Harness-Scaffold specifications](../../../README.md) › 🎯 [Vision](../../README.md) › 🛣️ [Roadmap](../README.md) › 🗓️ [Phases](README.md) › 🛣️ P2: Language packs and project setup

# 🛣️ P2: Language packs and project setup

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

> [!NOTE]
> P2 builds the language pack interface with the Python and TypeScript packs, and the `hscaffold init` wizard that sets up an empty project from them, shows a summary, generates with progress bars, replays from `harness.yaml` and resumes when interrupted, and the requirements interview skill that writes `INTERVIEW.md` ([D30](../../../06-decisions/product/d30-requirements-interview-skill.md)).
> It leaves the specifications generated from the interview record to P5 (T5.13), the rules and specifications content of the generated harness to P3, the Git host and project-management adapters (and so the CI pipeline file) to P4, and the adoption of an existing project to P7.

## <a id="goal"></a>🎯 Goal

At the end of P2, a [U01 Team lead](../../../01-users/personas/u01-team-lead.md) can run `hscaffold init` in an empty folder, answer the wizard or give a `harness.yaml`, and get a working Python, TypeScript or mixed project with the harness files of the chosen AI coding tools. A [U05 Product owner](../../../01-users/personas/u05-product-owner.md) can first run the requirements interview in their AI coding tool and get `INTERVIEW.md`:

- **One pluggable pack per language.** The interface of [T2 Language packs](../../../03-technical/t02-language-packs/README.md) (I-T02-01), the Python pack (uv, ruff, mypy, pytest) and the TypeScript pack (pnpm, Vite, ESLint, Prettier, Vitest, Playwright) by default, each with the other toolchains of [D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), the one of each chosen pack asked by the wizard ([D3](../../../06-decisions/product/d3-language-packs.md), [D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), superseding [D22](../../../06-decisions/product/d22-one-default-toolchain-per-pack.md)).
- **Several packs in one repository.** A project may list both packs, each owning its folders (REQ-T02-04, proposed in [Q7](../../../07-questions/q7-several-language-packs-in-one-project.md)).
- **A guided wizard.** The languages, the Git host, the project-management tool, the AI coding tools with their scope and the modules, each with its default and its help ([F1 Project setup](../../../02-functional/f01-project-setup/README.md), [D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md), [D24](../../../06-decisions/product/d24-project-or-global-scope.md)).
- **A summary, then generation.** Nothing is written before the summary is confirmed (BR-F1-01), every answer is saved to `harness.yaml` (BR-F1-02), then each step runs with its progress bar, through the managed files of P1 ([D10](../../../06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md)).
- **A requirements interview.** A skill rendered for each AI coding tool asks one question at a time, with proposed options, on the functional and the technical requirements, from a question catalogue whose technical part covers every technical topic SimpleERP covers, and writes `INTERVIEW.md` ([F11 Requirements interview](../../../02-functional/f11-requirements-interview/README.md), [D30](../../../06-decisions/product/d30-requirements-interview-skill.md), BR-F11-02, BR-F11-04, BR-F11-06).
- **Technical answers not asked twice.** The technical answers of the interview are written to `harness.yaml`, and the setup wizard does not ask them again (BR-F11-07).
- **Replay and resume.** `hscaffold init --config harness.yaml` asks no question, in CI too (BR-F1-03), and an interrupted setup resumes where it stopped (BR-F1-05).

## <a id="scope"></a>🧺 Scope

**Capabilities.** [F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F11 Requirements interview](../../../02-functional/f11-requirements-interview/README.md) and [T2 Language packs](../../../03-technical/t02-language-packs/README.md). It uses the engine core and terminal kit of [P0](01-p0-foundations.md) and the managed files and adapters of [P1](02-p1-managed-files-and-ai-tools.md).

| Item | What P2 builds | Closed in |
| --- | --- | --- |
| UC-F1-01 ([F1](../../../02-functional/f01-project-setup/README.md)) | Start the setup wizard, with its machine check | P2 |
| UC-F1-02 ([F1](../../../02-functional/f01-project-setup/README.md)) | Choose the languages | P2 |
| UC-F1-03 ([F1](../../../02-functional/f01-project-setup/README.md)) | Choose the Git host and the project-management tool: the choice is saved, their adapters and CI file come in P4 (Proposed) | P4 (generation) |
| UC-F1-04 ([F1](../../../02-functional/f01-project-setup/README.md)) | Choose the AI coding tools and their scope, from the adapters of P1 | P2 |
| UC-F1-05 ([F1](../../../02-functional/f01-project-setup/README.md)) | Choose the modules: those whose phase is not built yet are shown as not available (Proposed) | P6, as the last module lands |
| UC-F1-06, UC-F1-07 ([F1](../../../02-functional/f01-project-setup/README.md)) | Confirm the summary and save `harness.yaml`, generate the skeleton and the harness | P2 |
| UC-F1-08, UC-F1-09 ([F1](../../../02-functional/f01-project-setup/README.md)) | Replay a setup, resume an interrupted setup | P2 |
| FL-F1-01, FL-F1-02 ([F1](../../../02-functional/f01-project-setup/README.md)) | Set up an empty project, replay a setup in CI | P2 |
| BR-F1-01 to BR-F1-06 ([F1](../../../02-functional/f01-project-setup/README.md)) | Nothing written before the summary, every answer saved, a replay asks nothing, a folder that holds a project is refused, each step runs again and skips what is done, no credential in `harness.yaml` | P2 |
| E-F1-01, E-F1-02 ([F1](../../../02-functional/f01-project-setup/README.md)) | The harness configuration (built in P0, filled here) and the setup step | P2 |
| S-F1-01 to S-F1-05 ([F1](../../../02-functional/f01-project-setup/README.md)) | Welcome and machine check, wizard step, summary, generation progress, done and next steps | P2 |
| UC-F11-01 to UC-F11-03 ([F11](../../../02-functional/f11-requirements-interview/README.md)) | Start the requirements interview, define the functional requirements, define the technical requirements | P2 (T2.10, T2.11) |
| UC-F11-04, UC-F11-05 ([F11](../../../02-functional/f11-requirements-interview/README.md)) | Pause and resume an interview, review and confirm the interview record | P2 (T2.12) |
| UC-F11-06, UC-F11-07 ([F11](../../../02-functional/f11-requirements-interview/README.md)) | Revisit a topic after a change, interview the team of an existing project | P2 (T2.11, T2.12) |
| FL-F11-01 ([F11](../../../02-functional/f11-requirements-interview/README.md)) | From the interview to the specifications: P2 builds the record, the generation is T5.13 | P5 (T5.13) |
| FL-F11-02 ([F11](../../../02-functional/f11-requirements-interview/README.md)) | From the technical answers to the project setup | P2 (T2.12) |
| BR-F11-01 to BR-F11-05, BR-F11-07 ([F11](../../../02-functional/f11-requirements-interview/README.md)) | Every topic answered, left open or not applicable with its reason, the technical catalogue covering SimpleERP's topics, only the person answers, one question at a time with the recommended option first, graphical-interface topics only for a project that has one, a technical answer not asked again by the wizard | P2 |
| BR-F11-06 ([F11](../../../02-functional/f11-requirements-interview/README.md)) | The interview record is the only input of the generated specifications | P5 (T5.13) |
| E-F11-01 to E-F11-05 ([F11](../../../02-functional/f11-requirements-interview/README.md)) | The interview record, the question catalogue, the topic, the answer, the technical coverage | P2 |
| S-F11-01, S-F11-02 ([F11](../../../02-functional/f11-requirements-interview/README.md)) | The interview question and the interview coverage report | P2 |
| Question catalogue and technical coverage pages ([F11](../../../02-functional/f11-requirements-interview/README.md)) | `question-catalogue.md` and `technical-coverage.md`, the two pages of F11 not yet written: the catalogue as data of the tool, and the mapping of SimpleERP's technical topics to its topics | P2 (T2.10) |
| REQ-T02-01, REQ-T02-02, REQ-T02-03, REQ-T02-04, REQ-T02-05, I-T02-01 ([T2](../../../03-technical/t02-language-packs/README.md)) | A language added by a pack, the Python pack, the TypeScript pack, several packs in one repository, the interface | P2 |

**Decisions applied:** [D3](../../../06-decisions/product/d3-language-packs.md), [D10](../../../06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md), [D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md), [D22](../../../06-decisions/product/d22-one-default-toolchain-per-pack.md), [D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), [D24](../../../06-decisions/product/d24-project-or-global-scope.md), [D30](../../../06-decisions/product/d30-requirements-interview-skill.md) (the requirements interview) and [D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md) (graphical-interface topics only for a project that has one). **Question answered:** [Q6](../../../07-questions/q6-specification-interview-module.md), by D30. **Questions waiting for the owner:** [Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (several packs in one project), [Q1](../../../07-questions/q1-minimum-python-version.md) (the Python version the Python pack targets).

**Out of scope:** the rules, convention tests and hooks a pack brings ([F7](../../../02-functional/f07-rules-and-enforcement/README.md), P3), the specifications folder and its templates ([F4](../../../02-functional/f04-specifications/README.md), P3: the skeleton leaves them out until then, Proposed), the Git host, project-management and credential adapters (P4), `adopt` ([F2](../../../02-functional/f02-project-adoption/README.md), P7), and the generation of the specification pages from `INTERVIEW.md` (UC-F4-04, P5).

## <a id="epics"></a>🪜 Epics

| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |
| --- | --- | --- | --- | --- | --- |
| E2.1 | Language packs | The pack interface, the Python pack, the TypeScript pack and several packs in one repository | `src/hscaffold/extension/pack/python/`, `src/hscaffold/extension/pack/typescript/`, `src/hscaffold/extension/registry/`, `tests/contract/` | 4: T2.01 to T2.04 | The interface and its contract tests first, then one agent per pack with its templates, then the combination |
| E2.2 | Setup wizard | The wizard, the summary and `harness.yaml`, the generation with progress bars, the replay and the resume, and the `init` command that runs them end to end | `src/hscaffold/module/setup/`, `src/hscaffold/command/`, `tests/e2e/` | 6: T2.05 to T2.09, T2.13 | Step definitions and prompts; summary screen; generator and progress; replay path; resume state; the `init` command calling them in order |
| E2.3 | Requirements interview | The question catalogue, functional and technical, with its coverage of SimpleERP's technical topics, the interview skill rendered for each AI coding tool, `INTERVIEW.md`, and the technical answers carried into `harness.yaml` ([D30](../../../06-decisions/product/d30-requirements-interview-skill.md)) | `src/hscaffold/module/setup/`, `src/hscaffold/extension/adapter/ai/`, `src/hscaffold/extension/pack/`, `src/hscaffold/command/`, `src/hscaffold/core/config/`, `tests/module/setup/` | 3: T2.10 to T2.12 | The catalogue data per topic and the coverage test; the skill template per adapter; the record, resume and `harness.yaml` writer |

**Total: 3 epics, 13 tickets.**

## <a id="sprints"></a>🗓️ Sprint plan

Sprints are ordering groups with no fixed length or dates: a ticket starts as soon as the start rule and the machine allow, as many at once as possible, under the team's cap ([D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)).

| Sprint | Tickets | Sprint goal | What can be shown |
| --- | --- | --- | --- |
| [🗓️ S06](#s06) | T2.01 Language pack interface · T2.02 Python pack: uv, ruff, mypy, pytest · T2.03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright · T2.04 Several packs in one repository · T2.10 Question catalogue of the requirements interview, functional and technical, and its coverage of SimpleERP · T2.11 Interview skill rendered for each AI coding tool, writing `INTERVIEW.md` | The two packs, their combination and the interview | A generated Python skeleton, a generated TypeScript skeleton and a mixed one, each passing its own lint, type check and tests; the interview skill in each tool's folder, writing an `INTERVIEW.md` from scripted answers |
| [🗓️ S07](#s07) | T2.05 Wizard steps and their prompts · T2.06 Summary and `harness.yaml` written · T2.07 Generation of the skeleton and the harness with progress bars · T2.09 Resume of an interrupted setup · T2.12 Interview check, resume, and the technical answers carried into `harness.yaml` | The steps of the setup, and the interview's answers feeding them | Each step of the setup driven by its tests: the wizard's questions, the summary and `harness.yaml`, the generation with its progress bars and the resume of an interrupted run |
| [🗓️ S08](#s08) | T2.08 Replay from `harness.yaml` with no question · T2.13 The `init` command wired end to end, with the resume | The setup, end to end, interactive and replayed | The [demo](#demo) of this page |

**Total: 13 tickets** (S06 6, S07 5, S08 2).

### <a id="s06"></a>S06: the language packs and the interview skill

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T2.01 Language pack interface | The interface of I-T02-01 (REQ-T02-01): the skeleton, the toolchain commands (install, format, lint, type check, test), the CI steps, the agents' instructions and the hook commands a pack declares, registered through the registry of P0 | `src/hscaffold/extension/pack/`, `src/hscaffold/extension/registry/`, `tests/contract/` | A fake pack passes the contract tests every real pack will run; a test package that declares a pack through an entry point is found with no change to the engine; no pack imports another pack |
| T2.02 Python pack: uv, ruff, mypy, pytest | The Python pack (REQ-T02-02, [REQ-T02-05](../../../03-technical/t02-language-packs/README.md), [D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)): a skeleton with its package folders, `pyproject.toml`, ruff, mypy and pytest configuration, and its toolchains, each with its five commands: `default` (uv) and `poetry` (Poetry), declared by name, `default` first (Proposed) | `src/hscaffold/extension/pack/python/`, `tests/extension/pack/python/` | In a temporary folder, the project generated with `default` passes `uv sync`, `uv run ruff check`, `uv run mypy` and `uv run pytest`, and the one generated with `poetry` passes the same through `poetry install` and `poetry run`, on Windows, macOS and Linux. `commands` refuses a toolchain the pack does not declare |
| T2.03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright | The TypeScript pack (REQ-T02-03, [REQ-T02-05](../../../03-technical/t02-language-packs/README.md), [D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)): a Vite skeleton, the configuration of ESLint, Prettier, Vitest or Jest, and Playwright, and its toolchains, each with its five commands: `default` (pnpm, Vitest), `npm` (npm in place of pnpm) and `jest` (Jest in place of Vitest), declared by name, `default` first (Proposed) | `src/hscaffold/extension/pack/typescript/`, `tests/extension/pack/typescript/` | In a temporary folder, the project generated with each toolchain passes its install, lint, test and build commands (`pnpm install`, `pnpm run lint`, `pnpm run test` and `pnpm run build` for `default`, the npm ones for `npm`, Jest's test for `jest`), and its Playwright test passes, on the three systems |
| T2.04 Several packs in one repository | A project that lists several packs: each owns its folders, their files are generated and listed in one manifest (REQ-T02-04, proposed in [Q7](../../../07-questions/q7-several-language-packs-in-one-project.md)) | `src/hscaffold/extension/pack/`, `src/hscaffold/engine/managed/`, `tests/extension/pack/` | A `harness.yaml` with the Python and the TypeScript packs generates both skeletons, each passing its own commands; two packs claiming the same file is an error that names both and the file |
| T2.10 Question catalogue of the requirements interview, functional and technical, and its coverage of SimpleERP | The question catalogue as data of the tool: one topic per section, each with its questions, its proposed options with the recommended one first, and the `harness.yaml` key its answer sets, if any ([UC-F11-02](../../../02-functional/f11-requirements-interview/README.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/README.md), [E-F11-02](../../../02-functional/f11-requirements-interview/README.md), [E-F11-03](../../../02-functional/f11-requirements-interview/README.md), [BR-F11-02](../../../02-functional/f11-requirements-interview/README.md), [BR-F11-04](../../../02-functional/f11-requirements-interview/README.md), [BR-F11-05](../../../02-functional/f11-requirements-interview/README.md)). The two pages `question-catalogue.md` and `technical-coverage.md` of F11 are written with it. A language pack adds the options of its language. The mapping of every technical topic of SimpleERP's specifications, design pages, rules and harness to a topic of the catalogue ([E-F11-05](../../../02-functional/f11-requirements-interview/README.md)) is a file of the tool, set in the ticket (Proposed) | `src/hscaffold/module/setup/`, `src/hscaffold/extension/pack/`, `src/hscaffold/core/config/`, `tests/module/setup/` | The catalogue loads and every topic has questions and options. A coverage test fails when a technical topic of SimpleERP in the mapping has no topic of the catalogue, and names it. A topic that is only for a graphical interface is asked only when the project declares one. A pack's added options appear only when the pack is chosen |
| T2.11 Interview skill rendered for each AI coding tool, writing `INTERVIEW.md` | The `interview` skill, rendered as a managed file for each AI coding tool of the project at its scope through the adapters of P1, started as `/interview` in Claude Code or by `hscaffold interview` (Proposed names) ([UC-F11-01](../../../02-functional/f11-requirements-interview/README.md), [UC-F11-02](../../../02-functional/f11-requirements-interview/README.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/README.md), [UC-F11-07](../../../02-functional/f11-requirements-interview/README.md), [BR-F11-03](../../../02-functional/f11-requirements-interview/README.md), [BR-F11-04](../../../02-functional/f11-requirements-interview/README.md), [E-F11-01](../../../02-functional/f11-requirements-interview/README.md), [E-F11-04](../../../02-functional/f11-requirements-interview/README.md), [S-F11-01](../../../02-functional/f11-requirements-interview/README.md)). It asks one question at a time with its options, the recommended one first, and writes the answers to `INTERVIEW.md`: each answer a decision, each topic left open an open question, a proposal staying a proposal until the person chooses it. It runs on an empty project and on an existing one | `src/hscaffold/module/setup/`, `src/hscaffold/extension/adapter/ai/`, `src/hscaffold/command/`, `tests/module/setup/`, `tests/contract/` | For each of the four tools, the skill file is rendered and listed in the manifest. A scripted interview over a sample catalogue writes an `INTERVIEW.md` with one section per topic, and a proposal the person did not choose is marked as a proposal. A topic can be left open or marked not applicable only with its reason. `hscaffold doctor` reports the skill file healthy |

### <a id="s07"></a>S07: the setup wizard and the interview record

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T2.05 Wizard steps and their prompts | The welcome and machine check (S-F1-01) and the steps for languages, with the toolchain of each chosen pack that declares more than one, asked right after it, `default` preselected (UC-F1-02, [D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)), Git host, project-management tool, AI coding tools with their scope, and modules (UC-F1-01 to UC-F1-05, S-F1-02), each with its default and its help, skipping a question whose answer the interview already wrote to `harness.yaml` (BR-F11-07); a folder that holds a project is refused (BR-F1-04) | `src/hscaffold/module/setup/`, `src/hscaffold/command/`, `tests/module/setup/` | Driven by scripted answers, each step offers the packs and adapters the registry holds with its default, the toolchain question lists each chosen pack's toolchains with their tools and holds a non-default answer as `{id, toolchain}`, a pack with one toolchain is not asked about, a toolchain the pack does not declare is refused, and a step whose key `harness.yaml` already holds from the interview is not asked ([BR-F11-07](../../../02-functional/f11-requirements-interview/README.md)); `hscaffold init` in a folder that holds a project exits non-zero before any question and names the folder |
| T2.06 Summary and `harness.yaml` written | The summary of what will be written (UC-F1-06, S-F1-03), the confirmation, and `harness.yaml` saved with every answer and no credential (BR-F1-01, BR-F1-02, BR-F1-06); the configuration model takes a `languages` entry `{id, toolchain}` as well as a bare pack id, and the toolchain chosen in T2.05 is written that way when it is not the pack's default ([E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)) | `src/hscaffold/module/setup/`, `src/hscaffold/model/core/config/`, `tests/module/setup/` | Refusing the summary leaves the folder as it was; accepting it writes a `harness.yaml` that the model of P0 loads and writes back unchanged; no key of the file holds a secret; a non-default toolchain is saved as `{id, toolchain}` and a toolchain its pack does not declare is refused with the pack's toolchains named |
| T2.07 Generation of the skeleton and the harness with progress bars | The generation, step by step (UC-F1-07, FL-F1-01, S-F1-04, S-F1-05): each pack's skeleton, for the toolchain `harness.yaml` selects for it ([REQ-T02-05](../../../03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md), [D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)), and each adapter's harness files, written through the managed files of P1, with a progress bar per step and the next steps at the end | `src/hscaffold/module/setup/`, `src/hscaffold/extension/pack/`, `tests/module/setup/`, `tests/e2e/` | In a temporary folder `hscaffold init` produces a project that passes the commands of each pack's chosen toolchain, a non-default one included, and holds a manifest and the harness files of each chosen tool; `hscaffold doctor` reports it healthy; with `NO_COLOR` the progress is plain text |
| T2.09 Resume of an interrupted setup | The setup step of E-F1-02 recorded as each step ends, so that a run interrupted at any step continues from the next one (UC-F1-09, BR-F1-05) | `src/hscaffold/module/setup/`, `tests/module/setup/` | A run killed during generation, then run again, finishes the steps left, skips the done ones and ends with the same files as an uninterrupted run; running `init` on a finished setup changes nothing |
| T2.12 Interview check, resume, and the technical answers carried into `harness.yaml` | The check of the record ([UC-F11-05](../../../02-functional/f11-requirements-interview/README.md), [BR-F11-01](../../../02-functional/f11-requirements-interview/README.md), [S-F11-02](../../../02-functional/f11-requirements-interview/README.md)): every topic is answered, left open or not applicable with its reason, and the coverage report of the interview is shown. A paused interview resumes where it stopped and a topic is revisited after a change ([UC-F11-04](../../../02-functional/f11-requirements-interview/README.md), [UC-F11-06](../../../02-functional/f11-requirements-interview/README.md)). The technical answers that have a `harness.yaml` key are written there, and the wizard of T2.05 does not ask them again ([FL-F11-02](../../../02-functional/f11-requirements-interview/README.md), [BR-F11-07](../../../02-functional/f11-requirements-interview/README.md)). The record is confirmed by the person before anything is generated from it | `src/hscaffold/module/setup/`, `src/hscaffold/core/config/`, `src/hscaffold/command/`, `tests/module/setup/`, `tests/e2e/` | The check exits non-zero on a topic with no answer and no reason, and names it. An interview killed midway and started again continues from the next question. After a scripted interview, `harness.yaml` holds the answers for the keys of the catalogue and `hscaffold init` asks none of them. A record not confirmed is reported as such |

### <a id="s08"></a>S08: the setup run end to end

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T2.08 Replay from `harness.yaml` with no question | `hscaffold init --config harness.yaml` replays the same setup, each pack with the toolchain the file names, and asks nothing (UC-F1-08, FL-F1-02, BR-F1-03, [D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)) | `src/hscaffold/module/setup/`, `src/hscaffold/command/`, `tests/e2e/` | The replay of a file saved by T2.06 gives the same files byte for byte on the three systems; it exits non-zero with the field named when the file is invalid and never prompts, in a CI job with no TTY |
| T2.13 The `init` command wired end to end, with the resume | `hscaffold init` runs the setup in one command: the welcome and the steps of T2.05, then the summary and its confirmation of T2.06 with `harness.yaml` saved, then the generation of T2.07 with its progress bars and its done screen; an `init` started on an interrupted setup resumes it through T2.09 before asking anything (UC-F1-01 to UC-F1-07, UC-F1-09, FL-F1-01, BR-F1-01, BR-F1-05, [D10](../../../06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md), [D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md)) | `src/hscaffold/command/`, `src/hscaffold/module/setup/`, `tests/e2e/` | In a temporary folder, a scripted `hscaffold init` asks the questions, shows the summary, saves `harness.yaml` and generates a project that passes its packs' commands; refusing the summary leaves the folder as it was; an `init` killed during the generation, then run again, finishes the steps left; the `harness.yaml` it saved, replayed by T2.08 in another folder, gives the same files |

## <a id="demo"></a>📽️ Demo

A [U01 Team lead](../../../01-users/personas/u01-team-lead.md) shows, on Windows, macOS and Linux:

1. **The interview.** In an AI coding tool, `/interview` (Proposed name) asks one question at a time, with its options, on a sample project's requirements, and writes `INTERVIEW.md`, with the technical answers copied to `harness.yaml`.
2. **The wizard.** In an empty folder, `hscaffold init` asks for the languages, the Git host, the project-management tool, the AI coding tools with their scope and the modules, each with its default, and does not ask the technical answers the interview already wrote.
3. **The summary.** The summary lists every file to be written. Refusing it leaves the folder empty, accepting it saves `harness.yaml`.
4. **The generation.** Progress bars for the Python skeleton, the TypeScript skeleton and the harness files of Claude Code and Codex.
5. **The result works.** `uv run pytest` and `pnpm run test` pass in the generated project, and `hscaffold doctor` reports it healthy.
6. **The replay.** In a second empty folder, `hscaffold init --config harness.yaml` asks nothing and gives the same files, with no TTY.
7. **The resume.** A setup interrupted with Ctrl+C during generation, then `hscaffold init` again, finishes the steps left.
8. **A folder that holds a project.** `hscaffold init` in the first folder is refused.

## <a id="exit"></a>🚪 Exit criteria

**Language packs**

- [ ] A pack is added through the registry with no change to the engine, and the Python and TypeScript packs pass the same contract tests.
- [ ] The skeleton of each pack passes its own install, format, lint, type check and test commands on the three systems.
- [ ] Python and TypeScript packs together generate a project where each owns its folders, and a clash is an error.

**Requirements interview**

- [ ] The catalogue covers every technical topic of SimpleERP in the mapping, and a test fails on a topic with no counterpart (BR-F11-02).
- [ ] The skill is rendered for each of the four AI coding tools, and asks one question at a time with the recommended option first (BR-F11-04).
- [ ] `INTERVIEW.md` has one section per topic, each answered, left open or not applicable with its reason, and a proposal stays a proposal until chosen (BR-F11-01, BR-F11-03).
- [ ] A technical answer written to `harness.yaml` is not asked again by `hscaffold init` (BR-F11-07).

**Setup**

- [ ] Nothing is written before the summary is confirmed.
- [ ] Every answer is saved in `harness.yaml`, and no credential is.
- [ ] `hscaffold init --config harness.yaml` asks no question and gives the same files on the three systems, with no TTY.
- [ ] A folder that holds a project is refused, and an interrupted setup resumes without redoing a finished step.
- [ ] `hscaffold init` runs the wizard, the summary, `harness.yaml` and the generation in one run.
- [ ] A generated project holds a manifest, and `hscaffold doctor` reports it healthy.

## <a id="dependencies"></a>⛓️ Dependencies

**Previous phases:** [P0 Foundations](01-p0-foundations.md) (engine core, registry, terminal kit) and [P1 Managed files and AI coding tools](02-p1-managed-files-and-ai-tools.md) (renderer, manifest, overrides, the four adapters, `doctor`), which renders the interview skill for each AI coding tool.

**Decisions needed:** [D3](../../../06-decisions/product/d3-language-packs.md), [D10](../../../06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md), [D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md), [D22](../../../06-decisions/product/d22-one-default-toolchain-per-pack.md), [D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), [D24](../../../06-decisions/product/d24-project-or-global-scope.md), [D30](../../../06-decisions/product/d30-requirements-interview-skill.md), [D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md).

**What P2 hands to the next phases**

| Phase | Takes from P2 |
| --- | --- |
| [🛣️ P3 Rules and specifications](04-p3-rules-and-specifications.md) | The pack interface that carries each language's rules, hook commands and retro-spec scanners, and the setup that generates the rules and the specifications folder |
| [🛣️ P4 Git hosts, project management and credentials](05-p4-git-hosts-project-management-and-credentials.md) | The wizard steps whose choices are saved and waiting, and the CI steps each pack declares |
| [🛣️ P5 Orchestrator and tickets](06-p5-orchestrator-and-tickets.md) | The interview record, `INTERVIEW.md`, that T5.13 generates the specifications from, and the toolchain commands of each pack, which the done check runs |
| [🛣️ P7 Project adoption](08-p7-project-adoption.md) | The pack interface and the `harness.yaml` an adoption writes |

## <a id="risks"></a>🎲 Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| Several packs in one project is not confirmed ([Q7](../../../07-questions/q7-several-language-packs-in-one-project.md)) | T2.04 is built for nothing, or SimpleERP cannot be mapped in P10 | Build it behind the pack interface, so that single-pack projects work whatever the answer |
| A generated project passes on one system only (paths, Node or uv versions, Playwright browsers) | The skeleton fails on a user's machine | The tests of T2.02 and T2.03 run the generated project's commands on the three systems from CI |
| The wizard asks for choices whose adapters do not exist yet (Git hosts, project management, some modules) | A user picks something that generates nothing | The choice is saved and the step says the adapter comes later (Proposed), and the exit check of P4 completes the generation |
| An interrupted run leaves a half-written file | A resume repeats or corrupts a step | Each step records its end only after its files are written, and the resume skips only recorded steps (BR-F1-05) |
| Toolchains move (uv, pnpm, Vite versions) | A skeleton stops working | Versions are pinned in the pack's templates, and a CI job regenerates and runs each skeleton |
| The Python version of the generated project is not chosen ([Q1](../../../07-questions/q1-minimum-python-version.md)) | The Python pack targets a version the owner does not want | The version is one value in the pack's data, changed once the owner answers |
| The question catalogue drifts from SimpleERP's technical topics | The interview skips a topic SimpleERP covers | The coverage test of T2.10 maps every technical topic to a catalogue topic and fails on a gap ([BR-F11-02](../../../02-functional/f11-requirements-interview/README.md)) |
| The person accepts every proposed option | The specifications record choices nobody made | A proposal stays a proposal until the person chooses it ([BR-F11-03](../../../02-functional/f11-requirements-interview/README.md)), and the record is reviewed and confirmed before anything is generated from it |
| The interview and the wizard ask the same question | The person answers twice, with two answers | The catalogue names the `harness.yaml` key of each answer and the wizard skips a key already set ([BR-F11-07](../../../02-functional/f11-requirements-interview/README.md)), tested in T2.05 and T2.12 |
| Each AI coding tool loads skills differently | The interview does not start in one tool | Each adapter renders the skill in its own layout, and the contract tests of P1 cover what a tool lacks |

---

⬅️ [P1: Managed files and AI coding tools](02-p1-managed-files-and-ai-tools.md) · ⬆️ [Up](README.md) · ➡️ [P3: Rules and specifications](04-p3-rules-and-specifications.md)
