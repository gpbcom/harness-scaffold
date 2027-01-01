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
> settings, rules, agent instructions and code items. Its linter names the ESLint, Prettier and TypeScript configuration files, and refuses the ones no reader parses yet. The toolchain names and the `typecheck` and end-to-end commands
> are marked Proposed in the specifications, pending the owner's confirmation. The pack is specified in
> [t02-language-packs](../../../../../docs/specs/03-technical/t02-language-packs/README.md) and was built in phase P2 of the
> [roadmap](../../../../../docs/specs/00-vision/roadmap/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [🧰 Toolchains](#-toolchains)
- [📏 Rules](#-rules)
- [🧹 Linter](#-linter)
- [⚙️ How it works](#️-how-it-works)
- [🧭 Interview fragment](#-interview-fragment)
- [🧩 Classes and operations](#-classes-and-operations)
- [🧱 Templates](#-templates)
- [🪝 Hooks](#-hooks)
- [📦 Release](#-release)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The TypeScript pack is one of the language packs of the engine. The engine knows no language: it asks each pack for its
files and its commands, through the interface of [I-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
A language is added by a pack, never by changing the engine ([REQ-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)).
The pack sits beside the Python pack of [`pack/python/`](../python/README.md), under [`pack/`](../README.md), and is
the second pack that proves the interface is not Python's.

| Delivers | Specification |
| --- | --- |
| A TypeScript project: pnpm, Vite, ESLint, Prettier, Vitest and Playwright | [REQ-T02-03](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md) |
| Extracting the rules of the ESLint, Prettier and tsconfig configuration | [UC-F2-03](../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md) |
| Every extracted rule cites its source file and line | [BR-F2-02](../../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md) |
| A language is added by a pack, never by changing the engine | [REQ-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md) |
| The `npm` and `jest` variants of the pack | [REQ-T02-05](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) |
| The pack interface it implements | [I-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) |
| The rules come from the language pack, only when it is chosen | [BR-F7-05](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md) |

## 💼 Business logic

- **A team that builds a web front end gets its project checked the same way every time.** Lint, type check, unit tests
  and end-to-end tests are the commands the harness runs, so a change is judged by the same rules in every ticket.
- **Strict types from the first line.** The generated project compiles in strict mode, so a type error is caught before
  a reviewer sees it (rule `typescript-strict`, in the `pack.typescript.rules` section of [`app.yaml`](../../../conf/app.yaml)).
- **The team chooses its tools.** The default toolchain is pnpm with Vitest, but the wizard can pick npm or Jest
  instead ([D39](../../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), which
  supersedes [D22](../../../../../docs/specs/06-decisions/product/d22-one-default-toolchain-per-pack.md)).
- **Formatting is not a debate.** Prettier formats every file and ESLint reports every error, through the hooks that run
  on each edited file.
- **Edited front-end code is formatted at once.** Each edit of a TypeScript or Vue file is formatted with Prettier, so
  that style never reaches the person's review (UC-F7-04, [Hooks](#-hooks)).
- **Light checks come back to the worker.** ESLint, the Prettier check and the typecheck run when a worker stops, and
  at most twice for each task. A missing Prettier or `package.json` is reported and never fails the task (BR-F7-03).
- **TypeScript's options join the questions only when TypeScript is chosen.** The pack's interview fragment adds the
  toolchain, the back-end frameworks and the front-end frameworks of TypeScript to the requirements interview, and a
  project that does not use TypeScript never sees them (see [Interview fragment](#-interview-fragment)).
- **A project's existing lint and format rules are read, not retyped.** The pack reads the rules that a project's ESLint,
  Prettier and tsconfig files set, and each one cites the file and the line it was read from (UC-F2-03, BR-F2-02,
  [Linter](#-linter)). An ESLint or Prettier file no reader parses is refused, never skipped, so no rule is lost quietly.

## 📏 Rules

The rules of the pack are the five quality gates of a generated project. They are listed in
the `pack.typescript.rules` section of [`app.yaml`](../../../conf/app.yaml), one entry per rule with its `name`, its `statement` and its `enforcers`, the
commands that check it. [`PackRuleCatalog`](../catalog.py) reads the file in its order, and `rules()` of
[`typescript.py`](typescript.py) returns what it reads ([BR-F7-05](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)):

| Rule | Statement | Enforcer |
| --- | --- | --- |
| `typescript-strict` | TypeScript compiles in strict mode with no type error. | `pnpm run typecheck` |
| `eslint-clean` | ESLint reports no error. | `pnpm run lint` |
| `prettier-formatted` | Every file is formatted by Prettier. | `pnpm exec prettier --check .` |
| `unit-tests-pass` | The unit tests pass. | `pnpm run test` |
| `e2e-tests-pass` | The Playwright end-to-end tests pass. | `pnpm exec playwright test` |

The rules are read by the engine only when the pack is chosen, so a project without TypeScript never sees them. The
enforcers are the commands of the `default` toolchain, which is the one the table names.

## 🧰 Toolchains

The pack has three toolchains, the default first ([`toolchain.py`](toolchain/toolchain.py)):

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

The toolchain also gives the comment style of the pack's files, which the description declares: `//` for the JavaScript
and TypeScript files, `<!-- -->` for `.vue`, one `ExtensionCommentStyle` per extension. Its CI steps hold the `node` and
`pnpm` versions as two `TextEntry` models.

The CI steps state Node 22 and pnpm 10 ([`toolchain.py`](toolchain/toolchain.py)): install, lint, typecheck, test,
build, Playwright browsers (Chromium) and end-to-end tests, in that order.

## 🧭 Interview fragment

The pack ships the `pack.typescript.interview` section of [`app.yaml`](../../../conf/app.yaml), its catalogue fragment for the requirements interview. The fragment
only adds to the catalogue, as [how a language pack adds options](../../../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md#how-a-language-pack-adds-options-proposed)
describes: it names an existing topic by its ID and adds options to it, and it never removes a topic, a question or an
option, nor adds a topic. Its content is listed in [E-F11-02, the question catalogue](../../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md):

| Topic | Options the pack adds |
| --- | --- |
| `TT-01`, toolchain | `TT-01.2`: pnpm, Vite, ESLint, Prettier, Vitest and Playwright |
| `TT-28`, back-end frameworks | `TT-28.1`: NestJS and Fastify |
| `TT-73`, front-end frameworks | `TT-73.1`: Vue 3 with TypeScript, Vite and Pinia, and React |

- **After the catalogue's own.** The pack's options are added after the options the catalogue already holds, so the
  catalogue's order is kept, and the recommended option of a question is still chosen first, as
  [BR-F11-04](../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
  requires.
- **Only when the pack is chosen.** The options are shown only when the TypeScript pack is chosen for the project. A
  project that uses another language does not see them.
- **Refused when unknown.** A fragment that names a topic the catalogue does not hold is refused when the pack is
  loaded, with the pack, the file and the unknown ID.

The fragment is read by the interview, not by the pack: the pack only ships the file, and the interface it implements is
[I-T02-01, the language pack interface](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md),
with [D3, the language packs](../../../../../docs/specs/06-decisions/product/d3-language-packs.md) as the decision behind them.

## 🧹 Linter

[`TypeScriptLinter`](linter/linter.py) holds the name patterns of the configuration files and the readers, tried in
order. A file is read in three steps:

| Step | What happens | Refused with |
| --- | --- | --- |
| Pattern | The base name must match one of the patterns: `eslint.config.*`, `.eslintrc`, `.eslintrc.*`, `.prettierrc`, `.prettierrc.*`, `prettier.config.*`, `tsconfig.json` and `tsconfig.*.json`. A name that matches none gives nothing | |
| Reader | The first reader that accepts the name reads it: ESLint for `eslint.config.*`, Prettier for `.prettierrc`, `.prettierrc.json`, `.prettierrc.yaml` and `.prettierrc.yml`, tsconfig for `tsconfig.json` and `tsconfig.*.json` | `SELanguagePackSettingsUnsupportedError` when a pattern matches but no reader accepts |
| Parse | The reader parses the file and reports each setting with its line | `SELanguagePackSettingsUnreadableError`, naming the file and the line |

- **The patterns are wider than the readers.** `.eslintrc`, `.eslintrc.*`, `prettier.config.*` and the other
  `.prettierrc.*` names match a pattern but have no reader yet, so the pack refuses them with
  `SELanguagePackSettingsUnsupportedError` and names the file, rather than skipping its rules without a word.
- **Each setting names its key and its tool.** The key is `rules.<rule>` for an ESLint rule, the option's name for a
  Prettier option, and `compilerOptions.<key>` for a tsconfig option. The tool is `eslint`, `prettier` or `tsc`, and each
  setting gives the command that enforces it (`pnpm run lint`, `pnpm exec prettier --check .` or `pnpm run typecheck`).
- **Secrets are shown as key names.** A value that `SecretText` flags as a secret is shown by its key, never by its value,
  so a configuration file cannot leak a token into the extracted rules.
- **Path-only compiler options give no rule.** The tsconfig options `outDir`, `rootDir`, `baseUrl`, `paths`,
  `declarationDir`, `tsBuildInfoFile`, `typeRoots` and `plugins` only name paths or tools, so they are read but give no
  setting.
- **A reader for a new tool needs no change to the engine.** The engine calls the pack's `config_files` and
  `read_settings` only, so a tool is added by a reader of this pack, which is how a language is added without changing
  the engine (REQ-T02-01).

## ⚙️ How it works

```mermaid
flowchart LR
    engine[Engine] --> pack[TypeScriptPack]
    pack --> recognition[Recognition of package.json]
    pack --> skeleton[TypeScriptSkeleton]
    pack --> toolchain[TypeScriptToolchain]
    pack --> rules[PackRuleCatalog]
    hookset["HookSetFile (module/rule/hook)"] -->|"reads pack.typescript.hook-set of app.yaml"| hooks[(pack.typescript.hook-set)]
    hookset -.-> pack
    rules --> ruleyaml[(pack.typescript.rules)]
    pack --> linter[TypeScriptLinter]
    linter -->|"config_files, read_settings"| readers[Setting readers]
    adopt["Adoption: the linter step of adopt"] -->|"config_files, then read_settings"| linter
    pack --> scanner[TypeScriptCodeItemScanner]
    skeleton --> templates[(conf/templates/pack/typescript/)]
    readers --> eslint[EslintSettingReader]
    readers --> prettier[PrettierSettingReader]
    readers --> tsconfig[TsconfigSettingReader]
```

1. **The facade answers the engine.** [`TypeScriptPack`](typescript.py) is registered as the entry point `typescript`
   in [`pyproject.toml`](../../../../../pyproject.toml). It keeps no state beside its rule catalogue, and delegates each
   operation to a helper.
2. **Recognition finds the projects.** `recognise` looks for `package.json` in the folder and in its sub-folders, skips
   `node_modules` and hidden folders, and names the package manager from the first lock file found (`pnpm-lock.yaml`,
   `package-lock.json`, `yarn.lock`, `bun.lock`), or else from the `packageManager` field of `package.json`.
3. **The skeleton lists the files.** [`TypeScriptSkeleton`](skeleton/skeleton.py) lists, for each folder once, the common
   files of every toolchain (Vite, Prettier, ESLint, TypeScript, Playwright and a first end-to-end test) then the files
   of the test runner: Vitest for `default` and `npm`, Jest for `jest`. It only lists the files: the engine writes them.
   A folder that is not a relative path is refused.
4. **The toolchain gives the commands.** [`TypeScriptToolchain`](toolchain/toolchain.py) holds the command tables, the
   CI steps and the hooks. Its checks run lint, typecheck and test when a changed path is a source or a configuration
   file outside `node_modules`. Its hooks run Prettier then ESLint on an edited source file, though no code outside the tests calls them: the hook runtime reads the `pack.typescript.hook-set` section of `app.yaml`.
5. **The linter reads the configuration.** [`TypeScriptLinter`](linter/linter.py) names the configuration files with its
   patterns, and `read_settings(file)` gives the settings of a file that a pattern matches, through the first reader
   that accepts it. The readers in [`settings/`](settings/) do the reading: [`eslint.py`](settings/eslint.py),
   [`prettier.py`](settings/prettier.py) and [`tsconfig.py`](settings/tsconfig.py), all built on
   [`reader.py`](settings/reader.py). The adoption scan calls `config_files()` on the folders it recognised, and
   `read_settings(file)` is the hook the linter step of adopt calls (see
   [`module/adoption/`](../../../module/adoption/README.md)). A name no pattern matches gives no settings.
6. **The rules are read from their catalogue.** `rules()` hands the call to [`PackRuleCatalog`](../catalog.py), which every
   pack shares. It reads the `pack.typescript.rules` section of [`app.yaml`](../../../conf/app.yaml) in file order and gives one rule per entry.
7. **The scanner finds the code items.** [`TypeScriptCodeItemScanner`](code/scanner.py) reports the
   classes, functions and routes of a TypeScript or Vue file, leaving out the methods inside class bodies.

The folders work as follows, and the classes of each are described in [Classes and operations](#-classes-and-operations):

- [`typescript.py`](typescript.py) is the facade: it declares the rules, the agent instructions and the
  configuration patterns, and calls the helpers below.
- [`toolchain/`](toolchain/) holds the commands, the checks, the hooks and the CI steps.
- [`skeleton/`](skeleton/) lists the skeleton files, and maps them to their templates.
- [`conf/templates/pack/typescript/`](../../../conf/templates/pack/typescript) holds the files written into a generated project: `common/` for every toolchain, then
  `vitest/` and `jest/` for each test runner. Each `.tpl` file is a template, and its target is named by the skeleton.
  `common/pnpm-workspace.yaml.tpl` approves the build scripts of `esbuild` and `@parcel/watcher` for pnpm 11 and later,
  which ignore `pnpm.onlyBuiltDependencies` in `package.json`: the `default` and `jest` toolchains get it as
  `pnpm-workspace.yaml` beside `package.json`, and `npm` does not.
- The rules of the pack are the `pack.typescript.rules` section of [`app.yaml`](../../../conf/app.yaml).
- [`linter/`](linter/) names the ESLint, Prettier and TypeScript configuration files, and reads them through [`settings/`](settings/).
- [`settings/`](settings/) reads ESLint, Prettier and TypeScript configuration files.
- [`code/`](code/) scans source files for their classes, functions and routes.

## 🧩 Classes and operations

### The facade

[`TypeScriptPack`](typescript.py) subclasses [`LanguagePack`](../pack.py). Its constructor builds the helpers once: a
`PackRuleCatalog` on its own folder, a `TypeScriptToolchain`, a `TypeScriptSkeleton`, the three setting readers and the
code scanner. Every operation is a pure function of its arguments and the files it reads. Nothing is written, run or
printed.

| Operation | What it does here | Raises |
| --- | --- | --- |
| `describe()` | The id `typescript`, the name, the extensions `.ts .tsx .mts .cts .vue`, the interface version, the three toolchains and the comment styles | |
| `recognise(folder)` | `None` when the folder does not exist or holds no `package.json`. Otherwise the folders that own one, `.` when the folder itself does, else its sorted sub-folders, with the package manager | |
| `skeleton(config, folders)` | The files of the `default` toolchain, delegated to `toolchain_skeleton` | |
| `toolchain_skeleton(config, folders, toolchain)` | The files of one toolchain, delegated to `TypeScriptSkeleton.files_of` | `SELanguagePackToolchainUnknownError`, `SELanguagePackTargetOutsideError` |
| `templates_folder()` | The `conf/templates/pack/typescript/` folder of the pack, so the engine can read the templates the skeleton names | |
| `commands(toolchain)` | The six commands of the toolchain, delegated to `TypeScriptToolchain.commands_of` | `SELanguagePackToolchainUnknownError` |
| `checks(changed_paths)` | Lint, typecheck and test, or nothing when no changed path counts | |
| `hook_commands(path)` | Prettier then ESLint for a source file, otherwise nothing. Nothing in `src/` calls it: the hooks run from `pack.typescript.hook-set` of `app.yaml` | |
| `ci_steps(config)` | The seven CI steps, in order | |
| `config_files()` | The name patterns of the linter's files, `eslint.config.*`, `.eslintrc`, `.eslintrc.*`, `.prettierrc`, `.prettierrc.*`, `prettier.config.*`, `tsconfig.json` and `tsconfig.*.json`, through `TypeScriptLinter`. See [Linter](#-linter) | |
| `read_settings(file)` | The settings of a file a pattern matches, through the first reader that accepts it, or an empty list for a name no pattern matches. See [Linter](#-linter) | `SELanguagePackSettingsUnreadableError`, `SELanguagePackSettingsUnsupportedError` |
| `rules()` | The five rules of the `pack.typescript.rules` section of [`app.yaml`](../../../conf/app.yaml), through `PackRuleCatalog` | `SEPackRuleInvalidName`, `SEPackRuleInvalidStatement`, `SEPackRuleInvalidEnforcers` |
| `agent_instructions(kind)` | The instructions of `planner`, `worker` or `reviewer` (three, four and three lines), and an empty list for any other kind | |
| `scan(path, source)` | The code items of one file, delegated to `TypeScriptCodeItemScanner.items_of` | |

Two private helpers settle the package manager: `_lock_manager` reads the first lock file found, in the order
`pnpm-lock.yaml`, `package-lock.json`, `yarn.lock`, `bun.lock`, `bun.lockb`, looking in the folder then in each owned
sub-folder; `_field_manager` reads the part before `@` of `packageManager` in the first owned `package.json`, and logs a
warning, then answers `None`, when that file cannot be read.

### The skeleton

[`TypeScriptSkeleton`](skeleton/skeleton.py) lists the files, and writes none.

| Method | What it does |
| --- | --- |
| `files_of(folders, toolchain)` | Per folder, once, in the order of `folders`: the eleven common files, the three files of the test runner, then `pnpm-workspace.yaml` for `default` and `jest` |
| `template_root()` | The `conf/templates/pack/typescript/` folder beside `skeleton/`, without reading it |

The test runner is `vitest` for `default` and `npm`, and `jest` for `jest`. A folder is stripped and its trailing slash
dropped; an empty, absolute or climbing folder raises `SELanguagePackTargetOutsideError`, and a toolchain outside the
three raises `SELanguagePackToolchainUnknownError`. A folder given twice is listed once.

### The toolchain

[`TypeScriptToolchain`](toolchain/toolchain.py) holds the command tables and the fixed CI steps.

| Method | What it does |
| --- | --- |
| `names()` | `default`, `npm` and `jest` |
| `commands_of(toolchain)` | A fresh list of six `ToolchainCommand` in the order install, format, lint, typecheck, test, e2e, all run in `.`. `default` and `jest` use the pnpm table, `npm` its own. Install, test and e2e are heavy, the others light |
| `checks_of(changed_paths)` | The lint, typecheck and test commands of the `default` table when at least one path is a source file (`.ts .tsx .mts .cts .vue`) or matches a configuration pattern (`package.json`, `tsconfig*.json`, ESLint, Prettier, Vite, Vitest, Jest and Playwright configurations), and none lies in `node_modules`. Backslashes are read as slashes |
| `hooks_of(path)` | `pnpm exec prettier --write <path>` then `pnpm exec eslint <path>` for a source file, otherwise nothing |
| `steps_of(config)` | The seven CI steps: install, lint, typecheck, test, build, `playwright-browsers` (`playwright install --with-deps chromium`) and e2e, each with `node` 22 and `pnpm` 10 |

### The setting readers

A reader accepts a file by its base name, and turns each setting into a `PackSetting` that carries a sentence, the file,
the line of the key and the command that enforces it. A file that cannot be parsed raises
`SELanguagePackSettingsUnreadableError`, naming the file and the line.

| Class | Accepts | Reads | Statement and command |
| --- | --- | --- | --- |
| [`SettingReader`](settings/reader.py) | Abstract base | Reads a file as UTF-8, a byte-order mark accepted, and builds the unreadable error; subclasses implement `accepts` and `settings_of` | |
| [`EslintSettingReader`](settings/eslint.py) | `eslint.config.*` | Every rule set to a warning or an error in a `rules: { ... }` object, without evaluating the file: a small tokeniser skips strings, comments and regular expressions. Severities `"warn"`, `"error"`, `1` and `2` count, also as the first item of an array; `"off"` and `0` do not | `ESLint rule <rule> is set to <severity>.`, enforced by `pnpm run lint` |
| [`PrettierSettingReader`](settings/prettier.py) | `.prettierrc`, `.prettierrc.json`, `.prettierrc.yaml`, `.prettierrc.yml` | Each top-level option of a YAML or JSON mapping, `overrides` and `$schema` left out, each key once. An empty file gives nothing | `Prettier option <key> is <json value>.`, enforced by `pnpm exec prettier --check .` |
| [`TsconfigSettingReader`](settings/tsconfig.py) | `tsconfig.json`, `tsconfig.*.json` | Each key of `compilerOptions`, comments and trailing commas accepted, but the path-only options, which give no setting. A file with no `compilerOptions` gives nothing | `TypeScript compiler option <key> is <json value>.`, enforced by `pnpm run typecheck` |

### The code scanner

[`TypeScriptCodeItemScanner`](code/scanner.py) has one public method, `items_of(path, source)`, reached through `scan`.
It reads `.ts`, `.tsx`, `.mts`, `.cts` and `.vue` files and answers an empty list for any other. It uses no parser
library: one pass blanks comments, strings, template literals and regular expressions, then patterns find the
declarations. The items come sorted by place.

| Kind | Found as | Forms it recognises |
| --- | --- | --- |
| `class` | A class declaration | `class Name`, outside every class body |
| `function` | A named function | `function name`, and `const`, `let` or `var name` bound to an arrow function or a function expression. A function expression used as a value, after `=`, `(`, `,` or `:` for instance, is skipped |
| `route` | An entry of a router file | In a router file (a file with a `router` folder, or whose name starts with `router`): `path: '<route>'`, or `path="<route>"` as a JSX attribute. An empty route, or a template string with `${`, is left out |
| `screen` | The component an entry shows | `component:` or `element:` followed by a lazy `() => import('<file>')`, which gives the file's name, a JSX element `<Name`, or an identifier. Each name is reported once per file |
| `gap` | The file itself | A file that cannot be tokenised, named by the reason |

**What the scanner does not see:**

- the methods of a class, since only declarations outside class bodies are reported;
- an anonymous default export, and a function expression stored in a property;
- `.js` and `.jsx` files, which are not in the list of extensions;
- a route declared outside a router file, such as one in `main.ts`;
- a path built from a variable or a template string with `${`;
- a component given as a call or another expression, or a lazy import whose path is a variable;
- in a `.vue` file, anything outside the `<script>` blocks.

**A file that cannot be tokenised** gives one `gap` item, named by the reason and placed at its line: an unterminated
string, comment or bracket, an unclosed or unexpected bracket, or a mismatched pair. The scanner logs a warning,
`Cannot parse <file> at line <n>: <reason>`, and raises nothing. The tokeniser checks the brackets, not the whole
syntax: a file that is wrong in a balanced way still gives its items.

### The file-system routes

[`TypeScriptRouteScanner`](route/route.py) finds the file-system routes of a page file, from its path alone: the source
is never read. It is the route scanner of the screen step of `adopt` (T7.08,
[UC-F10-06](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md)).

- **Next.js pages router and Nuxt.** A file below `pages/` gives the route of its path: `pages/shop/index.tsx` serves
  `/shop`, and a file whose stem is `index` stands for its folder. The names of `SKIPPED` are no page.
- **Next.js app router.** A file named `page` below `app/` gives the route of its folder, and a file below a `pages`
  folder follows the pages rules only, even when that folder is below an `app` one.
- **Files read.** Only the extensions of `EXTENSIONS` are pages.

For each page file the scanner gives one `route` item and one `screen` item, the screen being the file itself.
`TypeScriptCodeItemScanner` ([`code/scanner.py`](code/scanner.py)) keeps its `route_scanner` and adds these items beside
the router entries it already reads, so that `scan` returns them through the interface of
[I-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).

### The tree languages

`tree_languages()` declares two languages, both read through the module `tree_sitter_typescript`. `typescript` covers the
files ending in `.ts`, `.mts` and `.cts`, with the grammar of the function `language_typescript`. `tsx` covers the files
ending in `.tsx`, with the grammar of the function `language_tsx`, because a JSX file needs its own grammar. A `structure`
rule therefore writes one query for each of the two languages, as the engine judges each file with the first language
whose suffixes hold its suffix. The list is the constant `TREE_LANGUAGES`, and a new list is returned on each call.

## 🧱 Templates

Every template is a `.tpl` file, rendered by the engine with the project's configuration: `index.html.tpl` writes
`{{ project.name }}` in its title, the others are fixed text. The skeleton names the target of each. The `package.json`
files pin exact versions of every dev dependency, with `"private": true` and `"type": "module"`, and the scripts `dev`,
`build` (`tsc --noEmit && vite build`), `preview`, `lint` (`eslint .`), `typecheck` (`tsc --noEmit`), `test` and
`format`.

| Template | Written as | Toolchains | Holds |
| --- | --- | --- | --- |
| [`common/index.html.tpl`](../../../conf/templates/pack/typescript/common/index.html.tpl) | `index.html` | all | The page of the Vite application, with a `#app` element and `src/main.ts` as its module |
| [`common/gitignore.tpl`](../../../conf/templates/pack/typescript/common/gitignore.tpl) | `.gitignore` | all | `node_modules`, `dist`, `playwright-report`, `test-results` and `coverage` |
| [`common/prettierrc.json.tpl`](../../../conf/templates/pack/typescript/common/prettierrc.json.tpl) | `.prettierrc.json` | all | Print width 100, semicolons, double quotes |
| [`common/prettierignore.tpl`](../../../conf/templates/pack/typescript/common/prettierignore.tpl) | `.prettierignore` | all | The ignored folders of `.gitignore` plus `pnpm-lock.yaml` and `package-lock.json` |
| [`common/eslint.config.js.tpl`](../../../conf/templates/pack/typescript/common/eslint.config.js.tpl) | `eslint.config.js` | all | A flat configuration on `@eslint/js` and `typescript-eslint` recommended rules, with CommonJS globals for `*.cjs` |
| [`common/tsconfig.json.tpl`](../../../conf/templates/pack/typescript/common/tsconfig.json.tpl) | `tsconfig.json` | all | Strict mode, ES2022, bundler module resolution, `noEmit`, covering `src`, `e2e` and the configuration files |
| [`common/vite.config.ts.tpl`](../../../conf/templates/pack/typescript/common/vite.config.ts.tpl) | `vite.config.ts` | all | An empty Vite configuration |
| [`common/playwright.config.ts.tpl`](../../../conf/templates/pack/typescript/common/playwright.config.ts.tpl) | `playwright.config.ts` | all | Chromium only, the `e2e` folder, and `vite preview` served on port 4173 |
| [`common/src/main.ts.tpl`](../../../conf/templates/pack/typescript/common/src/main.ts.tpl) | `src/main.ts` | all | Writes the greeting as a heading in `#app` |
| [`common/src/greeting.ts.tpl`](../../../conf/templates/pack/typescript/common/src/greeting.ts.tpl) | `src/greeting.ts` | all | `greeting(name)`, which returns `Hello, <name>!` |
| [`common/e2e/app.spec.ts.tpl`](../../../conf/templates/pack/typescript/common/e2e/app.spec.ts.tpl) | `e2e/app.spec.ts` | all | The Playwright test: the home page shows the heading `Hello, world!` |
| [`common/pnpm-workspace.yaml.tpl`](../../../conf/templates/pack/typescript/common/pnpm-workspace.yaml.tpl) | `pnpm-workspace.yaml` | `default`, `jest` | Approves the build scripts of `esbuild` and `@parcel/watcher` for pnpm 11 and later |
| [`vitest/package.json.tpl`](../../../conf/templates/pack/typescript/vitest/package.json.tpl) | `package.json` | `default`, `npm` | The dependencies with Vitest, and `test` as `vitest run` |
| [`vitest/vitest.config.ts.tpl`](../../../conf/templates/pack/typescript/vitest/vitest.config.ts.tpl) | `vitest.config.ts` | `default`, `npm` | Runs `src/**/*.test.ts` |
| [`vitest/src/greeting.test.ts.tpl`](../../../conf/templates/pack/typescript/vitest/src/greeting.test.ts.tpl) | `src/greeting.test.ts` | `default`, `npm` | The unit test of `greeting`, with Vitest's imports |
| [`jest/package.json.tpl`](../../../conf/templates/pack/typescript/jest/package.json.tpl) | `package.json` | `jest` | The dependencies with Jest, `ts-jest` and `@types/jest`, and `test` as `jest` |
| [`jest/jest.config.cjs.tpl`](../../../conf/templates/pack/typescript/jest/jest.config.cjs.tpl) | `jest.config.cjs` | `jest` | The `ts-jest` preset in a Node environment, skipping `node_modules`, `e2e` and `dist` |
| [`jest/src/greeting.test.ts.tpl`](../../../conf/templates/pack/typescript/jest/src/greeting.test.ts.tpl) | `src/greeting.test.ts` | `jest` | The same unit test, with Jest's globals |

The generated project is a vanilla Vite and TypeScript page with one function, one unit test and one end-to-end test,
which is enough for all five commands of the toolchain to run on a fresh project.

## 🪝 Hooks

The pack declares its hooks as data, in the `pack.typescript.hook-set` section of [`app.yaml`](../../../conf/app.yaml). The
engine reads that section, so a hook is added to TypeScript without any change to the engine (REQ-T02-01). The hooks are catalogued once
for every AI coding tool, and run through `hscaffold hook <name>` (REQ-T13-01).

| Kind | Name | Pattern on the path | Command | Files it needs | Cost class |
| --- | --- | --- | --- | --- | --- |
| Formatter | `prettier` | `\.(ts\|tsx\|mts\|cts\|vue)$` | `pnpm exec prettier --write {file}` | `package.json`, `node_modules/.bin/prettier` | Not applicable |
| Check | `eslint` | `\.(ts\|tsx\|mts\|cts\|vue)$` | `pnpm exec eslint {files}` | `package.json` | Light |
| Check | `prettier check` | `\.(ts\|tsx\|mts\|cts\|vue)$` | `pnpm exec prettier --check {files}` | `package.json`, `node_modules/.bin/prettier` | Light |
| Check | `typecheck` | `\.(ts\|tsx\|mts\|cts\|vue)$` | `pnpm run typecheck` | `package.json` | Light |

How the hooks run:

1. **The formatter runs on the edited file only.** The `format-edited` hook (the tool's `PostToolUse` event) takes the
   first formatter, across the hook sets of all installed packs, whose pattern is found in the path: Prettier for
   `.ts`, `.tsx`, `.mts`, `.cts` and `.vue`. It checks that `package.json` and the local Prettier binary exist in the
   working folder, and runs `prettier --write` on that file, for at most 120 seconds. A failure or a timeout leaves
   the file as it was (UC-F7-04, main flow 2 to 3).
2. **The checks run when a worker stops.** The `check-touched` hook (the `SubagentStop` event) acts only in a linked Git
   worktree. It matches each check's pattern against the worker's changed files, and runs ESLint, the Prettier check
   and the typecheck at the top of the worktree, for at most 300 seconds each. Failures go back to the worker, at most
   `rules.hooks.max-fix-rounds` times (default 2), then the verifier decides. `pnpm run typecheck` takes no file, so
   it runs whenever a changed file matches.
3. **A missing `needs` file is a note.** When `package.json` or the local Prettier binary, `node_modules/.bin/prettier`,
   is missing, the hook adds a note naming that file and runs nothing for that check (BR-F7-03). ESLint needs only
   `package.json`, so when ESLint is not installed in the project, `pnpm exec eslint` exits non-zero, and the hook sends
   that failure back to the worker. When `pnpm` cannot be started, the hook adds the note
   `pnpm is not installed, <name> was not run.` Installing the dependencies is the person's step, not the worker's.
4. **Heavy work waits.** Every check here is light, so none is left to the verifier. A test run is not a hook: the
   verifier's done check runs it (UC-F7-04, alternative 6b).

The `{file}` item of the formatter is replaced by the edited path, and the `{files}` items of the checks by the changed
paths. Each command is a list of arguments run in the project root, never a shell line.

## 📦 Release

A release writes its version into each package's `package.json`, packs each package and, when the artefact names a
registry, publishes it ([BR-F6-11](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md),
[REQ-T02-07](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)).
The pack answers the two optional operations of [I-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md):

| Operation | What it returns |
| --- | --- |
| `release_version(version, folders)` | One `pnpm version <version> --no-git-tag-version` step per package folder, in order. |
| `release_artefacts(config)` | One package artefact per `package` entry of `release.artefacts` that names the `typescript` pack. |

```mermaid
flowchart LR
    Release[Release at version X] --> Version["pnpm version X --no-git-tag-version, per folder"]
    Version --> Pack["pnpm pack"]
    Pack --> Files["*.tgz"]
    Files --> Choice{"publish-to set?"}
    Choice -->|yes| Publish["pnpm publish --registry publish-to"]
    Choice -->|no| Kept["kept in the folder, not published"]
```

The steps run in this order:

1. **Version.** `release_version()` returns `pnpm version <version> --no-git-tag-version` in each package folder. The
   flag keeps Git out of it: the release's commit and tag are made by the release itself.
2. **Pack.** Each artefact runs `pnpm pack` in its `folder`, which writes the package's `*.tgz` archive.
3. **Publish.** An artefact with a `publish-to` registry publishes with `pnpm publish --registry <publish-to>`. An
   artefact without one is packed and not published. Its `credential_key` names the host's secret, never the secret.

A TypeScript artefact of `harness.yaml` looks like this:

```yaml
release:
  artefacts:
    - name: web-client
      kind: package
      pack: typescript
      folder: packages/web-client
      publish-to: https://npm.example.org/
      credential-key: NPM_TOKEN
```

## 🕸️ Code graph

![graphify graph of typescript](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its most connected nodes are `TypeScriptPack` (the facade, 26
edges), `TypeScriptCodeItemScanner`, `SettingReader`, `EslintSettingReader` and `TypeScriptToolchain`. `TypeScriptLinter`,
the holder of the configuration patterns, sits between the facade and the three setting readers.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/pack/typescript
```

## 📁 Structure

```text
typescript/
├── .graphify/         # The code graph and its report
├── __init__.py        # The package
├── typescript.py      # TypeScriptPack, the facade the engine calls
├── code/              # Scanner of the code items
│   └── scanner.py     # TypeScriptCodeItemScanner
├── linter/            # TypeScriptLinter: the configuration patterns and their readers
│   └── linter.py      # TypeScriptLinter
├── settings/          # Readers of the configuration files
│   ├── eslint.py      # EslintSettingReader
│   ├── prettier.py    # PrettierSettingReader
│   ├── reader.py      # SettingReader, the base of the readers
│   └── tsconfig.py    # TsconfigSettingReader
├── skeleton/          # The skeleton files of each toolchain
│   └── skeleton.py    # TypeScriptSkeleton
└── toolchain/         # The commands, checks, hooks and CI steps
    └── toolchain.py   # TypeScriptToolchain

src/hscaffold/conf/           # Shipped with the engine, beside the extension
├── app.yaml                  # pack.typescript: the hook set, the interview fragment and the rules
└── templates/pack/typescript/   # The files of a generated project, 18 templates
    ├── common/               # Every toolchain
    ├── jest/                 # Jest: package.json, jest.config.cjs, src/greeting.test.ts
    └── vitest/               # Vitest: package.json, vitest.config.ts, src/greeting.test.ts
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

The pack's tests run with the rest of the harness, in `tests/extension/pack/typescript/`. The tests of the generated projects
run the five commands of a real project, so they need Node 22 and pnpm 10, and they are skipped unless the variable is
set:

```bash
HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/extension/pack/typescript/generated/project -p no:xdist
```

The generated projects run in one process, because each one's end-to-end test serves on port 4173.

The other tests run with:

```bash
uv run pytest tests/extension/pack/typescript -n 2
```

## 📖 Related documentation

- [t02-language-packs](../../../../../docs/specs/03-technical/t02-language-packs/README.md): the specification of the packs.
- [I-T02-01, the language pack interface](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
- [REQ-T02-03, the TypeScript pack](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)
  and [REQ-T02-05, the variants of a pack](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md).
- [D39, the toolchain chosen per pack in the wizard](../../../../../docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).
- [The question catalogue](../../../../../docs/specs/02-functional/f11-requirements-interview/question-catalogue.md), which the
  fragment extends, and [E-F11-02](../../../../../docs/specs/02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md).
- [BR-F7-05, language rules come from the language packs](../../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md).
- [`pack/`](../README.md) and the [Python pack](../python/README.md), its sibling.

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
