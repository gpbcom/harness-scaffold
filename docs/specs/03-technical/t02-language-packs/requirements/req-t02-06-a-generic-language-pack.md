🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🧩 [T2 Language packs](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T02-06 A generic language pack

# 📌 REQ-T02-06 A generic language pack

**Status:** ✅ specified

## 🗣️ Statement

The engine must offer a generic language pack, so that a project in any language declares its own format, lint, type-check and test commands in `harness.yaml`, and every kind of rule of [D45](../../../06-decisions/product/d45-rules-in-any-language-and-rule-packs.md) works with it.

## 💭 Why

The benchmark of BMAD and OpenSpec (2026-12-03) found the harness lagging on languages: two packs against any language. The owner's request of 2026-12-11 closes the gap without a pack per language ([D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md), [BR-F7-07](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)). A team on Go, Rust, Java or Ruby gets the harness at once and may later swap the generic pack for a full one.

## ☑️ Acceptance criteria

1. Given a `languages` entry `{id: generic}` with `commands` that names any of `install`, `format`, `lint`, `typecheck` and `test` and, for each, a command line and a working folder, when the harness runs, then it runs those commands as the five commands of [I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
2. Given a command that is not declared, when the engine needs it, then the lack is reported with what replaces it (nothing, or the check is skipped) and the run goes on ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
3. Given `hscaffold adopt` on a project in any language, when it finds marker files, the scripts of a package file or the steps of a CI file, then it proposes the commands, each with where it found it, and writes them only after the person confirms ([UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)).
4. Given the generic pack, when a rule of kind `command`, `pattern`, `test` or `review` is checked, then it works as with a language pack, and a `structure` rule works for the languages the syntax-tree engine parses ([BR-F7-07](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), [Q15](../../../07-questions/q15-syntax-tree-engine-of-structural-rules.md)).
5. Given the generic pack, when `skeleton` is asked, then it generates no file, because it knows no language, and `rules()` returns no convention test.
6. Given the contract suite of [I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), when it runs on the generic pack, then it passes it.
7. Given a project that uses the Python or TypeScript pack, when it upgrades, then nothing about the generic pack changes it ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
8. Given a project that sets none of the new keys, when it runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Languages a project can use with a `harness.yaml` of its own: any. Contract tests passed by the generic pack: all.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T2 Language packs](../../../03-technical/t02-language-packs/README.md), [F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

`tests/extension/pack/generic/` and `tests/contract/language/pack/` run the suite on the generic pack with commands of a stand-in project, and an `adopt` test proposes them from marker files. Run on the three systems ([P3](../../../00-vision/roadmap/phases/04-p3-rules-and-specifications.md), ticket T3.28).

## ❓ Open questions

None.

---

⬅️ [REQ-T02-05 Variants of a pack for other tools](req-t02-05-variants-of-a-pack-for-other-tools.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T02-07 A language pack builds a release's artefacts](req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)
