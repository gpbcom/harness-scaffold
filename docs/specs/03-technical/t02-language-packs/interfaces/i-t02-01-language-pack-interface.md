🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🧩 [T2 Language packs](../README.md) › 🔌 [Interfaces](README.md) › 🔌 I-T02-01 Language pack interface

# 🔌 I-T02-01 Language pack interface

**Status:** ✅ specified

## 🧭 Purpose

What a language pack gives the engine: the one interface every pack implements, first-party or third-party ([REQ-T02-01](../../../03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), [D3](../../../06-decisions/product/d3-language-packs.md)). The engine calls it to offer the language in the wizard, generate its skeleton, run its checks, read its configuration, build its rules, write its agents' instructions and scan its code.

## <a id="operations"></a>🕹️ Operations

| Operation | Inputs | Output | Errors |
| --- | --- | --- | --- |
| `describe()` | None | The id (`python`), the name, the file extensions, the interface version, the toolchain names, `default` first ([D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)), and the comment style of each of its file types | None |
| `recognise(folder)` | A folder | The folders the pack owns there and the package manager found, from marker files (`pyproject.toml`, `package.json`), or nothing ([UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)) | None: nothing found is an answer |
| `skeleton(config, folders)` | The configuration and the folders the pack owns | The files to generate for the toolchain the configuration's `languages` entry selects for the pack, its default for a bare pack id ([D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)): target path, template, and the managed-file kind, rendered through [T7](../../../03-technical/t07-templates-and-managed-files/README.md) | A target outside the pack's folders, or a path another pack claims: both named |
| `commands(toolchain)` | A toolchain name | The five commands: `install`, `format`, `lint`, `typecheck`, `test`, each a command line and a working folder, and the end-to-end command where there is one | A toolchain the pack does not declare |
| `checks(changed_paths)` | The changed paths of a ticket | The checks that apply to them: name, command, cost class (light or heavy, [BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)) for the done check ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)) | None |
| `hook_commands(path)` | One edited file | The command that formats it and the command that checks it, or none for a file it does not own ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | None |
| `ci_steps(config)` | The configuration | Neutral steps (name, command, tool versions needed, working folder) that a Git host adapter renders into its pipeline ([REQ-T03-06](../../../03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)) | None |
| `mergeable_files()` | None | The files two tickets may both change, by name pattern, each a `list` (the lines both sides added are kept) or `generated` (the development branch's version, then written again by the command named). Optional, empty by default ([D52](../../../06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md), [BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)) | None |
| `release_version(version, folders)` (Proposed) | A release's version and the folders the pack owns | The commands that write the version into the pack's manifests. Optional, empty by default ([REQ-T02-07](../../../03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)) | None |
| `release_artefacts(config)` (Proposed) | The validated configuration | The pack's package artefacts, each a `ReleaseArtefact`. Optional, empty by default ([REQ-T02-07](../../../03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)) | None |
| `config_files()` | None | The configuration files of the pack's tools by name pattern (`ruff.toml`, `eslint.config.*`) | None |
| `read_settings(file)` | One configuration file | The settings that make rules, each with its file and line and the command that enforces it ([UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md)) | A file it cannot parse: the file and the line |
| `rules()` | None | The rules the pack ships, as rule files with their enforcers: the ecosystem's usual tools (the formatter, the standard linter, the type checker) as `command` rules and, as today, the convention tests, which stay on by default ([BR-F7-05](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [D45](../../../06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)) ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | None |
| `tree_languages()` | None | The languages whose syntax trees the pack lets the `structure` rules query, or none ([Q15](../../../07-questions/q15-syntax-tree-engine-of-structural-rules.md)) | None |
| `agent_instructions(kind)` | An agent kind (planner, worker, reviewer...) | The language's lines of instructions for that kind, merged into the agents' files by [T7](../../../03-technical/t07-templates-and-managed-files/README.md) | A kind it does not know: an empty answer, not an error |
| `scan(path, source)` | A source file and its text | The code items found (classes, functions, routes), for the retro-spec coverage ([UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md)) | A file it cannot parse: reported as a gap, not a failure |

The pack holds no state and calls no network. Every operation is a pure function of its inputs and the files it reads, so that two calls give the same answer ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)). The engine, not the pack, runs the commands.

## 🏷️ Data exchanged

| Model | Holds |
| --- | --- |
| `PackDescription` | Id, name, extensions, interface version, toolchain names, comment styles: each suffix with `hash` (`#`), `slash` (`//`) or `markup` (`<!-- -->`). Optional, empty by default: a type with no style is read as `hash` |
| `ToolchainCommand` | Name, command line, working folder, cost class |
| `SkeletonFile` | Target path, template name, kind of managed file |
| `MergeableFile` | Name pattern, kind (`list` or `generated`), the command that writes a generated one again |
| `ReleaseArtefact` (Proposed) | Name, kind (`package`), build command, file patterns, publish command, the index it publishes to, its `credential-key` |
| `PackSetting` | Rule statement, source file and line, enforcing command |
| `CodeItem` | Kind, name, file, line |

The configuration is the validated `harness.yaml` of [I-T01-02](../../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md). These models are the engine's, defined once and imported by the packs.

## 🚨 Errors

A pack raises `SELanguagePackError` or a subclass: an unreadable settings file, a template that does not render, a toolchain that is not declared. The engine turns it into a message that names the pack and the file, and the command exits 1 (2 when the cause is the configuration). A pack never prints, never exits and never reads another pack's files. A missing tool is not a pack error: the engine reports it when it runs the command, and the hook ignores it ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)).

## <a id="implementations"></a>🪛 Implementations

The first release ships `python` ([REQ-T02-02](../../../03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md)) and `typescript` ([REQ-T02-03](../../../03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)). A third-party pack, such as Go or Rust, implements this interface in its own package, declares an entry point in the group `hscaffold.language_packs` ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)), and passes the contract suite of `tests/contract/` before it is published. The guide to write one is [REQ-T11-05](../../../03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md). A shipped pack keeps its templates in `src/hscaffold/conf/templates/<pack id>/` ([D56](../../../06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)), and a third party's pack keeps them in a `templates/` folder beside its module. The generic pack, which takes its five commands from `harness.yaml` and knows no language, implements the same interface ([REQ-T02-06](../../../03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md)).

## 🔖 Versioning

The interface carries a version, which a pack declares in `describe()`. A new optional operation with a default keeps the version. A change to an operation, or a new required one, raises it, and the engine supports the current version and the one before, so that a pack written against the previous one keeps working for one major version of the engine ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)). A toolchain variant is added to a pack without a change to the interface ([REQ-T02-05](../../../03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md)).

## <a id="tests"></a>🧪 Tests

`tests/contract/` runs one suite on every registered pack: each operation exists and returns its model; `skeleton` writes only inside the pack's folders; `commands` names the five commands; every extension of the pack and every file type of its skeleton has a comment style, its own or one of the general formats; every command `mergeable_files` names is one the toolchain declares; two calls give the same answer; a fake pack that misses an operation fails by name. Pack-specific tests generate the skeleton in a temporary folder and run the commands. All run on Windows, macOS and Linux.

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (several packs in one project), [Q10](../../../07-questions/q10-hooks-on-windows.md) (hooks on Windows).

---

⬆️ [Up](README.md)
