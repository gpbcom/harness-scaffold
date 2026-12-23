# 🎫 T2.03 plan: TypeScript pack

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T02-03 TypeScript pack](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md#statement)
- [📜 D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice)
- [📌 REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md#statement)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations)
- [📌 REQ-T02-03](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md#tests)
- [📌 REQ-T02-03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)
- [📌 REQ-T02-05 Variants of a pack for other tools](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md)
- [📌 REQ-T02-01 A language is added by a pack, never by changing the engine](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [📜 D39 The toolchain of each language pack is chosen in the wizard](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)
- [📜 D3 Language packs](../../specs/06-decisions/product/d3-language-packs.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#tests)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [🎚️ NFR-PLAT-09](../../specs/05-non-functional/platforms.md)
- [📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
<!-- /ticket:specs -->

## 📑 Summary

T2.03 builds the TypeScript language pack in `src/hscaffold/packs/typescript/` on T2.01's `LanguagePack` interface. The pack is split into small helpers, each one entity in its own folder: `TypeScriptToolchain` (commands of `default`, `npm` and `jest`, checks, hooks, CI steps), `TypeScriptSkeleton` (the template list of each toolchain) and its `templates/` (a vanilla Vite app with ESLint, Prettier, Vitest or Jest, and Playwright). Three settings readers (ESLint, Prettier and tsconfig) share the base `SettingReader`, and `TypeScriptCodeItemScanner` finds the code items. The `TypeScriptPack` facade puts these together, and an entry point in `pyproject.toml` registers it, so the contract suite of `tests/contracts/` runs on it. Wave 1 has six test-writers: one each for the toolchain, the skeleton, the settings and the scanner, one for the pack, and one for the generated-project runs. The generated-project test renders each toolchain's project in a temporary folder and runs its install, format, lint, typecheck, test, build and Playwright commands. It runs only when `HSCAFFOLD_NODE_PROJECTS=1` is set. Wave 2 has four implementers, for the toolchain, the skeleton with its templates, the settings and the scanner. Wave 3 has two: the pack with `pyproject.toml`/`uv.lock`, and a CI job that runs `tests/packs/typescript` with Node 22, pnpm 10 and Chromium on the three systems. Two doc-writers then update the READMEs of `src/hscaffold/packs/typescript` and `.github/workflows` (non-container folders). No file is held by another ticket.

## 🧐 Assumptions

- D39 and the toolchains (default, npm, jest) are Proposed in REQ-T02-03 and REQ-T02-05; built as written, with the typecheck and end-to-end commands as Proposed.
- The roadmap row names no use case or business rule, so criteria cite the requirements and the interface.
- The roadmap lists install, lint, test and build as the commands that must pass; format and type check are checked as declared by the pack.
- Every operation of I-T02-01 is built for TypeScript, since the contract suite names each missing one.
- Playwright browsers are installed by the CI job; a local run without them is not a pack failure.
- Passing on the three systems is judged by CI (NFR-PLAT-09).
- Versions of Node, pnpm and the tools are not set by the specifications and are chosen in the plan.
- PROGRESS.md already existed and was kept; the old TICKET.md was absent, so it was written fresh against D39 (which replaces D22).
- The planner facts list no interface for T2.01 (only T1.06 to T1.12), though the pack is built on it. The plan pins on `LanguagePack` (`src/hscaffold/packs/language_pack.py`), the models of `hscaffold.models.language_packs` and the contract suite of `tests/contracts/language_packs/`, as committed by T2.01 on `feature/tickets` (1aa501c), read from the tree.
- `skeleton(config, folders)` has no toolchain argument, and `harness.yaml` gains the `{id, toolchain}` entry only in T2.05 (out of scope). So `skeleton` gives the `default` skeleton, and the pack adds the public `toolchain_skeleton(config, folders, toolchain)` that tests, and later T2.05, use for `npm` and `jest`. In the same way, `checks`, `hook_commands` and `ci_steps` use the pnpm commands of `default`.
- The pack's commands run in the working folder `.`, the root of the folder the pack owns. Choosing that folder in a mixed project is T2.04's.
- The `format` command is `pnpm exec prettier --write .`: REQ-T02-03 writes `pnpm exec prettier --write` and gives no target, so `.` is added so that it runs.
- The `npm` toolchain uses `npx` for Prettier and Playwright. The `jest` toolchain keeps pnpm and has the same commands as `default`: only its skeleton differs (Jest with ts-jest in place of Vitest). These are the conservative reading of D39 and REQ-T02-05.
- The Vite application is vanilla TypeScript, not Vue. The template renderer reads `{{ lower.case }}` as a placeholder, which Vue templates would hit, and REQ-T02-03 asks only for a Vite application. `.vue` files are still owned for hooks and scanning (criterion 8).
- The only `harness.yaml` value the templates use is `project.name`, in `index.html`'s title. `package.json` gets no name from it, since a project name need not be a valid npm package name.
- The tool versions are not set by the specifications. CI steps and the CI job state Node 22 and pnpm 10, and the `devDependencies` of the skeleton are pinned to exact versions chosen and checked by K08.
- The generated-project command runs are long and need Node and network. They run only when `HSCAFFOLD_NODE_PROJECTS=1`, which the new CI job `typescript-pack` sets on the three systems, and are skipped otherwise, including in the `checks` job. With the variable set, a missing tool fails rather than skips. Chromium is installed by the test with `playwright install chromium`, and its Linux system libraries by the CI job. This follows REQ-T02-03, 'browsers installed by the CI job'.
- `checks` gives lint, typecheck and test, and leaves the end-to-end test out of the done check: it needs browsers, and no specification puts it in the done check of a language pack.
- `read_settings` covers `eslint.config.*` (scanned, never evaluated), `.prettierrc` in JSON or YAML, and `tsconfig*.json` (JSON with comments). JavaScript Prettier configs are not read and are not listed in `config_files`. An ESLint rule set to `off` makes no setting.
- `scan` uses no parser library, since the engine's dependencies stay `typer`, `pydantic`, `pyyaml` and `rich`. It reports top-level classes and functions, and Vue Router `path:` entries in router files. A file whose brackets or literals do not balance is reported as a single gap.
- The pack's data (toolchain commands, template list, rules, agent instructions) are `ClassVar` constants, as the AI adapters of P1 hold theirs. Engine models for toolchain catalogues would reach beyond this ticket.
- `src/hscaffold/packs/` and `src/hscaffold/` are container README folders: they sit above other READMEs and hold no project marker. `ticket_tree.py integrate` redraws them, and no task owns them. `.github/workflows/` is a non-container README folder, so K14 owns its README and graph once K12 changes `ci.yml`.
- `agent_instructions` knows the kinds `planner`, `worker` and `reviewer` (the examples of I-T02-01). Any other kind gives an empty list.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | 4 of 4 |
| 3 | [K11](#k11), [K12](#k12) | 2 of 2 |
| 4 | [K13](#k13), [K14](#k14) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the TypeScript toolchains: commands, checks, hooks and CI steps | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests of the TypeScript skeleton: files per toolchain, folders and templates | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K03](#k03) Tests of the TypeScript settings readers: ESLint, Prettier and tsconfig | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests of the TypeScript code item scanner | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K05](#k05) Tests of the TypeScript pack: description, operations, recognition and contract | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K06](#k06) Tests of the generated TypeScript projects: each toolchain's commands and Playwright test pass | 🧪 test-writer | none | [K11](#k11), [K12](#k12) |
| 2 | [K07](#k07) TypeScript toolchains: commands, checks, hooks and CI steps | 🐍 implementer | [K01](#k01) | [K11](#k11) |
| 2 | [K08](#k08) TypeScript skeleton and its templates: Vite, ESLint, Prettier, Vitest or Jest, Playwright | 🐍 implementer | [K02](#k02) | [K11](#k11), [K12](#k12) |
| 2 | [K09](#k09) TypeScript settings readers: ESLint, Prettier and tsconfig become rules with file and line | 🐍 implementer | [K03](#k03) | [K11](#k11) |
| 2 | [K10](#k10) TypeScript code item scanner: classes, functions, routes and gaps | 🐍 implementer | [K04](#k04) | [K11](#k11) |
| 3 | [K11](#k11) The TypeScriptPack facade and its entry point | 🐍 implementer | [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | [K13](#k13) |
| 3 | [K12](#k12) CI job that runs the generated TypeScript projects on Windows, macOS and Linux | 🐍 implementer | [K06](#k06), [K08](#k08) | [K14](#k14) |
| 4 | [K13](#k13) README of the TypeScript pack | 📝 doc-writer | [K11](#k11) | none |
| 4 | [K14](#k14) README of the CI workflows: the TypeScript pack job | 📝 doc-writer | [K12](#k12) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the TypeScript toolchains: commands, checks, hooks and CI steps"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the TypeScript skeleton: files per toolchain, folders and templates"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the TypeScript settings readers: ESLint, Prettier and tsconfig"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the TypeScript code item scanner"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the TypeScript pack: description, operations, recognition and contract"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the generated TypeScript projects: each toolchain's commands and Playwright test pass"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>TypeScript toolchains: commands, checks, hooks and CI steps"]:::implementer
    K08["K08 · 🐍 implementer<br/>TypeScript skeleton and its templates: Vite, ESLint, Prettier, Vitest or Jest, Playwright"]:::implementer
    K09["K09 · 🐍 implementer<br/>TypeScript settings readers: ESLint, Prettier and tsconfig become rules with file and line"]:::implementer
    K10["K10 · 🐍 implementer<br/>TypeScript code item scanner: classes, functions, routes and gaps"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>The TypeScriptPack facade and its entry point"]:::implementer
    K12["K12 · 🐍 implementer<br/>CI job that runs the generated TypeScript projects on Windows, macOS and Linux"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 📝 doc-writer<br/>README of the TypeScript pack"]:::doc_writer
    K14["K14 · 📝 doc-writer<br/>README of the CI workflows: the TypeScript pack job"]:::doc_writer
  end
  K01 --> K07
  K02 --> K08
  K03 --> K09
  K04 --> K10
  K05 --> K11
  K06 --> K11
  K07 --> K11
  K08 --> K11
  K09 --> K11
  K10 --> K11
  K06 --> K12
  K08 --> K12
  K11 --> K13
  K12 --> K14
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the TypeScript toolchains: commands, checks, hooks and CI steps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/packs/typescript/toolchains/test_toolchain.py`

**Done when:** `uv run pytest --collect-only -q tests/packs/typescript/toolchains/test_toolchain.py` fails only on the import of `hscaffold.packs.typescript.toolchains.toolchain`, which is not written yet, and the test-writer reports it. `uv run ruff check tests/packs/typescript/toolchains` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

~~~~text
Write the tests of `TypeScriptToolchain` in `tests/packs/typescript/toolchains/test_toolchain.py`, one `TestTypeScriptToolchain` class (no `__init__.py` in `tests/`, sentence names, `pytest.mark.parametrize` for the cases of one behaviour, no mocks). Pin them on the interface below exactly. The module does not exist yet.

Specifications:
- REQ-T02-03, criteria 3, 5 and 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md): the five commands of `default`, with the end-to-end command listed apart; Prettier on the edited `.ts` or `.vue` file only; CI steps that state a Node and a pnpm version.
- REQ-T02-05, criteria 1 and 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md): the toolchains `default`, `npm` and `jest`, `default` first, each with its five commands.
- I-T02-01, Operations `commands`, `checks`, `hook_commands` and `ci_steps` (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).

Cover:
1. `names()` is `["default", "npm", "jest"]`.
2. For each toolchain, `commands_of` returns exactly the pinned list, in order, with names, arguments, `working_folder` "." and cost classes. The names hold every one of `LanguagePack.COMMAND_NAMES` plus `e2e`.
3. An undeclared toolchain (`yarn`, `Default`, `""`) raises `SELanguagePackToolchainUnknownError`. Its `pack_id` is `typescript`, and `str(error)` holds the refused name and the three declared names.
4. `checks_of`: a changed `.ts`, `.tsx` or `.vue` path, `package.json`, `tsconfig.app.json` or `eslint.config.js` (also below a folder, also written with `\\`) gives lint, typecheck and test, equal to those of `commands_of("default")`. `README.md`, a `.py` file, a `.ts` file under `node_modules/` and an empty list give `[]`.
5. `hooks_of`: `src/app.ts` and `src/App.vue` give the format and lint commands that name that path only, in the pinned order. `src\\app.ts` is given back with `/`. `notes.txt`, `main.py` and `index.js` give `[]`.
6. `steps_of(config)`: the seven pinned steps in order, each with `tool_versions == {"node": "22", "pnpm": "10"}`. Build the `HarnessConfig` with `HarnessConfig.model_validate({"project": {"name": "demo"}, "languages": ["typescript"], "git": {"host": "github"}, "project-management": {"tool": "none"}, "ai-tools": [{"id": "claude-code", "scope": "project"}]})`.
7. Two calls of each method on the same input give equal answers.

Imports are absolute (`from hscaffold.packs.typescript.toolchains.toolchain import TypeScriptToolchain`). Assert the specific exception.

Interface (the tests and the code meet on it): Module `hscaffold.packs.typescript.toolchains.toolchain` (file `src/hscaffold/packs/typescript/toolchains/toolchain.py`, beside an empty `src/hscaffold/packs/typescript/toolchains/__init__.py`).

```python
class TypeScriptToolchain:  # plain class, no base
    PACK_ID: ClassVar[str] = "typescript"
    NAMES: ClassVar[Tuple[str, ...]] = ("default", "npm", "jest")
    EXTENSIONS: ClassVar[Tuple[str, ...]] = (".ts", ".tsx", ".mts", ".cts", ".vue")
    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = ("package.json", "tsconfig.json", "tsconfig.*.json", "eslint.config.*", ".prettierrc", ".prettierrc.*", "prettier.config.*", "vite.config.*", "vitest.config.*", "jest.config.*", "playwright.config.*")
    NODE_VERSION: ClassVar[str] = "22"
    PNPM_VERSION: ClassVar[str] = "10"

    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)
    def names(self) -> List[str]: ...  # ["default", "npm", "jest"]
    def commands_of(self, toolchain: str) -> List[ToolchainCommand]: ...  # raises SELanguagePackToolchainUnknownError
    def checks_of(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...
    def hooks_of(self, path: str) -> List[ToolchainCommand]: ...
    def steps_of(self, config: HarnessConfig) -> List[CiStep]: ...
```

The models and errors it uses (T2.01, unchanged):
- `ToolchainCommand(name: str, arguments: List[str], working_folder: str = ".", cost_class: CostClass = CostClass.LIGHT)` from `hscaffold.models.language_packs.toolchain_commands.toolchain_command`.
- `CostClass.HEAVY` / `CostClass.LIGHT` from `hscaffold.models.language_packs.enums`.
- `CiStep(name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = ".")` from `hscaffold.models.language_packs.ci_steps.ci_step`.
- `HarnessConfig` from `hscaffold.models.config.harness_config.harness_config`.
- `SELanguagePackToolchainUnknownError(pack_id: str, cause: str, action: str)` from `hscaffold.models.language_packs.exceptions`. It has the attribute `pack_id`, and `str(error) == cause + "\n" + action`.

Exact behaviour:
- `commands_of("default")` and `commands_of("jest")`, in this order:
  - `install` `["pnpm","install"]` HEAVY
  - `format` `["pnpm","exec","prettier","--write","."]` LIGHT
  - `lint` `["pnpm","run","lint"]` LIGHT
  - `typecheck` `["pnpm","run","typecheck"]` LIGHT
  - `test` `["pnpm","run","test"]` HEAVY
  - `e2e` `["pnpm","exec","playwright","test"]` HEAVY
  - Every `working_folder` is ".".
- `commands_of("npm")`:
  - `install` `["npm","install"]` HEAVY
  - `format` `["npx","prettier","--write","."]` LIGHT
  - `lint` `["npm","run","lint"]` LIGHT
  - `typecheck` `["npm","run","typecheck"]` LIGHT
  - `test` `["npm","run","test"]` HEAVY
  - `e2e` `["npx","playwright","test"]` HEAVY
- Any other name (exact match, no stripping) is logged at ERROR, then `SELanguagePackToolchainUnknownError("typescript", f"Unknown toolchain {toolchain!r}.", "Use one of the toolchains default, npm and jest.")` is raised.
- `checks_of(paths)`: each path has `\\` replaced by `/`. A path counts when no segment of it is `node_modules` and either its lower-cased name ends with one of `EXTENSIONS`, or its base name matches one of `CONFIG_PATTERNS` (`fnmatch.fnmatchcase`). When at least one path counts, the result is `[lint, typecheck, test]`, equal to those of `commands_of("default")`. Otherwise it is `[]`.
- `hooks_of(path)`: the path has `\\` replaced by `/`. When its lower-cased name ends with one of `EXTENSIONS`, the result is `[ToolchainCommand(name="format", arguments=["pnpm","exec","prettier","--write",path]), ToolchainCommand(name="lint", arguments=["pnpm","exec","eslint",path])]`, both LIGHT with `working_folder` ".". Otherwise it is `[]`.
- `steps_of(config)`, independent of the config's content, in this order. Each is a `CiStep` with `tool_versions={"node": "22", "pnpm": "10"}` and `working_folder="."`:
  - `install` `["pnpm","install"]`
  - `lint` `["pnpm","run","lint"]`
  - `typecheck` `["pnpm","run","typecheck"]`
  - `test` `["pnpm","run","test"]`
  - `build` `["pnpm","run","build"]`
  - `playwright-browsers` `["pnpm","exec","playwright","install","--with-deps","chromium"]`
  - `e2e` `["pnpm","exec","playwright","test"]`
- Every method is a pure function of its inputs: two calls give equal lists.
~~~~

### <a id="k02"></a>K02: Tests of the TypeScript skeleton: files per toolchain, folders and templates

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/packs/typescript/skeletons/test_skeleton.py`

**Done when:** `uv run pytest --collect-only -q tests/packs/typescript/skeletons/test_skeleton.py` fails only on the import of `hscaffold.packs.typescript.skeletons.skeleton`, which is not written yet, and the test-writer reports it. `uv run ruff check tests/packs/typescript/skeletons` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

~~~~text
Write the tests of `TypeScriptSkeleton` in `tests/packs/typescript/skeletons/test_skeleton.py`, one `TestTypeScriptSkeleton` class (sentence names, parametrize, no mocks). Pin them on the interface below exactly. The module and its templates do not exist yet.

Specifications:
- REQ-T02-03, criterion 1 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md): the `default` skeleton holds a Vite application, the configuration of ESLint, Prettier and Vitest, and a Playwright test.
- REQ-T02-05, criteria 3 and 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md): `jest` swaps Vitest for Jest.
- I-T02-01, `skeleton` and Implementations (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a target outside the pack's folders is an error, and the pack keeps its templates in its own `templates/` folder.
- The repository layout (docs/specs/03-technical/repository-layout.md): templates live beside the pack.

Cover:
1. `files_of(["."], "default")` targets exactly `index.html`, `.gitignore`, `.prettierrc.json`, `.prettierignore`, `eslint.config.js`, `tsconfig.json`, `vite.config.ts`, `playwright.config.ts`, `src/main.ts`, `src/greeting.ts`, `e2e/app.spec.ts`, `package.json`, `vitest.config.ts` and `src/greeting.test.ts`, in that order, each of kind `ManagedFileKind.SKELETON`.
2. `npm` gives the same list as `default`. `jest` holds `jest.config.cjs` and `jest/...` templates, and no `vitest.config.ts`.
3. `files_of(["frontend", "web/"], toolchain)` prefixes every target with `frontend/` then `web/`, and a repeated folder is taken once.
4. `files_of([], "default")` is `[]`.
5. `..`, `../x`, `/abs`, `C:/x`, `a\\b` and `""` raise `SELanguagePackTargetOutsideError` with `pack_id == "typescript"`. `yarn` raises `SELanguagePackToolchainUnknownError`.
6. Every template named by any toolchain is a file under `template_root()`, and `template_root()` is `src/hscaffold/packs/typescript/templates`.
7. Every template of each toolchain renders, through `TemplateRenderer([Template(id=name, version="1", path=template_root() / name) for each name]).render(name, config)`, with no `{{` left in the text. The rendered `index.html` holds the project name `demo`, and the rendered `package.json` parses as JSON with the scripts `lint`, `typecheck`, `test` and `build`. The `default` `package.json` names `vitest` in its `test` script, and the `jest` one names `jest`.
8. `files_of` writes nothing, and two calls give equal answers.

Build the `HarnessConfig` with `HarnessConfig.model_validate({"project": {"name": "demo"}, "languages": ["typescript"], "git": {"host": "github"}, "project-management": {"tool": "none"}, "ai-tools": [{"id": "claude-code", "scope": "project"}]})`.

Interface (the tests and the code meet on it): Module `hscaffold.packs.typescript.skeletons.skeleton` (file `src/hscaffold/packs/typescript/skeletons/skeleton.py`, beside an empty `skeletons/__init__.py`). Its templates are in `src/hscaffold/packs/typescript/templates/`.

```python
class TypeScriptSkeleton:  # plain class, no base
    PACK_ID: ClassVar[str] = "typescript"
    TEMPLATES_FOLDER: ClassVar[str] = "templates"
    COMMON_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = (  # (template name, target path), in this order
        ("common/index.html.tpl", "index.html"),
        ("common/gitignore.tpl", ".gitignore"),
        ("common/prettierrc.json.tpl", ".prettierrc.json"),
        ("common/prettierignore.tpl", ".prettierignore"),
        ("common/eslint.config.js.tpl", "eslint.config.js"),
        ("common/tsconfig.json.tpl", "tsconfig.json"),
        ("common/vite.config.ts.tpl", "vite.config.ts"),
        ("common/playwright.config.ts.tpl", "playwright.config.ts"),
        ("common/src/main.ts.tpl", "src/main.ts"),
        ("common/src/greeting.ts.tpl", "src/greeting.ts"),
        ("common/e2e/app.spec.ts.tpl", "e2e/app.spec.ts"),
    )
    RUNNER_FILES: ClassVar[Dict[str, Tuple[Tuple[str, str], ...]]] = {
        "vitest": (("vitest/package.json.tpl", "package.json"), ("vitest/vitest.config.ts.tpl", "vitest.config.ts"), ("vitest/src/greeting.test.ts.tpl", "src/greeting.test.ts")),
        "jest": (("jest/package.json.tpl", "package.json"), ("jest/jest.config.cjs.tpl", "jest.config.cjs"), ("jest/src/greeting.test.ts.tpl", "src/greeting.test.ts")),
    }
    TEST_RUNNERS: ClassVar[Dict[str, str]] = {"default": "vitest", "npm": "vitest", "jest": "jest"}

    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)
    def template_root(self) -> Path: ...  # Path(__file__).resolve().parent.parent / "templates"
    def files_of(self, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...
```

Behaviour of `files_of`:
- A `toolchain` that is not a key of `TEST_RUNNERS` is logged at ERROR, then `SELanguagePackToolchainUnknownError("typescript", f"Unknown toolchain {toolchain!r}.", "Use one of the toolchains default, npm and jest.")` is raised.
- Each folder is stripped and its trailing `/` removed. It is refused with an ERROR log, then `SELanguagePackTargetOutsideError("typescript", <cause naming the folder with !r>, <action>)`, when it is empty, absolute (it starts with `/` or a drive letter such as `C:`), holds a `\\`, or has a `..` segment. `.` is the project root.
- For each folder in the given order, a repeated folder taken once: the files of `COMMON_FILES`, then those of `RUNNER_FILES[TEST_RUNNERS[toolchain]]`. Each is `SkeletonFile(target_path=target if folder == "." else f"{folder}/{target}", template=<template name>)`, its `kind` the default `ManagedFileKind.SKELETON`.
- No folder gives `[]`. The method reads and writes no file, and two calls give equal lists.

Templates: each template name above is a file under `template_root()`, rendered by `hscaffold.managed.templates.template.TemplateRenderer(templates: Sequence[Template]).render(template_id: str, config: HarnessConfig) -> RenderedFile` (`.text`). `Template(id: str, version: str, path: Path)` comes from `hscaffold.models.managed.templates.template`. Placeholders are `{{ dotted.path }}` of `harness.yaml`. The only one the templates use is `{{ project.name }}`, in the `<title>` of `index.html`. Every rendered `package.json` is JSON with `"private": true` and the scripts `lint`, `typecheck`, `test` and `build`. Its `test` script runs `vitest run` for the `vitest` runner and `jest` for the `jest` runner.

Models and errors (T2.01): `SkeletonFile(target_path: str, template: str, kind: ManagedFileKind = SKELETON)` from `hscaffold.models.language_packs.skeleton_files.skeleton_file`. `ManagedFileKind` comes from `hscaffold.models.managed.enums`. `SELanguagePackTargetOutsideError` and `SELanguagePackToolchainUnknownError(pack_id: str, cause: str, action: str)` come from `hscaffold.models.language_packs.exceptions`.
~~~~

### <a id="k03"></a>K03: Tests of the TypeScript settings readers: ESLint, Prettier and tsconfig

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/packs/typescript/settings/test_setting_eslint.py`
- `tests/packs/typescript/settings/test_setting_prettier.py`
- `tests/packs/typescript/settings/test_setting_tsconfig.py`

**Done when:** `uv run pytest --collect-only -q tests/packs/typescript/settings` fails only on the imports of `hscaffold.packs.typescript.settings.*`, which are not written yet, and the test-writer reports it. `uv run ruff check tests/packs/typescript/settings` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

~~~~text
Write the tests of the three settings readers, one file and one class each: `TestEslintSettingReader`, `TestPrettierSettingReader` and `TestTsconfigSettingReader`, in `tests/packs/typescript/settings/`. Each test writes its configuration file in `tmp_path` (as text with `\n`, and once with `\r\n`) and reads it. Pin the tests on the interface below exactly. The modules do not exist yet.

Specifications:
- REQ-T02-03, criterion 4 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md): ESLint, Prettier and `tsconfig` settings become rules with their source file and line.
- I-T02-01, `read_settings` and Errors (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a file the pack cannot parse is an error that names the file and the line.

Cover, for each reader:
1. `accepts`, for the names that are its own and some that are not (`package.json`, `eslint.config.js` for Prettier, and so on).
2. Each setting's exact statement, line and command, in file order, on a sample file. For ESLint, a flat `eslint.config.js` that uses `typescript-eslint`, holds a `rules` object with quoted, bare and scoped keys (`'no-console': 'error'`, `eqeqeq: ['warn', 'always']`, `'@typescript-eslint/no-explicit-any': 2`, `'no-debugger': 'off'`), and has comments. For Prettier, a `.prettierrc.json` and a YAML `.prettierrc`, with `$schema` and `overrides` left out. For tsconfig, a `tsconfig.json` with `//` and `/* */` comments, a trailing comma and a URL string that holds `//`.
3. `PackSetting.file` is `file.as_posix()` for a relative path (use `monkeypatch.chdir(tmp_path)`) and `file.name` for an absolute one.
4. A `\r\n` file and a file with a byte-order mark give the same lines as the `\n` one.
5. Broken files raise `SELanguagePackSettingsUnreadableError`, with `pack_id == "typescript"`, the file's name and `line <n>` in `error.cause`. The cases are: an unclosed `{` in the ESLint file, a Prettier file whose JSON or YAML is broken on a known line or whose top level is a list, and a tsconfig with a missing comma on a known line.
6. An ESLint config with no `rules`, an empty `.prettierrc` and a tsconfig with no `compilerOptions` give `[]`.
7. Two calls give equal answers.

Write the ESLint and tsconfig samples as Python string constants in the test file. They are test data, not code.

Interface (the tests and the code meet on it): Package `hscaffold.packs.typescript.settings` (empty `src/hscaffold/packs/typescript/settings/__init__.py`).

```python
# hscaffold.packs.typescript.settings.setting_reader
class SettingReader(ABC):
    PACK_ID: ClassVar[str] = "typescript"
    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)
    @abstractmethod
    def accepts(self, name: str) -> bool: ...  # name: a file's base name
    @abstractmethod
    def settings_of(self, file: Path) -> List[PackSetting]: ...  # raises SELanguagePackSettingsUnreadableError

# hscaffold.packs.typescript.settings.setting_eslint
class EslintSettingReader(SettingReader):
    COMMAND: ClassVar[str] = "pnpm run lint"

# hscaffold.packs.typescript.settings.setting_prettier
class PrettierSettingReader(SettingReader):
    COMMAND: ClassVar[str] = "pnpm exec prettier --check ."
    NAMES: ClassVar[Tuple[str, ...]] = (".prettierrc", ".prettierrc.json", ".prettierrc.yaml", ".prettierrc.yml")

# hscaffold.packs.typescript.settings.setting_tsconfig
class TsconfigSettingReader(SettingReader):
    COMMAND: ClassVar[str] = "pnpm run typecheck"
```

Common behaviour of `settings_of(file)`:
- It reads the file as UTF-8, a byte-order mark accepted. Lines are 1-based, and `\r\n` and `\n` give the same numbers.
- `PackSetting(statement, file, line, command)` (from `hscaffold.models.language_packs.settings.setting`) has `file = file.as_posix()` for a relative path and `file.name` for an absolute one. `command` is the reader's `COMMAND`.
- Settings come in the order they appear in the file.
- A file that cannot be parsed or read is logged at ERROR, then `SELanguagePackSettingsUnreadableError("typescript", cause, action)` is raised (from `hscaffold.models.language_packs.exceptions`). Its `cause` holds the file's name and `line <n>`, the 1-based line of the problem (1 for an unreadable file).

`EslintSettingReader`:
- `accepts(name)` is `fnmatch.fnmatchcase(name, "eslint.config.*")`.
- `settings_of`: every entry of every `rules: { ... }` object. The key is quoted with `'` or `"` or bare, and may hold letters, digits, `@`, `/` and `-`. The value is a severity: `"warn"`, `"error"`, `1` or `2`, or an array whose first item is one of them. `"off"` and `0` give no setting.
- The statement is `f"ESLint rule {rule} is set to {severity}."`, where severity is `warn` or `error` (1 is warn, 2 is error). The line is the key's line.
- `//` and `/* */` comments, and the text of strings, are ignored when matching.
- An unbalanced `{`, `[` or `(`, or an unterminated string or block comment, is unreadable. The line is that of the unclosed opener, or of the stray closer.

`PrettierSettingReader`:
- `accepts(name)` is `name in NAMES`.
- `settings_of` parses with `yaml.safe_load` (JSON is YAML). An empty file gives `[]`. A top level that is not a mapping is unreadable at line 1. A parse error is unreadable at `problem_mark.line + 1`.
- Each top-level key but `overrides` and `$schema` gives `f"Prettier option {key} is {json.dumps(value)}."`. The line is the first line where the key appears as a mapping key.

`TsconfigSettingReader`:
- `accepts(name)` is `name == "tsconfig.json" or fnmatch.fnmatchcase(name, "tsconfig.*.json")`.
- `settings_of` parses JSON with comments (`//`, `/* */`) and trailing commas, both removed outside strings and keeping the lines, then `json.loads`. A `JSONDecodeError` is unreadable at its `lineno`.
- Each key of `compilerOptions` gives `f"TypeScript compiler option {key} is {json.dumps(value)}."`. The line is the line of that key inside `compilerOptions`. No `compilerOptions` gives `[]`.
~~~~

### <a id="k04"></a>K04: Tests of the TypeScript code item scanner

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/packs/typescript/code_items/test_code_item_scanner.py`

**Done when:** `uv run pytest --collect-only -q tests/packs/typescript/code_items/test_code_item_scanner.py` fails only on the import of `hscaffold.packs.typescript.code_items.code_item_scanner`, which is not written yet, and the test-writer reports it. `uv run ruff check tests/packs/typescript/code_items` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

~~~~text
Write the tests of `TypeScriptCodeItemScanner` in `tests/packs/typescript/code_items/test_code_item_scanner.py`, one `TestTypeScriptCodeItemScanner` class (sentence names, parametrize, no mocks). Pin them on the interface below exactly. The module does not exist yet.

Specifications:
- I-T02-01, `scan` (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the code items found (classes, functions, routes), and a file it cannot parse reported as a gap, never a failure.
- REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md): the pack is a pure function of its inputs.

Cover:
1. A `.ts` source with an exported class, an abstract class, a function, an async function, an exported default function, a `const` arrow function and a `const` function expression gives each item with its kind, name, file and line, in line order.
2. Declarations inside `//` and `/* */` comments, and inside string and template literals, are not reported. Methods inside a class are not reported.
3. A `.vue` file gives the items of its `<script>` or `<script setup lang="ts">` block, with the line numbers of the whole file. A `.vue` with no script gives `[]`.
4. `src/router/index.ts` with `{ path: '/about', component: About }` gives a `ROUTE` item named `/about`, and the same entry in `src/data.ts` gives no route.
5. An unclosed `{`, a stray `}` and an unterminated block comment each give exactly one `GAP` item for the file, at the line where the problem is detected, and nothing else. Nothing is raised.
6. `notes.txt`, `main.py` and `index.js` give `[]`. An empty `.ts` source gives `[]`.
7. A `\r\n` source gives the same lines as the `\n` one. A path written with `\\` gives `file` with `/`.
8. Two calls give equal answers.

Interface (the tests and the code meet on it): Module `hscaffold.packs.typescript.code_items.code_item_scanner` (file `src/hscaffold/packs/typescript/code_items/code_item_scanner.py`, beside an empty `code_items/__init__.py`).

```python
class TypeScriptCodeItemScanner:  # plain class, no base
    EXTENSIONS: ClassVar[Tuple[str, ...]] = (".ts", ".tsx", ".mts", ".cts", ".vue")
    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)
    def items_of(self, path: str, source: str) -> List[CodeItem]: ...
```

`CodeItem(kind: CodeItemKind, name: str, file: str, line: int)` comes from `hscaffold.models.language_packs.code_items.code_item`. `CodeItemKind.CLASS`, `FUNCTION`, `GAP` and `ROUTE` come from `hscaffold.models.language_packs.enums`.

Behaviour of `items_of`:
- `file` is the path with `\\` replaced by `/`. Lines are 1-based, and `\r\n` and `\n` give the same numbers.
- A path whose lower-cased name does not end with one of `EXTENSIONS` gives `[]`.
- In a `.vue` file only the text of its `<script ...>` blocks is scanned, with the line numbers of the whole file. A `.vue` with no script gives `[]`.
- `//` and `/* */` comments, and the text of `'`, `"` and backtick literals, are ignored.
- `class Name`, with an optional `export`, `default` or `abstract`, gives `CLASS` `Name`.
- `function name` (optional `export`, `default`, `async`, and the generator `*`) gives `FUNCTION` `name`.
- `const|let|var name = (async )?(...) =>` or `= (async )?function` gives `FUNCTION` `name`.
- Methods inside a class body are not reported.
- In a file whose path has a `router` segment or whose name starts with `router`, an object entry `path: '<route>'` (with `'`, `"` or a backtick with no `${`) gives `ROUTE` named `<route>`.
- Items are sorted by line, then by their place in the line.
- An unbalanced `{`, `(` or `[`, a stray closer, or an unterminated string or block comment gives exactly `[CodeItem(kind=CodeItemKind.GAP, name=<one sentence naming the problem>, file=file, line=<line where detected>)]`. It is logged at WARNING and never raised.
- The method is a pure function: two calls give equal lists.
~~~~

### <a id="k05"></a>K05: Tests of the TypeScript pack: description, operations, recognition and contract

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/packs/typescript/typescript_pack/test_typescript_pack_description.py`
- `tests/packs/typescript/typescript_pack/test_typescript_pack_operations.py`
- `tests/packs/typescript/typescript_pack/test_typescript_pack_recognition.py`
- `tests/packs/typescript/typescript_pack/test_typescript_pack_contract.py`
- `tests/packs/typescript/typescript_pack/conftest.py`

**Done when:** `uv run pytest --collect-only -q tests/packs/typescript/typescript_pack` fails only on the import of `hscaffold.packs.typescript.typescript_pack`, which is not written yet, and the test-writer reports it. `uv run ruff check tests/packs/typescript/typescript_pack` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

~~~~text
Write the tests of `TypeScriptPack` in `tests/packs/typescript/typescript_pack/`, four files with one class each: `TestTypeScriptPackDescription`, `TestTypeScriptPackOperations`, `TestTypeScriptPackRecognition` and `TestTypeScriptPackContract`. Pin them on the interface below exactly. The module does not exist yet.

Specifications:
- REQ-T02-03, criteria 3 to 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).
- REQ-T02-05, criteria 1 and 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).
- REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), D3 (docs/specs/06-decisions/product/d3-language-packs.md).
- I-T02-01, Operations, Errors, Implementations and Tests (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
- The repository layout (docs/specs/03-technical/repository-layout.md): a pack never imports another pack.

Cover:
- Description (ticket criterion 6): `describe()` equals the pinned `PackDescription`, with toolchains `["default", "npm", "jest"]`, `default` first. `config_files()` is the pinned list. `rules()` equals the pinned `RULES`. `agent_instructions` gives a non-empty list of strings for `planner`, `worker` and `reviewer`, the `worker` lines name `pnpm run lint`, `pnpm run typecheck` and `pnpm run test`, and `"coding"` and `""` give `[]`.
- Operations:
  - Criterion 3: `commands("default")` gives install `pnpm install`, format `pnpm exec prettier --write .`, lint, typecheck and test, then `e2e` `pnpm exec playwright test`.
  - Criteria 4, 5 and 6: `npm` uses `npm` and `npx`, `jest` has the same commands as `default`, and `commands("yarn")` raises `SELanguagePackToolchainUnknownError`.
  - Criterion 8: `hook_commands("src/app.ts")` and `hook_commands("src/App.vue")` give the Prettier command for that file only, plus ESLint for it. `"main.py"` gives `[]`.
  - `checks(["src/app.ts"])` gives lint, typecheck and test, and `checks(["README.md"])` gives `[]`.
  - Criterion 9: every `ci_steps(config)` step states `node` and `pnpm` versions.
  - `skeleton(config, ["."]) == toolchain_skeleton(config, ["."], "default")`, and `toolchain_skeleton(config, ["."], "jest")` holds `jest.config.cjs`. `toolchain_skeleton(config, [".."], "default")` raises `SELanguagePackTargetOutsideError`.
  - `templates_folder()` is the existing folder `src/hscaffold/packs/typescript/templates`.
  - Criterion 7: `read_settings` on an `eslint.config.js`, a `.prettierrc.json` and a `tsconfig.json` written in `tmp_path` gives settings with their file and line. A `vite.config.ts` gives `[]`.
  - `scan("src/a.ts", "export class A {}\n")` gives one `CLASS` item, and `scan("sample.txt", "x")` gives `[]`.
- Recognition: an empty folder gives `None` and stays empty. A folder with `package.json` gives folders `["."]`. With `pnpm-lock.yaml` beside it the manager is `pnpm`, with `package-lock.json` it is `npm`, and with no lock but `"packageManager": "pnpm@10.0.0"` it is `pnpm`. A folder whose `web/` and `admin/` sub-folders hold a `package.json` (and whose `node_modules/x/` and `.hidden/` do too) gives `["admin", "web"]`. A missing folder gives `None`.
- Contract (criterion 10):
  - Run every check of `tests.contracts.language_packs.language_pack_contract.LanguagePackContract` on `TypeScriptPack`: `check_operations`, `check_interface_version`, `check_return_models`, `check_skeleton` with `["app", "lib"]`, `check_commands`, `check_repeatable`, `check_agent_instructions` and `check_recognise`.
  - `Registry(contracts=[LanguagePack.CONTRACT])` (`hscaffold.registry.registry`) lists `typescript` in `names(RegistryKind.LANGUAGE_PACK)`, and its `get(RegistryKind.LANGUAGE_PACK, "typescript")` is `TypeScriptPack`.
  - Every `import` and `from` of each `.py` file under `src/hscaffold/packs/typescript/` (read with `ast`, `encoding="utf-8"`) that names `hscaffold.packs.*` is `hscaffold.packs.language_pack` or starts with `hscaffold.packs.typescript`.

Use the `HarnessConfig` `HarnessConfig.model_validate({"project": {"name": "demo"}, "languages": ["typescript"], "git": {"host": "github"}, "project-management": {"tool": "none"}, "ai-tools": [{"id": "claude-code", "scope": "project"}]})`, built in each class or in a `conftest.py` of the folder (allowed, not counted).

Interface (the tests and the code meet on it): Module `hscaffold.packs.typescript.typescript_pack` (file `src/hscaffold/packs/typescript/typescript_pack.py`), registered in `pyproject.toml` under `[project.entry-points."hscaffold.language_packs"]` as `typescript = "hscaffold.packs.typescript.typescript_pack:TypeScriptPack"`.

```python
class TypeScriptPack(LanguagePack):  # LanguagePack from hscaffold.packs.language_pack: INTERFACE_VERSION "1", OPERATIONS, COMMAND_NAMES, CONTRACT
    ID: ClassVar[str] = "typescript"
    NAME: ClassVar[str] = "TypeScript"
    MARKER: ClassVar[str] = "package.json"
    LOCK_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = (("pnpm-lock.yaml", "pnpm"), ("package-lock.json", "npm"), ("yarn.lock", "yarn"), ("bun.lock", "bun"), ("bun.lockb", "bun"))
    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = ("eslint.config.*", ".prettierrc", ".prettierrc.json", ".prettierrc.yaml", ".prettierrc.yml", "tsconfig.json", "tsconfig.*.json")
    RULES: ClassVar[Tuple[PackRule, ...]] = (
        PackRule(name="typescript-strict", statement="TypeScript compiles in strict mode with no type error.", enforcers=["pnpm run typecheck"]),
        PackRule(name="eslint-clean", statement="ESLint reports no error.", enforcers=["pnpm run lint"]),
        PackRule(name="prettier-formatted", statement="Every file is formatted by Prettier.", enforcers=["pnpm exec prettier --check ."]),
        PackRule(name="unit-tests-pass", statement="The unit tests pass.", enforcers=["pnpm run test"]),
        PackRule(name="e2e-tests-pass", statement="The Playwright end-to-end tests pass.", enforcers=["pnpm exec playwright test"]),
    )
    INSTRUCTIONS: ClassVar[Dict[str, Tuple[str, ...]]]  # keys exactly "planner", "worker", "reviewer", each non-empty; the "worker" lines name `pnpm run lint`, `pnpm run typecheck` and `pnpm run test`

    def __init__(self, logger: Optional[Logger] = None) -> None: ...
    def describe(self) -> PackDescription: ...
    def recognise(self, folder: Path) -> Optional[PackRecognition]: ...
    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: ...
    def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...
    def templates_folder(self) -> Path: ...
    def commands(self, toolchain: str) -> List[ToolchainCommand]: ...
    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...
    def hook_commands(self, path: str) -> List[ToolchainCommand]: ...
    def ci_steps(self, config: HarnessConfig) -> List[CiStep]: ...
    def config_files(self) -> List[str]: ...
    def read_settings(self, file: Path) -> List[PackSetting]: ...
    def rules(self) -> List[PackRule]: ...
    def agent_instructions(self, kind: str) -> List[str]: ...
    def scan(self, path: str, source: str) -> List[CodeItem]: ...
```

Behaviour:
- `__init__` calls `super().__init__()` with no argument, then sets `self.logger = logger if logger else getLogger(__name__)`. It builds `TypeScriptToolchain()`, `TypeScriptSkeleton()`, `[EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]` and `TypeScriptCodeItemScanner()`, never passing a logger. `TypeScriptPack()` takes no required argument.
- `describe()` is `PackDescription(id="typescript", name="TypeScript", extensions=[".ts", ".tsx", ".mts", ".cts", ".vue"], interface_version=self.INTERFACE_VERSION, toolchains=["default", "npm", "jest"])`.
- `recognise(folder)`:
  - A folder that is not a directory gives `None`.
  - When `folder/package.json` is a file, the folders are `["."]`. Otherwise they are the names, sorted, of the direct sub-folders that hold a `package.json`, skipping `node_modules` and names starting with `.`. None gives `None`.
  - The package manager is the first of `LOCK_FILES` found in `folder`, then in each owned folder in order. Failing that, it is the part before `@` of the `packageManager` field of the first owned `package.json`, an unreadable one ignored. Failing that, it is `None`.
  - The result is `PackRecognition(folders=..., package_manager=...)`. Nothing is written.
- `skeleton(config, folders)` is `toolchain_skeleton(config, folders, "default")`.
- `toolchain_skeleton(config, folders, toolchain)` is `TypeScriptSkeleton.files_of(folders, toolchain)`. It raises `SELanguagePackToolchainUnknownError` and `SELanguagePackTargetOutsideError` (pack_id `typescript`).
- `templates_folder()` is `TypeScriptSkeleton.template_root()`, that is `src/hscaffold/packs/typescript/templates`.
- `commands`, `checks`, `hook_commands` and `ci_steps` are `TypeScriptToolchain.commands_of`, `checks_of`, `hooks_of` and `steps_of`:
  - `default` and `jest`: install `["pnpm","install"]` HEAVY, format `["pnpm","exec","prettier","--write","."]`, lint `["pnpm","run","lint"]`, typecheck `["pnpm","run","typecheck"]`, test `["pnpm","run","test"]` HEAVY, e2e `["pnpm","exec","playwright","test"]` HEAVY.
  - `npm`: `["npm","install"]`, `["npx","prettier","--write","."]`, `["npm","run","lint"]`, `["npm","run","typecheck"]`, `["npm","run","test"]`, `["npx","playwright","test"]`.
  - Every `working_folder` is ".". An undeclared toolchain raises `SELanguagePackToolchainUnknownError`.
  - Hooks of a `.ts`, `.tsx`, `.mts`, `.cts` or `.vue` file are `format` `["pnpm","exec","prettier","--write",path]` and `lint` `["pnpm","exec","eslint",path]`. Any other file gives `[]`.
  - Checks give `[lint, typecheck, test]` of `default` when a changed path is such a file or a tool configuration. Otherwise they give `[]`.
  - CI steps are install, lint, typecheck, test, build, playwright-browsers and e2e, each with `tool_versions={"node": "22", "pnpm": "10"}`.
- `config_files()` is `list(CONFIG_PATTERNS)`.
- `read_settings(file)` uses the first reader whose `accepts(file.name)` is true, through its `settings_of(file)`. No reader gives `[]`. It raises `SELanguagePackSettingsUnreadableError`.
- `rules()` is `list(RULES)`.
- `agent_instructions(kind)` is `list(INSTRUCTIONS.get(kind, ()))`.
- `scan(path, source)` is `TypeScriptCodeItemScanner.items_of(path, source)`.
- Every operation is a pure function of its inputs and the files it reads: two calls give equal answers.

The helpers it is built on, in the pack's own sub-packages:
- `hscaffold.packs.typescript.toolchains.toolchain.TypeScriptToolchain`: `names()`, `commands_of(toolchain: str)`, `checks_of(changed_paths: Sequence[str])`, `hooks_of(path: str)` and `steps_of(config: HarnessConfig)`.
- `hscaffold.packs.typescript.skeletons.skeleton.TypeScriptSkeleton`: `template_root() -> Path` and `files_of(folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`.
- `hscaffold.packs.typescript.settings.setting_reader.SettingReader`, with `accepts(name: str) -> bool` and `settings_of(file: Path) -> List[PackSetting]`. Its subclasses are `setting_eslint.EslintSettingReader`, `setting_prettier.PrettierSettingReader` and `setting_tsconfig.TsconfigSettingReader`.
- `hscaffold.packs.typescript.code_items.code_item_scanner.TypeScriptCodeItemScanner.items_of(path: str, source: str) -> List[CodeItem]`.

Models and errors (T2.01): `PackDescription`, `PackRecognition(folders: List[str], package_manager: Optional[str])`, `SkeletonFile`, `ToolchainCommand`, `CiStep`, `PackSetting`, `PackRule(name, statement, enforcers)` and `CodeItem`, from `hscaffold.models.language_packs.<descriptions.description|recognitions.recognition|skeleton_files.skeleton_file|toolchain_commands.toolchain_command|ci_steps.ci_step|settings.setting|rules.rule|code_items.code_item>`. The errors `SELanguagePackToolchainUnknownError`, `SELanguagePackTargetOutsideError` and `SELanguagePackSettingsUnreadableError` take `(pack_id, cause, action)` and come from `hscaffold.models.language_packs.exceptions`. `HarnessConfig` comes from `hscaffold.models.config.harness_config.harness_config`.
~~~~

### <a id="k06"></a>K06: Tests of the generated TypeScript projects: each toolchain's commands and Playwright test pass

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/packs/typescript/generated_projects/generated_project.py`
- `tests/packs/typescript/generated_projects/test_generated_project.py`

**Done when:** `uv run pytest --collect-only -q tests/packs/typescript/generated_projects` fails only on the import of `hscaffold.packs.typescript.typescript_pack`, which is not written yet, and the test-writer reports it. `uv run ruff check tests/packs/typescript/generated_projects`, `uv run mypy tests/packs/typescript/generated_projects` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

~~~~text
Write the end-to-end tests of the generated TypeScript project. These are acceptance criteria 1, 2, 4 and 5 of the ticket.

1. `tests/packs/typescript/generated_projects/generated_project.py` holds one helper class, `GeneratedProject` (its own file, as `AGENT.md` asks of a helper class):
   - `__init__(self, root: Path, toolchain: str) -> None` builds `self.pack = TypeScriptPack()`.
   - `write(self, config: HarnessConfig) -> List[str]` renders every `SkeletonFile` of `self.pack.toolchain_skeleton(config, ["."], toolchain)`. It uses `TemplateRenderer([Template(id=f.template, version="1", path=self.pack.templates_folder() / f.template) for f in files]).render(f.template, config).text`, writes each text to `root / f.target_path` (parents created, `encoding="utf-8"`, `newline="\n"`) and returns the target paths.
   - `command(self, name: str) -> List[str]` gives the arguments of the pack's command of that name for the toolchain.
   - `run(self, arguments: Sequence[str], timeout_s: int) -> subprocess.CompletedProcess[str]` resolves `arguments[0]` with `shutil.which`, so that `pnpm.cmd` and `npm.cmd` run on Windows. It runs in `root` with `capture_output=True`, `text=True`, `encoding="utf-8"` and `errors="replace"`, and never uses `shell=True`.
2. `tests/packs/typescript/generated_projects/test_generated_project.py` holds one class, `TestGeneratedProject`:
   - The first test, `default` only, always runs and needs no Node. The written project holds `index.html`, `vite.config.ts`, `src/main.ts`, `eslint.config.js`, `.prettierrc.json`, `vitest.config.ts`, `playwright.config.ts` and `e2e/app.spec.ts`. Its `package.json` lists `vite`, `eslint`, `prettier`, `vitest` and `@playwright/test` among its `devDependencies`.
   - The second test is parametrized over `default`, `npm` and `jest`, and is marked `@pytest.mark.timeout(1800)`. It runs only when the environment variable `HSCAFFOLD_NODE_PROJECTS` is `1`, and is otherwise skipped with a reason that names the variable. When the variable is `1`, a missing `node`, `pnpm` (for `default` and `jest`) or `npm`/`npx` (for `npm`) fails the test, naming the tool, rather than skipping it.
   - It writes the project in `tmp_path`, then runs in order: the `install`, `format`, `lint`, `typecheck` and `test` commands of the toolchain, `<pm> run build` (`pnpm`, or `npm` for the `npm` toolchain), `<exec> playwright install chromium` (`pnpm exec`, or `npx` for `npm`), then the `e2e` command. Each must exit 0. On failure, the assertion message holds the command and the end of its stdout and stderr.
   - For `jest`, the test output names Jest and holds no `vitest`. For `default` and `npm`, it names Vitest.

Specifications:
- REQ-T02-03, criteria 1, 2 and 7, and its Tests section (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md): the project generated in a temporary folder passes its commands and its Playwright test, and browsers are installed by the CI job.
- REQ-T02-05, criterion 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).
- NFR-PLAT-09 (docs/specs/05-non-functional/platforms.md): the three systems are judged by CI.
- I-T02-01, Tests (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the engine, not the pack, runs the commands.

Use the `HarnessConfig` `HarnessConfig.model_validate({"project": {"name": "demo"}, "languages": ["typescript"], "git": {"host": "github"}, "project-management": {"tool": "none"}, "ai-tools": [{"id": "claude-code", "scope": "project"}]})`. The helper class and the tests follow the test rules of `AGENT.md`, with no mocks.

Interface (the tests and the code meet on it): Module `hscaffold.packs.typescript.typescript_pack` (file `src/hscaffold/packs/typescript/typescript_pack.py`), registered in `pyproject.toml` under `[project.entry-points."hscaffold.language_packs"]` as `typescript = "hscaffold.packs.typescript.typescript_pack:TypeScriptPack"`.

```python
class TypeScriptPack(LanguagePack):  # LanguagePack from hscaffold.packs.language_pack: INTERFACE_VERSION "1", OPERATIONS, COMMAND_NAMES, CONTRACT
    ID: ClassVar[str] = "typescript"
    NAME: ClassVar[str] = "TypeScript"
    MARKER: ClassVar[str] = "package.json"
    LOCK_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = (("pnpm-lock.yaml", "pnpm"), ("package-lock.json", "npm"), ("yarn.lock", "yarn"), ("bun.lock", "bun"), ("bun.lockb", "bun"))
    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = ("eslint.config.*", ".prettierrc", ".prettierrc.json", ".prettierrc.yaml", ".prettierrc.yml", "tsconfig.json", "tsconfig.*.json")
    RULES: ClassVar[Tuple[PackRule, ...]] = (
        PackRule(name="typescript-strict", statement="TypeScript compiles in strict mode with no type error.", enforcers=["pnpm run typecheck"]),
        PackRule(name="eslint-clean", statement="ESLint reports no error.", enforcers=["pnpm run lint"]),
        PackRule(name="prettier-formatted", statement="Every file is formatted by Prettier.", enforcers=["pnpm exec prettier --check ."]),
        PackRule(name="unit-tests-pass", statement="The unit tests pass.", enforcers=["pnpm run test"]),
        PackRule(name="e2e-tests-pass", statement="The Playwright end-to-end tests pass.", enforcers=["pnpm exec playwright test"]),
    )
    INSTRUCTIONS: ClassVar[Dict[str, Tuple[str, ...]]]  # keys exactly "planner", "worker", "reviewer", each non-empty; the "worker" lines name `pnpm run lint`, `pnpm run typecheck` and `pnpm run test`

    def __init__(self, logger: Optional[Logger] = None) -> None: ...
    def describe(self) -> PackDescription: ...
    def recognise(self, folder: Path) -> Optional[PackRecognition]: ...
    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: ...
    def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...
    def templates_folder(self) -> Path: ...
    def commands(self, toolchain: str) -> List[ToolchainCommand]: ...
    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...
    def hook_commands(self, path: str) -> List[ToolchainCommand]: ...
    def ci_steps(self, config: HarnessConfig) -> List[CiStep]: ...
    def config_files(self) -> List[str]: ...
    def read_settings(self, file: Path) -> List[PackSetting]: ...
    def rules(self) -> List[PackRule]: ...
    def agent_instructions(self, kind: str) -> List[str]: ...
    def scan(self, path: str, source: str) -> List[CodeItem]: ...
```

Behaviour:
- `__init__` calls `super().__init__()` with no argument, then sets `self.logger = logger if logger else getLogger(__name__)`. It builds `TypeScriptToolchain()`, `TypeScriptSkeleton()`, `[EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]` and `TypeScriptCodeItemScanner()`, never passing a logger. `TypeScriptPack()` takes no required argument.
- `describe()` is `PackDescription(id="typescript", name="TypeScript", extensions=[".ts", ".tsx", ".mts", ".cts", ".vue"], interface_version=self.INTERFACE_VERSION, toolchains=["default", "npm", "jest"])`.
- `recognise(folder)`:
  - A folder that is not a directory gives `None`.
  - When `folder/package.json` is a file, the folders are `["."]`. Otherwise they are the names, sorted, of the direct sub-folders that hold a `package.json`, skipping `node_modules` and names starting with `.`. None gives `None`.
  - The package manager is the first of `LOCK_FILES` found in `folder`, then in each owned folder in order. Failing that, it is the part before `@` of the `packageManager` field of the first owned `package.json`, an unreadable one ignored. Failing that, it is `None`.
  - The result is `PackRecognition(folders=..., package_manager=...)`. Nothing is written.
- `skeleton(config, folders)` is `toolchain_skeleton(config, folders, "default")`.
- `toolchain_skeleton(config, folders, toolchain)` is `TypeScriptSkeleton.files_of(folders, toolchain)`. It raises `SELanguagePackToolchainUnknownError` and `SELanguagePackTargetOutsideError` (pack_id `typescript`).
- `templates_folder()` is `TypeScriptSkeleton.template_root()`, that is `src/hscaffold/packs/typescript/templates`.
- `commands`, `checks`, `hook_commands` and `ci_steps` are `TypeScriptToolchain.commands_of`, `checks_of`, `hooks_of` and `steps_of`:
  - `default` and `jest`: install `["pnpm","install"]` HEAVY, format `["pnpm","exec","prettier","--write","."]`, lint `["pnpm","run","lint"]`, typecheck `["pnpm","run","typecheck"]`, test `["pnpm","run","test"]` HEAVY, e2e `["pnpm","exec","playwright","test"]` HEAVY.
  - `npm`: `["npm","install"]`, `["npx","prettier","--write","."]`, `["npm","run","lint"]`, `["npm","run","typecheck"]`, `["npm","run","test"]`, `["npx","playwright","test"]`.
  - Every `working_folder` is ".". An undeclared toolchain raises `SELanguagePackToolchainUnknownError`.
  - Hooks of a `.ts`, `.tsx`, `.mts`, `.cts` or `.vue` file are `format` `["pnpm","exec","prettier","--write",path]` and `lint` `["pnpm","exec","eslint",path]`. Any other file gives `[]`.
  - Checks give `[lint, typecheck, test]` of `default` when a changed path is such a file or a tool configuration. Otherwise they give `[]`.
  - CI steps are install, lint, typecheck, test, build, playwright-browsers and e2e, each with `tool_versions={"node": "22", "pnpm": "10"}`.
- `config_files()` is `list(CONFIG_PATTERNS)`.
- `read_settings(file)` uses the first reader whose `accepts(file.name)` is true, through its `settings_of(file)`. No reader gives `[]`. It raises `SELanguagePackSettingsUnreadableError`.
- `rules()` is `list(RULES)`.
- `agent_instructions(kind)` is `list(INSTRUCTIONS.get(kind, ()))`.
- `scan(path, source)` is `TypeScriptCodeItemScanner.items_of(path, source)`.
- Every operation is a pure function of its inputs and the files it reads: two calls give equal answers.

The helpers it is built on, in the pack's own sub-packages:
- `hscaffold.packs.typescript.toolchains.toolchain.TypeScriptToolchain`: `names()`, `commands_of(toolchain: str)`, `checks_of(changed_paths: Sequence[str])`, `hooks_of(path: str)` and `steps_of(config: HarnessConfig)`.
- `hscaffold.packs.typescript.skeletons.skeleton.TypeScriptSkeleton`: `template_root() -> Path` and `files_of(folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`.
- `hscaffold.packs.typescript.settings.setting_reader.SettingReader`, with `accepts(name: str) -> bool` and `settings_of(file: Path) -> List[PackSetting]`. Its subclasses are `setting_eslint.EslintSettingReader`, `setting_prettier.PrettierSettingReader` and `setting_tsconfig.TsconfigSettingReader`.
- `hscaffold.packs.typescript.code_items.code_item_scanner.TypeScriptCodeItemScanner.items_of(path: str, source: str) -> List[CodeItem]`.

Models and errors (T2.01): `PackDescription`, `PackRecognition(folders: List[str], package_manager: Optional[str])`, `SkeletonFile`, `ToolchainCommand`, `CiStep`, `PackSetting`, `PackRule(name, statement, enforcers)` and `CodeItem`, from `hscaffold.models.language_packs.<descriptions.description|recognitions.recognition|skeleton_files.skeleton_file|toolchain_commands.toolchain_command|ci_steps.ci_step|settings.setting|rules.rule|code_items.code_item>`. The errors `SELanguagePackToolchainUnknownError`, `SELanguagePackTargetOutsideError` and `SELanguagePackSettingsUnreadableError` take `(pack_id, cause, action)` and come from `hscaffold.models.language_packs.exceptions`. `HarnessConfig` comes from `hscaffold.models.config.harness_config.harness_config`.
~~~~

### <a id="k07"></a>K07: TypeScript toolchains: commands, checks, hooks and CI steps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/packs/typescript/toolchains/__init__.py`
- `src/hscaffold/packs/typescript/toolchains/toolchain.py`

**Done when:** `uv run pytest tests/packs/typescript/toolchains -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/packs/typescript/toolchains`, `uv run ruff format --check src/hscaffold/packs/typescript/toolchains` and `uv run mypy src/hscaffold/packs/typescript/toolchains` pass.

**Brief:**

~~~~text
Write `TypeScriptToolchain` in `src/hscaffold/packs/typescript/toolchains/toolchain.py`, with an empty `toolchains/__init__.py`, exactly as the interface pins it, so that the tests of K01 (`tests/packs/typescript/toolchains/test_toolchain.py`) pass. Read those tests first.

Specifications:
- REQ-T02-03, criteria 3, 5 and 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).
- REQ-T02-05 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md): three toolchains, `default` first.
- I-T02-01, `commands`, `checks`, `hook_commands`, `ci_steps` and Errors (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the pack holds no state, never prints, and runs nothing.

Rules (`AGENT.md`, with its Harness-Scaffold section first):
- One class in the file, and constants as `ClassVar`s above `__init__`, listed under `Attributes:`.
- Banners: the Internal helpers first, then the Public methods. Google docstrings with `Args:`, `Returns:` and `Raises:`.
- Lazy logging with DEBUG for decisions, INFO for what was done, and ERROR just before the `raise`.
- `typing` generics, never `|` unions, and the import groups under their comments.
- Hold the command table as `ClassVar` data, built into new `ToolchainCommand`s on each call, and use `match`/`case` or a mapping rather than a chain of `if` on names.
- Never import another pack.

Interface (the tests and the code meet on it): Module `hscaffold.packs.typescript.toolchains.toolchain` (file `src/hscaffold/packs/typescript/toolchains/toolchain.py`, beside an empty `src/hscaffold/packs/typescript/toolchains/__init__.py`).

```python
class TypeScriptToolchain:  # plain class, no base
    PACK_ID: ClassVar[str] = "typescript"
    NAMES: ClassVar[Tuple[str, ...]] = ("default", "npm", "jest")
    EXTENSIONS: ClassVar[Tuple[str, ...]] = (".ts", ".tsx", ".mts", ".cts", ".vue")
    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = ("package.json", "tsconfig.json", "tsconfig.*.json", "eslint.config.*", ".prettierrc", ".prettierrc.*", "prettier.config.*", "vite.config.*", "vitest.config.*", "jest.config.*", "playwright.config.*")
    NODE_VERSION: ClassVar[str] = "22"
    PNPM_VERSION: ClassVar[str] = "10"

    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)
    def names(self) -> List[str]: ...  # ["default", "npm", "jest"]
    def commands_of(self, toolchain: str) -> List[ToolchainCommand]: ...  # raises SELanguagePackToolchainUnknownError
    def checks_of(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...
    def hooks_of(self, path: str) -> List[ToolchainCommand]: ...
    def steps_of(self, config: HarnessConfig) -> List[CiStep]: ...
```

The models and errors it uses (T2.01, unchanged):
- `ToolchainCommand(name: str, arguments: List[str], working_folder: str = ".", cost_class: CostClass = CostClass.LIGHT)` from `hscaffold.models.language_packs.toolchain_commands.toolchain_command`.
- `CostClass.HEAVY` / `CostClass.LIGHT` from `hscaffold.models.language_packs.enums`.
- `CiStep(name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = ".")` from `hscaffold.models.language_packs.ci_steps.ci_step`.
- `HarnessConfig` from `hscaffold.models.config.harness_config.harness_config`.
- `SELanguagePackToolchainUnknownError(pack_id: str, cause: str, action: str)` from `hscaffold.models.language_packs.exceptions`. It has the attribute `pack_id`, and `str(error) == cause + "\n" + action`.

Exact behaviour:
- `commands_of("default")` and `commands_of("jest")`, in this order:
  - `install` `["pnpm","install"]` HEAVY
  - `format` `["pnpm","exec","prettier","--write","."]` LIGHT
  - `lint` `["pnpm","run","lint"]` LIGHT
  - `typecheck` `["pnpm","run","typecheck"]` LIGHT
  - `test` `["pnpm","run","test"]` HEAVY
  - `e2e` `["pnpm","exec","playwright","test"]` HEAVY
  - Every `working_folder` is ".".
- `commands_of("npm")`:
  - `install` `["npm","install"]` HEAVY
  - `format` `["npx","prettier","--write","."]` LIGHT
  - `lint` `["npm","run","lint"]` LIGHT
  - `typecheck` `["npm","run","typecheck"]` LIGHT
  - `test` `["npm","run","test"]` HEAVY
  - `e2e` `["npx","playwright","test"]` HEAVY
- Any other name (exact match, no stripping) is logged at ERROR, then `SELanguagePackToolchainUnknownError("typescript", f"Unknown toolchain {toolchain!r}.", "Use one of the toolchains default, npm and jest.")` is raised.
- `checks_of(paths)`: each path has `\\` replaced by `/`. A path counts when no segment of it is `node_modules` and either its lower-cased name ends with one of `EXTENSIONS`, or its base name matches one of `CONFIG_PATTERNS` (`fnmatch.fnmatchcase`). When at least one path counts, the result is `[lint, typecheck, test]`, equal to those of `commands_of("default")`. Otherwise it is `[]`.
- `hooks_of(path)`: the path has `\\` replaced by `/`. When its lower-cased name ends with one of `EXTENSIONS`, the result is `[ToolchainCommand(name="format", arguments=["pnpm","exec","prettier","--write",path]), ToolchainCommand(name="lint", arguments=["pnpm","exec","eslint",path])]`, both LIGHT with `working_folder` ".". Otherwise it is `[]`.
- `steps_of(config)`, independent of the config's content, in this order. Each is a `CiStep` with `tool_versions={"node": "22", "pnpm": "10"}` and `working_folder="."`:
  - `install` `["pnpm","install"]`
  - `lint` `["pnpm","run","lint"]`
  - `typecheck` `["pnpm","run","typecheck"]`
  - `test` `["pnpm","run","test"]`
  - `build` `["pnpm","run","build"]`
  - `playwright-browsers` `["pnpm","exec","playwright","install","--with-deps","chromium"]`
  - `e2e` `["pnpm","exec","playwright","test"]`
- Every method is a pure function of its inputs: two calls give equal lists.
~~~~

### <a id="k08"></a>K08: TypeScript skeleton and its templates: Vite, ESLint, Prettier, Vitest or Jest, Playwright

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/packs/typescript/skeletons/__init__.py`
- `src/hscaffold/packs/typescript/skeletons/skeleton.py`
- `src/hscaffold/packs/typescript/templates/common/index.html.tpl`
- `src/hscaffold/packs/typescript/templates/common/gitignore.tpl`
- `src/hscaffold/packs/typescript/templates/common/prettierrc.json.tpl`
- `src/hscaffold/packs/typescript/templates/common/prettierignore.tpl`
- `src/hscaffold/packs/typescript/templates/common/eslint.config.js.tpl`
- `src/hscaffold/packs/typescript/templates/common/tsconfig.json.tpl`
- `src/hscaffold/packs/typescript/templates/common/vite.config.ts.tpl`
- `src/hscaffold/packs/typescript/templates/common/playwright.config.ts.tpl`
- `src/hscaffold/packs/typescript/templates/common/src/main.ts.tpl`
- `src/hscaffold/packs/typescript/templates/common/src/greeting.ts.tpl`
- `src/hscaffold/packs/typescript/templates/common/e2e/app.spec.ts.tpl`
- `src/hscaffold/packs/typescript/templates/vitest/package.json.tpl`
- `src/hscaffold/packs/typescript/templates/vitest/vitest.config.ts.tpl`
- `src/hscaffold/packs/typescript/templates/vitest/src/greeting.test.ts.tpl`
- `src/hscaffold/packs/typescript/templates/jest/package.json.tpl`
- `src/hscaffold/packs/typescript/templates/jest/jest.config.cjs.tpl`
- `src/hscaffold/packs/typescript/templates/jest/src/greeting.test.ts.tpl`

**Done when:** `uv run pytest tests/packs/typescript/skeletons -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/packs/typescript/skeletons`, `uv run ruff format --check src/hscaffold/packs/typescript/skeletons` and `uv run mypy src/hscaffold/packs/typescript/skeletons` pass. The three rendered projects pass install, Prettier check, lint, typecheck, test and build, and the Playwright test where Chromium could be installed, as the worker reports.

**Brief:**

~~~~text
Write `TypeScriptSkeleton` in `src/hscaffold/packs/typescript/skeletons/skeleton.py`, with an empty `skeletons/__init__.py`, and the 17 templates listed in the files, so that the tests of K02 (`tests/packs/typescript/skeletons/test_skeleton.py`) pass. Read those tests first.

Specifications:
- REQ-T02-03, criteria 1, 2 and 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).
- REQ-T02-05, criterion 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).
- I-T02-01, `skeleton` and Implementations (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
- The repository layout (docs/specs/03-technical/repository-layout.md).

The project the templates make:
- It is a vanilla TypeScript Vite application, not Vue. The renderer reads `{{ lower.case.path }}` as a placeholder, so no template may hold `{{` but `{{ project.name }}`, which goes in `index.html`'s `<title>` only.
- `src/greeting.ts` exports a pure `greeting(name: string): string`. `src/main.ts` renders a heading from it into `#app`.
- `src/greeting.test.ts` tests `greeting`: with `import { describe, expect, it } from "vitest"` for Vitest, and with Jest's globals (`@types/jest`) through `ts-jest` for Jest.
- `e2e/app.spec.ts` is a Playwright test that opens `/` and sees that heading.
- `playwright.config.ts`, shared by the three toolchains so it names no package manager, has `testDir: "e2e"`, uses Chromium only, and starts `vite preview` on a fixed port (for example `npx vite preview --port 4173 --strictPort`) against the built `dist/`.
- Vitest includes only `src/**/*.test.ts`, and Jest ignores `e2e/`, so that the unit runner never picks up the Playwright test.
- ESLint is a flat `eslint.config.js` with `@eslint/js` and `typescript-eslint` recommended rules. It ignores `dist`, `coverage`, `playwright-report` and `test-results`.
- `.prettierrc.json`, `.prettierignore` and `.gitignore` (`node_modules`, `dist`, `playwright-report`, `test-results`, `coverage`).
- `tsconfig.json` is strict, and `typecheck` is `tsc --noEmit`, which passes on every file.
- `package.json` is `"private": true` and `"type": "module"`, with the scripts `dev`, `build` (`tsc --noEmit && vite build`), `preview`, `lint` (`eslint .`), `typecheck`, `test` (`vitest run`, or `jest`) and `format` (`prettier --write .`). Its `devDependencies` are pinned to exact versions that you check pass together. Allow pnpm 10 to run the build scripts it needs (for example `"pnpm": {"onlyBuiltDependencies": ["esbuild"]}`).
- Every generated file is already Prettier-formatted, so `prettier --check .` passes on it.
- The template files carry `.tpl` so that no tool of this repository reads them, and `.gitignore` is `common/gitignore.tpl` so that git does not apply it here.

Check it for real:
- Render the `default`, `npm` and `jest` skeletons into a scratch folder outside the repository, with a short script that uses `TypeScriptSkeleton`, `TemplateRenderer` and `Template`, and the config of the brief of K02.
- In each, run `<pm> install`, `<pm> exec prettier --check .`, `<pm> run lint`, `<pm> run typecheck`, `<pm> run test` and `<pm> run build`, with pnpm for `default` and `jest` and npm for `npm`.
- Where you can install Chromium, also run `<exec> playwright install chromium` and `<exec> playwright test`.
- Report the versions you pinned, and the outcome of each command for each toolchain. Delete the scratch folders afterwards (TKT-27).

Rules (`AGENT.md`):
- One class, with `ClassVar` constants listed under `Attributes:`, banners and Google docstrings.
- Log lazily, at ERROR before each `raise`. Use `typing` generics and the import groups.
- Never import another pack.

Interface (the tests and the code meet on it): Module `hscaffold.packs.typescript.skeletons.skeleton` (file `src/hscaffold/packs/typescript/skeletons/skeleton.py`, beside an empty `skeletons/__init__.py`). Its templates are in `src/hscaffold/packs/typescript/templates/`.

```python
class TypeScriptSkeleton:  # plain class, no base
    PACK_ID: ClassVar[str] = "typescript"
    TEMPLATES_FOLDER: ClassVar[str] = "templates"
    COMMON_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = (  # (template name, target path), in this order
        ("common/index.html.tpl", "index.html"),
        ("common/gitignore.tpl", ".gitignore"),
        ("common/prettierrc.json.tpl", ".prettierrc.json"),
        ("common/prettierignore.tpl", ".prettierignore"),
        ("common/eslint.config.js.tpl", "eslint.config.js"),
        ("common/tsconfig.json.tpl", "tsconfig.json"),
        ("common/vite.config.ts.tpl", "vite.config.ts"),
        ("common/playwright.config.ts.tpl", "playwright.config.ts"),
        ("common/src/main.ts.tpl", "src/main.ts"),
        ("common/src/greeting.ts.tpl", "src/greeting.ts"),
        ("common/e2e/app.spec.ts.tpl", "e2e/app.spec.ts"),
    )
    RUNNER_FILES: ClassVar[Dict[str, Tuple[Tuple[str, str], ...]]] = {
        "vitest": (("vitest/package.json.tpl", "package.json"), ("vitest/vitest.config.ts.tpl", "vitest.config.ts"), ("vitest/src/greeting.test.ts.tpl", "src/greeting.test.ts")),
        "jest": (("jest/package.json.tpl", "package.json"), ("jest/jest.config.cjs.tpl", "jest.config.cjs"), ("jest/src/greeting.test.ts.tpl", "src/greeting.test.ts")),
    }
    TEST_RUNNERS: ClassVar[Dict[str, str]] = {"default": "vitest", "npm": "vitest", "jest": "jest"}

    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)
    def template_root(self) -> Path: ...  # Path(__file__).resolve().parent.parent / "templates"
    def files_of(self, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...
```

Behaviour of `files_of`:
- A `toolchain` that is not a key of `TEST_RUNNERS` is logged at ERROR, then `SELanguagePackToolchainUnknownError("typescript", f"Unknown toolchain {toolchain!r}.", "Use one of the toolchains default, npm and jest.")` is raised.
- Each folder is stripped and its trailing `/` removed. It is refused with an ERROR log, then `SELanguagePackTargetOutsideError("typescript", <cause naming the folder with !r>, <action>)`, when it is empty, absolute (it starts with `/` or a drive letter such as `C:`), holds a `\\`, or has a `..` segment. `.` is the project root.
- For each folder in the given order, a repeated folder taken once: the files of `COMMON_FILES`, then those of `RUNNER_FILES[TEST_RUNNERS[toolchain]]`. Each is `SkeletonFile(target_path=target if folder == "." else f"{folder}/{target}", template=<template name>)`, its `kind` the default `ManagedFileKind.SKELETON`.
- No folder gives `[]`. The method reads and writes no file, and two calls give equal lists.

Templates: each template name above is a file under `template_root()`, rendered by `hscaffold.managed.templates.template.TemplateRenderer(templates: Sequence[Template]).render(template_id: str, config: HarnessConfig) -> RenderedFile` (`.text`). `Template(id: str, version: str, path: Path)` comes from `hscaffold.models.managed.templates.template`. Placeholders are `{{ dotted.path }}` of `harness.yaml`. The only one the templates use is `{{ project.name }}`, in the `<title>` of `index.html`. Every rendered `package.json` is JSON with `"private": true` and the scripts `lint`, `typecheck`, `test` and `build`. Its `test` script runs `vitest run` for the `vitest` runner and `jest` for the `jest` runner.

Models and errors (T2.01): `SkeletonFile(target_path: str, template: str, kind: ManagedFileKind = SKELETON)` from `hscaffold.models.language_packs.skeleton_files.skeleton_file`. `ManagedFileKind` comes from `hscaffold.models.managed.enums`. `SELanguagePackTargetOutsideError` and `SELanguagePackToolchainUnknownError(pack_id: str, cause: str, action: str)` come from `hscaffold.models.language_packs.exceptions`.
~~~~

### <a id="k09"></a>K09: TypeScript settings readers: ESLint, Prettier and tsconfig become rules with file and line

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/packs/typescript/settings/__init__.py`
- `src/hscaffold/packs/typescript/settings/setting_reader.py`
- `src/hscaffold/packs/typescript/settings/setting_eslint.py`
- `src/hscaffold/packs/typescript/settings/setting_prettier.py`
- `src/hscaffold/packs/typescript/settings/setting_tsconfig.py`

**Done when:** `uv run pytest tests/packs/typescript/settings -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/packs/typescript/settings`, `uv run ruff format --check src/hscaffold/packs/typescript/settings` and `uv run mypy src/hscaffold/packs/typescript/settings` pass.

**Brief:**

~~~~text
Write the abstract `SettingReader` and its three readers in `src/hscaffold/packs/typescript/settings/`, with an empty `__init__.py`, one class per file, exactly as the interface pins them, so that the tests of K03 (`tests/packs/typescript/settings/`) pass. Read those tests first.

Specifications:
- REQ-T02-03, criterion 4 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).
- I-T02-01, `read_settings` and Errors (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): an unparsable file is an error that names the file and the line, and the pack never prints.

Notes:
- Put what the three readers share (reading the lines with `encoding="utf-8-sig"` and `splitlines()`, the relative or base name of the file, and building the unreadable error after its ERROR log) in private helpers of the base. Its two abstract methods carry no body but their docstring.
- The ESLint flat config is JavaScript. Do not evaluate it: scan it with a small tokenizer that skips comments and strings, tracks `{` `[` `(`, finds every `rules` key followed by `:` and `{`, and reads that object's entries. An unbalanced bracket or an unterminated string or comment is the unreadable error, at the line where it is detected.
- For tsconfig, remove the comments and trailing commas outside strings and keep every newline, so that `json.loads` reports the right `lineno`.
- For Prettier, use `yaml.safe_load` and the `problem_mark` of a `yaml.YAMLError`.
- Never log a setting's value, only its key and the file (`AGENT.md`, Logging).
- Follow `AGENT.md`: banners, Google docstrings with `Raises:`, `ClassVar` constants under `Attributes:`, `typing` generics with no `|`, import groups, `error` for a caught exception, and `raise ... from error`.

Interface (the tests and the code meet on it): Package `hscaffold.packs.typescript.settings` (empty `src/hscaffold/packs/typescript/settings/__init__.py`).

```python
# hscaffold.packs.typescript.settings.setting_reader
class SettingReader(ABC):
    PACK_ID: ClassVar[str] = "typescript"
    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)
    @abstractmethod
    def accepts(self, name: str) -> bool: ...  # name: a file's base name
    @abstractmethod
    def settings_of(self, file: Path) -> List[PackSetting]: ...  # raises SELanguagePackSettingsUnreadableError

# hscaffold.packs.typescript.settings.setting_eslint
class EslintSettingReader(SettingReader):
    COMMAND: ClassVar[str] = "pnpm run lint"

# hscaffold.packs.typescript.settings.setting_prettier
class PrettierSettingReader(SettingReader):
    COMMAND: ClassVar[str] = "pnpm exec prettier --check ."
    NAMES: ClassVar[Tuple[str, ...]] = (".prettierrc", ".prettierrc.json", ".prettierrc.yaml", ".prettierrc.yml")

# hscaffold.packs.typescript.settings.setting_tsconfig
class TsconfigSettingReader(SettingReader):
    COMMAND: ClassVar[str] = "pnpm run typecheck"
```

Common behaviour of `settings_of(file)`:
- It reads the file as UTF-8, a byte-order mark accepted. Lines are 1-based, and `\r\n` and `\n` give the same numbers.
- `PackSetting(statement, file, line, command)` (from `hscaffold.models.language_packs.settings.setting`) has `file = file.as_posix()` for a relative path and `file.name` for an absolute one. `command` is the reader's `COMMAND`.
- Settings come in the order they appear in the file.
- A file that cannot be parsed or read is logged at ERROR, then `SELanguagePackSettingsUnreadableError("typescript", cause, action)` is raised (from `hscaffold.models.language_packs.exceptions`). Its `cause` holds the file's name and `line <n>`, the 1-based line of the problem (1 for an unreadable file).

`EslintSettingReader`:
- `accepts(name)` is `fnmatch.fnmatchcase(name, "eslint.config.*")`.
- `settings_of`: every entry of every `rules: { ... }` object. The key is quoted with `'` or `"` or bare, and may hold letters, digits, `@`, `/` and `-`. The value is a severity: `"warn"`, `"error"`, `1` or `2`, or an array whose first item is one of them. `"off"` and `0` give no setting.
- The statement is `f"ESLint rule {rule} is set to {severity}."`, where severity is `warn` or `error` (1 is warn, 2 is error). The line is the key's line.
- `//` and `/* */` comments, and the text of strings, are ignored when matching.
- An unbalanced `{`, `[` or `(`, or an unterminated string or block comment, is unreadable. The line is that of the unclosed opener, or of the stray closer.

`PrettierSettingReader`:
- `accepts(name)` is `name in NAMES`.
- `settings_of` parses with `yaml.safe_load` (JSON is YAML). An empty file gives `[]`. A top level that is not a mapping is unreadable at line 1. A parse error is unreadable at `problem_mark.line + 1`.
- Each top-level key but `overrides` and `$schema` gives `f"Prettier option {key} is {json.dumps(value)}."`. The line is the first line where the key appears as a mapping key.

`TsconfigSettingReader`:
- `accepts(name)` is `name == "tsconfig.json" or fnmatch.fnmatchcase(name, "tsconfig.*.json")`.
- `settings_of` parses JSON with comments (`//`, `/* */`) and trailing commas, both removed outside strings and keeping the lines, then `json.loads`. A `JSONDecodeError` is unreadable at its `lineno`.
- Each key of `compilerOptions` gives `f"TypeScript compiler option {key} is {json.dumps(value)}."`. The line is the line of that key inside `compilerOptions`. No `compilerOptions` gives `[]`.
~~~~

### <a id="k10"></a>K10: TypeScript code item scanner: classes, functions, routes and gaps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/packs/typescript/code_items/__init__.py`
- `src/hscaffold/packs/typescript/code_items/code_item_scanner.py`

**Done when:** `uv run pytest tests/packs/typescript/code_items -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/packs/typescript/code_items`, `uv run ruff format --check src/hscaffold/packs/typescript/code_items` and `uv run mypy src/hscaffold/packs/typescript/code_items` pass.

**Brief:**

~~~~text
Write `TypeScriptCodeItemScanner` in `src/hscaffold/packs/typescript/code_items/code_item_scanner.py`, with an empty `code_items/__init__.py`, exactly as the interface pins it, so that the tests of K04 (`tests/packs/typescript/code_items/test_code_item_scanner.py`) pass. Read those tests first.

Specifications:
- I-T02-01, `scan` (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the code items found (classes, functions, routes) for the retro-spec coverage, and a file it cannot parse reported as a gap, never a failure.
- REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md).

Notes:
- Use no parser library (the engine's dependencies stay `typer`, `pydantic`, `pyyaml` and `rich`). Write a small single-pass tokenizer that blanks comments and the contents of string and template literals, keeping every newline, and tracks the bracket depth and the line of each opener.
- Match the declarations on the blanked text with compiled patterns held as `ClassVar`s. Report only declarations at class-body depth 0, so that methods are left out.
- For `.vue`, cut out the `<script ...>` blocks and keep the line offset.
- Log at DEBUG the decisions, at INFO the count found, and at WARNING a gap. Follow `AGENT.md`: banners, Google docstrings, `typing` generics with no `|`, import groups, and no module-level code.

Interface (the tests and the code meet on it): Module `hscaffold.packs.typescript.code_items.code_item_scanner` (file `src/hscaffold/packs/typescript/code_items/code_item_scanner.py`, beside an empty `code_items/__init__.py`).

```python
class TypeScriptCodeItemScanner:  # plain class, no base
    EXTENSIONS: ClassVar[Tuple[str, ...]] = (".ts", ".tsx", ".mts", ".cts", ".vue")
    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)
    def items_of(self, path: str, source: str) -> List[CodeItem]: ...
```

`CodeItem(kind: CodeItemKind, name: str, file: str, line: int)` comes from `hscaffold.models.language_packs.code_items.code_item`. `CodeItemKind.CLASS`, `FUNCTION`, `GAP` and `ROUTE` come from `hscaffold.models.language_packs.enums`.

Behaviour of `items_of`:
- `file` is the path with `\\` replaced by `/`. Lines are 1-based, and `\r\n` and `\n` give the same numbers.
- A path whose lower-cased name does not end with one of `EXTENSIONS` gives `[]`.
- In a `.vue` file only the text of its `<script ...>` blocks is scanned, with the line numbers of the whole file. A `.vue` with no script gives `[]`.
- `//` and `/* */` comments, and the text of `'`, `"` and backtick literals, are ignored.
- `class Name`, with an optional `export`, `default` or `abstract`, gives `CLASS` `Name`.
- `function name` (optional `export`, `default`, `async`, and the generator `*`) gives `FUNCTION` `name`.
- `const|let|var name = (async )?(...) =>` or `= (async )?function` gives `FUNCTION` `name`.
- Methods inside a class body are not reported.
- In a file whose path has a `router` segment or whose name starts with `router`, an object entry `path: '<route>'` (with `'`, `"` or a backtick with no `${`) gives `ROUTE` named `<route>`.
- Items are sorted by line, then by their place in the line.
- An unbalanced `{`, `(` or `[`, a stray closer, or an unterminated string or block comment gives exactly `[CodeItem(kind=CodeItemKind.GAP, name=<one sentence naming the problem>, file=file, line=<line where detected>)]`. It is logged at WARNING and never raised.
- The method is a pure function: two calls give equal lists.
~~~~

### <a id="k11"></a>K11: The TypeScriptPack facade and its entry point

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/packs/typescript/typescript_pack.py`
- `pyproject.toml`
- `uv.lock`

**Done when:** `uv sync` succeeds. `uv run pytest tests/packs tests/contracts/language_packs tests/registry tests/packaging -n 2` passes, with the generated-project command test skipped. `HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/packs/typescript/generated_projects -n 2` passes on a machine with Node 22, pnpm 10 and npm. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/packs/typescript tests/packs/typescript`, `uv run ruff format --check src/hscaffold/packs/typescript` and `uv run mypy src/hscaffold/packs/typescript tests/packs/typescript` pass.

**Brief:**

~~~~text
Write `TypeScriptPack` in `src/hscaffold/packs/typescript/typescript_pack.py`, exactly as the interface pins it. It implements the twelve operations of `LanguagePack` (`src/hscaffold/packs/language_pack.py`, T2.01) by delegating to the helpers built by K07 to K10: read their code first. Then register it in `pyproject.toml` with a new table, keeping every other line:

```toml
[project.entry-points."hscaffold.language_packs"]
typescript = "hscaffold.packs.typescript.typescript_pack:TypeScriptPack"
```

Then run `uv lock` and `uv sync`, so that `uv.lock` stays in step and the editable install exposes the entry point to the registry and to the contract suite of `tests/contracts/language_packs/`.

Specifications:
- REQ-T02-03 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).
- REQ-T02-05 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).
- REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md) and D3 (docs/specs/06-decisions/product/d3-language-packs.md).
- I-T02-01, all sections (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
- The repository layout (docs/specs/03-technical/repository-layout.md): a pack imports the engine's interfaces, never another pack.

Rules (`AGENT.md`):
- Store the logger after `super().__init__()`, and never pass a logger to the helpers or to the base.
- `RULES` and `INSTRUCTIONS` are `ClassVar` data. Write the instruction lines in plain British English, with no em dash.
- `recognise` reads `package.json` with `encoding="utf-8"`, and catches `OSError` and `json.JSONDecodeError` as `error`, at WARNING.
- Banners, Google docstrings (`Args:`, `Returns:`, `Raises:`), lazy logs, `typing` generics with no `|`, and import groups.

Interface (the tests and the code meet on it): Module `hscaffold.packs.typescript.typescript_pack` (file `src/hscaffold/packs/typescript/typescript_pack.py`), registered in `pyproject.toml` under `[project.entry-points."hscaffold.language_packs"]` as `typescript = "hscaffold.packs.typescript.typescript_pack:TypeScriptPack"`.

```python
class TypeScriptPack(LanguagePack):  # LanguagePack from hscaffold.packs.language_pack: INTERFACE_VERSION "1", OPERATIONS, COMMAND_NAMES, CONTRACT
    ID: ClassVar[str] = "typescript"
    NAME: ClassVar[str] = "TypeScript"
    MARKER: ClassVar[str] = "package.json"
    LOCK_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = (("pnpm-lock.yaml", "pnpm"), ("package-lock.json", "npm"), ("yarn.lock", "yarn"), ("bun.lock", "bun"), ("bun.lockb", "bun"))
    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = ("eslint.config.*", ".prettierrc", ".prettierrc.json", ".prettierrc.yaml", ".prettierrc.yml", "tsconfig.json", "tsconfig.*.json")
    RULES: ClassVar[Tuple[PackRule, ...]] = (
        PackRule(name="typescript-strict", statement="TypeScript compiles in strict mode with no type error.", enforcers=["pnpm run typecheck"]),
        PackRule(name="eslint-clean", statement="ESLint reports no error.", enforcers=["pnpm run lint"]),
        PackRule(name="prettier-formatted", statement="Every file is formatted by Prettier.", enforcers=["pnpm exec prettier --check ."]),
        PackRule(name="unit-tests-pass", statement="The unit tests pass.", enforcers=["pnpm run test"]),
        PackRule(name="e2e-tests-pass", statement="The Playwright end-to-end tests pass.", enforcers=["pnpm exec playwright test"]),
    )
    INSTRUCTIONS: ClassVar[Dict[str, Tuple[str, ...]]]  # keys exactly "planner", "worker", "reviewer", each non-empty; the "worker" lines name `pnpm run lint`, `pnpm run typecheck` and `pnpm run test`

    def __init__(self, logger: Optional[Logger] = None) -> None: ...
    def describe(self) -> PackDescription: ...
    def recognise(self, folder: Path) -> Optional[PackRecognition]: ...
    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: ...
    def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...
    def templates_folder(self) -> Path: ...
    def commands(self, toolchain: str) -> List[ToolchainCommand]: ...
    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...
    def hook_commands(self, path: str) -> List[ToolchainCommand]: ...
    def ci_steps(self, config: HarnessConfig) -> List[CiStep]: ...
    def config_files(self) -> List[str]: ...
    def read_settings(self, file: Path) -> List[PackSetting]: ...
    def rules(self) -> List[PackRule]: ...
    def agent_instructions(self, kind: str) -> List[str]: ...
    def scan(self, path: str, source: str) -> List[CodeItem]: ...
```

Behaviour:
- `__init__` calls `super().__init__()` with no argument, then sets `self.logger = logger if logger else getLogger(__name__)`. It builds `TypeScriptToolchain()`, `TypeScriptSkeleton()`, `[EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]` and `TypeScriptCodeItemScanner()`, never passing a logger. `TypeScriptPack()` takes no required argument.
- `describe()` is `PackDescription(id="typescript", name="TypeScript", extensions=[".ts", ".tsx", ".mts", ".cts", ".vue"], interface_version=self.INTERFACE_VERSION, toolchains=["default", "npm", "jest"])`.
- `recognise(folder)`:
  - A folder that is not a directory gives `None`.
  - When `folder/package.json` is a file, the folders are `["."]`. Otherwise they are the names, sorted, of the direct sub-folders that hold a `package.json`, skipping `node_modules` and names starting with `.`. None gives `None`.
  - The package manager is the first of `LOCK_FILES` found in `folder`, then in each owned folder in order. Failing that, it is the part before `@` of the `packageManager` field of the first owned `package.json`, an unreadable one ignored. Failing that, it is `None`.
  - The result is `PackRecognition(folders=..., package_manager=...)`. Nothing is written.
- `skeleton(config, folders)` is `toolchain_skeleton(config, folders, "default")`.
- `toolchain_skeleton(config, folders, toolchain)` is `TypeScriptSkeleton.files_of(folders, toolchain)`. It raises `SELanguagePackToolchainUnknownError` and `SELanguagePackTargetOutsideError` (pack_id `typescript`).
- `templates_folder()` is `TypeScriptSkeleton.template_root()`, that is `src/hscaffold/packs/typescript/templates`.
- `commands`, `checks`, `hook_commands` and `ci_steps` are `TypeScriptToolchain.commands_of`, `checks_of`, `hooks_of` and `steps_of`:
  - `default` and `jest`: install `["pnpm","install"]` HEAVY, format `["pnpm","exec","prettier","--write","."]`, lint `["pnpm","run","lint"]`, typecheck `["pnpm","run","typecheck"]`, test `["pnpm","run","test"]` HEAVY, e2e `["pnpm","exec","playwright","test"]` HEAVY.
  - `npm`: `["npm","install"]`, `["npx","prettier","--write","."]`, `["npm","run","lint"]`, `["npm","run","typecheck"]`, `["npm","run","test"]`, `["npx","playwright","test"]`.
  - Every `working_folder` is ".". An undeclared toolchain raises `SELanguagePackToolchainUnknownError`.
  - Hooks of a `.ts`, `.tsx`, `.mts`, `.cts` or `.vue` file are `format` `["pnpm","exec","prettier","--write",path]` and `lint` `["pnpm","exec","eslint",path]`. Any other file gives `[]`.
  - Checks give `[lint, typecheck, test]` of `default` when a changed path is such a file or a tool configuration. Otherwise they give `[]`.
  - CI steps are install, lint, typecheck, test, build, playwright-browsers and e2e, each with `tool_versions={"node": "22", "pnpm": "10"}`.
- `config_files()` is `list(CONFIG_PATTERNS)`.
- `read_settings(file)` uses the first reader whose `accepts(file.name)` is true, through its `settings_of(file)`. No reader gives `[]`. It raises `SELanguagePackSettingsUnreadableError`.
- `rules()` is `list(RULES)`.
- `agent_instructions(kind)` is `list(INSTRUCTIONS.get(kind, ()))`.
- `scan(path, source)` is `TypeScriptCodeItemScanner.items_of(path, source)`.
- Every operation is a pure function of its inputs and the files it reads: two calls give equal answers.

The helpers it is built on, in the pack's own sub-packages:
- `hscaffold.packs.typescript.toolchains.toolchain.TypeScriptToolchain`: `names()`, `commands_of(toolchain: str)`, `checks_of(changed_paths: Sequence[str])`, `hooks_of(path: str)` and `steps_of(config: HarnessConfig)`.
- `hscaffold.packs.typescript.skeletons.skeleton.TypeScriptSkeleton`: `template_root() -> Path` and `files_of(folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`.
- `hscaffold.packs.typescript.settings.setting_reader.SettingReader`, with `accepts(name: str) -> bool` and `settings_of(file: Path) -> List[PackSetting]`. Its subclasses are `setting_eslint.EslintSettingReader`, `setting_prettier.PrettierSettingReader` and `setting_tsconfig.TsconfigSettingReader`.
- `hscaffold.packs.typescript.code_items.code_item_scanner.TypeScriptCodeItemScanner.items_of(path: str, source: str) -> List[CodeItem]`.

Models and errors (T2.01): `PackDescription`, `PackRecognition(folders: List[str], package_manager: Optional[str])`, `SkeletonFile`, `ToolchainCommand`, `CiStep`, `PackSetting`, `PackRule(name, statement, enforcers)` and `CodeItem`, from `hscaffold.models.language_packs.<descriptions.description|recognitions.recognition|skeleton_files.skeleton_file|toolchain_commands.toolchain_command|ci_steps.ci_step|settings.setting|rules.rule|code_items.code_item>`. The errors `SELanguagePackToolchainUnknownError`, `SELanguagePackTargetOutsideError` and `SELanguagePackSettingsUnreadableError` take `(pack_id, cause, action)` and come from `hscaffold.models.language_packs.exceptions`. `HarnessConfig` comes from `hscaffold.models.config.harness_config.harness_config`.
~~~~

### <a id="k12"></a>K12: CI job that runs the generated TypeScript projects on Windows, macOS and Linux

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K08](#k08) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `.github/workflows/ci.yml`
- `tests/ci/workflows/test_ci_workflow.py`

**Done when:** `python3 -c "import yaml,sys; d=yaml.safe_load(open('.github/workflows/ci.yml',encoding='utf-8')); j=d['jobs']['typescript-pack']; assert j['env']['HSCAFFOLD_NODE_PROJECTS']=='1'; assert j['strategy']['matrix']['os']==['ubuntu-latest','macos-latest','windows-latest']"` exits 0, and `uv run pytest tests/packaging/freeze -n 2` passes.

**Brief:**

Add a job `typescript-pack` to `.github/workflows/ci.yml`, leaving the other jobs unchanged. It runs the generated-project tests of K06 on the three systems with Node, pnpm and Chromium, so that ticket criterion 2 is judged by CI.

Specifications:
- NFR-PLAT-09 (docs/specs/05-non-functional/platforms.md): CI runs the tests on Windows, macOS and Linux, and a red job blocks the merge.
- REQ-T02-03, criterion 2 and Tests (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md): browsers for Playwright are installed by the CI job.

The job:
- `name: TypeScript pack · ${{ matrix.os }}`, `runs-on: ${{ matrix.os }}`, `timeout-minutes: 40`, and `strategy.fail-fast: false` with the matrix `os: [ubuntu-latest, macos-latest, windows-latest]`.
- `env: HSCAFFOLD_NODE_PROJECTS: "1"`.
- Steps:
  1. `actions/checkout@v5`.
  2. `astral-sh/setup-uv@v6` with `python-version: "3.11"` and `enable-cache: true`.
  3. `pnpm/action-setup@v4` with `version: 10`.
  4. `actions/setup-node@v4` with `node-version: 22`.
  5. `uv sync --locked`.
  6. On `ubuntu-latest` only (`if: runner.os == 'Linux'`), the system libraries of Chromium: `npx --yes playwright@<the exact @playwright/test version pinned in src/hscaffold/packs/typescript/templates/vitest/package.json.tpl> install-deps chromium`.
  7. `uv run pytest tests/packs/typescript -n 2`.
- Keep the file's style: two-space YAML, the comment header updated with one line that says what the new job does (T2.03).
- The `checks` job leaves `HSCAFFOLD_NODE_PROJECTS` unset, so the command runs are skipped there and run here only.

### <a id="k13"></a>K13: README of the TypeScript pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/packs/typescript/README.md`
- `src/hscaffold/packs/typescript/.graphify/graph.svg`
- `src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/packs/typescript` prints nothing.

**Brief:**

Rewrite `src/hscaffold/packs/typescript/README.md`, now a stub, to the shape of the root README, following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/packs/typescript`. If graphify is missing, write `> No code graph: <why>` as the skill says.

Say:
- What the pack is: the TypeScript language pack of I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and REQ-T02-03 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md), registered as the entry point `typescript` of `hscaffold.language_packs` (REQ-T02-01, docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md).
- Its three toolchains: `default` (pnpm, Vitest), `npm` and `jest`, with a table of their commands and the end-to-end command listed apart (REQ-T02-05, docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md; D39, docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md). Mark the Proposed items as such.
- How it works, folder by folder: `typescript_pack.py`, `toolchains/`, `skeletons/` and `templates/` (`common/`, `vitest/`, `jest/`), `settings/` and `code_items/`.
- A Mermaid diagram of the facade and its helpers.
- The generated project and how to run its tests (`HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/packs/typescript/generated_projects -n 2`).
- The Node 22 and pnpm 10 versions its CI steps state.

Read the code first and state only what it does. Write plain British English with no em dash, and every link relative to the README. Do not touch the container READMEs `src/hscaffold/packs/README.md` and `src/hscaffold/README.md`: `ticket_tree.py integrate` redraws them.

### <a id="k14"></a>K14: README of the CI workflows: the TypeScript pack job

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `.github/workflows/README.md`
- `.github/workflows/.graphify/graph.svg`
- `.github/workflows/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` prints nothing.

**Brief:**

Update `.github/workflows/README.md` for the new `typescript-pack` job of `ci.yml`, following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Keep everything else.

Say:
- What the job runs: `tests/packs/typescript` with `HSCAFFOLD_NODE_PROJECTS=1`, on Windows, macOS and Linux, with Node 22 and pnpm 10, and the Chromium system libraries installed on Linux.
- Why the job exists: NFR-PLAT-09 (docs/specs/05-non-functional/platforms.md), and REQ-T02-03, criterion 2 and Tests (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).
- Why the `checks` job skips those command runs.

Add the job to the README's Mermaid diagram, and redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder .github/workflows`. If graphify is missing, write `> No code graph: <why>`. Read `ci.yml` first and state only what it does. Write plain British English with no em dash, and every link relative to the README.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the TypeScript toolchains: commands, checks, hooks and CI steps",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packs/typescript/toolchains/test_toolchain.py"
    ],
    "brief": "Write the tests of `TypeScriptToolchain` in `tests/packs/typescript/toolchains/test_toolchain.py`, one `TestTypeScriptToolchain` class (no `__init__.py` in `tests/`, sentence names, `pytest.mark.parametrize` for the cases of one behaviour, no mocks). Pin them on the interface below exactly. The module does not exist yet.\n\nSpecifications:\n- REQ-T02-03, criteria 3, 5 and 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md): the five commands of `default`, with the end-to-end command listed apart; Prettier on the edited `.ts` or `.vue` file only; CI steps that state a Node and a pnpm version.\n- REQ-T02-05, criteria 1 and 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md): the toolchains `default`, `npm` and `jest`, `default` first, each with its five commands.\n- I-T02-01, Operations `commands`, `checks`, `hook_commands` and `ci_steps` (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).\n\nCover:\n1. `names()` is `[\"default\", \"npm\", \"jest\"]`.\n2. For each toolchain, `commands_of` returns exactly the pinned list, in order, with names, arguments, `working_folder` \".\" and cost classes. The names hold every one of `LanguagePack.COMMAND_NAMES` plus `e2e`.\n3. An undeclared toolchain (`yarn`, `Default`, `\"\"`) raises `SELanguagePackToolchainUnknownError`. Its `pack_id` is `typescript`, and `str(error)` holds the refused name and the three declared names.\n4. `checks_of`: a changed `.ts`, `.tsx` or `.vue` path, `package.json`, `tsconfig.app.json` or `eslint.config.js` (also below a folder, also written with `\\\\`) gives lint, typecheck and test, equal to those of `commands_of(\"default\")`. `README.md`, a `.py` file, a `.ts` file under `node_modules/` and an empty list give `[]`.\n5. `hooks_of`: `src/app.ts` and `src/App.vue` give the format and lint commands that name that path only, in the pinned order. `src\\\\app.ts` is given back with `/`. `notes.txt`, `main.py` and `index.js` give `[]`.\n6. `steps_of(config)`: the seven pinned steps in order, each with `tool_versions == {\"node\": \"22\", \"pnpm\": \"10\"}`. Build the `HarnessConfig` with `HarnessConfig.model_validate({\"project\": {\"name\": \"demo\"}, \"languages\": [\"typescript\"], \"git\": {\"host\": \"github\"}, \"project-management\": {\"tool\": \"none\"}, \"ai-tools\": [{\"id\": \"claude-code\", \"scope\": \"project\"}]})`.\n7. Two calls of each method on the same input give equal answers.\n\nImports are absolute (`from hscaffold.packs.typescript.toolchains.toolchain import TypeScriptToolchain`). Assert the specific exception.\n\nInterface (the tests and the code meet on it): Module `hscaffold.packs.typescript.toolchains.toolchain` (file `src/hscaffold/packs/typescript/toolchains/toolchain.py`, beside an empty `src/hscaffold/packs/typescript/toolchains/__init__.py`).\n\n```python\nclass TypeScriptToolchain:  # plain class, no base\n    PACK_ID: ClassVar[str] = \"typescript\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\"default\", \"npm\", \"jest\")\n    EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\")\n    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = (\"package.json\", \"tsconfig.json\", \"tsconfig.*.json\", \"eslint.config.*\", \".prettierrc\", \".prettierrc.*\", \"prettier.config.*\", \"vite.config.*\", \"vitest.config.*\", \"jest.config.*\", \"playwright.config.*\")\n    NODE_VERSION: ClassVar[str] = \"22\"\n    PNPM_VERSION: ClassVar[str] = \"10\"\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    def names(self) -> List[str]: ...  # [\"default\", \"npm\", \"jest\"]\n    def commands_of(self, toolchain: str) -> List[ToolchainCommand]: ...  # raises SELanguagePackToolchainUnknownError\n    def checks_of(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...\n    def hooks_of(self, path: str) -> List[ToolchainCommand]: ...\n    def steps_of(self, config: HarnessConfig) -> List[CiStep]: ...\n```\n\nThe models and errors it uses (T2.01, unchanged):\n- `ToolchainCommand(name: str, arguments: List[str], working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT)` from `hscaffold.models.language_packs.toolchain_commands.toolchain_command`.\n- `CostClass.HEAVY` / `CostClass.LIGHT` from `hscaffold.models.language_packs.enums`.\n- `CiStep(name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\")` from `hscaffold.models.language_packs.ci_steps.ci_step`.\n- `HarnessConfig` from `hscaffold.models.config.harness_config.harness_config`.\n- `SELanguagePackToolchainUnknownError(pack_id: str, cause: str, action: str)` from `hscaffold.models.language_packs.exceptions`. It has the attribute `pack_id`, and `str(error) == cause + \"\\n\" + action`.\n\nExact behaviour:\n- `commands_of(\"default\")` and `commands_of(\"jest\")`, in this order:\n  - `install` `[\"pnpm\",\"install\"]` HEAVY\n  - `format` `[\"pnpm\",\"exec\",\"prettier\",\"--write\",\".\"]` LIGHT\n  - `lint` `[\"pnpm\",\"run\",\"lint\"]` LIGHT\n  - `typecheck` `[\"pnpm\",\"run\",\"typecheck\"]` LIGHT\n  - `test` `[\"pnpm\",\"run\",\"test\"]` HEAVY\n  - `e2e` `[\"pnpm\",\"exec\",\"playwright\",\"test\"]` HEAVY\n  - Every `working_folder` is \".\".\n- `commands_of(\"npm\")`:\n  - `install` `[\"npm\",\"install\"]` HEAVY\n  - `format` `[\"npx\",\"prettier\",\"--write\",\".\"]` LIGHT\n  - `lint` `[\"npm\",\"run\",\"lint\"]` LIGHT\n  - `typecheck` `[\"npm\",\"run\",\"typecheck\"]` LIGHT\n  - `test` `[\"npm\",\"run\",\"test\"]` HEAVY\n  - `e2e` `[\"npx\",\"playwright\",\"test\"]` HEAVY\n- Any other name (exact match, no stripping) is logged at ERROR, then `SELanguagePackToolchainUnknownError(\"typescript\", f\"Unknown toolchain {toolchain!r}.\", \"Use one of the toolchains default, npm and jest.\")` is raised.\n- `checks_of(paths)`: each path has `\\\\` replaced by `/`. A path counts when no segment of it is `node_modules` and either its lower-cased name ends with one of `EXTENSIONS`, or its base name matches one of `CONFIG_PATTERNS` (`fnmatch.fnmatchcase`). When at least one path counts, the result is `[lint, typecheck, test]`, equal to those of `commands_of(\"default\")`. Otherwise it is `[]`.\n- `hooks_of(path)`: the path has `\\\\` replaced by `/`. When its lower-cased name ends with one of `EXTENSIONS`, the result is `[ToolchainCommand(name=\"format\", arguments=[\"pnpm\",\"exec\",\"prettier\",\"--write\",path]), ToolchainCommand(name=\"lint\", arguments=[\"pnpm\",\"exec\",\"eslint\",path])]`, both LIGHT with `working_folder` \".\". Otherwise it is `[]`.\n- `steps_of(config)`, independent of the config's content, in this order. Each is a `CiStep` with `tool_versions={\"node\": \"22\", \"pnpm\": \"10\"}` and `working_folder=\".\"`:\n  - `install` `[\"pnpm\",\"install\"]`\n  - `lint` `[\"pnpm\",\"run\",\"lint\"]`\n  - `typecheck` `[\"pnpm\",\"run\",\"typecheck\"]`\n  - `test` `[\"pnpm\",\"run\",\"test\"]`\n  - `build` `[\"pnpm\",\"run\",\"build\"]`\n  - `playwright-browsers` `[\"pnpm\",\"exec\",\"playwright\",\"install\",\"--with-deps\",\"chromium\"]`\n  - `e2e` `[\"pnpm\",\"exec\",\"playwright\",\"test\"]`\n- Every method is a pure function of its inputs: two calls give equal lists.",
    "done_when": "`uv run pytest --collect-only -q tests/packs/typescript/toolchains/test_toolchain.py` fails only on the import of `hscaffold.packs.typescript.toolchains.toolchain`, which is not written yet, and the test-writer reports it. `uv run ruff check tests/packs/typescript/toolchains` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Module `hscaffold.packs.typescript.toolchains.toolchain` (file `src/hscaffold/packs/typescript/toolchains/toolchain.py`, beside an empty `src/hscaffold/packs/typescript/toolchains/__init__.py`).\n\n```python\nclass TypeScriptToolchain:  # plain class, no base\n    PACK_ID: ClassVar[str] = \"typescript\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\"default\", \"npm\", \"jest\")\n    EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\")\n    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = (\"package.json\", \"tsconfig.json\", \"tsconfig.*.json\", \"eslint.config.*\", \".prettierrc\", \".prettierrc.*\", \"prettier.config.*\", \"vite.config.*\", \"vitest.config.*\", \"jest.config.*\", \"playwright.config.*\")\n    NODE_VERSION: ClassVar[str] = \"22\"\n    PNPM_VERSION: ClassVar[str] = \"10\"\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    def names(self) -> List[str]: ...  # [\"default\", \"npm\", \"jest\"]\n    def commands_of(self, toolchain: str) -> List[ToolchainCommand]: ...  # raises SELanguagePackToolchainUnknownError\n    def checks_of(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...\n    def hooks_of(self, path: str) -> List[ToolchainCommand]: ...\n    def steps_of(self, config: HarnessConfig) -> List[CiStep]: ...\n```\n\nThe models and errors it uses (T2.01, unchanged):\n- `ToolchainCommand(name: str, arguments: List[str], working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT)` from `hscaffold.models.language_packs.toolchain_commands.toolchain_command`.\n- `CostClass.HEAVY` / `CostClass.LIGHT` from `hscaffold.models.language_packs.enums`.\n- `CiStep(name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\")` from `hscaffold.models.language_packs.ci_steps.ci_step`.\n- `HarnessConfig` from `hscaffold.models.config.harness_config.harness_config`.\n- `SELanguagePackToolchainUnknownError(pack_id: str, cause: str, action: str)` from `hscaffold.models.language_packs.exceptions`. It has the attribute `pack_id`, and `str(error) == cause + \"\\n\" + action`.\n\nExact behaviour:\n- `commands_of(\"default\")` and `commands_of(\"jest\")`, in this order:\n  - `install` `[\"pnpm\",\"install\"]` HEAVY\n  - `format` `[\"pnpm\",\"exec\",\"prettier\",\"--write\",\".\"]` LIGHT\n  - `lint` `[\"pnpm\",\"run\",\"lint\"]` LIGHT\n  - `typecheck` `[\"pnpm\",\"run\",\"typecheck\"]` LIGHT\n  - `test` `[\"pnpm\",\"run\",\"test\"]` HEAVY\n  - `e2e` `[\"pnpm\",\"exec\",\"playwright\",\"test\"]` HEAVY\n  - Every `working_folder` is \".\".\n- `commands_of(\"npm\")`:\n  - `install` `[\"npm\",\"install\"]` HEAVY\n  - `format` `[\"npx\",\"prettier\",\"--write\",\".\"]` LIGHT\n  - `lint` `[\"npm\",\"run\",\"lint\"]` LIGHT\n  - `typecheck` `[\"npm\",\"run\",\"typecheck\"]` LIGHT\n  - `test` `[\"npm\",\"run\",\"test\"]` HEAVY\n  - `e2e` `[\"npx\",\"playwright\",\"test\"]` HEAVY\n- Any other name (exact match, no stripping) is logged at ERROR, then `SELanguagePackToolchainUnknownError(\"typescript\", f\"Unknown toolchain {toolchain!r}.\", \"Use one of the toolchains default, npm and jest.\")` is raised.\n- `checks_of(paths)`: each path has `\\\\` replaced by `/`. A path counts when no segment of it is `node_modules` and either its lower-cased name ends with one of `EXTENSIONS`, or its base name matches one of `CONFIG_PATTERNS` (`fnmatch.fnmatchcase`). When at least one path counts, the result is `[lint, typecheck, test]`, equal to those of `commands_of(\"default\")`. Otherwise it is `[]`.\n- `hooks_of(path)`: the path has `\\\\` replaced by `/`. When its lower-cased name ends with one of `EXTENSIONS`, the result is `[ToolchainCommand(name=\"format\", arguments=[\"pnpm\",\"exec\",\"prettier\",\"--write\",path]), ToolchainCommand(name=\"lint\", arguments=[\"pnpm\",\"exec\",\"eslint\",path])]`, both LIGHT with `working_folder` \".\". Otherwise it is `[]`.\n- `steps_of(config)`, independent of the config's content, in this order. Each is a `CiStep` with `tool_versions={\"node\": \"22\", \"pnpm\": \"10\"}` and `working_folder=\".\"`:\n  - `install` `[\"pnpm\",\"install\"]`\n  - `lint` `[\"pnpm\",\"run\",\"lint\"]`\n  - `typecheck` `[\"pnpm\",\"run\",\"typecheck\"]`\n  - `test` `[\"pnpm\",\"run\",\"test\"]`\n  - `build` `[\"pnpm\",\"run\",\"build\"]`\n  - `playwright-browsers` `[\"pnpm\",\"exec\",\"playwright\",\"install\",\"--with-deps\",\"chromium\"]`\n  - `e2e` `[\"pnpm\",\"exec\",\"playwright\",\"test\"]`\n- Every method is a pure function of its inputs: two calls give equal lists.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the TypeScript skeleton: files per toolchain, folders and templates",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packs/typescript/skeletons/test_skeleton.py"
    ],
    "brief": "Write the tests of `TypeScriptSkeleton` in `tests/packs/typescript/skeletons/test_skeleton.py`, one `TestTypeScriptSkeleton` class (sentence names, parametrize, no mocks). Pin them on the interface below exactly. The module and its templates do not exist yet.\n\nSpecifications:\n- REQ-T02-03, criterion 1 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md): the `default` skeleton holds a Vite application, the configuration of ESLint, Prettier and Vitest, and a Playwright test.\n- REQ-T02-05, criteria 3 and 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md): `jest` swaps Vitest for Jest.\n- I-T02-01, `skeleton` and Implementations (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a target outside the pack's folders is an error, and the pack keeps its templates in its own `templates/` folder.\n- The repository layout (docs/specs/03-technical/repository-layout.md): templates live beside the pack.\n\nCover:\n1. `files_of([\".\"], \"default\")` targets exactly `index.html`, `.gitignore`, `.prettierrc.json`, `.prettierignore`, `eslint.config.js`, `tsconfig.json`, `vite.config.ts`, `playwright.config.ts`, `src/main.ts`, `src/greeting.ts`, `e2e/app.spec.ts`, `package.json`, `vitest.config.ts` and `src/greeting.test.ts`, in that order, each of kind `ManagedFileKind.SKELETON`.\n2. `npm` gives the same list as `default`. `jest` holds `jest.config.cjs` and `jest/...` templates, and no `vitest.config.ts`.\n3. `files_of([\"frontend\", \"web/\"], toolchain)` prefixes every target with `frontend/` then `web/`, and a repeated folder is taken once.\n4. `files_of([], \"default\")` is `[]`.\n5. `..`, `../x`, `/abs`, `C:/x`, `a\\\\b` and `\"\"` raise `SELanguagePackTargetOutsideError` with `pack_id == \"typescript\"`. `yarn` raises `SELanguagePackToolchainUnknownError`.\n6. Every template named by any toolchain is a file under `template_root()`, and `template_root()` is `src/hscaffold/packs/typescript/templates`.\n7. Every template of each toolchain renders, through `TemplateRenderer([Template(id=name, version=\"1\", path=template_root() / name) for each name]).render(name, config)`, with no `{{` left in the text. The rendered `index.html` holds the project name `demo`, and the rendered `package.json` parses as JSON with the scripts `lint`, `typecheck`, `test` and `build`. The `default` `package.json` names `vitest` in its `test` script, and the `jest` one names `jest`.\n8. `files_of` writes nothing, and two calls give equal answers.\n\nBuild the `HarnessConfig` with `HarnessConfig.model_validate({\"project\": {\"name\": \"demo\"}, \"languages\": [\"typescript\"], \"git\": {\"host\": \"github\"}, \"project-management\": {\"tool\": \"none\"}, \"ai-tools\": [{\"id\": \"claude-code\", \"scope\": \"project\"}]})`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.packs.typescript.skeletons.skeleton` (file `src/hscaffold/packs/typescript/skeletons/skeleton.py`, beside an empty `skeletons/__init__.py`). Its templates are in `src/hscaffold/packs/typescript/templates/`.\n\n```python\nclass TypeScriptSkeleton:  # plain class, no base\n    PACK_ID: ClassVar[str] = \"typescript\"\n    TEMPLATES_FOLDER: ClassVar[str] = \"templates\"\n    COMMON_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = (  # (template name, target path), in this order\n        (\"common/index.html.tpl\", \"index.html\"),\n        (\"common/gitignore.tpl\", \".gitignore\"),\n        (\"common/prettierrc.json.tpl\", \".prettierrc.json\"),\n        (\"common/prettierignore.tpl\", \".prettierignore\"),\n        (\"common/eslint.config.js.tpl\", \"eslint.config.js\"),\n        (\"common/tsconfig.json.tpl\", \"tsconfig.json\"),\n        (\"common/vite.config.ts.tpl\", \"vite.config.ts\"),\n        (\"common/playwright.config.ts.tpl\", \"playwright.config.ts\"),\n        (\"common/src/main.ts.tpl\", \"src/main.ts\"),\n        (\"common/src/greeting.ts.tpl\", \"src/greeting.ts\"),\n        (\"common/e2e/app.spec.ts.tpl\", \"e2e/app.spec.ts\"),\n    )\n    RUNNER_FILES: ClassVar[Dict[str, Tuple[Tuple[str, str], ...]]] = {\n        \"vitest\": ((\"vitest/package.json.tpl\", \"package.json\"), (\"vitest/vitest.config.ts.tpl\", \"vitest.config.ts\"), (\"vitest/src/greeting.test.ts.tpl\", \"src/greeting.test.ts\")),\n        \"jest\": ((\"jest/package.json.tpl\", \"package.json\"), (\"jest/jest.config.cjs.tpl\", \"jest.config.cjs\"), (\"jest/src/greeting.test.ts.tpl\", \"src/greeting.test.ts\")),\n    }\n    TEST_RUNNERS: ClassVar[Dict[str, str]] = {\"default\": \"vitest\", \"npm\": \"vitest\", \"jest\": \"jest\"}\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    def template_root(self) -> Path: ...  # Path(__file__).resolve().parent.parent / \"templates\"\n    def files_of(self, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...\n```\n\nBehaviour of `files_of`:\n- A `toolchain` that is not a key of `TEST_RUNNERS` is logged at ERROR, then `SELanguagePackToolchainUnknownError(\"typescript\", f\"Unknown toolchain {toolchain!r}.\", \"Use one of the toolchains default, npm and jest.\")` is raised.\n- Each folder is stripped and its trailing `/` removed. It is refused with an ERROR log, then `SELanguagePackTargetOutsideError(\"typescript\", <cause naming the folder with !r>, <action>)`, when it is empty, absolute (it starts with `/` or a drive letter such as `C:`), holds a `\\\\`, or has a `..` segment. `.` is the project root.\n- For each folder in the given order, a repeated folder taken once: the files of `COMMON_FILES`, then those of `RUNNER_FILES[TEST_RUNNERS[toolchain]]`. Each is `SkeletonFile(target_path=target if folder == \".\" else f\"{folder}/{target}\", template=<template name>)`, its `kind` the default `ManagedFileKind.SKELETON`.\n- No folder gives `[]`. The method reads and writes no file, and two calls give equal lists.\n\nTemplates: each template name above is a file under `template_root()`, rendered by `hscaffold.managed.templates.template.TemplateRenderer(templates: Sequence[Template]).render(template_id: str, config: HarnessConfig) -> RenderedFile` (`.text`). `Template(id: str, version: str, path: Path)` comes from `hscaffold.models.managed.templates.template`. Placeholders are `{{ dotted.path }}` of `harness.yaml`. The only one the templates use is `{{ project.name }}`, in the `<title>` of `index.html`. Every rendered `package.json` is JSON with `\"private\": true` and the scripts `lint`, `typecheck`, `test` and `build`. Its `test` script runs `vitest run` for the `vitest` runner and `jest` for the `jest` runner.\n\nModels and errors (T2.01): `SkeletonFile(target_path: str, template: str, kind: ManagedFileKind = SKELETON)` from `hscaffold.models.language_packs.skeleton_files.skeleton_file`. `ManagedFileKind` comes from `hscaffold.models.managed.enums`. `SELanguagePackTargetOutsideError` and `SELanguagePackToolchainUnknownError(pack_id: str, cause: str, action: str)` come from `hscaffold.models.language_packs.exceptions`.",
    "done_when": "`uv run pytest --collect-only -q tests/packs/typescript/skeletons/test_skeleton.py` fails only on the import of `hscaffold.packs.typescript.skeletons.skeleton`, which is not written yet, and the test-writer reports it. `uv run ruff check tests/packs/typescript/skeletons` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Module `hscaffold.packs.typescript.skeletons.skeleton` (file `src/hscaffold/packs/typescript/skeletons/skeleton.py`, beside an empty `skeletons/__init__.py`). Its templates are in `src/hscaffold/packs/typescript/templates/`.\n\n```python\nclass TypeScriptSkeleton:  # plain class, no base\n    PACK_ID: ClassVar[str] = \"typescript\"\n    TEMPLATES_FOLDER: ClassVar[str] = \"templates\"\n    COMMON_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = (  # (template name, target path), in this order\n        (\"common/index.html.tpl\", \"index.html\"),\n        (\"common/gitignore.tpl\", \".gitignore\"),\n        (\"common/prettierrc.json.tpl\", \".prettierrc.json\"),\n        (\"common/prettierignore.tpl\", \".prettierignore\"),\n        (\"common/eslint.config.js.tpl\", \"eslint.config.js\"),\n        (\"common/tsconfig.json.tpl\", \"tsconfig.json\"),\n        (\"common/vite.config.ts.tpl\", \"vite.config.ts\"),\n        (\"common/playwright.config.ts.tpl\", \"playwright.config.ts\"),\n        (\"common/src/main.ts.tpl\", \"src/main.ts\"),\n        (\"common/src/greeting.ts.tpl\", \"src/greeting.ts\"),\n        (\"common/e2e/app.spec.ts.tpl\", \"e2e/app.spec.ts\"),\n    )\n    RUNNER_FILES: ClassVar[Dict[str, Tuple[Tuple[str, str], ...]]] = {\n        \"vitest\": ((\"vitest/package.json.tpl\", \"package.json\"), (\"vitest/vitest.config.ts.tpl\", \"vitest.config.ts\"), (\"vitest/src/greeting.test.ts.tpl\", \"src/greeting.test.ts\")),\n        \"jest\": ((\"jest/package.json.tpl\", \"package.json\"), (\"jest/jest.config.cjs.tpl\", \"jest.config.cjs\"), (\"jest/src/greeting.test.ts.tpl\", \"src/greeting.test.ts\")),\n    }\n    TEST_RUNNERS: ClassVar[Dict[str, str]] = {\"default\": \"vitest\", \"npm\": \"vitest\", \"jest\": \"jest\"}\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    def template_root(self) -> Path: ...  # Path(__file__).resolve().parent.parent / \"templates\"\n    def files_of(self, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...\n```\n\nBehaviour of `files_of`:\n- A `toolchain` that is not a key of `TEST_RUNNERS` is logged at ERROR, then `SELanguagePackToolchainUnknownError(\"typescript\", f\"Unknown toolchain {toolchain!r}.\", \"Use one of the toolchains default, npm and jest.\")` is raised.\n- Each folder is stripped and its trailing `/` removed. It is refused with an ERROR log, then `SELanguagePackTargetOutsideError(\"typescript\", <cause naming the folder with !r>, <action>)`, when it is empty, absolute (it starts with `/` or a drive letter such as `C:`), holds a `\\\\`, or has a `..` segment. `.` is the project root.\n- For each folder in the given order, a repeated folder taken once: the files of `COMMON_FILES`, then those of `RUNNER_FILES[TEST_RUNNERS[toolchain]]`. Each is `SkeletonFile(target_path=target if folder == \".\" else f\"{folder}/{target}\", template=<template name>)`, its `kind` the default `ManagedFileKind.SKELETON`.\n- No folder gives `[]`. The method reads and writes no file, and two calls give equal lists.\n\nTemplates: each template name above is a file under `template_root()`, rendered by `hscaffold.managed.templates.template.TemplateRenderer(templates: Sequence[Template]).render(template_id: str, config: HarnessConfig) -> RenderedFile` (`.text`). `Template(id: str, version: str, path: Path)` comes from `hscaffold.models.managed.templates.template`. Placeholders are `{{ dotted.path }}` of `harness.yaml`. The only one the templates use is `{{ project.name }}`, in the `<title>` of `index.html`. Every rendered `package.json` is JSON with `\"private\": true` and the scripts `lint`, `typecheck`, `test` and `build`. Its `test` script runs `vitest run` for the `vitest` runner and `jest` for the `jest` runner.\n\nModels and errors (T2.01): `SkeletonFile(target_path: str, template: str, kind: ManagedFileKind = SKELETON)` from `hscaffold.models.language_packs.skeleton_files.skeleton_file`. `ManagedFileKind` comes from `hscaffold.models.managed.enums`. `SELanguagePackTargetOutsideError` and `SELanguagePackToolchainUnknownError(pack_id: str, cause: str, action: str)` come from `hscaffold.models.language_packs.exceptions`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the TypeScript settings readers: ESLint, Prettier and tsconfig",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packs/typescript/settings/test_setting_eslint.py",
      "tests/packs/typescript/settings/test_setting_prettier.py",
      "tests/packs/typescript/settings/test_setting_tsconfig.py"
    ],
    "brief": "Write the tests of the three settings readers, one file and one class each: `TestEslintSettingReader`, `TestPrettierSettingReader` and `TestTsconfigSettingReader`, in `tests/packs/typescript/settings/`. Each test writes its configuration file in `tmp_path` (as text with `\\n`, and once with `\\r\\n`) and reads it. Pin the tests on the interface below exactly. The modules do not exist yet.\n\nSpecifications:\n- REQ-T02-03, criterion 4 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md): ESLint, Prettier and `tsconfig` settings become rules with their source file and line.\n- I-T02-01, `read_settings` and Errors (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a file the pack cannot parse is an error that names the file and the line.\n\nCover, for each reader:\n1. `accepts`, for the names that are its own and some that are not (`package.json`, `eslint.config.js` for Prettier, and so on).\n2. Each setting's exact statement, line and command, in file order, on a sample file. For ESLint, a flat `eslint.config.js` that uses `typescript-eslint`, holds a `rules` object with quoted, bare and scoped keys (`'no-console': 'error'`, `eqeqeq: ['warn', 'always']`, `'@typescript-eslint/no-explicit-any': 2`, `'no-debugger': 'off'`), and has comments. For Prettier, a `.prettierrc.json` and a YAML `.prettierrc`, with `$schema` and `overrides` left out. For tsconfig, a `tsconfig.json` with `//` and `/* */` comments, a trailing comma and a URL string that holds `//`.\n3. `PackSetting.file` is `file.as_posix()` for a relative path (use `monkeypatch.chdir(tmp_path)`) and `file.name` for an absolute one.\n4. A `\\r\\n` file and a file with a byte-order mark give the same lines as the `\\n` one.\n5. Broken files raise `SELanguagePackSettingsUnreadableError`, with `pack_id == \"typescript\"`, the file's name and `line <n>` in `error.cause`. The cases are: an unclosed `{` in the ESLint file, a Prettier file whose JSON or YAML is broken on a known line or whose top level is a list, and a tsconfig with a missing comma on a known line.\n6. An ESLint config with no `rules`, an empty `.prettierrc` and a tsconfig with no `compilerOptions` give `[]`.\n7. Two calls give equal answers.\n\nWrite the ESLint and tsconfig samples as Python string constants in the test file. They are test data, not code.\n\nInterface (the tests and the code meet on it): Package `hscaffold.packs.typescript.settings` (empty `src/hscaffold/packs/typescript/settings/__init__.py`).\n\n```python\n# hscaffold.packs.typescript.settings.setting_reader\nclass SettingReader(ABC):\n    PACK_ID: ClassVar[str] = \"typescript\"\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    @abstractmethod\n    def accepts(self, name: str) -> bool: ...  # name: a file's base name\n    @abstractmethod\n    def settings_of(self, file: Path) -> List[PackSetting]: ...  # raises SELanguagePackSettingsUnreadableError\n\n# hscaffold.packs.typescript.settings.setting_eslint\nclass EslintSettingReader(SettingReader):\n    COMMAND: ClassVar[str] = \"pnpm run lint\"\n\n# hscaffold.packs.typescript.settings.setting_prettier\nclass PrettierSettingReader(SettingReader):\n    COMMAND: ClassVar[str] = \"pnpm exec prettier --check .\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\".prettierrc\", \".prettierrc.json\", \".prettierrc.yaml\", \".prettierrc.yml\")\n\n# hscaffold.packs.typescript.settings.setting_tsconfig\nclass TsconfigSettingReader(SettingReader):\n    COMMAND: ClassVar[str] = \"pnpm run typecheck\"\n```\n\nCommon behaviour of `settings_of(file)`:\n- It reads the file as UTF-8, a byte-order mark accepted. Lines are 1-based, and `\\r\\n` and `\\n` give the same numbers.\n- `PackSetting(statement, file, line, command)` (from `hscaffold.models.language_packs.settings.setting`) has `file = file.as_posix()` for a relative path and `file.name` for an absolute one. `command` is the reader's `COMMAND`.\n- Settings come in the order they appear in the file.\n- A file that cannot be parsed or read is logged at ERROR, then `SELanguagePackSettingsUnreadableError(\"typescript\", cause, action)` is raised (from `hscaffold.models.language_packs.exceptions`). Its `cause` holds the file's name and `line <n>`, the 1-based line of the problem (1 for an unreadable file).\n\n`EslintSettingReader`:\n- `accepts(name)` is `fnmatch.fnmatchcase(name, \"eslint.config.*\")`.\n- `settings_of`: every entry of every `rules: { ... }` object. The key is quoted with `'` or `\"` or bare, and may hold letters, digits, `@`, `/` and `-`. The value is a severity: `\"warn\"`, `\"error\"`, `1` or `2`, or an array whose first item is one of them. `\"off\"` and `0` give no setting.\n- The statement is `f\"ESLint rule {rule} is set to {severity}.\"`, where severity is `warn` or `error` (1 is warn, 2 is error). The line is the key's line.\n- `//` and `/* */` comments, and the text of strings, are ignored when matching.\n- An unbalanced `{`, `[` or `(`, or an unterminated string or block comment, is unreadable. The line is that of the unclosed opener, or of the stray closer.\n\n`PrettierSettingReader`:\n- `accepts(name)` is `name in NAMES`.\n- `settings_of` parses with `yaml.safe_load` (JSON is YAML). An empty file gives `[]`. A top level that is not a mapping is unreadable at line 1. A parse error is unreadable at `problem_mark.line + 1`.\n- Each top-level key but `overrides` and `$schema` gives `f\"Prettier option {key} is {json.dumps(value)}.\"`. The line is the first line where the key appears as a mapping key.\n\n`TsconfigSettingReader`:\n- `accepts(name)` is `name == \"tsconfig.json\" or fnmatch.fnmatchcase(name, \"tsconfig.*.json\")`.\n- `settings_of` parses JSON with comments (`//`, `/* */`) and trailing commas, both removed outside strings and keeping the lines, then `json.loads`. A `JSONDecodeError` is unreadable at its `lineno`.\n- Each key of `compilerOptions` gives `f\"TypeScript compiler option {key} is {json.dumps(value)}.\"`. The line is the line of that key inside `compilerOptions`. No `compilerOptions` gives `[]`.",
    "done_when": "`uv run pytest --collect-only -q tests/packs/typescript/settings` fails only on the imports of `hscaffold.packs.typescript.settings.*`, which are not written yet, and the test-writer reports it. `uv run ruff check tests/packs/typescript/settings` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Package `hscaffold.packs.typescript.settings` (empty `src/hscaffold/packs/typescript/settings/__init__.py`).\n\n```python\n# hscaffold.packs.typescript.settings.setting_reader\nclass SettingReader(ABC):\n    PACK_ID: ClassVar[str] = \"typescript\"\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    @abstractmethod\n    def accepts(self, name: str) -> bool: ...  # name: a file's base name\n    @abstractmethod\n    def settings_of(self, file: Path) -> List[PackSetting]: ...  # raises SELanguagePackSettingsUnreadableError\n\n# hscaffold.packs.typescript.settings.setting_eslint\nclass EslintSettingReader(SettingReader):\n    COMMAND: ClassVar[str] = \"pnpm run lint\"\n\n# hscaffold.packs.typescript.settings.setting_prettier\nclass PrettierSettingReader(SettingReader):\n    COMMAND: ClassVar[str] = \"pnpm exec prettier --check .\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\".prettierrc\", \".prettierrc.json\", \".prettierrc.yaml\", \".prettierrc.yml\")\n\n# hscaffold.packs.typescript.settings.setting_tsconfig\nclass TsconfigSettingReader(SettingReader):\n    COMMAND: ClassVar[str] = \"pnpm run typecheck\"\n```\n\nCommon behaviour of `settings_of(file)`:\n- It reads the file as UTF-8, a byte-order mark accepted. Lines are 1-based, and `\\r\\n` and `\\n` give the same numbers.\n- `PackSetting(statement, file, line, command)` (from `hscaffold.models.language_packs.settings.setting`) has `file = file.as_posix()` for a relative path and `file.name` for an absolute one. `command` is the reader's `COMMAND`.\n- Settings come in the order they appear in the file.\n- A file that cannot be parsed or read is logged at ERROR, then `SELanguagePackSettingsUnreadableError(\"typescript\", cause, action)` is raised (from `hscaffold.models.language_packs.exceptions`). Its `cause` holds the file's name and `line <n>`, the 1-based line of the problem (1 for an unreadable file).\n\n`EslintSettingReader`:\n- `accepts(name)` is `fnmatch.fnmatchcase(name, \"eslint.config.*\")`.\n- `settings_of`: every entry of every `rules: { ... }` object. The key is quoted with `'` or `\"` or bare, and may hold letters, digits, `@`, `/` and `-`. The value is a severity: `\"warn\"`, `\"error\"`, `1` or `2`, or an array whose first item is one of them. `\"off\"` and `0` give no setting.\n- The statement is `f\"ESLint rule {rule} is set to {severity}.\"`, where severity is `warn` or `error` (1 is warn, 2 is error). The line is the key's line.\n- `//` and `/* */` comments, and the text of strings, are ignored when matching.\n- An unbalanced `{`, `[` or `(`, or an unterminated string or block comment, is unreadable. The line is that of the unclosed opener, or of the stray closer.\n\n`PrettierSettingReader`:\n- `accepts(name)` is `name in NAMES`.\n- `settings_of` parses with `yaml.safe_load` (JSON is YAML). An empty file gives `[]`. A top level that is not a mapping is unreadable at line 1. A parse error is unreadable at `problem_mark.line + 1`.\n- Each top-level key but `overrides` and `$schema` gives `f\"Prettier option {key} is {json.dumps(value)}.\"`. The line is the first line where the key appears as a mapping key.\n\n`TsconfigSettingReader`:\n- `accepts(name)` is `name == \"tsconfig.json\" or fnmatch.fnmatchcase(name, \"tsconfig.*.json\")`.\n- `settings_of` parses JSON with comments (`//`, `/* */`) and trailing commas, both removed outside strings and keeping the lines, then `json.loads`. A `JSONDecodeError` is unreadable at its `lineno`.\n- Each key of `compilerOptions` gives `f\"TypeScript compiler option {key} is {json.dumps(value)}.\"`. The line is the line of that key inside `compilerOptions`. No `compilerOptions` gives `[]`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the TypeScript code item scanner",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packs/typescript/code_items/test_code_item_scanner.py"
    ],
    "brief": "Write the tests of `TypeScriptCodeItemScanner` in `tests/packs/typescript/code_items/test_code_item_scanner.py`, one `TestTypeScriptCodeItemScanner` class (sentence names, parametrize, no mocks). Pin them on the interface below exactly. The module does not exist yet.\n\nSpecifications:\n- I-T02-01, `scan` (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the code items found (classes, functions, routes), and a file it cannot parse reported as a gap, never a failure.\n- REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md): the pack is a pure function of its inputs.\n\nCover:\n1. A `.ts` source with an exported class, an abstract class, a function, an async function, an exported default function, a `const` arrow function and a `const` function expression gives each item with its kind, name, file and line, in line order.\n2. Declarations inside `//` and `/* */` comments, and inside string and template literals, are not reported. Methods inside a class are not reported.\n3. A `.vue` file gives the items of its `<script>` or `<script setup lang=\"ts\">` block, with the line numbers of the whole file. A `.vue` with no script gives `[]`.\n4. `src/router/index.ts` with `{ path: '/about', component: About }` gives a `ROUTE` item named `/about`, and the same entry in `src/data.ts` gives no route.\n5. An unclosed `{`, a stray `}` and an unterminated block comment each give exactly one `GAP` item for the file, at the line where the problem is detected, and nothing else. Nothing is raised.\n6. `notes.txt`, `main.py` and `index.js` give `[]`. An empty `.ts` source gives `[]`.\n7. A `\\r\\n` source gives the same lines as the `\\n` one. A path written with `\\\\` gives `file` with `/`.\n8. Two calls give equal answers.\n\nInterface (the tests and the code meet on it): Module `hscaffold.packs.typescript.code_items.code_item_scanner` (file `src/hscaffold/packs/typescript/code_items/code_item_scanner.py`, beside an empty `code_items/__init__.py`).\n\n```python\nclass TypeScriptCodeItemScanner:  # plain class, no base\n    EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\")\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    def items_of(self, path: str, source: str) -> List[CodeItem]: ...\n```\n\n`CodeItem(kind: CodeItemKind, name: str, file: str, line: int)` comes from `hscaffold.models.language_packs.code_items.code_item`. `CodeItemKind.CLASS`, `FUNCTION`, `GAP` and `ROUTE` come from `hscaffold.models.language_packs.enums`.\n\nBehaviour of `items_of`:\n- `file` is the path with `\\\\` replaced by `/`. Lines are 1-based, and `\\r\\n` and `\\n` give the same numbers.\n- A path whose lower-cased name does not end with one of `EXTENSIONS` gives `[]`.\n- In a `.vue` file only the text of its `<script ...>` blocks is scanned, with the line numbers of the whole file. A `.vue` with no script gives `[]`.\n- `//` and `/* */` comments, and the text of `'`, `\"` and backtick literals, are ignored.\n- `class Name`, with an optional `export`, `default` or `abstract`, gives `CLASS` `Name`.\n- `function name` (optional `export`, `default`, `async`, and the generator `*`) gives `FUNCTION` `name`.\n- `const|let|var name = (async )?(...) =>` or `= (async )?function` gives `FUNCTION` `name`.\n- Methods inside a class body are not reported.\n- In a file whose path has a `router` segment or whose name starts with `router`, an object entry `path: '<route>'` (with `'`, `\"` or a backtick with no `${`) gives `ROUTE` named `<route>`.\n- Items are sorted by line, then by their place in the line.\n- An unbalanced `{`, `(` or `[`, a stray closer, or an unterminated string or block comment gives exactly `[CodeItem(kind=CodeItemKind.GAP, name=<one sentence naming the problem>, file=file, line=<line where detected>)]`. It is logged at WARNING and never raised.\n- The method is a pure function: two calls give equal lists.",
    "done_when": "`uv run pytest --collect-only -q tests/packs/typescript/code_items/test_code_item_scanner.py` fails only on the import of `hscaffold.packs.typescript.code_items.code_item_scanner`, which is not written yet, and the test-writer reports it. `uv run ruff check tests/packs/typescript/code_items` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Module `hscaffold.packs.typescript.code_items.code_item_scanner` (file `src/hscaffold/packs/typescript/code_items/code_item_scanner.py`, beside an empty `code_items/__init__.py`).\n\n```python\nclass TypeScriptCodeItemScanner:  # plain class, no base\n    EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\")\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    def items_of(self, path: str, source: str) -> List[CodeItem]: ...\n```\n\n`CodeItem(kind: CodeItemKind, name: str, file: str, line: int)` comes from `hscaffold.models.language_packs.code_items.code_item`. `CodeItemKind.CLASS`, `FUNCTION`, `GAP` and `ROUTE` come from `hscaffold.models.language_packs.enums`.\n\nBehaviour of `items_of`:\n- `file` is the path with `\\\\` replaced by `/`. Lines are 1-based, and `\\r\\n` and `\\n` give the same numbers.\n- A path whose lower-cased name does not end with one of `EXTENSIONS` gives `[]`.\n- In a `.vue` file only the text of its `<script ...>` blocks is scanned, with the line numbers of the whole file. A `.vue` with no script gives `[]`.\n- `//` and `/* */` comments, and the text of `'`, `\"` and backtick literals, are ignored.\n- `class Name`, with an optional `export`, `default` or `abstract`, gives `CLASS` `Name`.\n- `function name` (optional `export`, `default`, `async`, and the generator `*`) gives `FUNCTION` `name`.\n- `const|let|var name = (async )?(...) =>` or `= (async )?function` gives `FUNCTION` `name`.\n- Methods inside a class body are not reported.\n- In a file whose path has a `router` segment or whose name starts with `router`, an object entry `path: '<route>'` (with `'`, `\"` or a backtick with no `${`) gives `ROUTE` named `<route>`.\n- Items are sorted by line, then by their place in the line.\n- An unbalanced `{`, `(` or `[`, a stray closer, or an unterminated string or block comment gives exactly `[CodeItem(kind=CodeItemKind.GAP, name=<one sentence naming the problem>, file=file, line=<line where detected>)]`. It is logged at WARNING and never raised.\n- The method is a pure function: two calls give equal lists.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the TypeScript pack: description, operations, recognition and contract",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packs/typescript/typescript_pack/test_typescript_pack_description.py",
      "tests/packs/typescript/typescript_pack/test_typescript_pack_operations.py",
      "tests/packs/typescript/typescript_pack/test_typescript_pack_recognition.py",
      "tests/packs/typescript/typescript_pack/test_typescript_pack_contract.py",
      "tests/packs/typescript/typescript_pack/conftest.py"
    ],
    "brief": "Write the tests of `TypeScriptPack` in `tests/packs/typescript/typescript_pack/`, four files with one class each: `TestTypeScriptPackDescription`, `TestTypeScriptPackOperations`, `TestTypeScriptPackRecognition` and `TestTypeScriptPackContract`. Pin them on the interface below exactly. The module does not exist yet.\n\nSpecifications:\n- REQ-T02-03, criteria 3 to 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).\n- REQ-T02-05, criteria 1 and 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).\n- REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), D3 (docs/specs/06-decisions/product/d3-language-packs.md).\n- I-T02-01, Operations, Errors, Implementations and Tests (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).\n- The repository layout (docs/specs/03-technical/repository-layout.md): a pack never imports another pack.\n\nCover:\n- Description (ticket criterion 6): `describe()` equals the pinned `PackDescription`, with toolchains `[\"default\", \"npm\", \"jest\"]`, `default` first. `config_files()` is the pinned list. `rules()` equals the pinned `RULES`. `agent_instructions` gives a non-empty list of strings for `planner`, `worker` and `reviewer`, the `worker` lines name `pnpm run lint`, `pnpm run typecheck` and `pnpm run test`, and `\"coding\"` and `\"\"` give `[]`.\n- Operations:\n  - Criterion 3: `commands(\"default\")` gives install `pnpm install`, format `pnpm exec prettier --write .`, lint, typecheck and test, then `e2e` `pnpm exec playwright test`.\n  - Criteria 4, 5 and 6: `npm` uses `npm` and `npx`, `jest` has the same commands as `default`, and `commands(\"yarn\")` raises `SELanguagePackToolchainUnknownError`.\n  - Criterion 8: `hook_commands(\"src/app.ts\")` and `hook_commands(\"src/App.vue\")` give the Prettier command for that file only, plus ESLint for it. `\"main.py\"` gives `[]`.\n  - `checks([\"src/app.ts\"])` gives lint, typecheck and test, and `checks([\"README.md\"])` gives `[]`.\n  - Criterion 9: every `ci_steps(config)` step states `node` and `pnpm` versions.\n  - `skeleton(config, [\".\"]) == toolchain_skeleton(config, [\".\"], \"default\")`, and `toolchain_skeleton(config, [\".\"], \"jest\")` holds `jest.config.cjs`. `toolchain_skeleton(config, [\"..\"], \"default\")` raises `SELanguagePackTargetOutsideError`.\n  - `templates_folder()` is the existing folder `src/hscaffold/packs/typescript/templates`.\n  - Criterion 7: `read_settings` on an `eslint.config.js`, a `.prettierrc.json` and a `tsconfig.json` written in `tmp_path` gives settings with their file and line. A `vite.config.ts` gives `[]`.\n  - `scan(\"src/a.ts\", \"export class A {}\\n\")` gives one `CLASS` item, and `scan(\"sample.txt\", \"x\")` gives `[]`.\n- Recognition: an empty folder gives `None` and stays empty. A folder with `package.json` gives folders `[\".\"]`. With `pnpm-lock.yaml` beside it the manager is `pnpm`, with `package-lock.json` it is `npm`, and with no lock but `\"packageManager\": \"pnpm@10.0.0\"` it is `pnpm`. A folder whose `web/` and `admin/` sub-folders hold a `package.json` (and whose `node_modules/x/` and `.hidden/` do too) gives `[\"admin\", \"web\"]`. A missing folder gives `None`.\n- Contract (criterion 10):\n  - Run every check of `tests.contracts.language_packs.language_pack_contract.LanguagePackContract` on `TypeScriptPack`: `check_operations`, `check_interface_version`, `check_return_models`, `check_skeleton` with `[\"app\", \"lib\"]`, `check_commands`, `check_repeatable`, `check_agent_instructions` and `check_recognise`.\n  - `Registry(contracts=[LanguagePack.CONTRACT])` (`hscaffold.registry.registry`) lists `typescript` in `names(RegistryKind.LANGUAGE_PACK)`, and its `get(RegistryKind.LANGUAGE_PACK, \"typescript\")` is `TypeScriptPack`.\n  - Every `import` and `from` of each `.py` file under `src/hscaffold/packs/typescript/` (read with `ast`, `encoding=\"utf-8\"`) that names `hscaffold.packs.*` is `hscaffold.packs.language_pack` or starts with `hscaffold.packs.typescript`.\n\nUse the `HarnessConfig` `HarnessConfig.model_validate({\"project\": {\"name\": \"demo\"}, \"languages\": [\"typescript\"], \"git\": {\"host\": \"github\"}, \"project-management\": {\"tool\": \"none\"}, \"ai-tools\": [{\"id\": \"claude-code\", \"scope\": \"project\"}]})`, built in each class or in a `conftest.py` of the folder (allowed, not counted).\n\nInterface (the tests and the code meet on it): Module `hscaffold.packs.typescript.typescript_pack` (file `src/hscaffold/packs/typescript/typescript_pack.py`), registered in `pyproject.toml` under `[project.entry-points.\"hscaffold.language_packs\"]` as `typescript = \"hscaffold.packs.typescript.typescript_pack:TypeScriptPack\"`.\n\n```python\nclass TypeScriptPack(LanguagePack):  # LanguagePack from hscaffold.packs.language_pack: INTERFACE_VERSION \"1\", OPERATIONS, COMMAND_NAMES, CONTRACT\n    ID: ClassVar[str] = \"typescript\"\n    NAME: ClassVar[str] = \"TypeScript\"\n    MARKER: ClassVar[str] = \"package.json\"\n    LOCK_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"pnpm-lock.yaml\", \"pnpm\"), (\"package-lock.json\", \"npm\"), (\"yarn.lock\", \"yarn\"), (\"bun.lock\", \"bun\"), (\"bun.lockb\", \"bun\"))\n    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = (\"eslint.config.*\", \".prettierrc\", \".prettierrc.json\", \".prettierrc.yaml\", \".prettierrc.yml\", \"tsconfig.json\", \"tsconfig.*.json\")\n    RULES: ClassVar[Tuple[PackRule, ...]] = (\n        PackRule(name=\"typescript-strict\", statement=\"TypeScript compiles in strict mode with no type error.\", enforcers=[\"pnpm run typecheck\"]),\n        PackRule(name=\"eslint-clean\", statement=\"ESLint reports no error.\", enforcers=[\"pnpm run lint\"]),\n        PackRule(name=\"prettier-formatted\", statement=\"Every file is formatted by Prettier.\", enforcers=[\"pnpm exec prettier --check .\"]),\n        PackRule(name=\"unit-tests-pass\", statement=\"The unit tests pass.\", enforcers=[\"pnpm run test\"]),\n        PackRule(name=\"e2e-tests-pass\", statement=\"The Playwright end-to-end tests pass.\", enforcers=[\"pnpm exec playwright test\"]),\n    )\n    INSTRUCTIONS: ClassVar[Dict[str, Tuple[str, ...]]]  # keys exactly \"planner\", \"worker\", \"reviewer\", each non-empty; the \"worker\" lines name `pnpm run lint`, `pnpm run typecheck` and `pnpm run test`\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...\n    def describe(self) -> PackDescription: ...\n    def recognise(self, folder: Path) -> Optional[PackRecognition]: ...\n    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: ...\n    def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...\n    def templates_folder(self) -> Path: ...\n    def commands(self, toolchain: str) -> List[ToolchainCommand]: ...\n    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...\n    def hook_commands(self, path: str) -> List[ToolchainCommand]: ...\n    def ci_steps(self, config: HarnessConfig) -> List[CiStep]: ...\n    def config_files(self) -> List[str]: ...\n    def read_settings(self, file: Path) -> List[PackSetting]: ...\n    def rules(self) -> List[PackRule]: ...\n    def agent_instructions(self, kind: str) -> List[str]: ...\n    def scan(self, path: str, source: str) -> List[CodeItem]: ...\n```\n\nBehaviour:\n- `__init__` calls `super().__init__()` with no argument, then sets `self.logger = logger if logger else getLogger(__name__)`. It builds `TypeScriptToolchain()`, `TypeScriptSkeleton()`, `[EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]` and `TypeScriptCodeItemScanner()`, never passing a logger. `TypeScriptPack()` takes no required argument.\n- `describe()` is `PackDescription(id=\"typescript\", name=\"TypeScript\", extensions=[\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\"], interface_version=self.INTERFACE_VERSION, toolchains=[\"default\", \"npm\", \"jest\"])`.\n- `recognise(folder)`:\n  - A folder that is not a directory gives `None`.\n  - When `folder/package.json` is a file, the folders are `[\".\"]`. Otherwise they are the names, sorted, of the direct sub-folders that hold a `package.json`, skipping `node_modules` and names starting with `.`. None gives `None`.\n  - The package manager is the first of `LOCK_FILES` found in `folder`, then in each owned folder in order. Failing that, it is the part before `@` of the `packageManager` field of the first owned `package.json`, an unreadable one ignored. Failing that, it is `None`.\n  - The result is `PackRecognition(folders=..., package_manager=...)`. Nothing is written.\n- `skeleton(config, folders)` is `toolchain_skeleton(config, folders, \"default\")`.\n- `toolchain_skeleton(config, folders, toolchain)` is `TypeScriptSkeleton.files_of(folders, toolchain)`. It raises `SELanguagePackToolchainUnknownError` and `SELanguagePackTargetOutsideError` (pack_id `typescript`).\n- `templates_folder()` is `TypeScriptSkeleton.template_root()`, that is `src/hscaffold/packs/typescript/templates`.\n- `commands`, `checks`, `hook_commands` and `ci_steps` are `TypeScriptToolchain.commands_of`, `checks_of`, `hooks_of` and `steps_of`:\n  - `default` and `jest`: install `[\"pnpm\",\"install\"]` HEAVY, format `[\"pnpm\",\"exec\",\"prettier\",\"--write\",\".\"]`, lint `[\"pnpm\",\"run\",\"lint\"]`, typecheck `[\"pnpm\",\"run\",\"typecheck\"]`, test `[\"pnpm\",\"run\",\"test\"]` HEAVY, e2e `[\"pnpm\",\"exec\",\"playwright\",\"test\"]` HEAVY.\n  - `npm`: `[\"npm\",\"install\"]`, `[\"npx\",\"prettier\",\"--write\",\".\"]`, `[\"npm\",\"run\",\"lint\"]`, `[\"npm\",\"run\",\"typecheck\"]`, `[\"npm\",\"run\",\"test\"]`, `[\"npx\",\"playwright\",\"test\"]`.\n  - Every `working_folder` is \".\". An undeclared toolchain raises `SELanguagePackToolchainUnknownError`.\n  - Hooks of a `.ts`, `.tsx`, `.mts`, `.cts` or `.vue` file are `format` `[\"pnpm\",\"exec\",\"prettier\",\"--write\",path]` and `lint` `[\"pnpm\",\"exec\",\"eslint\",path]`. Any other file gives `[]`.\n  - Checks give `[lint, typecheck, test]` of `default` when a changed path is such a file or a tool configuration. Otherwise they give `[]`.\n  - CI steps are install, lint, typecheck, test, build, playwright-browsers and e2e, each with `tool_versions={\"node\": \"22\", \"pnpm\": \"10\"}`.\n- `config_files()` is `list(CONFIG_PATTERNS)`.\n- `read_settings(file)` uses the first reader whose `accepts(file.name)` is true, through its `settings_of(file)`. No reader gives `[]`. It raises `SELanguagePackSettingsUnreadableError`.\n- `rules()` is `list(RULES)`.\n- `agent_instructions(kind)` is `list(INSTRUCTIONS.get(kind, ()))`.\n- `scan(path, source)` is `TypeScriptCodeItemScanner.items_of(path, source)`.\n- Every operation is a pure function of its inputs and the files it reads: two calls give equal answers.\n\nThe helpers it is built on, in the pack's own sub-packages:\n- `hscaffold.packs.typescript.toolchains.toolchain.TypeScriptToolchain`: `names()`, `commands_of(toolchain: str)`, `checks_of(changed_paths: Sequence[str])`, `hooks_of(path: str)` and `steps_of(config: HarnessConfig)`.\n- `hscaffold.packs.typescript.skeletons.skeleton.TypeScriptSkeleton`: `template_root() -> Path` and `files_of(folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`.\n- `hscaffold.packs.typescript.settings.setting_reader.SettingReader`, with `accepts(name: str) -> bool` and `settings_of(file: Path) -> List[PackSetting]`. Its subclasses are `setting_eslint.EslintSettingReader`, `setting_prettier.PrettierSettingReader` and `setting_tsconfig.TsconfigSettingReader`.\n- `hscaffold.packs.typescript.code_items.code_item_scanner.TypeScriptCodeItemScanner.items_of(path: str, source: str) -> List[CodeItem]`.\n\nModels and errors (T2.01): `PackDescription`, `PackRecognition(folders: List[str], package_manager: Optional[str])`, `SkeletonFile`, `ToolchainCommand`, `CiStep`, `PackSetting`, `PackRule(name, statement, enforcers)` and `CodeItem`, from `hscaffold.models.language_packs.<descriptions.description|recognitions.recognition|skeleton_files.skeleton_file|toolchain_commands.toolchain_command|ci_steps.ci_step|settings.setting|rules.rule|code_items.code_item>`. The errors `SELanguagePackToolchainUnknownError`, `SELanguagePackTargetOutsideError` and `SELanguagePackSettingsUnreadableError` take `(pack_id, cause, action)` and come from `hscaffold.models.language_packs.exceptions`. `HarnessConfig` comes from `hscaffold.models.config.harness_config.harness_config`.",
    "done_when": "`uv run pytest --collect-only -q tests/packs/typescript/typescript_pack` fails only on the import of `hscaffold.packs.typescript.typescript_pack`, which is not written yet, and the test-writer reports it. `uv run ruff check tests/packs/typescript/typescript_pack` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Module `hscaffold.packs.typescript.typescript_pack` (file `src/hscaffold/packs/typescript/typescript_pack.py`), registered in `pyproject.toml` under `[project.entry-points.\"hscaffold.language_packs\"]` as `typescript = \"hscaffold.packs.typescript.typescript_pack:TypeScriptPack\"`.\n\n```python\nclass TypeScriptPack(LanguagePack):  # LanguagePack from hscaffold.packs.language_pack: INTERFACE_VERSION \"1\", OPERATIONS, COMMAND_NAMES, CONTRACT\n    ID: ClassVar[str] = \"typescript\"\n    NAME: ClassVar[str] = \"TypeScript\"\n    MARKER: ClassVar[str] = \"package.json\"\n    LOCK_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"pnpm-lock.yaml\", \"pnpm\"), (\"package-lock.json\", \"npm\"), (\"yarn.lock\", \"yarn\"), (\"bun.lock\", \"bun\"), (\"bun.lockb\", \"bun\"))\n    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = (\"eslint.config.*\", \".prettierrc\", \".prettierrc.json\", \".prettierrc.yaml\", \".prettierrc.yml\", \"tsconfig.json\", \"tsconfig.*.json\")\n    RULES: ClassVar[Tuple[PackRule, ...]] = (\n        PackRule(name=\"typescript-strict\", statement=\"TypeScript compiles in strict mode with no type error.\", enforcers=[\"pnpm run typecheck\"]),\n        PackRule(name=\"eslint-clean\", statement=\"ESLint reports no error.\", enforcers=[\"pnpm run lint\"]),\n        PackRule(name=\"prettier-formatted\", statement=\"Every file is formatted by Prettier.\", enforcers=[\"pnpm exec prettier --check .\"]),\n        PackRule(name=\"unit-tests-pass\", statement=\"The unit tests pass.\", enforcers=[\"pnpm run test\"]),\n        PackRule(name=\"e2e-tests-pass\", statement=\"The Playwright end-to-end tests pass.\", enforcers=[\"pnpm exec playwright test\"]),\n    )\n    INSTRUCTIONS: ClassVar[Dict[str, Tuple[str, ...]]]  # keys exactly \"planner\", \"worker\", \"reviewer\", each non-empty; the \"worker\" lines name `pnpm run lint`, `pnpm run typecheck` and `pnpm run test`\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...\n    def describe(self) -> PackDescription: ...\n    def recognise(self, folder: Path) -> Optional[PackRecognition]: ...\n    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: ...\n    def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...\n    def templates_folder(self) -> Path: ...\n    def commands(self, toolchain: str) -> List[ToolchainCommand]: ...\n    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...\n    def hook_commands(self, path: str) -> List[ToolchainCommand]: ...\n    def ci_steps(self, config: HarnessConfig) -> List[CiStep]: ...\n    def config_files(self) -> List[str]: ...\n    def read_settings(self, file: Path) -> List[PackSetting]: ...\n    def rules(self) -> List[PackRule]: ...\n    def agent_instructions(self, kind: str) -> List[str]: ...\n    def scan(self, path: str, source: str) -> List[CodeItem]: ...\n```\n\nBehaviour:\n- `__init__` calls `super().__init__()` with no argument, then sets `self.logger = logger if logger else getLogger(__name__)`. It builds `TypeScriptToolchain()`, `TypeScriptSkeleton()`, `[EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]` and `TypeScriptCodeItemScanner()`, never passing a logger. `TypeScriptPack()` takes no required argument.\n- `describe()` is `PackDescription(id=\"typescript\", name=\"TypeScript\", extensions=[\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\"], interface_version=self.INTERFACE_VERSION, toolchains=[\"default\", \"npm\", \"jest\"])`.\n- `recognise(folder)`:\n  - A folder that is not a directory gives `None`.\n  - When `folder/package.json` is a file, the folders are `[\".\"]`. Otherwise they are the names, sorted, of the direct sub-folders that hold a `package.json`, skipping `node_modules` and names starting with `.`. None gives `None`.\n  - The package manager is the first of `LOCK_FILES` found in `folder`, then in each owned folder in order. Failing that, it is the part before `@` of the `packageManager` field of the first owned `package.json`, an unreadable one ignored. Failing that, it is `None`.\n  - The result is `PackRecognition(folders=..., package_manager=...)`. Nothing is written.\n- `skeleton(config, folders)` is `toolchain_skeleton(config, folders, \"default\")`.\n- `toolchain_skeleton(config, folders, toolchain)` is `TypeScriptSkeleton.files_of(folders, toolchain)`. It raises `SELanguagePackToolchainUnknownError` and `SELanguagePackTargetOutsideError` (pack_id `typescript`).\n- `templates_folder()` is `TypeScriptSkeleton.template_root()`, that is `src/hscaffold/packs/typescript/templates`.\n- `commands`, `checks`, `hook_commands` and `ci_steps` are `TypeScriptToolchain.commands_of`, `checks_of`, `hooks_of` and `steps_of`:\n  - `default` and `jest`: install `[\"pnpm\",\"install\"]` HEAVY, format `[\"pnpm\",\"exec\",\"prettier\",\"--write\",\".\"]`, lint `[\"pnpm\",\"run\",\"lint\"]`, typecheck `[\"pnpm\",\"run\",\"typecheck\"]`, test `[\"pnpm\",\"run\",\"test\"]` HEAVY, e2e `[\"pnpm\",\"exec\",\"playwright\",\"test\"]` HEAVY.\n  - `npm`: `[\"npm\",\"install\"]`, `[\"npx\",\"prettier\",\"--write\",\".\"]`, `[\"npm\",\"run\",\"lint\"]`, `[\"npm\",\"run\",\"typecheck\"]`, `[\"npm\",\"run\",\"test\"]`, `[\"npx\",\"playwright\",\"test\"]`.\n  - Every `working_folder` is \".\". An undeclared toolchain raises `SELanguagePackToolchainUnknownError`.\n  - Hooks of a `.ts`, `.tsx`, `.mts`, `.cts` or `.vue` file are `format` `[\"pnpm\",\"exec\",\"prettier\",\"--write\",path]` and `lint` `[\"pnpm\",\"exec\",\"eslint\",path]`. Any other file gives `[]`.\n  - Checks give `[lint, typecheck, test]` of `default` when a changed path is such a file or a tool configuration. Otherwise they give `[]`.\n  - CI steps are install, lint, typecheck, test, build, playwright-browsers and e2e, each with `tool_versions={\"node\": \"22\", \"pnpm\": \"10\"}`.\n- `config_files()` is `list(CONFIG_PATTERNS)`.\n- `read_settings(file)` uses the first reader whose `accepts(file.name)` is true, through its `settings_of(file)`. No reader gives `[]`. It raises `SELanguagePackSettingsUnreadableError`.\n- `rules()` is `list(RULES)`.\n- `agent_instructions(kind)` is `list(INSTRUCTIONS.get(kind, ()))`.\n- `scan(path, source)` is `TypeScriptCodeItemScanner.items_of(path, source)`.\n- Every operation is a pure function of its inputs and the files it reads: two calls give equal answers.\n\nThe helpers it is built on, in the pack's own sub-packages:\n- `hscaffold.packs.typescript.toolchains.toolchain.TypeScriptToolchain`: `names()`, `commands_of(toolchain: str)`, `checks_of(changed_paths: Sequence[str])`, `hooks_of(path: str)` and `steps_of(config: HarnessConfig)`.\n- `hscaffold.packs.typescript.skeletons.skeleton.TypeScriptSkeleton`: `template_root() -> Path` and `files_of(folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`.\n- `hscaffold.packs.typescript.settings.setting_reader.SettingReader`, with `accepts(name: str) -> bool` and `settings_of(file: Path) -> List[PackSetting]`. Its subclasses are `setting_eslint.EslintSettingReader`, `setting_prettier.PrettierSettingReader` and `setting_tsconfig.TsconfigSettingReader`.\n- `hscaffold.packs.typescript.code_items.code_item_scanner.TypeScriptCodeItemScanner.items_of(path: str, source: str) -> List[CodeItem]`.\n\nModels and errors (T2.01): `PackDescription`, `PackRecognition(folders: List[str], package_manager: Optional[str])`, `SkeletonFile`, `ToolchainCommand`, `CiStep`, `PackSetting`, `PackRule(name, statement, enforcers)` and `CodeItem`, from `hscaffold.models.language_packs.<descriptions.description|recognitions.recognition|skeleton_files.skeleton_file|toolchain_commands.toolchain_command|ci_steps.ci_step|settings.setting|rules.rule|code_items.code_item>`. The errors `SELanguagePackToolchainUnknownError`, `SELanguagePackTargetOutsideError` and `SELanguagePackSettingsUnreadableError` take `(pack_id, cause, action)` and come from `hscaffold.models.language_packs.exceptions`. `HarnessConfig` comes from `hscaffold.models.config.harness_config.harness_config`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the generated TypeScript projects: each toolchain's commands and Playwright test pass",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packs/typescript/generated_projects/generated_project.py",
      "tests/packs/typescript/generated_projects/test_generated_project.py"
    ],
    "brief": "Write the end-to-end tests of the generated TypeScript project. These are acceptance criteria 1, 2, 4 and 5 of the ticket.\n\n1. `tests/packs/typescript/generated_projects/generated_project.py` holds one helper class, `GeneratedProject` (its own file, as `AGENT.md` asks of a helper class):\n   - `__init__(self, root: Path, toolchain: str) -> None` builds `self.pack = TypeScriptPack()`.\n   - `write(self, config: HarnessConfig) -> List[str]` renders every `SkeletonFile` of `self.pack.toolchain_skeleton(config, [\".\"], toolchain)`. It uses `TemplateRenderer([Template(id=f.template, version=\"1\", path=self.pack.templates_folder() / f.template) for f in files]).render(f.template, config).text`, writes each text to `root / f.target_path` (parents created, `encoding=\"utf-8\"`, `newline=\"\\n\"`) and returns the target paths.\n   - `command(self, name: str) -> List[str]` gives the arguments of the pack's command of that name for the toolchain.\n   - `run(self, arguments: Sequence[str], timeout_s: int) -> subprocess.CompletedProcess[str]` resolves `arguments[0]` with `shutil.which`, so that `pnpm.cmd` and `npm.cmd` run on Windows. It runs in `root` with `capture_output=True`, `text=True`, `encoding=\"utf-8\"` and `errors=\"replace\"`, and never uses `shell=True`.\n2. `tests/packs/typescript/generated_projects/test_generated_project.py` holds one class, `TestGeneratedProject`:\n   - The first test, `default` only, always runs and needs no Node. The written project holds `index.html`, `vite.config.ts`, `src/main.ts`, `eslint.config.js`, `.prettierrc.json`, `vitest.config.ts`, `playwright.config.ts` and `e2e/app.spec.ts`. Its `package.json` lists `vite`, `eslint`, `prettier`, `vitest` and `@playwright/test` among its `devDependencies`.\n   - The second test is parametrized over `default`, `npm` and `jest`, and is marked `@pytest.mark.timeout(1800)`. It runs only when the environment variable `HSCAFFOLD_NODE_PROJECTS` is `1`, and is otherwise skipped with a reason that names the variable. When the variable is `1`, a missing `node`, `pnpm` (for `default` and `jest`) or `npm`/`npx` (for `npm`) fails the test, naming the tool, rather than skipping it.\n   - It writes the project in `tmp_path`, then runs in order: the `install`, `format`, `lint`, `typecheck` and `test` commands of the toolchain, `<pm> run build` (`pnpm`, or `npm` for the `npm` toolchain), `<exec> playwright install chromium` (`pnpm exec`, or `npx` for `npm`), then the `e2e` command. Each must exit 0. On failure, the assertion message holds the command and the end of its stdout and stderr.\n   - For `jest`, the test output names Jest and holds no `vitest`. For `default` and `npm`, it names Vitest.\n\nSpecifications:\n- REQ-T02-03, criteria 1, 2 and 7, and its Tests section (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md): the project generated in a temporary folder passes its commands and its Playwright test, and browsers are installed by the CI job.\n- REQ-T02-05, criterion 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).\n- NFR-PLAT-09 (docs/specs/05-non-functional/platforms.md): the three systems are judged by CI.\n- I-T02-01, Tests (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the engine, not the pack, runs the commands.\n\nUse the `HarnessConfig` `HarnessConfig.model_validate({\"project\": {\"name\": \"demo\"}, \"languages\": [\"typescript\"], \"git\": {\"host\": \"github\"}, \"project-management\": {\"tool\": \"none\"}, \"ai-tools\": [{\"id\": \"claude-code\", \"scope\": \"project\"}]})`. The helper class and the tests follow the test rules of `AGENT.md`, with no mocks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.packs.typescript.typescript_pack` (file `src/hscaffold/packs/typescript/typescript_pack.py`), registered in `pyproject.toml` under `[project.entry-points.\"hscaffold.language_packs\"]` as `typescript = \"hscaffold.packs.typescript.typescript_pack:TypeScriptPack\"`.\n\n```python\nclass TypeScriptPack(LanguagePack):  # LanguagePack from hscaffold.packs.language_pack: INTERFACE_VERSION \"1\", OPERATIONS, COMMAND_NAMES, CONTRACT\n    ID: ClassVar[str] = \"typescript\"\n    NAME: ClassVar[str] = \"TypeScript\"\n    MARKER: ClassVar[str] = \"package.json\"\n    LOCK_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"pnpm-lock.yaml\", \"pnpm\"), (\"package-lock.json\", \"npm\"), (\"yarn.lock\", \"yarn\"), (\"bun.lock\", \"bun\"), (\"bun.lockb\", \"bun\"))\n    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = (\"eslint.config.*\", \".prettierrc\", \".prettierrc.json\", \".prettierrc.yaml\", \".prettierrc.yml\", \"tsconfig.json\", \"tsconfig.*.json\")\n    RULES: ClassVar[Tuple[PackRule, ...]] = (\n        PackRule(name=\"typescript-strict\", statement=\"TypeScript compiles in strict mode with no type error.\", enforcers=[\"pnpm run typecheck\"]),\n        PackRule(name=\"eslint-clean\", statement=\"ESLint reports no error.\", enforcers=[\"pnpm run lint\"]),\n        PackRule(name=\"prettier-formatted\", statement=\"Every file is formatted by Prettier.\", enforcers=[\"pnpm exec prettier --check .\"]),\n        PackRule(name=\"unit-tests-pass\", statement=\"The unit tests pass.\", enforcers=[\"pnpm run test\"]),\n        PackRule(name=\"e2e-tests-pass\", statement=\"The Playwright end-to-end tests pass.\", enforcers=[\"pnpm exec playwright test\"]),\n    )\n    INSTRUCTIONS: ClassVar[Dict[str, Tuple[str, ...]]]  # keys exactly \"planner\", \"worker\", \"reviewer\", each non-empty; the \"worker\" lines name `pnpm run lint`, `pnpm run typecheck` and `pnpm run test`\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...\n    def describe(self) -> PackDescription: ...\n    def recognise(self, folder: Path) -> Optional[PackRecognition]: ...\n    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: ...\n    def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...\n    def templates_folder(self) -> Path: ...\n    def commands(self, toolchain: str) -> List[ToolchainCommand]: ...\n    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...\n    def hook_commands(self, path: str) -> List[ToolchainCommand]: ...\n    def ci_steps(self, config: HarnessConfig) -> List[CiStep]: ...\n    def config_files(self) -> List[str]: ...\n    def read_settings(self, file: Path) -> List[PackSetting]: ...\n    def rules(self) -> List[PackRule]: ...\n    def agent_instructions(self, kind: str) -> List[str]: ...\n    def scan(self, path: str, source: str) -> List[CodeItem]: ...\n```\n\nBehaviour:\n- `__init__` calls `super().__init__()` with no argument, then sets `self.logger = logger if logger else getLogger(__name__)`. It builds `TypeScriptToolchain()`, `TypeScriptSkeleton()`, `[EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]` and `TypeScriptCodeItemScanner()`, never passing a logger. `TypeScriptPack()` takes no required argument.\n- `describe()` is `PackDescription(id=\"typescript\", name=\"TypeScript\", extensions=[\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\"], interface_version=self.INTERFACE_VERSION, toolchains=[\"default\", \"npm\", \"jest\"])`.\n- `recognise(folder)`:\n  - A folder that is not a directory gives `None`.\n  - When `folder/package.json` is a file, the folders are `[\".\"]`. Otherwise they are the names, sorted, of the direct sub-folders that hold a `package.json`, skipping `node_modules` and names starting with `.`. None gives `None`.\n  - The package manager is the first of `LOCK_FILES` found in `folder`, then in each owned folder in order. Failing that, it is the part before `@` of the `packageManager` field of the first owned `package.json`, an unreadable one ignored. Failing that, it is `None`.\n  - The result is `PackRecognition(folders=..., package_manager=...)`. Nothing is written.\n- `skeleton(config, folders)` is `toolchain_skeleton(config, folders, \"default\")`.\n- `toolchain_skeleton(config, folders, toolchain)` is `TypeScriptSkeleton.files_of(folders, toolchain)`. It raises `SELanguagePackToolchainUnknownError` and `SELanguagePackTargetOutsideError` (pack_id `typescript`).\n- `templates_folder()` is `TypeScriptSkeleton.template_root()`, that is `src/hscaffold/packs/typescript/templates`.\n- `commands`, `checks`, `hook_commands` and `ci_steps` are `TypeScriptToolchain.commands_of`, `checks_of`, `hooks_of` and `steps_of`:\n  - `default` and `jest`: install `[\"pnpm\",\"install\"]` HEAVY, format `[\"pnpm\",\"exec\",\"prettier\",\"--write\",\".\"]`, lint `[\"pnpm\",\"run\",\"lint\"]`, typecheck `[\"pnpm\",\"run\",\"typecheck\"]`, test `[\"pnpm\",\"run\",\"test\"]` HEAVY, e2e `[\"pnpm\",\"exec\",\"playwright\",\"test\"]` HEAVY.\n  - `npm`: `[\"npm\",\"install\"]`, `[\"npx\",\"prettier\",\"--write\",\".\"]`, `[\"npm\",\"run\",\"lint\"]`, `[\"npm\",\"run\",\"typecheck\"]`, `[\"npm\",\"run\",\"test\"]`, `[\"npx\",\"playwright\",\"test\"]`.\n  - Every `working_folder` is \".\". An undeclared toolchain raises `SELanguagePackToolchainUnknownError`.\n  - Hooks of a `.ts`, `.tsx`, `.mts`, `.cts` or `.vue` file are `format` `[\"pnpm\",\"exec\",\"prettier\",\"--write\",path]` and `lint` `[\"pnpm\",\"exec\",\"eslint\",path]`. Any other file gives `[]`.\n  - Checks give `[lint, typecheck, test]` of `default` when a changed path is such a file or a tool configuration. Otherwise they give `[]`.\n  - CI steps are install, lint, typecheck, test, build, playwright-browsers and e2e, each with `tool_versions={\"node\": \"22\", \"pnpm\": \"10\"}`.\n- `config_files()` is `list(CONFIG_PATTERNS)`.\n- `read_settings(file)` uses the first reader whose `accepts(file.name)` is true, through its `settings_of(file)`. No reader gives `[]`. It raises `SELanguagePackSettingsUnreadableError`.\n- `rules()` is `list(RULES)`.\n- `agent_instructions(kind)` is `list(INSTRUCTIONS.get(kind, ()))`.\n- `scan(path, source)` is `TypeScriptCodeItemScanner.items_of(path, source)`.\n- Every operation is a pure function of its inputs and the files it reads: two calls give equal answers.\n\nThe helpers it is built on, in the pack's own sub-packages:\n- `hscaffold.packs.typescript.toolchains.toolchain.TypeScriptToolchain`: `names()`, `commands_of(toolchain: str)`, `checks_of(changed_paths: Sequence[str])`, `hooks_of(path: str)` and `steps_of(config: HarnessConfig)`.\n- `hscaffold.packs.typescript.skeletons.skeleton.TypeScriptSkeleton`: `template_root() -> Path` and `files_of(folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`.\n- `hscaffold.packs.typescript.settings.setting_reader.SettingReader`, with `accepts(name: str) -> bool` and `settings_of(file: Path) -> List[PackSetting]`. Its subclasses are `setting_eslint.EslintSettingReader`, `setting_prettier.PrettierSettingReader` and `setting_tsconfig.TsconfigSettingReader`.\n- `hscaffold.packs.typescript.code_items.code_item_scanner.TypeScriptCodeItemScanner.items_of(path: str, source: str) -> List[CodeItem]`.\n\nModels and errors (T2.01): `PackDescription`, `PackRecognition(folders: List[str], package_manager: Optional[str])`, `SkeletonFile`, `ToolchainCommand`, `CiStep`, `PackSetting`, `PackRule(name, statement, enforcers)` and `CodeItem`, from `hscaffold.models.language_packs.<descriptions.description|recognitions.recognition|skeleton_files.skeleton_file|toolchain_commands.toolchain_command|ci_steps.ci_step|settings.setting|rules.rule|code_items.code_item>`. The errors `SELanguagePackToolchainUnknownError`, `SELanguagePackTargetOutsideError` and `SELanguagePackSettingsUnreadableError` take `(pack_id, cause, action)` and come from `hscaffold.models.language_packs.exceptions`. `HarnessConfig` comes from `hscaffold.models.config.harness_config.harness_config`.",
    "done_when": "`uv run pytest --collect-only -q tests/packs/typescript/generated_projects` fails only on the import of `hscaffold.packs.typescript.typescript_pack`, which is not written yet, and the test-writer reports it. `uv run ruff check tests/packs/typescript/generated_projects`, `uv run mypy tests/packs/typescript/generated_projects` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Module `hscaffold.packs.typescript.typescript_pack` (file `src/hscaffold/packs/typescript/typescript_pack.py`), registered in `pyproject.toml` under `[project.entry-points.\"hscaffold.language_packs\"]` as `typescript = \"hscaffold.packs.typescript.typescript_pack:TypeScriptPack\"`.\n\n```python\nclass TypeScriptPack(LanguagePack):  # LanguagePack from hscaffold.packs.language_pack: INTERFACE_VERSION \"1\", OPERATIONS, COMMAND_NAMES, CONTRACT\n    ID: ClassVar[str] = \"typescript\"\n    NAME: ClassVar[str] = \"TypeScript\"\n    MARKER: ClassVar[str] = \"package.json\"\n    LOCK_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"pnpm-lock.yaml\", \"pnpm\"), (\"package-lock.json\", \"npm\"), (\"yarn.lock\", \"yarn\"), (\"bun.lock\", \"bun\"), (\"bun.lockb\", \"bun\"))\n    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = (\"eslint.config.*\", \".prettierrc\", \".prettierrc.json\", \".prettierrc.yaml\", \".prettierrc.yml\", \"tsconfig.json\", \"tsconfig.*.json\")\n    RULES: ClassVar[Tuple[PackRule, ...]] = (\n        PackRule(name=\"typescript-strict\", statement=\"TypeScript compiles in strict mode with no type error.\", enforcers=[\"pnpm run typecheck\"]),\n        PackRule(name=\"eslint-clean\", statement=\"ESLint reports no error.\", enforcers=[\"pnpm run lint\"]),\n        PackRule(name=\"prettier-formatted\", statement=\"Every file is formatted by Prettier.\", enforcers=[\"pnpm exec prettier --check .\"]),\n        PackRule(name=\"unit-tests-pass\", statement=\"The unit tests pass.\", enforcers=[\"pnpm run test\"]),\n        PackRule(name=\"e2e-tests-pass\", statement=\"The Playwright end-to-end tests pass.\", enforcers=[\"pnpm exec playwright test\"]),\n    )\n    INSTRUCTIONS: ClassVar[Dict[str, Tuple[str, ...]]]  # keys exactly \"planner\", \"worker\", \"reviewer\", each non-empty; the \"worker\" lines name `pnpm run lint`, `pnpm run typecheck` and `pnpm run test`\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...\n    def describe(self) -> PackDescription: ...\n    def recognise(self, folder: Path) -> Optional[PackRecognition]: ...\n    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: ...\n    def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...\n    def templates_folder(self) -> Path: ...\n    def commands(self, toolchain: str) -> List[ToolchainCommand]: ...\n    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...\n    def hook_commands(self, path: str) -> List[ToolchainCommand]: ...\n    def ci_steps(self, config: HarnessConfig) -> List[CiStep]: ...\n    def config_files(self) -> List[str]: ...\n    def read_settings(self, file: Path) -> List[PackSetting]: ...\n    def rules(self) -> List[PackRule]: ...\n    def agent_instructions(self, kind: str) -> List[str]: ...\n    def scan(self, path: str, source: str) -> List[CodeItem]: ...\n```\n\nBehaviour:\n- `__init__` calls `super().__init__()` with no argument, then sets `self.logger = logger if logger else getLogger(__name__)`. It builds `TypeScriptToolchain()`, `TypeScriptSkeleton()`, `[EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]` and `TypeScriptCodeItemScanner()`, never passing a logger. `TypeScriptPack()` takes no required argument.\n- `describe()` is `PackDescription(id=\"typescript\", name=\"TypeScript\", extensions=[\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\"], interface_version=self.INTERFACE_VERSION, toolchains=[\"default\", \"npm\", \"jest\"])`.\n- `recognise(folder)`:\n  - A folder that is not a directory gives `None`.\n  - When `folder/package.json` is a file, the folders are `[\".\"]`. Otherwise they are the names, sorted, of the direct sub-folders that hold a `package.json`, skipping `node_modules` and names starting with `.`. None gives `None`.\n  - The package manager is the first of `LOCK_FILES` found in `folder`, then in each owned folder in order. Failing that, it is the part before `@` of the `packageManager` field of the first owned `package.json`, an unreadable one ignored. Failing that, it is `None`.\n  - The result is `PackRecognition(folders=..., package_manager=...)`. Nothing is written.\n- `skeleton(config, folders)` is `toolchain_skeleton(config, folders, \"default\")`.\n- `toolchain_skeleton(config, folders, toolchain)` is `TypeScriptSkeleton.files_of(folders, toolchain)`. It raises `SELanguagePackToolchainUnknownError` and `SELanguagePackTargetOutsideError` (pack_id `typescript`).\n- `templates_folder()` is `TypeScriptSkeleton.template_root()`, that is `src/hscaffold/packs/typescript/templates`.\n- `commands`, `checks`, `hook_commands` and `ci_steps` are `TypeScriptToolchain.commands_of`, `checks_of`, `hooks_of` and `steps_of`:\n  - `default` and `jest`: install `[\"pnpm\",\"install\"]` HEAVY, format `[\"pnpm\",\"exec\",\"prettier\",\"--write\",\".\"]`, lint `[\"pnpm\",\"run\",\"lint\"]`, typecheck `[\"pnpm\",\"run\",\"typecheck\"]`, test `[\"pnpm\",\"run\",\"test\"]` HEAVY, e2e `[\"pnpm\",\"exec\",\"playwright\",\"test\"]` HEAVY.\n  - `npm`: `[\"npm\",\"install\"]`, `[\"npx\",\"prettier\",\"--write\",\".\"]`, `[\"npm\",\"run\",\"lint\"]`, `[\"npm\",\"run\",\"typecheck\"]`, `[\"npm\",\"run\",\"test\"]`, `[\"npx\",\"playwright\",\"test\"]`.\n  - Every `working_folder` is \".\". An undeclared toolchain raises `SELanguagePackToolchainUnknownError`.\n  - Hooks of a `.ts`, `.tsx`, `.mts`, `.cts` or `.vue` file are `format` `[\"pnpm\",\"exec\",\"prettier\",\"--write\",path]` and `lint` `[\"pnpm\",\"exec\",\"eslint\",path]`. Any other file gives `[]`.\n  - Checks give `[lint, typecheck, test]` of `default` when a changed path is such a file or a tool configuration. Otherwise they give `[]`.\n  - CI steps are install, lint, typecheck, test, build, playwright-browsers and e2e, each with `tool_versions={\"node\": \"22\", \"pnpm\": \"10\"}`.\n- `config_files()` is `list(CONFIG_PATTERNS)`.\n- `read_settings(file)` uses the first reader whose `accepts(file.name)` is true, through its `settings_of(file)`. No reader gives `[]`. It raises `SELanguagePackSettingsUnreadableError`.\n- `rules()` is `list(RULES)`.\n- `agent_instructions(kind)` is `list(INSTRUCTIONS.get(kind, ()))`.\n- `scan(path, source)` is `TypeScriptCodeItemScanner.items_of(path, source)`.\n- Every operation is a pure function of its inputs and the files it reads: two calls give equal answers.\n\nThe helpers it is built on, in the pack's own sub-packages:\n- `hscaffold.packs.typescript.toolchains.toolchain.TypeScriptToolchain`: `names()`, `commands_of(toolchain: str)`, `checks_of(changed_paths: Sequence[str])`, `hooks_of(path: str)` and `steps_of(config: HarnessConfig)`.\n- `hscaffold.packs.typescript.skeletons.skeleton.TypeScriptSkeleton`: `template_root() -> Path` and `files_of(folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`.\n- `hscaffold.packs.typescript.settings.setting_reader.SettingReader`, with `accepts(name: str) -> bool` and `settings_of(file: Path) -> List[PackSetting]`. Its subclasses are `setting_eslint.EslintSettingReader`, `setting_prettier.PrettierSettingReader` and `setting_tsconfig.TsconfigSettingReader`.\n- `hscaffold.packs.typescript.code_items.code_item_scanner.TypeScriptCodeItemScanner.items_of(path: str, source: str) -> List[CodeItem]`.\n\nModels and errors (T2.01): `PackDescription`, `PackRecognition(folders: List[str], package_manager: Optional[str])`, `SkeletonFile`, `ToolchainCommand`, `CiStep`, `PackSetting`, `PackRule(name, statement, enforcers)` and `CodeItem`, from `hscaffold.models.language_packs.<descriptions.description|recognitions.recognition|skeleton_files.skeleton_file|toolchain_commands.toolchain_command|ci_steps.ci_step|settings.setting|rules.rule|code_items.code_item>`. The errors `SELanguagePackToolchainUnknownError`, `SELanguagePackTargetOutsideError` and `SELanguagePackSettingsUnreadableError` take `(pack_id, cause, action)` and come from `hscaffold.models.language_packs.exceptions`. `HarnessConfig` comes from `hscaffold.models.config.harness_config.harness_config`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "TypeScript toolchains: commands, checks, hooks and CI steps",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/packs/typescript/toolchains/__init__.py",
      "src/hscaffold/packs/typescript/toolchains/toolchain.py"
    ],
    "brief": "Write `TypeScriptToolchain` in `src/hscaffold/packs/typescript/toolchains/toolchain.py`, with an empty `toolchains/__init__.py`, exactly as the interface pins it, so that the tests of K01 (`tests/packs/typescript/toolchains/test_toolchain.py`) pass. Read those tests first.\n\nSpecifications:\n- REQ-T02-03, criteria 3, 5 and 6 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).\n- REQ-T02-05 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md): three toolchains, `default` first.\n- I-T02-01, `commands`, `checks`, `hook_commands`, `ci_steps` and Errors (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the pack holds no state, never prints, and runs nothing.\n\nRules (`AGENT.md`, with its Harness-Scaffold section first):\n- One class in the file, and constants as `ClassVar`s above `__init__`, listed under `Attributes:`.\n- Banners: the Internal helpers first, then the Public methods. Google docstrings with `Args:`, `Returns:` and `Raises:`.\n- Lazy logging with DEBUG for decisions, INFO for what was done, and ERROR just before the `raise`.\n- `typing` generics, never `|` unions, and the import groups under their comments.\n- Hold the command table as `ClassVar` data, built into new `ToolchainCommand`s on each call, and use `match`/`case` or a mapping rather than a chain of `if` on names.\n- Never import another pack.\n\nInterface (the tests and the code meet on it): Module `hscaffold.packs.typescript.toolchains.toolchain` (file `src/hscaffold/packs/typescript/toolchains/toolchain.py`, beside an empty `src/hscaffold/packs/typescript/toolchains/__init__.py`).\n\n```python\nclass TypeScriptToolchain:  # plain class, no base\n    PACK_ID: ClassVar[str] = \"typescript\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\"default\", \"npm\", \"jest\")\n    EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\")\n    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = (\"package.json\", \"tsconfig.json\", \"tsconfig.*.json\", \"eslint.config.*\", \".prettierrc\", \".prettierrc.*\", \"prettier.config.*\", \"vite.config.*\", \"vitest.config.*\", \"jest.config.*\", \"playwright.config.*\")\n    NODE_VERSION: ClassVar[str] = \"22\"\n    PNPM_VERSION: ClassVar[str] = \"10\"\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    def names(self) -> List[str]: ...  # [\"default\", \"npm\", \"jest\"]\n    def commands_of(self, toolchain: str) -> List[ToolchainCommand]: ...  # raises SELanguagePackToolchainUnknownError\n    def checks_of(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...\n    def hooks_of(self, path: str) -> List[ToolchainCommand]: ...\n    def steps_of(self, config: HarnessConfig) -> List[CiStep]: ...\n```\n\nThe models and errors it uses (T2.01, unchanged):\n- `ToolchainCommand(name: str, arguments: List[str], working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT)` from `hscaffold.models.language_packs.toolchain_commands.toolchain_command`.\n- `CostClass.HEAVY` / `CostClass.LIGHT` from `hscaffold.models.language_packs.enums`.\n- `CiStep(name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\")` from `hscaffold.models.language_packs.ci_steps.ci_step`.\n- `HarnessConfig` from `hscaffold.models.config.harness_config.harness_config`.\n- `SELanguagePackToolchainUnknownError(pack_id: str, cause: str, action: str)` from `hscaffold.models.language_packs.exceptions`. It has the attribute `pack_id`, and `str(error) == cause + \"\\n\" + action`.\n\nExact behaviour:\n- `commands_of(\"default\")` and `commands_of(\"jest\")`, in this order:\n  - `install` `[\"pnpm\",\"install\"]` HEAVY\n  - `format` `[\"pnpm\",\"exec\",\"prettier\",\"--write\",\".\"]` LIGHT\n  - `lint` `[\"pnpm\",\"run\",\"lint\"]` LIGHT\n  - `typecheck` `[\"pnpm\",\"run\",\"typecheck\"]` LIGHT\n  - `test` `[\"pnpm\",\"run\",\"test\"]` HEAVY\n  - `e2e` `[\"pnpm\",\"exec\",\"playwright\",\"test\"]` HEAVY\n  - Every `working_folder` is \".\".\n- `commands_of(\"npm\")`:\n  - `install` `[\"npm\",\"install\"]` HEAVY\n  - `format` `[\"npx\",\"prettier\",\"--write\",\".\"]` LIGHT\n  - `lint` `[\"npm\",\"run\",\"lint\"]` LIGHT\n  - `typecheck` `[\"npm\",\"run\",\"typecheck\"]` LIGHT\n  - `test` `[\"npm\",\"run\",\"test\"]` HEAVY\n  - `e2e` `[\"npx\",\"playwright\",\"test\"]` HEAVY\n- Any other name (exact match, no stripping) is logged at ERROR, then `SELanguagePackToolchainUnknownError(\"typescript\", f\"Unknown toolchain {toolchain!r}.\", \"Use one of the toolchains default, npm and jest.\")` is raised.\n- `checks_of(paths)`: each path has `\\\\` replaced by `/`. A path counts when no segment of it is `node_modules` and either its lower-cased name ends with one of `EXTENSIONS`, or its base name matches one of `CONFIG_PATTERNS` (`fnmatch.fnmatchcase`). When at least one path counts, the result is `[lint, typecheck, test]`, equal to those of `commands_of(\"default\")`. Otherwise it is `[]`.\n- `hooks_of(path)`: the path has `\\\\` replaced by `/`. When its lower-cased name ends with one of `EXTENSIONS`, the result is `[ToolchainCommand(name=\"format\", arguments=[\"pnpm\",\"exec\",\"prettier\",\"--write\",path]), ToolchainCommand(name=\"lint\", arguments=[\"pnpm\",\"exec\",\"eslint\",path])]`, both LIGHT with `working_folder` \".\". Otherwise it is `[]`.\n- `steps_of(config)`, independent of the config's content, in this order. Each is a `CiStep` with `tool_versions={\"node\": \"22\", \"pnpm\": \"10\"}` and `working_folder=\".\"`:\n  - `install` `[\"pnpm\",\"install\"]`\n  - `lint` `[\"pnpm\",\"run\",\"lint\"]`\n  - `typecheck` `[\"pnpm\",\"run\",\"typecheck\"]`\n  - `test` `[\"pnpm\",\"run\",\"test\"]`\n  - `build` `[\"pnpm\",\"run\",\"build\"]`\n  - `playwright-browsers` `[\"pnpm\",\"exec\",\"playwright\",\"install\",\"--with-deps\",\"chromium\"]`\n  - `e2e` `[\"pnpm\",\"exec\",\"playwright\",\"test\"]`\n- Every method is a pure function of its inputs: two calls give equal lists.",
    "done_when": "`uv run pytest tests/packs/typescript/toolchains -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/packs/typescript/toolchains`, `uv run ruff format --check src/hscaffold/packs/typescript/toolchains` and `uv run mypy src/hscaffold/packs/typescript/toolchains` pass.",
    "interface": "Module `hscaffold.packs.typescript.toolchains.toolchain` (file `src/hscaffold/packs/typescript/toolchains/toolchain.py`, beside an empty `src/hscaffold/packs/typescript/toolchains/__init__.py`).\n\n```python\nclass TypeScriptToolchain:  # plain class, no base\n    PACK_ID: ClassVar[str] = \"typescript\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\"default\", \"npm\", \"jest\")\n    EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\")\n    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = (\"package.json\", \"tsconfig.json\", \"tsconfig.*.json\", \"eslint.config.*\", \".prettierrc\", \".prettierrc.*\", \"prettier.config.*\", \"vite.config.*\", \"vitest.config.*\", \"jest.config.*\", \"playwright.config.*\")\n    NODE_VERSION: ClassVar[str] = \"22\"\n    PNPM_VERSION: ClassVar[str] = \"10\"\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    def names(self) -> List[str]: ...  # [\"default\", \"npm\", \"jest\"]\n    def commands_of(self, toolchain: str) -> List[ToolchainCommand]: ...  # raises SELanguagePackToolchainUnknownError\n    def checks_of(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...\n    def hooks_of(self, path: str) -> List[ToolchainCommand]: ...\n    def steps_of(self, config: HarnessConfig) -> List[CiStep]: ...\n```\n\nThe models and errors it uses (T2.01, unchanged):\n- `ToolchainCommand(name: str, arguments: List[str], working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT)` from `hscaffold.models.language_packs.toolchain_commands.toolchain_command`.\n- `CostClass.HEAVY` / `CostClass.LIGHT` from `hscaffold.models.language_packs.enums`.\n- `CiStep(name: str, arguments: List[str], tool_versions: Dict[str, str] = {}, working_folder: str = \".\")` from `hscaffold.models.language_packs.ci_steps.ci_step`.\n- `HarnessConfig` from `hscaffold.models.config.harness_config.harness_config`.\n- `SELanguagePackToolchainUnknownError(pack_id: str, cause: str, action: str)` from `hscaffold.models.language_packs.exceptions`. It has the attribute `pack_id`, and `str(error) == cause + \"\\n\" + action`.\n\nExact behaviour:\n- `commands_of(\"default\")` and `commands_of(\"jest\")`, in this order:\n  - `install` `[\"pnpm\",\"install\"]` HEAVY\n  - `format` `[\"pnpm\",\"exec\",\"prettier\",\"--write\",\".\"]` LIGHT\n  - `lint` `[\"pnpm\",\"run\",\"lint\"]` LIGHT\n  - `typecheck` `[\"pnpm\",\"run\",\"typecheck\"]` LIGHT\n  - `test` `[\"pnpm\",\"run\",\"test\"]` HEAVY\n  - `e2e` `[\"pnpm\",\"exec\",\"playwright\",\"test\"]` HEAVY\n  - Every `working_folder` is \".\".\n- `commands_of(\"npm\")`:\n  - `install` `[\"npm\",\"install\"]` HEAVY\n  - `format` `[\"npx\",\"prettier\",\"--write\",\".\"]` LIGHT\n  - `lint` `[\"npm\",\"run\",\"lint\"]` LIGHT\n  - `typecheck` `[\"npm\",\"run\",\"typecheck\"]` LIGHT\n  - `test` `[\"npm\",\"run\",\"test\"]` HEAVY\n  - `e2e` `[\"npx\",\"playwright\",\"test\"]` HEAVY\n- Any other name (exact match, no stripping) is logged at ERROR, then `SELanguagePackToolchainUnknownError(\"typescript\", f\"Unknown toolchain {toolchain!r}.\", \"Use one of the toolchains default, npm and jest.\")` is raised.\n- `checks_of(paths)`: each path has `\\\\` replaced by `/`. A path counts when no segment of it is `node_modules` and either its lower-cased name ends with one of `EXTENSIONS`, or its base name matches one of `CONFIG_PATTERNS` (`fnmatch.fnmatchcase`). When at least one path counts, the result is `[lint, typecheck, test]`, equal to those of `commands_of(\"default\")`. Otherwise it is `[]`.\n- `hooks_of(path)`: the path has `\\\\` replaced by `/`. When its lower-cased name ends with one of `EXTENSIONS`, the result is `[ToolchainCommand(name=\"format\", arguments=[\"pnpm\",\"exec\",\"prettier\",\"--write\",path]), ToolchainCommand(name=\"lint\", arguments=[\"pnpm\",\"exec\",\"eslint\",path])]`, both LIGHT with `working_folder` \".\". Otherwise it is `[]`.\n- `steps_of(config)`, independent of the config's content, in this order. Each is a `CiStep` with `tool_versions={\"node\": \"22\", \"pnpm\": \"10\"}` and `working_folder=\".\"`:\n  - `install` `[\"pnpm\",\"install\"]`\n  - `lint` `[\"pnpm\",\"run\",\"lint\"]`\n  - `typecheck` `[\"pnpm\",\"run\",\"typecheck\"]`\n  - `test` `[\"pnpm\",\"run\",\"test\"]`\n  - `build` `[\"pnpm\",\"run\",\"build\"]`\n  - `playwright-browsers` `[\"pnpm\",\"exec\",\"playwright\",\"install\",\"--with-deps\",\"chromium\"]`\n  - `e2e` `[\"pnpm\",\"exec\",\"playwright\",\"test\"]`\n- Every method is a pure function of its inputs: two calls give equal lists.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "TypeScript skeleton and its templates: Vite, ESLint, Prettier, Vitest or Jest, Playwright",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/packs/typescript/skeletons/__init__.py",
      "src/hscaffold/packs/typescript/skeletons/skeleton.py",
      "src/hscaffold/packs/typescript/templates/common/index.html.tpl",
      "src/hscaffold/packs/typescript/templates/common/gitignore.tpl",
      "src/hscaffold/packs/typescript/templates/common/prettierrc.json.tpl",
      "src/hscaffold/packs/typescript/templates/common/prettierignore.tpl",
      "src/hscaffold/packs/typescript/templates/common/eslint.config.js.tpl",
      "src/hscaffold/packs/typescript/templates/common/tsconfig.json.tpl",
      "src/hscaffold/packs/typescript/templates/common/vite.config.ts.tpl",
      "src/hscaffold/packs/typescript/templates/common/playwright.config.ts.tpl",
      "src/hscaffold/packs/typescript/templates/common/src/main.ts.tpl",
      "src/hscaffold/packs/typescript/templates/common/src/greeting.ts.tpl",
      "src/hscaffold/packs/typescript/templates/common/e2e/app.spec.ts.tpl",
      "src/hscaffold/packs/typescript/templates/vitest/package.json.tpl",
      "src/hscaffold/packs/typescript/templates/vitest/vitest.config.ts.tpl",
      "src/hscaffold/packs/typescript/templates/vitest/src/greeting.test.ts.tpl",
      "src/hscaffold/packs/typescript/templates/jest/package.json.tpl",
      "src/hscaffold/packs/typescript/templates/jest/jest.config.cjs.tpl",
      "src/hscaffold/packs/typescript/templates/jest/src/greeting.test.ts.tpl"
    ],
    "brief": "Write `TypeScriptSkeleton` in `src/hscaffold/packs/typescript/skeletons/skeleton.py`, with an empty `skeletons/__init__.py`, and the 17 templates listed in the files, so that the tests of K02 (`tests/packs/typescript/skeletons/test_skeleton.py`) pass. Read those tests first.\n\nSpecifications:\n- REQ-T02-03, criteria 1, 2 and 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).\n- REQ-T02-05, criterion 7 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).\n- I-T02-01, `skeleton` and Implementations (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).\n- The repository layout (docs/specs/03-technical/repository-layout.md).\n\nThe project the templates make:\n- It is a vanilla TypeScript Vite application, not Vue. The renderer reads `{{ lower.case.path }}` as a placeholder, so no template may hold `{{` but `{{ project.name }}`, which goes in `index.html`'s `<title>` only.\n- `src/greeting.ts` exports a pure `greeting(name: string): string`. `src/main.ts` renders a heading from it into `#app`.\n- `src/greeting.test.ts` tests `greeting`: with `import { describe, expect, it } from \"vitest\"` for Vitest, and with Jest's globals (`@types/jest`) through `ts-jest` for Jest.\n- `e2e/app.spec.ts` is a Playwright test that opens `/` and sees that heading.\n- `playwright.config.ts`, shared by the three toolchains so it names no package manager, has `testDir: \"e2e\"`, uses Chromium only, and starts `vite preview` on a fixed port (for example `npx vite preview --port 4173 --strictPort`) against the built `dist/`.\n- Vitest includes only `src/**/*.test.ts`, and Jest ignores `e2e/`, so that the unit runner never picks up the Playwright test.\n- ESLint is a flat `eslint.config.js` with `@eslint/js` and `typescript-eslint` recommended rules. It ignores `dist`, `coverage`, `playwright-report` and `test-results`.\n- `.prettierrc.json`, `.prettierignore` and `.gitignore` (`node_modules`, `dist`, `playwright-report`, `test-results`, `coverage`).\n- `tsconfig.json` is strict, and `typecheck` is `tsc --noEmit`, which passes on every file.\n- `package.json` is `\"private\": true` and `\"type\": \"module\"`, with the scripts `dev`, `build` (`tsc --noEmit && vite build`), `preview`, `lint` (`eslint .`), `typecheck`, `test` (`vitest run`, or `jest`) and `format` (`prettier --write .`). Its `devDependencies` are pinned to exact versions that you check pass together. Allow pnpm 10 to run the build scripts it needs (for example `\"pnpm\": {\"onlyBuiltDependencies\": [\"esbuild\"]}`).\n- Every generated file is already Prettier-formatted, so `prettier --check .` passes on it.\n- The template files carry `.tpl` so that no tool of this repository reads them, and `.gitignore` is `common/gitignore.tpl` so that git does not apply it here.\n\nCheck it for real:\n- Render the `default`, `npm` and `jest` skeletons into a scratch folder outside the repository, with a short script that uses `TypeScriptSkeleton`, `TemplateRenderer` and `Template`, and the config of the brief of K02.\n- In each, run `<pm> install`, `<pm> exec prettier --check .`, `<pm> run lint`, `<pm> run typecheck`, `<pm> run test` and `<pm> run build`, with pnpm for `default` and `jest` and npm for `npm`.\n- Where you can install Chromium, also run `<exec> playwright install chromium` and `<exec> playwright test`.\n- Report the versions you pinned, and the outcome of each command for each toolchain. Delete the scratch folders afterwards (TKT-27).\n\nRules (`AGENT.md`):\n- One class, with `ClassVar` constants listed under `Attributes:`, banners and Google docstrings.\n- Log lazily, at ERROR before each `raise`. Use `typing` generics and the import groups.\n- Never import another pack.\n\nInterface (the tests and the code meet on it): Module `hscaffold.packs.typescript.skeletons.skeleton` (file `src/hscaffold/packs/typescript/skeletons/skeleton.py`, beside an empty `skeletons/__init__.py`). Its templates are in `src/hscaffold/packs/typescript/templates/`.\n\n```python\nclass TypeScriptSkeleton:  # plain class, no base\n    PACK_ID: ClassVar[str] = \"typescript\"\n    TEMPLATES_FOLDER: ClassVar[str] = \"templates\"\n    COMMON_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = (  # (template name, target path), in this order\n        (\"common/index.html.tpl\", \"index.html\"),\n        (\"common/gitignore.tpl\", \".gitignore\"),\n        (\"common/prettierrc.json.tpl\", \".prettierrc.json\"),\n        (\"common/prettierignore.tpl\", \".prettierignore\"),\n        (\"common/eslint.config.js.tpl\", \"eslint.config.js\"),\n        (\"common/tsconfig.json.tpl\", \"tsconfig.json\"),\n        (\"common/vite.config.ts.tpl\", \"vite.config.ts\"),\n        (\"common/playwright.config.ts.tpl\", \"playwright.config.ts\"),\n        (\"common/src/main.ts.tpl\", \"src/main.ts\"),\n        (\"common/src/greeting.ts.tpl\", \"src/greeting.ts\"),\n        (\"common/e2e/app.spec.ts.tpl\", \"e2e/app.spec.ts\"),\n    )\n    RUNNER_FILES: ClassVar[Dict[str, Tuple[Tuple[str, str], ...]]] = {\n        \"vitest\": ((\"vitest/package.json.tpl\", \"package.json\"), (\"vitest/vitest.config.ts.tpl\", \"vitest.config.ts\"), (\"vitest/src/greeting.test.ts.tpl\", \"src/greeting.test.ts\")),\n        \"jest\": ((\"jest/package.json.tpl\", \"package.json\"), (\"jest/jest.config.cjs.tpl\", \"jest.config.cjs\"), (\"jest/src/greeting.test.ts.tpl\", \"src/greeting.test.ts\")),\n    }\n    TEST_RUNNERS: ClassVar[Dict[str, str]] = {\"default\": \"vitest\", \"npm\": \"vitest\", \"jest\": \"jest\"}\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    def template_root(self) -> Path: ...  # Path(__file__).resolve().parent.parent / \"templates\"\n    def files_of(self, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...\n```\n\nBehaviour of `files_of`:\n- A `toolchain` that is not a key of `TEST_RUNNERS` is logged at ERROR, then `SELanguagePackToolchainUnknownError(\"typescript\", f\"Unknown toolchain {toolchain!r}.\", \"Use one of the toolchains default, npm and jest.\")` is raised.\n- Each folder is stripped and its trailing `/` removed. It is refused with an ERROR log, then `SELanguagePackTargetOutsideError(\"typescript\", <cause naming the folder with !r>, <action>)`, when it is empty, absolute (it starts with `/` or a drive letter such as `C:`), holds a `\\\\`, or has a `..` segment. `.` is the project root.\n- For each folder in the given order, a repeated folder taken once: the files of `COMMON_FILES`, then those of `RUNNER_FILES[TEST_RUNNERS[toolchain]]`. Each is `SkeletonFile(target_path=target if folder == \".\" else f\"{folder}/{target}\", template=<template name>)`, its `kind` the default `ManagedFileKind.SKELETON`.\n- No folder gives `[]`. The method reads and writes no file, and two calls give equal lists.\n\nTemplates: each template name above is a file under `template_root()`, rendered by `hscaffold.managed.templates.template.TemplateRenderer(templates: Sequence[Template]).render(template_id: str, config: HarnessConfig) -> RenderedFile` (`.text`). `Template(id: str, version: str, path: Path)` comes from `hscaffold.models.managed.templates.template`. Placeholders are `{{ dotted.path }}` of `harness.yaml`. The only one the templates use is `{{ project.name }}`, in the `<title>` of `index.html`. Every rendered `package.json` is JSON with `\"private\": true` and the scripts `lint`, `typecheck`, `test` and `build`. Its `test` script runs `vitest run` for the `vitest` runner and `jest` for the `jest` runner.\n\nModels and errors (T2.01): `SkeletonFile(target_path: str, template: str, kind: ManagedFileKind = SKELETON)` from `hscaffold.models.language_packs.skeleton_files.skeleton_file`. `ManagedFileKind` comes from `hscaffold.models.managed.enums`. `SELanguagePackTargetOutsideError` and `SELanguagePackToolchainUnknownError(pack_id: str, cause: str, action: str)` come from `hscaffold.models.language_packs.exceptions`.",
    "done_when": "`uv run pytest tests/packs/typescript/skeletons -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/packs/typescript/skeletons`, `uv run ruff format --check src/hscaffold/packs/typescript/skeletons` and `uv run mypy src/hscaffold/packs/typescript/skeletons` pass. The three rendered projects pass install, Prettier check, lint, typecheck, test and build, and the Playwright test where Chromium could be installed, as the worker reports.",
    "interface": "Module `hscaffold.packs.typescript.skeletons.skeleton` (file `src/hscaffold/packs/typescript/skeletons/skeleton.py`, beside an empty `skeletons/__init__.py`). Its templates are in `src/hscaffold/packs/typescript/templates/`.\n\n```python\nclass TypeScriptSkeleton:  # plain class, no base\n    PACK_ID: ClassVar[str] = \"typescript\"\n    TEMPLATES_FOLDER: ClassVar[str] = \"templates\"\n    COMMON_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = (  # (template name, target path), in this order\n        (\"common/index.html.tpl\", \"index.html\"),\n        (\"common/gitignore.tpl\", \".gitignore\"),\n        (\"common/prettierrc.json.tpl\", \".prettierrc.json\"),\n        (\"common/prettierignore.tpl\", \".prettierignore\"),\n        (\"common/eslint.config.js.tpl\", \"eslint.config.js\"),\n        (\"common/tsconfig.json.tpl\", \"tsconfig.json\"),\n        (\"common/vite.config.ts.tpl\", \"vite.config.ts\"),\n        (\"common/playwright.config.ts.tpl\", \"playwright.config.ts\"),\n        (\"common/src/main.ts.tpl\", \"src/main.ts\"),\n        (\"common/src/greeting.ts.tpl\", \"src/greeting.ts\"),\n        (\"common/e2e/app.spec.ts.tpl\", \"e2e/app.spec.ts\"),\n    )\n    RUNNER_FILES: ClassVar[Dict[str, Tuple[Tuple[str, str], ...]]] = {\n        \"vitest\": ((\"vitest/package.json.tpl\", \"package.json\"), (\"vitest/vitest.config.ts.tpl\", \"vitest.config.ts\"), (\"vitest/src/greeting.test.ts.tpl\", \"src/greeting.test.ts\")),\n        \"jest\": ((\"jest/package.json.tpl\", \"package.json\"), (\"jest/jest.config.cjs.tpl\", \"jest.config.cjs\"), (\"jest/src/greeting.test.ts.tpl\", \"src/greeting.test.ts\")),\n    }\n    TEST_RUNNERS: ClassVar[Dict[str, str]] = {\"default\": \"vitest\", \"npm\": \"vitest\", \"jest\": \"jest\"}\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    def template_root(self) -> Path: ...  # Path(__file__).resolve().parent.parent / \"templates\"\n    def files_of(self, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...\n```\n\nBehaviour of `files_of`:\n- A `toolchain` that is not a key of `TEST_RUNNERS` is logged at ERROR, then `SELanguagePackToolchainUnknownError(\"typescript\", f\"Unknown toolchain {toolchain!r}.\", \"Use one of the toolchains default, npm and jest.\")` is raised.\n- Each folder is stripped and its trailing `/` removed. It is refused with an ERROR log, then `SELanguagePackTargetOutsideError(\"typescript\", <cause naming the folder with !r>, <action>)`, when it is empty, absolute (it starts with `/` or a drive letter such as `C:`), holds a `\\\\`, or has a `..` segment. `.` is the project root.\n- For each folder in the given order, a repeated folder taken once: the files of `COMMON_FILES`, then those of `RUNNER_FILES[TEST_RUNNERS[toolchain]]`. Each is `SkeletonFile(target_path=target if folder == \".\" else f\"{folder}/{target}\", template=<template name>)`, its `kind` the default `ManagedFileKind.SKELETON`.\n- No folder gives `[]`. The method reads and writes no file, and two calls give equal lists.\n\nTemplates: each template name above is a file under `template_root()`, rendered by `hscaffold.managed.templates.template.TemplateRenderer(templates: Sequence[Template]).render(template_id: str, config: HarnessConfig) -> RenderedFile` (`.text`). `Template(id: str, version: str, path: Path)` comes from `hscaffold.models.managed.templates.template`. Placeholders are `{{ dotted.path }}` of `harness.yaml`. The only one the templates use is `{{ project.name }}`, in the `<title>` of `index.html`. Every rendered `package.json` is JSON with `\"private\": true` and the scripts `lint`, `typecheck`, `test` and `build`. Its `test` script runs `vitest run` for the `vitest` runner and `jest` for the `jest` runner.\n\nModels and errors (T2.01): `SkeletonFile(target_path: str, template: str, kind: ManagedFileKind = SKELETON)` from `hscaffold.models.language_packs.skeleton_files.skeleton_file`. `ManagedFileKind` comes from `hscaffold.models.managed.enums`. `SELanguagePackTargetOutsideError` and `SELanguagePackToolchainUnknownError(pack_id: str, cause: str, action: str)` come from `hscaffold.models.language_packs.exceptions`.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "TypeScript settings readers: ESLint, Prettier and tsconfig become rules with file and line",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/packs/typescript/settings/__init__.py",
      "src/hscaffold/packs/typescript/settings/setting_reader.py",
      "src/hscaffold/packs/typescript/settings/setting_eslint.py",
      "src/hscaffold/packs/typescript/settings/setting_prettier.py",
      "src/hscaffold/packs/typescript/settings/setting_tsconfig.py"
    ],
    "brief": "Write the abstract `SettingReader` and its three readers in `src/hscaffold/packs/typescript/settings/`, with an empty `__init__.py`, one class per file, exactly as the interface pins them, so that the tests of K03 (`tests/packs/typescript/settings/`) pass. Read those tests first.\n\nSpecifications:\n- REQ-T02-03, criterion 4 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).\n- I-T02-01, `read_settings` and Errors (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): an unparsable file is an error that names the file and the line, and the pack never prints.\n\nNotes:\n- Put what the three readers share (reading the lines with `encoding=\"utf-8-sig\"` and `splitlines()`, the relative or base name of the file, and building the unreadable error after its ERROR log) in private helpers of the base. Its two abstract methods carry no body but their docstring.\n- The ESLint flat config is JavaScript. Do not evaluate it: scan it with a small tokenizer that skips comments and strings, tracks `{` `[` `(`, finds every `rules` key followed by `:` and `{`, and reads that object's entries. An unbalanced bracket or an unterminated string or comment is the unreadable error, at the line where it is detected.\n- For tsconfig, remove the comments and trailing commas outside strings and keep every newline, so that `json.loads` reports the right `lineno`.\n- For Prettier, use `yaml.safe_load` and the `problem_mark` of a `yaml.YAMLError`.\n- Never log a setting's value, only its key and the file (`AGENT.md`, Logging).\n- Follow `AGENT.md`: banners, Google docstrings with `Raises:`, `ClassVar` constants under `Attributes:`, `typing` generics with no `|`, import groups, `error` for a caught exception, and `raise ... from error`.\n\nInterface (the tests and the code meet on it): Package `hscaffold.packs.typescript.settings` (empty `src/hscaffold/packs/typescript/settings/__init__.py`).\n\n```python\n# hscaffold.packs.typescript.settings.setting_reader\nclass SettingReader(ABC):\n    PACK_ID: ClassVar[str] = \"typescript\"\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    @abstractmethod\n    def accepts(self, name: str) -> bool: ...  # name: a file's base name\n    @abstractmethod\n    def settings_of(self, file: Path) -> List[PackSetting]: ...  # raises SELanguagePackSettingsUnreadableError\n\n# hscaffold.packs.typescript.settings.setting_eslint\nclass EslintSettingReader(SettingReader):\n    COMMAND: ClassVar[str] = \"pnpm run lint\"\n\n# hscaffold.packs.typescript.settings.setting_prettier\nclass PrettierSettingReader(SettingReader):\n    COMMAND: ClassVar[str] = \"pnpm exec prettier --check .\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\".prettierrc\", \".prettierrc.json\", \".prettierrc.yaml\", \".prettierrc.yml\")\n\n# hscaffold.packs.typescript.settings.setting_tsconfig\nclass TsconfigSettingReader(SettingReader):\n    COMMAND: ClassVar[str] = \"pnpm run typecheck\"\n```\n\nCommon behaviour of `settings_of(file)`:\n- It reads the file as UTF-8, a byte-order mark accepted. Lines are 1-based, and `\\r\\n` and `\\n` give the same numbers.\n- `PackSetting(statement, file, line, command)` (from `hscaffold.models.language_packs.settings.setting`) has `file = file.as_posix()` for a relative path and `file.name` for an absolute one. `command` is the reader's `COMMAND`.\n- Settings come in the order they appear in the file.\n- A file that cannot be parsed or read is logged at ERROR, then `SELanguagePackSettingsUnreadableError(\"typescript\", cause, action)` is raised (from `hscaffold.models.language_packs.exceptions`). Its `cause` holds the file's name and `line <n>`, the 1-based line of the problem (1 for an unreadable file).\n\n`EslintSettingReader`:\n- `accepts(name)` is `fnmatch.fnmatchcase(name, \"eslint.config.*\")`.\n- `settings_of`: every entry of every `rules: { ... }` object. The key is quoted with `'` or `\"` or bare, and may hold letters, digits, `@`, `/` and `-`. The value is a severity: `\"warn\"`, `\"error\"`, `1` or `2`, or an array whose first item is one of them. `\"off\"` and `0` give no setting.\n- The statement is `f\"ESLint rule {rule} is set to {severity}.\"`, where severity is `warn` or `error` (1 is warn, 2 is error). The line is the key's line.\n- `//` and `/* */` comments, and the text of strings, are ignored when matching.\n- An unbalanced `{`, `[` or `(`, or an unterminated string or block comment, is unreadable. The line is that of the unclosed opener, or of the stray closer.\n\n`PrettierSettingReader`:\n- `accepts(name)` is `name in NAMES`.\n- `settings_of` parses with `yaml.safe_load` (JSON is YAML). An empty file gives `[]`. A top level that is not a mapping is unreadable at line 1. A parse error is unreadable at `problem_mark.line + 1`.\n- Each top-level key but `overrides` and `$schema` gives `f\"Prettier option {key} is {json.dumps(value)}.\"`. The line is the first line where the key appears as a mapping key.\n\n`TsconfigSettingReader`:\n- `accepts(name)` is `name == \"tsconfig.json\" or fnmatch.fnmatchcase(name, \"tsconfig.*.json\")`.\n- `settings_of` parses JSON with comments (`//`, `/* */`) and trailing commas, both removed outside strings and keeping the lines, then `json.loads`. A `JSONDecodeError` is unreadable at its `lineno`.\n- Each key of `compilerOptions` gives `f\"TypeScript compiler option {key} is {json.dumps(value)}.\"`. The line is the line of that key inside `compilerOptions`. No `compilerOptions` gives `[]`.",
    "done_when": "`uv run pytest tests/packs/typescript/settings -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/packs/typescript/settings`, `uv run ruff format --check src/hscaffold/packs/typescript/settings` and `uv run mypy src/hscaffold/packs/typescript/settings` pass.",
    "interface": "Package `hscaffold.packs.typescript.settings` (empty `src/hscaffold/packs/typescript/settings/__init__.py`).\n\n```python\n# hscaffold.packs.typescript.settings.setting_reader\nclass SettingReader(ABC):\n    PACK_ID: ClassVar[str] = \"typescript\"\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    @abstractmethod\n    def accepts(self, name: str) -> bool: ...  # name: a file's base name\n    @abstractmethod\n    def settings_of(self, file: Path) -> List[PackSetting]: ...  # raises SELanguagePackSettingsUnreadableError\n\n# hscaffold.packs.typescript.settings.setting_eslint\nclass EslintSettingReader(SettingReader):\n    COMMAND: ClassVar[str] = \"pnpm run lint\"\n\n# hscaffold.packs.typescript.settings.setting_prettier\nclass PrettierSettingReader(SettingReader):\n    COMMAND: ClassVar[str] = \"pnpm exec prettier --check .\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\".prettierrc\", \".prettierrc.json\", \".prettierrc.yaml\", \".prettierrc.yml\")\n\n# hscaffold.packs.typescript.settings.setting_tsconfig\nclass TsconfigSettingReader(SettingReader):\n    COMMAND: ClassVar[str] = \"pnpm run typecheck\"\n```\n\nCommon behaviour of `settings_of(file)`:\n- It reads the file as UTF-8, a byte-order mark accepted. Lines are 1-based, and `\\r\\n` and `\\n` give the same numbers.\n- `PackSetting(statement, file, line, command)` (from `hscaffold.models.language_packs.settings.setting`) has `file = file.as_posix()` for a relative path and `file.name` for an absolute one. `command` is the reader's `COMMAND`.\n- Settings come in the order they appear in the file.\n- A file that cannot be parsed or read is logged at ERROR, then `SELanguagePackSettingsUnreadableError(\"typescript\", cause, action)` is raised (from `hscaffold.models.language_packs.exceptions`). Its `cause` holds the file's name and `line <n>`, the 1-based line of the problem (1 for an unreadable file).\n\n`EslintSettingReader`:\n- `accepts(name)` is `fnmatch.fnmatchcase(name, \"eslint.config.*\")`.\n- `settings_of`: every entry of every `rules: { ... }` object. The key is quoted with `'` or `\"` or bare, and may hold letters, digits, `@`, `/` and `-`. The value is a severity: `\"warn\"`, `\"error\"`, `1` or `2`, or an array whose first item is one of them. `\"off\"` and `0` give no setting.\n- The statement is `f\"ESLint rule {rule} is set to {severity}.\"`, where severity is `warn` or `error` (1 is warn, 2 is error). The line is the key's line.\n- `//` and `/* */` comments, and the text of strings, are ignored when matching.\n- An unbalanced `{`, `[` or `(`, or an unterminated string or block comment, is unreadable. The line is that of the unclosed opener, or of the stray closer.\n\n`PrettierSettingReader`:\n- `accepts(name)` is `name in NAMES`.\n- `settings_of` parses with `yaml.safe_load` (JSON is YAML). An empty file gives `[]`. A top level that is not a mapping is unreadable at line 1. A parse error is unreadable at `problem_mark.line + 1`.\n- Each top-level key but `overrides` and `$schema` gives `f\"Prettier option {key} is {json.dumps(value)}.\"`. The line is the first line where the key appears as a mapping key.\n\n`TsconfigSettingReader`:\n- `accepts(name)` is `name == \"tsconfig.json\" or fnmatch.fnmatchcase(name, \"tsconfig.*.json\")`.\n- `settings_of` parses JSON with comments (`//`, `/* */`) and trailing commas, both removed outside strings and keeping the lines, then `json.loads`. A `JSONDecodeError` is unreadable at its `lineno`.\n- Each key of `compilerOptions` gives `f\"TypeScript compiler option {key} is {json.dumps(value)}.\"`. The line is the line of that key inside `compilerOptions`. No `compilerOptions` gives `[]`.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "TypeScript code item scanner: classes, functions, routes and gaps",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/packs/typescript/code_items/__init__.py",
      "src/hscaffold/packs/typescript/code_items/code_item_scanner.py"
    ],
    "brief": "Write `TypeScriptCodeItemScanner` in `src/hscaffold/packs/typescript/code_items/code_item_scanner.py`, with an empty `code_items/__init__.py`, exactly as the interface pins it, so that the tests of K04 (`tests/packs/typescript/code_items/test_code_item_scanner.py`) pass. Read those tests first.\n\nSpecifications:\n- I-T02-01, `scan` (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the code items found (classes, functions, routes) for the retro-spec coverage, and a file it cannot parse reported as a gap, never a failure.\n- REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md).\n\nNotes:\n- Use no parser library (the engine's dependencies stay `typer`, `pydantic`, `pyyaml` and `rich`). Write a small single-pass tokenizer that blanks comments and the contents of string and template literals, keeping every newline, and tracks the bracket depth and the line of each opener.\n- Match the declarations on the blanked text with compiled patterns held as `ClassVar`s. Report only declarations at class-body depth 0, so that methods are left out.\n- For `.vue`, cut out the `<script ...>` blocks and keep the line offset.\n- Log at DEBUG the decisions, at INFO the count found, and at WARNING a gap. Follow `AGENT.md`: banners, Google docstrings, `typing` generics with no `|`, import groups, and no module-level code.\n\nInterface (the tests and the code meet on it): Module `hscaffold.packs.typescript.code_items.code_item_scanner` (file `src/hscaffold/packs/typescript/code_items/code_item_scanner.py`, beside an empty `code_items/__init__.py`).\n\n```python\nclass TypeScriptCodeItemScanner:  # plain class, no base\n    EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\")\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    def items_of(self, path: str, source: str) -> List[CodeItem]: ...\n```\n\n`CodeItem(kind: CodeItemKind, name: str, file: str, line: int)` comes from `hscaffold.models.language_packs.code_items.code_item`. `CodeItemKind.CLASS`, `FUNCTION`, `GAP` and `ROUTE` come from `hscaffold.models.language_packs.enums`.\n\nBehaviour of `items_of`:\n- `file` is the path with `\\\\` replaced by `/`. Lines are 1-based, and `\\r\\n` and `\\n` give the same numbers.\n- A path whose lower-cased name does not end with one of `EXTENSIONS` gives `[]`.\n- In a `.vue` file only the text of its `<script ...>` blocks is scanned, with the line numbers of the whole file. A `.vue` with no script gives `[]`.\n- `//` and `/* */` comments, and the text of `'`, `\"` and backtick literals, are ignored.\n- `class Name`, with an optional `export`, `default` or `abstract`, gives `CLASS` `Name`.\n- `function name` (optional `export`, `default`, `async`, and the generator `*`) gives `FUNCTION` `name`.\n- `const|let|var name = (async )?(...) =>` or `= (async )?function` gives `FUNCTION` `name`.\n- Methods inside a class body are not reported.\n- In a file whose path has a `router` segment or whose name starts with `router`, an object entry `path: '<route>'` (with `'`, `\"` or a backtick with no `${`) gives `ROUTE` named `<route>`.\n- Items are sorted by line, then by their place in the line.\n- An unbalanced `{`, `(` or `[`, a stray closer, or an unterminated string or block comment gives exactly `[CodeItem(kind=CodeItemKind.GAP, name=<one sentence naming the problem>, file=file, line=<line where detected>)]`. It is logged at WARNING and never raised.\n- The method is a pure function: two calls give equal lists.",
    "done_when": "`uv run pytest tests/packs/typescript/code_items -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/packs/typescript/code_items`, `uv run ruff format --check src/hscaffold/packs/typescript/code_items` and `uv run mypy src/hscaffold/packs/typescript/code_items` pass.",
    "interface": "Module `hscaffold.packs.typescript.code_items.code_item_scanner` (file `src/hscaffold/packs/typescript/code_items/code_item_scanner.py`, beside an empty `code_items/__init__.py`).\n\n```python\nclass TypeScriptCodeItemScanner:  # plain class, no base\n    EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\")\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...  # self.logger = logger if logger else getLogger(__name__)\n    def items_of(self, path: str, source: str) -> List[CodeItem]: ...\n```\n\n`CodeItem(kind: CodeItemKind, name: str, file: str, line: int)` comes from `hscaffold.models.language_packs.code_items.code_item`. `CodeItemKind.CLASS`, `FUNCTION`, `GAP` and `ROUTE` come from `hscaffold.models.language_packs.enums`.\n\nBehaviour of `items_of`:\n- `file` is the path with `\\\\` replaced by `/`. Lines are 1-based, and `\\r\\n` and `\\n` give the same numbers.\n- A path whose lower-cased name does not end with one of `EXTENSIONS` gives `[]`.\n- In a `.vue` file only the text of its `<script ...>` blocks is scanned, with the line numbers of the whole file. A `.vue` with no script gives `[]`.\n- `//` and `/* */` comments, and the text of `'`, `\"` and backtick literals, are ignored.\n- `class Name`, with an optional `export`, `default` or `abstract`, gives `CLASS` `Name`.\n- `function name` (optional `export`, `default`, `async`, and the generator `*`) gives `FUNCTION` `name`.\n- `const|let|var name = (async )?(...) =>` or `= (async )?function` gives `FUNCTION` `name`.\n- Methods inside a class body are not reported.\n- In a file whose path has a `router` segment or whose name starts with `router`, an object entry `path: '<route>'` (with `'`, `\"` or a backtick with no `${`) gives `ROUTE` named `<route>`.\n- Items are sorted by line, then by their place in the line.\n- An unbalanced `{`, `(` or `[`, a stray closer, or an unterminated string or block comment gives exactly `[CodeItem(kind=CodeItemKind.GAP, name=<one sentence naming the problem>, file=file, line=<line where detected>)]`. It is logged at WARNING and never raised.\n- The method is a pure function: two calls give equal lists.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "The TypeScriptPack facade and its entry point",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K06",
      "K07",
      "K08",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/packs/typescript/typescript_pack.py",
      "pyproject.toml",
      "uv.lock"
    ],
    "brief": "Write `TypeScriptPack` in `src/hscaffold/packs/typescript/typescript_pack.py`, exactly as the interface pins it. It implements the twelve operations of `LanguagePack` (`src/hscaffold/packs/language_pack.py`, T2.01) by delegating to the helpers built by K07 to K10: read their code first. Then register it in `pyproject.toml` with a new table, keeping every other line:\n\n```toml\n[project.entry-points.\"hscaffold.language_packs\"]\ntypescript = \"hscaffold.packs.typescript.typescript_pack:TypeScriptPack\"\n```\n\nThen run `uv lock` and `uv sync`, so that `uv.lock` stays in step and the editable install exposes the entry point to the registry and to the contract suite of `tests/contracts/language_packs/`.\n\nSpecifications:\n- REQ-T02-03 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).\n- REQ-T02-05 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).\n- REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md) and D3 (docs/specs/06-decisions/product/d3-language-packs.md).\n- I-T02-01, all sections (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).\n- The repository layout (docs/specs/03-technical/repository-layout.md): a pack imports the engine's interfaces, never another pack.\n\nRules (`AGENT.md`):\n- Store the logger after `super().__init__()`, and never pass a logger to the helpers or to the base.\n- `RULES` and `INSTRUCTIONS` are `ClassVar` data. Write the instruction lines in plain British English, with no em dash.\n- `recognise` reads `package.json` with `encoding=\"utf-8\"`, and catches `OSError` and `json.JSONDecodeError` as `error`, at WARNING.\n- Banners, Google docstrings (`Args:`, `Returns:`, `Raises:`), lazy logs, `typing` generics with no `|`, and import groups.\n\nInterface (the tests and the code meet on it): Module `hscaffold.packs.typescript.typescript_pack` (file `src/hscaffold/packs/typescript/typescript_pack.py`), registered in `pyproject.toml` under `[project.entry-points.\"hscaffold.language_packs\"]` as `typescript = \"hscaffold.packs.typescript.typescript_pack:TypeScriptPack\"`.\n\n```python\nclass TypeScriptPack(LanguagePack):  # LanguagePack from hscaffold.packs.language_pack: INTERFACE_VERSION \"1\", OPERATIONS, COMMAND_NAMES, CONTRACT\n    ID: ClassVar[str] = \"typescript\"\n    NAME: ClassVar[str] = \"TypeScript\"\n    MARKER: ClassVar[str] = \"package.json\"\n    LOCK_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"pnpm-lock.yaml\", \"pnpm\"), (\"package-lock.json\", \"npm\"), (\"yarn.lock\", \"yarn\"), (\"bun.lock\", \"bun\"), (\"bun.lockb\", \"bun\"))\n    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = (\"eslint.config.*\", \".prettierrc\", \".prettierrc.json\", \".prettierrc.yaml\", \".prettierrc.yml\", \"tsconfig.json\", \"tsconfig.*.json\")\n    RULES: ClassVar[Tuple[PackRule, ...]] = (\n        PackRule(name=\"typescript-strict\", statement=\"TypeScript compiles in strict mode with no type error.\", enforcers=[\"pnpm run typecheck\"]),\n        PackRule(name=\"eslint-clean\", statement=\"ESLint reports no error.\", enforcers=[\"pnpm run lint\"]),\n        PackRule(name=\"prettier-formatted\", statement=\"Every file is formatted by Prettier.\", enforcers=[\"pnpm exec prettier --check .\"]),\n        PackRule(name=\"unit-tests-pass\", statement=\"The unit tests pass.\", enforcers=[\"pnpm run test\"]),\n        PackRule(name=\"e2e-tests-pass\", statement=\"The Playwright end-to-end tests pass.\", enforcers=[\"pnpm exec playwright test\"]),\n    )\n    INSTRUCTIONS: ClassVar[Dict[str, Tuple[str, ...]]]  # keys exactly \"planner\", \"worker\", \"reviewer\", each non-empty; the \"worker\" lines name `pnpm run lint`, `pnpm run typecheck` and `pnpm run test`\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...\n    def describe(self) -> PackDescription: ...\n    def recognise(self, folder: Path) -> Optional[PackRecognition]: ...\n    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: ...\n    def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...\n    def templates_folder(self) -> Path: ...\n    def commands(self, toolchain: str) -> List[ToolchainCommand]: ...\n    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...\n    def hook_commands(self, path: str) -> List[ToolchainCommand]: ...\n    def ci_steps(self, config: HarnessConfig) -> List[CiStep]: ...\n    def config_files(self) -> List[str]: ...\n    def read_settings(self, file: Path) -> List[PackSetting]: ...\n    def rules(self) -> List[PackRule]: ...\n    def agent_instructions(self, kind: str) -> List[str]: ...\n    def scan(self, path: str, source: str) -> List[CodeItem]: ...\n```\n\nBehaviour:\n- `__init__` calls `super().__init__()` with no argument, then sets `self.logger = logger if logger else getLogger(__name__)`. It builds `TypeScriptToolchain()`, `TypeScriptSkeleton()`, `[EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]` and `TypeScriptCodeItemScanner()`, never passing a logger. `TypeScriptPack()` takes no required argument.\n- `describe()` is `PackDescription(id=\"typescript\", name=\"TypeScript\", extensions=[\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\"], interface_version=self.INTERFACE_VERSION, toolchains=[\"default\", \"npm\", \"jest\"])`.\n- `recognise(folder)`:\n  - A folder that is not a directory gives `None`.\n  - When `folder/package.json` is a file, the folders are `[\".\"]`. Otherwise they are the names, sorted, of the direct sub-folders that hold a `package.json`, skipping `node_modules` and names starting with `.`. None gives `None`.\n  - The package manager is the first of `LOCK_FILES` found in `folder`, then in each owned folder in order. Failing that, it is the part before `@` of the `packageManager` field of the first owned `package.json`, an unreadable one ignored. Failing that, it is `None`.\n  - The result is `PackRecognition(folders=..., package_manager=...)`. Nothing is written.\n- `skeleton(config, folders)` is `toolchain_skeleton(config, folders, \"default\")`.\n- `toolchain_skeleton(config, folders, toolchain)` is `TypeScriptSkeleton.files_of(folders, toolchain)`. It raises `SELanguagePackToolchainUnknownError` and `SELanguagePackTargetOutsideError` (pack_id `typescript`).\n- `templates_folder()` is `TypeScriptSkeleton.template_root()`, that is `src/hscaffold/packs/typescript/templates`.\n- `commands`, `checks`, `hook_commands` and `ci_steps` are `TypeScriptToolchain.commands_of`, `checks_of`, `hooks_of` and `steps_of`:\n  - `default` and `jest`: install `[\"pnpm\",\"install\"]` HEAVY, format `[\"pnpm\",\"exec\",\"prettier\",\"--write\",\".\"]`, lint `[\"pnpm\",\"run\",\"lint\"]`, typecheck `[\"pnpm\",\"run\",\"typecheck\"]`, test `[\"pnpm\",\"run\",\"test\"]` HEAVY, e2e `[\"pnpm\",\"exec\",\"playwright\",\"test\"]` HEAVY.\n  - `npm`: `[\"npm\",\"install\"]`, `[\"npx\",\"prettier\",\"--write\",\".\"]`, `[\"npm\",\"run\",\"lint\"]`, `[\"npm\",\"run\",\"typecheck\"]`, `[\"npm\",\"run\",\"test\"]`, `[\"npx\",\"playwright\",\"test\"]`.\n  - Every `working_folder` is \".\". An undeclared toolchain raises `SELanguagePackToolchainUnknownError`.\n  - Hooks of a `.ts`, `.tsx`, `.mts`, `.cts` or `.vue` file are `format` `[\"pnpm\",\"exec\",\"prettier\",\"--write\",path]` and `lint` `[\"pnpm\",\"exec\",\"eslint\",path]`. Any other file gives `[]`.\n  - Checks give `[lint, typecheck, test]` of `default` when a changed path is such a file or a tool configuration. Otherwise they give `[]`.\n  - CI steps are install, lint, typecheck, test, build, playwright-browsers and e2e, each with `tool_versions={\"node\": \"22\", \"pnpm\": \"10\"}`.\n- `config_files()` is `list(CONFIG_PATTERNS)`.\n- `read_settings(file)` uses the first reader whose `accepts(file.name)` is true, through its `settings_of(file)`. No reader gives `[]`. It raises `SELanguagePackSettingsUnreadableError`.\n- `rules()` is `list(RULES)`.\n- `agent_instructions(kind)` is `list(INSTRUCTIONS.get(kind, ()))`.\n- `scan(path, source)` is `TypeScriptCodeItemScanner.items_of(path, source)`.\n- Every operation is a pure function of its inputs and the files it reads: two calls give equal answers.\n\nThe helpers it is built on, in the pack's own sub-packages:\n- `hscaffold.packs.typescript.toolchains.toolchain.TypeScriptToolchain`: `names()`, `commands_of(toolchain: str)`, `checks_of(changed_paths: Sequence[str])`, `hooks_of(path: str)` and `steps_of(config: HarnessConfig)`.\n- `hscaffold.packs.typescript.skeletons.skeleton.TypeScriptSkeleton`: `template_root() -> Path` and `files_of(folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`.\n- `hscaffold.packs.typescript.settings.setting_reader.SettingReader`, with `accepts(name: str) -> bool` and `settings_of(file: Path) -> List[PackSetting]`. Its subclasses are `setting_eslint.EslintSettingReader`, `setting_prettier.PrettierSettingReader` and `setting_tsconfig.TsconfigSettingReader`.\n- `hscaffold.packs.typescript.code_items.code_item_scanner.TypeScriptCodeItemScanner.items_of(path: str, source: str) -> List[CodeItem]`.\n\nModels and errors (T2.01): `PackDescription`, `PackRecognition(folders: List[str], package_manager: Optional[str])`, `SkeletonFile`, `ToolchainCommand`, `CiStep`, `PackSetting`, `PackRule(name, statement, enforcers)` and `CodeItem`, from `hscaffold.models.language_packs.<descriptions.description|recognitions.recognition|skeleton_files.skeleton_file|toolchain_commands.toolchain_command|ci_steps.ci_step|settings.setting|rules.rule|code_items.code_item>`. The errors `SELanguagePackToolchainUnknownError`, `SELanguagePackTargetOutsideError` and `SELanguagePackSettingsUnreadableError` take `(pack_id, cause, action)` and come from `hscaffold.models.language_packs.exceptions`. `HarnessConfig` comes from `hscaffold.models.config.harness_config.harness_config`.",
    "done_when": "`uv sync` succeeds. `uv run pytest tests/packs tests/contracts/language_packs tests/registry tests/packaging -n 2` passes, with the generated-project command test skipped. `HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/packs/typescript/generated_projects -n 2` passes on a machine with Node 22, pnpm 10 and npm. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/packs/typescript tests/packs/typescript`, `uv run ruff format --check src/hscaffold/packs/typescript` and `uv run mypy src/hscaffold/packs/typescript tests/packs/typescript` pass.",
    "interface": "Module `hscaffold.packs.typescript.typescript_pack` (file `src/hscaffold/packs/typescript/typescript_pack.py`), registered in `pyproject.toml` under `[project.entry-points.\"hscaffold.language_packs\"]` as `typescript = \"hscaffold.packs.typescript.typescript_pack:TypeScriptPack\"`.\n\n```python\nclass TypeScriptPack(LanguagePack):  # LanguagePack from hscaffold.packs.language_pack: INTERFACE_VERSION \"1\", OPERATIONS, COMMAND_NAMES, CONTRACT\n    ID: ClassVar[str] = \"typescript\"\n    NAME: ClassVar[str] = \"TypeScript\"\n    MARKER: ClassVar[str] = \"package.json\"\n    LOCK_FILES: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"pnpm-lock.yaml\", \"pnpm\"), (\"package-lock.json\", \"npm\"), (\"yarn.lock\", \"yarn\"), (\"bun.lock\", \"bun\"), (\"bun.lockb\", \"bun\"))\n    CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = (\"eslint.config.*\", \".prettierrc\", \".prettierrc.json\", \".prettierrc.yaml\", \".prettierrc.yml\", \"tsconfig.json\", \"tsconfig.*.json\")\n    RULES: ClassVar[Tuple[PackRule, ...]] = (\n        PackRule(name=\"typescript-strict\", statement=\"TypeScript compiles in strict mode with no type error.\", enforcers=[\"pnpm run typecheck\"]),\n        PackRule(name=\"eslint-clean\", statement=\"ESLint reports no error.\", enforcers=[\"pnpm run lint\"]),\n        PackRule(name=\"prettier-formatted\", statement=\"Every file is formatted by Prettier.\", enforcers=[\"pnpm exec prettier --check .\"]),\n        PackRule(name=\"unit-tests-pass\", statement=\"The unit tests pass.\", enforcers=[\"pnpm run test\"]),\n        PackRule(name=\"e2e-tests-pass\", statement=\"The Playwright end-to-end tests pass.\", enforcers=[\"pnpm exec playwright test\"]),\n    )\n    INSTRUCTIONS: ClassVar[Dict[str, Tuple[str, ...]]]  # keys exactly \"planner\", \"worker\", \"reviewer\", each non-empty; the \"worker\" lines name `pnpm run lint`, `pnpm run typecheck` and `pnpm run test`\n\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...\n    def describe(self) -> PackDescription: ...\n    def recognise(self, folder: Path) -> Optional[PackRecognition]: ...\n    def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]: ...\n    def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]: ...\n    def templates_folder(self) -> Path: ...\n    def commands(self, toolchain: str) -> List[ToolchainCommand]: ...\n    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]: ...\n    def hook_commands(self, path: str) -> List[ToolchainCommand]: ...\n    def ci_steps(self, config: HarnessConfig) -> List[CiStep]: ...\n    def config_files(self) -> List[str]: ...\n    def read_settings(self, file: Path) -> List[PackSetting]: ...\n    def rules(self) -> List[PackRule]: ...\n    def agent_instructions(self, kind: str) -> List[str]: ...\n    def scan(self, path: str, source: str) -> List[CodeItem]: ...\n```\n\nBehaviour:\n- `__init__` calls `super().__init__()` with no argument, then sets `self.logger = logger if logger else getLogger(__name__)`. It builds `TypeScriptToolchain()`, `TypeScriptSkeleton()`, `[EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]` and `TypeScriptCodeItemScanner()`, never passing a logger. `TypeScriptPack()` takes no required argument.\n- `describe()` is `PackDescription(id=\"typescript\", name=\"TypeScript\", extensions=[\".ts\", \".tsx\", \".mts\", \".cts\", \".vue\"], interface_version=self.INTERFACE_VERSION, toolchains=[\"default\", \"npm\", \"jest\"])`.\n- `recognise(folder)`:\n  - A folder that is not a directory gives `None`.\n  - When `folder/package.json` is a file, the folders are `[\".\"]`. Otherwise they are the names, sorted, of the direct sub-folders that hold a `package.json`, skipping `node_modules` and names starting with `.`. None gives `None`.\n  - The package manager is the first of `LOCK_FILES` found in `folder`, then in each owned folder in order. Failing that, it is the part before `@` of the `packageManager` field of the first owned `package.json`, an unreadable one ignored. Failing that, it is `None`.\n  - The result is `PackRecognition(folders=..., package_manager=...)`. Nothing is written.\n- `skeleton(config, folders)` is `toolchain_skeleton(config, folders, \"default\")`.\n- `toolchain_skeleton(config, folders, toolchain)` is `TypeScriptSkeleton.files_of(folders, toolchain)`. It raises `SELanguagePackToolchainUnknownError` and `SELanguagePackTargetOutsideError` (pack_id `typescript`).\n- `templates_folder()` is `TypeScriptSkeleton.template_root()`, that is `src/hscaffold/packs/typescript/templates`.\n- `commands`, `checks`, `hook_commands` and `ci_steps` are `TypeScriptToolchain.commands_of`, `checks_of`, `hooks_of` and `steps_of`:\n  - `default` and `jest`: install `[\"pnpm\",\"install\"]` HEAVY, format `[\"pnpm\",\"exec\",\"prettier\",\"--write\",\".\"]`, lint `[\"pnpm\",\"run\",\"lint\"]`, typecheck `[\"pnpm\",\"run\",\"typecheck\"]`, test `[\"pnpm\",\"run\",\"test\"]` HEAVY, e2e `[\"pnpm\",\"exec\",\"playwright\",\"test\"]` HEAVY.\n  - `npm`: `[\"npm\",\"install\"]`, `[\"npx\",\"prettier\",\"--write\",\".\"]`, `[\"npm\",\"run\",\"lint\"]`, `[\"npm\",\"run\",\"typecheck\"]`, `[\"npm\",\"run\",\"test\"]`, `[\"npx\",\"playwright\",\"test\"]`.\n  - Every `working_folder` is \".\". An undeclared toolchain raises `SELanguagePackToolchainUnknownError`.\n  - Hooks of a `.ts`, `.tsx`, `.mts`, `.cts` or `.vue` file are `format` `[\"pnpm\",\"exec\",\"prettier\",\"--write\",path]` and `lint` `[\"pnpm\",\"exec\",\"eslint\",path]`. Any other file gives `[]`.\n  - Checks give `[lint, typecheck, test]` of `default` when a changed path is such a file or a tool configuration. Otherwise they give `[]`.\n  - CI steps are install, lint, typecheck, test, build, playwright-browsers and e2e, each with `tool_versions={\"node\": \"22\", \"pnpm\": \"10\"}`.\n- `config_files()` is `list(CONFIG_PATTERNS)`.\n- `read_settings(file)` uses the first reader whose `accepts(file.name)` is true, through its `settings_of(file)`. No reader gives `[]`. It raises `SELanguagePackSettingsUnreadableError`.\n- `rules()` is `list(RULES)`.\n- `agent_instructions(kind)` is `list(INSTRUCTIONS.get(kind, ()))`.\n- `scan(path, source)` is `TypeScriptCodeItemScanner.items_of(path, source)`.\n- Every operation is a pure function of its inputs and the files it reads: two calls give equal answers.\n\nThe helpers it is built on, in the pack's own sub-packages:\n- `hscaffold.packs.typescript.toolchains.toolchain.TypeScriptToolchain`: `names()`, `commands_of(toolchain: str)`, `checks_of(changed_paths: Sequence[str])`, `hooks_of(path: str)` and `steps_of(config: HarnessConfig)`.\n- `hscaffold.packs.typescript.skeletons.skeleton.TypeScriptSkeleton`: `template_root() -> Path` and `files_of(folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`.\n- `hscaffold.packs.typescript.settings.setting_reader.SettingReader`, with `accepts(name: str) -> bool` and `settings_of(file: Path) -> List[PackSetting]`. Its subclasses are `setting_eslint.EslintSettingReader`, `setting_prettier.PrettierSettingReader` and `setting_tsconfig.TsconfigSettingReader`.\n- `hscaffold.packs.typescript.code_items.code_item_scanner.TypeScriptCodeItemScanner.items_of(path: str, source: str) -> List[CodeItem]`.\n\nModels and errors (T2.01): `PackDescription`, `PackRecognition(folders: List[str], package_manager: Optional[str])`, `SkeletonFile`, `ToolchainCommand`, `CiStep`, `PackSetting`, `PackRule(name, statement, enforcers)` and `CodeItem`, from `hscaffold.models.language_packs.<descriptions.description|recognitions.recognition|skeleton_files.skeleton_file|toolchain_commands.toolchain_command|ci_steps.ci_step|settings.setting|rules.rule|code_items.code_item>`. The errors `SELanguagePackToolchainUnknownError`, `SELanguagePackTargetOutsideError` and `SELanguagePackSettingsUnreadableError` take `(pack_id, cause, action)` and come from `hscaffold.models.language_packs.exceptions`. `HarnessConfig` comes from `hscaffold.models.config.harness_config.harness_config`.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "CI job that runs the generated TypeScript projects on Windows, macOS and Linux",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K08"
    ],
    "files": [
      ".github/workflows/ci.yml",
      "tests/ci/workflows/test_ci_workflow.py"
    ],
    "brief": "Add a job `typescript-pack` to `.github/workflows/ci.yml`, leaving the other jobs unchanged. It runs the generated-project tests of K06 on the three systems with Node, pnpm and Chromium, so that ticket criterion 2 is judged by CI.\n\nSpecifications:\n- NFR-PLAT-09 (docs/specs/05-non-functional/platforms.md): CI runs the tests on Windows, macOS and Linux, and a red job blocks the merge.\n- REQ-T02-03, criterion 2 and Tests (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md): browsers for Playwright are installed by the CI job.\n\nThe job:\n- `name: TypeScript pack · ${{ matrix.os }}`, `runs-on: ${{ matrix.os }}`, `timeout-minutes: 40`, and `strategy.fail-fast: false` with the matrix `os: [ubuntu-latest, macos-latest, windows-latest]`.\n- `env: HSCAFFOLD_NODE_PROJECTS: \"1\"`.\n- Steps:\n  1. `actions/checkout@v5`.\n  2. `astral-sh/setup-uv@v6` with `python-version: \"3.11\"` and `enable-cache: true`.\n  3. `pnpm/action-setup@v4` with `version: 10`.\n  4. `actions/setup-node@v4` with `node-version: 22`.\n  5. `uv sync --locked`.\n  6. On `ubuntu-latest` only (`if: runner.os == 'Linux'`), the system libraries of Chromium: `npx --yes playwright@<the exact @playwright/test version pinned in src/hscaffold/packs/typescript/templates/vitest/package.json.tpl> install-deps chromium`.\n  7. `uv run pytest tests/packs/typescript -n 2`.\n- Keep the file's style: two-space YAML, the comment header updated with one line that says what the new job does (T2.03).\n- The `checks` job leaves `HSCAFFOLD_NODE_PROJECTS` unset, so the command runs are skipped there and run here only.",
    "done_when": "`python3 -c \"import yaml,sys; d=yaml.safe_load(open('.github/workflows/ci.yml',encoding='utf-8')); j=d['jobs']['typescript-pack']; assert j['env']['HSCAFFOLD_NODE_PROJECTS']=='1'; assert j['strategy']['matrix']['os']==['ubuntu-latest','macos-latest','windows-latest']\"` exits 0, and `uv run pytest tests/packaging/freeze -n 2` passes.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "README of the TypeScript pack",
    "agent": "doc-writer",
    "depends_on": [
      "K11"
    ],
    "files": [
      "src/hscaffold/packs/typescript/README.md",
      "src/hscaffold/packs/typescript/.graphify/graph.svg",
      "src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Rewrite `src/hscaffold/packs/typescript/README.md`, now a stub, to the shape of the root README, following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/packs/typescript`. If graphify is missing, write `> No code graph: <why>` as the skill says.\n\nSay:\n- What the pack is: the TypeScript language pack of I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and REQ-T02-03 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md), registered as the entry point `typescript` of `hscaffold.language_packs` (REQ-T02-01, docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md).\n- Its three toolchains: `default` (pnpm, Vitest), `npm` and `jest`, with a table of their commands and the end-to-end command listed apart (REQ-T02-05, docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md; D39, docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md). Mark the Proposed items as such.\n- How it works, folder by folder: `typescript_pack.py`, `toolchains/`, `skeletons/` and `templates/` (`common/`, `vitest/`, `jest/`), `settings/` and `code_items/`.\n- A Mermaid diagram of the facade and its helpers.\n- The generated project and how to run its tests (`HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/packs/typescript/generated_projects -n 2`).\n- The Node 22 and pnpm 10 versions its CI steps state.\n\nRead the code first and state only what it does. Write plain British English with no em dash, and every link relative to the README. Do not touch the container READMEs `src/hscaffold/packs/README.md` and `src/hscaffold/README.md`: `ticket_tree.py integrate` redraws them.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/packs/typescript` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "README of the CI workflows: the TypeScript pack job",
    "agent": "doc-writer",
    "depends_on": [
      "K12"
    ],
    "files": [
      ".github/workflows/README.md",
      ".github/workflows/.graphify/graph.svg",
      ".github/workflows/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update `.github/workflows/README.md` for the new `typescript-pack` job of `ci.yml`, following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Keep everything else.\n\nSay:\n- What the job runs: `tests/packs/typescript` with `HSCAFFOLD_NODE_PROJECTS=1`, on Windows, macOS and Linux, with Node 22 and pnpm 10, and the Chromium system libraries installed on Linux.\n- Why the job exists: NFR-PLAT-09 (docs/specs/05-non-functional/platforms.md), and REQ-T02-03, criterion 2 and Tests (docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).\n- Why the `checks` job skips those command runs.\n\nAdd the job to the README's Mermaid diagram, and redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder .github/workflows`. If graphify is missing, write `> No code graph: <why>`. Read `ci.yml` first and state only what it does. Write plain British English with no em dash, and every link relative to the README.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` prints nothing.",
    "interface": "",
    "wave": 4
  }
]
```

</details>
