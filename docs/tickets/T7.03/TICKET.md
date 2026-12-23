# 🎫 T7.03: Rules of the linter and formatter configuration

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T7.03](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19) in [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Phase:** [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Sprint:** [S19](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19), no fixed dates (sprints are ordering groups): the scan, three deterministic extractors and the screens found
- **Epic:** [E7.1 Extraction](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#epics): the scan, then one extractor per source of D11, all producing the same extracted-rule model with its sources

## 🔭 What it delivers

- One rule per enforced setting of ruff, mypy, ESLint, Prettier and `tsconfig`, with the setting as its enforcer, each citing the file and line of the setting, as [UC-F2-03](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md) states, in `src/hscaffold/module/adoption/linter/`.
- The reading of the configuration files through each language pack, in `src/hscaffold/extension/pack/python/linter/` and `src/hscaffold/extension/pack/typescript/linter/`, through the operations `config_files()` and `read_settings(file)` of the [language pack interface](../../technical/interfaces/language-pack.md#operations).
- The rules built as [E-F2-01](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) with their [E-F2-02](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) sources, which T7.01 builds.
- A tool whose file is found and has no reader is listed as found, not read, and adding a reader for a new tool needs no change to the engine ([REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)).
- The tests in `tests/module/adoption/linter/`.

## 📚 Features, use cases and business rules

- [📝 UC-F2-03 Extract the rules of the linter and formatter configuration](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md)
- [📏 BR-F2-02 Every extracted rule cites its source file and line](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- [📏 BR-F2-04 A rule with no enforcer is listed as unenforced](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)
- [📏 BR-F2-05 The same rule from several sources is one rule with all its sources](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)
- [🗃️ E-F2-01 Extracted rule](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md)
- [🗃️ E-F2-02 Rule source](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)
- [📌 REQ-T02-01 A language is added by a pack, never by changing the engine](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)

## 🏗️ Technical pages it builds on

- [🏗️ Language pack interface](../../technical/interfaces/language-pack.md#operations): `config_files()` and `read_settings(file)` give the configuration files of a pack's tools and their settings with file, line and enforcing command.
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): `read_settings(file)` raises an error naming the file and the line for a file it cannot parse.
- [📌 REQ-T02-02 Python pack: uv, ruff, mypy, pytest](../../specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md): the Python pack's tools whose settings are read.
- [📌 REQ-T02-03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md): the TypeScript pack's tools whose settings are read.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds no front end, and the rules appear on the S-F2-02 Rule review screen, which T7.06 builds.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** a sample whose `pyproject.toml` enables a ruff rule family, **when** the step runs, **then** a rule exists whose enforcer is that setting and whose citation is its line. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-03](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md))
2. **Given** `strict = true` for mypy and a TypeScript `strict: true`, **when** the step runs, **then** two rules exist, one per pack, each with its own file and line. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-03](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md))
3. **Given** a tool configuration file no pack can read, **when** the step runs, **then** the file is listed as found and not read, and no rule is invented from it. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-03](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md))
4. **Given** a `pyproject.toml` with a syntax error, **when** the step runs, **then** the error names the file and line and the other files are still read. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-03](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md))
5. **Given** a setting with a token in its value, **when** the step runs, **then** the token appears in no rule, report or log. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-03](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md))
6. **Given** the same line length in `pyproject.toml` and `.editorconfig`, **when** the step runs, **then** one rule has both sources. ([📏 BR-F2-05](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), [📝 UC-F2-03](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md))
7. **Given** a reader added for a new tool through a pack, **when** the step runs, **then** its settings give rules with no change to the engine. ([📏 BR-F2-04](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), [📝 UC-F2-03](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md))

## 🚫 Out of scope

- The scan, the rule and rule-source models and the registry of steps of `adopt`, see [T7.01](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The rules of the AI coding tool instructions, see [T7.02](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The rules of CI, hooks and branch protection, see [T7.04](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The conventions inferred by an agent, see [T7.05](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).
- The review of the rules and the screen that shows them, see [T7.06](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).

## 🧐 Assumptions

- The roadmap row names UC-F2-03 and REQ-T02-01 only; BR-F2-02, BR-F2-04 and BR-F2-05 are taken from the "Business rules" of UC-F2-03, and the merge itself of BR-F2-05 is left to the review ticket where the use case does not require it here.
- The treatment of `per-file-ignores` as a rule exception, and the "tool not installed" mark on an enforcer, are Proposed in UC-F2-03; the ticket takes them as written there, to be confirmed by the owner.
- The roadmap lists readers for the Python and TypeScript packs only; `pytest` settings named in UC-F2-03 for the Python pack are read only if the pack's reader supports them.
- Several packs in one repository wait for Q7; each pack reads the folders it owns, with the "(Proposed)" answer.
- T7.01 is taken as merged, since the ticket graph names the sprint before this one for its prerequisites.
