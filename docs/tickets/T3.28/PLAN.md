# 🎫 T3.28: A generic language pack

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T02-06](../../specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md)
- [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#implementations)
- [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)
- [📏 BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)
- [📏 BR-F7-05 Language rules come from the language packs](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📜 D3 Language packs](../../specs/06-decisions/product/d3-language-packs.md)
- [📜 D45 Rules in any language, and rule packs](../../specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

The generic pack takes its five commands from a new optional `commands` key of a `languages` entry. Three optional operations with defaults on `LanguagePack` (`configured`, `lacks`, `propose_commands`) connect it to the engine, so the interface version stays 1 and the Python and TypeScript packs do not change. `PackSet` gives each pack its entry, and the done screen of `init` and the doctor report each undeclared command with what replaces it. Command proposals (package file scripts, CI steps, marker files) are read-only and become a `languages` entry only from the confirmed ones.

Order of work:
- Wave 1: eight test tasks, K01 to K08.
- Then the config model (K09) and the pack models (K10), the base operations (K11) and the proposal sources (K12), the pack with its registration (K13), the setup wiring (K14) and the doctor (K15).
- The README tasks K16 to K20 run beside or after the code they describe.

Shared files: `pyproject.toml`, the READMEs and the `.graphify/` graphs are held by T4.11, T5.28 or T5.08, but they are mergeable (TKT-16), so this ticket runs in its own worktree. No task touches a non-mergeable held file: not `tests/contract/language/pack/contract.py`, `src/hscaffold/extension/pack/catalog.py` or `src/hscaffold/conf/app.yaml`.

**Changed on 2026-12-18, approved by the person:** the run stopped in wave 6 because `tests/extension/pack/generic/test_unchanged.py` looked for the word `generic` in every skeleton path, and the Python pack's own `builtin-generics` templates hold it. K07's test now checks that no skeleton file comes from the generic pack, and K14 rewords the `tools` description of `request.py`, which named the generic pack.

## 🧐 Assumptions

- The key `commands` of a `languages` entry and the skeleton returning no file are Proposed in REQ-T02-06; this ticket takes them as written there, to be confirmed by the owner.
- The roadmap row names four commands and REQ-T02-06 five (`install`, `format`, `lint`, `typecheck`, `test`); the five of the requirement are taken, each optional.
- Criteria 3 and 4 depend on the scan of `adopt` and the enforcer kinds of T3.23 and T3.24; this ticket supplies the generic pack's side and tests it against what those tickets deliver, the `structure` kind being checked only for the languages the syntax-tree engine parses ([Q15](../../specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md) is open).
- The paths are those of the roadmap row (`src/hscaffold/extension/pack/generic/`, `tests/extension/pack/generic/`, `tests/contract/language/pack/`).
- `hscaffold adopt` does not exist yet (P7, T7.01 onwards), so criterion 3 is met on the pack's side only: `propose_commands` returns each command with its file and line and writes nothing, and `GenericPack.entry` builds the `languages` entry from the confirmed proposals only. Asking the person and writing harness.yaml stay with the adopt tickets.
- In harness.yaml, each entry of `commands` is a mapping with `command` (one command line) and an optional `working-folder`, `.` by default. REQ-T02-06 names the contents and not the keys.
- A command line is split into arguments and run without a shell, as `ToolchainCommand` requires, so one with a shell operator (`&&`, a pipe, a redirection) is refused when the file is read.
- `commands` in the entry of a pack that takes none, such as Python, is refused with a message and exit code 2 rather than ignored. The specifications do not say, and nothing may be dropped silently (REQ-T05-07).
- The pack gets its entry through a new optional operation, `configured(config)`, beside `lacks()` and `propose_commands(folder)`. All three have defaults, so the interface version stays 1 (I-T02-01, Versioning). The specification page is read-only here and does not list them yet.
- `commands()` of the generic pack returns only the declared commands. The contract suite asks for five, so it runs on the pack with the five commands of a stand-in project, as the Tests section of REQ-T02-06 says.
- A lack is reported on the done screen of `init`, in the doctor report as a warning that keeps the exit code, and in the log. T5.07 (ticket run) and T5.08 (done check) are not merged: they get the declared commands through `PackSet`, and can show the lacks from `PackSet.lacks`.
- `hook_commands` returns nothing: a declared command works on the whole project, and running it at each edit would change files other workers hold. The generic pack therefore formats no file on edit.
- `PackDescription` refuses an empty list of extensions and its tests must stay unchanged, so the pack lists the extensions of the languages whose marker files it knows, with their comment styles. The list limits nothing: any changed path calls for its checks.
- The marker table (Go, Rust, Maven, Gradle, Bundler, Composer, Mix, .NET) proposes each ecosystem's usual commands, which the person confirms. The specifications name no list.
- The marker, script and word tables are class constants, as the Python pack's toolchains are, because `src/hscaffold/conf/app.yaml` is held by T5.28 and is not mergeable. They can move there once T5.28 is merged.
- When several sources propose the same command, the project's own come first: package file scripts, then CI steps, then marker files. A CI line that holds a `$` variable is left out, so that no secret is shown.
- The wizard lists the generic pack after the others. Registered names are sorted, so it would otherwise become the default answer, which D47 forbids.
- The `structure` kind is tested only if T3.24 has delivered it when the tests are written. Q15 is open, and BR-F7-07 says that the other four kinds work until then.
- `pyproject.toml`, the READMEs and the graphs are also held by T4.11, T5.28 or T5.08. They are mergeable files (TKT-16), so the ticket runs in its own worktree instead of waiting. T3.24 may also change `src/hscaffold/extension/pack/pack.py` (`tree_languages`): the start rule then makes the second of the two wait.
- The text of `src/hscaffold/extension/pack/README.md`, a container's README, belongs to no task. It should name the third pack, and is given to a task at run time if a check asks for it (TKT-29).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09) | 1 of 1 |
| 3 | [K10](#k10), [K17](#k17) | 2 of 2 |
| 4 | [K11](#k11), [K12](#k12) | 2 of 2 |
| 5 | [K13](#k13) | 1 of 1 |
| 6 | [K14](#k14), [K20](#k20) | 2 of 2 |
| 7 | [K15](#k15), [K16](#k16), [K18](#k18) | 3 of 3 |
| 8 | [K19](#k19) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the commands key of a languages entry | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the pack lack and command proposal models | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the optional operations of the language pack interface | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the generic pack | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K05](#k05) Tests of the command proposals of an existing project | 🧪 test-writer | none | [K12](#k12), [K13](#k13) |
| 1 | [K06](#k06) The contract suite runs on the generic pack of a stand-in project | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K07](#k07) Tests of the engine with the generic pack: pack set, done screen, wizard, rules, unchanged projects | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K08](#k08) Tests of the doctor reporting the commands a pack lacks | 🧪 test-writer | none | [K15](#k15) |
| 2 | [K09](#k09) The commands key of a languages entry | 🐍 implementer | [K01](#k01) | [K10](#k10), [K17](#k17), [K11](#k11), [K12](#k12) |
| 3 | [K10](#k10) The pack lack and command proposal models | 🐍 implementer | [K02](#k02), [K09](#k09) | [K11](#k11), [K12](#k12) |
| 3 | [K17](#k17) README of the configuration models | 📝 doc-writer | [K09](#k09) | none |
| 4 | [K11](#k11) The optional operations of the language pack interface | 🐍 implementer | [K03](#k03), [K09](#k09), [K10](#k10) | [K13](#k13) |
| 4 | [K12](#k12) The sources of the command proposals | 🐍 implementer | [K05](#k05), [K09](#k09), [K10](#k10) | [K13](#k13) |
| 5 | [K13](#k13) The generic pack and its registration | 🐍 implementer | [K04](#k04), [K05](#k05), [K06](#k06), [K11](#k11), [K12](#k12) | [K14](#k14), [K20](#k20) |
| 6 | [K14](#k14) The setup gives each pack its entry and reports its lacks | 🐍 implementer | [K07](#k07), [K13](#k13) | [K15](#k15), [K16](#k16), [K18](#k18) |
| 6 | [K20](#k20) README of the contract tests | 📝 doc-writer | [K13](#k13) | none |
| 7 | [K15](#k15) The doctor reports the commands a pack lacks | 🐍 implementer | [K08](#k08), [K14](#k14) | [K19](#k19) |
| 7 | [K16](#k16) README of the generic pack | 📝 doc-writer | [K14](#k14) | none |
| 7 | [K18](#k18) README of the setup module | 📝 doc-writer | [K14](#k14) | none |
| 8 | [K19](#k19) README of the lifecycle module | 📝 doc-writer | [K15](#k15) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the commands key of a languages entry"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the pack lack and command proposal models"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the optional operations of the language pack interface"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the generic pack"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the command proposals of an existing project"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>The contract suite runs on the generic pack of a stand-in project"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the engine with the generic pack: pack set, done screen, wizard, rules, unchanged projects"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the doctor reporting the commands a pack lacks"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The commands key of a languages entry"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The pack lack and command proposal models"]:::implementer
    K17["K17 · 📝 doc-writer<br/>README of the configuration models"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>The optional operations of the language pack interface"]:::implementer
    K12["K12 · 🐍 implementer<br/>The sources of the command proposals"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The generic pack and its registration"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K14["K14 · 🐍 implementer<br/>The setup gives each pack its entry and reports its lacks"]:::implementer
    K20["K20 · 📝 doc-writer<br/>README of the contract tests"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K15["K15 · 🐍 implementer<br/>The doctor reports the commands a pack lacks"]:::implementer
    K16["K16 · 📝 doc-writer<br/>README of the generic pack"]:::doc_writer
    K18["K18 · 📝 doc-writer<br/>README of the setup module"]:::doc_writer
  end
  subgraph W8["Wave 8"]
    direction TB
    K19["K19 · 📝 doc-writer<br/>README of the lifecycle module"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K09 --> K10
  K09 --> K17
  K03 --> K11
  K09 --> K11
  K10 --> K11
  K05 --> K12
  K09 --> K12
  K10 --> K12
  K04 --> K13
  K05 --> K13
  K06 --> K13
  K11 --> K13
  K12 --> K13
  K07 --> K14
  K13 --> K14
  K13 --> K20
  K08 --> K15
  K14 --> K15
  K14 --> K16
  K14 --> K18
  K15 --> K19
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the commands key of a languages entry

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/language/test_enums.py`
- `tests/model/core/config/language/test_commands.py`
- `tests/model/core/config/language/command/test_config.py`

**Done when:** `uv run pytest --collect-only -q tests/model/core/config/language` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check tests/model/core/config/language` passes.

**Brief:**

Write the tests of the new optional `commands` key of a `languages` entry of harness.yaml, before the code exists. Read `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 1 and 8), `docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md` (I-T01-02: the key is optional, a file without it behaves as today), `docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md` (D47) and the tests rules of `AGENT.md`. Use `tests/model/core/config/language/test_config.py` as the style to follow, and do not change it: it must pass unchanged.

Cover:
- `test_enums.py`: one `TestEnums` class, the five members and values, in order.
- `command/test_config.py`: `TestLanguageCommandConfig` with the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), the `arguments` property with a quoted argument, every refusal listed in the interface, and that a refusal of `command` never quotes the value.
- `test_commands.py`: `TestLanguageCommands`: the mapping accepted in the file's kebab-case keys, each refusal, the serialised form, the bare id still written for an entry with neither key, `{id, toolchain}` still written as today, and a round trip of a whole configuration through `HarnessConfigFile` of `src/hscaffold/core/config/file.py` (read its public methods first).

The code under test does not exist yet: an import error of a module pinned below is the only collection error allowed.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.language.enums`
- `@unique class LanguageCommand(StrEnum)`: `INSTALL = "install"`, `FORMAT = "format"`, `LINT = "lint"`, `TYPECHECK = "typecheck"`, `TEST = "test"`, in this order.

Module `hscaffold.model.core.config.language.command.config`
- `class LanguageCommandConfig(HarnessSection)`, `SECTION: ClassVar[str] = "languages.commands"`, `SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = ("&&", "||", "|", ";", "&", ">", ">>", "<")`.
  - `command: str` (key `command`, required): one command line, stripped. Refused with `SELanguageCommandConfigInvalidCommand` when it is not a string, is empty, holds a line break, has an unclosed quote, or has an argument equal to one of `SHELL_OPERATORS`. The message never quotes the value.
  - `working_folder: str = "."` (key `working-folder`): a relative POSIX folder, stripped, `None` gives `"."`. Refused with `SELanguageCommandConfigInvalidWorkingFolder` when it is not a string, is empty, holds a backslash or a `..` part, starts with `/` or `~`, or has a drive letter.
  - `@property def arguments(self) -> List[str]`: the command line split with `shlex.split` in POSIX mode.

Module `hscaffold.model.core.config.language.command.exception` (file `language_command_config_exceptions.py`, re-exported by the package)
- `SEInvalidLanguageCommandConfigException(SEInvalidHarnessConfigException)`, then `SELanguageCommandConfigInvalidCommand` and `SELanguageCommandConfigInvalidWorkingFolder`, both subclasses of it. Each takes `(cause: str, action: str)`.

Module `hscaffold.model.core.config.language.config`
- `LanguageConfig` gains, after `id` and `toolchain`, `commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]] = None`. `None` stays `None`. A value that is not a mapping, an empty mapping or a key that is not one of the five names raises `SELanguageConfigInvalidCommands`, whose action names the five. An entry's own fault raises the exception of `LanguageCommandConfig` (or of `HarnessSection` for an unknown, missing or credential key).
- Serialised form: the bare id when neither `toolchain` nor `commands` is set, else `{"id": ..., "toolchain": ... (only when set), "commands": {"lint": {"command": "go vet ./...", "working-folder": "."}} (only when set)}`, the commands in the order of `LanguageCommand`, with plain string keys.

Module `hscaffold.model.core.config.language.exception`
- gains `SELanguageConfigInvalidCommands(SEInvalidLanguageConfigException)`.

### <a id="k02"></a>K02: Tests of the pack lack and command proposal models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/pack/lack/test_lack.py`
- `tests/model/extension/pack/toolchain/proposal/test_proposal.py`
- `tests/model/extension/pack/exception/test_commands_refused.py`

**Done when:** `uv run pytest --collect-only -q tests/model/extension/pack` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check tests/model/extension/pack` passes.

**Brief:**

Write the tests of two new Pydantic models of the language packs and of one new error, before the code exists. Read `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 2 and 3), `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07: a lack says what replaces it) and `docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md` (UC-F2-01: each finding has its path), and the tests rules of `AGENT.md`. Follow `tests/model/extension/pack/toolchain/command/test_command.py`.

Each model has one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. `test_rejects_bad_values` covers booleans and wrong types for every field, and `line` at 0 and below. `test_commands_refused.py` (class `TestCommandsRefused`) checks the base class, the pack id and the exit code of the new error. Do not change `test_language_pack_errors.py`.

The code under test does not exist yet: an import error of a module pinned below is the only collection error allowed.

Interface (the tests and the code meet on it): Module `hscaffold.model.extension.pack.lack.lack`
- `class PackLack(BaseModel)`, `extra="forbid"`, `frozen=True`, four required non-empty strings, stripped:
  - `pack: str`, the id of the pack; refused with `SEPackLackInvalidPack`.
  - `command: str`, the name of the command the pack lacks, such as `lint`; refused with `SEPackLackInvalidCommand`.
  - `replacement: str`, what replaces it; refused with `SEPackLackInvalidReplacement`.
  - `message: str`, the sentence for the person; refused with `SEPackLackInvalidMessage`.

Module `hscaffold.model.extension.pack.lack.exception` (file `pack_lack_exceptions.py`, re-exported)
- `SEInvalidPackLackException(SEInvalidModelException)`, then the four exceptions above, subclasses of it.

Module `hscaffold.model.extension.pack.toolchain.proposal.proposal`
- `class CommandProposal(BaseModel)`, `extra="forbid"`, `frozen=True`, `LINE_MIN: ClassVar[int] = 1`:
  - `name: LanguageCommand` (`hscaffold.model.core.config.language.enums`, values `install`, `format`, `lint`, `typecheck`, `test`), or its string value; refused with `SECommandProposalInvalidName`.
  - `command: str`, the command line, non-empty, stripped; refused with `SECommandProposalInvalidCommand`, whose message never quotes the value.
  - `working_folder: str = "."`, a relative POSIX folder (`RelativePath`), `None` gives `"."`; refused with `SECommandProposalInvalidWorkingFolder`.
  - `file: str`, the relative POSIX path of the file it was found in, never the root; refused with `SECommandProposalInvalidFile`.
  - `line: int`, at least `LINE_MIN`, never a boolean; refused with `SECommandProposalInvalidLine`.

Module `hscaffold.model.extension.pack.toolchain.proposal.exception` (file `command_proposal_exceptions.py`, re-exported)
- `SEInvalidCommandProposalException(SEInvalidModelException)`, then the five exceptions above, subclasses of it.

Module `hscaffold.model.extension.pack.exception`
- gains `SELanguagePackCommandsRefusedError(SELanguagePackError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`, raised for `commands` in the entry of a pack that takes none. Its constructor is its base's: `(pack_id: str, cause: str, action: str)`.

### <a id="k03"></a>K03: Tests of the optional operations of the language pack interface

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/test_optional_operation.py`

**Done when:** `uv run pytest --collect-only -q tests/extension/pack/test_optional_operation.py` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check tests/extension/pack/test_optional_operation.py` passes.

**Brief:**

Write the tests of the three optional operations that `LanguagePack` gains with a default, before the code exists. Read `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01, "Versioning": a new optional operation with a default keeps the version), `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 7 and 8), `docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md` (D47) and the tests rules of `AGENT.md`. `tests/extension/pack/test_pack.py` shows the style and must pass unchanged.

One class `TestOptionalOperation`, on `FakeLanguagePack` of `tests/contract/language/pack/fake/pack.py`, on `PythonPack` and on `TypeScriptPack`:
- the defaults of the interface below;
- `INTERFACE_VERSION` is still `"1"`, and `OPERATIONS` and `CONTRACT.operations` name none of the three, so that a pack written before them is still accepted;
- an entry with `commands` for such a pack is refused with the pack's id in the error and the exit code `ExitCode.USAGE`, and the same entry for another pack id is not;
- `propose_commands` leaves the folder as it was.

Build configurations with `HarnessConfig.model_validate`, as `tests/contract/language/pack/conftest.py` does. The names pinned below do not exist yet.

Interface (the tests and the code meet on it): Module `hscaffold.extension.pack.pack`, class `LanguagePack(ABC)`, unchanged but for:
- `TAKES_COMMANDS: ClassVar[bool] = False`: whether the pack takes its commands from its `languages` entry.
- `def configured(self, config: HarnessConfig) -> LanguagePack`: the pack as its entry of the configuration sets it. The default returns `self`. When the entry whose `id` is `self.describe().id` has `commands` and the pack takes none, it logs an error and raises `SELanguagePackCommandsRefusedError(pack_id, cause, action)`.
- `def lacks(self) -> List[PackLack]`: the commands the pack lacks, with what replaces each. The default returns `[]`.
- `def propose_commands(self, folder: Path) -> List[CommandProposal]`: the commands found in an existing project, each with the file and the line it was found at, writing nothing. The default returns `[]`.
- `INTERFACE_VERSION`, `OPERATIONS`, `COMMAND_NAMES` and `CONTRACT` do not change.

Used from other modules:
- `hscaffold.model.extension.pack.lack.lack.PackLack` (`pack: str`, `command: str`, `replacement: str`, `message: str`).
- `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = "."`, `file: str`, `line: int`).
- `hscaffold.model.extension.pack.exception.SELanguagePackCommandsRefusedError(SELanguagePackError)`, `EXIT_CODE = ExitCode.USAGE`.
- `LanguageConfig.commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]] = None`, written in harness.yaml as `commands: {lint: {command: "go vet ./...", working-folder: "."}}`.

### <a id="k04"></a>K04: Tests of the generic pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/generic/test_description.py`
- `tests/extension/pack/generic/test_commands.py`
- `tests/extension/pack/generic/test_operations.py`

**Done when:** `uv run pytest --collect-only -q tests/extension/pack/generic/test_description.py tests/extension/pack/generic/test_commands.py tests/extension/pack/generic/test_operations.py` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check tests/extension/pack/generic` passes.

**Brief:**

Write the tests of `GenericPack`, before the code exists. Read `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 1, 2, 3 and 5), `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01), `docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md` (BR-F7-05), `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07), `docs/specs/06-decisions/product/d3-language-packs.md` (D3) and the tests rules of `AGENT.md`. `tests/extension/pack/python/` shows the style.

- `test_description.py` (`TestGenericDescription`): the description, that each extension has a comment style, that the registry lists and loads the pack as `generic`, and that no module of `src/hscaffold/extension/pack/generic/` imports another pack (copy the AST check of `tests/extension/pack/typescript/typescript/test_contract.py`).
- `test_commands.py` (`TestGenericCommands`): declared commands given in order with their arguments, working folder and cost class; an undeclared one left out of `commands` and named by `lacks` with its replacement; a bare entry that lacks all five; the unknown toolchain refused; `configured` reading the entry of the configuration and leaving the first pack unchanged.
- `test_operations.py` (`TestGenericOperations`): no skeleton file, no rule, the checks of a changed path and of none, no hook command, the CI steps, the empty operations, `recognise` on a Go, a Rust and an empty folder, and `entry` with confirmed proposals and with none.

The code under test does not exist yet: an import error of a module pinned below is the only collection error allowed.

Interface (the tests and the code meet on it): Module `hscaffold.extension.pack.generic.generic`, entry point `generic` of the group `hscaffold.language_packs`
- `class GenericPack(LanguagePack)`
  - `ID = "generic"`, `NAME = "Generic"`, `TAKES_COMMANDS = True`, `TOOLCHAIN = "default"`.
  - `EXTENSIONS = (".go", ".rs", ".java", ".kt", ".rb", ".php", ".ex", ".exs", ".cs")`; `COMMENT_STYLES`: `.rb`, `.ex` and `.exs` are `CommentStyle.HASH`, the others `CommentStyle.SLASH`.
  - `HEAVY_COMMANDS = ("install", "typecheck", "test")`, `CHECK_NAMES = ("lint", "typecheck", "test")`, `STEP_NAMES = ("install", "lint", "typecheck", "test")`.
  - `REPLACEMENTS: ClassVar[Dict[str, str]]`: `install` gives `nothing is installed`, `format` gives `files are left as they are`, and `lint`, `typecheck` and `test` give `the check is skipped`.
  - `def __init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None) -> None`: the `languages` entry of the pack, kept as `self.declared`; `None` means none declared.
  - `describe() -> PackDescription`: `toolchains == ["default"]`, interface version `"1"`.
  - `configured(config: HarnessConfig) -> LanguagePack`: a new `GenericPack` on the entry of `config.languages` whose id is `generic`, or on none. `self` never changes.
  - `commands(toolchain: str) -> List[ToolchainCommand]`: the declared commands only, in the order of `COMMAND_NAMES`, each with the arguments and the working folder of its entry, and `CostClass.HEAVY` for `HEAVY_COMMANDS`, else `CostClass.LIGHT`. A toolchain other than `default` raises `SELanguagePackToolchainUnknownError`.
  - `lacks() -> List[PackLack]`: one per undeclared name, in the order of `COMMAND_NAMES`, with `pack="generic"`, the replacement above, and the message `The generic pack has no <name> command in harness.yaml: <replacement>.`
  - `checks(changed_paths: Sequence[str]) -> List[ToolchainCommand]`: the declared commands of `CHECK_NAMES` when there is at least one path, else `[]`.
  - `hook_commands(path: str) -> List[ToolchainCommand]`: always `[]`, since a declared command works on the whole project.
  - `ci_steps(config: HarnessConfig) -> List[CiStep]`: one step per declared command of `STEP_NAMES`, with the same name, arguments and working folder and no tool version.
  - `skeleton(config, folders)`, `rules()`, `config_files()`, `read_settings(file)`, `agent_instructions(kind)`, `scan(path, source)`: always `[]`.
  - `recognise(folder: Path) -> Optional[PackRecognition]`: `PackRecognition(folders=["."], package_manager=<manager>)` when a marker file is found at the top of the folder (`go.mod` gives `go`, `Cargo.toml` gives `cargo`), else `None`.
  - `propose_commands(folder: Path) -> List[CommandProposal]`: what `CommandProposer().propose(folder)` returns.
  - `entry(confirmed: Sequence[CommandProposal]) -> LanguageConfig`: the `languages` entry of the confirmed proposals, the first one kept for a name given twice, and `LanguageConfig(id="generic")` for none. It writes nothing.

Used: `hscaffold.model.extension.pack.lack.lack.PackLack` (`pack`, `command`, `replacement`, `message`); `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = "."`, `file: str`, `line: int`); `hscaffold.model.core.config.language.config.LanguageConfig` with `commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]]`, written `commands: {lint: {command: "go vet ./...", working-folder: "."}}`; `LanguageCommandConfig.arguments -> List[str]`.

### <a id="k05"></a>K05: Tests of the command proposals of an existing project

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/generic/proposal/test_proposal.py`
- `tests/extension/pack/generic/proposal/marker/test_marker.py`
- `tests/extension/pack/generic/proposal/script/test_script.py`
- `tests/extension/pack/generic/proposal/step/test_step.py`

**Done when:** `uv run pytest --collect-only -q tests/extension/pack/generic/proposal` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check tests/extension/pack/generic/proposal` passes.

**Brief:**

Write the tests of the commands the generic pack proposes to `adopt`, before the code exists. Read `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criterion 3), `docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md` (UC-F2-01: the scan writes nothing, cites its source, goes on after an unreadable file, never prints a secret, follows no link outside the root) and the tests rules of `AGENT.md`.

One class per file, on real folders built below `tmp_path`:
- `marker/test_marker.py` (`TestMarkerProposalSource`): the commands of `go.mod`, `Cargo.toml` and a `.sln` file, an empty folder, a marker in a sub-folder that is not read, and `manager`.
- `script/test_script.py` (`TestScriptProposalSource`): `package.json` with each lock file, the script names of the table, the line of each script, the `no test specified` script left out, `composer.json`, a file that is no valid JSON.
- `step/test_step.py` (`TestStepProposalSource`): a GitHub workflow with a one-line `run`, a block `run: |` and a `working-directory`, a GitLab file, a Bitbucket file, and each kind of line left out. One case puts a made-up token behind a `$` variable and one puts a shell operator in the line. Check the exact line of each command. Check with `caplog` that no command text is logged.
- `test_proposal.py` (`TestCommandProposer`): one proposal per command, in order, the precedence of the sources, an empty folder, two calls with equal answers, and the bytes of the folder the same before and after. Then take the proposals, confirm only some, and check that the entry built by `GenericPack().entry(confirmed)` holds those only, and that no file was written before or after.

The code under test does not exist yet: an import error of a module pinned below is the only collection error allowed.

Interface (the tests and the code meet on it): `CommandProposal` is `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = "."`, `file: str`, `line: int`). `LanguageCommand` is `hscaffold.model.core.config.language.enums.LanguageCommand` (`install`, `format`, `lint`, `typecheck`, `test`). Every class takes `logger: Optional[Logger] = None` last and has no other argument.

Module `hscaffold.extension.pack.generic.proposal.source`
- `class ProposalSource(ABC)`: `@abstractmethod def find(self, folder: Path) -> List[CommandProposal]`. Every source only reads. A missing file gives nothing. A file that cannot be read or parsed, or a link that leaves the folder, is a `WARNING` with its path and gives nothing: no source raises. A line that `LanguageCommandConfig` refuses is left out. No command text is ever logged, only the file and the line.

Module `hscaffold.extension.pack.generic.proposal.marker.marker`
- `class MarkerProposalSource(ProposalSource)`: looks at the top of the folder only, in the order of its table, and cites line 1 of the marker file.
  - `go.mod`, manager `go`: `go mod download`, `gofmt -w .`, `go vet ./...`, `go build ./...`, `go test ./...`.
  - `Cargo.toml`, `cargo`: `cargo fetch`, `cargo fmt`, `cargo clippy`, `cargo check`, `cargo test`.
  - `pom.xml`, `maven`: typecheck `mvn compile`, test `mvn test`.
  - `build.gradle` or `build.gradle.kts`, `gradle`: typecheck `gradle classes`, test `gradle test`.
  - `Gemfile`, `bundler`: install `bundle install`.
  - `composer.json`, `composer`: install `composer install`.
  - `mix.exs`, `mix`: install `mix deps.get`, format `mix format`, typecheck `mix compile`, test `mix test`.
  - `*.sln`, `dotnet`: install `dotnet restore`, format `dotnet format`, typecheck `dotnet build`, test `dotnet test`.
  - Where five commands are listed, they are install, format, lint, typecheck and test.
  - `def manager(self, folder: Path) -> Optional[str]`: the manager of the first marker found, else `None`.

Module `hscaffold.extension.pack.generic.proposal.script.script`
- `class ScriptProposalSource(ProposalSource)`: the `scripts` of `package.json`, then of `composer.json`, at the top of the folder.
  - Script names, the first present winning: format `format`, `fmt`; lint `lint`; typecheck `typecheck`, `type-check`, `check-types`; test `test`.
  - `package.json`: `<runner> run <script>`, the runner being `pnpm` with a `pnpm-lock.yaml`, `yarn` with a `yarn.lock`, else `npm`. It also proposes install, `<runner> install`, at line 1. A script whose text holds `no test specified` is left out.
  - `composer.json`: `composer run-script <script>`.
  - The line is that of the script's key.

Module `hscaffold.extension.pack.generic.proposal.step.step`
- `class StepProposalSource(ProposalSource)`: the steps of `.github/workflows/*.yml` and `*.yaml` (sorted by name), `.gitlab-ci.yml` and `bitbucket-pipelines.yml`: every line of the strings under the keys `run`, `script` and `before_script`, at any depth, in file order.
  - A line is named after the first of these whose word it holds, whatever the case, the word having no letter or digit on either side: install `install`, `restore`; format `format`, `fmt`; lint `lint`, `clippy`, `vet`; typecheck `typecheck`, `type-check`, `check-types`; test `test`, `tests`.
  - Left out: a line with a `$`, one `LanguageCommandConfig` refuses (a shell operator, an unclosed quote), a format line that holds `check`, and a line whose program is `sudo`, `apt`, `apt-get`, `brew`, `choco` or `echo`.
  - The line number is that of the command itself, inside a block too. The `working-directory` beside a `run` is the working folder when it is relative and holds no `$`, else `.`.

Module `hscaffold.extension.pack.generic.proposal.proposal`
- `class CommandProposer`: `def propose(self, folder: Path) -> List[CommandProposal]`: at most one proposal per command, in the order install, format, lint, typecheck, test, the first one found winning: the scripts, then the CI steps, then the marker files.

Module `hscaffold.extension.pack.generic.generic`
- `GenericPack().entry(confirmed: Sequence[CommandProposal]) -> LanguageConfig`: the `languages` entry of the confirmed proposals, `LanguageConfig(id="generic")` for none. It writes nothing.

### <a id="k06"></a>K06: The contract suite runs on the generic pack of a stand-in project

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/contract/language/pack/conftest.py`
- `tests/contract/language/pack/fake/stand_in_project_pack.py`

**Done when:** `uv run pytest --collect-only -q tests/contract/language/pack` reports no error but the import of `hscaffold.extension.pack.generic.generic`, and `uv run ruff check tests/contract/language/pack` passes.

**Brief:**

Make the contract suite of I-T02-01 run on the generic pack with the commands of a stand-in project. Read `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01, "Tests"), `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criterion 6 and "Tests") and the tests rules of `AGENT.md`.

The suite builds each registered pack with `pack_class()` and asks it for the five commands. The generic pack has only those its project declares, so the suite must build it as a project that declares all five would.
- `fake/stand_in_project_pack.py`: the class of the interface below.
- `conftest.py`: in `pytest_generate_tests`, use `StandInProjectPack` in place of the registered class that takes its commands from its entry (`TAKES_COMMANDS`), with the id `GenericPack` in the test names. Every other registered pack and the fake one stay as they are. Change nothing else.

**Never change `contract.py`, `test_contract.py`, `test_failures.py` or `test_registration.py`**: `contract.py` is held by another ticket, and the generic pack must pass the suite as it is. The class imported does not exist yet, so the only collection error allowed is its import.

Interface (the tests and the code meet on it): Module `tests.contract.language.pack.fake.stand_in_project_pack`
- `class StandInProjectPack(GenericPack)`: `def __init__(self, logger: Optional[Logger] = None) -> None` calls `super().__init__` with `LanguageConfig.model_validate({"id": "generic", "commands": {...}})` that declares the five commands, each `stand-in <name>` with the working folder `.`.

Module `hscaffold.extension.pack.generic.generic`, entry point `generic` of the group `hscaffold.language_packs`
- `class GenericPack(LanguagePack)`, `ID = "generic"`, `TAKES_COMMANDS = True` (`LanguagePack.TAKES_COMMANDS` is `False`), `def __init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None) -> None`.
  - `describe()`: toolchains `["default"]`, interface version `"1"`, a comment style for each of its extensions.
  - `commands(toolchain)`: the declared commands in the order of `COMMAND_NAMES`; a toolchain other than `default` raises `SELanguagePackToolchainUnknownError`.
  - `skeleton`, `rules`, `config_files`, `read_settings`, `agent_instructions`, `scan`, `hook_commands`: `[]`.
  - `checks(changed_paths)`: the declared `lint`, `typecheck` and `test`, or `[]` for no path. `ci_steps(config)`: one step per declared `install`, `lint`, `typecheck` and `test`.
  - `recognise(folder)`: `None` for an empty folder.

`LanguageConfig` is `hscaffold.model.core.config.language.config.LanguageConfig`, its new key written `commands: {lint: {command: "stand-in lint", working-folder: "."}}`.

### <a id="k07"></a>K07: Tests of the engine with the generic pack: pack set, done screen, wizard, rules, unchanged projects

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/generation/pack/test_configured.py`
- `tests/module/setup/generation/test_lack.py`
- `tests/module/setup/wizard/step/language/test_order.py`
- `tests/module/setup/wizard/step/language/fake/declared_command_pack.py`
- `tests/extension/pack/generic/run/test_run.py`
- `tests/extension/pack/generic/rule/test_kind.py`
- `tests/extension/pack/generic/test_unchanged.py`

**Done when:** `uv run pytest --collect-only -q tests/module/setup/generation tests/module/setup/wizard/step/language tests/extension/pack/generic/run tests/extension/pack/generic/rule tests/extension/pack/generic/test_unchanged.py` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check` passes on the files written.

**Brief:**

Write the tests of the engine using the generic pack, before the code exists. Read `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 1, 2, 4, 7 and 8), `docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md` (BR-F7-07), `docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md` (D45), `docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md` (D47), `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07) and the tests rules of `AGENT.md`. Change no existing test.

- `generation/pack/test_configured.py` (`TestConfiguredPacks`): the generic pack built with the commands of its entry, two calls giving new packs, the lacks of a configuration, none for Python and TypeScript, and `commands` in the entry of the Python pack refused.
- `generation/test_lack.py` (`TestGenerationLack`): a project whose only language is generic with `lint` and `test` is generated with exit code 0, and its done screen shows each of the three undeclared commands as skipped with its replacement. `tests/e2e/generation/helpers.py` shows how to build the roots, the console and the generation; write the `harness.yaml` in the test.
- `wizard/step/language/test_order.py` (`TestLanguageOrder`) with `fake/declared_command_pack.py`, a pack with `TAKES_COMMANDS = True` whose id sorts before `multi`: it is listed last and is never the default, and the default stays the pack it was. Use the fixtures of the folder's `conftest.py` and `ThrowAwayPackage`.
- `generic/run/test_run.py` (`TestGenericRun`): a stand-in project whose five commands run a small Python script through `sys.executable` (as a POSIX path, quoted with `shlex.quote`) in two working folders. Take the pack from `PackSet`, run each command with `FixedCommandFactory(arguments, folder).create()` of `hscaffold.engine.orchestrator.run.command.factory.factory`, `await run.execute()` through `asyncio.run`, and check `run.result.exit_code` and the folder each ran in.
- `generic/rule/test_kind.py` (`TestGenericRuleKind`): on a project whose `languages` is the generic entry, a rule of each kind `command`, `pattern` and `test` passes when it proves itself on its examples and fails when its broken example passes, and a `review` beside a `pattern` passes while a `review` alone is refused. Follow `tests/module/rule/check/test_run.py` and `tests/module/rule/enforcer/test_proof.py`. If `EnforcerKind` already has a `structure` member when you work, add its case for a language its engine parses; if not, add none and say so in your result.
- `generic/test_unchanged.py` (`TestUnchangedProject`): for a Python, a TypeScript and a mixed project with none of the new keys, the configuration is written as it was read, `PackSet` builds the same packs and no generic one, no lack is reported, no skeleton file comes from the generic pack (no pack of `PackSet().packs(config)` is a `GenericPack`, and `GenericPack().skeleton(...)` gives `[]`; never look for the word `generic` in a target path or a template name, since the Python pack's own templates hold it, as `convention/scanner/annotation/builtin-generics.py.tpl`, whose target is `tests/convention/fixtures/builtin-generics/src/demo/pkg/generic.py.txt`), and `HookSetFile().of_pack(GenericPack)` of `hscaffold.module.rule.hook.set.set` is `None`.

All tests run on Windows, macOS and Linux (`docs/specs/05-non-functional/platforms.md`).

Interface (the tests and the code meet on it): Module `hscaffold.module.setup.generation.pack.set`, class `PackSet`
- `def packs(self, config: HarnessConfig) -> List[LanguagePack]`: as today, but each new pack is replaced by its `configured(config)`. `SELanguagePackCommandsRefusedError` (`hscaffold.model.extension.pack.exception`, exit code `ExitCode.USAGE`) goes through when an entry gives `commands` to a pack that takes none.
- `def lacks(self, config: HarnessConfig) -> List[PackLack]` (new): the lacks of each pack of the configuration, in order, each logged at `WARNING`.

Module `hscaffold.module.setup.generation.generation`, class `SetupGeneration`
- `finish(config, performer, started, problems)` keeps its signature and adds to the skipped steps of the done screen one row per lack of `self.packs.lacks(config)`: the title `<pack> <command>` and the reason `no command is declared, <replacement>`. The screen prints `generic format: no command is declared, files are left as they are.` The exit code does not change.

Module `hscaffold.module.setup.wizard.step.language.language`, class `LanguageStep`
- The question lists the packs whose `TAKES_COMMANDS` is true after the others, each group in the order of the registry. The default stays the first pack listed. `packs()` still returns the order of the registry.

Module `hscaffold.extension.pack.pack`, class `LanguagePack`: `TAKES_COMMANDS: ClassVar[bool] = False`, `configured(self, config: HarnessConfig) -> LanguagePack` returning `self` by default, `lacks(self) -> List[PackLack]` returning `[]` by default.

Module `hscaffold.extension.pack.generic.generic`, entry point `generic`: `class GenericPack(LanguagePack)`, `TAKES_COMMANDS = True`, `__init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None)`. `commands("default")` gives the declared `ToolchainCommand`s only (`name`, `arguments`, `working_folder`, `cost_class`), in the order install, format, lint, typecheck, test. `skeleton` and `rules` give `[]`. `lacks()` gives one `PackLack` per undeclared command, whose replacement is `nothing is installed` for install, `files are left as they are` for format and `the check is skipped` for lint, typecheck and test.

Module `hscaffold.model.extension.pack.lack.lack`: `class PackLack(BaseModel)` with `pack`, `command`, `replacement` and `message`, all strings.

In harness.yaml: `languages: [{id: generic, commands: {lint: {command: "go vet ./...", working-folder: "."}}}]`, `working-folder` being optional.

### <a id="k08"></a>K08: Tests of the doctor reporting the commands a pack lacks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/doctor/pack/test_lack.py`

**Done when:** `uv run pytest --collect-only -q tests/module/lifecycle/doctor` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check tests/module/lifecycle/doctor` passes.

**Brief:**

Write the tests of the doctor lines that name the commands a language pack lacks, before the code exists. Read `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 2 and 8) and `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07, criterion 3: the report prints each lack and says what replaces it), and the tests rules of `AGENT.md`.

One class `TestDoctorPackLack`, with the fixtures of `tests/module/lifecycle/doctor/conftest.py` and the helpers of `tests/module/lifecycle/doctor/helpers.py` (read both, and `test_health.py`, and change none of them). The test rewrites the `harness.yaml` of the `healthy` project to use the generic pack. Cover:
- one warning per undeclared command, with its message, and the exit code still `ExitCode.SUCCESS`;
- no line when the five commands are declared;
- a healthy Python project whose report is the same as today, with no warning;
- no line with `drift_only`, or when the project scope is not installed;
- a Python entry with `commands` reported as a failure with its cause and its fix;
- a language whose pack is not installed, which adds no line and raises nothing.

The folder `doctor/` already holds five Python files, so the test goes in its own sub-folder `pack/`.

Interface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.doctor.doctor`, class `Doctor`
- `__init__` gains `packs: Optional[PackSet] = None`, just before `logger`, kept as `self.packs`, a new `PackSet()` when `None`. Every other argument is unchanged.
- `diagnose()` adds, when the configuration is read, the project scope is installed and `drift_only` is false, in the section `CheckSection.PROJECT_SCOPE` after the lines of the AI tools and of the overrides:
  - one `DoctorCheck` per lack of `self.packs.lacks(config)`: `status=CheckStatus.WARN`, `subject=<pack id>`, `detail=<message of the lack>`;
  - for an `SELanguagePackError`, one `DoctorCheck` with `status=CheckStatus.FAIL`, `subject=<pack_id of the error>`, `detail=<its cause>`, `fix=<its action>`;
  - for an `SERegistryError` or an `SEPackSetPackInvalid`, no line, only a `WARNING` in the log.

Module `hscaffold.module.setup.generation.pack.set`, class `PackSet`: `def lacks(self, config: HarnessConfig) -> List[PackLack]`.

Module `hscaffold.model.extension.pack.lack.lack`: `class PackLack(BaseModel)` with `pack`, `command`, `replacement` and `message`, all strings. The message of the generic pack is `The generic pack has no <name> command in harness.yaml: <replacement>.`, the replacement being `nothing is installed` for install, `files are left as they are` for format and `the check is skipped` for lint, typecheck and test.

Module `hscaffold.model.extension.pack.exception`: `SELanguagePackCommandsRefusedError(SELanguagePackError)`, raised for `commands` in the entry of a pack that takes none.

In harness.yaml: `languages: [{id: generic, commands: {lint: {command: "go vet ./...", working-folder: "."}}}]`.

### <a id="k09"></a>K09: The commands key of a languages entry

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K17](#k17), [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/language/enums.py`
- `src/hscaffold/model/core/config/language/config.py`
- `src/hscaffold/model/core/config/language/exception/__init__.py`
- `src/hscaffold/model/core/config/language/exception/language_config_exceptions.py`
- `src/hscaffold/model/core/config/language/command/__init__.py`
- `src/hscaffold/model/core/config/language/command/config.py`
- `src/hscaffold/model/core/config/language/command/exception/__init__.py`
- `src/hscaffold/model/core/config/language/command/exception/language_command_config_exceptions.py`

**Done when:** `uv run pytest tests/model/core/config tests/core/config tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Add the optional `commands` key to a `languages` entry of harness.yaml, as the interface pins it. Apply `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 1 and 8), `docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md` (I-T01-02), `docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md` (D47), and `AGENT.md`: Pydantic models, exceptions, messages, docstrings; models never log.

- An entry with neither `toolchain` nor `commands` is still written as its bare id, and one with a toolchain as today. The existing tests of `tests/model/core/config/` and `tests/core/config/` must pass unchanged.
- Models of `model/core/` import nothing of `model/extension/`: write the check of the working folder in the model.
- **No name of a language pack may appear in a string or an identifier here** (`tests/extension/pack/test_language_name.py` fails on one, `generic` included; docstrings are left out).
- The refusal of a command never quotes it, since a person may have typed a credential in it.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.language.enums`
- `@unique class LanguageCommand(StrEnum)`: `INSTALL = "install"`, `FORMAT = "format"`, `LINT = "lint"`, `TYPECHECK = "typecheck"`, `TEST = "test"`, in this order.

Module `hscaffold.model.core.config.language.command.config`
- `class LanguageCommandConfig(HarnessSection)`, `SECTION: ClassVar[str] = "languages.commands"`, `SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = ("&&", "||", "|", ";", "&", ">", ">>", "<")`.
  - `command: str` (key `command`, required): one command line, stripped. Refused with `SELanguageCommandConfigInvalidCommand` when it is not a string, is empty, holds a line break, has an unclosed quote, or has an argument equal to one of `SHELL_OPERATORS`. The message never quotes the value.
  - `working_folder: str = "."` (key `working-folder`): a relative POSIX folder, stripped, `None` gives `"."`. Refused with `SELanguageCommandConfigInvalidWorkingFolder` when it is not a string, is empty, holds a backslash or a `..` part, starts with `/` or `~`, or has a drive letter.
  - `@property def arguments(self) -> List[str]`: the command line split with `shlex.split` in POSIX mode.

Module `hscaffold.model.core.config.language.command.exception` (file `language_command_config_exceptions.py`, re-exported by the package)
- `SEInvalidLanguageCommandConfigException(SEInvalidHarnessConfigException)`, then `SELanguageCommandConfigInvalidCommand` and `SELanguageCommandConfigInvalidWorkingFolder`, both subclasses of it. Each takes `(cause: str, action: str)`.

Module `hscaffold.model.core.config.language.config`
- `LanguageConfig` gains, after `id` and `toolchain`, `commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]] = None`. `None` stays `None`. A value that is not a mapping, an empty mapping or a key that is not one of the five names raises `SELanguageConfigInvalidCommands`, whose action names the five. An entry's own fault raises the exception of `LanguageCommandConfig` (or of `HarnessSection` for an unknown, missing or credential key).
- Serialised form: the bare id when neither `toolchain` nor `commands` is set, else `{"id": ..., "toolchain": ... (only when set), "commands": {"lint": {"command": "go vet ./...", "working-folder": "."}} (only when set)}`, the commands in the order of `LanguageCommand`, with plain string keys.

Module `hscaffold.model.core.config.language.exception`
- gains `SELanguageConfigInvalidCommands(SEInvalidLanguageConfigException)`.

### <a id="k10"></a>K10: The pack lack and command proposal models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/pack/lack/__init__.py`
- `src/hscaffold/model/extension/pack/lack/lack.py`
- `src/hscaffold/model/extension/pack/lack/exception/__init__.py`
- `src/hscaffold/model/extension/pack/lack/exception/pack_lack_exceptions.py`
- `src/hscaffold/model/extension/pack/toolchain/proposal/__init__.py`
- `src/hscaffold/model/extension/pack/toolchain/proposal/proposal.py`
- `src/hscaffold/model/extension/pack/toolchain/proposal/exception/__init__.py`
- `src/hscaffold/model/extension/pack/toolchain/proposal/exception/command_proposal_exceptions.py`
- `src/hscaffold/model/extension/pack/exception/__init__.py`
- `src/hscaffold/model/extension/pack/exception/language_pack_errors.py`
- `tests/model/extension/pack/exception/test_language_pack_errors.py`

**Done when:** `uv run pytest tests/model/extension/pack tests/extension/pack/test_language_name.py tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Write the two models and the error the interface pins. Apply `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 2 and 3), `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07), `docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md` (UC-F2-01), and `AGENT.md`: Pydantic models, exceptions, messages, docstrings; models never log.

`src/hscaffold/model/extension/pack/toolchain/command/` shows the shape of a model with its exceptions, and `src/hscaffold/model/extension/pack/relative/path/path.py` checks a relative path. In `language_pack_errors.py`, keep the errors after the base class sorted by name. **No name of a language pack may appear in a string or an identifier here**, `generic` included (`tests/extension/pack/test_language_name.py`).

Interface (the tests and the code meet on it): Module `hscaffold.model.extension.pack.lack.lack`
- `class PackLack(BaseModel)`, `extra="forbid"`, `frozen=True`, four required non-empty strings, stripped:
  - `pack: str`, the id of the pack; refused with `SEPackLackInvalidPack`.
  - `command: str`, the name of the command the pack lacks, such as `lint`; refused with `SEPackLackInvalidCommand`.
  - `replacement: str`, what replaces it; refused with `SEPackLackInvalidReplacement`.
  - `message: str`, the sentence for the person; refused with `SEPackLackInvalidMessage`.

Module `hscaffold.model.extension.pack.lack.exception` (file `pack_lack_exceptions.py`, re-exported)
- `SEInvalidPackLackException(SEInvalidModelException)`, then the four exceptions above, subclasses of it.

Module `hscaffold.model.extension.pack.toolchain.proposal.proposal`
- `class CommandProposal(BaseModel)`, `extra="forbid"`, `frozen=True`, `LINE_MIN: ClassVar[int] = 1`:
  - `name: LanguageCommand` (`hscaffold.model.core.config.language.enums`, values `install`, `format`, `lint`, `typecheck`, `test`), or its string value; refused with `SECommandProposalInvalidName`.
  - `command: str`, the command line, non-empty, stripped; refused with `SECommandProposalInvalidCommand`, whose message never quotes the value.
  - `working_folder: str = "."`, a relative POSIX folder (`RelativePath`), `None` gives `"."`; refused with `SECommandProposalInvalidWorkingFolder`.
  - `file: str`, the relative POSIX path of the file it was found in, never the root; refused with `SECommandProposalInvalidFile`.
  - `line: int`, at least `LINE_MIN`, never a boolean; refused with `SECommandProposalInvalidLine`.

Module `hscaffold.model.extension.pack.toolchain.proposal.exception` (file `command_proposal_exceptions.py`, re-exported)
- `SEInvalidCommandProposalException(SEInvalidModelException)`, then the five exceptions above, subclasses of it.

Module `hscaffold.model.extension.pack.exception`
- gains `SELanguagePackCommandsRefusedError(SELanguagePackError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`, raised for `commands` in the entry of a pack that takes none. Its constructor is its base's: `(pack_id: str, cause: str, action: str)`.

### <a id="k17"></a>K17: README of the configuration models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/core/config/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing.

**Brief:**

Update the README of `src/hscaffold/model/core/config/` for the optional `commands` key of a `languages` entry, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/core/config` (`docs/harness/rules/tkt-29.md`, the `readme` skill). Sources: the code of `src/hscaffold/model/core/config/language/`, `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06) and `docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md` (I-T01-02).

Add `LanguageCommand`, `LanguageCommandConfig` and the new field of `LanguageConfig` where the page lists the models, the keys and the exceptions, and in its diagram if it shows `LanguageConfig`. Say that the key is optional and that an entry without it is written as before. Keep the rest of the page.

### <a id="k11"></a>K11: The optional operations of the language pack interface

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K09](#k09), [K10](#k10) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/pack.py`

**Done when:** `uv run pytest tests/extension/pack/test_optional_operation.py tests/extension/pack/test_pack.py tests/extension/pack/test_language_name.py tests/extension/registry tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Add to `LanguagePack` the class attribute and the three optional operations the interface pins, each with a default, so that the interface keeps its version and every existing pack works unchanged. Apply `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01, "Versioning" and "Errors"), `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 7 and 8), `docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md` (D47), and `AGENT.md`.

- They are not abstract and are not in `OPERATIONS`: a pack written before them still passes the contract of the registry.
- Use the `exception-and-log-messages` skill for the `raise` and its log. The action tells the person to remove `commands` from the entry, or to use the pack that takes them, without naming it.
- **No name of a language pack may appear in a string or an identifier of this file**, `generic` included (`tests/extension/pack/test_language_name.py`).
- Change no pack.

Interface (the tests and the code meet on it): Module `hscaffold.extension.pack.pack`, class `LanguagePack(ABC)`, unchanged but for:
- `TAKES_COMMANDS: ClassVar[bool] = False`: whether the pack takes its commands from its `languages` entry.
- `def configured(self, config: HarnessConfig) -> LanguagePack`: the pack as its entry of the configuration sets it. The default returns `self`. When the entry whose `id` is `self.describe().id` has `commands` and the pack takes none, it logs an error and raises `SELanguagePackCommandsRefusedError(pack_id, cause, action)`.
- `def lacks(self) -> List[PackLack]`: the commands the pack lacks, with what replaces each. The default returns `[]`.
- `def propose_commands(self, folder: Path) -> List[CommandProposal]`: the commands found in an existing project, each with the file and the line it was found at, writing nothing. The default returns `[]`.
- `INTERFACE_VERSION`, `OPERATIONS`, `COMMAND_NAMES` and `CONTRACT` do not change.

Used from other modules:
- `hscaffold.model.extension.pack.lack.lack.PackLack` (`pack: str`, `command: str`, `replacement: str`, `message: str`).
- `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = "."`, `file: str`, `line: int`).
- `hscaffold.model.extension.pack.exception.SELanguagePackCommandsRefusedError(SELanguagePackError)`, `EXIT_CODE = ExitCode.USAGE`.
- `LanguageConfig.commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]] = None`, written in harness.yaml as `commands: {lint: {command: "go vet ./...", working-folder: "."}}`.

### <a id="k12"></a>K12: The sources of the command proposals

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K09](#k09), [K10](#k10) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/generic/__init__.py`
- `src/hscaffold/extension/pack/generic/proposal/__init__.py`
- `src/hscaffold/extension/pack/generic/proposal/proposal.py`
- `src/hscaffold/extension/pack/generic/proposal/source.py`
- `src/hscaffold/extension/pack/generic/proposal/marker/__init__.py`
- `src/hscaffold/extension/pack/generic/proposal/marker/marker.py`
- `src/hscaffold/extension/pack/generic/proposal/script/__init__.py`
- `src/hscaffold/extension/pack/generic/proposal/script/script.py`
- `src/hscaffold/extension/pack/generic/proposal/step/__init__.py`
- `src/hscaffold/extension/pack/generic/proposal/step/step.py`

**Done when:** `uv run pytest tests/extension/pack/generic/proposal tests/convention -n 2` passes, but for the import of `hscaffold.extension.pack.generic.generic` in `test_proposal.py`, and `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Write the classes that read an existing project and propose the commands of the generic pack, each with where it was found. Apply `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criterion 3), `docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md` (UC-F2-01: nothing is written, an unreadable file never stops the scan, a secret is never printed, no link outside the root is followed, paths have forward slashes), and `AGENT.md`.

- The tables of markers, script names and words are `ClassVar`s, as `TOOLCHAINS` is in `src/hscaffold/extension/pack/python/python.py`. Do not touch `src/hscaffold/conf/app.yaml`: another ticket holds it.
- Read the CI files with `yaml.compose` and the line of each node (`start_mark`), so that the line of a command inside a block is right. Read with `encoding="utf-8"`.
- The four `__init__.py` files and the pack's own are empty.
- These files are a pack: import the engine's models and interfaces, never another pack.
- The part of the interface about `GenericPack` is built by another task. In `test_proposal.py`, only the test that uses it fails until then.

Interface (the tests and the code meet on it): `CommandProposal` is `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = "."`, `file: str`, `line: int`). `LanguageCommand` is `hscaffold.model.core.config.language.enums.LanguageCommand` (`install`, `format`, `lint`, `typecheck`, `test`). Every class takes `logger: Optional[Logger] = None` last and has no other argument.

Module `hscaffold.extension.pack.generic.proposal.source`
- `class ProposalSource(ABC)`: `@abstractmethod def find(self, folder: Path) -> List[CommandProposal]`. Every source only reads. A missing file gives nothing. A file that cannot be read or parsed, or a link that leaves the folder, is a `WARNING` with its path and gives nothing: no source raises. A line that `LanguageCommandConfig` refuses is left out. No command text is ever logged, only the file and the line.

Module `hscaffold.extension.pack.generic.proposal.marker.marker`
- `class MarkerProposalSource(ProposalSource)`: looks at the top of the folder only, in the order of its table, and cites line 1 of the marker file.
  - `go.mod`, manager `go`: `go mod download`, `gofmt -w .`, `go vet ./...`, `go build ./...`, `go test ./...`.
  - `Cargo.toml`, `cargo`: `cargo fetch`, `cargo fmt`, `cargo clippy`, `cargo check`, `cargo test`.
  - `pom.xml`, `maven`: typecheck `mvn compile`, test `mvn test`.
  - `build.gradle` or `build.gradle.kts`, `gradle`: typecheck `gradle classes`, test `gradle test`.
  - `Gemfile`, `bundler`: install `bundle install`.
  - `composer.json`, `composer`: install `composer install`.
  - `mix.exs`, `mix`: install `mix deps.get`, format `mix format`, typecheck `mix compile`, test `mix test`.
  - `*.sln`, `dotnet`: install `dotnet restore`, format `dotnet format`, typecheck `dotnet build`, test `dotnet test`.
  - Where five commands are listed, they are install, format, lint, typecheck and test.
  - `def manager(self, folder: Path) -> Optional[str]`: the manager of the first marker found, else `None`.

Module `hscaffold.extension.pack.generic.proposal.script.script`
- `class ScriptProposalSource(ProposalSource)`: the `scripts` of `package.json`, then of `composer.json`, at the top of the folder.
  - Script names, the first present winning: format `format`, `fmt`; lint `lint`; typecheck `typecheck`, `type-check`, `check-types`; test `test`.
  - `package.json`: `<runner> run <script>`, the runner being `pnpm` with a `pnpm-lock.yaml`, `yarn` with a `yarn.lock`, else `npm`. It also proposes install, `<runner> install`, at line 1. A script whose text holds `no test specified` is left out.
  - `composer.json`: `composer run-script <script>`.
  - The line is that of the script's key.

Module `hscaffold.extension.pack.generic.proposal.step.step`
- `class StepProposalSource(ProposalSource)`: the steps of `.github/workflows/*.yml` and `*.yaml` (sorted by name), `.gitlab-ci.yml` and `bitbucket-pipelines.yml`: every line of the strings under the keys `run`, `script` and `before_script`, at any depth, in file order.
  - A line is named after the first of these whose word it holds, whatever the case, the word having no letter or digit on either side: install `install`, `restore`; format `format`, `fmt`; lint `lint`, `clippy`, `vet`; typecheck `typecheck`, `type-check`, `check-types`; test `test`, `tests`.
  - Left out: a line with a `$`, one `LanguageCommandConfig` refuses (a shell operator, an unclosed quote), a format line that holds `check`, and a line whose program is `sudo`, `apt`, `apt-get`, `brew`, `choco` or `echo`.
  - The line number is that of the command itself, inside a block too. The `working-directory` beside a `run` is the working folder when it is relative and holds no `$`, else `.`.

Module `hscaffold.extension.pack.generic.proposal.proposal`
- `class CommandProposer`: `def propose(self, folder: Path) -> List[CommandProposal]`: at most one proposal per command, in the order install, format, lint, typecheck, test, the first one found winning: the scripts, then the CI steps, then the marker files.

Module `hscaffold.extension.pack.generic.generic`
- `GenericPack().entry(confirmed: Sequence[CommandProposal]) -> LanguageConfig`: the `languages` entry of the confirmed proposals, `LanguageConfig(id="generic")` for none. It writes nothing.

### <a id="k13"></a>K13: The generic pack and its registration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K04](#k04), [K05](#k05), [K06](#k06), [K11](#k11), [K12](#k12) | [K14](#k14), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/generic/generic.py`
- `pyproject.toml`

**Done when:** After `uv sync`, `uv run pytest tests/extension/pack/generic/test_description.py tests/extension/pack/generic/test_commands.py tests/extension/pack/generic/test_operations.py tests/extension/pack/generic/proposal tests/contract/language/pack tests/extension/registry tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Write `GenericPack` as the interface pins it, and register it. Apply `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 1, 2, 3, 5 and 6), `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01: a pack holds no state, calls no network, never prints, never runs a command), `docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md` (BR-F7-05), `docs/specs/06-decisions/product/d3-language-packs.md` (D3), and `AGENT.md`.

- In `pyproject.toml`, add only the line `generic = "hscaffold.extension.pack.generic.generic:GenericPack"` to `[project.entry-points."hscaffold.language_packs"]`, after the existing ones. Other tickets change this file: touch no other line. Adding an entry point does not change `uv.lock`.
- Run `uv sync` so that the installed metadata has the new entry point before you run the tests.
- `src/hscaffold/extension/pack/python/python.py` shows the shape of a pack. Never import another pack.
- The contract suite must pass as it is: never change `tests/contract/language/pack/contract.py`.
- The default of the setup wizard is fixed by the next task, which lists this pack last: a wizard test that fails only because the generic pack is now listed first is expected here. Report it, and change nothing for it.

Interface (the tests and the code meet on it): Module `hscaffold.extension.pack.generic.generic`, entry point `generic` of the group `hscaffold.language_packs`
- `class GenericPack(LanguagePack)`
  - `ID = "generic"`, `NAME = "Generic"`, `TAKES_COMMANDS = True`, `TOOLCHAIN = "default"`.
  - `EXTENSIONS = (".go", ".rs", ".java", ".kt", ".rb", ".php", ".ex", ".exs", ".cs")`; `COMMENT_STYLES`: `.rb`, `.ex` and `.exs` are `CommentStyle.HASH`, the others `CommentStyle.SLASH`.
  - `HEAVY_COMMANDS = ("install", "typecheck", "test")`, `CHECK_NAMES = ("lint", "typecheck", "test")`, `STEP_NAMES = ("install", "lint", "typecheck", "test")`.
  - `REPLACEMENTS: ClassVar[Dict[str, str]]`: `install` gives `nothing is installed`, `format` gives `files are left as they are`, and `lint`, `typecheck` and `test` give `the check is skipped`.
  - `def __init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None) -> None`: the `languages` entry of the pack, kept as `self.declared`; `None` means none declared.
  - `describe() -> PackDescription`: `toolchains == ["default"]`, interface version `"1"`.
  - `configured(config: HarnessConfig) -> LanguagePack`: a new `GenericPack` on the entry of `config.languages` whose id is `generic`, or on none. `self` never changes.
  - `commands(toolchain: str) -> List[ToolchainCommand]`: the declared commands only, in the order of `COMMAND_NAMES`, each with the arguments and the working folder of its entry, and `CostClass.HEAVY` for `HEAVY_COMMANDS`, else `CostClass.LIGHT`. A toolchain other than `default` raises `SELanguagePackToolchainUnknownError`.
  - `lacks() -> List[PackLack]`: one per undeclared name, in the order of `COMMAND_NAMES`, with `pack="generic"`, the replacement above, and the message `The generic pack has no <name> command in harness.yaml: <replacement>.`
  - `checks(changed_paths: Sequence[str]) -> List[ToolchainCommand]`: the declared commands of `CHECK_NAMES` when there is at least one path, else `[]`.
  - `hook_commands(path: str) -> List[ToolchainCommand]`: always `[]`, since a declared command works on the whole project.
  - `ci_steps(config: HarnessConfig) -> List[CiStep]`: one step per declared command of `STEP_NAMES`, with the same name, arguments and working folder and no tool version.
  - `skeleton(config, folders)`, `rules()`, `config_files()`, `read_settings(file)`, `agent_instructions(kind)`, `scan(path, source)`: always `[]`.
  - `recognise(folder: Path) -> Optional[PackRecognition]`: `PackRecognition(folders=["."], package_manager=<manager>)` when a marker file is found at the top of the folder (`MarkerProposalSource().manager(folder)` of `hscaffold.extension.pack.generic.proposal.marker.marker`), else `None`.
  - `propose_commands(folder: Path) -> List[CommandProposal]`: what `CommandProposer().propose(folder)` of `hscaffold.extension.pack.generic.proposal.proposal` returns.
  - `entry(confirmed: Sequence[CommandProposal]) -> LanguageConfig`: the `languages` entry of the confirmed proposals, the first one kept for a name given twice, and `LanguageConfig(id="generic")` for none. It writes nothing.

Used: `hscaffold.model.extension.pack.lack.lack.PackLack` (`pack`, `command`, `replacement`, `message`); `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = "."`, `file: str`, `line: int`); `hscaffold.model.core.config.language.config.LanguageConfig` with `commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]]`, written `commands: {lint: {command: "go vet ./...", working-folder: "."}}`; `LanguageCommandConfig.arguments -> List[str]`.

### <a id="k14"></a>K14: The setup gives each pack its entry and reports its lacks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K07](#k07), [K13](#k13) | [K15](#k15), [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/pack/set.py`
- `src/hscaffold/module/setup/generation/generation.py`
- `src/hscaffold/module/setup/wizard/step/language/language.py`
- `convention/scanner/annotation/builtin-generics.py.tpl`
- `src/hscaffold/model/extension/adapter/ai/run/request/request.py`

**Done when:** `uv run pytest tests/module/setup tests/module/rule tests/extension/pack tests/contract/language tests/e2e/init tests/e2e/replay tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Connect the generic pack to the engine. Apply `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 1, 2, 4, 7 and 8), `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07), `docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md` (BR-F7-07), `docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md` (D47), and `AGENT.md`.

- `PackSet.packs` is where every command of the engine gets its packs, so the declared commands reach them all from there.
- The done screen of `init` names each undeclared command with what replaces it, and the setup still succeeds.
- The wizard must keep its default: registered names are sorted, so the new pack would otherwise come first and become the default answer. Sort on `TAKES_COMMANDS` in the question only.
- **No name of a language pack may appear in a string or an identifier of these files**, `generic` included (`tests/extension/pack/test_language_name.py`).
- In `src/hscaffold/model/extension/adapter/ai/run/request/request.py`, reword the description of the field `tools` ("The generic tools the agent may use.") and the line of the class docstring that says the same, so that neither names a language pack: for example "The tools the agent may use, named the same for every AI coding tool." Change nothing else in that file.
- The templates of the Python pack (`builtin-generics`) are legitimate and stay as they are. If `tests/extension/pack/generic/test_unchanged.py` still fails because it looks for the word `generic` in their paths, report `blocked_by` that test file, which is K07's, never a template or a skeleton target.
- Every existing test of `tests/module/setup/` and `tests/e2e/` passes unchanged.

Interface (the tests and the code meet on it): Module `hscaffold.module.setup.generation.pack.set`, class `PackSet`
- `def packs(self, config: HarnessConfig) -> List[LanguagePack]`: as today, but each new pack is replaced by its `configured(config)`. `SELanguagePackCommandsRefusedError` (`hscaffold.model.extension.pack.exception`, exit code `ExitCode.USAGE`) goes through when an entry gives `commands` to a pack that takes none.
- `def lacks(self, config: HarnessConfig) -> List[PackLack]` (new): the lacks of each pack of the configuration, in order, each logged at `WARNING`.

Module `hscaffold.module.setup.generation.generation`, class `SetupGeneration`
- `finish(config, performer, started, problems)` keeps its signature and adds to the skipped steps of the done screen one row per lack of `self.packs.lacks(config)`: the title `<pack> <command>` and the reason `no command is declared, <replacement>`. The screen prints `generic format: no command is declared, files are left as they are.` The exit code does not change.

Module `hscaffold.module.setup.wizard.step.language.language`, class `LanguageStep`
- The question lists the packs whose `TAKES_COMMANDS` is true after the others, each group in the order of the registry. The default stays the first pack listed. `packs()` still returns the order of the registry.

Module `hscaffold.extension.pack.pack`, class `LanguagePack`: `TAKES_COMMANDS: ClassVar[bool] = False`, `configured(self, config: HarnessConfig) -> LanguagePack` returning `self` by default, `lacks(self) -> List[PackLack]` returning `[]` by default.

Module `hscaffold.extension.pack.generic.generic`, entry point `generic`: `class GenericPack(LanguagePack)`, `TAKES_COMMANDS = True`, `__init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None)`. `commands("default")` gives the declared `ToolchainCommand`s only (`name`, `arguments`, `working_folder`, `cost_class`), in the order install, format, lint, typecheck, test. `skeleton` and `rules` give `[]`. `lacks()` gives one `PackLack` per undeclared command, whose replacement is `nothing is installed` for install, `files are left as they are` for format and `the check is skipped` for lint, typecheck and test.

Module `hscaffold.model.extension.pack.lack.lack`: `class PackLack(BaseModel)` with `pack`, `command`, `replacement` and `message`, all strings.

In harness.yaml: `languages: [{id: generic, commands: {lint: {command: "go vet ./...", working-folder: "."}}}]`, `working-folder` being optional.

### <a id="k20"></a>K20: README of the contract tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `tests/contract/README.md`
- `tests/contract/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/contract` prints nothing.

**Brief:**

Update the README of `tests/contract/` for the generic pack, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/contract` (`docs/harness/rules/tkt-29.md`, the `readme` skill). Sources: `tests/contract/language/pack/conftest.py`, `tests/contract/language/pack/fake/stand_in_project_pack.py`, `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01, "Tests") and `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criterion 6).

Say that the suite runs on every registered language pack, and that the generic pack is built with the commands of a stand-in project, because it has only those its project declares. Another ticket also changes this file: only add or edit the lines this point needs, and keep the rest as it is.

### <a id="k15"></a>K15: The doctor reports the commands a pack lacks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K08](#k08), [K14](#k14) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/doctor/doctor.py`

**Done when:** `uv run pytest tests/module/lifecycle tests/extension/pack/test_language_name.py tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Make `hscaffold doctor` print each command a language pack lacks, with what replaces it, as it does for an AI tool. Apply `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 2 and 8), `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07, criterion 3), and `AGENT.md`.

- Write a private helper under the "Internal Helpers Methods" banner, before the async one, and call it in `diagnose()`.
- A project whose packs lack nothing has the same report and the same exit code as today: every existing test of `tests/module/lifecycle/` passes unchanged.
- The doctor never raises for a pack: it reports.
- **No name of a language pack may appear in a string or an identifier of this file** (`tests/extension/pack/test_language_name.py`).

Interface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.doctor.doctor`, class `Doctor`
- `__init__` gains `packs: Optional[PackSet] = None`, just before `logger`, kept as `self.packs`, a new `PackSet()` when `None`. Every other argument is unchanged.
- `diagnose()` adds, when the configuration is read, the project scope is installed and `drift_only` is false, in the section `CheckSection.PROJECT_SCOPE` after the lines of the AI tools and of the overrides:
  - one `DoctorCheck` per lack of `self.packs.lacks(config)`: `status=CheckStatus.WARN`, `subject=<pack id>`, `detail=<message of the lack>`;
  - for an `SELanguagePackError`, one `DoctorCheck` with `status=CheckStatus.FAIL`, `subject=<pack_id of the error>`, `detail=<its cause>`, `fix=<its action>`;
  - for an `SERegistryError` or an `SEPackSetPackInvalid`, no line, only a `WARNING` in the log.

Module `hscaffold.module.setup.generation.pack.set`, class `PackSet`: `def lacks(self, config: HarnessConfig) -> List[PackLack]`.

Module `hscaffold.model.extension.pack.lack.lack`: `class PackLack(BaseModel)` with `pack`, `command`, `replacement` and `message`, all strings. The message of the generic pack is `The generic pack has no <name> command in harness.yaml: <replacement>.`, the replacement being `nothing is installed` for install, `files are left as they are` for format and `the check is skipped` for lint, typecheck and test.

Module `hscaffold.model.extension.pack.exception`: `SELanguagePackCommandsRefusedError(SELanguagePackError)`, raised for `commands` in the entry of a pack that takes none.

In harness.yaml: `languages: [{id: generic, commands: {lint: {command: "go vet ./...", working-folder: "."}}}]`.

### <a id="k16"></a>K16: README of the generic pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/generic/README.md`
- `src/hscaffold/extension/pack/generic/.graphify/`
- `src/hscaffold/extension/README.md`
- `src/hscaffold/extension/pack/README.md`
- `src/hscaffold/model/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/generic` prints nothing.

**Brief:**

Write the README of the new folder `src/hscaffold/extension/pack/generic/` with the `readme` skill, in the shape of `src/hscaffold/extension/pack/typescript/README.md` (`docs/harness/rules/tkt-29.md`), and draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/pack/generic`. Sources: the code of the folder, `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06), `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01), `docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md` (UC-F2-01) and `docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md` (D45).

Say, in plain British English with no em dash:
- who it is for, and a `harness.yaml` example with `commands`, `command` and `working-folder`;
- that each command is one command line, run without a shell, so that `&&` or a pipe is refused;
- what happens for a command that is not declared, and where it is reported (the done screen of `init`, `hscaffold doctor`);
- what it does not do: no skeleton, no convention test, no hook on an edited file;
- how the proposals for `adopt` are found, in which order, with their file and line, and that nothing is written: `hscaffold adopt` itself comes with a later ticket;
- a Mermaid diagram of the path from the entry to the commands.

Write only what the code does.

### <a id="k18"></a>K18: README of the setup module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/README.md`
- `src/hscaffold/module/setup/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` prints nothing.

**Brief:**

Update the README of `src/hscaffold/module/setup/` for what this ticket changed there, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/setup` (`docs/harness/rules/tkt-29.md`, the `readme` skill). Sources: the code of `generation/pack/set.py`, `generation/generation.py` and `wizard/step/language/language.py` below that folder, and `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06).

Say that `PackSet` gives each pack its `languages` entry, that `PackSet.lacks` lists the commands that are not declared, that the done screen shows them as skipped with what replaces them, and that the wizard lists a pack that takes its commands from its entry after the others. Another ticket also changes this file: only add or edit the lines these points need, and keep the rest as it is.

### <a id="k19"></a>K19: README of the lifecycle module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/module/lifecycle/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` prints nothing.

**Brief:**

Update the README of `src/hscaffold/module/lifecycle/` for the doctor lines that name the commands a language pack lacks, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/lifecycle` (`docs/harness/rules/tkt-29.md`, the `readme` skill). Sources: the code of `doctor/doctor.py` below that folder, `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06) and `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07).

Say where the lines come from, that a lack is a warning that keeps the exit code, and that `commands` given to a pack that takes none is a failure with its fix. Another ticket also changes this file: only add or edit the lines these points need, and keep the rest as it is.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the commands key of a languages entry",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/language/test_enums.py",
      "tests/model/core/config/language/test_commands.py",
      "tests/model/core/config/language/command/test_config.py"
    ],
    "brief": "Write the tests of the new optional `commands` key of a `languages` entry of harness.yaml, before the code exists. Read `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 1 and 8), `docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md` (I-T01-02: the key is optional, a file without it behaves as today), `docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md` (D47) and the tests rules of `AGENT.md`. Use `tests/model/core/config/language/test_config.py` as the style to follow, and do not change it: it must pass unchanged.\n\nCover:\n- `test_enums.py`: one `TestEnums` class, the five members and values, in order.\n- `command/test_config.py`: `TestLanguageCommandConfig` with the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), the `arguments` property with a quoted argument, every refusal listed in the interface, and that a refusal of `command` never quotes the value.\n- `test_commands.py`: `TestLanguageCommands`: the mapping accepted in the file's kebab-case keys, each refusal, the serialised form, the bare id still written for an entry with neither key, `{id, toolchain}` still written as today, and a round trip of a whole configuration through `HarnessConfigFile` of `src/hscaffold/core/config/file.py` (read its public methods first).\n\nThe code under test does not exist yet: an import error of a module pinned below is the only collection error allowed.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.language.enums`\n- `@unique class LanguageCommand(StrEnum)`: `INSTALL = \"install\"`, `FORMAT = \"format\"`, `LINT = \"lint\"`, `TYPECHECK = \"typecheck\"`, `TEST = \"test\"`, in this order.\n\nModule `hscaffold.model.core.config.language.command.config`\n- `class LanguageCommandConfig(HarnessSection)`, `SECTION: ClassVar[str] = \"languages.commands\"`, `SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = (\"&&\", \"||\", \"|\", \";\", \"&\", \">\", \">>\", \"<\")`.\n  - `command: str` (key `command`, required): one command line, stripped. Refused with `SELanguageCommandConfigInvalidCommand` when it is not a string, is empty, holds a line break, has an unclosed quote, or has an argument equal to one of `SHELL_OPERATORS`. The message never quotes the value.\n  - `working_folder: str = \".\"` (key `working-folder`): a relative POSIX folder, stripped, `None` gives `\".\"`. Refused with `SELanguageCommandConfigInvalidWorkingFolder` when it is not a string, is empty, holds a backslash or a `..` part, starts with `/` or `~`, or has a drive letter.\n  - `@property def arguments(self) -> List[str]`: the command line split with `shlex.split` in POSIX mode.\n\nModule `hscaffold.model.core.config.language.command.exception` (file `language_command_config_exceptions.py`, re-exported by the package)\n- `SEInvalidLanguageCommandConfigException(SEInvalidHarnessConfigException)`, then `SELanguageCommandConfigInvalidCommand` and `SELanguageCommandConfigInvalidWorkingFolder`, both subclasses of it. Each takes `(cause: str, action: str)`.\n\nModule `hscaffold.model.core.config.language.config`\n- `LanguageConfig` gains, after `id` and `toolchain`, `commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]] = None`. `None` stays `None`. A value that is not a mapping, an empty mapping or a key that is not one of the five names raises `SELanguageConfigInvalidCommands`, whose action names the five. An entry's own fault raises the exception of `LanguageCommandConfig` (or of `HarnessSection` for an unknown, missing or credential key).\n- Serialised form: the bare id when neither `toolchain` nor `commands` is set, else `{\"id\": ..., \"toolchain\": ... (only when set), \"commands\": {\"lint\": {\"command\": \"go vet ./...\", \"working-folder\": \".\"}} (only when set)}`, the commands in the order of `LanguageCommand`, with plain string keys.\n\nModule `hscaffold.model.core.config.language.exception`\n- gains `SELanguageConfigInvalidCommands(SEInvalidLanguageConfigException)`.",
    "done_when": "`uv run pytest --collect-only -q tests/model/core/config/language` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check tests/model/core/config/language` passes.",
    "interface": "Module `hscaffold.model.core.config.language.enums`\n- `@unique class LanguageCommand(StrEnum)`: `INSTALL = \"install\"`, `FORMAT = \"format\"`, `LINT = \"lint\"`, `TYPECHECK = \"typecheck\"`, `TEST = \"test\"`, in this order.\n\nModule `hscaffold.model.core.config.language.command.config`\n- `class LanguageCommandConfig(HarnessSection)`, `SECTION: ClassVar[str] = \"languages.commands\"`, `SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = (\"&&\", \"||\", \"|\", \";\", \"&\", \">\", \">>\", \"<\")`.\n  - `command: str` (key `command`, required): one command line, stripped. Refused with `SELanguageCommandConfigInvalidCommand` when it is not a string, is empty, holds a line break, has an unclosed quote, or has an argument equal to one of `SHELL_OPERATORS`. The message never quotes the value.\n  - `working_folder: str = \".\"` (key `working-folder`): a relative POSIX folder, stripped, `None` gives `\".\"`. Refused with `SELanguageCommandConfigInvalidWorkingFolder` when it is not a string, is empty, holds a backslash or a `..` part, starts with `/` or `~`, or has a drive letter.\n  - `@property def arguments(self) -> List[str]`: the command line split with `shlex.split` in POSIX mode.\n\nModule `hscaffold.model.core.config.language.command.exception` (file `language_command_config_exceptions.py`, re-exported by the package)\n- `SEInvalidLanguageCommandConfigException(SEInvalidHarnessConfigException)`, then `SELanguageCommandConfigInvalidCommand` and `SELanguageCommandConfigInvalidWorkingFolder`, both subclasses of it. Each takes `(cause: str, action: str)`.\n\nModule `hscaffold.model.core.config.language.config`\n- `LanguageConfig` gains, after `id` and `toolchain`, `commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]] = None`. `None` stays `None`. A value that is not a mapping, an empty mapping or a key that is not one of the five names raises `SELanguageConfigInvalidCommands`, whose action names the five. An entry's own fault raises the exception of `LanguageCommandConfig` (or of `HarnessSection` for an unknown, missing or credential key).\n- Serialised form: the bare id when neither `toolchain` nor `commands` is set, else `{\"id\": ..., \"toolchain\": ... (only when set), \"commands\": {\"lint\": {\"command\": \"go vet ./...\", \"working-folder\": \".\"}} (only when set)}`, the commands in the order of `LanguageCommand`, with plain string keys.\n\nModule `hscaffold.model.core.config.language.exception`\n- gains `SELanguageConfigInvalidCommands(SEInvalidLanguageConfigException)`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the pack lack and command proposal models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/pack/lack/test_lack.py",
      "tests/model/extension/pack/toolchain/proposal/test_proposal.py",
      "tests/model/extension/pack/exception/test_commands_refused.py"
    ],
    "brief": "Write the tests of two new Pydantic models of the language packs and of one new error, before the code exists. Read `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 2 and 3), `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07: a lack says what replaces it) and `docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md` (UC-F2-01: each finding has its path), and the tests rules of `AGENT.md`. Follow `tests/model/extension/pack/toolchain/command/test_command.py`.\n\nEach model has one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. `test_rejects_bad_values` covers booleans and wrong types for every field, and `line` at 0 and below. `test_commands_refused.py` (class `TestCommandsRefused`) checks the base class, the pack id and the exit code of the new error. Do not change `test_language_pack_errors.py`.\n\nThe code under test does not exist yet: an import error of a module pinned below is the only collection error allowed.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.extension.pack.lack.lack`\n- `class PackLack(BaseModel)`, `extra=\"forbid\"`, `frozen=True`, four required non-empty strings, stripped:\n  - `pack: str`, the id of the pack; refused with `SEPackLackInvalidPack`.\n  - `command: str`, the name of the command the pack lacks, such as `lint`; refused with `SEPackLackInvalidCommand`.\n  - `replacement: str`, what replaces it; refused with `SEPackLackInvalidReplacement`.\n  - `message: str`, the sentence for the person; refused with `SEPackLackInvalidMessage`.\n\nModule `hscaffold.model.extension.pack.lack.exception` (file `pack_lack_exceptions.py`, re-exported)\n- `SEInvalidPackLackException(SEInvalidModelException)`, then the four exceptions above, subclasses of it.\n\nModule `hscaffold.model.extension.pack.toolchain.proposal.proposal`\n- `class CommandProposal(BaseModel)`, `extra=\"forbid\"`, `frozen=True`, `LINE_MIN: ClassVar[int] = 1`:\n  - `name: LanguageCommand` (`hscaffold.model.core.config.language.enums`, values `install`, `format`, `lint`, `typecheck`, `test`), or its string value; refused with `SECommandProposalInvalidName`.\n  - `command: str`, the command line, non-empty, stripped; refused with `SECommandProposalInvalidCommand`, whose message never quotes the value.\n  - `working_folder: str = \".\"`, a relative POSIX folder (`RelativePath`), `None` gives `\".\"`; refused with `SECommandProposalInvalidWorkingFolder`.\n  - `file: str`, the relative POSIX path of the file it was found in, never the root; refused with `SECommandProposalInvalidFile`.\n  - `line: int`, at least `LINE_MIN`, never a boolean; refused with `SECommandProposalInvalidLine`.\n\nModule `hscaffold.model.extension.pack.toolchain.proposal.exception` (file `command_proposal_exceptions.py`, re-exported)\n- `SEInvalidCommandProposalException(SEInvalidModelException)`, then the five exceptions above, subclasses of it.\n\nModule `hscaffold.model.extension.pack.exception`\n- gains `SELanguagePackCommandsRefusedError(SELanguagePackError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`, raised for `commands` in the entry of a pack that takes none. Its constructor is its base's: `(pack_id: str, cause: str, action: str)`.",
    "done_when": "`uv run pytest --collect-only -q tests/model/extension/pack` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check tests/model/extension/pack` passes.",
    "interface": "Module `hscaffold.model.extension.pack.lack.lack`\n- `class PackLack(BaseModel)`, `extra=\"forbid\"`, `frozen=True`, four required non-empty strings, stripped:\n  - `pack: str`, the id of the pack; refused with `SEPackLackInvalidPack`.\n  - `command: str`, the name of the command the pack lacks, such as `lint`; refused with `SEPackLackInvalidCommand`.\n  - `replacement: str`, what replaces it; refused with `SEPackLackInvalidReplacement`.\n  - `message: str`, the sentence for the person; refused with `SEPackLackInvalidMessage`.\n\nModule `hscaffold.model.extension.pack.lack.exception` (file `pack_lack_exceptions.py`, re-exported)\n- `SEInvalidPackLackException(SEInvalidModelException)`, then the four exceptions above, subclasses of it.\n\nModule `hscaffold.model.extension.pack.toolchain.proposal.proposal`\n- `class CommandProposal(BaseModel)`, `extra=\"forbid\"`, `frozen=True`, `LINE_MIN: ClassVar[int] = 1`:\n  - `name: LanguageCommand` (`hscaffold.model.core.config.language.enums`, values `install`, `format`, `lint`, `typecheck`, `test`), or its string value; refused with `SECommandProposalInvalidName`.\n  - `command: str`, the command line, non-empty, stripped; refused with `SECommandProposalInvalidCommand`, whose message never quotes the value.\n  - `working_folder: str = \".\"`, a relative POSIX folder (`RelativePath`), `None` gives `\".\"`; refused with `SECommandProposalInvalidWorkingFolder`.\n  - `file: str`, the relative POSIX path of the file it was found in, never the root; refused with `SECommandProposalInvalidFile`.\n  - `line: int`, at least `LINE_MIN`, never a boolean; refused with `SECommandProposalInvalidLine`.\n\nModule `hscaffold.model.extension.pack.toolchain.proposal.exception` (file `command_proposal_exceptions.py`, re-exported)\n- `SEInvalidCommandProposalException(SEInvalidModelException)`, then the five exceptions above, subclasses of it.\n\nModule `hscaffold.model.extension.pack.exception`\n- gains `SELanguagePackCommandsRefusedError(SELanguagePackError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`, raised for `commands` in the entry of a pack that takes none. Its constructor is its base's: `(pack_id: str, cause: str, action: str)`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the optional operations of the language pack interface",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/test_optional_operation.py"
    ],
    "brief": "Write the tests of the three optional operations that `LanguagePack` gains with a default, before the code exists. Read `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01, \"Versioning\": a new optional operation with a default keeps the version), `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 7 and 8), `docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md` (D47) and the tests rules of `AGENT.md`. `tests/extension/pack/test_pack.py` shows the style and must pass unchanged.\n\nOne class `TestOptionalOperation`, on `FakeLanguagePack` of `tests/contract/language/pack/fake/pack.py`, on `PythonPack` and on `TypeScriptPack`:\n- the defaults of the interface below;\n- `INTERFACE_VERSION` is still `\"1\"`, and `OPERATIONS` and `CONTRACT.operations` name none of the three, so that a pack written before them is still accepted;\n- an entry with `commands` for such a pack is refused with the pack's id in the error and the exit code `ExitCode.USAGE`, and the same entry for another pack id is not;\n- `propose_commands` leaves the folder as it was.\n\nBuild configurations with `HarnessConfig.model_validate`, as `tests/contract/language/pack/conftest.py` does. The names pinned below do not exist yet.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.pack.pack`, class `LanguagePack(ABC)`, unchanged but for:\n- `TAKES_COMMANDS: ClassVar[bool] = False`: whether the pack takes its commands from its `languages` entry.\n- `def configured(self, config: HarnessConfig) -> LanguagePack`: the pack as its entry of the configuration sets it. The default returns `self`. When the entry whose `id` is `self.describe().id` has `commands` and the pack takes none, it logs an error and raises `SELanguagePackCommandsRefusedError(pack_id, cause, action)`.\n- `def lacks(self) -> List[PackLack]`: the commands the pack lacks, with what replaces each. The default returns `[]`.\n- `def propose_commands(self, folder: Path) -> List[CommandProposal]`: the commands found in an existing project, each with the file and the line it was found at, writing nothing. The default returns `[]`.\n- `INTERFACE_VERSION`, `OPERATIONS`, `COMMAND_NAMES` and `CONTRACT` do not change.\n\nUsed from other modules:\n- `hscaffold.model.extension.pack.lack.lack.PackLack` (`pack: str`, `command: str`, `replacement: str`, `message: str`).\n- `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = \".\"`, `file: str`, `line: int`).\n- `hscaffold.model.extension.pack.exception.SELanguagePackCommandsRefusedError(SELanguagePackError)`, `EXIT_CODE = ExitCode.USAGE`.\n- `LanguageConfig.commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]] = None`, written in harness.yaml as `commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}`.",
    "done_when": "`uv run pytest --collect-only -q tests/extension/pack/test_optional_operation.py` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check tests/extension/pack/test_optional_operation.py` passes.",
    "interface": "Module `hscaffold.extension.pack.pack`, class `LanguagePack(ABC)`, unchanged but for:\n- `TAKES_COMMANDS: ClassVar[bool] = False`: whether the pack takes its commands from its `languages` entry.\n- `def configured(self, config: HarnessConfig) -> LanguagePack`: the pack as its entry of the configuration sets it. The default returns `self`. When the entry whose `id` is `self.describe().id` has `commands` and the pack takes none, it logs an error and raises `SELanguagePackCommandsRefusedError(pack_id, cause, action)`.\n- `def lacks(self) -> List[PackLack]`: the commands the pack lacks, with what replaces each. The default returns `[]`.\n- `def propose_commands(self, folder: Path) -> List[CommandProposal]`: the commands found in an existing project, each with the file and the line it was found at, writing nothing. The default returns `[]`.\n- `INTERFACE_VERSION`, `OPERATIONS`, `COMMAND_NAMES` and `CONTRACT` do not change.\n\nUsed from other modules:\n- `hscaffold.model.extension.pack.lack.lack.PackLack` (`pack: str`, `command: str`, `replacement: str`, `message: str`).\n- `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = \".\"`, `file: str`, `line: int`).\n- `hscaffold.model.extension.pack.exception.SELanguagePackCommandsRefusedError(SELanguagePackError)`, `EXIT_CODE = ExitCode.USAGE`.\n- `LanguageConfig.commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]] = None`, written in harness.yaml as `commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the generic pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/generic/test_description.py",
      "tests/extension/pack/generic/test_commands.py",
      "tests/extension/pack/generic/test_operations.py"
    ],
    "brief": "Write the tests of `GenericPack`, before the code exists. Read `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 1, 2, 3 and 5), `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01), `docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md` (BR-F7-05), `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07), `docs/specs/06-decisions/product/d3-language-packs.md` (D3) and the tests rules of `AGENT.md`. `tests/extension/pack/python/` shows the style.\n\n- `test_description.py` (`TestGenericDescription`): the description, that each extension has a comment style, that the registry lists and loads the pack as `generic`, and that no module of `src/hscaffold/extension/pack/generic/` imports another pack (copy the AST check of `tests/extension/pack/typescript/typescript/test_contract.py`).\n- `test_commands.py` (`TestGenericCommands`): declared commands given in order with their arguments, working folder and cost class; an undeclared one left out of `commands` and named by `lacks` with its replacement; a bare entry that lacks all five; the unknown toolchain refused; `configured` reading the entry of the configuration and leaving the first pack unchanged.\n- `test_operations.py` (`TestGenericOperations`): no skeleton file, no rule, the checks of a changed path and of none, no hook command, the CI steps, the empty operations, `recognise` on a Go, a Rust and an empty folder, and `entry` with confirmed proposals and with none.\n\nThe code under test does not exist yet: an import error of a module pinned below is the only collection error allowed.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.pack.generic.generic`, entry point `generic` of the group `hscaffold.language_packs`\n- `class GenericPack(LanguagePack)`\n  - `ID = \"generic\"`, `NAME = \"Generic\"`, `TAKES_COMMANDS = True`, `TOOLCHAIN = \"default\"`.\n  - `EXTENSIONS = (\".go\", \".rs\", \".java\", \".kt\", \".rb\", \".php\", \".ex\", \".exs\", \".cs\")`; `COMMENT_STYLES`: `.rb`, `.ex` and `.exs` are `CommentStyle.HASH`, the others `CommentStyle.SLASH`.\n  - `HEAVY_COMMANDS = (\"install\", \"typecheck\", \"test\")`, `CHECK_NAMES = (\"lint\", \"typecheck\", \"test\")`, `STEP_NAMES = (\"install\", \"lint\", \"typecheck\", \"test\")`.\n  - `REPLACEMENTS: ClassVar[Dict[str, str]]`: `install` gives `nothing is installed`, `format` gives `files are left as they are`, and `lint`, `typecheck` and `test` give `the check is skipped`.\n  - `def __init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None) -> None`: the `languages` entry of the pack, kept as `self.declared`; `None` means none declared.\n  - `describe() -> PackDescription`: `toolchains == [\"default\"]`, interface version `\"1\"`.\n  - `configured(config: HarnessConfig) -> LanguagePack`: a new `GenericPack` on the entry of `config.languages` whose id is `generic`, or on none. `self` never changes.\n  - `commands(toolchain: str) -> List[ToolchainCommand]`: the declared commands only, in the order of `COMMAND_NAMES`, each with the arguments and the working folder of its entry, and `CostClass.HEAVY` for `HEAVY_COMMANDS`, else `CostClass.LIGHT`. A toolchain other than `default` raises `SELanguagePackToolchainUnknownError`.\n  - `lacks() -> List[PackLack]`: one per undeclared name, in the order of `COMMAND_NAMES`, with `pack=\"generic\"`, the replacement above, and the message `The generic pack has no <name> command in harness.yaml: <replacement>.`\n  - `checks(changed_paths: Sequence[str]) -> List[ToolchainCommand]`: the declared commands of `CHECK_NAMES` when there is at least one path, else `[]`.\n  - `hook_commands(path: str) -> List[ToolchainCommand]`: always `[]`, since a declared command works on the whole project.\n  - `ci_steps(config: HarnessConfig) -> List[CiStep]`: one step per declared command of `STEP_NAMES`, with the same name, arguments and working folder and no tool version.\n  - `skeleton(config, folders)`, `rules()`, `config_files()`, `read_settings(file)`, `agent_instructions(kind)`, `scan(path, source)`: always `[]`.\n  - `recognise(folder: Path) -> Optional[PackRecognition]`: `PackRecognition(folders=[\".\"], package_manager=<manager>)` when a marker file is found at the top of the folder (`go.mod` gives `go`, `Cargo.toml` gives `cargo`), else `None`.\n  - `propose_commands(folder: Path) -> List[CommandProposal]`: what `CommandProposer().propose(folder)` returns.\n  - `entry(confirmed: Sequence[CommandProposal]) -> LanguageConfig`: the `languages` entry of the confirmed proposals, the first one kept for a name given twice, and `LanguageConfig(id=\"generic\")` for none. It writes nothing.\n\nUsed: `hscaffold.model.extension.pack.lack.lack.PackLack` (`pack`, `command`, `replacement`, `message`); `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = \".\"`, `file: str`, `line: int`); `hscaffold.model.core.config.language.config.LanguageConfig` with `commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]]`, written `commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}`; `LanguageCommandConfig.arguments -> List[str]`.",
    "done_when": "`uv run pytest --collect-only -q tests/extension/pack/generic/test_description.py tests/extension/pack/generic/test_commands.py tests/extension/pack/generic/test_operations.py` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check tests/extension/pack/generic` passes.",
    "interface": "Module `hscaffold.extension.pack.generic.generic`, entry point `generic` of the group `hscaffold.language_packs`\n- `class GenericPack(LanguagePack)`\n  - `ID = \"generic\"`, `NAME = \"Generic\"`, `TAKES_COMMANDS = True`, `TOOLCHAIN = \"default\"`.\n  - `EXTENSIONS = (\".go\", \".rs\", \".java\", \".kt\", \".rb\", \".php\", \".ex\", \".exs\", \".cs\")`; `COMMENT_STYLES`: `.rb`, `.ex` and `.exs` are `CommentStyle.HASH`, the others `CommentStyle.SLASH`.\n  - `HEAVY_COMMANDS = (\"install\", \"typecheck\", \"test\")`, `CHECK_NAMES = (\"lint\", \"typecheck\", \"test\")`, `STEP_NAMES = (\"install\", \"lint\", \"typecheck\", \"test\")`.\n  - `REPLACEMENTS: ClassVar[Dict[str, str]]`: `install` gives `nothing is installed`, `format` gives `files are left as they are`, and `lint`, `typecheck` and `test` give `the check is skipped`.\n  - `def __init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None) -> None`: the `languages` entry of the pack, kept as `self.declared`; `None` means none declared.\n  - `describe() -> PackDescription`: `toolchains == [\"default\"]`, interface version `\"1\"`.\n  - `configured(config: HarnessConfig) -> LanguagePack`: a new `GenericPack` on the entry of `config.languages` whose id is `generic`, or on none. `self` never changes.\n  - `commands(toolchain: str) -> List[ToolchainCommand]`: the declared commands only, in the order of `COMMAND_NAMES`, each with the arguments and the working folder of its entry, and `CostClass.HEAVY` for `HEAVY_COMMANDS`, else `CostClass.LIGHT`. A toolchain other than `default` raises `SELanguagePackToolchainUnknownError`.\n  - `lacks() -> List[PackLack]`: one per undeclared name, in the order of `COMMAND_NAMES`, with `pack=\"generic\"`, the replacement above, and the message `The generic pack has no <name> command in harness.yaml: <replacement>.`\n  - `checks(changed_paths: Sequence[str]) -> List[ToolchainCommand]`: the declared commands of `CHECK_NAMES` when there is at least one path, else `[]`.\n  - `hook_commands(path: str) -> List[ToolchainCommand]`: always `[]`, since a declared command works on the whole project.\n  - `ci_steps(config: HarnessConfig) -> List[CiStep]`: one step per declared command of `STEP_NAMES`, with the same name, arguments and working folder and no tool version.\n  - `skeleton(config, folders)`, `rules()`, `config_files()`, `read_settings(file)`, `agent_instructions(kind)`, `scan(path, source)`: always `[]`.\n  - `recognise(folder: Path) -> Optional[PackRecognition]`: `PackRecognition(folders=[\".\"], package_manager=<manager>)` when a marker file is found at the top of the folder (`go.mod` gives `go`, `Cargo.toml` gives `cargo`), else `None`.\n  - `propose_commands(folder: Path) -> List[CommandProposal]`: what `CommandProposer().propose(folder)` returns.\n  - `entry(confirmed: Sequence[CommandProposal]) -> LanguageConfig`: the `languages` entry of the confirmed proposals, the first one kept for a name given twice, and `LanguageConfig(id=\"generic\")` for none. It writes nothing.\n\nUsed: `hscaffold.model.extension.pack.lack.lack.PackLack` (`pack`, `command`, `replacement`, `message`); `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = \".\"`, `file: str`, `line: int`); `hscaffold.model.core.config.language.config.LanguageConfig` with `commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]]`, written `commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}`; `LanguageCommandConfig.arguments -> List[str]`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the command proposals of an existing project",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/generic/proposal/test_proposal.py",
      "tests/extension/pack/generic/proposal/marker/test_marker.py",
      "tests/extension/pack/generic/proposal/script/test_script.py",
      "tests/extension/pack/generic/proposal/step/test_step.py"
    ],
    "brief": "Write the tests of the commands the generic pack proposes to `adopt`, before the code exists. Read `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criterion 3), `docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md` (UC-F2-01: the scan writes nothing, cites its source, goes on after an unreadable file, never prints a secret, follows no link outside the root) and the tests rules of `AGENT.md`.\n\nOne class per file, on real folders built below `tmp_path`:\n- `marker/test_marker.py` (`TestMarkerProposalSource`): the commands of `go.mod`, `Cargo.toml` and a `.sln` file, an empty folder, a marker in a sub-folder that is not read, and `manager`.\n- `script/test_script.py` (`TestScriptProposalSource`): `package.json` with each lock file, the script names of the table, the line of each script, the `no test specified` script left out, `composer.json`, a file that is no valid JSON.\n- `step/test_step.py` (`TestStepProposalSource`): a GitHub workflow with a one-line `run`, a block `run: |` and a `working-directory`, a GitLab file, a Bitbucket file, and each kind of line left out. One case puts a made-up token behind a `$` variable and one puts a shell operator in the line. Check the exact line of each command. Check with `caplog` that no command text is logged.\n- `test_proposal.py` (`TestCommandProposer`): one proposal per command, in order, the precedence of the sources, an empty folder, two calls with equal answers, and the bytes of the folder the same before and after. Then take the proposals, confirm only some, and check that the entry built by `GenericPack().entry(confirmed)` holds those only, and that no file was written before or after.\n\nThe code under test does not exist yet: an import error of a module pinned below is the only collection error allowed.\n\nInterface (the tests and the code meet on it): `CommandProposal` is `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = \".\"`, `file: str`, `line: int`). `LanguageCommand` is `hscaffold.model.core.config.language.enums.LanguageCommand` (`install`, `format`, `lint`, `typecheck`, `test`). Every class takes `logger: Optional[Logger] = None` last and has no other argument.\n\nModule `hscaffold.extension.pack.generic.proposal.source`\n- `class ProposalSource(ABC)`: `@abstractmethod def find(self, folder: Path) -> List[CommandProposal]`. Every source only reads. A missing file gives nothing. A file that cannot be read or parsed, or a link that leaves the folder, is a `WARNING` with its path and gives nothing: no source raises. A line that `LanguageCommandConfig` refuses is left out. No command text is ever logged, only the file and the line.\n\nModule `hscaffold.extension.pack.generic.proposal.marker.marker`\n- `class MarkerProposalSource(ProposalSource)`: looks at the top of the folder only, in the order of its table, and cites line 1 of the marker file.\n  - `go.mod`, manager `go`: `go mod download`, `gofmt -w .`, `go vet ./...`, `go build ./...`, `go test ./...`.\n  - `Cargo.toml`, `cargo`: `cargo fetch`, `cargo fmt`, `cargo clippy`, `cargo check`, `cargo test`.\n  - `pom.xml`, `maven`: typecheck `mvn compile`, test `mvn test`.\n  - `build.gradle` or `build.gradle.kts`, `gradle`: typecheck `gradle classes`, test `gradle test`.\n  - `Gemfile`, `bundler`: install `bundle install`.\n  - `composer.json`, `composer`: install `composer install`.\n  - `mix.exs`, `mix`: install `mix deps.get`, format `mix format`, typecheck `mix compile`, test `mix test`.\n  - `*.sln`, `dotnet`: install `dotnet restore`, format `dotnet format`, typecheck `dotnet build`, test `dotnet test`.\n  - Where five commands are listed, they are install, format, lint, typecheck and test.\n  - `def manager(self, folder: Path) -> Optional[str]`: the manager of the first marker found, else `None`.\n\nModule `hscaffold.extension.pack.generic.proposal.script.script`\n- `class ScriptProposalSource(ProposalSource)`: the `scripts` of `package.json`, then of `composer.json`, at the top of the folder.\n  - Script names, the first present winning: format `format`, `fmt`; lint `lint`; typecheck `typecheck`, `type-check`, `check-types`; test `test`.\n  - `package.json`: `<runner> run <script>`, the runner being `pnpm` with a `pnpm-lock.yaml`, `yarn` with a `yarn.lock`, else `npm`. It also proposes install, `<runner> install`, at line 1. A script whose text holds `no test specified` is left out.\n  - `composer.json`: `composer run-script <script>`.\n  - The line is that of the script's key.\n\nModule `hscaffold.extension.pack.generic.proposal.step.step`\n- `class StepProposalSource(ProposalSource)`: the steps of `.github/workflows/*.yml` and `*.yaml` (sorted by name), `.gitlab-ci.yml` and `bitbucket-pipelines.yml`: every line of the strings under the keys `run`, `script` and `before_script`, at any depth, in file order.\n  - A line is named after the first of these whose word it holds, whatever the case, the word having no letter or digit on either side: install `install`, `restore`; format `format`, `fmt`; lint `lint`, `clippy`, `vet`; typecheck `typecheck`, `type-check`, `check-types`; test `test`, `tests`.\n  - Left out: a line with a `$`, one `LanguageCommandConfig` refuses (a shell operator, an unclosed quote), a format line that holds `check`, and a line whose program is `sudo`, `apt`, `apt-get`, `brew`, `choco` or `echo`.\n  - The line number is that of the command itself, inside a block too. The `working-directory` beside a `run` is the working folder when it is relative and holds no `$`, else `.`.\n\nModule `hscaffold.extension.pack.generic.proposal.proposal`\n- `class CommandProposer`: `def propose(self, folder: Path) -> List[CommandProposal]`: at most one proposal per command, in the order install, format, lint, typecheck, test, the first one found winning: the scripts, then the CI steps, then the marker files.\n\nModule `hscaffold.extension.pack.generic.generic`\n- `GenericPack().entry(confirmed: Sequence[CommandProposal]) -> LanguageConfig`: the `languages` entry of the confirmed proposals, `LanguageConfig(id=\"generic\")` for none. It writes nothing.",
    "done_when": "`uv run pytest --collect-only -q tests/extension/pack/generic/proposal` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check tests/extension/pack/generic/proposal` passes.",
    "interface": "`CommandProposal` is `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = \".\"`, `file: str`, `line: int`). `LanguageCommand` is `hscaffold.model.core.config.language.enums.LanguageCommand` (`install`, `format`, `lint`, `typecheck`, `test`). Every class takes `logger: Optional[Logger] = None` last and has no other argument.\n\nModule `hscaffold.extension.pack.generic.proposal.source`\n- `class ProposalSource(ABC)`: `@abstractmethod def find(self, folder: Path) -> List[CommandProposal]`. Every source only reads. A missing file gives nothing. A file that cannot be read or parsed, or a link that leaves the folder, is a `WARNING` with its path and gives nothing: no source raises. A line that `LanguageCommandConfig` refuses is left out. No command text is ever logged, only the file and the line.\n\nModule `hscaffold.extension.pack.generic.proposal.marker.marker`\n- `class MarkerProposalSource(ProposalSource)`: looks at the top of the folder only, in the order of its table, and cites line 1 of the marker file.\n  - `go.mod`, manager `go`: `go mod download`, `gofmt -w .`, `go vet ./...`, `go build ./...`, `go test ./...`.\n  - `Cargo.toml`, `cargo`: `cargo fetch`, `cargo fmt`, `cargo clippy`, `cargo check`, `cargo test`.\n  - `pom.xml`, `maven`: typecheck `mvn compile`, test `mvn test`.\n  - `build.gradle` or `build.gradle.kts`, `gradle`: typecheck `gradle classes`, test `gradle test`.\n  - `Gemfile`, `bundler`: install `bundle install`.\n  - `composer.json`, `composer`: install `composer install`.\n  - `mix.exs`, `mix`: install `mix deps.get`, format `mix format`, typecheck `mix compile`, test `mix test`.\n  - `*.sln`, `dotnet`: install `dotnet restore`, format `dotnet format`, typecheck `dotnet build`, test `dotnet test`.\n  - Where five commands are listed, they are install, format, lint, typecheck and test.\n  - `def manager(self, folder: Path) -> Optional[str]`: the manager of the first marker found, else `None`.\n\nModule `hscaffold.extension.pack.generic.proposal.script.script`\n- `class ScriptProposalSource(ProposalSource)`: the `scripts` of `package.json`, then of `composer.json`, at the top of the folder.\n  - Script names, the first present winning: format `format`, `fmt`; lint `lint`; typecheck `typecheck`, `type-check`, `check-types`; test `test`.\n  - `package.json`: `<runner> run <script>`, the runner being `pnpm` with a `pnpm-lock.yaml`, `yarn` with a `yarn.lock`, else `npm`. It also proposes install, `<runner> install`, at line 1. A script whose text holds `no test specified` is left out.\n  - `composer.json`: `composer run-script <script>`.\n  - The line is that of the script's key.\n\nModule `hscaffold.extension.pack.generic.proposal.step.step`\n- `class StepProposalSource(ProposalSource)`: the steps of `.github/workflows/*.yml` and `*.yaml` (sorted by name), `.gitlab-ci.yml` and `bitbucket-pipelines.yml`: every line of the strings under the keys `run`, `script` and `before_script`, at any depth, in file order.\n  - A line is named after the first of these whose word it holds, whatever the case, the word having no letter or digit on either side: install `install`, `restore`; format `format`, `fmt`; lint `lint`, `clippy`, `vet`; typecheck `typecheck`, `type-check`, `check-types`; test `test`, `tests`.\n  - Left out: a line with a `$`, one `LanguageCommandConfig` refuses (a shell operator, an unclosed quote), a format line that holds `check`, and a line whose program is `sudo`, `apt`, `apt-get`, `brew`, `choco` or `echo`.\n  - The line number is that of the command itself, inside a block too. The `working-directory` beside a `run` is the working folder when it is relative and holds no `$`, else `.`.\n\nModule `hscaffold.extension.pack.generic.proposal.proposal`\n- `class CommandProposer`: `def propose(self, folder: Path) -> List[CommandProposal]`: at most one proposal per command, in the order install, format, lint, typecheck, test, the first one found winning: the scripts, then the CI steps, then the marker files.\n\nModule `hscaffold.extension.pack.generic.generic`\n- `GenericPack().entry(confirmed: Sequence[CommandProposal]) -> LanguageConfig`: the `languages` entry of the confirmed proposals, `LanguageConfig(id=\"generic\")` for none. It writes nothing.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "The contract suite runs on the generic pack of a stand-in project",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/language/pack/conftest.py",
      "tests/contract/language/pack/fake/stand_in_project_pack.py"
    ],
    "brief": "Make the contract suite of I-T02-01 run on the generic pack with the commands of a stand-in project. Read `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01, \"Tests\"), `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criterion 6 and \"Tests\") and the tests rules of `AGENT.md`.\n\nThe suite builds each registered pack with `pack_class()` and asks it for the five commands. The generic pack has only those its project declares, so the suite must build it as a project that declares all five would.\n- `fake/stand_in_project_pack.py`: the class of the interface below.\n- `conftest.py`: in `pytest_generate_tests`, use `StandInProjectPack` in place of the registered class that takes its commands from its entry (`TAKES_COMMANDS`), with the id `GenericPack` in the test names. Every other registered pack and the fake one stay as they are. Change nothing else.\n\n**Never change `contract.py`, `test_contract.py`, `test_failures.py` or `test_registration.py`**: `contract.py` is held by another ticket, and the generic pack must pass the suite as it is. The class imported does not exist yet, so the only collection error allowed is its import.\n\nInterface (the tests and the code meet on it): Module `tests.contract.language.pack.fake.stand_in_project_pack`\n- `class StandInProjectPack(GenericPack)`: `def __init__(self, logger: Optional[Logger] = None) -> None` calls `super().__init__` with `LanguageConfig.model_validate({\"id\": \"generic\", \"commands\": {...}})` that declares the five commands, each `stand-in <name>` with the working folder `.`.\n\nModule `hscaffold.extension.pack.generic.generic`, entry point `generic` of the group `hscaffold.language_packs`\n- `class GenericPack(LanguagePack)`, `ID = \"generic\"`, `TAKES_COMMANDS = True` (`LanguagePack.TAKES_COMMANDS` is `False`), `def __init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None) -> None`.\n  - `describe()`: toolchains `[\"default\"]`, interface version `\"1\"`, a comment style for each of its extensions.\n  - `commands(toolchain)`: the declared commands in the order of `COMMAND_NAMES`; a toolchain other than `default` raises `SELanguagePackToolchainUnknownError`.\n  - `skeleton`, `rules`, `config_files`, `read_settings`, `agent_instructions`, `scan`, `hook_commands`: `[]`.\n  - `checks(changed_paths)`: the declared `lint`, `typecheck` and `test`, or `[]` for no path. `ci_steps(config)`: one step per declared `install`, `lint`, `typecheck` and `test`.\n  - `recognise(folder)`: `None` for an empty folder.\n\n`LanguageConfig` is `hscaffold.model.core.config.language.config.LanguageConfig`, its new key written `commands: {lint: {command: \"stand-in lint\", working-folder: \".\"}}`.",
    "done_when": "`uv run pytest --collect-only -q tests/contract/language/pack` reports no error but the import of `hscaffold.extension.pack.generic.generic`, and `uv run ruff check tests/contract/language/pack` passes.",
    "interface": "Module `tests.contract.language.pack.fake.stand_in_project_pack`\n- `class StandInProjectPack(GenericPack)`: `def __init__(self, logger: Optional[Logger] = None) -> None` calls `super().__init__` with `LanguageConfig.model_validate({\"id\": \"generic\", \"commands\": {...}})` that declares the five commands, each `stand-in <name>` with the working folder `.`.\n\nModule `hscaffold.extension.pack.generic.generic`, entry point `generic` of the group `hscaffold.language_packs`\n- `class GenericPack(LanguagePack)`, `ID = \"generic\"`, `TAKES_COMMANDS = True` (`LanguagePack.TAKES_COMMANDS` is `False`), `def __init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None) -> None`.\n  - `describe()`: toolchains `[\"default\"]`, interface version `\"1\"`, a comment style for each of its extensions.\n  - `commands(toolchain)`: the declared commands in the order of `COMMAND_NAMES`; a toolchain other than `default` raises `SELanguagePackToolchainUnknownError`.\n  - `skeleton`, `rules`, `config_files`, `read_settings`, `agent_instructions`, `scan`, `hook_commands`: `[]`.\n  - `checks(changed_paths)`: the declared `lint`, `typecheck` and `test`, or `[]` for no path. `ci_steps(config)`: one step per declared `install`, `lint`, `typecheck` and `test`.\n  - `recognise(folder)`: `None` for an empty folder.\n\n`LanguageConfig` is `hscaffold.model.core.config.language.config.LanguageConfig`, its new key written `commands: {lint: {command: \"stand-in lint\", working-folder: \".\"}}`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the engine with the generic pack: pack set, done screen, wizard, rules, unchanged projects",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/generation/pack/test_configured.py",
      "tests/module/setup/generation/test_lack.py",
      "tests/module/setup/wizard/step/language/test_order.py",
      "tests/module/setup/wizard/step/language/fake/declared_command_pack.py",
      "tests/extension/pack/generic/run/test_run.py",
      "tests/extension/pack/generic/rule/test_kind.py",
      "tests/extension/pack/generic/test_unchanged.py"
    ],
    "brief": "Write the tests of the engine using the generic pack, before the code exists. Read `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 1, 2, 4, 7 and 8), `docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md` (BR-F7-07), `docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md` (D45), `docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md` (D47), `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07) and the tests rules of `AGENT.md`. Change no existing test.\n\n- `generation/pack/test_configured.py` (`TestConfiguredPacks`): the generic pack built with the commands of its entry, two calls giving new packs, the lacks of a configuration, none for Python and TypeScript, and `commands` in the entry of the Python pack refused.\n- `generation/test_lack.py` (`TestGenerationLack`): a project whose only language is generic with `lint` and `test` is generated with exit code 0, and its done screen shows each of the three undeclared commands as skipped with its replacement. `tests/e2e/generation/helpers.py` shows how to build the roots, the console and the generation; write the `harness.yaml` in the test.\n- `wizard/step/language/test_order.py` (`TestLanguageOrder`) with `fake/declared_command_pack.py`, a pack with `TAKES_COMMANDS = True` whose id sorts before `multi`: it is listed last and is never the default, and the default stays the pack it was. Use the fixtures of the folder's `conftest.py` and `ThrowAwayPackage`.\n- `generic/run/test_run.py` (`TestGenericRun`): a stand-in project whose five commands run a small Python script through `sys.executable` (as a POSIX path, quoted with `shlex.quote`) in two working folders. Take the pack from `PackSet`, run each command with `FixedCommandFactory(arguments, folder).create()` of `hscaffold.engine.orchestrator.run.command.factory.factory`, `await run.execute()` through `asyncio.run`, and check `run.result.exit_code` and the folder each ran in.\n- `generic/rule/test_kind.py` (`TestGenericRuleKind`): on a project whose `languages` is the generic entry, a rule of each kind `command`, `pattern` and `test` passes when it proves itself on its examples and fails when its broken example passes, and a `review` beside a `pattern` passes while a `review` alone is refused. Follow `tests/module/rule/check/test_run.py` and `tests/module/rule/enforcer/test_proof.py`. If `EnforcerKind` already has a `structure` member when you work, add its case for a language its engine parses; if not, add none and say so in your result.\n- `generic/test_unchanged.py` (`TestUnchangedProject`): for a Python, a TypeScript and a mixed project with none of the new keys, the configuration is written as it was read, `PackSet` builds the same packs and no generic one, no lack is reported, no skeleton file comes from the generic pack (no pack of `PackSet().packs(config)` is a `GenericPack`, and `GenericPack().skeleton(...)` gives `[]`; never look for the word `generic` in a target path or a template name, since the Python pack's own templates hold it, as `convention/scanner/annotation/builtin-generics.py.tpl`, whose target is `tests/convention/fixtures/builtin-generics/src/demo/pkg/generic.py.txt`), and `HookSetFile().of_pack(GenericPack)` of `hscaffold.module.rule.hook.set.set` is `None`.\n\nAll tests run on Windows, macOS and Linux (`docs/specs/05-non-functional/platforms.md`).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.setup.generation.pack.set`, class `PackSet`\n- `def packs(self, config: HarnessConfig) -> List[LanguagePack]`: as today, but each new pack is replaced by its `configured(config)`. `SELanguagePackCommandsRefusedError` (`hscaffold.model.extension.pack.exception`, exit code `ExitCode.USAGE`) goes through when an entry gives `commands` to a pack that takes none.\n- `def lacks(self, config: HarnessConfig) -> List[PackLack]` (new): the lacks of each pack of the configuration, in order, each logged at `WARNING`.\n\nModule `hscaffold.module.setup.generation.generation`, class `SetupGeneration`\n- `finish(config, performer, started, problems)` keeps its signature and adds to the skipped steps of the done screen one row per lack of `self.packs.lacks(config)`: the title `<pack> <command>` and the reason `no command is declared, <replacement>`. The screen prints `generic format: no command is declared, files are left as they are.` The exit code does not change.\n\nModule `hscaffold.module.setup.wizard.step.language.language`, class `LanguageStep`\n- The question lists the packs whose `TAKES_COMMANDS` is true after the others, each group in the order of the registry. The default stays the first pack listed. `packs()` still returns the order of the registry.\n\nModule `hscaffold.extension.pack.pack`, class `LanguagePack`: `TAKES_COMMANDS: ClassVar[bool] = False`, `configured(self, config: HarnessConfig) -> LanguagePack` returning `self` by default, `lacks(self) -> List[PackLack]` returning `[]` by default.\n\nModule `hscaffold.extension.pack.generic.generic`, entry point `generic`: `class GenericPack(LanguagePack)`, `TAKES_COMMANDS = True`, `__init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None)`. `commands(\"default\")` gives the declared `ToolchainCommand`s only (`name`, `arguments`, `working_folder`, `cost_class`), in the order install, format, lint, typecheck, test. `skeleton` and `rules` give `[]`. `lacks()` gives one `PackLack` per undeclared command, whose replacement is `nothing is installed` for install, `files are left as they are` for format and `the check is skipped` for lint, typecheck and test.\n\nModule `hscaffold.model.extension.pack.lack.lack`: `class PackLack(BaseModel)` with `pack`, `command`, `replacement` and `message`, all strings.\n\nIn harness.yaml: `languages: [{id: generic, commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}}]`, `working-folder` being optional.",
    "done_when": "`uv run pytest --collect-only -q tests/module/setup/generation tests/module/setup/wizard/step/language tests/extension/pack/generic/run tests/extension/pack/generic/rule tests/extension/pack/generic/test_unchanged.py` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check` passes on the files written.",
    "interface": "Module `hscaffold.module.setup.generation.pack.set`, class `PackSet`\n- `def packs(self, config: HarnessConfig) -> List[LanguagePack]`: as today, but each new pack is replaced by its `configured(config)`. `SELanguagePackCommandsRefusedError` (`hscaffold.model.extension.pack.exception`, exit code `ExitCode.USAGE`) goes through when an entry gives `commands` to a pack that takes none.\n- `def lacks(self, config: HarnessConfig) -> List[PackLack]` (new): the lacks of each pack of the configuration, in order, each logged at `WARNING`.\n\nModule `hscaffold.module.setup.generation.generation`, class `SetupGeneration`\n- `finish(config, performer, started, problems)` keeps its signature and adds to the skipped steps of the done screen one row per lack of `self.packs.lacks(config)`: the title `<pack> <command>` and the reason `no command is declared, <replacement>`. The screen prints `generic format: no command is declared, files are left as they are.` The exit code does not change.\n\nModule `hscaffold.module.setup.wizard.step.language.language`, class `LanguageStep`\n- The question lists the packs whose `TAKES_COMMANDS` is true after the others, each group in the order of the registry. The default stays the first pack listed. `packs()` still returns the order of the registry.\n\nModule `hscaffold.extension.pack.pack`, class `LanguagePack`: `TAKES_COMMANDS: ClassVar[bool] = False`, `configured(self, config: HarnessConfig) -> LanguagePack` returning `self` by default, `lacks(self) -> List[PackLack]` returning `[]` by default.\n\nModule `hscaffold.extension.pack.generic.generic`, entry point `generic`: `class GenericPack(LanguagePack)`, `TAKES_COMMANDS = True`, `__init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None)`. `commands(\"default\")` gives the declared `ToolchainCommand`s only (`name`, `arguments`, `working_folder`, `cost_class`), in the order install, format, lint, typecheck, test. `skeleton` and `rules` give `[]`. `lacks()` gives one `PackLack` per undeclared command, whose replacement is `nothing is installed` for install, `files are left as they are` for format and `the check is skipped` for lint, typecheck and test.\n\nModule `hscaffold.model.extension.pack.lack.lack`: `class PackLack(BaseModel)` with `pack`, `command`, `replacement` and `message`, all strings.\n\nIn harness.yaml: `languages: [{id: generic, commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}}]`, `working-folder` being optional.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the doctor reporting the commands a pack lacks",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/doctor/pack/test_lack.py"
    ],
    "brief": "Write the tests of the doctor lines that name the commands a language pack lacks, before the code exists. Read `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 2 and 8) and `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07, criterion 3: the report prints each lack and says what replaces it), and the tests rules of `AGENT.md`.\n\nOne class `TestDoctorPackLack`, with the fixtures of `tests/module/lifecycle/doctor/conftest.py` and the helpers of `tests/module/lifecycle/doctor/helpers.py` (read both, and `test_health.py`, and change none of them). The test rewrites the `harness.yaml` of the `healthy` project to use the generic pack. Cover:\n- one warning per undeclared command, with its message, and the exit code still `ExitCode.SUCCESS`;\n- no line when the five commands are declared;\n- a healthy Python project whose report is the same as today, with no warning;\n- no line with `drift_only`, or when the project scope is not installed;\n- a Python entry with `commands` reported as a failure with its cause and its fix;\n- a language whose pack is not installed, which adds no line and raises nothing.\n\nThe folder `doctor/` already holds five Python files, so the test goes in its own sub-folder `pack/`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.doctor.doctor`, class `Doctor`\n- `__init__` gains `packs: Optional[PackSet] = None`, just before `logger`, kept as `self.packs`, a new `PackSet()` when `None`. Every other argument is unchanged.\n- `diagnose()` adds, when the configuration is read, the project scope is installed and `drift_only` is false, in the section `CheckSection.PROJECT_SCOPE` after the lines of the AI tools and of the overrides:\n  - one `DoctorCheck` per lack of `self.packs.lacks(config)`: `status=CheckStatus.WARN`, `subject=<pack id>`, `detail=<message of the lack>`;\n  - for an `SELanguagePackError`, one `DoctorCheck` with `status=CheckStatus.FAIL`, `subject=<pack_id of the error>`, `detail=<its cause>`, `fix=<its action>`;\n  - for an `SERegistryError` or an `SEPackSetPackInvalid`, no line, only a `WARNING` in the log.\n\nModule `hscaffold.module.setup.generation.pack.set`, class `PackSet`: `def lacks(self, config: HarnessConfig) -> List[PackLack]`.\n\nModule `hscaffold.model.extension.pack.lack.lack`: `class PackLack(BaseModel)` with `pack`, `command`, `replacement` and `message`, all strings. The message of the generic pack is `The generic pack has no <name> command in harness.yaml: <replacement>.`, the replacement being `nothing is installed` for install, `files are left as they are` for format and `the check is skipped` for lint, typecheck and test.\n\nModule `hscaffold.model.extension.pack.exception`: `SELanguagePackCommandsRefusedError(SELanguagePackError)`, raised for `commands` in the entry of a pack that takes none.\n\nIn harness.yaml: `languages: [{id: generic, commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}}]`.",
    "done_when": "`uv run pytest --collect-only -q tests/module/lifecycle/doctor` reports no error but the imports of the modules pinned in the interface, and `uv run ruff check tests/module/lifecycle/doctor` passes.",
    "interface": "Module `hscaffold.module.lifecycle.doctor.doctor`, class `Doctor`\n- `__init__` gains `packs: Optional[PackSet] = None`, just before `logger`, kept as `self.packs`, a new `PackSet()` when `None`. Every other argument is unchanged.\n- `diagnose()` adds, when the configuration is read, the project scope is installed and `drift_only` is false, in the section `CheckSection.PROJECT_SCOPE` after the lines of the AI tools and of the overrides:\n  - one `DoctorCheck` per lack of `self.packs.lacks(config)`: `status=CheckStatus.WARN`, `subject=<pack id>`, `detail=<message of the lack>`;\n  - for an `SELanguagePackError`, one `DoctorCheck` with `status=CheckStatus.FAIL`, `subject=<pack_id of the error>`, `detail=<its cause>`, `fix=<its action>`;\n  - for an `SERegistryError` or an `SEPackSetPackInvalid`, no line, only a `WARNING` in the log.\n\nModule `hscaffold.module.setup.generation.pack.set`, class `PackSet`: `def lacks(self, config: HarnessConfig) -> List[PackLack]`.\n\nModule `hscaffold.model.extension.pack.lack.lack`: `class PackLack(BaseModel)` with `pack`, `command`, `replacement` and `message`, all strings. The message of the generic pack is `The generic pack has no <name> command in harness.yaml: <replacement>.`, the replacement being `nothing is installed` for install, `files are left as they are` for format and `the check is skipped` for lint, typecheck and test.\n\nModule `hscaffold.model.extension.pack.exception`: `SELanguagePackCommandsRefusedError(SELanguagePackError)`, raised for `commands` in the entry of a pack that takes none.\n\nIn harness.yaml: `languages: [{id: generic, commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}}]`.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "The commands key of a languages entry",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/language/enums.py",
      "src/hscaffold/model/core/config/language/config.py",
      "src/hscaffold/model/core/config/language/exception/__init__.py",
      "src/hscaffold/model/core/config/language/exception/language_config_exceptions.py",
      "src/hscaffold/model/core/config/language/command/__init__.py",
      "src/hscaffold/model/core/config/language/command/config.py",
      "src/hscaffold/model/core/config/language/command/exception/__init__.py",
      "src/hscaffold/model/core/config/language/command/exception/language_command_config_exceptions.py"
    ],
    "brief": "Add the optional `commands` key to a `languages` entry of harness.yaml, as the interface pins it. Apply `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 1 and 8), `docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md` (I-T01-02), `docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md` (D47), and `AGENT.md`: Pydantic models, exceptions, messages, docstrings; models never log.\n\n- An entry with neither `toolchain` nor `commands` is still written as its bare id, and one with a toolchain as today. The existing tests of `tests/model/core/config/` and `tests/core/config/` must pass unchanged.\n- Models of `model/core/` import nothing of `model/extension/`: write the check of the working folder in the model.\n- **No name of a language pack may appear in a string or an identifier here** (`tests/extension/pack/test_language_name.py` fails on one, `generic` included; docstrings are left out).\n- The refusal of a command never quotes it, since a person may have typed a credential in it.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.language.enums`\n- `@unique class LanguageCommand(StrEnum)`: `INSTALL = \"install\"`, `FORMAT = \"format\"`, `LINT = \"lint\"`, `TYPECHECK = \"typecheck\"`, `TEST = \"test\"`, in this order.\n\nModule `hscaffold.model.core.config.language.command.config`\n- `class LanguageCommandConfig(HarnessSection)`, `SECTION: ClassVar[str] = \"languages.commands\"`, `SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = (\"&&\", \"||\", \"|\", \";\", \"&\", \">\", \">>\", \"<\")`.\n  - `command: str` (key `command`, required): one command line, stripped. Refused with `SELanguageCommandConfigInvalidCommand` when it is not a string, is empty, holds a line break, has an unclosed quote, or has an argument equal to one of `SHELL_OPERATORS`. The message never quotes the value.\n  - `working_folder: str = \".\"` (key `working-folder`): a relative POSIX folder, stripped, `None` gives `\".\"`. Refused with `SELanguageCommandConfigInvalidWorkingFolder` when it is not a string, is empty, holds a backslash or a `..` part, starts with `/` or `~`, or has a drive letter.\n  - `@property def arguments(self) -> List[str]`: the command line split with `shlex.split` in POSIX mode.\n\nModule `hscaffold.model.core.config.language.command.exception` (file `language_command_config_exceptions.py`, re-exported by the package)\n- `SEInvalidLanguageCommandConfigException(SEInvalidHarnessConfigException)`, then `SELanguageCommandConfigInvalidCommand` and `SELanguageCommandConfigInvalidWorkingFolder`, both subclasses of it. Each takes `(cause: str, action: str)`.\n\nModule `hscaffold.model.core.config.language.config`\n- `LanguageConfig` gains, after `id` and `toolchain`, `commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]] = None`. `None` stays `None`. A value that is not a mapping, an empty mapping or a key that is not one of the five names raises `SELanguageConfigInvalidCommands`, whose action names the five. An entry's own fault raises the exception of `LanguageCommandConfig` (or of `HarnessSection` for an unknown, missing or credential key).\n- Serialised form: the bare id when neither `toolchain` nor `commands` is set, else `{\"id\": ..., \"toolchain\": ... (only when set), \"commands\": {\"lint\": {\"command\": \"go vet ./...\", \"working-folder\": \".\"}} (only when set)}`, the commands in the order of `LanguageCommand`, with plain string keys.\n\nModule `hscaffold.model.core.config.language.exception`\n- gains `SELanguageConfigInvalidCommands(SEInvalidLanguageConfigException)`.",
    "done_when": "`uv run pytest tests/model/core/config tests/core/config tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module `hscaffold.model.core.config.language.enums`\n- `@unique class LanguageCommand(StrEnum)`: `INSTALL = \"install\"`, `FORMAT = \"format\"`, `LINT = \"lint\"`, `TYPECHECK = \"typecheck\"`, `TEST = \"test\"`, in this order.\n\nModule `hscaffold.model.core.config.language.command.config`\n- `class LanguageCommandConfig(HarnessSection)`, `SECTION: ClassVar[str] = \"languages.commands\"`, `SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = (\"&&\", \"||\", \"|\", \";\", \"&\", \">\", \">>\", \"<\")`.\n  - `command: str` (key `command`, required): one command line, stripped. Refused with `SELanguageCommandConfigInvalidCommand` when it is not a string, is empty, holds a line break, has an unclosed quote, or has an argument equal to one of `SHELL_OPERATORS`. The message never quotes the value.\n  - `working_folder: str = \".\"` (key `working-folder`): a relative POSIX folder, stripped, `None` gives `\".\"`. Refused with `SELanguageCommandConfigInvalidWorkingFolder` when it is not a string, is empty, holds a backslash or a `..` part, starts with `/` or `~`, or has a drive letter.\n  - `@property def arguments(self) -> List[str]`: the command line split with `shlex.split` in POSIX mode.\n\nModule `hscaffold.model.core.config.language.command.exception` (file `language_command_config_exceptions.py`, re-exported by the package)\n- `SEInvalidLanguageCommandConfigException(SEInvalidHarnessConfigException)`, then `SELanguageCommandConfigInvalidCommand` and `SELanguageCommandConfigInvalidWorkingFolder`, both subclasses of it. Each takes `(cause: str, action: str)`.\n\nModule `hscaffold.model.core.config.language.config`\n- `LanguageConfig` gains, after `id` and `toolchain`, `commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]] = None`. `None` stays `None`. A value that is not a mapping, an empty mapping or a key that is not one of the five names raises `SELanguageConfigInvalidCommands`, whose action names the five. An entry's own fault raises the exception of `LanguageCommandConfig` (or of `HarnessSection` for an unknown, missing or credential key).\n- Serialised form: the bare id when neither `toolchain` nor `commands` is set, else `{\"id\": ..., \"toolchain\": ... (only when set), \"commands\": {\"lint\": {\"command\": \"go vet ./...\", \"working-folder\": \".\"}} (only when set)}`, the commands in the order of `LanguageCommand`, with plain string keys.\n\nModule `hscaffold.model.core.config.language.exception`\n- gains `SELanguageConfigInvalidCommands(SEInvalidLanguageConfigException)`.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The pack lack and command proposal models",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/model/extension/pack/lack/__init__.py",
      "src/hscaffold/model/extension/pack/lack/lack.py",
      "src/hscaffold/model/extension/pack/lack/exception/__init__.py",
      "src/hscaffold/model/extension/pack/lack/exception/pack_lack_exceptions.py",
      "src/hscaffold/model/extension/pack/toolchain/proposal/__init__.py",
      "src/hscaffold/model/extension/pack/toolchain/proposal/proposal.py",
      "src/hscaffold/model/extension/pack/toolchain/proposal/exception/__init__.py",
      "src/hscaffold/model/extension/pack/toolchain/proposal/exception/command_proposal_exceptions.py",
      "src/hscaffold/model/extension/pack/exception/__init__.py",
      "src/hscaffold/model/extension/pack/exception/language_pack_errors.py",
      "tests/model/extension/pack/exception/test_language_pack_errors.py"
    ],
    "brief": "Write the two models and the error the interface pins. Apply `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 2 and 3), `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07), `docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md` (UC-F2-01), and `AGENT.md`: Pydantic models, exceptions, messages, docstrings; models never log.\n\n`src/hscaffold/model/extension/pack/toolchain/command/` shows the shape of a model with its exceptions, and `src/hscaffold/model/extension/pack/relative/path/path.py` checks a relative path. In `language_pack_errors.py`, keep the errors after the base class sorted by name. **No name of a language pack may appear in a string or an identifier here**, `generic` included (`tests/extension/pack/test_language_name.py`).\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.extension.pack.lack.lack`\n- `class PackLack(BaseModel)`, `extra=\"forbid\"`, `frozen=True`, four required non-empty strings, stripped:\n  - `pack: str`, the id of the pack; refused with `SEPackLackInvalidPack`.\n  - `command: str`, the name of the command the pack lacks, such as `lint`; refused with `SEPackLackInvalidCommand`.\n  - `replacement: str`, what replaces it; refused with `SEPackLackInvalidReplacement`.\n  - `message: str`, the sentence for the person; refused with `SEPackLackInvalidMessage`.\n\nModule `hscaffold.model.extension.pack.lack.exception` (file `pack_lack_exceptions.py`, re-exported)\n- `SEInvalidPackLackException(SEInvalidModelException)`, then the four exceptions above, subclasses of it.\n\nModule `hscaffold.model.extension.pack.toolchain.proposal.proposal`\n- `class CommandProposal(BaseModel)`, `extra=\"forbid\"`, `frozen=True`, `LINE_MIN: ClassVar[int] = 1`:\n  - `name: LanguageCommand` (`hscaffold.model.core.config.language.enums`, values `install`, `format`, `lint`, `typecheck`, `test`), or its string value; refused with `SECommandProposalInvalidName`.\n  - `command: str`, the command line, non-empty, stripped; refused with `SECommandProposalInvalidCommand`, whose message never quotes the value.\n  - `working_folder: str = \".\"`, a relative POSIX folder (`RelativePath`), `None` gives `\".\"`; refused with `SECommandProposalInvalidWorkingFolder`.\n  - `file: str`, the relative POSIX path of the file it was found in, never the root; refused with `SECommandProposalInvalidFile`.\n  - `line: int`, at least `LINE_MIN`, never a boolean; refused with `SECommandProposalInvalidLine`.\n\nModule `hscaffold.model.extension.pack.toolchain.proposal.exception` (file `command_proposal_exceptions.py`, re-exported)\n- `SEInvalidCommandProposalException(SEInvalidModelException)`, then the five exceptions above, subclasses of it.\n\nModule `hscaffold.model.extension.pack.exception`\n- gains `SELanguagePackCommandsRefusedError(SELanguagePackError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`, raised for `commands` in the entry of a pack that takes none. Its constructor is its base's: `(pack_id: str, cause: str, action: str)`.",
    "done_when": "`uv run pytest tests/model/extension/pack tests/extension/pack/test_language_name.py tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module `hscaffold.model.extension.pack.lack.lack`\n- `class PackLack(BaseModel)`, `extra=\"forbid\"`, `frozen=True`, four required non-empty strings, stripped:\n  - `pack: str`, the id of the pack; refused with `SEPackLackInvalidPack`.\n  - `command: str`, the name of the command the pack lacks, such as `lint`; refused with `SEPackLackInvalidCommand`.\n  - `replacement: str`, what replaces it; refused with `SEPackLackInvalidReplacement`.\n  - `message: str`, the sentence for the person; refused with `SEPackLackInvalidMessage`.\n\nModule `hscaffold.model.extension.pack.lack.exception` (file `pack_lack_exceptions.py`, re-exported)\n- `SEInvalidPackLackException(SEInvalidModelException)`, then the four exceptions above, subclasses of it.\n\nModule `hscaffold.model.extension.pack.toolchain.proposal.proposal`\n- `class CommandProposal(BaseModel)`, `extra=\"forbid\"`, `frozen=True`, `LINE_MIN: ClassVar[int] = 1`:\n  - `name: LanguageCommand` (`hscaffold.model.core.config.language.enums`, values `install`, `format`, `lint`, `typecheck`, `test`), or its string value; refused with `SECommandProposalInvalidName`.\n  - `command: str`, the command line, non-empty, stripped; refused with `SECommandProposalInvalidCommand`, whose message never quotes the value.\n  - `working_folder: str = \".\"`, a relative POSIX folder (`RelativePath`), `None` gives `\".\"`; refused with `SECommandProposalInvalidWorkingFolder`.\n  - `file: str`, the relative POSIX path of the file it was found in, never the root; refused with `SECommandProposalInvalidFile`.\n  - `line: int`, at least `LINE_MIN`, never a boolean; refused with `SECommandProposalInvalidLine`.\n\nModule `hscaffold.model.extension.pack.toolchain.proposal.exception` (file `command_proposal_exceptions.py`, re-exported)\n- `SEInvalidCommandProposalException(SEInvalidModelException)`, then the five exceptions above, subclasses of it.\n\nModule `hscaffold.model.extension.pack.exception`\n- gains `SELanguagePackCommandsRefusedError(SELanguagePackError)`, `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`, raised for `commands` in the entry of a pack that takes none. Its constructor is its base's: `(pack_id: str, cause: str, action: str)`.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "README of the configuration models",
    "agent": "doc-writer",
    "depends_on": [
      "K09"
    ],
    "files": [
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/core/config/.graphify/"
    ],
    "brief": "Update the README of `src/hscaffold/model/core/config/` for the optional `commands` key of a `languages` entry, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/core/config` (`docs/harness/rules/tkt-29.md`, the `readme` skill). Sources: the code of `src/hscaffold/model/core/config/language/`, `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06) and `docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md` (I-T01-02).\n\nAdd `LanguageCommand`, `LanguageCommandConfig` and the new field of `LanguageConfig` where the page lists the models, the keys and the exceptions, and in its diagram if it shows `LanguageConfig`. Say that the key is optional and that an entry without it is written as before. Keep the rest of the page.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The optional operations of the language pack interface",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/extension/pack/pack.py"
    ],
    "brief": "Add to `LanguagePack` the class attribute and the three optional operations the interface pins, each with a default, so that the interface keeps its version and every existing pack works unchanged. Apply `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01, \"Versioning\" and \"Errors\"), `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 7 and 8), `docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md` (D47), and `AGENT.md`.\n\n- They are not abstract and are not in `OPERATIONS`: a pack written before them still passes the contract of the registry.\n- Use the `exception-and-log-messages` skill for the `raise` and its log. The action tells the person to remove `commands` from the entry, or to use the pack that takes them, without naming it.\n- **No name of a language pack may appear in a string or an identifier of this file**, `generic` included (`tests/extension/pack/test_language_name.py`).\n- Change no pack.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.pack.pack`, class `LanguagePack(ABC)`, unchanged but for:\n- `TAKES_COMMANDS: ClassVar[bool] = False`: whether the pack takes its commands from its `languages` entry.\n- `def configured(self, config: HarnessConfig) -> LanguagePack`: the pack as its entry of the configuration sets it. The default returns `self`. When the entry whose `id` is `self.describe().id` has `commands` and the pack takes none, it logs an error and raises `SELanguagePackCommandsRefusedError(pack_id, cause, action)`.\n- `def lacks(self) -> List[PackLack]`: the commands the pack lacks, with what replaces each. The default returns `[]`.\n- `def propose_commands(self, folder: Path) -> List[CommandProposal]`: the commands found in an existing project, each with the file and the line it was found at, writing nothing. The default returns `[]`.\n- `INTERFACE_VERSION`, `OPERATIONS`, `COMMAND_NAMES` and `CONTRACT` do not change.\n\nUsed from other modules:\n- `hscaffold.model.extension.pack.lack.lack.PackLack` (`pack: str`, `command: str`, `replacement: str`, `message: str`).\n- `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = \".\"`, `file: str`, `line: int`).\n- `hscaffold.model.extension.pack.exception.SELanguagePackCommandsRefusedError(SELanguagePackError)`, `EXIT_CODE = ExitCode.USAGE`.\n- `LanguageConfig.commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]] = None`, written in harness.yaml as `commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}`.",
    "done_when": "`uv run pytest tests/extension/pack/test_optional_operation.py tests/extension/pack/test_pack.py tests/extension/pack/test_language_name.py tests/extension/registry tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Module `hscaffold.extension.pack.pack`, class `LanguagePack(ABC)`, unchanged but for:\n- `TAKES_COMMANDS: ClassVar[bool] = False`: whether the pack takes its commands from its `languages` entry.\n- `def configured(self, config: HarnessConfig) -> LanguagePack`: the pack as its entry of the configuration sets it. The default returns `self`. When the entry whose `id` is `self.describe().id` has `commands` and the pack takes none, it logs an error and raises `SELanguagePackCommandsRefusedError(pack_id, cause, action)`.\n- `def lacks(self) -> List[PackLack]`: the commands the pack lacks, with what replaces each. The default returns `[]`.\n- `def propose_commands(self, folder: Path) -> List[CommandProposal]`: the commands found in an existing project, each with the file and the line it was found at, writing nothing. The default returns `[]`.\n- `INTERFACE_VERSION`, `OPERATIONS`, `COMMAND_NAMES` and `CONTRACT` do not change.\n\nUsed from other modules:\n- `hscaffold.model.extension.pack.lack.lack.PackLack` (`pack: str`, `command: str`, `replacement: str`, `message: str`).\n- `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = \".\"`, `file: str`, `line: int`).\n- `hscaffold.model.extension.pack.exception.SELanguagePackCommandsRefusedError(SELanguagePackError)`, `EXIT_CODE = ExitCode.USAGE`.\n- `LanguageConfig.commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]] = None`, written in harness.yaml as `commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}`.",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "The sources of the command proposals",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/extension/pack/generic/__init__.py",
      "src/hscaffold/extension/pack/generic/proposal/__init__.py",
      "src/hscaffold/extension/pack/generic/proposal/proposal.py",
      "src/hscaffold/extension/pack/generic/proposal/source.py",
      "src/hscaffold/extension/pack/generic/proposal/marker/__init__.py",
      "src/hscaffold/extension/pack/generic/proposal/marker/marker.py",
      "src/hscaffold/extension/pack/generic/proposal/script/__init__.py",
      "src/hscaffold/extension/pack/generic/proposal/script/script.py",
      "src/hscaffold/extension/pack/generic/proposal/step/__init__.py",
      "src/hscaffold/extension/pack/generic/proposal/step/step.py"
    ],
    "brief": "Write the classes that read an existing project and propose the commands of the generic pack, each with where it was found. Apply `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criterion 3), `docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md` (UC-F2-01: nothing is written, an unreadable file never stops the scan, a secret is never printed, no link outside the root is followed, paths have forward slashes), and `AGENT.md`.\n\n- The tables of markers, script names and words are `ClassVar`s, as `TOOLCHAINS` is in `src/hscaffold/extension/pack/python/python.py`. Do not touch `src/hscaffold/conf/app.yaml`: another ticket holds it.\n- Read the CI files with `yaml.compose` and the line of each node (`start_mark`), so that the line of a command inside a block is right. Read with `encoding=\"utf-8\"`.\n- The four `__init__.py` files and the pack's own are empty.\n- These files are a pack: import the engine's models and interfaces, never another pack.\n- The part of the interface about `GenericPack` is built by another task. In `test_proposal.py`, only the test that uses it fails until then.\n\nInterface (the tests and the code meet on it): `CommandProposal` is `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = \".\"`, `file: str`, `line: int`). `LanguageCommand` is `hscaffold.model.core.config.language.enums.LanguageCommand` (`install`, `format`, `lint`, `typecheck`, `test`). Every class takes `logger: Optional[Logger] = None` last and has no other argument.\n\nModule `hscaffold.extension.pack.generic.proposal.source`\n- `class ProposalSource(ABC)`: `@abstractmethod def find(self, folder: Path) -> List[CommandProposal]`. Every source only reads. A missing file gives nothing. A file that cannot be read or parsed, or a link that leaves the folder, is a `WARNING` with its path and gives nothing: no source raises. A line that `LanguageCommandConfig` refuses is left out. No command text is ever logged, only the file and the line.\n\nModule `hscaffold.extension.pack.generic.proposal.marker.marker`\n- `class MarkerProposalSource(ProposalSource)`: looks at the top of the folder only, in the order of its table, and cites line 1 of the marker file.\n  - `go.mod`, manager `go`: `go mod download`, `gofmt -w .`, `go vet ./...`, `go build ./...`, `go test ./...`.\n  - `Cargo.toml`, `cargo`: `cargo fetch`, `cargo fmt`, `cargo clippy`, `cargo check`, `cargo test`.\n  - `pom.xml`, `maven`: typecheck `mvn compile`, test `mvn test`.\n  - `build.gradle` or `build.gradle.kts`, `gradle`: typecheck `gradle classes`, test `gradle test`.\n  - `Gemfile`, `bundler`: install `bundle install`.\n  - `composer.json`, `composer`: install `composer install`.\n  - `mix.exs`, `mix`: install `mix deps.get`, format `mix format`, typecheck `mix compile`, test `mix test`.\n  - `*.sln`, `dotnet`: install `dotnet restore`, format `dotnet format`, typecheck `dotnet build`, test `dotnet test`.\n  - Where five commands are listed, they are install, format, lint, typecheck and test.\n  - `def manager(self, folder: Path) -> Optional[str]`: the manager of the first marker found, else `None`.\n\nModule `hscaffold.extension.pack.generic.proposal.script.script`\n- `class ScriptProposalSource(ProposalSource)`: the `scripts` of `package.json`, then of `composer.json`, at the top of the folder.\n  - Script names, the first present winning: format `format`, `fmt`; lint `lint`; typecheck `typecheck`, `type-check`, `check-types`; test `test`.\n  - `package.json`: `<runner> run <script>`, the runner being `pnpm` with a `pnpm-lock.yaml`, `yarn` with a `yarn.lock`, else `npm`. It also proposes install, `<runner> install`, at line 1. A script whose text holds `no test specified` is left out.\n  - `composer.json`: `composer run-script <script>`.\n  - The line is that of the script's key.\n\nModule `hscaffold.extension.pack.generic.proposal.step.step`\n- `class StepProposalSource(ProposalSource)`: the steps of `.github/workflows/*.yml` and `*.yaml` (sorted by name), `.gitlab-ci.yml` and `bitbucket-pipelines.yml`: every line of the strings under the keys `run`, `script` and `before_script`, at any depth, in file order.\n  - A line is named after the first of these whose word it holds, whatever the case, the word having no letter or digit on either side: install `install`, `restore`; format `format`, `fmt`; lint `lint`, `clippy`, `vet`; typecheck `typecheck`, `type-check`, `check-types`; test `test`, `tests`.\n  - Left out: a line with a `$`, one `LanguageCommandConfig` refuses (a shell operator, an unclosed quote), a format line that holds `check`, and a line whose program is `sudo`, `apt`, `apt-get`, `brew`, `choco` or `echo`.\n  - The line number is that of the command itself, inside a block too. The `working-directory` beside a `run` is the working folder when it is relative and holds no `$`, else `.`.\n\nModule `hscaffold.extension.pack.generic.proposal.proposal`\n- `class CommandProposer`: `def propose(self, folder: Path) -> List[CommandProposal]`: at most one proposal per command, in the order install, format, lint, typecheck, test, the first one found winning: the scripts, then the CI steps, then the marker files.\n\nModule `hscaffold.extension.pack.generic.generic`\n- `GenericPack().entry(confirmed: Sequence[CommandProposal]) -> LanguageConfig`: the `languages` entry of the confirmed proposals, `LanguageConfig(id=\"generic\")` for none. It writes nothing.",
    "done_when": "`uv run pytest tests/extension/pack/generic/proposal tests/convention -n 2` passes, but for the import of `hscaffold.extension.pack.generic.generic` in `test_proposal.py`, and `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "`CommandProposal` is `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = \".\"`, `file: str`, `line: int`). `LanguageCommand` is `hscaffold.model.core.config.language.enums.LanguageCommand` (`install`, `format`, `lint`, `typecheck`, `test`). Every class takes `logger: Optional[Logger] = None` last and has no other argument.\n\nModule `hscaffold.extension.pack.generic.proposal.source`\n- `class ProposalSource(ABC)`: `@abstractmethod def find(self, folder: Path) -> List[CommandProposal]`. Every source only reads. A missing file gives nothing. A file that cannot be read or parsed, or a link that leaves the folder, is a `WARNING` with its path and gives nothing: no source raises. A line that `LanguageCommandConfig` refuses is left out. No command text is ever logged, only the file and the line.\n\nModule `hscaffold.extension.pack.generic.proposal.marker.marker`\n- `class MarkerProposalSource(ProposalSource)`: looks at the top of the folder only, in the order of its table, and cites line 1 of the marker file.\n  - `go.mod`, manager `go`: `go mod download`, `gofmt -w .`, `go vet ./...`, `go build ./...`, `go test ./...`.\n  - `Cargo.toml`, `cargo`: `cargo fetch`, `cargo fmt`, `cargo clippy`, `cargo check`, `cargo test`.\n  - `pom.xml`, `maven`: typecheck `mvn compile`, test `mvn test`.\n  - `build.gradle` or `build.gradle.kts`, `gradle`: typecheck `gradle classes`, test `gradle test`.\n  - `Gemfile`, `bundler`: install `bundle install`.\n  - `composer.json`, `composer`: install `composer install`.\n  - `mix.exs`, `mix`: install `mix deps.get`, format `mix format`, typecheck `mix compile`, test `mix test`.\n  - `*.sln`, `dotnet`: install `dotnet restore`, format `dotnet format`, typecheck `dotnet build`, test `dotnet test`.\n  - Where five commands are listed, they are install, format, lint, typecheck and test.\n  - `def manager(self, folder: Path) -> Optional[str]`: the manager of the first marker found, else `None`.\n\nModule `hscaffold.extension.pack.generic.proposal.script.script`\n- `class ScriptProposalSource(ProposalSource)`: the `scripts` of `package.json`, then of `composer.json`, at the top of the folder.\n  - Script names, the first present winning: format `format`, `fmt`; lint `lint`; typecheck `typecheck`, `type-check`, `check-types`; test `test`.\n  - `package.json`: `<runner> run <script>`, the runner being `pnpm` with a `pnpm-lock.yaml`, `yarn` with a `yarn.lock`, else `npm`. It also proposes install, `<runner> install`, at line 1. A script whose text holds `no test specified` is left out.\n  - `composer.json`: `composer run-script <script>`.\n  - The line is that of the script's key.\n\nModule `hscaffold.extension.pack.generic.proposal.step.step`\n- `class StepProposalSource(ProposalSource)`: the steps of `.github/workflows/*.yml` and `*.yaml` (sorted by name), `.gitlab-ci.yml` and `bitbucket-pipelines.yml`: every line of the strings under the keys `run`, `script` and `before_script`, at any depth, in file order.\n  - A line is named after the first of these whose word it holds, whatever the case, the word having no letter or digit on either side: install `install`, `restore`; format `format`, `fmt`; lint `lint`, `clippy`, `vet`; typecheck `typecheck`, `type-check`, `check-types`; test `test`, `tests`.\n  - Left out: a line with a `$`, one `LanguageCommandConfig` refuses (a shell operator, an unclosed quote), a format line that holds `check`, and a line whose program is `sudo`, `apt`, `apt-get`, `brew`, `choco` or `echo`.\n  - The line number is that of the command itself, inside a block too. The `working-directory` beside a `run` is the working folder when it is relative and holds no `$`, else `.`.\n\nModule `hscaffold.extension.pack.generic.proposal.proposal`\n- `class CommandProposer`: `def propose(self, folder: Path) -> List[CommandProposal]`: at most one proposal per command, in the order install, format, lint, typecheck, test, the first one found winning: the scripts, then the CI steps, then the marker files.\n\nModule `hscaffold.extension.pack.generic.generic`\n- `GenericPack().entry(confirmed: Sequence[CommandProposal]) -> LanguageConfig`: the `languages` entry of the confirmed proposals, `LanguageConfig(id=\"generic\")` for none. It writes nothing.",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "The generic pack and its registration",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K05",
      "K06",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/extension/pack/generic/generic.py",
      "pyproject.toml"
    ],
    "brief": "Write `GenericPack` as the interface pins it, and register it. Apply `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 1, 2, 3, 5 and 6), `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01: a pack holds no state, calls no network, never prints, never runs a command), `docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md` (BR-F7-05), `docs/specs/06-decisions/product/d3-language-packs.md` (D3), and `AGENT.md`.\n\n- In `pyproject.toml`, add only the line `generic = \"hscaffold.extension.pack.generic.generic:GenericPack\"` to `[project.entry-points.\"hscaffold.language_packs\"]`, after the existing ones. Other tickets change this file: touch no other line. Adding an entry point does not change `uv.lock`.\n- Run `uv sync` so that the installed metadata has the new entry point before you run the tests.\n- `src/hscaffold/extension/pack/python/python.py` shows the shape of a pack. Never import another pack.\n- The contract suite must pass as it is: never change `tests/contract/language/pack/contract.py`.\n- The default of the setup wizard is fixed by the next task, which lists this pack last: a wizard test that fails only because the generic pack is now listed first is expected here. Report it, and change nothing for it.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.pack.generic.generic`, entry point `generic` of the group `hscaffold.language_packs`\n- `class GenericPack(LanguagePack)`\n  - `ID = \"generic\"`, `NAME = \"Generic\"`, `TAKES_COMMANDS = True`, `TOOLCHAIN = \"default\"`.\n  - `EXTENSIONS = (\".go\", \".rs\", \".java\", \".kt\", \".rb\", \".php\", \".ex\", \".exs\", \".cs\")`; `COMMENT_STYLES`: `.rb`, `.ex` and `.exs` are `CommentStyle.HASH`, the others `CommentStyle.SLASH`.\n  - `HEAVY_COMMANDS = (\"install\", \"typecheck\", \"test\")`, `CHECK_NAMES = (\"lint\", \"typecheck\", \"test\")`, `STEP_NAMES = (\"install\", \"lint\", \"typecheck\", \"test\")`.\n  - `REPLACEMENTS: ClassVar[Dict[str, str]]`: `install` gives `nothing is installed`, `format` gives `files are left as they are`, and `lint`, `typecheck` and `test` give `the check is skipped`.\n  - `def __init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None) -> None`: the `languages` entry of the pack, kept as `self.declared`; `None` means none declared.\n  - `describe() -> PackDescription`: `toolchains == [\"default\"]`, interface version `\"1\"`.\n  - `configured(config: HarnessConfig) -> LanguagePack`: a new `GenericPack` on the entry of `config.languages` whose id is `generic`, or on none. `self` never changes.\n  - `commands(toolchain: str) -> List[ToolchainCommand]`: the declared commands only, in the order of `COMMAND_NAMES`, each with the arguments and the working folder of its entry, and `CostClass.HEAVY` for `HEAVY_COMMANDS`, else `CostClass.LIGHT`. A toolchain other than `default` raises `SELanguagePackToolchainUnknownError`.\n  - `lacks() -> List[PackLack]`: one per undeclared name, in the order of `COMMAND_NAMES`, with `pack=\"generic\"`, the replacement above, and the message `The generic pack has no <name> command in harness.yaml: <replacement>.`\n  - `checks(changed_paths: Sequence[str]) -> List[ToolchainCommand]`: the declared commands of `CHECK_NAMES` when there is at least one path, else `[]`.\n  - `hook_commands(path: str) -> List[ToolchainCommand]`: always `[]`, since a declared command works on the whole project.\n  - `ci_steps(config: HarnessConfig) -> List[CiStep]`: one step per declared command of `STEP_NAMES`, with the same name, arguments and working folder and no tool version.\n  - `skeleton(config, folders)`, `rules()`, `config_files()`, `read_settings(file)`, `agent_instructions(kind)`, `scan(path, source)`: always `[]`.\n  - `recognise(folder: Path) -> Optional[PackRecognition]`: `PackRecognition(folders=[\".\"], package_manager=<manager>)` when a marker file is found at the top of the folder (`MarkerProposalSource().manager(folder)` of `hscaffold.extension.pack.generic.proposal.marker.marker`), else `None`.\n  - `propose_commands(folder: Path) -> List[CommandProposal]`: what `CommandProposer().propose(folder)` of `hscaffold.extension.pack.generic.proposal.proposal` returns.\n  - `entry(confirmed: Sequence[CommandProposal]) -> LanguageConfig`: the `languages` entry of the confirmed proposals, the first one kept for a name given twice, and `LanguageConfig(id=\"generic\")` for none. It writes nothing.\n\nUsed: `hscaffold.model.extension.pack.lack.lack.PackLack` (`pack`, `command`, `replacement`, `message`); `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = \".\"`, `file: str`, `line: int`); `hscaffold.model.core.config.language.config.LanguageConfig` with `commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]]`, written `commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}`; `LanguageCommandConfig.arguments -> List[str]`.",
    "done_when": "After `uv sync`, `uv run pytest tests/extension/pack/generic/test_description.py tests/extension/pack/generic/test_commands.py tests/extension/pack/generic/test_operations.py tests/extension/pack/generic/proposal tests/contract/language/pack tests/extension/registry tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Module `hscaffold.extension.pack.generic.generic`, entry point `generic` of the group `hscaffold.language_packs`\n- `class GenericPack(LanguagePack)`\n  - `ID = \"generic\"`, `NAME = \"Generic\"`, `TAKES_COMMANDS = True`, `TOOLCHAIN = \"default\"`.\n  - `EXTENSIONS = (\".go\", \".rs\", \".java\", \".kt\", \".rb\", \".php\", \".ex\", \".exs\", \".cs\")`; `COMMENT_STYLES`: `.rb`, `.ex` and `.exs` are `CommentStyle.HASH`, the others `CommentStyle.SLASH`.\n  - `HEAVY_COMMANDS = (\"install\", \"typecheck\", \"test\")`, `CHECK_NAMES = (\"lint\", \"typecheck\", \"test\")`, `STEP_NAMES = (\"install\", \"lint\", \"typecheck\", \"test\")`.\n  - `REPLACEMENTS: ClassVar[Dict[str, str]]`: `install` gives `nothing is installed`, `format` gives `files are left as they are`, and `lint`, `typecheck` and `test` give `the check is skipped`.\n  - `def __init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None) -> None`: the `languages` entry of the pack, kept as `self.declared`; `None` means none declared.\n  - `describe() -> PackDescription`: `toolchains == [\"default\"]`, interface version `\"1\"`.\n  - `configured(config: HarnessConfig) -> LanguagePack`: a new `GenericPack` on the entry of `config.languages` whose id is `generic`, or on none. `self` never changes.\n  - `commands(toolchain: str) -> List[ToolchainCommand]`: the declared commands only, in the order of `COMMAND_NAMES`, each with the arguments and the working folder of its entry, and `CostClass.HEAVY` for `HEAVY_COMMANDS`, else `CostClass.LIGHT`. A toolchain other than `default` raises `SELanguagePackToolchainUnknownError`.\n  - `lacks() -> List[PackLack]`: one per undeclared name, in the order of `COMMAND_NAMES`, with `pack=\"generic\"`, the replacement above, and the message `The generic pack has no <name> command in harness.yaml: <replacement>.`\n  - `checks(changed_paths: Sequence[str]) -> List[ToolchainCommand]`: the declared commands of `CHECK_NAMES` when there is at least one path, else `[]`.\n  - `hook_commands(path: str) -> List[ToolchainCommand]`: always `[]`, since a declared command works on the whole project.\n  - `ci_steps(config: HarnessConfig) -> List[CiStep]`: one step per declared command of `STEP_NAMES`, with the same name, arguments and working folder and no tool version.\n  - `skeleton(config, folders)`, `rules()`, `config_files()`, `read_settings(file)`, `agent_instructions(kind)`, `scan(path, source)`: always `[]`.\n  - `recognise(folder: Path) -> Optional[PackRecognition]`: `PackRecognition(folders=[\".\"], package_manager=<manager>)` when a marker file is found at the top of the folder (`MarkerProposalSource().manager(folder)` of `hscaffold.extension.pack.generic.proposal.marker.marker`), else `None`.\n  - `propose_commands(folder: Path) -> List[CommandProposal]`: what `CommandProposer().propose(folder)` of `hscaffold.extension.pack.generic.proposal.proposal` returns.\n  - `entry(confirmed: Sequence[CommandProposal]) -> LanguageConfig`: the `languages` entry of the confirmed proposals, the first one kept for a name given twice, and `LanguageConfig(id=\"generic\")` for none. It writes nothing.\n\nUsed: `hscaffold.model.extension.pack.lack.lack.PackLack` (`pack`, `command`, `replacement`, `message`); `hscaffold.model.extension.pack.toolchain.proposal.proposal.CommandProposal` (`name: LanguageCommand`, `command: str`, `working_folder: str = \".\"`, `file: str`, `line: int`); `hscaffold.model.core.config.language.config.LanguageConfig` with `commands: Optional[Dict[LanguageCommand, LanguageCommandConfig]]`, written `commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}`; `LanguageCommandConfig.arguments -> List[str]`.",
    "wave": 5
  },
  {
    "id": "K14",
    "title": "The setup gives each pack its entry and reports its lacks",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/pack/set.py",
      "src/hscaffold/module/setup/generation/generation.py",
      "src/hscaffold/module/setup/wizard/step/language/language.py",
      "convention/scanner/annotation/builtin-generics.py.tpl",
      "src/hscaffold/model/extension/adapter/ai/run/request/request.py"
    ],
    "brief": "Connect the generic pack to the engine. Apply `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 1, 2, 4, 7 and 8), `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07), `docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md` (BR-F7-07), `docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md` (D47), and `AGENT.md`.\n\n- `PackSet.packs` is where every command of the engine gets its packs, so the declared commands reach them all from there.\n- The done screen of `init` names each undeclared command with what replaces it, and the setup still succeeds.\n- The wizard must keep its default: registered names are sorted, so the new pack would otherwise come first and become the default answer. Sort on `TAKES_COMMANDS` in the question only.\n- **No name of a language pack may appear in a string or an identifier of these files**, `generic` included (`tests/extension/pack/test_language_name.py`).\n- In `src/hscaffold/model/extension/adapter/ai/run/request/request.py`, reword the description of the field `tools` (\"The generic tools the agent may use.\") and the line of the class docstring that says the same, so that neither names a language pack: for example \"The tools the agent may use, named the same for every AI coding tool.\" Change nothing else in that file.\n- The templates of the Python pack (`builtin-generics`) are legitimate and stay as they are. If `tests/extension/pack/generic/test_unchanged.py` still fails because it looks for the word `generic` in their paths, report `blocked_by` that test file, which is K07's, never a template or a skeleton target.\n- Every existing test of `tests/module/setup/` and `tests/e2e/` passes unchanged.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.setup.generation.pack.set`, class `PackSet`\n- `def packs(self, config: HarnessConfig) -> List[LanguagePack]`: as today, but each new pack is replaced by its `configured(config)`. `SELanguagePackCommandsRefusedError` (`hscaffold.model.extension.pack.exception`, exit code `ExitCode.USAGE`) goes through when an entry gives `commands` to a pack that takes none.\n- `def lacks(self, config: HarnessConfig) -> List[PackLack]` (new): the lacks of each pack of the configuration, in order, each logged at `WARNING`.\n\nModule `hscaffold.module.setup.generation.generation`, class `SetupGeneration`\n- `finish(config, performer, started, problems)` keeps its signature and adds to the skipped steps of the done screen one row per lack of `self.packs.lacks(config)`: the title `<pack> <command>` and the reason `no command is declared, <replacement>`. The screen prints `generic format: no command is declared, files are left as they are.` The exit code does not change.\n\nModule `hscaffold.module.setup.wizard.step.language.language`, class `LanguageStep`\n- The question lists the packs whose `TAKES_COMMANDS` is true after the others, each group in the order of the registry. The default stays the first pack listed. `packs()` still returns the order of the registry.\n\nModule `hscaffold.extension.pack.pack`, class `LanguagePack`: `TAKES_COMMANDS: ClassVar[bool] = False`, `configured(self, config: HarnessConfig) -> LanguagePack` returning `self` by default, `lacks(self) -> List[PackLack]` returning `[]` by default.\n\nModule `hscaffold.extension.pack.generic.generic`, entry point `generic`: `class GenericPack(LanguagePack)`, `TAKES_COMMANDS = True`, `__init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None)`. `commands(\"default\")` gives the declared `ToolchainCommand`s only (`name`, `arguments`, `working_folder`, `cost_class`), in the order install, format, lint, typecheck, test. `skeleton` and `rules` give `[]`. `lacks()` gives one `PackLack` per undeclared command, whose replacement is `nothing is installed` for install, `files are left as they are` for format and `the check is skipped` for lint, typecheck and test.\n\nModule `hscaffold.model.extension.pack.lack.lack`: `class PackLack(BaseModel)` with `pack`, `command`, `replacement` and `message`, all strings.\n\nIn harness.yaml: `languages: [{id: generic, commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}}]`, `working-folder` being optional.",
    "done_when": "`uv run pytest tests/module/setup tests/module/rule tests/extension/pack tests/contract/language tests/e2e/init tests/e2e/replay tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Module `hscaffold.module.setup.generation.pack.set`, class `PackSet`\n- `def packs(self, config: HarnessConfig) -> List[LanguagePack]`: as today, but each new pack is replaced by its `configured(config)`. `SELanguagePackCommandsRefusedError` (`hscaffold.model.extension.pack.exception`, exit code `ExitCode.USAGE`) goes through when an entry gives `commands` to a pack that takes none.\n- `def lacks(self, config: HarnessConfig) -> List[PackLack]` (new): the lacks of each pack of the configuration, in order, each logged at `WARNING`.\n\nModule `hscaffold.module.setup.generation.generation`, class `SetupGeneration`\n- `finish(config, performer, started, problems)` keeps its signature and adds to the skipped steps of the done screen one row per lack of `self.packs.lacks(config)`: the title `<pack> <command>` and the reason `no command is declared, <replacement>`. The screen prints `generic format: no command is declared, files are left as they are.` The exit code does not change.\n\nModule `hscaffold.module.setup.wizard.step.language.language`, class `LanguageStep`\n- The question lists the packs whose `TAKES_COMMANDS` is true after the others, each group in the order of the registry. The default stays the first pack listed. `packs()` still returns the order of the registry.\n\nModule `hscaffold.extension.pack.pack`, class `LanguagePack`: `TAKES_COMMANDS: ClassVar[bool] = False`, `configured(self, config: HarnessConfig) -> LanguagePack` returning `self` by default, `lacks(self) -> List[PackLack]` returning `[]` by default.\n\nModule `hscaffold.extension.pack.generic.generic`, entry point `generic`: `class GenericPack(LanguagePack)`, `TAKES_COMMANDS = True`, `__init__(self, declared: Optional[LanguageConfig] = None, logger: Optional[Logger] = None)`. `commands(\"default\")` gives the declared `ToolchainCommand`s only (`name`, `arguments`, `working_folder`, `cost_class`), in the order install, format, lint, typecheck, test. `skeleton` and `rules` give `[]`. `lacks()` gives one `PackLack` per undeclared command, whose replacement is `nothing is installed` for install, `files are left as they are` for format and `the check is skipped` for lint, typecheck and test.\n\nModule `hscaffold.model.extension.pack.lack.lack`: `class PackLack(BaseModel)` with `pack`, `command`, `replacement` and `message`, all strings.\n\nIn harness.yaml: `languages: [{id: generic, commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}}]`, `working-folder` being optional.",
    "wave": 6
  },
  {
    "id": "K20",
    "title": "README of the contract tests",
    "agent": "doc-writer",
    "depends_on": [
      "K13"
    ],
    "files": [
      "tests/contract/README.md",
      "tests/contract/.graphify/"
    ],
    "brief": "Update the README of `tests/contract/` for the generic pack, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/contract` (`docs/harness/rules/tkt-29.md`, the `readme` skill). Sources: `tests/contract/language/pack/conftest.py`, `tests/contract/language/pack/fake/stand_in_project_pack.py`, `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01, \"Tests\") and `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criterion 6).\n\nSay that the suite runs on every registered language pack, and that the generic pack is built with the commands of a stand-in project, because it has only those its project declares. Another ticket also changes this file: only add or edit the lines this point needs, and keep the rest as it is.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/contract` prints nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K15",
    "title": "The doctor reports the commands a pack lacks",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/doctor/doctor.py"
    ],
    "brief": "Make `hscaffold doctor` print each command a language pack lacks, with what replaces it, as it does for an AI tool. Apply `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06, criteria 2 and 8), `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07, criterion 3), and `AGENT.md`.\n\n- Write a private helper under the \"Internal Helpers Methods\" banner, before the async one, and call it in `diagnose()`.\n- A project whose packs lack nothing has the same report and the same exit code as today: every existing test of `tests/module/lifecycle/` passes unchanged.\n- The doctor never raises for a pack: it reports.\n- **No name of a language pack may appear in a string or an identifier of this file** (`tests/extension/pack/test_language_name.py`).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.doctor.doctor`, class `Doctor`\n- `__init__` gains `packs: Optional[PackSet] = None`, just before `logger`, kept as `self.packs`, a new `PackSet()` when `None`. Every other argument is unchanged.\n- `diagnose()` adds, when the configuration is read, the project scope is installed and `drift_only` is false, in the section `CheckSection.PROJECT_SCOPE` after the lines of the AI tools and of the overrides:\n  - one `DoctorCheck` per lack of `self.packs.lacks(config)`: `status=CheckStatus.WARN`, `subject=<pack id>`, `detail=<message of the lack>`;\n  - for an `SELanguagePackError`, one `DoctorCheck` with `status=CheckStatus.FAIL`, `subject=<pack_id of the error>`, `detail=<its cause>`, `fix=<its action>`;\n  - for an `SERegistryError` or an `SEPackSetPackInvalid`, no line, only a `WARNING` in the log.\n\nModule `hscaffold.module.setup.generation.pack.set`, class `PackSet`: `def lacks(self, config: HarnessConfig) -> List[PackLack]`.\n\nModule `hscaffold.model.extension.pack.lack.lack`: `class PackLack(BaseModel)` with `pack`, `command`, `replacement` and `message`, all strings. The message of the generic pack is `The generic pack has no <name> command in harness.yaml: <replacement>.`, the replacement being `nothing is installed` for install, `files are left as they are` for format and `the check is skipped` for lint, typecheck and test.\n\nModule `hscaffold.model.extension.pack.exception`: `SELanguagePackCommandsRefusedError(SELanguagePackError)`, raised for `commands` in the entry of a pack that takes none.\n\nIn harness.yaml: `languages: [{id: generic, commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}}]`.",
    "done_when": "`uv run pytest tests/module/lifecycle tests/extension/pack/test_language_name.py tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Module `hscaffold.module.lifecycle.doctor.doctor`, class `Doctor`\n- `__init__` gains `packs: Optional[PackSet] = None`, just before `logger`, kept as `self.packs`, a new `PackSet()` when `None`. Every other argument is unchanged.\n- `diagnose()` adds, when the configuration is read, the project scope is installed and `drift_only` is false, in the section `CheckSection.PROJECT_SCOPE` after the lines of the AI tools and of the overrides:\n  - one `DoctorCheck` per lack of `self.packs.lacks(config)`: `status=CheckStatus.WARN`, `subject=<pack id>`, `detail=<message of the lack>`;\n  - for an `SELanguagePackError`, one `DoctorCheck` with `status=CheckStatus.FAIL`, `subject=<pack_id of the error>`, `detail=<its cause>`, `fix=<its action>`;\n  - for an `SERegistryError` or an `SEPackSetPackInvalid`, no line, only a `WARNING` in the log.\n\nModule `hscaffold.module.setup.generation.pack.set`, class `PackSet`: `def lacks(self, config: HarnessConfig) -> List[PackLack]`.\n\nModule `hscaffold.model.extension.pack.lack.lack`: `class PackLack(BaseModel)` with `pack`, `command`, `replacement` and `message`, all strings. The message of the generic pack is `The generic pack has no <name> command in harness.yaml: <replacement>.`, the replacement being `nothing is installed` for install, `files are left as they are` for format and `the check is skipped` for lint, typecheck and test.\n\nModule `hscaffold.model.extension.pack.exception`: `SELanguagePackCommandsRefusedError(SELanguagePackError)`, raised for `commands` in the entry of a pack that takes none.\n\nIn harness.yaml: `languages: [{id: generic, commands: {lint: {command: \"go vet ./...\", working-folder: \".\"}}}]`.",
    "wave": 7
  },
  {
    "id": "K16",
    "title": "README of the generic pack",
    "agent": "doc-writer",
    "depends_on": [
      "K14"
    ],
    "files": [
      "src/hscaffold/extension/pack/generic/README.md",
      "src/hscaffold/extension/pack/generic/.graphify/",
      "src/hscaffold/extension/README.md",
      "src/hscaffold/extension/pack/README.md",
      "src/hscaffold/model/README.md"
    ],
    "brief": "Write the README of the new folder `src/hscaffold/extension/pack/generic/` with the `readme` skill, in the shape of `src/hscaffold/extension/pack/typescript/README.md` (`docs/harness/rules/tkt-29.md`), and draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/pack/generic`. Sources: the code of the folder, `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06), `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md` (I-T02-01), `docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md` (UC-F2-01) and `docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md` (D45).\n\nSay, in plain British English with no em dash:\n- who it is for, and a `harness.yaml` example with `commands`, `command` and `working-folder`;\n- that each command is one command line, run without a shell, so that `&&` or a pipe is refused;\n- what happens for a command that is not declared, and where it is reported (the done screen of `init`, `hscaffold doctor`);\n- what it does not do: no skeleton, no convention test, no hook on an edited file;\n- how the proposals for `adopt` are found, in which order, with their file and line, and that nothing is written: `hscaffold adopt` itself comes with a later ticket;\n- a Mermaid diagram of the path from the entry to the commands.\n\nWrite only what the code does.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/generic` prints nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K18",
    "title": "README of the setup module",
    "agent": "doc-writer",
    "depends_on": [
      "K14"
    ],
    "files": [
      "src/hscaffold/module/setup/README.md",
      "src/hscaffold/module/setup/.graphify/"
    ],
    "brief": "Update the README of `src/hscaffold/module/setup/` for what this ticket changed there, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/setup` (`docs/harness/rules/tkt-29.md`, the `readme` skill). Sources: the code of `generation/pack/set.py`, `generation/generation.py` and `wizard/step/language/language.py` below that folder, and `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06).\n\nSay that `PackSet` gives each pack its `languages` entry, that `PackSet.lacks` lists the commands that are not declared, that the done screen shows them as skipped with what replaces them, and that the wizard lists a pack that takes its commands from its entry after the others. Another ticket also changes this file: only add or edit the lines these points need, and keep the rest as it is.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` prints nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K19",
    "title": "README of the lifecycle module",
    "agent": "doc-writer",
    "depends_on": [
      "K15"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/module/lifecycle/.graphify/"
    ],
    "brief": "Update the README of `src/hscaffold/module/lifecycle/` for the doctor lines that name the commands a language pack lacks, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/lifecycle` (`docs/harness/rules/tkt-29.md`, the `readme` skill). Sources: the code of `doctor/doctor.py` below that folder, `docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md` (REQ-T02-06) and `docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md` (REQ-T05-07).\n\nSay where the lines come from, that a lack is a warning that keeps the exit code, and that `commands` given to a pack that takes none is a failure with its fix. Another ticket also changes this file: only add or edit the lines these points need, and keep the rest as it is.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` prints nothing.",
    "interface": "",
    "wave": 8
  }
]
```

</details>
