# 🎫 T2.03: TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Adds the TypeScript language pack: a Vite project skeleton with ESLint, Prettier, Vitest (or Jest) and Playwright.
- Declares three toolchains, `default` (pnpm, Vitest), `npm` and `jest`, each with its commands, and refuses an unknown one.
- Turns ESLint, Prettier and `tsconfig` settings into rules with their file and line, and lists the declarations of `.ts`, `.tsx` and `.vue` files.
- Registers the pack as an entry point and adds a CI job that installs, lints, tests, builds and runs Playwright on each generated project.

## 🏗️ How it works

1. **Registration:** the pack is an entry point of the `hscaffold.language_packs` group, in [`pyproject.toml:23`](../../../pyproject.toml#L23), so the contract suite picks it up.
2. **The facade:** `TypeScriptPack` builds one toolchain helper, one skeleton builder, three setting readers and one scanner, in [`src/hscaffold/packs/typescript/typescript_pack.py:111-125`](../../../src/hscaffold/packs/typescript/typescript_pack.py#L111-L125). Each operation delegates to one of them.
3. **Description and toolchains:** [`src/hscaffold/packs/typescript/typescript_pack.py:197`](../../../src/hscaffold/packs/typescript/typescript_pack.py#L197) describes the pack. The command tables (pnpm, npm, with jest reusing pnpm) are in [`src/hscaffold/packs/typescript/toolchains/toolchain.py:53-76`](../../../src/hscaffold/packs/typescript/toolchains/toolchain.py#L53-L76), and `commands_of` reads them at [`src/hscaffold/packs/typescript/toolchains/toolchain.py:129`](../../../src/hscaffold/packs/typescript/toolchains/toolchain.py#L129).
4. **Checks and hooks:** `checks_of` filters the default commands to lint, typecheck and test, and counts a path only if it is not under `node_modules` ([`src/hscaffold/packs/typescript/toolchains/toolchain.py:99`](../../../src/hscaffold/packs/typescript/toolchains/toolchain.py#L99), [`:155`](../../../src/hscaffold/packs/typescript/toolchains/toolchain.py#L155)). `hooks_of` gives Prettier for an owned file ([`:171`](../../../src/hscaffold/packs/typescript/toolchains/toolchain.py#L171)), and `steps_of` the CI steps with the Node and pnpm versions ([`:190`](../../../src/hscaffold/packs/typescript/toolchains/toolchain.py#L190)).
5. **Recognition:** `recognise` finds owned folders by `package.json`, then the lock file and the manager field decide the toolchain ([`src/hscaffold/packs/typescript/typescript_pack.py:211`](../../../src/hscaffold/packs/typescript/typescript_pack.py#L211), helpers at [`:132`](../../../src/hscaffold/packs/typescript/typescript_pack.py#L132), [`:155`](../../../src/hscaffold/packs/typescript/typescript_pack.py#L155), [`:172`](../../../src/hscaffold/packs/typescript/typescript_pack.py#L172)).
6. **Skeleton:** `toolchain_skeleton` ([`src/hscaffold/packs/typescript/typescript_pack.py:244`](../../../src/hscaffold/packs/typescript/typescript_pack.py#L244)) calls `files_of`, which cleans each folder, drops repeats and pairs the common templates with the runner's templates ([`src/hscaffold/packs/typescript/skeletons/skeleton.py:105`](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py#L105)). The templates are under [`src/hscaffold/packs/typescript/templates/`](../../../src/hscaffold/packs/typescript/templates/).
7. **Settings:** `read_settings` ([`src/hscaffold/packs/typescript/typescript_pack.py:324`](../../../src/hscaffold/packs/typescript/typescript_pack.py#L324)) picks the reader that accepts the file name: ESLint by a tokenizer and a walk of the `rules` object ([`src/hscaffold/packs/typescript/settings/setting_eslint.py:78`](../../../src/hscaffold/packs/typescript/settings/setting_eslint.py#L78), [`:219`](../../../src/hscaffold/packs/typescript/settings/setting_eslint.py#L219)), Prettier from YAML key nodes ([`src/hscaffold/packs/typescript/settings/setting_prettier.py:56`](../../../src/hscaffold/packs/typescript/settings/setting_prettier.py#L56)), `tsconfig` by blanking comments then `json.loads` ([`src/hscaffold/packs/typescript/settings/setting_tsconfig.py:40`](../../../src/hscaffold/packs/typescript/settings/setting_tsconfig.py#L40), [`:150`](../../../src/hscaffold/packs/typescript/settings/setting_tsconfig.py#L150)).
8. **Code items:** `scan` ([`src/hscaffold/packs/typescript/typescript_pack.py:362`](../../../src/hscaffold/packs/typescript/typescript_pack.py#L362)) calls `items_of` ([`src/hscaffold/packs/typescript/code_items/code_item_scanner.py:316`](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py#L316)). The tokenizer blanks comments and literals ([`:129`](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py#L129)), then declarations outside class bodies are matched ([`:258`](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py#L258)).
9. **CI:** the `typescript-pack` job follows the scope job, then runs the pack tests on two workers and the generated projects in one process ([`.github/workflows/ci.yml:187-219`](../../../.github/workflows/ci.yml#L187-L219)).
10. **Generated-project test:** it checks the Node tools once, then runs each command in order, and the Playwright test ([`tests/packs/typescript/generated_projects/test_generated_project.py:49`](../../../tests/packs/typescript/generated_projects/test_generated_project.py#L49)).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/.graphify/GRAPH_REPORT.md`](../../../.github/workflows/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +58 | −49 |
| [`.github/workflows/.graphify/graph.svg`](../../../.github/workflows/.graphify/graph.svg) | Modified | 🔄 generated | +2017 | −1217 |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Modified | [20](../../../.github/workflows/README.md#L20), [57-62](../../../.github/workflows/README.md#L57), [79](../../../.github/workflows/README.md#L79), [89-98](../../../.github/workflows/README.md#L89), [103](../../../.github/workflows/README.md#L103), [106](../../../.github/workflows/README.md#L106), [130](../../../.github/workflows/README.md#L130), [160-161](../../../.github/workflows/README.md#L160) | +23 | −5 |
| [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml) | Modified | [10](../../../.github/workflows/ci.yml#L10), [186-219](../../../.github/workflows/ci.yml#L186) | +35 | −0 |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [23](../../../pyproject.toml#L23) | +1 | −0 |
| [`src/hscaffold/packs/typescript/README.md`](../../../src/hscaffold/packs/typescript/README.md) | Modified | [1-3](../../../src/hscaffold/packs/typescript/README.md#L1), [5-11](../../../src/hscaffold/packs/typescript/README.md#L5), [13-219](../../../src/hscaffold/packs/typescript/README.md#L13) | +217 | −3 |
| [`src/hscaffold/packs/typescript/code_items/code_item_scanner.py`](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py) | Added | [1-346](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py#L1) | +346 | −0 |
| [`src/hscaffold/packs/typescript/settings/__init__.py`](../../../src/hscaffold/packs/typescript/settings/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/packs/typescript/settings/setting_eslint.py`](../../../src/hscaffold/packs/typescript/settings/setting_eslint.py) | Added | [1-250](../../../src/hscaffold/packs/typescript/settings/setting_eslint.py#L1) | +250 | −0 |
| [`src/hscaffold/packs/typescript/settings/setting_prettier.py`](../../../src/hscaffold/packs/typescript/settings/setting_prettier.py) | Added | [1-100](../../../src/hscaffold/packs/typescript/settings/setting_prettier.py#L1) | +100 | −0 |
| [`src/hscaffold/packs/typescript/settings/setting_reader.py`](../../../src/hscaffold/packs/typescript/settings/setting_reader.py) | Added | [1-112](../../../src/hscaffold/packs/typescript/settings/setting_reader.py#L1) | +112 | −0 |
| [`src/hscaffold/packs/typescript/settings/setting_tsconfig.py`](../../../src/hscaffold/packs/typescript/settings/setting_tsconfig.py) | Added | [1-185](../../../src/hscaffold/packs/typescript/settings/setting_tsconfig.py#L1) | +185 | −0 |
| [`src/hscaffold/packs/typescript/skeletons/__init__.py`](../../../src/hscaffold/packs/typescript/skeletons/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/packs/typescript/skeletons/skeleton.py`](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py) | Added | [1-138](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py#L1) | +138 | −0 |
| [`src/hscaffold/packs/typescript/templates/common/e2e/app.spec.ts.tpl`](../../../src/hscaffold/packs/typescript/templates/common/e2e/app.spec.ts.tpl) | Added | [1-6](../../../src/hscaffold/packs/typescript/templates/common/e2e/app.spec.ts.tpl#L1) | +6 | −0 |
| [`src/hscaffold/packs/typescript/templates/common/eslint.config.js.tpl`](../../../src/hscaffold/packs/typescript/templates/common/eslint.config.js.tpl) | Added | [1-12](../../../src/hscaffold/packs/typescript/templates/common/eslint.config.js.tpl#L1) | +12 | −0 |
| [`src/hscaffold/packs/typescript/templates/common/gitignore.tpl`](../../../src/hscaffold/packs/typescript/templates/common/gitignore.tpl) | Added | [1-5](../../../src/hscaffold/packs/typescript/templates/common/gitignore.tpl#L1) | +5 | −0 |
| [`src/hscaffold/packs/typescript/templates/common/index.html.tpl`](../../../src/hscaffold/packs/typescript/templates/common/index.html.tpl) | Added | [1-12](../../../src/hscaffold/packs/typescript/templates/common/index.html.tpl#L1) | +12 | −0 |
| [`src/hscaffold/packs/typescript/templates/common/playwright.config.ts.tpl`](../../../src/hscaffold/packs/typescript/templates/common/playwright.config.ts.tpl) | Added | [1-12](../../../src/hscaffold/packs/typescript/templates/common/playwright.config.ts.tpl#L1) | +12 | −0 |
| [`src/hscaffold/packs/typescript/templates/common/prettierignore.tpl`](../../../src/hscaffold/packs/typescript/templates/common/prettierignore.tpl) | Added | [1-7](../../../src/hscaffold/packs/typescript/templates/common/prettierignore.tpl#L1) | +7 | −0 |
| [`src/hscaffold/packs/typescript/templates/common/prettierrc.json.tpl`](../../../src/hscaffold/packs/typescript/templates/common/prettierrc.json.tpl) | Added | [1-5](../../../src/hscaffold/packs/typescript/templates/common/prettierrc.json.tpl#L1) | +5 | −0 |
| [`src/hscaffold/packs/typescript/templates/common/src/greeting.ts.tpl`](../../../src/hscaffold/packs/typescript/templates/common/src/greeting.ts.tpl) | Added | [1-3](../../../src/hscaffold/packs/typescript/templates/common/src/greeting.ts.tpl#L1) | +3 | −0 |
| [`src/hscaffold/packs/typescript/templates/common/src/main.ts.tpl`](../../../src/hscaffold/packs/typescript/templates/common/src/main.ts.tpl) | Added | [1-8](../../../src/hscaffold/packs/typescript/templates/common/src/main.ts.tpl#L1) | +8 | −0 |
| [`src/hscaffold/packs/typescript/templates/common/tsconfig.json.tpl`](../../../src/hscaffold/packs/typescript/templates/common/tsconfig.json.tpl) | Added | [1-14](../../../src/hscaffold/packs/typescript/templates/common/tsconfig.json.tpl#L1) | +14 | −0 |
| [`src/hscaffold/packs/typescript/templates/common/vite.config.ts.tpl`](../../../src/hscaffold/packs/typescript/templates/common/vite.config.ts.tpl) | Added | [1-3](../../../src/hscaffold/packs/typescript/templates/common/vite.config.ts.tpl#L1) | +3 | −0 |
| [`src/hscaffold/packs/typescript/templates/jest/jest.config.cjs.tpl`](../../../src/hscaffold/packs/typescript/templates/jest/jest.config.cjs.tpl) | Added | [1-5](../../../src/hscaffold/packs/typescript/templates/jest/jest.config.cjs.tpl#L1) | +5 | −0 |
| [`src/hscaffold/packs/typescript/templates/jest/package.json.tpl`](../../../src/hscaffold/packs/typescript/templates/jest/package.json.tpl) | Added | [1-31](../../../src/hscaffold/packs/typescript/templates/jest/package.json.tpl#L1) | +31 | −0 |
| [`src/hscaffold/packs/typescript/templates/jest/src/greeting.test.ts.tpl`](../../../src/hscaffold/packs/typescript/templates/jest/src/greeting.test.ts.tpl) | Added | [1-7](../../../src/hscaffold/packs/typescript/templates/jest/src/greeting.test.ts.tpl#L1) | +7 | −0 |
| [`src/hscaffold/packs/typescript/templates/vitest/package.json.tpl`](../../../src/hscaffold/packs/typescript/templates/vitest/package.json.tpl) | Added | [1-29](../../../src/hscaffold/packs/typescript/templates/vitest/package.json.tpl#L1) | +29 | −0 |
| [`src/hscaffold/packs/typescript/templates/vitest/src/greeting.test.ts.tpl`](../../../src/hscaffold/packs/typescript/templates/vitest/src/greeting.test.ts.tpl) | Added | [1-8](../../../src/hscaffold/packs/typescript/templates/vitest/src/greeting.test.ts.tpl#L1) | +8 | −0 |
| [`src/hscaffold/packs/typescript/templates/vitest/vitest.config.ts.tpl`](../../../src/hscaffold/packs/typescript/templates/vitest/vitest.config.ts.tpl) | Added | [1-5](../../../src/hscaffold/packs/typescript/templates/vitest/vitest.config.ts.tpl#L1) | +5 | −0 |
| [`src/hscaffold/packs/typescript/toolchains/__init__.py`](../../../src/hscaffold/packs/typescript/toolchains/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/packs/typescript/toolchains/toolchain.py`](../../../src/hscaffold/packs/typescript/toolchains/toolchain.py) | Added | [1-208](../../../src/hscaffold/packs/typescript/toolchains/toolchain.py#L1) | +208 | −0 |
| [`src/hscaffold/packs/typescript/typescript_pack.py`](../../../src/hscaffold/packs/typescript/typescript_pack.py) | Added | [1-372](../../../src/hscaffold/packs/typescript/typescript_pack.py#L1) | +372 | −0 |
| [`tests/ci/workflows/test_ci_workflow.py`](../../../tests/ci/workflows/test_ci_workflow.py) | Modified | [166-173](../../../tests/ci/workflows/test_ci_workflow.py#L166) | +8 | −1 |
| [`tests/packs/typescript/code_items/test_code_item_scanner.py`](../../../tests/packs/typescript/code_items/test_code_item_scanner.py) | Added | [1-126](../../../tests/packs/typescript/code_items/test_code_item_scanner.py#L1) | +126 | −0 |
| [`tests/packs/typescript/generated_projects/generated_project.py`](../../../tests/packs/typescript/generated_projects/generated_project.py) | Added | [1-51](../../../tests/packs/typescript/generated_projects/generated_project.py#L1) | +51 | −0 |
| [`tests/packs/typescript/generated_projects/test_generated_project.py`](../../../tests/packs/typescript/generated_projects/test_generated_project.py) | Added | [1-85](../../../tests/packs/typescript/generated_projects/test_generated_project.py#L1) | +85 | −0 |
| [`tests/packs/typescript/settings/test_setting_eslint.py`](../../../tests/packs/typescript/settings/test_setting_eslint.py) | Added | [1-116](../../../tests/packs/typescript/settings/test_setting_eslint.py#L1) | +116 | −0 |
| [`tests/packs/typescript/settings/test_setting_prettier.py`](../../../tests/packs/typescript/settings/test_setting_prettier.py) | Added | [1-127](../../../tests/packs/typescript/settings/test_setting_prettier.py#L1) | +127 | −0 |
| [`tests/packs/typescript/settings/test_setting_tsconfig.py`](../../../tests/packs/typescript/settings/test_setting_tsconfig.py) | Added | [1-98](../../../tests/packs/typescript/settings/test_setting_tsconfig.py#L1) | +98 | −0 |
| [`tests/packs/typescript/skeletons/test_skeleton.py`](../../../tests/packs/typescript/skeletons/test_skeleton.py) | Added | [1-172](../../../tests/packs/typescript/skeletons/test_skeleton.py#L1) | +172 | −0 |
| [`tests/packs/typescript/toolchains/test_toolchain.py`](../../../tests/packs/typescript/toolchains/test_toolchain.py) | Added | [1-145](../../../tests/packs/typescript/toolchains/test_toolchain.py#L1) | +145 | −0 |
| [`tests/packs/typescript/typescript_pack/test_typescript_pack_contract.py`](../../../tests/packs/typescript/typescript_pack/test_typescript_pack_contract.py) | Added | [1-79](../../../tests/packs/typescript/typescript_pack/test_typescript_pack_contract.py#L1) | +79 | −0 |
| [`tests/packs/typescript/typescript_pack/test_typescript_pack_description.py`](../../../tests/packs/typescript/typescript_pack/test_typescript_pack_description.py) | Added | [1-74](../../../tests/packs/typescript/typescript_pack/test_typescript_pack_description.py#L1) | +74 | −0 |
| [`tests/packs/typescript/typescript_pack/test_typescript_pack_operations.py`](../../../tests/packs/typescript/typescript_pack/test_typescript_pack_operations.py) | Added | [1-139](../../../tests/packs/typescript/typescript_pack/test_typescript_pack_operations.py#L1) | +139 | −0 |
| [`tests/packs/typescript/typescript_pack/test_typescript_pack_recognition.py`](../../../tests/packs/typescript/typescript_pack/test_typescript_pack_recognition.py) | Added | [1-77](../../../tests/packs/typescript/typescript_pack/test_typescript_pack_recognition.py#L1) | +77 | −0 |
| **47 files** | | | **+5531** | **−1275** |
<!-- /changes -->

- [`src/hscaffold/packs/typescript/typescript_pack.py`](../../../src/hscaffold/packs/typescript/typescript_pack.py): the facade, its rules, worker instructions and operations (lines 29-372).
- [`src/hscaffold/packs/typescript/toolchains/toolchain.py`](../../../src/hscaffold/packs/typescript/toolchains/toolchain.py), [`src/hscaffold/packs/typescript/skeletons/skeleton.py`](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py): command tables and skeleton file lists.
- [`src/hscaffold/packs/typescript/settings/`](../../../src/hscaffold/packs/typescript/settings/) (reader base, ESLint, Prettier, tsconfig) and [`src/hscaffold/packs/typescript/code_items/code_item_scanner.py`](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py): settings to rules and the declaration scanner.
- [`src/hscaffold/packs/typescript/templates/`](../../../src/hscaffold/packs/typescript/templates/): the Vite, ESLint, Prettier, Playwright, Vitest and Jest templates; [`src/hscaffold/packs/typescript/README.md`](../../../src/hscaffold/packs/typescript/README.md) documents the pack.
- [`pyproject.toml:23`](../../../pyproject.toml#L23): the entry point.
- [`.github/workflows/ci.yml:187-219`](../../../.github/workflows/ci.yml#L187-L219) and [`.github/workflows/README.md`](../../../.github/workflows/README.md): the `typescript-pack` job and its description.
- [`tests/ci/workflows/test_ci_workflow.py:161-175`](../../../tests/ci/workflows/test_ci_workflow.py#L161-L175): every job but `scope` waits for it, and the new job's `if` and matrix are checked.
- [`tests/packs/typescript/`](../../../tests/packs/typescript/): tests for each helper, the pack and the generated projects.

## 🧪 How to test it

```bash
uv run pytest tests/packs/typescript -n 2 --ignore=tests/packs/typescript/generated_projects
uv run pytest tests/ci/workflows -n 2
HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/packs/typescript/generated_projects -p no:xdist
```

The first two run the unit and workflow tests. The third runs the full flow for each toolchain and needs Node and pnpm.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): the pack tests pass, the generated-project test is skipped locally.
- [pytest-harness](tests-evidences/pytest-harness.txt): the harness tests.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): static checks.
- [Merge onto develop](tests-evidences/onto-develop.txt), [ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- Because the job follows the D42 scope, AC 2's "on Windows, macOS and Linux" is judged by the nightly, release and `full-matrix` runs, and a pull request runs on Linux only. NFR-PLAT-09 is still met, and D42 (the CI-minutes budget) requires this.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`tests-evidences/`](tests-evidences/) | The full flow skips locally unless `HSCAFFOLD_NODE_PROJECTS=1`, and no evidence shows a run. Save the output of `HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/packs/typescript/generated_projects -p no:xdist`, or label the pull request `full-matrix`. |
| [`src/hscaffold/packs/typescript/toolchains/toolchain.py`](../../../src/hscaffold/packs/typescript/toolchains/toolchain.py), [`src/hscaffold/packs/typescript/typescript_pack.py`](../../../src/hscaffold/packs/typescript/typescript_pack.py), [`src/hscaffold/packs/typescript/settings/setting_eslint.py`](../../../src/hscaffold/packs/typescript/settings/setting_eslint.py) | `hooks_of`, `steps_of`, `RULES`, `INSTRUCTIONS` and `EslintSettingReader.COMMAND` name pnpm whatever the toolchain. Make them follow the chosen toolchain once T2.05 brings the `{id, toolchain}` entry. |
| [`src/hscaffold/packs/typescript/code_items/`](../../../src/hscaffold/packs/typescript/code_items/) | Add an empty `__init__.py`, as `settings/`, `skeletons/` and `toolchains/` have. |
| [`src/hscaffold/packs/typescript/code_items/code_item_scanner.py`](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py) | In `.tsx`, JSX text with an apostrophe is read as an unterminated string. In `_declarations`, `blanked[: match.start()].rstrip()` copies the prefix for every function match (quadratic): look back from `match.start()`. |
| [`src/hscaffold/packs/typescript/typescript_pack.py`](../../../src/hscaffold/packs/typescript/typescript_pack.py), [`src/hscaffold/packs/typescript/toolchains/toolchain.py`](../../../src/hscaffold/packs/typescript/toolchains/toolchain.py), [`src/hscaffold/packs/typescript/skeletons/skeleton.py`](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py), [`src/hscaffold/packs/typescript/settings/setting_reader.py`](../../../src/hscaffold/packs/typescript/settings/setting_reader.py), [`src/hscaffold/packs/typescript/code_items/code_item_scanner.py`](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py), [`src/hscaffold/packs/language_pack.py`](../../../src/hscaffold/packs/language_pack.py) | `PACK_ID` is declared four times, `EXTENSIONS` twice, and two `CONFIG_PATTERNS` lists differ. `toolchain_skeleton` and `templates_folder` are not declared on `LanguagePack`. Define each once. |
| [`tests/packs/typescript/toolchains/test_toolchain.py`](../../../tests/packs/typescript/toolchains/test_toolchain.py) | `PNPM`, `NPM`, `EXPECTED`, `commands()` and `config()` sit at module level: move them to ClassVars or a `helpers.py`. |
| [`src/hscaffold/packs/typescript/.graphify/graph.svg`](../../../src/hscaffold/packs/typescript/.graphify/graph.svg), [`src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md) | Untracked and not listed by `ticket_tree.py diff`. Check `finish` includes them, or the README graph is broken. |
| [`src/hscaffold/packs/typescript/templates/vitest/package.json.tpl`](../../../src/hscaffold/packs/typescript/templates/vitest/package.json.tpl), [`src/hscaffold/packs/typescript/templates/jest/package.json.tpl`](../../../src/hscaffold/packs/typescript/templates/jest/package.json.tpl) | TypeScript 5.9, ESLint 9, Vite 7 and Vitest 3 are pinned below the newest majors. Bump them once typescript-eslint and ts-jest accept TypeScript 6 and later. |
| [`PLAN.md`](PLAN.md) | K12's `done_when` and brief still assert the fixed three-system matrix and one `-n 2` step. Update them to `needs == 'scope'` and the `fromJSON` matrix. |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Step 3 has an unwrapped line of about 170 characters: rewrap at 120. |
| [`tests/ci/workflows/test_ci_workflow.py`](../../../tests/ci/workflows/test_ci_workflow.py) | Use `body.get("needs")` to avoid a `KeyError`, and derive the matrix jobs from every job with a `strategy`. |
