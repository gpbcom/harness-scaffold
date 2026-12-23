# 🎫 T2.03: TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T2.03](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06) in [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Phase:** [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Sprint:** [S06](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06), no fixed dates (sprints are ordering groups): the two packs, their combination and the interview
- **Epic:** [E2.1 Language packs](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#epics): the pack interface, the Python pack, the TypeScript pack and several packs in one repository

## 🔭 What it delivers

- The TypeScript pack in `src/hscaffold/packs/typescript/`: a Vite skeleton, the configuration of ESLint, Prettier, Vitest or Jest, and Playwright, with its templates in the pack's `templates/` folder, as [REQ-T02-03 TypeScript pack](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md#statement) states.
- Three toolchains declared by name, `default` first, each with its five commands (`install`, `format`, `lint`, `typecheck`, `test`) and the end-to-end command listed apart: `default` (pnpm, Vitest), `npm` (npm in place of pnpm) and `jest` (Jest in place of Vitest), as [D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice) and [REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md#statement) state (Proposed).
- The operations of the pack interface for TypeScript (`describe`, `recognise`, `skeleton`, `commands`, `checks`, `hook_commands`, `ci_steps`, `config_files`, `read_settings`, `rules`, `agent_instructions`, `scan`), as [I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations) lists them.
- The tests in `tests/packs/typescript/`: the project generated with each toolchain in a temporary folder passes its install, lint, test and build commands, and its Playwright test passes, as [REQ-T02-03](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md#tests) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T02-03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)
- [📌 REQ-T02-05 Variants of a pack for other tools](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md)
- [📌 REQ-T02-01 A language is added by a pack, never by changing the engine](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [📜 D39 The toolchain of each language pack is chosen in the wizard](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)
- [📜 D3 Language packs](../../specs/06-decisions/product/d3-language-packs.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#tests): `tests/contracts/` runs one suite on every registered pack, and the pack keeps its templates in its own `templates/` folder.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): `packs/typescript/` holds the TypeScript pack, and a pack imports the engine's interfaces, never another pack.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a pack of a command line engine, and the project it generates is a test fixture in a temporary folder, not a front end of this repository.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the generated project passes its commands on Windows, macOS and Linux, and CI runs the tests on the three systems (NFR-PLAT-09).

## ☑️ Acceptance criteria

1. **Given** a temporary folder, **when** the pack generates the `default` skeleton, **then** the project holds a Vite application, the configuration of ESLint, Prettier and Vitest, and a Playwright test. ([📌 REQ-T02-03](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md))
2. **Given** the project generated with `default`, **when** `pnpm install`, `pnpm run lint`, `pnpm run test` and `pnpm run build` run, **then** each passes and the Playwright test passes, on Windows, macOS and Linux. ([📌 REQ-T02-03](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md), [💻 NFR-PLAT-09](../../specs/05-non-functional/platforms.md))
3. **Given** the pack, **when** the engine asks for the commands of `default`, **then** it gets install (`pnpm install`), format (`pnpm exec prettier --write`), lint (`pnpm run lint`), type check (`pnpm run typecheck`, Proposed) and test (`pnpm run test`), with the end-to-end command (`pnpm exec playwright test`) listed apart (Proposed). ([📌 REQ-T02-03](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md), [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))
4. **Given** the `npm` toolchain, **when** its skeleton is generated, **then** its install, lint, test and build commands pass with npm, and the Playwright test passes. ([📌 REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md), [📌 REQ-T02-03](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md))
5. **Given** the `jest` toolchain, **when** its skeleton is generated, **then** its tests run with Jest in place of Vitest and pass, and its lint and build commands pass. ([📌 REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md), [📌 REQ-T02-03](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md))
6. **Given** the pack's description, **when** it is read, **then** it declares the toolchains `default`, `npm` and `jest`, `default` first, each with its five commands, and `commands` refuses a toolchain the pack does not declare. ([📌 REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md), [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))
7. **Given** a TypeScript project, **when** the pack reads its configuration, **then** ESLint, Prettier and `tsconfig` settings become rules with their source file and line. ([📌 REQ-T02-03](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md), [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))
8. **Given** an edited `.ts` or `.vue` file, **when** the pack is asked for its hook commands, **then** it gives the Prettier command for that file only, and none for a file it does not own. ([📌 REQ-T02-03](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md), [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))
9. **Given** the pack's CI steps, **when** they are read, **then** they state a Node and a pnpm version. ([📌 REQ-T02-03](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md))
10. **Given** the pack, **when** the contract suite of `tests/contracts/` runs on it, **then** it passes, it imports no other pack, and two calls of an operation give the same answer. ([📌 REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))

## 🚫 Out of scope

- The pack interface and its contract suite, see [T2.01](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- The Python pack and its `poetry` toolchain, see [T2.02](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- Several packs in one repository and the clash of two packs on one file, see [T2.04](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- The wizard question that asks the toolchain of each chosen pack and the `{id, toolchain}` entry of `harness.yaml`, see [T2.05](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The Git host adapters that render the pack's CI steps, see [REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).

## 🧐 Assumptions

- D39 and the toolchain list of the roadmap row are marked Proposed in REQ-T02-03 and REQ-T02-05; the ticket builds the three toolchains `default`, `npm` and `jest` as written, and the `typecheck` and end-to-end commands as Proposed.
- The roadmap row names no use case or business rule, so the criteria cite the requirements and the interface that state each behaviour.
- The roadmap row lists the `install`, `lint`, `test` and `build` commands as the ones that pass; the format and type check commands are checked as declared by the pack, and run if the toolchain provides them.
- The ticket builds every operation of I-T02-01 for TypeScript, since the contract suite names each missing one.
- Browsers for Playwright are installed by the CI job (REQ-T02-03); a local run without them is not a failure of the pack.
- "Passes on the three systems" is judged by CI (NFR-PLAT-09), not by this ticket.
- Versions of Node, pnpm and the tools are not set by the specifications; the pack states ones that pass, to be chosen in the plan.
