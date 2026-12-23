# 🎫 T3.28: A generic language pack

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.28](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.6 Packs, upgrades and approvals](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): packs from a Git repository, the generic language pack, the three-way merge of an overridden managed file, and every write approved by the person

## 🔭 What it delivers

- A generic language pack in `src/hscaffold/extension/pack/generic/`, whose format, lint, type-check and test commands the project declares in `harness.yaml`, as [REQ-T02-06](../../specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md) states.
- The pack implements the same interface as the Python and TypeScript packs, as [I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#implementations) says: its `commands` come from the `languages` entry, its `skeleton` generates no file and its `rules()` returns no convention test.
- The commands proposed by `adopt` from marker files, the scripts of a package file or the steps of a CI file, each with where it was found, written only after the person confirms ([UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)).
- Every rule kind of T3.23 working with the generic pack, as [BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md) states.
- The tests in `tests/extension/pack/generic/` and `tests/contract/language/pack/`, run with the commands of a stand-in project.

## 📚 Features, use cases and business rules

- [📌 REQ-T02-06 A generic language pack](../../specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md)
- [📝 UC-F2-01 Scan an existing project](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)
- [📏 BR-F7-07 A project's own rules come in any language](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)
- [📏 BR-F7-05 Language rules come from the language packs](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📜 D3 Language packs](../../specs/06-decisions/product/d3-language-packs.md)
- [📜 D45 Rules in any language, and rule packs](../../specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T02-06 A generic language pack](../../specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md): the statement, the eight criteria and the measure of the ticket, with its tests in `tests/extension/pack/generic/` and `tests/contract/language/pack/`.
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the operations the generic pack implements and the contract suite it must pass.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a language pack and its tests, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the generic pack's tests run on the three systems (REQ-T02-06, "Tests").

## ☑️ Acceptance criteria

1. **Given** a `languages` entry `{id: generic}` with `commands` that names any of `install`, `format`, `lint`, `typecheck` and `test` and, for each, a command line and a working folder, **when** the harness runs, **then** it runs those commands as the five commands of I-T02-01. ([📏 BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
2. **Given** a command that is not declared, **when** the engine needs it, **then** the lack is reported with what replaces it and the run goes on. ([📏 BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
3. **Given** `hscaffold adopt` on a project in any language, **when** it finds marker files, the scripts of a package file or the steps of a CI file, **then** it proposes the commands, each with where it found it, and writes them only after the person confirms. ([📏 BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
4. **Given** the generic pack, **when** a rule of kind `command`, `pattern`, `test` or `review` is checked, **then** it works as with a language pack, and a `structure` rule works for the languages the syntax-tree engine parses. ([📏 BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
5. **Given** the generic pack, **when** `skeleton` is asked, **then** it generates no file, and `rules()` returns no convention test. ([📏 BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
6. **Given** the contract suite of I-T02-01, **when** it runs on the generic pack, **then** it passes it. ([📏 BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
7. **Given** a project that uses the Python or TypeScript pack, **when** it upgrades, **then** nothing about the generic pack changes it. ([📏 BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
8. **Given** a project that sets none of the new keys, **when** it runs, **then** it behaves as today and its existing tests pass unchanged. ([📏 BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))

## 🚫 Out of scope

- The enforcer kinds `command`, `pattern`, `test` and `review` the generic pack runs, see [T3.23](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The `structure` enforcer kind and its syntax-tree engine, see [T3.24](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Packs from a Git repository, see [T3.27](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- Every write approved by the person and never into the engine's own repository, see [T3.30](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).

## 🧐 Assumptions

- The key `commands` of a `languages` entry and the skeleton returning no file are Proposed in REQ-T02-06; this ticket takes them as written there, to be confirmed by the owner.
- The roadmap row names four commands and REQ-T02-06 five (`install`, `format`, `lint`, `typecheck`, `test`); the five of the requirement are taken, each optional.
- Criteria 3 and 4 depend on the scan of `adopt` and the enforcer kinds of T3.23 and T3.24; this ticket supplies the generic pack's side and tests it against what those tickets deliver, the `structure` kind being checked only for the languages the syntax-tree engine parses ([Q15](../../specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md) is open).
- The paths are those of the roadmap row (`src/hscaffold/extension/pack/generic/`, `tests/extension/pack/generic/`, `tests/contract/language/pack/`).
