# 🎫 T2.05: Wizard steps and their prompts

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T2.05](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07) in [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Phase:** [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Sprint:** [S07](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07), no fixed dates (sprints are ordering groups): the setup, end to end, and the interview's answers feeding it
- **Epic:** [E2.2 Setup wizard](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#epics): the wizard, the summary and `harness.yaml`, the generation with progress bars, the replay and the resume

## 🔭 What it delivers

- The welcome and machine check of [S-F1-01 Welcome and machine check](../../specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md#mock-up) and the question of the project name and description, as [UC-F1-01 Start the setup wizard](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#main-flow) lists them, with nothing written to the folder.
- The steps for the languages, with the toolchain of each chosen pack that declares more than one, asked right after it with `default` preselected, and held as `{id, toolchain}` when it is not the default, as [UC-F1-02 Choose the languages](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md#main-flow) and [D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice) state.
- The steps for the Git host, the project-management tool, the AI coding tools with their scope, and the modules, each with its default and its help, as [S-F1-02 Wizard step](../../specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#prompts-and-fields) lists its prompts. The packs and adapters offered are those the registry holds.
- The skipping of a question whose key `harness.yaml` already holds from the interview, shown as "from the interview", as [BR-F11-07](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md#statement) states.
- The refusal of a folder that holds a project, before any question, naming the folder, as [BR-F1-04](../../specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md#statement) states.
- The code in `src/hscaffold/modules/setup/` and `src/hscaffold/commands/`, its tests in `tests/setup/`, laid out as [Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout) says: `commands/` holds no logic and each command class calls a module.

## 📚 Features, use cases and business rules

- [📝 UC-F1-01 Start the setup wizard](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md)
- [📝 UC-F1-02 Choose the languages](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md)
- [📝 UC-F1-03 Choose the Git host and the project-management tool](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md)
- [📝 UC-F1-04 Choose the AI coding tools and their scope](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md)
- [📝 UC-F1-05 Choose the modules](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md)
- [📏 BR-F1-04 `init` refuses a folder that holds a project](../../specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)
- [📏 BR-F11-07 A technical answer already given is not asked again by the setup wizard](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)
- [📏 BR-F1-01 Nothing is written before the summary is confirmed](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)
- [📏 BR-F1-02 Every answer is saved in `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)
- [📏 BR-F1-06 No credential is ever written to `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)
- [🗃️ E-F1-01 Harness configuration (`harness.yaml`)](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)
- [📌 REQ-T02-05 Variants of a pack for other tools](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📌 REQ-T09-02 Non-interactive mode asks nothing](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)
- [📜 D12 Wizard and configuration file, equal paths](../../specs/06-decisions/product/d12-wizard-and-configuration-file.md)
- [📜 D39 The toolchain of each language pack is chosen in the wizard](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): `modules/setup/` holds the wizard, the summary, the generation, the replay and the resume of `init`, and `commands/` holds no logic.
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations): the wizard lists the packs and adapters the registry holds, third-party ones included.
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations): the toolchains a pack declares by name, its default first, which the toolchain question lists.
- [🔌 I-T01-02 `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): the keys the answers are held under, and the keys read to skip a question.

## 🖥️ Screens touched

- 🖥️ S-F1-01 Welcome and machine check (`docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md`)
- 🖥️ S-F1-02 Wizard step (`docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md`)

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): the welcome screen and the checks appear in under one second on a normal machine, as the non-functional notes of UC-F1-01 (linked above) say (Proposed).
- [♿ Accessibility](../../specs/05-non-functional/accessibility.md#measure): a selection is `[x]` or `(o)` and a result is a word, never a colour alone, and no escape code is printed in a piped output or under `NO_COLOR`.
- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): the engine holds no name of a pack or adapter, since the steps list what the registry holds, and each field has a good-value and a bad-value test.

## ☑️ Acceptance criteria

1. **Given** an empty folder, **when** the person runs `hscaffold init` with scripted answers, **then** the welcome screen and the machine check are shown, the first question is the project name, and no file is written. ([📏 BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [📝 UC-F1-01](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md))
2. **Given** a folder that holds a project, **when** the person runs `hscaffold init`, **then** it exits non-zero before any question and names the folder. ([📏 BR-F1-04](../../specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [📝 UC-F1-01](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md))
3. **Given** the registry holds the Python and TypeScript packs, **when** the languages step shows, **then** both are listed with their default toolchains, and a pack registered by a test package through an entry point is listed with no change to the engine. ([📌 REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [📝 UC-F1-02](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md))
4. **Given** Python and TypeScript are chosen, **when** the toolchain questions show, **then** each lists its pack's toolchains with their tools and preselects `default`, and the answer `npm` for TypeScript is held as `{id: typescript, toolchain: npm}`. ([📜 D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), [📝 UC-F1-02](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md))
5. **Given** a chosen pack that declares one toolchain, **when** the languages step ends, **then** no toolchain question is asked for it and its entry is its id. ([📌 REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md), [📝 UC-F1-02](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md))
6. **Given** a scripted answer that names a toolchain the pack does not declare, **when** the wizard validates it, **then** it is refused with the declared names. ([📜 D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), [📝 UC-F1-02](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md))
7. **Given** the four adapters of the AI coding tools are registered, **when** the AI coding tools step shows, **then** each tool is listed with its supported scopes, and a tool that supports only the project scope gets no scope question. ([📝 UC-F1-04](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md), [📏 BR-F1-02](../../specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md))
8. **Given** the Git host, the project-management tool and the modules steps, **when** each shows, **then** it offers what the registry holds with its default, and a value typed into a site field that is a token is refused. ([📝 UC-F1-03](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md), [📝 UC-F1-05](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md), [📏 BR-F1-06](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md))
9. **Given** a `harness.yaml` that already holds a key written by the interview, **when** the wizard reaches its step, **then** the question is not asked and the value is shown as "from the interview". ([📏 BR-F11-07](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [📝 UC-F1-01](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md))
10. **Given** no terminal and no `--config`, **when** `hscaffold init` runs, **then** it exits non-zero and asks nothing. ([📌 REQ-T09-02](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), [📝 UC-F1-01](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md))

## 🚫 Out of scope

- The summary, its confirmation and the writing of `harness.yaml`, see [T2.06](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The generation of the skeleton and the harness with progress bars, see [T2.07](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The replay with `--config harness.yaml`, see [T2.08](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The resume of an interrupted setup, see [T2.09](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The writing of the interview's technical answers to `harness.yaml`, see [T2.12](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The Git host, project-management and credential adapters, see [P4](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md).

## 🧐 Assumptions

- The roadmap row cites UC-F1-01 to UC-F1-05, S-F1-01 and S-F1-02, BR-F1-04 and BR-F11-07 and D39. BR-F1-01, BR-F1-02 and BR-F1-06 are cited by the use cases and the screen, and the criteria keep to the part each applies to before the summary exists.
- The Git host and project-management steps save the choice only, since their adapters come in P4 (the phase page, UC-F1-03 "Proposed"). A choice whose adapter or module is not built is shown as "(not available yet)" and cannot be selected.
- The interface of T2.01 to T2.04 and T2.10 and T2.11 is not committed on `origin/develop` yet, so the names of the registry and pack calls the steps use are read from I-T01-03 and I-T02-01 and checked at planning.
- The items marked "Proposed" in UC-F1-01 and UC-F1-02 (default folder, "from the interview" mark, the tool warnings, Ctrl+C exit code 130, no language after confirming no skeleton) are taken as written, and the reviewer checks them.
- Where the phase page names the key skipped for the interview, the keys are those of E-F1-01 (`project.name`, `project.description`, `languages`, `git.host`, `project-management.tool`, `ai-tools`, `modules`); the catalogue of T2.10 gives the other keys.
- "Pass on Windows, macOS and Linux" is judged by CI, not by this ticket.
