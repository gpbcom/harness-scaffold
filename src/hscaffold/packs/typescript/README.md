<p align="center">
  <h1 align="center">🟦 <code>typescript/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Node 22" src="https://img.shields.io/badge/node-22-5FA04E?logo=node.js&logoColor=white">
  <img alt="pnpm 10" src="https://img.shields.io/badge/pnpm-10-F69220?logo=pnpm&logoColor=white">
  <img alt="Vitest, Playwright" src="https://img.shields.io/badge/tests-Vitest%20%C2%B7%20Playwright-0A9EDC">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-blue">
</p>

<p align="center">
  The <b>TypeScript language pack</b> of Harness-Scaffold: it describes how a TypeScript project is set up and checked,
  with <b>pnpm</b>, <b>Vite</b>, <b>ESLint</b>, <b>Prettier</b>, <b>Vitest</b> and <b>Playwright</b> by default, and
  <b>npm</b> and <b>Jest</b> as variants. It gives the engine the <b>skeleton</b> of a project, the <b>commands</b> of its
  toolchain, its CI steps, its rules and the reading of its configuration files.
</p>

> [!NOTE]
> **Status:** the pack is registered as the entry point `typescript` of `hscaffold.language_packs` and answers every
> operation of its interface: description, recognition, skeleton, commands, checks, hooks, CI steps, configuration
> settings, rules, agent instructions and code items. The toolchain names and the `typecheck` and end-to-end commands
> are marked Proposed in the specifications, pending the owner's confirmation. The pack is specified in
> [t02-language-packs](../../../../docs/specs/03-technical/t02-language-packs/README.md) and was built in phase P2 of the
> [roadmap](../../../../docs/specs/00-vision/roadmap/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [🧰 Toolchains](#-toolchains)
- [⚙️ How it works](#️-how-it-works)
- [🧭 Interview fragment](#-interview-fragment)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The TypeScript pack is one of the language packs of the engine. The engine knows no language: it asks each pack for its
files and its commands, through the interface of [I-T02-01](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
A language is added by a pack, never by changing the engine ([REQ-T02-01](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)).
The pack sits beside the Python pack of [`packs/python/`](../python/README.md), under [`packs/`](../README.md), and is
the second pack that proves the interface is not Python's.

| Delivers | Specification |
| --- | --- |
| A TypeScript project: pnpm, Vite, ESLint, Prettier, Vitest and Playwright | [REQ-T02-03](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md) |
| The `npm` and `jest` variants of the pack | [REQ-T02-05](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) |
| The pack interface it implements | [I-T02-01](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) |

## 💼 Business logic

- **A team that builds a web front end gets its project checked the same way every time.** Lint, type check, unit tests
  and end-to-end tests are the commands the harness runs, so a change is judged by the same rules in every ticket.
- **Strict types from the first line.** The generated project compiles in strict mode, so a type error is caught before
  a reviewer sees it (rule `typescript-strict`, [`typescript_pack.py`](typescript_pack.py)).
- **The team chooses its tools.** The default toolchain is pnpm with Vitest, but the wizard can pick npm or Jest
  instead ([D39](../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), which
  supersedes [D22](../../../../docs/specs/06-decisions/product/d22-one-default-toolchain-per-pack.md)).
- **Formatting is not a debate.** Prettier formats every file and ESLint reports every error, through the hooks that run
  on each edited file.
- **TypeScript's options join the questions only when TypeScript is chosen.** The pack's interview fragment adds the
  toolchain, the back-end frameworks and the front-end frameworks of TypeScript to the requirements interview, and a
  project that does not use TypeScript never sees them (see [Interview fragment](#-interview-fragment)).

## 🧰 Toolchains

The pack has three toolchains, the default first ([`toolchain.py`](toolchains/toolchain.py)):

| Toolchain | Package manager | Unit tests | Status |
| --- | --- | --- | --- |
| `default` | pnpm 10 | Vitest | Built |
| `npm` | npm | Vitest | Proposed (REQ-T02-05) |
| `jest` | pnpm 10 | Jest | Proposed (REQ-T02-05) |

The commands of the `default` toolchain are the pnpm table of the pack. The `npm` toolchain runs the same steps with npm,
and `jest` uses the pnpm commands with Jest as its test runner:

| Command | `default` (pnpm) | `npm` | Cost |
| --- | --- | --- | --- |
| install | `pnpm install` | `npm install` | heavy |
| format | `pnpm exec prettier --write .` | `npx prettier --write .` | light |
| lint | `pnpm run lint` | `npm run lint` | light |
| typecheck | `pnpm run typecheck` (Proposed) | `npm run typecheck` (Proposed) | light |
| test | `pnpm run test` | `npm run test` | heavy |

The end-to-end command is listed apart from the five above, as REQ-T02-03 asks: `pnpm exec playwright test` for
`default` and `jest`, and `npx playwright test` for `npm` (end-to-end command: Proposed).

The CI steps state Node 22 and pnpm 10 ([`toolchain.py`](toolchains/toolchain.py)): install, lint, typecheck, test,
build, Playwright browsers (Chromium) and end-to-end tests, in that order.

## 🧭 Interview fragment

The pack ships [`interview.yaml`](interview.yaml), its catalogue fragment for the requirements interview. The fragment
only adds to the catalogue, as [how a language pack adds options](../../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md#how-a-language-pack-adds-options-proposed)
describes: it names an existing topic by its ID and adds options to it, and it never removes a topic, a question or an
option, nor adds a topic. Its content is listed in [E-F11-02, the question catalogue](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md):

| Topic | Options the pack adds |
| --- | --- |
| `TT-01`, toolchain | `TT-01.2`: pnpm, Vite, ESLint, Prettier, Vitest and Playwright |
| `TT-28`, back-end frameworks | `TT-28.1`: NestJS and Fastify |
| `TT-73`, front-end frameworks | `TT-73.1`: Vue 3 with TypeScript, Vite and Pinia, and React |

- **After the catalogue's own.** The pack's options are added after the options the catalogue already holds, so the
  catalogue's order is kept, and the recommended option of a question is still chosen first, as
  [BR-F11-04](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
  requires.
- **Only when the pack is chosen.** The options are shown only when the TypeScript pack is chosen for the project. A
  project that uses another language does not see them.
- **Refused when unknown.** A fragment that names a topic the catalogue does not hold is refused when the pack is
  loaded, with the pack, the file and the unknown ID.

The fragment is read by the interview, not by the pack: the pack only ships the file, and the interface it implements is
[I-T02-01, the language pack interface](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md),
with [D3, the language packs](../../../../docs/specs/06-decisions/product/d3-language-packs.md) as the decision behind them.

## ⚙️ How it works

```mermaid
flowchart LR
    engine[Engine] --> pack[TypeScriptPack]
    pack --> recognition[Recognition of package.json]
    pack --> skeleton[TypeScriptSkeleton]
    pack --> toolchain[TypeScriptToolchain]
    pack --> readers[Setting readers]
    pack --> scanner[TypeScriptCodeItemScanner]
    skeleton --> templates[(templates/)]
    readers --> eslint[EslintSettingReader]
    readers --> prettier[PrettierSettingReader]
    readers --> tsconfig[TsconfigSettingReader]
```

1. **The facade answers the engine.** [`TypeScriptPack`](typescript_pack.py) is registered as the entry point `typescript`
   in [`pyproject.toml`](../../../../pyproject.toml). It holds no state and delegates each operation to a helper.
2. **Recognition finds the projects.** `recognise` looks for `package.json` in the folder and in its sub-folders, skips
   `node_modules` and hidden folders, and names the package manager from the first lock file found (`pnpm-lock.yaml`,
   `package-lock.json`, `yarn.lock`, `bun.lock`), or else from the `packageManager` field of `package.json`.
3. **The skeleton lists the files.** [`TypeScriptSkeleton`](skeletons/skeleton.py) lists, for each folder once, the common
   files of every toolchain (Vite, Prettier, ESLint, TypeScript, Playwright and a first end-to-end test) then the files
   of the test runner: Vitest for `default` and `npm`, Jest for `jest`. It only lists the files: the engine writes them.
   A folder that is not a relative path is refused.
4. **The toolchain gives the commands.** [`TypeScriptToolchain`](toolchains/toolchain.py) holds the command tables, the
   CI steps and the hooks. Its checks run lint, typecheck and test when a changed path is a source or a configuration
   file outside `node_modules`. Its hooks run Prettier then ESLint on an edited source file.
5. **The setting readers read the configuration.** Each reader in [`settings/`](settings/) accepts the files it knows and
   reads their settings: [`setting_eslint.py`](settings/setting_eslint.py),
   [`setting_prettier.py`](settings/setting_prettier.py) and [`setting_tsconfig.py`](settings/setting_tsconfig.py),
   all built on [`setting_reader.py`](settings/setting_reader.py). A file no reader accepts gives no settings.
6. **The scanner finds the code items.** [`TypeScriptCodeItemScanner`](code_items/code_item_scanner.py) reports the
   classes, functions and routes of a TypeScript or Vue file, leaving out the methods inside class bodies.

The folders work as follows:

- [`typescript_pack.py`](typescript_pack.py) is the facade: it declares the rules, the agent instructions and the
  configuration patterns, and calls the helpers below.
- [`toolchains/`](toolchains/) holds the commands, the checks, the hooks and the CI steps.
- [`skeletons/`](skeletons/) lists the skeleton files, and maps them to their templates.
- [`templates/`](templates/) holds the files written into a generated project: `common/` for every toolchain, then
  `vitest/` and `jest/` for each test runner. Each `.tpl` file is a template, and its target is named by the skeleton.
  `common/pnpm-workspace.yaml.tpl` approves the build scripts of `esbuild` and `@parcel/watcher` for pnpm 11 and later,
  which ignore `pnpm.onlyBuiltDependencies` in `package.json`: the `default` and `jest` toolchains get it as
  `pnpm-workspace.yaml` beside `package.json`, and `npm` does not.
- [`settings/`](settings/) reads ESLint, Prettier and TypeScript configuration files.
- [`code_items/`](code_items/) scans source files for their classes, functions and routes.

## 🕸️ Code graph

![graphify graph of typescript](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its most connected nodes are `TypeScriptPack` (the facade, 28
edges), `TypeScriptCodeItemScanner`, `SettingReader`, `EslintSettingReader` and `TypeScriptToolchain`; the
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/packs/typescript
```

## 📁 Structure

```text
typescript/
├── __init__.py                 # The package
├── typescript_pack.py          # TypeScriptPack, the facade the engine calls
├── interview.yaml              # The pack's options for the requirements interview
├── toolchains/                 # The commands, checks, hooks and CI steps
│   └── toolchain.py            # TypeScriptToolchain
├── skeletons/                  # The skeleton files of each toolchain
│   └── skeleton.py             # TypeScriptSkeleton
├── templates/                  # The files of a generated project
│   ├── common/                 # Every toolchain: Vite, ESLint, Prettier, tsconfig, sources, e2e test
│   ├── vitest/                 # Vitest: package.json, vitest.config.ts, unit test
│   └── jest/                   # Jest: package.json, jest.config.cjs, unit test
├── settings/                   # Readers of the configuration files
│   ├── setting_reader.py       # SettingReader, the base of the readers
│   ├── setting_eslint.py       # EslintSettingReader
│   ├── setting_prettier.py     # PrettierSettingReader
│   └── setting_tsconfig.py     # TsconfigSettingReader
├── code_items/                 # Scanner of the code items
│   └── code_item_scanner.py    # TypeScriptCodeItemScanner
└── .graphify/                  # The code graph and its report
```

## 🚀 Usage

The engine calls the pack; a person does not. Its commands are listed by the engine from the pack's toolchain, for
example `pnpm run lint` in a generated project. To generate a project and run its checks by hand:

```bash
cd <generated project>
pnpm install
pnpm run lint
pnpm run typecheck
pnpm run test
pnpm exec playwright install --with-deps chromium
pnpm exec playwright test
```

## ✅ Testing

The pack's tests run with the rest of the harness, in `tests/packs/typescript/`. The tests of the generated projects
run the five commands of a real project, so they need Node 22 and pnpm 10, and they are skipped unless the variable is
set:

```bash
HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/packs/typescript/generated_projects -p no:xdist
```

The generated projects run in one process, because each one's end-to-end test serves on port 4173.

The other tests run with:

```bash
uv run pytest tests/packs/typescript -n 2
```

## 📖 Related documentation

- [t02-language-packs](../../../../docs/specs/03-technical/t02-language-packs/README.md): the specification of the packs.
- [I-T02-01, the language pack interface](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
- [REQ-T02-03, the TypeScript pack](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)
  and [REQ-T02-05, the variants of a pack](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md).
- [D39, the toolchain chosen per pack in the wizard](../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).
- [The question catalogue](../../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md), which the
  fragment extends, and [E-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md).
- [`packs/`](../README.md) and the [Python pack](../python/README.md), its sibling.

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
