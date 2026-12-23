# 🎫 T7.03: Rules of the linter and formatter configuration

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F2-03](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md)
- [language pack interface](../../technical/interfaces/language-pack.md#operations)
- [🗃️ E-F2-01](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md)
- [🗃️ E-F2-02](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)
- [📌 REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)
- [📏 BR-F2-02 Every extracted rule cites its source file and line](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- [📏 BR-F2-04 A rule with no enforcer is listed as unenforced](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)
- [📏 BR-F2-05 The same rule from several sources is one rule with all its sources](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [📌 REQ-T02-02 Python pack: uv, ruff, mypy, pytest](../../specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md)
- [📌 REQ-T02-03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)
<!-- /ticket:specs -->

## 📑 Summary

T7.03 plans the linter step of `hscaffold adopt` (UC-F2-03): each language pack reads its tools' configuration files, and the engine turns every enforcing setting into an ExtractedRule (E-F2-01) with a RuleSource (E-F2-02) that cites the file and line. Files that are found but cannot be read are listed as not read.

**Waves**
- **Wave 1, tests (K01 to K05):**
  - K01: the pack models.
  - K02: the adoption linter models.
  - K03: the Python pack readers.
  - K04: the TypeScript pack readers.
  - K05: the engine's linter module.
- **Wave 2, models:**
  - K06 changes `PackSetting`: `command` becomes optional, and it gains the optional fields `key` and `tool`. It also adds `SELanguagePackSettingsUnsupportedError`, a subclass of `SELanguagePackSettingsUnreadableError`.
  - K07 adds `UnreadFile`, `UnreadFileReason` and `LinterOutcome` under `model/module/adoption/linter/`.
- **Wave 3, packs:**
  - K08 adds the Python readers in `extension/pack/python/linter/`: ruff, mypy and `.editorconfig`. `pytest.ini` is a pattern with no reader, so it shows the "found, not read" path.
  - K09 adds `TypeScriptLinter` in `extension/pack/typescript/linter/` and updates the existing ESLint, Prettier and `tsconfig` readers: they set the setting's key and tool, show a flagged secret as its key name, and skip path-only `tsconfig` options.
- **Wave 4, engine (K10):** `module/adoption/linter/` holds `SettingRule`, `SettingMerge` (BR-F2-05), `LinterExtraction`, `LinterView` and `LinterStep` (stage `LINTER`). The step needs no change to the engine when a pack adds a reader (REQ-T02-01).
- **Wave 5, READMEs:** K11 updates the adoption READMEs and K12 the Python and TypeScript pack READMEs.

**Outside this plan**
- Seven of the files the plan changes were not in this checkout: the T7.01 interface in planner-facts.md was cut short and its code is missing from `feature/tickets`. I took their content from `/home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T7.01`, which may differ from `origin/develop`:
  - `src/hscaffold/model/module/adoption/README.md` and its `.graphify/` folder (both K11)
  - `src/hscaffold/extension/pack/python/linter/` and `src/hscaffold/extension/pack/python/python.py` (K08)
  - `tests/extension/pack/python/test_other_operations.py` (K03)
  - `tests/module/adoption/` (K05)
  - `src/hscaffold/module/adoption/README.md` (K11)
- The plan avoids every file another ticket holds, including `pack.py` (T5.11), `app.yaml` and the `docs/technical/` pages (T9.09). It also leaves T7.01's step registry and `AdoptState` unchanged, so it does not clash with T7.02, T7.04 and T7.05: since #415 the registry finds each step in its own folder.
- The relayed request ("Yes") answers the coordinator's question about claiming T7.02 to T7.06 for your account. It was not addressed to me, and nothing in this plan acts on it.

## 🧐 Assumptions

- The roadmap row names UC-F2-03 and REQ-T02-01 only; BR-F2-02, BR-F2-04 and BR-F2-05 are taken from the "Business rules" of UC-F2-03, and the merge itself of BR-F2-05 is left to the review ticket where the use case does not require it here.
- The treatment of `per-file-ignores` as a rule exception, and the "tool not installed" mark on an enforcer, are Proposed in UC-F2-03; the ticket takes them as written there, to be confirmed by the owner.
- The roadmap lists readers for the Python and TypeScript packs only; `pytest` settings named in UC-F2-03 for the Python pack are read only if the pack's reader supports them.
- Several packs in one repository wait for Q7; each pack reads the folders it owns, with the "(Proposed)" answer.
- T7.01 is taken as merged, since the ticket graph names the sprint before this one for its prerequisites.
- The relayed request "Yes" answers the coordinator's question about claiming T7.02 to T7.06. It is not addressed to the planner, and the plan does nothing for it (TKT-19).
- T7.01 is taken as merged (TICKET.md). Its interface was cut short in planner-facts.md and its code is not in this checkout of feature/tickets, so the names pinned here (ExtractedRule, RuleSource, SecretText, AdoptStep, AdoptStage.LINTER, AdoptState, LanguageFinding, ScanStep) were read from /home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T7.01. The plan assumes they match origin/develop.
- The linter step is not registered by hand: since #415 the registry finds it in `hscaffold.module.adoption.linter.step.step`, so T7.01's registry and flow tests, which give their steps explicitly, do not change, and T7.03 shares no file with T7.02, T7.04 and T7.05. The acceptance tests run ScanStep then LinterStep directly, and the default flow of `hscaffold adopt` runs it after the scan.
- The files found and not read go in LinterOutcome, on LinterStep.outcome, and are printed by LinterView. AdoptState gets no new field, so the T7.01 model shared with T7.02, T7.04 and T7.05 stays unchanged. T7.07's report can take them from the step's outcome.
- I-T02-01 fixes read_settings as returning List[PackSetting] and raising an error for a file it cannot parse. Packs report a file that matches their patterns but has no reader with SELanguagePackSettingsUnsupportedError. It is a subclass of SELanguagePackSettingsUnreadableError, so the pack.py contract (held by T5.11) stays true and the engine still names no tool (REQ-T02-01).
- PackSetting gains optional key and tool fields, and its command becomes optional. A setting with no command, such as an .editorconfig max_line_length, gives a rule with no enforcer, which is listed as unenforced (BR-F2-04) unless it is merged with an enforced source.
- Acceptance 6 needs .editorconfig to be read. With REQ-T02-01, the Python pack reads it (max_line_length in a section covering *.py files). Rules are merged when their language and statement are the same: ruff line-length and .editorconfig max_line_length both say "Lines are at most N characters."
- BR-F2-05 is applied within the linter step only (SettingMerge), because acceptance 6 requires it. Merging across steps and marking conflicts are left to the review (T7.06), as TICKET.md says.
- pytest settings are not read (TICKET.md assumption 3). pytest.ini is listed among the Python pack's patterns with no reader, so it is listed as found and not read.
- The "tool not installed" mark (Proposed in UC-F2-03) is added to the enforcer when the first word of the setting's command is not found by shutil.which. Nothing is run.
- A per-file-ignores entry (Proposed in UC-F2-03) gives no rule of its own. Attaching it as an exception on the rule it relaxes needs a field E-F2-01 does not define, so it is not done. Counting the ignored files in the report belongs to T7.07.
- A token in a configuration value is shown as its key name by the packs' readers (REQ-T08-03 via UC-F2-03 error flow 4). The engine also replaces any statement or error cause that SecretText flags with a neutral sentence and never logs a statement or a value.
- Several packs in one repository follow Q7's Proposed answer: each pack reads only the configuration files the scan matched in the folders it recognised.
- The TypeScript readers stay in extension/pack/typescript/settings/. The new extension/pack/typescript/linter/ holds TypeScriptLinter (patterns, dispatch and no-reader refusal) rather than moving working files. The tsconfig options that tune paths only give no rule (UC-F2-03 step 6).
- Container READMEs (src/hscaffold/module/README.md, src/hscaffold/model/README.md, src/hscaffold/extension/pack/README.md) and docs/technical/ (held by T9.09) are left out. The run redraws the container ones.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05) | 5 of 5 |
| 2 | [K06](#k06), [K07](#k07) | 2 of 2 |
| 3 | [K08](#k08), [K09](#k09) | 2 of 2 |
| 4 | [K10](#k10), [K12](#k12) | 2 of 2 |
| 5 | [K11](#k11) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the pack setting model and the unsupported-file error | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests of the unread file and linter outcome models | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K03](#k03) Tests of the Python pack's linter configuration readers | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K04](#k04) Tests of the TypeScript pack's linter configuration reading | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Tests of the engine's linter step of adopt | 🧪 test-writer | none | [K10](#k10) |
| 2 | [K06](#k06) Pack setting key, tool and optional command; unsupported-file error | 🐍 implementer | [K01](#k01) | [K08](#k08), [K09](#k09), [K10](#k10) |
| 2 | [K07](#k07) Unread file and linter outcome models | 🐍 implementer | [K02](#k02) | [K10](#k10), [K11](#k11) |
| 3 | [K08](#k08) Python pack readers of ruff, mypy and .editorconfig | 🐍 implementer | [K03](#k03), [K06](#k06) | [K10](#k10), [K12](#k12) |
| 3 | [K09](#k09) TypeScript pack linter: patterns, no-reader refusal, keys and secrets | 🐍 implementer | [K04](#k04), [K06](#k06) | [K10](#k10), [K12](#k12) |
| 4 | [K10](#k10) The linter step of adopt: rules, merge, extraction, view and step | 🐍 implementer | [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09) | [K11](#k11) |
| 4 | [K12](#k12) READMEs of the Python and TypeScript packs | 📝 doc-writer | [K08](#k08), [K09](#k09) | none |
| 5 | [K11](#k11) READMEs of the adoption module and its models | 📝 doc-writer | [K07](#k07), [K10](#k10) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the pack setting model and the unsupported-file error"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the unread file and linter outcome models"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the Python pack's linter configuration readers"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the TypeScript pack's linter configuration reading"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the engine's linter step of adopt"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K06["K06 · 🐍 implementer<br/>Pack setting key, tool and optional command; unsupported-file error"]:::implementer
    K07["K07 · 🐍 implementer<br/>Unread file and linter outcome models"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Python pack readers of ruff, mypy and .editorconfig"]:::implementer
    K09["K09 · 🐍 implementer<br/>TypeScript pack linter: patterns, no-reader refusal, keys and secrets"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The linter step of adopt: rules, merge, extraction, view and step"]:::implementer
    K12["K12 · 📝 doc-writer<br/>READMEs of the Python and TypeScript packs"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K11["K11 · 📝 doc-writer<br/>READMEs of the adoption module and its models"]:::doc_writer
  end
  K01 --> K06
  K02 --> K07
  K03 --> K08
  K06 --> K08
  K04 --> K09
  K06 --> K09
  K05 --> K10
  K06 --> K10
  K07 --> K10
  K08 --> K10
  K09 --> K10
  K08 --> K12
  K09 --> K12
  K07 --> K11
  K10 --> K11
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the pack setting model and the unsupported-file error

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/pack/settings/test_setting.py`
- `tests/model/extension/pack/exception/test_language_pack_errors.py`

**Done when:** `uv run ruff check` and `uv run ruff format --check` pass on both files, and `uv run pytest tests/model/extension/pack/settings/test_setting.py tests/model/extension/pack/exception/test_language_pack_errors.py -n 2` fails only on what K06 has not written yet (the key and tool fields, the optional command, SELanguagePackSettingsUnsupportedError).

**Brief:**

Write the tests, before the code, of two changes to the language-pack models that T7.03 needs so that a pack can say what a setting is and that a file it found has no reader.

Specifications: UC-F2-03 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), and the language pack page docs/technical/interfaces/language-pack.md.

1. tests/model/extension/pack/settings/test_setting.py (existing TestPackSetting): keep the six model tests of AGENT.md "Tests" (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip) and extend them for the interface below. command is now optional (None kept, meaning no command enforces the setting). The new key and tool fields are optional, stripped and refuse empty strings or non-strings with SEPackSettingInvalidKey and SEPackSettingInvalidTool. Use pytest.mark.parametrize for the bad values.
2. tests/model/extension/pack/exception/test_language_pack_errors.py (existing): add tests that SELanguagePackSettingsUnsupportedError is a SELanguagePackSettingsUnreadableError and a SELanguagePackError, keeps pack_id, cause and action, and is exported by hscaffold.model.extension.pack.exception in a sorted __all__.

Follow AGENT.md "Tests": one Test&lt;Subject> class per file, sentence names, the specific exception, no mocks, no __init__.py. Run the tests one file at a time.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.settings.setting (changed, D37 Pydantic model):
class PackSetting(BaseModel)
  model_config = ConfigDict(extra="forbid", frozen=True)  (unchanged)
  LINE_MIN: ClassVar[int] = 1
  statement: str  required, stripped, non-empty; else SEPackSettingInvalidStatement
  file: str  required, relative POSIX path of one file (RelativePath().is_relative(value, allow_root=False)), stripped; else SEPackSettingInvalidFile
  line: int  required, int >= LINE_MIN, bool refused; else SEPackSettingInvalidLine
  command: Optional[str] = None  CHANGED from required: None stays None; else a non-empty string, stripped; else SEPackSettingInvalidCommand. None means no command enforces the setting (an .editorconfig value).
  key: Optional[str] = None  NEW: the key path of the setting ("tool.ruff.line-length", "compilerOptions.strict"); None stays None; else a non-empty string, stripped; else SEPackSettingInvalidKey
  tool: Optional[str] = None  NEW: the tool whose setting it is ("ruff", "mypy", "editorconfig", "eslint", "prettier", "tsc"); None stays None; else a non-empty string, stripped; else SEPackSettingInvalidTool
  validators: validate_statement, validate_file, validate_line, validate_command, validate_key, validate_tool, each @field_validator(&lt;field>, mode="before"), no @classmethod.

Module hscaffold.model.extension.pack.settings.exception (pack_setting_exceptions.py, re-exported by __init__.py in a sorted __all__):
  SEInvalidPackSettingException(SEInvalidModelException)  existing base, first in the file
  SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidKey (new), SEPackSettingInvalidLine, SEPackSettingInvalidStatement, SEPackSettingInvalidTool (new): each subclasses SEInvalidPackSettingException, sorted by name, raised as Exc(cause: str, action: str).

Module hscaffold.model.extension.pack.exception (language_pack_errors.py, re-exported by __init__.py in a sorted __all__):
  class SELanguagePackSettingsUnsupportedError(SELanguagePackSettingsUnreadableError): raised when a configuration file matches a name pattern of the pack and none of its readers reads it. Constructor inherited from SELanguagePackError: (pack_id: str, cause: str, action: str); attributes pack_id, cause, action. Declared right after SELanguagePackSettingsUnreadableError.
  __all__ = ["SELanguagePackCommandsRefusedError", "SELanguagePackError", "SELanguagePackSettingsUnreadableError", "SELanguagePackSettingsUnsupportedError", "SELanguagePackTargetOutsideError", "SELanguagePackToolchainUnknownError"]

### <a id="k02"></a>K02: Tests of the unread file and linter outcome models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/linter/file/test_file.py`
- `tests/model/module/adoption/linter/file/test_enums.py`
- `tests/model/module/adoption/linter/outcome/test_outcome.py`

**Done when:** `uv run ruff check` and `uv run ruff format --check` pass on the three files, and `uv run pytest tests/model/module/adoption/linter -n 2` fails only because K07's modules do not exist yet.

**Brief:**

Write the tests, before the code, of the models that hold what the linter step of adopt found: the configuration files found and not read, and the outcome of the step (rules and unread files).

Specifications: UC-F2-03 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md), alternative flow 2 and error flows 1, 2 and 4. BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md). E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md).

- tests/model/module/adoption/linter/file/test_enums.py: one TestEnums class checking the members and kebab-case values of UnreadFileReason.
- tests/model/module/adoption/linter/file/test_file.py: TestUnreadFile with the six model tests of AGENT.md "Tests" (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Cover a path that is absolute or holds ".." (SEUnreadFileInvalidPath), an empty read-by, an unknown reason, and an empty message or a message holding a token such as "ghp_" followed by 36 letters and digits (SEUnreadFileInvalidMessage). Also check that keys are read and written in kebab-case ("read-by").
- tests/model/module/adoption/linter/outcome/test_outcome.py: TestLinterOutcome with the six model tests. The defaults are empty lists, None becomes [], and a non-list raises SELinterOutcomeInvalidRules or SELinterOutcomeInvalidUnread. Build ExtractedRule and RuleSource of T7.01 for the full construction.

Follow AGENT.md "Tests" (one Test&lt;Subject> class per file, sentence names, specific exceptions, no mocks, no __init__.py).

Interface (the tests and the code meet on it): Prerequisites (T7.01, never redefined): hscaffold.model.module.adoption.rule.rule.ExtractedRule; hscaffold.model.module.adoption.rule.source.source.RuleSource; hscaffold.model.module.adoption.rule.secret.secret.SecretText with holds_secret(self, text: str) -> bool; hscaffold.model.extension.pack.relative.path.path.RelativePath with is_relative(value, allow_root: bool) -> bool.

Module hscaffold.model.module.adoption.linter.file.enums:
  @unique class UnreadFileReason(StrEnum): NO_READER = "no-reader" (a pack's pattern matches the file and no reader of the pack reads it); UNPARSABLE = "unparsable" (a reader could not parse the file).

Module hscaffold.model.module.adoption.linter.file.file:
  class UnreadFile(BaseModel): a configuration file found and not read (UC-F2-03).
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)
    path: str  required; relative POSIX path of one file (RelativePath().is_relative(value, allow_root=False)), stripped; else SEUnreadFileInvalidPath
    read_by: str  required (key "read-by"); the id of the pack that found the file; non-empty, stripped; else SEUnreadFileInvalidReadBy
    reason: UnreadFileReason  required; the enum or its value (stripped); else SEUnreadFileInvalidReason
    message: str  required; the pack's cause, naming the file and, for UNPARSABLE, the line; non-empty, stripped, and SecretText().holds_secret(text) must be False; else SEUnreadFileInvalidMessage
    validators: validate_path, validate_read_by, validate_reason, validate_message, each @field_validator(&lt;field>, mode="before"), no @classmethod.

Module hscaffold.model.module.adoption.linter.file.exception (unread_file_exceptions.py; __init__.py re-exports in a sorted __all__):
  SEInvalidUnreadFileException(SEInvalidModelException) first, then SEUnreadFileInvalidMessage, SEUnreadFileInvalidPath, SEUnreadFileInvalidReadBy, SEUnreadFileInvalidReason, each subclassing it; raised as Exc(cause: str, action: str).

Module hscaffold.model.module.adoption.linter.outcome.outcome:
  class LinterOutcome(BaseModel): what the linter step of adopt extracted.
    model_config = the same ConfigDict as UnreadFile
    rules: List[ExtractedRule] = []  None becomes []; anything but a list or tuple of ExtractedRule or dict raises SELinterOutcomeInvalidRules
    unread: List[UnreadFile] = []  None becomes []; anything but a list or tuple of UnreadFile or dict raises SELinterOutcomeInvalidUnread
    validators: validate_rules, validate_unread (mode="before").

Module hscaffold.model.module.adoption.linter.outcome.exception (linter_outcome_exceptions.py; __init__.py re-exports in a sorted __all__):
  SEInvalidLinterOutcomeException(SEInvalidModelException) first, then SELinterOutcomeInvalidRules, SELinterOutcomeInvalidUnread; raised as Exc(cause: str, action: str).

### <a id="k03"></a>K03: Tests of the Python pack's linter configuration readers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/python/linter/test_linter.py`
- `tests/extension/pack/python/linter/ruff/test_ruff.py`
- `tests/extension/pack/python/linter/mypy/test_mypy.py`
- `tests/extension/pack/python/linter/editorconfig/test_editorconfig.py`
- `tests/extension/pack/python/linter/source/test_source.py`
- `tests/extension/pack/python/test_other_operations.py`

**Done when:** `uv run ruff check` and `uv run ruff format --check` pass on the six files, and `uv run pytest tests/extension/pack/python -n 2` fails only on what K08 and K06 have not written yet.

**Brief:**

Write the tests, before the code, of the Python pack's reading of its tools' configuration files: ruff, mypy and .editorconfig. pytest.ini is a known pattern with no reader yet.

Specifications:
- UC-F2-03, main flow steps 1-6, alternative flows 1-3 and error flows 1, 2 and 4: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md
- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md
- BR-F2-05: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md
- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md
- REQ-T02-02: docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md
- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md
- docs/technical/interfaces/language-pack.md

Write the cases in files under tmp_path:
- A pyproject.toml whose [tool.ruff] sets line-length = 120 and whose [tool.ruff.lint] selects ["E", "F", "I"]. It gives "Lines are at most 120 characters." and one "Ruff rule family X is enforced." per code, each with the line of its key, the key path, tool "ruff" and command "uv run ruff check". This is acceptance 1.
- The same through ruff.toml.
- [tool.mypy] strict = true in pyproject.toml, and [mypy] strict = True in mypy.ini and setup.cfg. Each gives "Python code passes mypy in strict mode." with its line and tool "mypy". This is acceptance 2, Python side.
- An .editorconfig whose [*.py] section sets max_line_length = 120. It gives "Lines are at most 120 characters." with command None and tool "editorconfig". This is acceptance 6, pack side.
- per-file-ignores, exclude and cache-dir give no setting. A pyproject.toml with only [project] gives [].
- A pyproject.toml with a TOML syntax error on line 3 raises SELanguagePackSettingsUnreadableError whose cause names the file and line 3. This is acceptance 4, pack side.
- pytest.ini raises SELanguagePackSettingsUnsupportedError. This is acceptance 3, pack side.
- vite.config.ts or another name no pattern matches gives [].
- A select code or a value holding a token ("ghp_" followed by 36 letters and digits) never appears in any statement, key, cause or log record (caplog). The reader shows the key name instead. This is acceptance 5, pack side.
- The files are never changed.

The KeyLines tests cover bare, quoted and dotted keys, TOML tables, INI sections and the top level.

Also update tests/extension/pack/python/test_other_operations.py:
- test_config_files_give_nothing becomes: config_files gives PythonLinter.PATTERNS in order.
- The two read_settings tests become: a missing pyproject.toml raises SELanguagePackSettingsUnreadableError, and the [tool.ruff] line-length file gives the line-length setting and stays unchanged.

AGENT.md "Tests" applies: one Test&lt;Subject> class per file, sentence names, no mocks, no __init__.py. Keep at most five Python files per folder; tests/extension/pack/python/ already holds five, so every new file goes in linter/.

Interface (the tests and the code meet on it): Prerequisites (K06): PackSetting(statement: str, file: str, line: int, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None) of hscaffold.model.extension.pack.settings.setting. SELanguagePackSettingsUnreadableError and its subclass SELanguagePackSettingsUnsupportedError from hscaffold.model.extension.pack.exception, both built as (pack_id: str, cause: str, action: str) with attributes pack_id, cause, action. Prerequisite (T7.01): SecretText of hscaffold.model.module.adoption.rule.secret.secret, holds_secret(self, text: str) -> bool.

Module hscaffold.extension.pack.python.linter.reader:
  class PythonSettingReader(ABC)
    PACK_ID: ClassVar[str] = "python"
    __init__(self, logger: Optional[Logger] = None) -> None
    _name(self, file: Path) -> str  the POSIX path of a relative file, the base name of an absolute one
    _lines(self, file: Path) -> List[str]  UTF-8 with a byte-order mark accepted; raises SELanguagePackSettingsUnreadableError (line 1) when the file cannot be read or decoded
    _unreadable(self, file: Path, line: int) -> SELanguagePackSettingsUnreadableError  cause f"The file {name} cannot be parsed at line {line}.", never a value of the file
    _shown(self, key: str, value: str) -> str  the value, or the key when SecretText().holds_secret(value)
    accepts(self, name: str) -> bool  abstract
    settings_of(self, file: Path) -> List[PackSetting]  abstract; raises SELanguagePackSettingsUnreadableError

Module hscaffold.extension.pack.python.linter.source.source:
  class KeyLines
    __init__(self, lines: Sequence[str], logger: Optional[Logger] = None) -> None
    line_of(self, section: str, key: str) -> int  the 1-based line of key (bare, quoted or dotted) under the TOML table or INI section named section ("" for the top level); 1 when not found

Module hscaffold.extension.pack.python.linter.ruff.ruff:
  class RuffSettingReader(PythonSettingReader)
    COMMAND: ClassVar[str] = "uv run ruff check"
    NAMES: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "ruff.toml", ".ruff.toml")
    accepts(self, name: str) -> bool  name in NAMES
    settings_of(self, file: Path) -> List[PackSetting]  reads [tool.ruff] of pyproject.toml, or the top level of ruff.toml and .ruff.toml, with tomllib. A TOML syntax error raises SELanguagePackSettingsUnreadableError naming the file and the line of the error. Gives at least:
      line-length = N: statement "Lines are at most N characters.", key "tool.ruff.line-length" in pyproject.toml or "line-length" in ruff.toml, tool "ruff", command COMMAND, the line of the key
      each code of select and extend-select (under lint or the legacy top level): statement "Ruff rule family {CODE} is enforced." with CODE through _shown, key as written ("tool.ruff.lint.select"), tool "ruff", command COMMAND, the line of the key
      never a setting for per-file-ignores, exclude, extend-exclude, include, src, cache-dir or namespace-packages; a pyproject.toml without [tool.ruff] gives []

Module hscaffold.extension.pack.python.linter.mypy.mypy:
  class MypySettingReader(PythonSettingReader)
    COMMAND: ClassVar[str] = "uv run mypy"
    NAMES: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "mypy.ini", ".mypy.ini", "setup.cfg")
    accepts(self, name: str) -> bool  name in NAMES
    settings_of(self, file: Path) -> List[PackSetting]  reads [tool.mypy] of pyproject.toml (tomllib) or the [mypy] section of the INI files (configparser). strict = true gives statement "Python code passes mypy in strict mode.", key "tool.mypy.strict" or "mypy.strict", tool "mypy", command COMMAND and the line of the key. Other boolean checks set to true may give "Mypy option {key} is on.". Never per-module sections ([mypy-*], [[tool.mypy.overrides]]), and never files, exclude, mypy_path, cache_dir or plugins. A syntax error raises SELanguagePackSettingsUnreadableError with the line.

Module hscaffold.extension.pack.python.linter.editorconfig.editorconfig:
  class EditorConfigSettingReader(PythonSettingReader)
    NAMES: ClassVar[Tuple[str, ...]] = (".editorconfig",)
    accepts(self, name: str) -> bool  name in NAMES
    settings_of(self, file: Path) -> List[PackSetting]  in a section whose glob covers Python files ("*", "*.py", "*.{py,pyi}"), max_line_length = N gives statement "Lines are at most N characters.", key "[&lt;section>].max_line_length", tool "editorconfig", command None and the line of the key

Module hscaffold.extension.pack.python.linter.linter:
  class PythonLinter
    PACK_ID: ClassVar[str] = "python"
    PATTERNS: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "ruff.toml", ".ruff.toml", "mypy.ini", ".mypy.ini", "setup.cfg", ".editorconfig", "pytest.ini")
    __init__(self, logger: Optional[Logger] = None) -> None  readers: List[PythonSettingReader] = [RuffSettingReader(), MypySettingReader(), EditorConfigSettingReader()]
    config_files(self) -> List[str]  list(PATTERNS)
    read_settings(self, file: Path) -> List[PackSetting]  returns [] for a base name no pattern matches (fnmatch). Raises SELanguagePackSettingsUnsupportedError("python", f"The file {name} has no reader in the python pack.", &lt;action>) for a matched name no reader accepts (pytest.ini). Otherwise returns the settings of every accepting reader, in reader order (pyproject.toml: ruff then mypy). A parse error propagates as SELanguagePackSettingsUnreadableError.

Module hscaffold.extension.pack.python.python, class PythonPack(LanguagePack) (changed):
  linter: PythonLinter  an attribute set in __init__
  config_files(self) -> List[str]  self.linter.config_files()
  read_settings(self, file: Path) -> List[PackSetting]  self.linter.read_settings(file)

### <a id="k04"></a>K04: Tests of the TypeScript pack's linter configuration reading

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/typescript/linter/test_linter.py`
- `tests/extension/pack/typescript/typescript/test_description.py`
- `tests/extension/pack/typescript/typescript/test_operations.py`
- `tests/extension/pack/typescript/settings/test_eslint.py`
- `tests/extension/pack/typescript/settings/test_prettier.py`
- `tests/extension/pack/typescript/settings/test_tsconfig.py`

**Done when:** `uv run ruff check` and `uv run ruff format --check` pass on the six files, and `uv run pytest tests/extension/pack/typescript -n 2` fails only on what K09 and K06 have not written yet.

**Brief:**

Write the tests, before the code, of the TypeScript pack's linter reading for adopt. A new TypeScriptLinter holds the patterns and the readers, and refuses a matched file it has no reader for. The ESLint, Prettier and tsconfig readers now set key and tool, never show a secret, and skip path-only tsconfig options.

Specifications:
- UC-F2-03, main flow steps 1-6, alternative flow 2 and error flows 1, 2 and 4: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md
- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md
- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md
- REQ-T02-03: docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md
- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md
- docs/technical/interfaces/language-pack.md

What to test:
- tests/extension/pack/typescript/linter/test_linter.py, class TestTypeScriptLinter:
  - config_files is PATTERNS in order.
  - vite.config.ts gives [].
  - .eslintrc.js, .prettierrc.toml and prettier.config.js raise SELanguagePackSettingsUnsupportedError naming the file (acceptance 3, pack side).
  - tsconfig.json with compilerOptions.strict true gives "TypeScript compiles in strict mode." with its line, key "compilerOptions.strict" and tool "tsc" (acceptance 2, TypeScript side).
  - An invalid tsconfig.json raises SELanguagePackSettingsUnreadableError naming the line (acceptance 4).
- Update tests/extension/pack/typescript/typescript/test_description.py so the pinned CONFIG_FILES are the new PATTERNS.
- Update tests/extension/pack/typescript/typescript/test_operations.py only where read_settings now delegates to the linter; keep the vite test.
- In the three settings tests:
  - Every setting carries key and tool: "rules.&lt;rule>" and "eslint"; "&lt;option>" and "prettier"; "compilerOptions.&lt;option>" and "tsc".
  - A Prettier or tsconfig value holding a token ("ghp_" followed by 36 letters and digits) appears in no statement or log record; the key name is shown instead (acceptance 5, pack side).
  - outDir, rootDir, baseUrl, paths, declarationDir, tsBuildInfoFile, typeRoots and plugins give no setting (UC-F2-03 step 6).
  - Change any assertion on the old strict statement.

AGENT.md "Tests" applies: one Test&lt;Subject> class per file, sentence names, no mocks, no __init__.py.

Interface (the tests and the code meet on it): Prerequisites (K06): PackSetting(statement: str, file: str, line: int, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None) of hscaffold.model.extension.pack.settings.setting. SELanguagePackSettingsUnreadableError and its subclass SELanguagePackSettingsUnsupportedError from hscaffold.model.extension.pack.exception, built as (pack_id: str, cause: str, action: str). Prerequisite (T7.01): SecretText of hscaffold.model.module.adoption.rule.secret.secret, holds_secret(self, text: str) -> bool.

Module hscaffold.extension.pack.typescript.linter.linter:
  class TypeScriptLinter
    PACK_ID: ClassVar[str] = "typescript"
    PATTERNS: ClassVar[Tuple[str, ...]] = ("eslint.config.*", ".eslintrc", ".eslintrc.*", ".prettierrc", ".prettierrc.*", "prettier.config.*", "tsconfig.json", "tsconfig.*.json")
    __init__(self, logger: Optional[Logger] = None) -> None  readers: List[SettingReader] = [EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]
    config_files(self) -> List[str]  list(PATTERNS)
    read_settings(self, file: Path) -> List[PackSetting]  returns [] for a base name no pattern matches (vite.config.ts). Raises SELanguagePackSettingsUnsupportedError("typescript", f"The file {name} has no reader in the typescript pack.", &lt;action>) for a matched name no reader accepts (.eslintrc.js, .prettierrc.toml, prettier.config.js). Otherwise returns the settings of the first reader that accepts it; a parse error propagates as SELanguagePackSettingsUnreadableError.

Module hscaffold.extension.pack.typescript.typescript, class TypeScriptPack(LanguagePack) (changed):
  CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = TypeScriptLinter.PATTERNS
  linter: TypeScriptLinter  replaces the readers attribute
  config_files(self) -> List[str]  self.linter.config_files()
  read_settings(self, file: Path) -> List[PackSetting]  self.linter.read_settings(file)

Module hscaffold.extension.pack.typescript.settings.reader, class SettingReader(ABC) (changed): adds _shown(self, key: str, value: str) -> str, which returns the value, or the key when SecretText().holds_secret(value).

Readers (changed). Every PackSetting now carries key and tool, and no statement holds a value that SecretText flags; such a value is shown as its key:
  hscaffold.extension.pack.typescript.settings.eslint.EslintSettingReader: key "rules.&lt;rule>", tool "eslint", statement "ESLint rule {rule} is set to {severity}." with the rule name through _shown, command "pnpm run lint".
  hscaffold.extension.pack.typescript.settings.prettier.PrettierSettingReader: key "&lt;option>", tool "prettier", statement "Prettier option {key} is {value}." with value = _shown(key, json.dumps(value)).
  hscaffold.extension.pack.typescript.settings.tsconfig.TsconfigSettingReader: key "compilerOptions.&lt;option>", tool "tsc". strict: true gives "TypeScript compiles in strict mode."; other options give "TypeScript compiler option {key} is {value}." with value through _shown. outDir, rootDir, baseUrl, paths, declarationDir, tsBuildInfoFile, typeRoots and plugins give no setting.

### <a id="k05"></a>K05: Tests of the engine's linter step of adopt

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/linter/rule/test_rule.py`
- `tests/module/adoption/linter/merge/test_merge.py`
- `tests/module/adoption/linter/extraction/test_extraction.py`
- `tests/module/adoption/linter/extraction/test_secret.py`
- `tests/module/adoption/linter/extraction/stand_in_pack.py`
- `tests/module/adoption/linter/view/test_view.py`
- `tests/module/adoption/linter/step/test_step.py`
- `tests/module/adoption/linter/step/test_acceptance.py`

**Done when:** `uv run ruff check` and `uv run ruff format --check` pass on the eight files, and `uv run pytest tests/module/adoption/linter -n 2` fails only because K10's modules (and the K06 to K09 changes) do not exist yet.

**Brief:**

Write the tests, before the code, of src/hscaffold/module/adoption/linter/. This is the step of adopt that asks each language pack found by the scan to read its configuration files. It turns every setting into an extracted rule that cites its file and line, merges the same rule from several sources, and lists the files found and not read.

Specifications:
- UC-F2-03, all flows and acceptance criteria: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md
- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md
- BR-F2-04: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md
- BR-F2-05: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md
- E-F2-01: docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md
- E-F2-02: docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md
- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md

What each file tests:
- rule/test_rule.py, TestSettingRule:
  - Source kind linter-config, the scan's path (never setting.file), line_start, setting=key, read_by and tool.
  - Origin linter, status extracted, language.
  - The enforcer text from ENFORCER_FORMAT, and enforced.
  - A setting with command None gives no enforcer and enforced False (BR-F2-04).
  - The " (tool not installed)" mark when the injected which returns None. Pass a plain function for which, never a mock.
  - A statement holding a token is replaced by HIDDEN_FORMAT and the token is in no log record.
- merge/test_merge.py, TestSettingMerge: two rules with the same language and statement become one with both sources and both enforcers; different statements or languages stay apart; order is kept; nothing is duplicated (BR-F2-05).
- extraction/stand_in_pack.py: a LanguagePack subclass for a made-up tool (pattern "newtool.toml"). It reads one setting per line and raises SELanguagePackSettingsUnsupportedError or SELanguagePackSettingsUnreadableError for chosen names, which proves acceptance 7: a reader added by a pack gives rules with no change to the engine.
- extraction/test_extraction.py, TestLinterExtraction:
  - Rules with ids from first_number ("AR-05"...).
  - An unsupported file becomes UnreadFile no-reader and gives no rule (acceptance 3).
  - An unparsable file becomes UnreadFile unparsable, its message naming the file and line, while the other files are still read (acceptance 4).
  - Same-statement settings of two files are merged.
  - Unread files are logged at WARNING.
- extraction/test_secret.py, TestSecret: a setting whose statement, or an error whose cause, holds a token leaves it in no rule, no UnreadFile, no console output and no log record (acceptance 5).
- view/test_view.py, TestLinterView: RULES_LINE with the count and one UNREAD_LINE per unread file, printed to a TerminalConsole on a test probe. Look at T7.01's tests/module/adoption/scan/view/ and tests/module/lifecycle/tty.py for the probe.
- step/test_step.py, TestLinterStep:
  - STAGE is AdoptStage.LINTER.
  - With state.scan None the step changes nothing and logs a WARNING.
  - The step appends its rules after the rules already in the state, numbering on from their highest AR- id.
  - The step sets outcome.
  - Build the state with AdoptState(root=tmp_path, scan=ScanResult(...)) and Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]), as T7.01's tests/module/adoption/scan/step/test_step.py does.
- step/test_acceptance.py, TestAcceptance: run ScanStep then LinterStep with asyncio.run on sample projects with the real Python and TypeScript packs:
  - pyproject.toml enabling ruff families (acceptance 1);
  - mypy strict plus tsconfig strict, giving two rules with their own file, line and language (acceptance 2);
  - pytest.ini, listed as not read (acceptance 3);
  - a broken pyproject.toml beside a tsconfig.json that is still read (acceptance 4);
  - the same line length in pyproject.toml and .editorconfig, giving one rule with both sources (acceptance 6).

AGENT.md "Tests" applies:
- One Test&lt;Subject> class per file; a helper class in its own file.
- Coroutines run through asyncio.run, never an async test.
- No unittest.mock, no __init__.py.
- At most five Python files per folder.

Interface (the tests and the code meet on it): Prerequisites (T7.01, never redefined):
- hscaffold.module.adoption.step.step.AdoptStep(AsyncRunnable): __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None); attributes STAGE, state, console, registry, exit_code; abstract async perform(self) -> None.
- AdoptStage.LINTER of hscaffold.model.module.adoption.step.enums.
- AdoptState(root: Path, scan: Optional[ScanResult] = None, rules: List[ExtractedRule] = []) of hscaffold.model.module.adoption.state.state, with validate_assignment.
- ScanResult of hscaffold.model.module.adoption.scan.result.result, with languages: List[LanguageFinding].
- LanguageFinding(id, name, folders, package_manager, config_files: List[str]) of hscaffold.model.module.adoption.scan.language.language.
- ExtractedRule (id matches AR-\d{2,}, statement, origin, status, sources, enforcers, enforced, language) of hscaffold.model.module.adoption.rule.rule.
- ExtractedRuleOrigin.LINTER and ExtractedRuleStatus.EXTRACTED of hscaffold.model.module.adoption.rule.enums.
- RuleSource(kind, path, line_start, line_end, setting, excerpt, read_by, tool) of hscaffold.model.module.adoption.rule.source.source, and RuleSourceKind.LINTER_CONFIG of its enums.
- SecretText().holds_secret(text: str) -> bool of hscaffold.model.module.adoption.rule.secret.secret.
- ScanStep of hscaffold.module.adoption.scan.step.step.
- Registry.get(RegistryKind.LANGUAGE_PACK, name) -> type of hscaffold.extension.registry.registry.
- LanguagePack of hscaffold.extension.pack.pack, with config_files() -> List[str] and read_settings(file: Path) -> List[PackSetting].
- TerminalConsole of hscaffold.core.terminal.output.console.console.

Prerequisites (K06): PackSetting(statement, file, line, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None). SELanguagePackSettingsUnreadableError and SELanguagePackSettingsUnsupportedError (its subclass) from hscaffold.model.extension.pack.exception, built as (pack_id, cause, action), with attributes cause and action.

Prerequisites (K07): UnreadFile(path: str, read_by: str, reason: UnreadFileReason, message: str) of hscaffold.model.module.adoption.linter.file.file; UnreadFileReason.NO_READER ("no-reader") and UNPARSABLE ("unparsable") of hscaffold.model.module.adoption.linter.file.enums; LinterOutcome(rules: List[ExtractedRule] = [], unread: List[UnreadFile] = []) of hscaffold.model.module.adoption.linter.outcome.outcome.

Module hscaffold.module.adoption.linter.rule.rule:
  class SettingRule
    ENFORCER_FORMAT: ClassVar[str] = "{path} line {line}: {command}"
    NOT_INSTALLED: ClassVar[str] = " (tool not installed)"
    HIDDEN_FORMAT: ClassVar[str] = "The setting on line {line} of {path} holds a value that is not shown."
    __init__(self, which: Optional[Callable[[str], Optional[str]]] = None, logger: Optional[Logger] = None) -> None  which defaults to shutil.which
    to_rule(self, setting: PackSetting, path: str, pack_id: str, rule_id: str) -> ExtractedRule  builds:
      id rule_id
      statement: setting.statement, or HIDDEN_FORMAT.format(line=setting.line, path=path) when SecretText().holds_secret(setting.statement), logged at WARNING without the value
      origin ExtractedRuleOrigin.LINTER, status ExtractedRuleStatus.EXTRACTED, language pack_id
      sources: [RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path=path, line_start=setting.line, setting=setting.key unless it holds a secret, read_by=pack_id, tool=setting.tool)], where path is the scan's relative POSIX path, never setting.file
      enforcers: [] when setting.command is None; else [ENFORCER_FORMAT.format(path=path, line=setting.line, command=setting.command)], with NOT_INSTALLED appended when which(&lt;first word of the command>) is None
      enforced = bool(enforcers)

Module hscaffold.module.adoption.linter.merge.merge:
  class SettingMerge
    __init__(self, logger: Optional[Logger] = None) -> None
    merge(self, rules: Sequence[ExtractedRule]) -> List[ExtractedRule]  rules with the same (language, statement) become one rule: the first's id, statement, origin, status and language; the sources of all of them in order, duplicates dropped; their enforcers in order, duplicates dropped; enforced = bool(enforcers). The order of first appearance is kept (BR-F2-05).

Module hscaffold.module.adoption.linter.extraction.extraction:
  class LinterExtraction
    RULE_ID_FORMAT: ClassVar[str] = "AR-{number:02d}"
    HIDDEN_MESSAGE: ClassVar[str] = "The file {path} could not be read."
    __init__(self, root: Path, rule: Optional[SettingRule] = None, merge: Optional[SettingMerge] = None, logger: Optional[Logger] = None) -> None
    extract(self, packs: Sequence[Tuple[LanguageFinding, LanguagePack]], first_number: int = 1) -> LinterOutcome  works as follows:
      For each (finding, pack) in order and each path of finding.config_files, calls pack.read_settings(root / path).
      SELanguagePackSettingsUnsupportedError gives UnreadFile(path=path, read_by=finding.id, reason=UnreadFileReason.NO_READER, message=error.cause), logged at WARNING.
      SELanguagePackSettingsUnreadableError gives UnreadFile(..., reason=UnreadFileReason.UNPARSABLE, message=error.cause), logged at WARNING.
      A cause that SecretText flags becomes HIDDEN_MESSAGE.format(path=path). The other files are still read.
      Each setting becomes a rule through rule.to_rule(setting, path, finding.id, &lt;provisional id>). The rules then go through merge.merge and are renumbered with RULE_ID_FORMAT from first_number in order.
      No log line holds a statement or a setting value.

Module hscaffold.module.adoption.linter.view.view:
  class LinterView
    RULES_LINE: ClassVar[str] = "Read {count} rules from the linter and formatter configuration."
    UNREAD_LINE: ClassVar[str] = "{path}: found, not read by {read_by}. {message}"
    __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    display(self, outcome: LinterOutcome) -> None  console.text(RULES_LINE.format(count=...)), then console.line(LineKind.WARNING, UNREAD_LINE.format(...)) per unread file (LineKind as T7.01's ScanView uses it)

Module hscaffold.module.adoption.linter.step.step:
  class LinterStep(AdoptStep)
    STAGE: ClassVar[AdoptStage] = AdoptStage.LINTER
    __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    outcome: LinterOutcome  LinterOutcome() until the run
    async perform(self) -> None  works as follows:
      With state.scan None: logs a WARNING and changes nothing.
      Otherwise it builds each pack of state.scan.languages with registry.get(RegistryKind.LANGUAGE_PACK, finding.id)(), and sets first_number = 1 + the highest number of the AR- ids already in state.rules (1 when there are none).
      It then sets self.outcome = LinterExtraction(state.root).extract(pairs, first_number) and state.rules = [*state.rules, *outcome.rules], calls LinterView(console).display(outcome), and logs the counts at INFO.
    Nothing registers it: AdoptStepRegistry finds it in this module, hscaffold.module.adoption.linter.step.step (#415).

### <a id="k06"></a>K06: Pack setting key, tool and optional command; unsupported-file error

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K08](#k08), [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/pack/settings/setting.py`
- `src/hscaffold/model/extension/pack/settings/exception/__init__.py`
- `src/hscaffold/model/extension/pack/settings/exception/pack_setting_exceptions.py`
- `src/hscaffold/model/extension/pack/exception/__init__.py`
- `src/hscaffold/model/extension/pack/exception/language_pack_errors.py`

**Done when:** `uv run pytest tests/model/extension/pack -n 2` and `uv run pytest tests/extension/pack -n 2` pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` plus `uv run mypy` are clean on the changed files.

**Brief:**

Change the language-pack models so that a pack can tell the engine what a setting is and that a file it found has no reader. K01 wrote the tests.

1. PackSetting:
   - command becomes Optional[str] = None. None stays None and means no command enforces the setting, as with an .editorconfig value (BR-F2-04).
   - Add key: Optional[str] = None (the key path of the setting) and tool: Optional[str] = None (the tool whose setting it is).
   - Each new field gets Field(description=...), a validate_&lt;field> @field_validator(mode="before") with no @classmethod, and its own exception: SEPackSettingInvalidKey and SEPackSettingInvalidTool, in pack_setting_exceptions.py sorted by name after the base and re-exported in the sorted __all__.
   - Update the class docstring Attributes.
2. Add SELanguagePackSettingsUnsupportedError(SELanguagePackSettingsUnreadableError) to language_pack_errors.py, right after its parent, with a docstring. Re-export it in the sorted __all__ of hscaffold.model.extension.pack.exception.

Do not touch src/hscaffold/extension/pack/pack.py: T5.11 holds it. The subclass keeps its read_settings contract true.

Specifications:
- UC-F2-03: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md
- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md
- BR-F2-04: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md
- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md
- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md

Follow AGENT.md: models never log, Google docstrings, the message rules of the exception-and-log-messages skill, and no union with |.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.pack.settings.setting (changed, D37 Pydantic model):
class PackSetting(BaseModel)
  model_config = ConfigDict(extra="forbid", frozen=True)  (unchanged)
  LINE_MIN: ClassVar[int] = 1
  statement: str  required, stripped, non-empty; else SEPackSettingInvalidStatement
  file: str  required, relative POSIX path of one file (RelativePath().is_relative(value, allow_root=False)), stripped; else SEPackSettingInvalidFile
  line: int  required, int >= LINE_MIN, bool refused; else SEPackSettingInvalidLine
  command: Optional[str] = None  CHANGED from required: None stays None; else a non-empty string, stripped; else SEPackSettingInvalidCommand. None means no command enforces the setting (an .editorconfig value).
  key: Optional[str] = None  NEW: the key path of the setting ("tool.ruff.line-length", "compilerOptions.strict"); None stays None; else a non-empty string, stripped; else SEPackSettingInvalidKey
  tool: Optional[str] = None  NEW: the tool whose setting it is ("ruff", "mypy", "editorconfig", "eslint", "prettier", "tsc"); None stays None; else a non-empty string, stripped; else SEPackSettingInvalidTool
  validators: validate_statement, validate_file, validate_line, validate_command, validate_key, validate_tool, each @field_validator(&lt;field>, mode="before"), no @classmethod.

Module hscaffold.model.extension.pack.settings.exception (pack_setting_exceptions.py, re-exported by __init__.py in a sorted __all__):
  SEInvalidPackSettingException(SEInvalidModelException)  existing base, first in the file
  SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidKey (new), SEPackSettingInvalidLine, SEPackSettingInvalidStatement, SEPackSettingInvalidTool (new): each subclasses SEInvalidPackSettingException, sorted by name, raised as Exc(cause: str, action: str).

Module hscaffold.model.extension.pack.exception (language_pack_errors.py, re-exported by __init__.py in a sorted __all__):
  class SELanguagePackSettingsUnsupportedError(SELanguagePackSettingsUnreadableError): raised when a configuration file matches a name pattern of the pack and none of its readers reads it. Constructor inherited from SELanguagePackError: (pack_id: str, cause: str, action: str); attributes pack_id, cause, action. Declared right after SELanguagePackSettingsUnreadableError.
  __all__ = ["SELanguagePackCommandsRefusedError", "SELanguagePackError", "SELanguagePackSettingsUnreadableError", "SELanguagePackSettingsUnsupportedError", "SELanguagePackTargetOutsideError", "SELanguagePackToolchainUnknownError"]

### <a id="k07"></a>K07: Unread file and linter outcome models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/linter/__init__.py`
- `src/hscaffold/model/module/adoption/linter/file/__init__.py`
- `src/hscaffold/model/module/adoption/linter/file/enums.py`
- `src/hscaffold/model/module/adoption/linter/file/file.py`
- `src/hscaffold/model/module/adoption/linter/file/exception/__init__.py`
- `src/hscaffold/model/module/adoption/linter/file/exception/unread_file_exceptions.py`
- `src/hscaffold/model/module/adoption/linter/outcome/__init__.py`
- `src/hscaffold/model/module/adoption/linter/outcome/outcome.py`
- `src/hscaffold/model/module/adoption/linter/outcome/exception/__init__.py`
- `src/hscaffold/model/module/adoption/linter/outcome/exception/linter_outcome_exceptions.py`

**Done when:** `uv run pytest tests/model/module/adoption/linter -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check` plus `uv run mypy` are clean on the new files.

**Brief:**

Write the models of the linter step of adopt under src/hscaffold/model/module/adoption/linter/. They are what K02's tests pin: UnreadFileReason, UnreadFile, LinterOutcome and their exceptions.

Specifications:
- UC-F2-03, alternative flow 2 ("found, not read") and error flows 1, 2 and 4 (no secret): docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md
- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md
- E-F2-01: docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md

Follow AGENT.md "Pydantic models", "Exceptions" and the D37/D38 rules of its first section:
- Field descriptions; validate_&lt;field> validators with mode="before" and no @classmethod.
- kebab-case keys through the alias generator, as T7.01's ExtractedRule does.
- Imports only from hscaffold.model and hscaffold.core.exception; no logging.
- One class per file; the enum in enums.py with @unique and Attributes.
- Exceptions grouped in &lt;model>_exceptions.py, base first, the others sorted, re-exported in a sorted __all__.

The model/module/adoption/ package comes from T7.01 (rule/, scan/, state/, step/). Reuse its RelativePath and SecretText, never redefine them. Do not change AdoptState.

Interface (the tests and the code meet on it): Prerequisites (T7.01, never redefined): hscaffold.model.module.adoption.rule.rule.ExtractedRule; hscaffold.model.module.adoption.rule.source.source.RuleSource; hscaffold.model.module.adoption.rule.secret.secret.SecretText with holds_secret(self, text: str) -> bool; hscaffold.model.extension.pack.relative.path.path.RelativePath with is_relative(value, allow_root: bool) -> bool.

Module hscaffold.model.module.adoption.linter.file.enums:
  @unique class UnreadFileReason(StrEnum): NO_READER = "no-reader" (a pack's pattern matches the file and no reader of the pack reads it); UNPARSABLE = "unparsable" (a reader could not parse the file).

Module hscaffold.model.module.adoption.linter.file.file:
  class UnreadFile(BaseModel): a configuration file found and not read (UC-F2-03).
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)
    path: str  required; relative POSIX path of one file (RelativePath().is_relative(value, allow_root=False)), stripped; else SEUnreadFileInvalidPath
    read_by: str  required (key "read-by"); the id of the pack that found the file; non-empty, stripped; else SEUnreadFileInvalidReadBy
    reason: UnreadFileReason  required; the enum or its value (stripped); else SEUnreadFileInvalidReason
    message: str  required; the pack's cause, naming the file and, for UNPARSABLE, the line; non-empty, stripped, and SecretText().holds_secret(text) must be False; else SEUnreadFileInvalidMessage
    validators: validate_path, validate_read_by, validate_reason, validate_message, each @field_validator(&lt;field>, mode="before"), no @classmethod.

Module hscaffold.model.module.adoption.linter.file.exception (unread_file_exceptions.py; __init__.py re-exports in a sorted __all__):
  SEInvalidUnreadFileException(SEInvalidModelException) first, then SEUnreadFileInvalidMessage, SEUnreadFileInvalidPath, SEUnreadFileInvalidReadBy, SEUnreadFileInvalidReason, each subclassing it; raised as Exc(cause: str, action: str).

Module hscaffold.model.module.adoption.linter.outcome.outcome:
  class LinterOutcome(BaseModel): what the linter step of adopt extracted.
    model_config = the same ConfigDict as UnreadFile
    rules: List[ExtractedRule] = []  None becomes []; anything but a list or tuple of ExtractedRule or dict raises SELinterOutcomeInvalidRules
    unread: List[UnreadFile] = []  None becomes []; anything but a list or tuple of UnreadFile or dict raises SELinterOutcomeInvalidUnread
    validators: validate_rules, validate_unread (mode="before").

Module hscaffold.model.module.adoption.linter.outcome.exception (linter_outcome_exceptions.py; __init__.py re-exports in a sorted __all__):
  SEInvalidLinterOutcomeException(SEInvalidModelException) first, then SELinterOutcomeInvalidRules, SELinterOutcomeInvalidUnread; raised as Exc(cause: str, action: str).

### <a id="k08"></a>K08: Python pack readers of ruff, mypy and .editorconfig

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K06](#k06) | [K10](#k10), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/python/python.py`
- `src/hscaffold/extension/pack/python/linter/__init__.py`
- `src/hscaffold/extension/pack/python/linter/linter.py`
- `src/hscaffold/extension/pack/python/linter/reader.py`
- `src/hscaffold/extension/pack/python/linter/source/__init__.py`
- `src/hscaffold/extension/pack/python/linter/source/source.py`
- `src/hscaffold/extension/pack/python/linter/ruff/__init__.py`
- `src/hscaffold/extension/pack/python/linter/ruff/ruff.py`
- `src/hscaffold/extension/pack/python/linter/mypy/__init__.py`
- `src/hscaffold/extension/pack/python/linter/mypy/mypy.py`
- `src/hscaffold/extension/pack/python/linter/editorconfig/__init__.py`
- `src/hscaffold/extension/pack/python/linter/editorconfig/editorconfig.py`

**Done when:** `uv run pytest tests/extension/pack/python -n 2` and `uv run pytest tests/contract -n 2` pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` plus `uv run mypy` are clean on the changed files.

**Brief:**

Give the Python pack its configuration_files and read_settings operations (I-T02-01). New readers in src/hscaffold/extension/pack/python/linter/ read ruff and mypy settings from pyproject.toml, ruff.toml, mypy.ini and setup.cfg, and line length from .editorconfig. Each setting keeps its line number. pytest.ini is a known pattern with no reader yet. K03 wrote the tests.

Specifications:
- UC-F2-03, main flow steps 1-6, alternative flows 1-3, error flows 1, 2 and 4, and "Parsers handle TOML, INI...": docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md
- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md
- BR-F2-05: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md
- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md
- REQ-T02-02: docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md
- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md
- docs/technical/interfaces/language-pack.md

Model the readers on the TypeScript pack's src/hscaffold/extension/pack/typescript/settings/reader.py. Use only the standard library: tomllib for TOML values and configparser for INI; .editorconfig may have keys before any section. Use KeyLines to find the 1-based line of each key.

TOML error lines: Python 3.11 to 3.13 put "(at line N, column M)" in the TOMLDecodeError message, and 3.14 adds lineno. Read the line from whichever is present, and never put a file value in a cause or a log.

A value holding a secret (SecretText of T7.01) is shown as its key name (REQ-T08-03 via UC-F2-03 error flow 4). Do not import another pack (pack-adapter-imports rule).

What else to follow:
- PythonPack keeps its other operations unchanged. Update the Notes of its docstring, which still says adoption settings come later.
- AGENT.md: one class per file, at most five Python files per folder, loggers stored by each class, lazy log arguments, ERROR logged just before each raise, Google docstrings, ClassVar constants, no module-level code.

Interface (the tests and the code meet on it): Prerequisites (K06): PackSetting(statement: str, file: str, line: int, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None) of hscaffold.model.extension.pack.settings.setting. SELanguagePackSettingsUnreadableError and its subclass SELanguagePackSettingsUnsupportedError from hscaffold.model.extension.pack.exception, both built as (pack_id: str, cause: str, action: str) with attributes pack_id, cause, action. Prerequisite (T7.01): SecretText of hscaffold.model.module.adoption.rule.secret.secret, holds_secret(self, text: str) -> bool.

Module hscaffold.extension.pack.python.linter.reader:
  class PythonSettingReader(ABC)
    PACK_ID: ClassVar[str] = "python"
    __init__(self, logger: Optional[Logger] = None) -> None
    _name(self, file: Path) -> str  the POSIX path of a relative file, the base name of an absolute one
    _lines(self, file: Path) -> List[str]  UTF-8 with a byte-order mark accepted; raises SELanguagePackSettingsUnreadableError (line 1) when the file cannot be read or decoded
    _unreadable(self, file: Path, line: int) -> SELanguagePackSettingsUnreadableError  cause f"The file {name} cannot be parsed at line {line}.", never a value of the file
    _shown(self, key: str, value: str) -> str  the value, or the key when SecretText().holds_secret(value)
    accepts(self, name: str) -> bool  abstract
    settings_of(self, file: Path) -> List[PackSetting]  abstract; raises SELanguagePackSettingsUnreadableError

Module hscaffold.extension.pack.python.linter.source.source:
  class KeyLines
    __init__(self, lines: Sequence[str], logger: Optional[Logger] = None) -> None
    line_of(self, section: str, key: str) -> int  the 1-based line of key (bare, quoted or dotted) under the TOML table or INI section named section ("" for the top level); 1 when not found

Module hscaffold.extension.pack.python.linter.ruff.ruff:
  class RuffSettingReader(PythonSettingReader)
    COMMAND: ClassVar[str] = "uv run ruff check"
    NAMES: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "ruff.toml", ".ruff.toml")
    accepts(self, name: str) -> bool  name in NAMES
    settings_of(self, file: Path) -> List[PackSetting]  reads [tool.ruff] of pyproject.toml, or the top level of ruff.toml and .ruff.toml, with tomllib. A TOML syntax error raises SELanguagePackSettingsUnreadableError naming the file and the line of the error. Gives at least:
      line-length = N: statement "Lines are at most N characters.", key "tool.ruff.line-length" in pyproject.toml or "line-length" in ruff.toml, tool "ruff", command COMMAND, the line of the key
      each code of select and extend-select (under lint or the legacy top level): statement "Ruff rule family {CODE} is enforced." with CODE through _shown, key as written ("tool.ruff.lint.select"), tool "ruff", command COMMAND, the line of the key
      never a setting for per-file-ignores, exclude, extend-exclude, include, src, cache-dir or namespace-packages; a pyproject.toml without [tool.ruff] gives []

Module hscaffold.extension.pack.python.linter.mypy.mypy:
  class MypySettingReader(PythonSettingReader)
    COMMAND: ClassVar[str] = "uv run mypy"
    NAMES: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "mypy.ini", ".mypy.ini", "setup.cfg")
    accepts(self, name: str) -> bool  name in NAMES
    settings_of(self, file: Path) -> List[PackSetting]  reads [tool.mypy] of pyproject.toml (tomllib) or the [mypy] section of the INI files (configparser). strict = true gives statement "Python code passes mypy in strict mode.", key "tool.mypy.strict" or "mypy.strict", tool "mypy", command COMMAND and the line of the key. Other boolean checks set to true may give "Mypy option {key} is on.". Never per-module sections ([mypy-*], [[tool.mypy.overrides]]), and never files, exclude, mypy_path, cache_dir or plugins. A syntax error raises SELanguagePackSettingsUnreadableError with the line.

Module hscaffold.extension.pack.python.linter.editorconfig.editorconfig:
  class EditorConfigSettingReader(PythonSettingReader)
    NAMES: ClassVar[Tuple[str, ...]] = (".editorconfig",)
    accepts(self, name: str) -> bool  name in NAMES
    settings_of(self, file: Path) -> List[PackSetting]  in a section whose glob covers Python files ("*", "*.py", "*.{py,pyi}"), max_line_length = N gives statement "Lines are at most N characters.", key "[&lt;section>].max_line_length", tool "editorconfig", command None and the line of the key

Module hscaffold.extension.pack.python.linter.linter:
  class PythonLinter
    PACK_ID: ClassVar[str] = "python"
    PATTERNS: ClassVar[Tuple[str, ...]] = ("pyproject.toml", "ruff.toml", ".ruff.toml", "mypy.ini", ".mypy.ini", "setup.cfg", ".editorconfig", "pytest.ini")
    __init__(self, logger: Optional[Logger] = None) -> None  readers: List[PythonSettingReader] = [RuffSettingReader(), MypySettingReader(), EditorConfigSettingReader()]
    config_files(self) -> List[str]  list(PATTERNS)
    read_settings(self, file: Path) -> List[PackSetting]  returns [] for a base name no pattern matches (fnmatch). Raises SELanguagePackSettingsUnsupportedError("python", f"The file {name} has no reader in the python pack.", &lt;action>) for a matched name no reader accepts (pytest.ini). Otherwise returns the settings of every accepting reader, in reader order (pyproject.toml: ruff then mypy). A parse error propagates as SELanguagePackSettingsUnreadableError.

Module hscaffold.extension.pack.python.python, class PythonPack(LanguagePack) (changed):
  linter: PythonLinter  an attribute set in __init__
  config_files(self) -> List[str]  self.linter.config_files()
  read_settings(self, file: Path) -> List[PackSetting]  self.linter.read_settings(file)

### <a id="k09"></a>K09: TypeScript pack linter: patterns, no-reader refusal, keys and secrets

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K06](#k06) | [K10](#k10), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/typescript/typescript.py`
- `src/hscaffold/extension/pack/typescript/linter/__init__.py`
- `src/hscaffold/extension/pack/typescript/linter/linter.py`
- `src/hscaffold/extension/pack/typescript/settings/reader.py`
- `src/hscaffold/extension/pack/typescript/settings/eslint.py`
- `src/hscaffold/extension/pack/typescript/settings/prettier.py`
- `src/hscaffold/extension/pack/typescript/settings/tsconfig.py`

**Done when:** `uv run pytest tests/extension/pack/typescript -n 2` and `uv run pytest tests/contract -n 2` pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` plus `uv run mypy` are clean on the changed files.

**Brief:**

Prepare the TypeScript pack's reading of its tools' configuration for adopt. K04 wrote the tests.

1. Add src/hscaffold/extension/pack/typescript/linter/linter.py with TypeScriptLinter. It holds the patterns, including ESLint and Prettier files no reader parses yet, and the three existing readers. It refuses a matched file no reader accepts with SELanguagePackSettingsUnsupportedError.
2. TypeScriptPack delegates config_files and read_settings to it. Its CONFIG_PATTERNS becomes TypeScriptLinter.PATTERNS, and the readers attribute is replaced by linter.
3. The ESLint, Prettier and tsconfig readers set key and tool on each PackSetting and show a value that SecretText flags as its key name, through a new SettingReader._shown.
4. tsconfig strict: true gives "TypeScript compiles in strict mode.", and path-only options give no setting (UC-F2-03 step 6).

Specifications:
- UC-F2-03: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md
- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md
- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md
- REQ-T02-03: docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md
- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md
- docs/technical/interfaces/language-pack.md

Do not import another pack. Never put a file value in a cause or a log.

AGENT.md applies: one class per file, loggers stored by each class, lazy log arguments, ERROR logged just before raise, Google docstrings, async after sync.

Interface (the tests and the code meet on it): Prerequisites (K06): PackSetting(statement: str, file: str, line: int, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None) of hscaffold.model.extension.pack.settings.setting. SELanguagePackSettingsUnreadableError and its subclass SELanguagePackSettingsUnsupportedError from hscaffold.model.extension.pack.exception, built as (pack_id: str, cause: str, action: str). Prerequisite (T7.01): SecretText of hscaffold.model.module.adoption.rule.secret.secret, holds_secret(self, text: str) -> bool.

Module hscaffold.extension.pack.typescript.linter.linter:
  class TypeScriptLinter
    PACK_ID: ClassVar[str] = "typescript"
    PATTERNS: ClassVar[Tuple[str, ...]] = ("eslint.config.*", ".eslintrc", ".eslintrc.*", ".prettierrc", ".prettierrc.*", "prettier.config.*", "tsconfig.json", "tsconfig.*.json")
    __init__(self, logger: Optional[Logger] = None) -> None  readers: List[SettingReader] = [EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]
    config_files(self) -> List[str]  list(PATTERNS)
    read_settings(self, file: Path) -> List[PackSetting]  returns [] for a base name no pattern matches (vite.config.ts). Raises SELanguagePackSettingsUnsupportedError("typescript", f"The file {name} has no reader in the typescript pack.", &lt;action>) for a matched name no reader accepts (.eslintrc.js, .prettierrc.toml, prettier.config.js). Otherwise returns the settings of the first reader that accepts it; a parse error propagates as SELanguagePackSettingsUnreadableError.

Module hscaffold.extension.pack.typescript.typescript, class TypeScriptPack(LanguagePack) (changed):
  CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = TypeScriptLinter.PATTERNS
  linter: TypeScriptLinter  replaces the readers attribute
  config_files(self) -> List[str]  self.linter.config_files()
  read_settings(self, file: Path) -> List[PackSetting]  self.linter.read_settings(file)

Module hscaffold.extension.pack.typescript.settings.reader, class SettingReader(ABC) (changed): adds _shown(self, key: str, value: str) -> str, which returns the value, or the key when SecretText().holds_secret(value).

Readers (changed). Every PackSetting now carries key and tool, and no statement holds a value that SecretText flags; such a value is shown as its key:
  hscaffold.extension.pack.typescript.settings.eslint.EslintSettingReader: key "rules.&lt;rule>", tool "eslint", statement "ESLint rule {rule} is set to {severity}." with the rule name through _shown, command "pnpm run lint".
  hscaffold.extension.pack.typescript.settings.prettier.PrettierSettingReader: key "&lt;option>", tool "prettier", statement "Prettier option {key} is {value}." with value = _shown(key, json.dumps(value)).
  hscaffold.extension.pack.typescript.settings.tsconfig.TsconfigSettingReader: key "compilerOptions.&lt;option>", tool "tsc". strict: true gives "TypeScript compiles in strict mode."; other options give "TypeScript compiler option {key} is {value}." with value through _shown. outDir, rootDir, baseUrl, paths, declarationDir, tsBuildInfoFile, typeRoots and plugins give no setting.

### <a id="k10"></a>K10: The linter step of adopt: rules, merge, extraction, view and step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/linter/__init__.py`
- `src/hscaffold/module/adoption/linter/rule/__init__.py`
- `src/hscaffold/module/adoption/linter/rule/rule.py`
- `src/hscaffold/module/adoption/linter/merge/__init__.py`
- `src/hscaffold/module/adoption/linter/merge/merge.py`
- `src/hscaffold/module/adoption/linter/extraction/__init__.py`
- `src/hscaffold/module/adoption/linter/extraction/extraction.py`
- `src/hscaffold/module/adoption/linter/view/__init__.py`
- `src/hscaffold/module/adoption/linter/view/view.py`
- `src/hscaffold/module/adoption/linter/step/__init__.py`
- `src/hscaffold/module/adoption/linter/step/step.py`

**Done when:** `uv run pytest tests/module/adoption tests/command/adoption -n 2` passes, including tests/module/adoption/linter/step/test_acceptance.py and T7.01's unchanged adoption tests. `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` plus `uv run mypy` are clean on src/hscaffold/module/adoption/linter.

**Brief:**

Write the engine's linter step of adopt in src/hscaffold/module/adoption/linter/:
- SettingRule turns one PackSetting into an ExtractedRule (E-F2-01) with its RuleSource (E-F2-02). The citation is the scan's relative path and the setting's line (BR-F2-02). The enforcer is the setting with its command; there is no enforcer when the command is None (BR-F2-04); a command whose program is missing gets the "tool not installed" mark.
- SettingMerge makes one rule of the same rule from several sources (BR-F2-05).
- LinterExtraction asks each found pack to read each configuration file the scan listed. It keeps the other files when one fails and lists the files found and not read. It lets no secret through to a rule, an UnreadFile or a log.
- LinterView prints the count and the unread files.
- LinterStep(AdoptStep) with STAGE AdoptStage.LINTER ties them to AdoptState.

K05 wrote the tests: unit tests plus step/test_acceptance.py, which runs the scan and this step on sample projects with the real packs of K08 and K09. Adding a reader to a pack must need no change here (REQ-T02-01), so no pack or tool name is written in this module.

Specifications:
- UC-F2-03: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md
- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md
- BR-F2-04: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md
- BR-F2-05: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md
- E-F2-01: docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md
- E-F2-02: docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md
- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md
- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md

Layers (D54): module may use engine, extension, core and model.

Do not change src/hscaffold/module/adoption/step/registry/registry.py, tests/module/adoption/step/registry/test_registry.py, tests/module/adoption/flow/test_flow.py or AdoptState: the registry finds each stage's step in `hscaffold.module.adoption.<stage>.step.step` (#415), and T7.01's registry and flow tests give their steps explicitly. The default flow of `hscaffold adopt` now runs this step after the scan, so tests/command/adoption must keep passing.

AGENT.md applies:
- LinterStep is an AsyncRunnable built through T7.01's step factory in src/, and directly in tests.
- One class per file; loggers stored by each class; lazy log arguments; WARNING for each unread file; ERROR just before each raise.
- Never log a statement or a value.
- Google docstrings; async methods after sync ones.

Interface (the tests and the code meet on it): Prerequisites (T7.01, never redefined):
- hscaffold.module.adoption.step.step.AdoptStep(AsyncRunnable): __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None); attributes STAGE, state, console, registry, exit_code; abstract async perform(self) -> None.
- AdoptStage.LINTER of hscaffold.model.module.adoption.step.enums.
- AdoptState(root: Path, scan: Optional[ScanResult] = None, rules: List[ExtractedRule] = []) of hscaffold.model.module.adoption.state.state, with validate_assignment.
- ScanResult of hscaffold.model.module.adoption.scan.result.result, with languages: List[LanguageFinding].
- LanguageFinding(id, name, folders, package_manager, config_files: List[str]) of hscaffold.model.module.adoption.scan.language.language.
- ExtractedRule (id matches AR-\d{2,}, statement, origin, status, sources, enforcers, enforced, language) of hscaffold.model.module.adoption.rule.rule.
- ExtractedRuleOrigin.LINTER and ExtractedRuleStatus.EXTRACTED of hscaffold.model.module.adoption.rule.enums.
- RuleSource(kind, path, line_start, line_end, setting, excerpt, read_by, tool) of hscaffold.model.module.adoption.rule.source.source, and RuleSourceKind.LINTER_CONFIG of its enums.
- SecretText().holds_secret(text: str) -> bool of hscaffold.model.module.adoption.rule.secret.secret.
- ScanStep of hscaffold.module.adoption.scan.step.step.
- Registry.get(RegistryKind.LANGUAGE_PACK, name) -> type of hscaffold.extension.registry.registry.
- LanguagePack of hscaffold.extension.pack.pack, with config_files() -> List[str] and read_settings(file: Path) -> List[PackSetting].
- TerminalConsole of hscaffold.core.terminal.output.console.console.

Prerequisites (K06): PackSetting(statement, file, line, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None). SELanguagePackSettingsUnreadableError and SELanguagePackSettingsUnsupportedError (its subclass) from hscaffold.model.extension.pack.exception, built as (pack_id, cause, action), with attributes cause and action.

Prerequisites (K07): UnreadFile(path: str, read_by: str, reason: UnreadFileReason, message: str) of hscaffold.model.module.adoption.linter.file.file; UnreadFileReason.NO_READER ("no-reader") and UNPARSABLE ("unparsable") of hscaffold.model.module.adoption.linter.file.enums; LinterOutcome(rules: List[ExtractedRule] = [], unread: List[UnreadFile] = []) of hscaffold.model.module.adoption.linter.outcome.outcome.

Module hscaffold.module.adoption.linter.rule.rule:
  class SettingRule
    ENFORCER_FORMAT: ClassVar[str] = "{path} line {line}: {command}"
    NOT_INSTALLED: ClassVar[str] = " (tool not installed)"
    HIDDEN_FORMAT: ClassVar[str] = "The setting on line {line} of {path} holds a value that is not shown."
    __init__(self, which: Optional[Callable[[str], Optional[str]]] = None, logger: Optional[Logger] = None) -> None  which defaults to shutil.which
    to_rule(self, setting: PackSetting, path: str, pack_id: str, rule_id: str) -> ExtractedRule  builds:
      id rule_id
      statement: setting.statement, or HIDDEN_FORMAT.format(line=setting.line, path=path) when SecretText().holds_secret(setting.statement), logged at WARNING without the value
      origin ExtractedRuleOrigin.LINTER, status ExtractedRuleStatus.EXTRACTED, language pack_id
      sources: [RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path=path, line_start=setting.line, setting=setting.key unless it holds a secret, read_by=pack_id, tool=setting.tool)], where path is the scan's relative POSIX path, never setting.file
      enforcers: [] when setting.command is None; else [ENFORCER_FORMAT.format(path=path, line=setting.line, command=setting.command)], with NOT_INSTALLED appended when which(&lt;first word of the command>) is None
      enforced = bool(enforcers)

Module hscaffold.module.adoption.linter.merge.merge:
  class SettingMerge
    __init__(self, logger: Optional[Logger] = None) -> None
    merge(self, rules: Sequence[ExtractedRule]) -> List[ExtractedRule]  rules with the same (language, statement) become one rule: the first's id, statement, origin, status and language; the sources of all of them in order, duplicates dropped; their enforcers in order, duplicates dropped; enforced = bool(enforcers). The order of first appearance is kept (BR-F2-05).

Module hscaffold.module.adoption.linter.extraction.extraction:
  class LinterExtraction
    RULE_ID_FORMAT: ClassVar[str] = "AR-{number:02d}"
    HIDDEN_MESSAGE: ClassVar[str] = "The file {path} could not be read."
    __init__(self, root: Path, rule: Optional[SettingRule] = None, merge: Optional[SettingMerge] = None, logger: Optional[Logger] = None) -> None
    extract(self, packs: Sequence[Tuple[LanguageFinding, LanguagePack]], first_number: int = 1) -> LinterOutcome  works as follows:
      For each (finding, pack) in order and each path of finding.config_files, calls pack.read_settings(root / path).
      SELanguagePackSettingsUnsupportedError gives UnreadFile(path=path, read_by=finding.id, reason=UnreadFileReason.NO_READER, message=error.cause), logged at WARNING.
      SELanguagePackSettingsUnreadableError gives UnreadFile(..., reason=UnreadFileReason.UNPARSABLE, message=error.cause), logged at WARNING.
      A cause that SecretText flags becomes HIDDEN_MESSAGE.format(path=path). The other files are still read.
      Each setting becomes a rule through rule.to_rule(setting, path, finding.id, &lt;provisional id>). The rules then go through merge.merge and are renumbered with RULE_ID_FORMAT from first_number in order.
      No log line holds a statement or a setting value.

Module hscaffold.module.adoption.linter.view.view:
  class LinterView
    RULES_LINE: ClassVar[str] = "Read {count} rules from the linter and formatter configuration."
    UNREAD_LINE: ClassVar[str] = "{path}: found, not read by {read_by}. {message}"
    __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    display(self, outcome: LinterOutcome) -> None  console.text(RULES_LINE.format(count=...)), then console.line(LineKind.WARNING, UNREAD_LINE.format(...)) per unread file (LineKind as T7.01's ScanView uses it)

Module hscaffold.module.adoption.linter.step.step:
  class LinterStep(AdoptStep)
    STAGE: ClassVar[AdoptStage] = AdoptStage.LINTER
    __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    outcome: LinterOutcome  LinterOutcome() until the run
    async perform(self) -> None  works as follows:
      With state.scan None: logs a WARNING and changes nothing.
      Otherwise it builds each pack of state.scan.languages with registry.get(RegistryKind.LANGUAGE_PACK, finding.id)(), and sets first_number = 1 + the highest number of the AR- ids already in state.rules (1 when there are none).
      It then sets self.outcome = LinterExtraction(state.root).extract(pairs, first_number) and state.rules = [*state.rules, *outcome.rules], calls LinterView(console).display(outcome), and logs the counts at INFO.
    Nothing registers it: AdoptStepRegistry finds it in this module, hscaffold.module.adoption.linter.step.step (#415).

### <a id="k12"></a>K12: READMEs of the Python and TypeScript packs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K08](#k08), [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/python/README.md`
- `src/hscaffold/extension/pack/python/.graphify/`
- `src/hscaffold/extension/pack/typescript/README.md`
- `src/hscaffold/extension/pack/typescript/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/typescript` print nothing.

**Brief:**

Update the READMEs of src/hscaffold/extension/pack/python/ and src/hscaffold/extension/pack/typescript/ for their new linter reading, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md).

Python pack: the linter/ package. PythonLinter holds the patterns and refuses pytest.ini, which has no reader yet. Its readers are ruff (pyproject.toml, ruff.toml), mypy (pyproject.toml, mypy.ini, setup.cfg) and .editorconfig (line length, no command). KeyLines finds the line of each key.

TypeScript pack: TypeScriptLinter, the widened patterns, the refusal of ESLint and Prettier files no reader parses, the key and tool of each setting, secrets shown as key names, and the path-only tsconfig options that give no rule.

For both packs:
- Write how read_settings feeds the linter step of adopt.
- State that a reader for a new tool needs no change to the engine (REQ-T02-01).
- Update the operations table, the Mermaid diagram and the Structure tree.
- Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

Link these, as relative links from the README:
- UC-F2-03: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md
- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md
- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md
- REQ-T02-02: docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md
- REQ-T02-03: docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md
- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md

British English, no em dashes. Do not edit the container README src/hscaffold/extension/pack/README.md or docs/technical/interfaces/language-pack.md: T9.09 holds the latter.

### <a id="k11"></a>K11: READMEs of the adoption module and its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K07](#k07), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/README.md`
- `src/hscaffold/module/adoption/.graphify/`
- `src/hscaffold/model/module/adoption/README.md`
- `src/hscaffold/model/module/adoption/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` print nothing.

**Brief:**

Update the READMEs of src/hscaffold/module/adoption/ and src/hscaffold/model/module/adoption/ for what T7.03 built, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md).

What to cover:
- The linter step (module/adoption/linter/: SettingRule, SettingMerge, LinterExtraction, LinterView, LinterStep at stage linter).
- Its models (model/module/adoption/linter/: UnreadFile, UnreadFileReason, LinterOutcome).
- How a rule cites its file and line (BR-F2-02), when it is listed as unenforced (BR-F2-04), and how the same rule from several sources becomes one (BR-F2-05).
- How a file found and not read is listed.
- How a secret is kept out of rules and logs.
- That a pack adds a reader with no change to the engine (REQ-T02-01).
- That the default flow of adopt finds the step in linter/step/step.py and runs it after the scan, with no registration.

Update the roadmap table's T7.03 row, the Mermaid flow, the prose of how it works and the Structure tree. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

Link these, as relative links from the README:
- UC-F2-03: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md
- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md
- BR-F2-04: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md
- BR-F2-05: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md
- E-F2-01: docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md
- E-F2-02: docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md
- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md

British English, no em dashes. Do not edit the container READMEs above these folders (src/hscaffold/module/README.md, src/hscaffold/model/README.md) or the docs/technical/ pages: T9.09 holds the latter.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the pack setting model and the unsupported-file error",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/pack/settings/test_setting.py",
      "tests/model/extension/pack/exception/test_language_pack_errors.py"
    ],
    "brief": "Write the tests, before the code, of two changes to the language-pack models that T7.03 needs so that a pack can say what a setting is and that a file it found has no reader.\n\nSpecifications: UC-F2-03 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md), BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), BR-F2-04 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), and the language pack page docs/technical/interfaces/language-pack.md.\n\n1. tests/model/extension/pack/settings/test_setting.py (existing TestPackSetting): keep the six model tests of AGENT.md \"Tests\" (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip) and extend them for the interface below. command is now optional (None kept, meaning no command enforces the setting). The new key and tool fields are optional, stripped and refuse empty strings or non-strings with SEPackSettingInvalidKey and SEPackSettingInvalidTool. Use pytest.mark.parametrize for the bad values.\n2. tests/model/extension/pack/exception/test_language_pack_errors.py (existing): add tests that SELanguagePackSettingsUnsupportedError is a SELanguagePackSettingsUnreadableError and a SELanguagePackError, keeps pack_id, cause and action, and is exported by hscaffold.model.extension.pack.exception in a sorted __all__.\n\nFollow AGENT.md \"Tests\": one Test<Subject> class per file, sentence names, the specific exception, no mocks, no __init__.py. Run the tests one file at a time.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.settings.setting (changed, D37 Pydantic model):\nclass PackSetting(BaseModel)\n  model_config = ConfigDict(extra=\"forbid\", frozen=True)  (unchanged)\n  LINE_MIN: ClassVar[int] = 1\n  statement: str  required, stripped, non-empty; else SEPackSettingInvalidStatement\n  file: str  required, relative POSIX path of one file (RelativePath().is_relative(value, allow_root=False)), stripped; else SEPackSettingInvalidFile\n  line: int  required, int >= LINE_MIN, bool refused; else SEPackSettingInvalidLine\n  command: Optional[str] = None  CHANGED from required: None stays None; else a non-empty string, stripped; else SEPackSettingInvalidCommand. None means no command enforces the setting (an .editorconfig value).\n  key: Optional[str] = None  NEW: the key path of the setting (\"tool.ruff.line-length\", \"compilerOptions.strict\"); None stays None; else a non-empty string, stripped; else SEPackSettingInvalidKey\n  tool: Optional[str] = None  NEW: the tool whose setting it is (\"ruff\", \"mypy\", \"editorconfig\", \"eslint\", \"prettier\", \"tsc\"); None stays None; else a non-empty string, stripped; else SEPackSettingInvalidTool\n  validators: validate_statement, validate_file, validate_line, validate_command, validate_key, validate_tool, each @field_validator(<field>, mode=\"before\"), no @classmethod.\n\nModule hscaffold.model.extension.pack.settings.exception (pack_setting_exceptions.py, re-exported by __init__.py in a sorted __all__):\n  SEInvalidPackSettingException(SEInvalidModelException)  existing base, first in the file\n  SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidKey (new), SEPackSettingInvalidLine, SEPackSettingInvalidStatement, SEPackSettingInvalidTool (new): each subclasses SEInvalidPackSettingException, sorted by name, raised as Exc(cause: str, action: str).\n\nModule hscaffold.model.extension.pack.exception (language_pack_errors.py, re-exported by __init__.py in a sorted __all__):\n  class SELanguagePackSettingsUnsupportedError(SELanguagePackSettingsUnreadableError): raised when a configuration file matches a name pattern of the pack and none of its readers reads it. Constructor inherited from SELanguagePackError: (pack_id: str, cause: str, action: str); attributes pack_id, cause, action. Declared right after SELanguagePackSettingsUnreadableError.\n  __all__ = [\"SELanguagePackCommandsRefusedError\", \"SELanguagePackError\", \"SELanguagePackSettingsUnreadableError\", \"SELanguagePackSettingsUnsupportedError\", \"SELanguagePackTargetOutsideError\", \"SELanguagePackToolchainUnknownError\"]",
    "done_when": "`uv run ruff check` and `uv run ruff format --check` pass on both files, and `uv run pytest tests/model/extension/pack/settings/test_setting.py tests/model/extension/pack/exception/test_language_pack_errors.py -n 2` fails only on what K06 has not written yet (the key and tool fields, the optional command, SELanguagePackSettingsUnsupportedError).",
    "interface": "Module hscaffold.model.extension.pack.settings.setting (changed, D37 Pydantic model):\nclass PackSetting(BaseModel)\n  model_config = ConfigDict(extra=\"forbid\", frozen=True)  (unchanged)\n  LINE_MIN: ClassVar[int] = 1\n  statement: str  required, stripped, non-empty; else SEPackSettingInvalidStatement\n  file: str  required, relative POSIX path of one file (RelativePath().is_relative(value, allow_root=False)), stripped; else SEPackSettingInvalidFile\n  line: int  required, int >= LINE_MIN, bool refused; else SEPackSettingInvalidLine\n  command: Optional[str] = None  CHANGED from required: None stays None; else a non-empty string, stripped; else SEPackSettingInvalidCommand. None means no command enforces the setting (an .editorconfig value).\n  key: Optional[str] = None  NEW: the key path of the setting (\"tool.ruff.line-length\", \"compilerOptions.strict\"); None stays None; else a non-empty string, stripped; else SEPackSettingInvalidKey\n  tool: Optional[str] = None  NEW: the tool whose setting it is (\"ruff\", \"mypy\", \"editorconfig\", \"eslint\", \"prettier\", \"tsc\"); None stays None; else a non-empty string, stripped; else SEPackSettingInvalidTool\n  validators: validate_statement, validate_file, validate_line, validate_command, validate_key, validate_tool, each @field_validator(<field>, mode=\"before\"), no @classmethod.\n\nModule hscaffold.model.extension.pack.settings.exception (pack_setting_exceptions.py, re-exported by __init__.py in a sorted __all__):\n  SEInvalidPackSettingException(SEInvalidModelException)  existing base, first in the file\n  SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidKey (new), SEPackSettingInvalidLine, SEPackSettingInvalidStatement, SEPackSettingInvalidTool (new): each subclasses SEInvalidPackSettingException, sorted by name, raised as Exc(cause: str, action: str).\n\nModule hscaffold.model.extension.pack.exception (language_pack_errors.py, re-exported by __init__.py in a sorted __all__):\n  class SELanguagePackSettingsUnsupportedError(SELanguagePackSettingsUnreadableError): raised when a configuration file matches a name pattern of the pack and none of its readers reads it. Constructor inherited from SELanguagePackError: (pack_id: str, cause: str, action: str); attributes pack_id, cause, action. Declared right after SELanguagePackSettingsUnreadableError.\n  __all__ = [\"SELanguagePackCommandsRefusedError\", \"SELanguagePackError\", \"SELanguagePackSettingsUnreadableError\", \"SELanguagePackSettingsUnsupportedError\", \"SELanguagePackTargetOutsideError\", \"SELanguagePackToolchainUnknownError\"]",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the unread file and linter outcome models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/linter/file/test_file.py",
      "tests/model/module/adoption/linter/file/test_enums.py",
      "tests/model/module/adoption/linter/outcome/test_outcome.py"
    ],
    "brief": "Write the tests, before the code, of the models that hold what the linter step of adopt found: the configuration files found and not read, and the outcome of the step (rules and unread files).\n\nSpecifications: UC-F2-03 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md), alternative flow 2 and error flows 1, 2 and 4. BR-F2-02 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md). E-F2-01 (docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md).\n\n- tests/model/module/adoption/linter/file/test_enums.py: one TestEnums class checking the members and kebab-case values of UnreadFileReason.\n- tests/model/module/adoption/linter/file/test_file.py: TestUnreadFile with the six model tests of AGENT.md \"Tests\" (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Cover a path that is absolute or holds \"..\" (SEUnreadFileInvalidPath), an empty read-by, an unknown reason, and an empty message or a message holding a token such as \"ghp_\" followed by 36 letters and digits (SEUnreadFileInvalidMessage). Also check that keys are read and written in kebab-case (\"read-by\").\n- tests/model/module/adoption/linter/outcome/test_outcome.py: TestLinterOutcome with the six model tests. The defaults are empty lists, None becomes [], and a non-list raises SELinterOutcomeInvalidRules or SELinterOutcomeInvalidUnread. Build ExtractedRule and RuleSource of T7.01 for the full construction.\n\nFollow AGENT.md \"Tests\" (one Test<Subject> class per file, sentence names, specific exceptions, no mocks, no __init__.py).\n\nInterface (the tests and the code meet on it): Prerequisites (T7.01, never redefined): hscaffold.model.module.adoption.rule.rule.ExtractedRule; hscaffold.model.module.adoption.rule.source.source.RuleSource; hscaffold.model.module.adoption.rule.secret.secret.SecretText with holds_secret(self, text: str) -> bool; hscaffold.model.extension.pack.relative.path.path.RelativePath with is_relative(value, allow_root: bool) -> bool.\n\nModule hscaffold.model.module.adoption.linter.file.enums:\n  @unique class UnreadFileReason(StrEnum): NO_READER = \"no-reader\" (a pack's pattern matches the file and no reader of the pack reads it); UNPARSABLE = \"unparsable\" (a reader could not parse the file).\n\nModule hscaffold.model.module.adoption.linter.file.file:\n  class UnreadFile(BaseModel): a configuration file found and not read (UC-F2-03).\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    path: str  required; relative POSIX path of one file (RelativePath().is_relative(value, allow_root=False)), stripped; else SEUnreadFileInvalidPath\n    read_by: str  required (key \"read-by\"); the id of the pack that found the file; non-empty, stripped; else SEUnreadFileInvalidReadBy\n    reason: UnreadFileReason  required; the enum or its value (stripped); else SEUnreadFileInvalidReason\n    message: str  required; the pack's cause, naming the file and, for UNPARSABLE, the line; non-empty, stripped, and SecretText().holds_secret(text) must be False; else SEUnreadFileInvalidMessage\n    validators: validate_path, validate_read_by, validate_reason, validate_message, each @field_validator(<field>, mode=\"before\"), no @classmethod.\n\nModule hscaffold.model.module.adoption.linter.file.exception (unread_file_exceptions.py; __init__.py re-exports in a sorted __all__):\n  SEInvalidUnreadFileException(SEInvalidModelException) first, then SEUnreadFileInvalidMessage, SEUnreadFileInvalidPath, SEUnreadFileInvalidReadBy, SEUnreadFileInvalidReason, each subclassing it; raised as Exc(cause: str, action: str).\n\nModule hscaffold.model.module.adoption.linter.outcome.outcome:\n  class LinterOutcome(BaseModel): what the linter step of adopt extracted.\n    model_config = the same ConfigDict as UnreadFile\n    rules: List[ExtractedRule] = []  None becomes []; anything but a list or tuple of ExtractedRule or dict raises SELinterOutcomeInvalidRules\n    unread: List[UnreadFile] = []  None becomes []; anything but a list or tuple of UnreadFile or dict raises SELinterOutcomeInvalidUnread\n    validators: validate_rules, validate_unread (mode=\"before\").\n\nModule hscaffold.model.module.adoption.linter.outcome.exception (linter_outcome_exceptions.py; __init__.py re-exports in a sorted __all__):\n  SEInvalidLinterOutcomeException(SEInvalidModelException) first, then SELinterOutcomeInvalidRules, SELinterOutcomeInvalidUnread; raised as Exc(cause: str, action: str).",
    "done_when": "`uv run ruff check` and `uv run ruff format --check` pass on the three files, and `uv run pytest tests/model/module/adoption/linter -n 2` fails only because K07's modules do not exist yet.",
    "interface": "Prerequisites (T7.01, never redefined): hscaffold.model.module.adoption.rule.rule.ExtractedRule; hscaffold.model.module.adoption.rule.source.source.RuleSource; hscaffold.model.module.adoption.rule.secret.secret.SecretText with holds_secret(self, text: str) -> bool; hscaffold.model.extension.pack.relative.path.path.RelativePath with is_relative(value, allow_root: bool) -> bool.\n\nModule hscaffold.model.module.adoption.linter.file.enums:\n  @unique class UnreadFileReason(StrEnum): NO_READER = \"no-reader\" (a pack's pattern matches the file and no reader of the pack reads it); UNPARSABLE = \"unparsable\" (a reader could not parse the file).\n\nModule hscaffold.model.module.adoption.linter.file.file:\n  class UnreadFile(BaseModel): a configuration file found and not read (UC-F2-03).\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    path: str  required; relative POSIX path of one file (RelativePath().is_relative(value, allow_root=False)), stripped; else SEUnreadFileInvalidPath\n    read_by: str  required (key \"read-by\"); the id of the pack that found the file; non-empty, stripped; else SEUnreadFileInvalidReadBy\n    reason: UnreadFileReason  required; the enum or its value (stripped); else SEUnreadFileInvalidReason\n    message: str  required; the pack's cause, naming the file and, for UNPARSABLE, the line; non-empty, stripped, and SecretText().holds_secret(text) must be False; else SEUnreadFileInvalidMessage\n    validators: validate_path, validate_read_by, validate_reason, validate_message, each @field_validator(<field>, mode=\"before\"), no @classmethod.\n\nModule hscaffold.model.module.adoption.linter.file.exception (unread_file_exceptions.py; __init__.py re-exports in a sorted __all__):\n  SEInvalidUnreadFileException(SEInvalidModelException) first, then SEUnreadFileInvalidMessage, SEUnreadFileInvalidPath, SEUnreadFileInvalidReadBy, SEUnreadFileInvalidReason, each subclassing it; raised as Exc(cause: str, action: str).\n\nModule hscaffold.model.module.adoption.linter.outcome.outcome:\n  class LinterOutcome(BaseModel): what the linter step of adopt extracted.\n    model_config = the same ConfigDict as UnreadFile\n    rules: List[ExtractedRule] = []  None becomes []; anything but a list or tuple of ExtractedRule or dict raises SELinterOutcomeInvalidRules\n    unread: List[UnreadFile] = []  None becomes []; anything but a list or tuple of UnreadFile or dict raises SELinterOutcomeInvalidUnread\n    validators: validate_rules, validate_unread (mode=\"before\").\n\nModule hscaffold.model.module.adoption.linter.outcome.exception (linter_outcome_exceptions.py; __init__.py re-exports in a sorted __all__):\n  SEInvalidLinterOutcomeException(SEInvalidModelException) first, then SELinterOutcomeInvalidRules, SELinterOutcomeInvalidUnread; raised as Exc(cause: str, action: str).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the Python pack's linter configuration readers",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/python/linter/test_linter.py",
      "tests/extension/pack/python/linter/ruff/test_ruff.py",
      "tests/extension/pack/python/linter/mypy/test_mypy.py",
      "tests/extension/pack/python/linter/editorconfig/test_editorconfig.py",
      "tests/extension/pack/python/linter/source/test_source.py",
      "tests/extension/pack/python/test_other_operations.py"
    ],
    "brief": "Write the tests, before the code, of the Python pack's reading of its tools' configuration files: ruff, mypy and .editorconfig. pytest.ini is a known pattern with no reader yet.\n\nSpecifications:\n- UC-F2-03, main flow steps 1-6, alternative flows 1-3 and error flows 1, 2 and 4: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md\n- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md\n- BR-F2-05: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md\n- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md\n- REQ-T02-02: docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md\n- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md\n- docs/technical/interfaces/language-pack.md\n\nWrite the cases in files under tmp_path:\n- A pyproject.toml whose [tool.ruff] sets line-length = 120 and whose [tool.ruff.lint] selects [\"E\", \"F\", \"I\"]. It gives \"Lines are at most 120 characters.\" and one \"Ruff rule family X is enforced.\" per code, each with the line of its key, the key path, tool \"ruff\" and command \"uv run ruff check\". This is acceptance 1.\n- The same through ruff.toml.\n- [tool.mypy] strict = true in pyproject.toml, and [mypy] strict = True in mypy.ini and setup.cfg. Each gives \"Python code passes mypy in strict mode.\" with its line and tool \"mypy\". This is acceptance 2, Python side.\n- An .editorconfig whose [*.py] section sets max_line_length = 120. It gives \"Lines are at most 120 characters.\" with command None and tool \"editorconfig\". This is acceptance 6, pack side.\n- per-file-ignores, exclude and cache-dir give no setting. A pyproject.toml with only [project] gives [].\n- A pyproject.toml with a TOML syntax error on line 3 raises SELanguagePackSettingsUnreadableError whose cause names the file and line 3. This is acceptance 4, pack side.\n- pytest.ini raises SELanguagePackSettingsUnsupportedError. This is acceptance 3, pack side.\n- vite.config.ts or another name no pattern matches gives [].\n- A select code or a value holding a token (\"ghp_\" followed by 36 letters and digits) never appears in any statement, key, cause or log record (caplog). The reader shows the key name instead. This is acceptance 5, pack side.\n- The files are never changed.\n\nThe KeyLines tests cover bare, quoted and dotted keys, TOML tables, INI sections and the top level.\n\nAlso update tests/extension/pack/python/test_other_operations.py:\n- test_config_files_give_nothing becomes: config_files gives PythonLinter.PATTERNS in order.\n- The two read_settings tests become: a missing pyproject.toml raises SELanguagePackSettingsUnreadableError, and the [tool.ruff] line-length file gives the line-length setting and stays unchanged.\n\nAGENT.md \"Tests\" applies: one Test<Subject> class per file, sentence names, no mocks, no __init__.py. Keep at most five Python files per folder; tests/extension/pack/python/ already holds five, so every new file goes in linter/.\n\nInterface (the tests and the code meet on it): Prerequisites (K06): PackSetting(statement: str, file: str, line: int, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None) of hscaffold.model.extension.pack.settings.setting. SELanguagePackSettingsUnreadableError and its subclass SELanguagePackSettingsUnsupportedError from hscaffold.model.extension.pack.exception, both built as (pack_id: str, cause: str, action: str) with attributes pack_id, cause, action. Prerequisite (T7.01): SecretText of hscaffold.model.module.adoption.rule.secret.secret, holds_secret(self, text: str) -> bool.\n\nModule hscaffold.extension.pack.python.linter.reader:\n  class PythonSettingReader(ABC)\n    PACK_ID: ClassVar[str] = \"python\"\n    __init__(self, logger: Optional[Logger] = None) -> None\n    _name(self, file: Path) -> str  the POSIX path of a relative file, the base name of an absolute one\n    _lines(self, file: Path) -> List[str]  UTF-8 with a byte-order mark accepted; raises SELanguagePackSettingsUnreadableError (line 1) when the file cannot be read or decoded\n    _unreadable(self, file: Path, line: int) -> SELanguagePackSettingsUnreadableError  cause f\"The file {name} cannot be parsed at line {line}.\", never a value of the file\n    _shown(self, key: str, value: str) -> str  the value, or the key when SecretText().holds_secret(value)\n    accepts(self, name: str) -> bool  abstract\n    settings_of(self, file: Path) -> List[PackSetting]  abstract; raises SELanguagePackSettingsUnreadableError\n\nModule hscaffold.extension.pack.python.linter.source.source:\n  class KeyLines\n    __init__(self, lines: Sequence[str], logger: Optional[Logger] = None) -> None\n    line_of(self, section: str, key: str) -> int  the 1-based line of key (bare, quoted or dotted) under the TOML table or INI section named section (\"\" for the top level); 1 when not found\n\nModule hscaffold.extension.pack.python.linter.ruff.ruff:\n  class RuffSettingReader(PythonSettingReader)\n    COMMAND: ClassVar[str] = \"uv run ruff check\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"ruff.toml\", \".ruff.toml\")\n    accepts(self, name: str) -> bool  name in NAMES\n    settings_of(self, file: Path) -> List[PackSetting]  reads [tool.ruff] of pyproject.toml, or the top level of ruff.toml and .ruff.toml, with tomllib. A TOML syntax error raises SELanguagePackSettingsUnreadableError naming the file and the line of the error. Gives at least:\n      line-length = N: statement \"Lines are at most N characters.\", key \"tool.ruff.line-length\" in pyproject.toml or \"line-length\" in ruff.toml, tool \"ruff\", command COMMAND, the line of the key\n      each code of select and extend-select (under lint or the legacy top level): statement \"Ruff rule family {CODE} is enforced.\" with CODE through _shown, key as written (\"tool.ruff.lint.select\"), tool \"ruff\", command COMMAND, the line of the key\n      never a setting for per-file-ignores, exclude, extend-exclude, include, src, cache-dir or namespace-packages; a pyproject.toml without [tool.ruff] gives []\n\nModule hscaffold.extension.pack.python.linter.mypy.mypy:\n  class MypySettingReader(PythonSettingReader)\n    COMMAND: ClassVar[str] = \"uv run mypy\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"mypy.ini\", \".mypy.ini\", \"setup.cfg\")\n    accepts(self, name: str) -> bool  name in NAMES\n    settings_of(self, file: Path) -> List[PackSetting]  reads [tool.mypy] of pyproject.toml (tomllib) or the [mypy] section of the INI files (configparser). strict = true gives statement \"Python code passes mypy in strict mode.\", key \"tool.mypy.strict\" or \"mypy.strict\", tool \"mypy\", command COMMAND and the line of the key. Other boolean checks set to true may give \"Mypy option {key} is on.\". Never per-module sections ([mypy-*], [[tool.mypy.overrides]]), and never files, exclude, mypy_path, cache_dir or plugins. A syntax error raises SELanguagePackSettingsUnreadableError with the line.\n\nModule hscaffold.extension.pack.python.linter.editorconfig.editorconfig:\n  class EditorConfigSettingReader(PythonSettingReader)\n    NAMES: ClassVar[Tuple[str, ...]] = (\".editorconfig\",)\n    accepts(self, name: str) -> bool  name in NAMES\n    settings_of(self, file: Path) -> List[PackSetting]  in a section whose glob covers Python files (\"*\", \"*.py\", \"*.{py,pyi}\"), max_line_length = N gives statement \"Lines are at most N characters.\", key \"[<section>].max_line_length\", tool \"editorconfig\", command None and the line of the key\n\nModule hscaffold.extension.pack.python.linter.linter:\n  class PythonLinter\n    PACK_ID: ClassVar[str] = \"python\"\n    PATTERNS: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"ruff.toml\", \".ruff.toml\", \"mypy.ini\", \".mypy.ini\", \"setup.cfg\", \".editorconfig\", \"pytest.ini\")\n    __init__(self, logger: Optional[Logger] = None) -> None  readers: List[PythonSettingReader] = [RuffSettingReader(), MypySettingReader(), EditorConfigSettingReader()]\n    config_files(self) -> List[str]  list(PATTERNS)\n    read_settings(self, file: Path) -> List[PackSetting]  returns [] for a base name no pattern matches (fnmatch). Raises SELanguagePackSettingsUnsupportedError(\"python\", f\"The file {name} has no reader in the python pack.\", <action>) for a matched name no reader accepts (pytest.ini). Otherwise returns the settings of every accepting reader, in reader order (pyproject.toml: ruff then mypy). A parse error propagates as SELanguagePackSettingsUnreadableError.\n\nModule hscaffold.extension.pack.python.python, class PythonPack(LanguagePack) (changed):\n  linter: PythonLinter  an attribute set in __init__\n  config_files(self) -> List[str]  self.linter.config_files()\n  read_settings(self, file: Path) -> List[PackSetting]  self.linter.read_settings(file)",
    "done_when": "`uv run ruff check` and `uv run ruff format --check` pass on the six files, and `uv run pytest tests/extension/pack/python -n 2` fails only on what K08 and K06 have not written yet.",
    "interface": "Prerequisites (K06): PackSetting(statement: str, file: str, line: int, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None) of hscaffold.model.extension.pack.settings.setting. SELanguagePackSettingsUnreadableError and its subclass SELanguagePackSettingsUnsupportedError from hscaffold.model.extension.pack.exception, both built as (pack_id: str, cause: str, action: str) with attributes pack_id, cause, action. Prerequisite (T7.01): SecretText of hscaffold.model.module.adoption.rule.secret.secret, holds_secret(self, text: str) -> bool.\n\nModule hscaffold.extension.pack.python.linter.reader:\n  class PythonSettingReader(ABC)\n    PACK_ID: ClassVar[str] = \"python\"\n    __init__(self, logger: Optional[Logger] = None) -> None\n    _name(self, file: Path) -> str  the POSIX path of a relative file, the base name of an absolute one\n    _lines(self, file: Path) -> List[str]  UTF-8 with a byte-order mark accepted; raises SELanguagePackSettingsUnreadableError (line 1) when the file cannot be read or decoded\n    _unreadable(self, file: Path, line: int) -> SELanguagePackSettingsUnreadableError  cause f\"The file {name} cannot be parsed at line {line}.\", never a value of the file\n    _shown(self, key: str, value: str) -> str  the value, or the key when SecretText().holds_secret(value)\n    accepts(self, name: str) -> bool  abstract\n    settings_of(self, file: Path) -> List[PackSetting]  abstract; raises SELanguagePackSettingsUnreadableError\n\nModule hscaffold.extension.pack.python.linter.source.source:\n  class KeyLines\n    __init__(self, lines: Sequence[str], logger: Optional[Logger] = None) -> None\n    line_of(self, section: str, key: str) -> int  the 1-based line of key (bare, quoted or dotted) under the TOML table or INI section named section (\"\" for the top level); 1 when not found\n\nModule hscaffold.extension.pack.python.linter.ruff.ruff:\n  class RuffSettingReader(PythonSettingReader)\n    COMMAND: ClassVar[str] = \"uv run ruff check\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"ruff.toml\", \".ruff.toml\")\n    accepts(self, name: str) -> bool  name in NAMES\n    settings_of(self, file: Path) -> List[PackSetting]  reads [tool.ruff] of pyproject.toml, or the top level of ruff.toml and .ruff.toml, with tomllib. A TOML syntax error raises SELanguagePackSettingsUnreadableError naming the file and the line of the error. Gives at least:\n      line-length = N: statement \"Lines are at most N characters.\", key \"tool.ruff.line-length\" in pyproject.toml or \"line-length\" in ruff.toml, tool \"ruff\", command COMMAND, the line of the key\n      each code of select and extend-select (under lint or the legacy top level): statement \"Ruff rule family {CODE} is enforced.\" with CODE through _shown, key as written (\"tool.ruff.lint.select\"), tool \"ruff\", command COMMAND, the line of the key\n      never a setting for per-file-ignores, exclude, extend-exclude, include, src, cache-dir or namespace-packages; a pyproject.toml without [tool.ruff] gives []\n\nModule hscaffold.extension.pack.python.linter.mypy.mypy:\n  class MypySettingReader(PythonSettingReader)\n    COMMAND: ClassVar[str] = \"uv run mypy\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"mypy.ini\", \".mypy.ini\", \"setup.cfg\")\n    accepts(self, name: str) -> bool  name in NAMES\n    settings_of(self, file: Path) -> List[PackSetting]  reads [tool.mypy] of pyproject.toml (tomllib) or the [mypy] section of the INI files (configparser). strict = true gives statement \"Python code passes mypy in strict mode.\", key \"tool.mypy.strict\" or \"mypy.strict\", tool \"mypy\", command COMMAND and the line of the key. Other boolean checks set to true may give \"Mypy option {key} is on.\". Never per-module sections ([mypy-*], [[tool.mypy.overrides]]), and never files, exclude, mypy_path, cache_dir or plugins. A syntax error raises SELanguagePackSettingsUnreadableError with the line.\n\nModule hscaffold.extension.pack.python.linter.editorconfig.editorconfig:\n  class EditorConfigSettingReader(PythonSettingReader)\n    NAMES: ClassVar[Tuple[str, ...]] = (\".editorconfig\",)\n    accepts(self, name: str) -> bool  name in NAMES\n    settings_of(self, file: Path) -> List[PackSetting]  in a section whose glob covers Python files (\"*\", \"*.py\", \"*.{py,pyi}\"), max_line_length = N gives statement \"Lines are at most N characters.\", key \"[<section>].max_line_length\", tool \"editorconfig\", command None and the line of the key\n\nModule hscaffold.extension.pack.python.linter.linter:\n  class PythonLinter\n    PACK_ID: ClassVar[str] = \"python\"\n    PATTERNS: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"ruff.toml\", \".ruff.toml\", \"mypy.ini\", \".mypy.ini\", \"setup.cfg\", \".editorconfig\", \"pytest.ini\")\n    __init__(self, logger: Optional[Logger] = None) -> None  readers: List[PythonSettingReader] = [RuffSettingReader(), MypySettingReader(), EditorConfigSettingReader()]\n    config_files(self) -> List[str]  list(PATTERNS)\n    read_settings(self, file: Path) -> List[PackSetting]  returns [] for a base name no pattern matches (fnmatch). Raises SELanguagePackSettingsUnsupportedError(\"python\", f\"The file {name} has no reader in the python pack.\", <action>) for a matched name no reader accepts (pytest.ini). Otherwise returns the settings of every accepting reader, in reader order (pyproject.toml: ruff then mypy). A parse error propagates as SELanguagePackSettingsUnreadableError.\n\nModule hscaffold.extension.pack.python.python, class PythonPack(LanguagePack) (changed):\n  linter: PythonLinter  an attribute set in __init__\n  config_files(self) -> List[str]  self.linter.config_files()\n  read_settings(self, file: Path) -> List[PackSetting]  self.linter.read_settings(file)",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the TypeScript pack's linter configuration reading",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/typescript/linter/test_linter.py",
      "tests/extension/pack/typescript/typescript/test_description.py",
      "tests/extension/pack/typescript/typescript/test_operations.py",
      "tests/extension/pack/typescript/settings/test_eslint.py",
      "tests/extension/pack/typescript/settings/test_prettier.py",
      "tests/extension/pack/typescript/settings/test_tsconfig.py"
    ],
    "brief": "Write the tests, before the code, of the TypeScript pack's linter reading for adopt. A new TypeScriptLinter holds the patterns and the readers, and refuses a matched file it has no reader for. The ESLint, Prettier and tsconfig readers now set key and tool, never show a secret, and skip path-only tsconfig options.\n\nSpecifications:\n- UC-F2-03, main flow steps 1-6, alternative flow 2 and error flows 1, 2 and 4: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md\n- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md\n- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md\n- REQ-T02-03: docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md\n- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md\n- docs/technical/interfaces/language-pack.md\n\nWhat to test:\n- tests/extension/pack/typescript/linter/test_linter.py, class TestTypeScriptLinter:\n  - config_files is PATTERNS in order.\n  - vite.config.ts gives [].\n  - .eslintrc.js, .prettierrc.toml and prettier.config.js raise SELanguagePackSettingsUnsupportedError naming the file (acceptance 3, pack side).\n  - tsconfig.json with compilerOptions.strict true gives \"TypeScript compiles in strict mode.\" with its line, key \"compilerOptions.strict\" and tool \"tsc\" (acceptance 2, TypeScript side).\n  - An invalid tsconfig.json raises SELanguagePackSettingsUnreadableError naming the line (acceptance 4).\n- Update tests/extension/pack/typescript/typescript/test_description.py so the pinned CONFIG_FILES are the new PATTERNS.\n- Update tests/extension/pack/typescript/typescript/test_operations.py only where read_settings now delegates to the linter; keep the vite test.\n- In the three settings tests:\n  - Every setting carries key and tool: \"rules.<rule>\" and \"eslint\"; \"<option>\" and \"prettier\"; \"compilerOptions.<option>\" and \"tsc\".\n  - A Prettier or tsconfig value holding a token (\"ghp_\" followed by 36 letters and digits) appears in no statement or log record; the key name is shown instead (acceptance 5, pack side).\n  - outDir, rootDir, baseUrl, paths, declarationDir, tsBuildInfoFile, typeRoots and plugins give no setting (UC-F2-03 step 6).\n  - Change any assertion on the old strict statement.\n\nAGENT.md \"Tests\" applies: one Test<Subject> class per file, sentence names, no mocks, no __init__.py.\n\nInterface (the tests and the code meet on it): Prerequisites (K06): PackSetting(statement: str, file: str, line: int, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None) of hscaffold.model.extension.pack.settings.setting. SELanguagePackSettingsUnreadableError and its subclass SELanguagePackSettingsUnsupportedError from hscaffold.model.extension.pack.exception, built as (pack_id: str, cause: str, action: str). Prerequisite (T7.01): SecretText of hscaffold.model.module.adoption.rule.secret.secret, holds_secret(self, text: str) -> bool.\n\nModule hscaffold.extension.pack.typescript.linter.linter:\n  class TypeScriptLinter\n    PACK_ID: ClassVar[str] = \"typescript\"\n    PATTERNS: ClassVar[Tuple[str, ...]] = (\"eslint.config.*\", \".eslintrc\", \".eslintrc.*\", \".prettierrc\", \".prettierrc.*\", \"prettier.config.*\", \"tsconfig.json\", \"tsconfig.*.json\")\n    __init__(self, logger: Optional[Logger] = None) -> None  readers: List[SettingReader] = [EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]\n    config_files(self) -> List[str]  list(PATTERNS)\n    read_settings(self, file: Path) -> List[PackSetting]  returns [] for a base name no pattern matches (vite.config.ts). Raises SELanguagePackSettingsUnsupportedError(\"typescript\", f\"The file {name} has no reader in the typescript pack.\", <action>) for a matched name no reader accepts (.eslintrc.js, .prettierrc.toml, prettier.config.js). Otherwise returns the settings of the first reader that accepts it; a parse error propagates as SELanguagePackSettingsUnreadableError.\n\nModule hscaffold.extension.pack.typescript.typescript, class TypeScriptPack(LanguagePack) (changed):\n  CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = TypeScriptLinter.PATTERNS\n  linter: TypeScriptLinter  replaces the readers attribute\n  config_files(self) -> List[str]  self.linter.config_files()\n  read_settings(self, file: Path) -> List[PackSetting]  self.linter.read_settings(file)\n\nModule hscaffold.extension.pack.typescript.settings.reader, class SettingReader(ABC) (changed): adds _shown(self, key: str, value: str) -> str, which returns the value, or the key when SecretText().holds_secret(value).\n\nReaders (changed). Every PackSetting now carries key and tool, and no statement holds a value that SecretText flags; such a value is shown as its key:\n  hscaffold.extension.pack.typescript.settings.eslint.EslintSettingReader: key \"rules.<rule>\", tool \"eslint\", statement \"ESLint rule {rule} is set to {severity}.\" with the rule name through _shown, command \"pnpm run lint\".\n  hscaffold.extension.pack.typescript.settings.prettier.PrettierSettingReader: key \"<option>\", tool \"prettier\", statement \"Prettier option {key} is {value}.\" with value = _shown(key, json.dumps(value)).\n  hscaffold.extension.pack.typescript.settings.tsconfig.TsconfigSettingReader: key \"compilerOptions.<option>\", tool \"tsc\". strict: true gives \"TypeScript compiles in strict mode.\"; other options give \"TypeScript compiler option {key} is {value}.\" with value through _shown. outDir, rootDir, baseUrl, paths, declarationDir, tsBuildInfoFile, typeRoots and plugins give no setting.",
    "done_when": "`uv run ruff check` and `uv run ruff format --check` pass on the six files, and `uv run pytest tests/extension/pack/typescript -n 2` fails only on what K09 and K06 have not written yet.",
    "interface": "Prerequisites (K06): PackSetting(statement: str, file: str, line: int, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None) of hscaffold.model.extension.pack.settings.setting. SELanguagePackSettingsUnreadableError and its subclass SELanguagePackSettingsUnsupportedError from hscaffold.model.extension.pack.exception, built as (pack_id: str, cause: str, action: str). Prerequisite (T7.01): SecretText of hscaffold.model.module.adoption.rule.secret.secret, holds_secret(self, text: str) -> bool.\n\nModule hscaffold.extension.pack.typescript.linter.linter:\n  class TypeScriptLinter\n    PACK_ID: ClassVar[str] = \"typescript\"\n    PATTERNS: ClassVar[Tuple[str, ...]] = (\"eslint.config.*\", \".eslintrc\", \".eslintrc.*\", \".prettierrc\", \".prettierrc.*\", \"prettier.config.*\", \"tsconfig.json\", \"tsconfig.*.json\")\n    __init__(self, logger: Optional[Logger] = None) -> None  readers: List[SettingReader] = [EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]\n    config_files(self) -> List[str]  list(PATTERNS)\n    read_settings(self, file: Path) -> List[PackSetting]  returns [] for a base name no pattern matches (vite.config.ts). Raises SELanguagePackSettingsUnsupportedError(\"typescript\", f\"The file {name} has no reader in the typescript pack.\", <action>) for a matched name no reader accepts (.eslintrc.js, .prettierrc.toml, prettier.config.js). Otherwise returns the settings of the first reader that accepts it; a parse error propagates as SELanguagePackSettingsUnreadableError.\n\nModule hscaffold.extension.pack.typescript.typescript, class TypeScriptPack(LanguagePack) (changed):\n  CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = TypeScriptLinter.PATTERNS\n  linter: TypeScriptLinter  replaces the readers attribute\n  config_files(self) -> List[str]  self.linter.config_files()\n  read_settings(self, file: Path) -> List[PackSetting]  self.linter.read_settings(file)\n\nModule hscaffold.extension.pack.typescript.settings.reader, class SettingReader(ABC) (changed): adds _shown(self, key: str, value: str) -> str, which returns the value, or the key when SecretText().holds_secret(value).\n\nReaders (changed). Every PackSetting now carries key and tool, and no statement holds a value that SecretText flags; such a value is shown as its key:\n  hscaffold.extension.pack.typescript.settings.eslint.EslintSettingReader: key \"rules.<rule>\", tool \"eslint\", statement \"ESLint rule {rule} is set to {severity}.\" with the rule name through _shown, command \"pnpm run lint\".\n  hscaffold.extension.pack.typescript.settings.prettier.PrettierSettingReader: key \"<option>\", tool \"prettier\", statement \"Prettier option {key} is {value}.\" with value = _shown(key, json.dumps(value)).\n  hscaffold.extension.pack.typescript.settings.tsconfig.TsconfigSettingReader: key \"compilerOptions.<option>\", tool \"tsc\". strict: true gives \"TypeScript compiles in strict mode.\"; other options give \"TypeScript compiler option {key} is {value}.\" with value through _shown. outDir, rootDir, baseUrl, paths, declarationDir, tsBuildInfoFile, typeRoots and plugins give no setting.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the engine's linter step of adopt",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/linter/rule/test_rule.py",
      "tests/module/adoption/linter/merge/test_merge.py",
      "tests/module/adoption/linter/extraction/test_extraction.py",
      "tests/module/adoption/linter/extraction/test_secret.py",
      "tests/module/adoption/linter/extraction/stand_in_pack.py",
      "tests/module/adoption/linter/view/test_view.py",
      "tests/module/adoption/linter/step/test_step.py",
      "tests/module/adoption/linter/step/test_acceptance.py"
    ],
    "brief": "Write the tests, before the code, of src/hscaffold/module/adoption/linter/. This is the step of adopt that asks each language pack found by the scan to read its configuration files. It turns every setting into an extracted rule that cites its file and line, merges the same rule from several sources, and lists the files found and not read.\n\nSpecifications:\n- UC-F2-03, all flows and acceptance criteria: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md\n- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md\n- BR-F2-04: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md\n- BR-F2-05: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md\n- E-F2-01: docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md\n- E-F2-02: docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md\n- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md\n\nWhat each file tests:\n- rule/test_rule.py, TestSettingRule:\n  - Source kind linter-config, the scan's path (never setting.file), line_start, setting=key, read_by and tool.\n  - Origin linter, status extracted, language.\n  - The enforcer text from ENFORCER_FORMAT, and enforced.\n  - A setting with command None gives no enforcer and enforced False (BR-F2-04).\n  - The \" (tool not installed)\" mark when the injected which returns None. Pass a plain function for which, never a mock.\n  - A statement holding a token is replaced by HIDDEN_FORMAT and the token is in no log record.\n- merge/test_merge.py, TestSettingMerge: two rules with the same language and statement become one with both sources and both enforcers; different statements or languages stay apart; order is kept; nothing is duplicated (BR-F2-05).\n- extraction/stand_in_pack.py: a LanguagePack subclass for a made-up tool (pattern \"newtool.toml\"). It reads one setting per line and raises SELanguagePackSettingsUnsupportedError or SELanguagePackSettingsUnreadableError for chosen names, which proves acceptance 7: a reader added by a pack gives rules with no change to the engine.\n- extraction/test_extraction.py, TestLinterExtraction:\n  - Rules with ids from first_number (\"AR-05\"...).\n  - An unsupported file becomes UnreadFile no-reader and gives no rule (acceptance 3).\n  - An unparsable file becomes UnreadFile unparsable, its message naming the file and line, while the other files are still read (acceptance 4).\n  - Same-statement settings of two files are merged.\n  - Unread files are logged at WARNING.\n- extraction/test_secret.py, TestSecret: a setting whose statement, or an error whose cause, holds a token leaves it in no rule, no UnreadFile, no console output and no log record (acceptance 5).\n- view/test_view.py, TestLinterView: RULES_LINE with the count and one UNREAD_LINE per unread file, printed to a TerminalConsole on a test probe. Look at T7.01's tests/module/adoption/scan/view/ and tests/module/lifecycle/tty.py for the probe.\n- step/test_step.py, TestLinterStep:\n  - STAGE is AdoptStage.LINTER.\n  - With state.scan None the step changes nothing and logs a WARNING.\n  - The step appends its rules after the rules already in the state, numbering on from their highest AR- id.\n  - The step sets outcome.\n  - Build the state with AdoptState(root=tmp_path, scan=ScanResult(...)) and Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]), as T7.01's tests/module/adoption/scan/step/test_step.py does.\n- step/test_acceptance.py, TestAcceptance: run ScanStep then LinterStep with asyncio.run on sample projects with the real Python and TypeScript packs:\n  - pyproject.toml enabling ruff families (acceptance 1);\n  - mypy strict plus tsconfig strict, giving two rules with their own file, line and language (acceptance 2);\n  - pytest.ini, listed as not read (acceptance 3);\n  - a broken pyproject.toml beside a tsconfig.json that is still read (acceptance 4);\n  - the same line length in pyproject.toml and .editorconfig, giving one rule with both sources (acceptance 6).\n\nAGENT.md \"Tests\" applies:\n- One Test<Subject> class per file; a helper class in its own file.\n- Coroutines run through asyncio.run, never an async test.\n- No unittest.mock, no __init__.py.\n- At most five Python files per folder.\n\nInterface (the tests and the code meet on it): Prerequisites (T7.01, never redefined):\n- hscaffold.module.adoption.step.step.AdoptStep(AsyncRunnable): __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None); attributes STAGE, state, console, registry, exit_code; abstract async perform(self) -> None.\n- AdoptStage.LINTER of hscaffold.model.module.adoption.step.enums.\n- AdoptState(root: Path, scan: Optional[ScanResult] = None, rules: List[ExtractedRule] = []) of hscaffold.model.module.adoption.state.state, with validate_assignment.\n- ScanResult of hscaffold.model.module.adoption.scan.result.result, with languages: List[LanguageFinding].\n- LanguageFinding(id, name, folders, package_manager, config_files: List[str]) of hscaffold.model.module.adoption.scan.language.language.\n- ExtractedRule (id matches AR-\\d{2,}, statement, origin, status, sources, enforcers, enforced, language) of hscaffold.model.module.adoption.rule.rule.\n- ExtractedRuleOrigin.LINTER and ExtractedRuleStatus.EXTRACTED of hscaffold.model.module.adoption.rule.enums.\n- RuleSource(kind, path, line_start, line_end, setting, excerpt, read_by, tool) of hscaffold.model.module.adoption.rule.source.source, and RuleSourceKind.LINTER_CONFIG of its enums.\n- SecretText().holds_secret(text: str) -> bool of hscaffold.model.module.adoption.rule.secret.secret.\n- ScanStep of hscaffold.module.adoption.scan.step.step.\n- Registry.get(RegistryKind.LANGUAGE_PACK, name) -> type of hscaffold.extension.registry.registry.\n- LanguagePack of hscaffold.extension.pack.pack, with config_files() -> List[str] and read_settings(file: Path) -> List[PackSetting].\n- TerminalConsole of hscaffold.core.terminal.output.console.console.\n\nPrerequisites (K06): PackSetting(statement, file, line, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None). SELanguagePackSettingsUnreadableError and SELanguagePackSettingsUnsupportedError (its subclass) from hscaffold.model.extension.pack.exception, built as (pack_id, cause, action), with attributes cause and action.\n\nPrerequisites (K07): UnreadFile(path: str, read_by: str, reason: UnreadFileReason, message: str) of hscaffold.model.module.adoption.linter.file.file; UnreadFileReason.NO_READER (\"no-reader\") and UNPARSABLE (\"unparsable\") of hscaffold.model.module.adoption.linter.file.enums; LinterOutcome(rules: List[ExtractedRule] = [], unread: List[UnreadFile] = []) of hscaffold.model.module.adoption.linter.outcome.outcome.\n\nModule hscaffold.module.adoption.linter.rule.rule:\n  class SettingRule\n    ENFORCER_FORMAT: ClassVar[str] = \"{path} line {line}: {command}\"\n    NOT_INSTALLED: ClassVar[str] = \" (tool not installed)\"\n    HIDDEN_FORMAT: ClassVar[str] = \"The setting on line {line} of {path} holds a value that is not shown.\"\n    __init__(self, which: Optional[Callable[[str], Optional[str]]] = None, logger: Optional[Logger] = None) -> None  which defaults to shutil.which\n    to_rule(self, setting: PackSetting, path: str, pack_id: str, rule_id: str) -> ExtractedRule  builds:\n      id rule_id\n      statement: setting.statement, or HIDDEN_FORMAT.format(line=setting.line, path=path) when SecretText().holds_secret(setting.statement), logged at WARNING without the value\n      origin ExtractedRuleOrigin.LINTER, status ExtractedRuleStatus.EXTRACTED, language pack_id\n      sources: [RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path=path, line_start=setting.line, setting=setting.key unless it holds a secret, read_by=pack_id, tool=setting.tool)], where path is the scan's relative POSIX path, never setting.file\n      enforcers: [] when setting.command is None; else [ENFORCER_FORMAT.format(path=path, line=setting.line, command=setting.command)], with NOT_INSTALLED appended when which(<first word of the command>) is None\n      enforced = bool(enforcers)\n\nModule hscaffold.module.adoption.linter.merge.merge:\n  class SettingMerge\n    __init__(self, logger: Optional[Logger] = None) -> None\n    merge(self, rules: Sequence[ExtractedRule]) -> List[ExtractedRule]  rules with the same (language, statement) become one rule: the first's id, statement, origin, status and language; the sources of all of them in order, duplicates dropped; their enforcers in order, duplicates dropped; enforced = bool(enforcers). The order of first appearance is kept (BR-F2-05).\n\nModule hscaffold.module.adoption.linter.extraction.extraction:\n  class LinterExtraction\n    RULE_ID_FORMAT: ClassVar[str] = \"AR-{number:02d}\"\n    HIDDEN_MESSAGE: ClassVar[str] = \"The file {path} could not be read.\"\n    __init__(self, root: Path, rule: Optional[SettingRule] = None, merge: Optional[SettingMerge] = None, logger: Optional[Logger] = None) -> None\n    extract(self, packs: Sequence[Tuple[LanguageFinding, LanguagePack]], first_number: int = 1) -> LinterOutcome  works as follows:\n      For each (finding, pack) in order and each path of finding.config_files, calls pack.read_settings(root / path).\n      SELanguagePackSettingsUnsupportedError gives UnreadFile(path=path, read_by=finding.id, reason=UnreadFileReason.NO_READER, message=error.cause), logged at WARNING.\n      SELanguagePackSettingsUnreadableError gives UnreadFile(..., reason=UnreadFileReason.UNPARSABLE, message=error.cause), logged at WARNING.\n      A cause that SecretText flags becomes HIDDEN_MESSAGE.format(path=path). The other files are still read.\n      Each setting becomes a rule through rule.to_rule(setting, path, finding.id, <provisional id>). The rules then go through merge.merge and are renumbered with RULE_ID_FORMAT from first_number in order.\n      No log line holds a statement or a setting value.\n\nModule hscaffold.module.adoption.linter.view.view:\n  class LinterView\n    RULES_LINE: ClassVar[str] = \"Read {count} rules from the linter and formatter configuration.\"\n    UNREAD_LINE: ClassVar[str] = \"{path}: found, not read by {read_by}. {message}\"\n    __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    display(self, outcome: LinterOutcome) -> None  console.text(RULES_LINE.format(count=...)), then console.line(LineKind.WARNING, UNREAD_LINE.format(...)) per unread file (LineKind as T7.01's ScanView uses it)\n\nModule hscaffold.module.adoption.linter.step.step:\n  class LinterStep(AdoptStep)\n    STAGE: ClassVar[AdoptStage] = AdoptStage.LINTER\n    __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    outcome: LinterOutcome  LinterOutcome() until the run\n    async perform(self) -> None  works as follows:\n      With state.scan None: logs a WARNING and changes nothing.\n      Otherwise it builds each pack of state.scan.languages with registry.get(RegistryKind.LANGUAGE_PACK, finding.id)(), and sets first_number = 1 + the highest number of the AR- ids already in state.rules (1 when there are none).\n      It then sets self.outcome = LinterExtraction(state.root).extract(pairs, first_number) and state.rules = [*state.rules, *outcome.rules], calls LinterView(console).display(outcome), and logs the counts at INFO.\n    Nothing registers it: AdoptStepRegistry finds it in this module, hscaffold.module.adoption.linter.step.step (#415).",
    "done_when": "`uv run ruff check` and `uv run ruff format --check` pass on the eight files, and `uv run pytest tests/module/adoption/linter -n 2` fails only because K10's modules (and the K06 to K09 changes) do not exist yet.",
    "interface": "Prerequisites (T7.01, never redefined):\n- hscaffold.module.adoption.step.step.AdoptStep(AsyncRunnable): __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None); attributes STAGE, state, console, registry, exit_code; abstract async perform(self) -> None.\n- AdoptStage.LINTER of hscaffold.model.module.adoption.step.enums.\n- AdoptState(root: Path, scan: Optional[ScanResult] = None, rules: List[ExtractedRule] = []) of hscaffold.model.module.adoption.state.state, with validate_assignment.\n- ScanResult of hscaffold.model.module.adoption.scan.result.result, with languages: List[LanguageFinding].\n- LanguageFinding(id, name, folders, package_manager, config_files: List[str]) of hscaffold.model.module.adoption.scan.language.language.\n- ExtractedRule (id matches AR-\\d{2,}, statement, origin, status, sources, enforcers, enforced, language) of hscaffold.model.module.adoption.rule.rule.\n- ExtractedRuleOrigin.LINTER and ExtractedRuleStatus.EXTRACTED of hscaffold.model.module.adoption.rule.enums.\n- RuleSource(kind, path, line_start, line_end, setting, excerpt, read_by, tool) of hscaffold.model.module.adoption.rule.source.source, and RuleSourceKind.LINTER_CONFIG of its enums.\n- SecretText().holds_secret(text: str) -> bool of hscaffold.model.module.adoption.rule.secret.secret.\n- ScanStep of hscaffold.module.adoption.scan.step.step.\n- Registry.get(RegistryKind.LANGUAGE_PACK, name) -> type of hscaffold.extension.registry.registry.\n- LanguagePack of hscaffold.extension.pack.pack, with config_files() -> List[str] and read_settings(file: Path) -> List[PackSetting].\n- TerminalConsole of hscaffold.core.terminal.output.console.console.\n\nPrerequisites (K06): PackSetting(statement, file, line, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None). SELanguagePackSettingsUnreadableError and SELanguagePackSettingsUnsupportedError (its subclass) from hscaffold.model.extension.pack.exception, built as (pack_id, cause, action), with attributes cause and action.\n\nPrerequisites (K07): UnreadFile(path: str, read_by: str, reason: UnreadFileReason, message: str) of hscaffold.model.module.adoption.linter.file.file; UnreadFileReason.NO_READER (\"no-reader\") and UNPARSABLE (\"unparsable\") of hscaffold.model.module.adoption.linter.file.enums; LinterOutcome(rules: List[ExtractedRule] = [], unread: List[UnreadFile] = []) of hscaffold.model.module.adoption.linter.outcome.outcome.\n\nModule hscaffold.module.adoption.linter.rule.rule:\n  class SettingRule\n    ENFORCER_FORMAT: ClassVar[str] = \"{path} line {line}: {command}\"\n    NOT_INSTALLED: ClassVar[str] = \" (tool not installed)\"\n    HIDDEN_FORMAT: ClassVar[str] = \"The setting on line {line} of {path} holds a value that is not shown.\"\n    __init__(self, which: Optional[Callable[[str], Optional[str]]] = None, logger: Optional[Logger] = None) -> None  which defaults to shutil.which\n    to_rule(self, setting: PackSetting, path: str, pack_id: str, rule_id: str) -> ExtractedRule  builds:\n      id rule_id\n      statement: setting.statement, or HIDDEN_FORMAT.format(line=setting.line, path=path) when SecretText().holds_secret(setting.statement), logged at WARNING without the value\n      origin ExtractedRuleOrigin.LINTER, status ExtractedRuleStatus.EXTRACTED, language pack_id\n      sources: [RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path=path, line_start=setting.line, setting=setting.key unless it holds a secret, read_by=pack_id, tool=setting.tool)], where path is the scan's relative POSIX path, never setting.file\n      enforcers: [] when setting.command is None; else [ENFORCER_FORMAT.format(path=path, line=setting.line, command=setting.command)], with NOT_INSTALLED appended when which(<first word of the command>) is None\n      enforced = bool(enforcers)\n\nModule hscaffold.module.adoption.linter.merge.merge:\n  class SettingMerge\n    __init__(self, logger: Optional[Logger] = None) -> None\n    merge(self, rules: Sequence[ExtractedRule]) -> List[ExtractedRule]  rules with the same (language, statement) become one rule: the first's id, statement, origin, status and language; the sources of all of them in order, duplicates dropped; their enforcers in order, duplicates dropped; enforced = bool(enforcers). The order of first appearance is kept (BR-F2-05).\n\nModule hscaffold.module.adoption.linter.extraction.extraction:\n  class LinterExtraction\n    RULE_ID_FORMAT: ClassVar[str] = \"AR-{number:02d}\"\n    HIDDEN_MESSAGE: ClassVar[str] = \"The file {path} could not be read.\"\n    __init__(self, root: Path, rule: Optional[SettingRule] = None, merge: Optional[SettingMerge] = None, logger: Optional[Logger] = None) -> None\n    extract(self, packs: Sequence[Tuple[LanguageFinding, LanguagePack]], first_number: int = 1) -> LinterOutcome  works as follows:\n      For each (finding, pack) in order and each path of finding.config_files, calls pack.read_settings(root / path).\n      SELanguagePackSettingsUnsupportedError gives UnreadFile(path=path, read_by=finding.id, reason=UnreadFileReason.NO_READER, message=error.cause), logged at WARNING.\n      SELanguagePackSettingsUnreadableError gives UnreadFile(..., reason=UnreadFileReason.UNPARSABLE, message=error.cause), logged at WARNING.\n      A cause that SecretText flags becomes HIDDEN_MESSAGE.format(path=path). The other files are still read.\n      Each setting becomes a rule through rule.to_rule(setting, path, finding.id, <provisional id>). The rules then go through merge.merge and are renumbered with RULE_ID_FORMAT from first_number in order.\n      No log line holds a statement or a setting value.\n\nModule hscaffold.module.adoption.linter.view.view:\n  class LinterView\n    RULES_LINE: ClassVar[str] = \"Read {count} rules from the linter and formatter configuration.\"\n    UNREAD_LINE: ClassVar[str] = \"{path}: found, not read by {read_by}. {message}\"\n    __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    display(self, outcome: LinterOutcome) -> None  console.text(RULES_LINE.format(count=...)), then console.line(LineKind.WARNING, UNREAD_LINE.format(...)) per unread file (LineKind as T7.01's ScanView uses it)\n\nModule hscaffold.module.adoption.linter.step.step:\n  class LinterStep(AdoptStep)\n    STAGE: ClassVar[AdoptStage] = AdoptStage.LINTER\n    __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    outcome: LinterOutcome  LinterOutcome() until the run\n    async perform(self) -> None  works as follows:\n      With state.scan None: logs a WARNING and changes nothing.\n      Otherwise it builds each pack of state.scan.languages with registry.get(RegistryKind.LANGUAGE_PACK, finding.id)(), and sets first_number = 1 + the highest number of the AR- ids already in state.rules (1 when there are none).\n      It then sets self.outcome = LinterExtraction(state.root).extract(pairs, first_number) and state.rules = [*state.rules, *outcome.rules], calls LinterView(console).display(outcome), and logs the counts at INFO.\n    Nothing registers it: AdoptStepRegistry finds it in this module, hscaffold.module.adoption.linter.step.step (#415).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Pack setting key, tool and optional command; unsupported-file error",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/extension/pack/settings/setting.py",
      "src/hscaffold/model/extension/pack/settings/exception/__init__.py",
      "src/hscaffold/model/extension/pack/settings/exception/pack_setting_exceptions.py",
      "src/hscaffold/model/extension/pack/exception/__init__.py",
      "src/hscaffold/model/extension/pack/exception/language_pack_errors.py"
    ],
    "brief": "Change the language-pack models so that a pack can tell the engine what a setting is and that a file it found has no reader. K01 wrote the tests.\n\n1. PackSetting:\n   - command becomes Optional[str] = None. None stays None and means no command enforces the setting, as with an .editorconfig value (BR-F2-04).\n   - Add key: Optional[str] = None (the key path of the setting) and tool: Optional[str] = None (the tool whose setting it is).\n   - Each new field gets Field(description=...), a validate_<field> @field_validator(mode=\"before\") with no @classmethod, and its own exception: SEPackSettingInvalidKey and SEPackSettingInvalidTool, in pack_setting_exceptions.py sorted by name after the base and re-exported in the sorted __all__.\n   - Update the class docstring Attributes.\n2. Add SELanguagePackSettingsUnsupportedError(SELanguagePackSettingsUnreadableError) to language_pack_errors.py, right after its parent, with a docstring. Re-export it in the sorted __all__ of hscaffold.model.extension.pack.exception.\n\nDo not touch src/hscaffold/extension/pack/pack.py: T5.11 holds it. The subclass keeps its read_settings contract true.\n\nSpecifications:\n- UC-F2-03: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md\n- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md\n- BR-F2-04: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md\n- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md\n- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md\n\nFollow AGENT.md: models never log, Google docstrings, the message rules of the exception-and-log-messages skill, and no union with |.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.pack.settings.setting (changed, D37 Pydantic model):\nclass PackSetting(BaseModel)\n  model_config = ConfigDict(extra=\"forbid\", frozen=True)  (unchanged)\n  LINE_MIN: ClassVar[int] = 1\n  statement: str  required, stripped, non-empty; else SEPackSettingInvalidStatement\n  file: str  required, relative POSIX path of one file (RelativePath().is_relative(value, allow_root=False)), stripped; else SEPackSettingInvalidFile\n  line: int  required, int >= LINE_MIN, bool refused; else SEPackSettingInvalidLine\n  command: Optional[str] = None  CHANGED from required: None stays None; else a non-empty string, stripped; else SEPackSettingInvalidCommand. None means no command enforces the setting (an .editorconfig value).\n  key: Optional[str] = None  NEW: the key path of the setting (\"tool.ruff.line-length\", \"compilerOptions.strict\"); None stays None; else a non-empty string, stripped; else SEPackSettingInvalidKey\n  tool: Optional[str] = None  NEW: the tool whose setting it is (\"ruff\", \"mypy\", \"editorconfig\", \"eslint\", \"prettier\", \"tsc\"); None stays None; else a non-empty string, stripped; else SEPackSettingInvalidTool\n  validators: validate_statement, validate_file, validate_line, validate_command, validate_key, validate_tool, each @field_validator(<field>, mode=\"before\"), no @classmethod.\n\nModule hscaffold.model.extension.pack.settings.exception (pack_setting_exceptions.py, re-exported by __init__.py in a sorted __all__):\n  SEInvalidPackSettingException(SEInvalidModelException)  existing base, first in the file\n  SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidKey (new), SEPackSettingInvalidLine, SEPackSettingInvalidStatement, SEPackSettingInvalidTool (new): each subclasses SEInvalidPackSettingException, sorted by name, raised as Exc(cause: str, action: str).\n\nModule hscaffold.model.extension.pack.exception (language_pack_errors.py, re-exported by __init__.py in a sorted __all__):\n  class SELanguagePackSettingsUnsupportedError(SELanguagePackSettingsUnreadableError): raised when a configuration file matches a name pattern of the pack and none of its readers reads it. Constructor inherited from SELanguagePackError: (pack_id: str, cause: str, action: str); attributes pack_id, cause, action. Declared right after SELanguagePackSettingsUnreadableError.\n  __all__ = [\"SELanguagePackCommandsRefusedError\", \"SELanguagePackError\", \"SELanguagePackSettingsUnreadableError\", \"SELanguagePackSettingsUnsupportedError\", \"SELanguagePackTargetOutsideError\", \"SELanguagePackToolchainUnknownError\"]",
    "done_when": "`uv run pytest tests/model/extension/pack -n 2` and `uv run pytest tests/extension/pack -n 2` pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` plus `uv run mypy` are clean on the changed files.",
    "interface": "Module hscaffold.model.extension.pack.settings.setting (changed, D37 Pydantic model):\nclass PackSetting(BaseModel)\n  model_config = ConfigDict(extra=\"forbid\", frozen=True)  (unchanged)\n  LINE_MIN: ClassVar[int] = 1\n  statement: str  required, stripped, non-empty; else SEPackSettingInvalidStatement\n  file: str  required, relative POSIX path of one file (RelativePath().is_relative(value, allow_root=False)), stripped; else SEPackSettingInvalidFile\n  line: int  required, int >= LINE_MIN, bool refused; else SEPackSettingInvalidLine\n  command: Optional[str] = None  CHANGED from required: None stays None; else a non-empty string, stripped; else SEPackSettingInvalidCommand. None means no command enforces the setting (an .editorconfig value).\n  key: Optional[str] = None  NEW: the key path of the setting (\"tool.ruff.line-length\", \"compilerOptions.strict\"); None stays None; else a non-empty string, stripped; else SEPackSettingInvalidKey\n  tool: Optional[str] = None  NEW: the tool whose setting it is (\"ruff\", \"mypy\", \"editorconfig\", \"eslint\", \"prettier\", \"tsc\"); None stays None; else a non-empty string, stripped; else SEPackSettingInvalidTool\n  validators: validate_statement, validate_file, validate_line, validate_command, validate_key, validate_tool, each @field_validator(<field>, mode=\"before\"), no @classmethod.\n\nModule hscaffold.model.extension.pack.settings.exception (pack_setting_exceptions.py, re-exported by __init__.py in a sorted __all__):\n  SEInvalidPackSettingException(SEInvalidModelException)  existing base, first in the file\n  SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidKey (new), SEPackSettingInvalidLine, SEPackSettingInvalidStatement, SEPackSettingInvalidTool (new): each subclasses SEInvalidPackSettingException, sorted by name, raised as Exc(cause: str, action: str).\n\nModule hscaffold.model.extension.pack.exception (language_pack_errors.py, re-exported by __init__.py in a sorted __all__):\n  class SELanguagePackSettingsUnsupportedError(SELanguagePackSettingsUnreadableError): raised when a configuration file matches a name pattern of the pack and none of its readers reads it. Constructor inherited from SELanguagePackError: (pack_id: str, cause: str, action: str); attributes pack_id, cause, action. Declared right after SELanguagePackSettingsUnreadableError.\n  __all__ = [\"SELanguagePackCommandsRefusedError\", \"SELanguagePackError\", \"SELanguagePackSettingsUnreadableError\", \"SELanguagePackSettingsUnsupportedError\", \"SELanguagePackTargetOutsideError\", \"SELanguagePackToolchainUnknownError\"]",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "Unread file and linter outcome models",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/linter/__init__.py",
      "src/hscaffold/model/module/adoption/linter/file/__init__.py",
      "src/hscaffold/model/module/adoption/linter/file/enums.py",
      "src/hscaffold/model/module/adoption/linter/file/file.py",
      "src/hscaffold/model/module/adoption/linter/file/exception/__init__.py",
      "src/hscaffold/model/module/adoption/linter/file/exception/unread_file_exceptions.py",
      "src/hscaffold/model/module/adoption/linter/outcome/__init__.py",
      "src/hscaffold/model/module/adoption/linter/outcome/outcome.py",
      "src/hscaffold/model/module/adoption/linter/outcome/exception/__init__.py",
      "src/hscaffold/model/module/adoption/linter/outcome/exception/linter_outcome_exceptions.py"
    ],
    "brief": "Write the models of the linter step of adopt under src/hscaffold/model/module/adoption/linter/. They are what K02's tests pin: UnreadFileReason, UnreadFile, LinterOutcome and their exceptions.\n\nSpecifications:\n- UC-F2-03, alternative flow 2 (\"found, not read\") and error flows 1, 2 and 4 (no secret): docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md\n- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md\n- E-F2-01: docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md\n\nFollow AGENT.md \"Pydantic models\", \"Exceptions\" and the D37/D38 rules of its first section:\n- Field descriptions; validate_<field> validators with mode=\"before\" and no @classmethod.\n- kebab-case keys through the alias generator, as T7.01's ExtractedRule does.\n- Imports only from hscaffold.model and hscaffold.core.exception; no logging.\n- One class per file; the enum in enums.py with @unique and Attributes.\n- Exceptions grouped in <model>_exceptions.py, base first, the others sorted, re-exported in a sorted __all__.\n\nThe model/module/adoption/ package comes from T7.01 (rule/, scan/, state/, step/). Reuse its RelativePath and SecretText, never redefine them. Do not change AdoptState.\n\nInterface (the tests and the code meet on it): Prerequisites (T7.01, never redefined): hscaffold.model.module.adoption.rule.rule.ExtractedRule; hscaffold.model.module.adoption.rule.source.source.RuleSource; hscaffold.model.module.adoption.rule.secret.secret.SecretText with holds_secret(self, text: str) -> bool; hscaffold.model.extension.pack.relative.path.path.RelativePath with is_relative(value, allow_root: bool) -> bool.\n\nModule hscaffold.model.module.adoption.linter.file.enums:\n  @unique class UnreadFileReason(StrEnum): NO_READER = \"no-reader\" (a pack's pattern matches the file and no reader of the pack reads it); UNPARSABLE = \"unparsable\" (a reader could not parse the file).\n\nModule hscaffold.model.module.adoption.linter.file.file:\n  class UnreadFile(BaseModel): a configuration file found and not read (UC-F2-03).\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    path: str  required; relative POSIX path of one file (RelativePath().is_relative(value, allow_root=False)), stripped; else SEUnreadFileInvalidPath\n    read_by: str  required (key \"read-by\"); the id of the pack that found the file; non-empty, stripped; else SEUnreadFileInvalidReadBy\n    reason: UnreadFileReason  required; the enum or its value (stripped); else SEUnreadFileInvalidReason\n    message: str  required; the pack's cause, naming the file and, for UNPARSABLE, the line; non-empty, stripped, and SecretText().holds_secret(text) must be False; else SEUnreadFileInvalidMessage\n    validators: validate_path, validate_read_by, validate_reason, validate_message, each @field_validator(<field>, mode=\"before\"), no @classmethod.\n\nModule hscaffold.model.module.adoption.linter.file.exception (unread_file_exceptions.py; __init__.py re-exports in a sorted __all__):\n  SEInvalidUnreadFileException(SEInvalidModelException) first, then SEUnreadFileInvalidMessage, SEUnreadFileInvalidPath, SEUnreadFileInvalidReadBy, SEUnreadFileInvalidReason, each subclassing it; raised as Exc(cause: str, action: str).\n\nModule hscaffold.model.module.adoption.linter.outcome.outcome:\n  class LinterOutcome(BaseModel): what the linter step of adopt extracted.\n    model_config = the same ConfigDict as UnreadFile\n    rules: List[ExtractedRule] = []  None becomes []; anything but a list or tuple of ExtractedRule or dict raises SELinterOutcomeInvalidRules\n    unread: List[UnreadFile] = []  None becomes []; anything but a list or tuple of UnreadFile or dict raises SELinterOutcomeInvalidUnread\n    validators: validate_rules, validate_unread (mode=\"before\").\n\nModule hscaffold.model.module.adoption.linter.outcome.exception (linter_outcome_exceptions.py; __init__.py re-exports in a sorted __all__):\n  SEInvalidLinterOutcomeException(SEInvalidModelException) first, then SELinterOutcomeInvalidRules, SELinterOutcomeInvalidUnread; raised as Exc(cause: str, action: str).",
    "done_when": "`uv run pytest tests/model/module/adoption/linter -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check` plus `uv run mypy` are clean on the new files.",
    "interface": "Prerequisites (T7.01, never redefined): hscaffold.model.module.adoption.rule.rule.ExtractedRule; hscaffold.model.module.adoption.rule.source.source.RuleSource; hscaffold.model.module.adoption.rule.secret.secret.SecretText with holds_secret(self, text: str) -> bool; hscaffold.model.extension.pack.relative.path.path.RelativePath with is_relative(value, allow_root: bool) -> bool.\n\nModule hscaffold.model.module.adoption.linter.file.enums:\n  @unique class UnreadFileReason(StrEnum): NO_READER = \"no-reader\" (a pack's pattern matches the file and no reader of the pack reads it); UNPARSABLE = \"unparsable\" (a reader could not parse the file).\n\nModule hscaffold.model.module.adoption.linter.file.file:\n  class UnreadFile(BaseModel): a configuration file found and not read (UC-F2-03).\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    path: str  required; relative POSIX path of one file (RelativePath().is_relative(value, allow_root=False)), stripped; else SEUnreadFileInvalidPath\n    read_by: str  required (key \"read-by\"); the id of the pack that found the file; non-empty, stripped; else SEUnreadFileInvalidReadBy\n    reason: UnreadFileReason  required; the enum or its value (stripped); else SEUnreadFileInvalidReason\n    message: str  required; the pack's cause, naming the file and, for UNPARSABLE, the line; non-empty, stripped, and SecretText().holds_secret(text) must be False; else SEUnreadFileInvalidMessage\n    validators: validate_path, validate_read_by, validate_reason, validate_message, each @field_validator(<field>, mode=\"before\"), no @classmethod.\n\nModule hscaffold.model.module.adoption.linter.file.exception (unread_file_exceptions.py; __init__.py re-exports in a sorted __all__):\n  SEInvalidUnreadFileException(SEInvalidModelException) first, then SEUnreadFileInvalidMessage, SEUnreadFileInvalidPath, SEUnreadFileInvalidReadBy, SEUnreadFileInvalidReason, each subclassing it; raised as Exc(cause: str, action: str).\n\nModule hscaffold.model.module.adoption.linter.outcome.outcome:\n  class LinterOutcome(BaseModel): what the linter step of adopt extracted.\n    model_config = the same ConfigDict as UnreadFile\n    rules: List[ExtractedRule] = []  None becomes []; anything but a list or tuple of ExtractedRule or dict raises SELinterOutcomeInvalidRules\n    unread: List[UnreadFile] = []  None becomes []; anything but a list or tuple of UnreadFile or dict raises SELinterOutcomeInvalidUnread\n    validators: validate_rules, validate_unread (mode=\"before\").\n\nModule hscaffold.model.module.adoption.linter.outcome.exception (linter_outcome_exceptions.py; __init__.py re-exports in a sorted __all__):\n  SEInvalidLinterOutcomeException(SEInvalidModelException) first, then SELinterOutcomeInvalidRules, SELinterOutcomeInvalidUnread; raised as Exc(cause: str, action: str).",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Python pack readers of ruff, mypy and .editorconfig",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06"
    ],
    "files": [
      "src/hscaffold/extension/pack/python/python.py",
      "src/hscaffold/extension/pack/python/linter/__init__.py",
      "src/hscaffold/extension/pack/python/linter/linter.py",
      "src/hscaffold/extension/pack/python/linter/reader.py",
      "src/hscaffold/extension/pack/python/linter/source/__init__.py",
      "src/hscaffold/extension/pack/python/linter/source/source.py",
      "src/hscaffold/extension/pack/python/linter/ruff/__init__.py",
      "src/hscaffold/extension/pack/python/linter/ruff/ruff.py",
      "src/hscaffold/extension/pack/python/linter/mypy/__init__.py",
      "src/hscaffold/extension/pack/python/linter/mypy/mypy.py",
      "src/hscaffold/extension/pack/python/linter/editorconfig/__init__.py",
      "src/hscaffold/extension/pack/python/linter/editorconfig/editorconfig.py"
    ],
    "brief": "Give the Python pack its configuration_files and read_settings operations (I-T02-01). New readers in src/hscaffold/extension/pack/python/linter/ read ruff and mypy settings from pyproject.toml, ruff.toml, mypy.ini and setup.cfg, and line length from .editorconfig. Each setting keeps its line number. pytest.ini is a known pattern with no reader yet. K03 wrote the tests.\n\nSpecifications:\n- UC-F2-03, main flow steps 1-6, alternative flows 1-3, error flows 1, 2 and 4, and \"Parsers handle TOML, INI...\": docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md\n- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md\n- BR-F2-05: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md\n- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md\n- REQ-T02-02: docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md\n- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md\n- docs/technical/interfaces/language-pack.md\n\nModel the readers on the TypeScript pack's src/hscaffold/extension/pack/typescript/settings/reader.py. Use only the standard library: tomllib for TOML values and configparser for INI; .editorconfig may have keys before any section. Use KeyLines to find the 1-based line of each key.\n\nTOML error lines: Python 3.11 to 3.13 put \"(at line N, column M)\" in the TOMLDecodeError message, and 3.14 adds lineno. Read the line from whichever is present, and never put a file value in a cause or a log.\n\nA value holding a secret (SecretText of T7.01) is shown as its key name (REQ-T08-03 via UC-F2-03 error flow 4). Do not import another pack (pack-adapter-imports rule).\n\nWhat else to follow:\n- PythonPack keeps its other operations unchanged. Update the Notes of its docstring, which still says adoption settings come later.\n- AGENT.md: one class per file, at most five Python files per folder, loggers stored by each class, lazy log arguments, ERROR logged just before each raise, Google docstrings, ClassVar constants, no module-level code.\n\nInterface (the tests and the code meet on it): Prerequisites (K06): PackSetting(statement: str, file: str, line: int, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None) of hscaffold.model.extension.pack.settings.setting. SELanguagePackSettingsUnreadableError and its subclass SELanguagePackSettingsUnsupportedError from hscaffold.model.extension.pack.exception, both built as (pack_id: str, cause: str, action: str) with attributes pack_id, cause, action. Prerequisite (T7.01): SecretText of hscaffold.model.module.adoption.rule.secret.secret, holds_secret(self, text: str) -> bool.\n\nModule hscaffold.extension.pack.python.linter.reader:\n  class PythonSettingReader(ABC)\n    PACK_ID: ClassVar[str] = \"python\"\n    __init__(self, logger: Optional[Logger] = None) -> None\n    _name(self, file: Path) -> str  the POSIX path of a relative file, the base name of an absolute one\n    _lines(self, file: Path) -> List[str]  UTF-8 with a byte-order mark accepted; raises SELanguagePackSettingsUnreadableError (line 1) when the file cannot be read or decoded\n    _unreadable(self, file: Path, line: int) -> SELanguagePackSettingsUnreadableError  cause f\"The file {name} cannot be parsed at line {line}.\", never a value of the file\n    _shown(self, key: str, value: str) -> str  the value, or the key when SecretText().holds_secret(value)\n    accepts(self, name: str) -> bool  abstract\n    settings_of(self, file: Path) -> List[PackSetting]  abstract; raises SELanguagePackSettingsUnreadableError\n\nModule hscaffold.extension.pack.python.linter.source.source:\n  class KeyLines\n    __init__(self, lines: Sequence[str], logger: Optional[Logger] = None) -> None\n    line_of(self, section: str, key: str) -> int  the 1-based line of key (bare, quoted or dotted) under the TOML table or INI section named section (\"\" for the top level); 1 when not found\n\nModule hscaffold.extension.pack.python.linter.ruff.ruff:\n  class RuffSettingReader(PythonSettingReader)\n    COMMAND: ClassVar[str] = \"uv run ruff check\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"ruff.toml\", \".ruff.toml\")\n    accepts(self, name: str) -> bool  name in NAMES\n    settings_of(self, file: Path) -> List[PackSetting]  reads [tool.ruff] of pyproject.toml, or the top level of ruff.toml and .ruff.toml, with tomllib. A TOML syntax error raises SELanguagePackSettingsUnreadableError naming the file and the line of the error. Gives at least:\n      line-length = N: statement \"Lines are at most N characters.\", key \"tool.ruff.line-length\" in pyproject.toml or \"line-length\" in ruff.toml, tool \"ruff\", command COMMAND, the line of the key\n      each code of select and extend-select (under lint or the legacy top level): statement \"Ruff rule family {CODE} is enforced.\" with CODE through _shown, key as written (\"tool.ruff.lint.select\"), tool \"ruff\", command COMMAND, the line of the key\n      never a setting for per-file-ignores, exclude, extend-exclude, include, src, cache-dir or namespace-packages; a pyproject.toml without [tool.ruff] gives []\n\nModule hscaffold.extension.pack.python.linter.mypy.mypy:\n  class MypySettingReader(PythonSettingReader)\n    COMMAND: ClassVar[str] = \"uv run mypy\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"mypy.ini\", \".mypy.ini\", \"setup.cfg\")\n    accepts(self, name: str) -> bool  name in NAMES\n    settings_of(self, file: Path) -> List[PackSetting]  reads [tool.mypy] of pyproject.toml (tomllib) or the [mypy] section of the INI files (configparser). strict = true gives statement \"Python code passes mypy in strict mode.\", key \"tool.mypy.strict\" or \"mypy.strict\", tool \"mypy\", command COMMAND and the line of the key. Other boolean checks set to true may give \"Mypy option {key} is on.\". Never per-module sections ([mypy-*], [[tool.mypy.overrides]]), and never files, exclude, mypy_path, cache_dir or plugins. A syntax error raises SELanguagePackSettingsUnreadableError with the line.\n\nModule hscaffold.extension.pack.python.linter.editorconfig.editorconfig:\n  class EditorConfigSettingReader(PythonSettingReader)\n    NAMES: ClassVar[Tuple[str, ...]] = (\".editorconfig\",)\n    accepts(self, name: str) -> bool  name in NAMES\n    settings_of(self, file: Path) -> List[PackSetting]  in a section whose glob covers Python files (\"*\", \"*.py\", \"*.{py,pyi}\"), max_line_length = N gives statement \"Lines are at most N characters.\", key \"[<section>].max_line_length\", tool \"editorconfig\", command None and the line of the key\n\nModule hscaffold.extension.pack.python.linter.linter:\n  class PythonLinter\n    PACK_ID: ClassVar[str] = \"python\"\n    PATTERNS: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"ruff.toml\", \".ruff.toml\", \"mypy.ini\", \".mypy.ini\", \"setup.cfg\", \".editorconfig\", \"pytest.ini\")\n    __init__(self, logger: Optional[Logger] = None) -> None  readers: List[PythonSettingReader] = [RuffSettingReader(), MypySettingReader(), EditorConfigSettingReader()]\n    config_files(self) -> List[str]  list(PATTERNS)\n    read_settings(self, file: Path) -> List[PackSetting]  returns [] for a base name no pattern matches (fnmatch). Raises SELanguagePackSettingsUnsupportedError(\"python\", f\"The file {name} has no reader in the python pack.\", <action>) for a matched name no reader accepts (pytest.ini). Otherwise returns the settings of every accepting reader, in reader order (pyproject.toml: ruff then mypy). A parse error propagates as SELanguagePackSettingsUnreadableError.\n\nModule hscaffold.extension.pack.python.python, class PythonPack(LanguagePack) (changed):\n  linter: PythonLinter  an attribute set in __init__\n  config_files(self) -> List[str]  self.linter.config_files()\n  read_settings(self, file: Path) -> List[PackSetting]  self.linter.read_settings(file)",
    "done_when": "`uv run pytest tests/extension/pack/python -n 2` and `uv run pytest tests/contract -n 2` pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` plus `uv run mypy` are clean on the changed files.",
    "interface": "Prerequisites (K06): PackSetting(statement: str, file: str, line: int, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None) of hscaffold.model.extension.pack.settings.setting. SELanguagePackSettingsUnreadableError and its subclass SELanguagePackSettingsUnsupportedError from hscaffold.model.extension.pack.exception, both built as (pack_id: str, cause: str, action: str) with attributes pack_id, cause, action. Prerequisite (T7.01): SecretText of hscaffold.model.module.adoption.rule.secret.secret, holds_secret(self, text: str) -> bool.\n\nModule hscaffold.extension.pack.python.linter.reader:\n  class PythonSettingReader(ABC)\n    PACK_ID: ClassVar[str] = \"python\"\n    __init__(self, logger: Optional[Logger] = None) -> None\n    _name(self, file: Path) -> str  the POSIX path of a relative file, the base name of an absolute one\n    _lines(self, file: Path) -> List[str]  UTF-8 with a byte-order mark accepted; raises SELanguagePackSettingsUnreadableError (line 1) when the file cannot be read or decoded\n    _unreadable(self, file: Path, line: int) -> SELanguagePackSettingsUnreadableError  cause f\"The file {name} cannot be parsed at line {line}.\", never a value of the file\n    _shown(self, key: str, value: str) -> str  the value, or the key when SecretText().holds_secret(value)\n    accepts(self, name: str) -> bool  abstract\n    settings_of(self, file: Path) -> List[PackSetting]  abstract; raises SELanguagePackSettingsUnreadableError\n\nModule hscaffold.extension.pack.python.linter.source.source:\n  class KeyLines\n    __init__(self, lines: Sequence[str], logger: Optional[Logger] = None) -> None\n    line_of(self, section: str, key: str) -> int  the 1-based line of key (bare, quoted or dotted) under the TOML table or INI section named section (\"\" for the top level); 1 when not found\n\nModule hscaffold.extension.pack.python.linter.ruff.ruff:\n  class RuffSettingReader(PythonSettingReader)\n    COMMAND: ClassVar[str] = \"uv run ruff check\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"ruff.toml\", \".ruff.toml\")\n    accepts(self, name: str) -> bool  name in NAMES\n    settings_of(self, file: Path) -> List[PackSetting]  reads [tool.ruff] of pyproject.toml, or the top level of ruff.toml and .ruff.toml, with tomllib. A TOML syntax error raises SELanguagePackSettingsUnreadableError naming the file and the line of the error. Gives at least:\n      line-length = N: statement \"Lines are at most N characters.\", key \"tool.ruff.line-length\" in pyproject.toml or \"line-length\" in ruff.toml, tool \"ruff\", command COMMAND, the line of the key\n      each code of select and extend-select (under lint or the legacy top level): statement \"Ruff rule family {CODE} is enforced.\" with CODE through _shown, key as written (\"tool.ruff.lint.select\"), tool \"ruff\", command COMMAND, the line of the key\n      never a setting for per-file-ignores, exclude, extend-exclude, include, src, cache-dir or namespace-packages; a pyproject.toml without [tool.ruff] gives []\n\nModule hscaffold.extension.pack.python.linter.mypy.mypy:\n  class MypySettingReader(PythonSettingReader)\n    COMMAND: ClassVar[str] = \"uv run mypy\"\n    NAMES: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"mypy.ini\", \".mypy.ini\", \"setup.cfg\")\n    accepts(self, name: str) -> bool  name in NAMES\n    settings_of(self, file: Path) -> List[PackSetting]  reads [tool.mypy] of pyproject.toml (tomllib) or the [mypy] section of the INI files (configparser). strict = true gives statement \"Python code passes mypy in strict mode.\", key \"tool.mypy.strict\" or \"mypy.strict\", tool \"mypy\", command COMMAND and the line of the key. Other boolean checks set to true may give \"Mypy option {key} is on.\". Never per-module sections ([mypy-*], [[tool.mypy.overrides]]), and never files, exclude, mypy_path, cache_dir or plugins. A syntax error raises SELanguagePackSettingsUnreadableError with the line.\n\nModule hscaffold.extension.pack.python.linter.editorconfig.editorconfig:\n  class EditorConfigSettingReader(PythonSettingReader)\n    NAMES: ClassVar[Tuple[str, ...]] = (\".editorconfig\",)\n    accepts(self, name: str) -> bool  name in NAMES\n    settings_of(self, file: Path) -> List[PackSetting]  in a section whose glob covers Python files (\"*\", \"*.py\", \"*.{py,pyi}\"), max_line_length = N gives statement \"Lines are at most N characters.\", key \"[<section>].max_line_length\", tool \"editorconfig\", command None and the line of the key\n\nModule hscaffold.extension.pack.python.linter.linter:\n  class PythonLinter\n    PACK_ID: ClassVar[str] = \"python\"\n    PATTERNS: ClassVar[Tuple[str, ...]] = (\"pyproject.toml\", \"ruff.toml\", \".ruff.toml\", \"mypy.ini\", \".mypy.ini\", \"setup.cfg\", \".editorconfig\", \"pytest.ini\")\n    __init__(self, logger: Optional[Logger] = None) -> None  readers: List[PythonSettingReader] = [RuffSettingReader(), MypySettingReader(), EditorConfigSettingReader()]\n    config_files(self) -> List[str]  list(PATTERNS)\n    read_settings(self, file: Path) -> List[PackSetting]  returns [] for a base name no pattern matches (fnmatch). Raises SELanguagePackSettingsUnsupportedError(\"python\", f\"The file {name} has no reader in the python pack.\", <action>) for a matched name no reader accepts (pytest.ini). Otherwise returns the settings of every accepting reader, in reader order (pyproject.toml: ruff then mypy). A parse error propagates as SELanguagePackSettingsUnreadableError.\n\nModule hscaffold.extension.pack.python.python, class PythonPack(LanguagePack) (changed):\n  linter: PythonLinter  an attribute set in __init__\n  config_files(self) -> List[str]  self.linter.config_files()\n  read_settings(self, file: Path) -> List[PackSetting]  self.linter.read_settings(file)",
    "wave": 3
  },
  {
    "id": "K09",
    "title": "TypeScript pack linter: patterns, no-reader refusal, keys and secrets",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K06"
    ],
    "files": [
      "src/hscaffold/extension/pack/typescript/typescript.py",
      "src/hscaffold/extension/pack/typescript/linter/__init__.py",
      "src/hscaffold/extension/pack/typescript/linter/linter.py",
      "src/hscaffold/extension/pack/typescript/settings/reader.py",
      "src/hscaffold/extension/pack/typescript/settings/eslint.py",
      "src/hscaffold/extension/pack/typescript/settings/prettier.py",
      "src/hscaffold/extension/pack/typescript/settings/tsconfig.py"
    ],
    "brief": "Prepare the TypeScript pack's reading of its tools' configuration for adopt. K04 wrote the tests.\n\n1. Add src/hscaffold/extension/pack/typescript/linter/linter.py with TypeScriptLinter. It holds the patterns, including ESLint and Prettier files no reader parses yet, and the three existing readers. It refuses a matched file no reader accepts with SELanguagePackSettingsUnsupportedError.\n2. TypeScriptPack delegates config_files and read_settings to it. Its CONFIG_PATTERNS becomes TypeScriptLinter.PATTERNS, and the readers attribute is replaced by linter.\n3. The ESLint, Prettier and tsconfig readers set key and tool on each PackSetting and show a value that SecretText flags as its key name, through a new SettingReader._shown.\n4. tsconfig strict: true gives \"TypeScript compiles in strict mode.\", and path-only options give no setting (UC-F2-03 step 6).\n\nSpecifications:\n- UC-F2-03: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md\n- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md\n- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md\n- REQ-T02-03: docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md\n- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md\n- docs/technical/interfaces/language-pack.md\n\nDo not import another pack. Never put a file value in a cause or a log.\n\nAGENT.md applies: one class per file, loggers stored by each class, lazy log arguments, ERROR logged just before raise, Google docstrings, async after sync.\n\nInterface (the tests and the code meet on it): Prerequisites (K06): PackSetting(statement: str, file: str, line: int, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None) of hscaffold.model.extension.pack.settings.setting. SELanguagePackSettingsUnreadableError and its subclass SELanguagePackSettingsUnsupportedError from hscaffold.model.extension.pack.exception, built as (pack_id: str, cause: str, action: str). Prerequisite (T7.01): SecretText of hscaffold.model.module.adoption.rule.secret.secret, holds_secret(self, text: str) -> bool.\n\nModule hscaffold.extension.pack.typescript.linter.linter:\n  class TypeScriptLinter\n    PACK_ID: ClassVar[str] = \"typescript\"\n    PATTERNS: ClassVar[Tuple[str, ...]] = (\"eslint.config.*\", \".eslintrc\", \".eslintrc.*\", \".prettierrc\", \".prettierrc.*\", \"prettier.config.*\", \"tsconfig.json\", \"tsconfig.*.json\")\n    __init__(self, logger: Optional[Logger] = None) -> None  readers: List[SettingReader] = [EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]\n    config_files(self) -> List[str]  list(PATTERNS)\n    read_settings(self, file: Path) -> List[PackSetting]  returns [] for a base name no pattern matches (vite.config.ts). Raises SELanguagePackSettingsUnsupportedError(\"typescript\", f\"The file {name} has no reader in the typescript pack.\", <action>) for a matched name no reader accepts (.eslintrc.js, .prettierrc.toml, prettier.config.js). Otherwise returns the settings of the first reader that accepts it; a parse error propagates as SELanguagePackSettingsUnreadableError.\n\nModule hscaffold.extension.pack.typescript.typescript, class TypeScriptPack(LanguagePack) (changed):\n  CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = TypeScriptLinter.PATTERNS\n  linter: TypeScriptLinter  replaces the readers attribute\n  config_files(self) -> List[str]  self.linter.config_files()\n  read_settings(self, file: Path) -> List[PackSetting]  self.linter.read_settings(file)\n\nModule hscaffold.extension.pack.typescript.settings.reader, class SettingReader(ABC) (changed): adds _shown(self, key: str, value: str) -> str, which returns the value, or the key when SecretText().holds_secret(value).\n\nReaders (changed). Every PackSetting now carries key and tool, and no statement holds a value that SecretText flags; such a value is shown as its key:\n  hscaffold.extension.pack.typescript.settings.eslint.EslintSettingReader: key \"rules.<rule>\", tool \"eslint\", statement \"ESLint rule {rule} is set to {severity}.\" with the rule name through _shown, command \"pnpm run lint\".\n  hscaffold.extension.pack.typescript.settings.prettier.PrettierSettingReader: key \"<option>\", tool \"prettier\", statement \"Prettier option {key} is {value}.\" with value = _shown(key, json.dumps(value)).\n  hscaffold.extension.pack.typescript.settings.tsconfig.TsconfigSettingReader: key \"compilerOptions.<option>\", tool \"tsc\". strict: true gives \"TypeScript compiles in strict mode.\"; other options give \"TypeScript compiler option {key} is {value}.\" with value through _shown. outDir, rootDir, baseUrl, paths, declarationDir, tsBuildInfoFile, typeRoots and plugins give no setting.",
    "done_when": "`uv run pytest tests/extension/pack/typescript -n 2` and `uv run pytest tests/contract -n 2` pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` plus `uv run mypy` are clean on the changed files.",
    "interface": "Prerequisites (K06): PackSetting(statement: str, file: str, line: int, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None) of hscaffold.model.extension.pack.settings.setting. SELanguagePackSettingsUnreadableError and its subclass SELanguagePackSettingsUnsupportedError from hscaffold.model.extension.pack.exception, built as (pack_id: str, cause: str, action: str). Prerequisite (T7.01): SecretText of hscaffold.model.module.adoption.rule.secret.secret, holds_secret(self, text: str) -> bool.\n\nModule hscaffold.extension.pack.typescript.linter.linter:\n  class TypeScriptLinter\n    PACK_ID: ClassVar[str] = \"typescript\"\n    PATTERNS: ClassVar[Tuple[str, ...]] = (\"eslint.config.*\", \".eslintrc\", \".eslintrc.*\", \".prettierrc\", \".prettierrc.*\", \"prettier.config.*\", \"tsconfig.json\", \"tsconfig.*.json\")\n    __init__(self, logger: Optional[Logger] = None) -> None  readers: List[SettingReader] = [EslintSettingReader(), PrettierSettingReader(), TsconfigSettingReader()]\n    config_files(self) -> List[str]  list(PATTERNS)\n    read_settings(self, file: Path) -> List[PackSetting]  returns [] for a base name no pattern matches (vite.config.ts). Raises SELanguagePackSettingsUnsupportedError(\"typescript\", f\"The file {name} has no reader in the typescript pack.\", <action>) for a matched name no reader accepts (.eslintrc.js, .prettierrc.toml, prettier.config.js). Otherwise returns the settings of the first reader that accepts it; a parse error propagates as SELanguagePackSettingsUnreadableError.\n\nModule hscaffold.extension.pack.typescript.typescript, class TypeScriptPack(LanguagePack) (changed):\n  CONFIG_PATTERNS: ClassVar[Tuple[str, ...]] = TypeScriptLinter.PATTERNS\n  linter: TypeScriptLinter  replaces the readers attribute\n  config_files(self) -> List[str]  self.linter.config_files()\n  read_settings(self, file: Path) -> List[PackSetting]  self.linter.read_settings(file)\n\nModule hscaffold.extension.pack.typescript.settings.reader, class SettingReader(ABC) (changed): adds _shown(self, key: str, value: str) -> str, which returns the value, or the key when SecretText().holds_secret(value).\n\nReaders (changed). Every PackSetting now carries key and tool, and no statement holds a value that SecretText flags; such a value is shown as its key:\n  hscaffold.extension.pack.typescript.settings.eslint.EslintSettingReader: key \"rules.<rule>\", tool \"eslint\", statement \"ESLint rule {rule} is set to {severity}.\" with the rule name through _shown, command \"pnpm run lint\".\n  hscaffold.extension.pack.typescript.settings.prettier.PrettierSettingReader: key \"<option>\", tool \"prettier\", statement \"Prettier option {key} is {value}.\" with value = _shown(key, json.dumps(value)).\n  hscaffold.extension.pack.typescript.settings.tsconfig.TsconfigSettingReader: key \"compilerOptions.<option>\", tool \"tsc\". strict: true gives \"TypeScript compiles in strict mode.\"; other options give \"TypeScript compiler option {key} is {value}.\" with value through _shown. outDir, rootDir, baseUrl, paths, declarationDir, tsBuildInfoFile, typeRoots and plugins give no setting.",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "The linter step of adopt: rules, merge, extraction, view and step",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K06",
      "K07",
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/adoption/linter/__init__.py",
      "src/hscaffold/module/adoption/linter/rule/__init__.py",
      "src/hscaffold/module/adoption/linter/rule/rule.py",
      "src/hscaffold/module/adoption/linter/merge/__init__.py",
      "src/hscaffold/module/adoption/linter/merge/merge.py",
      "src/hscaffold/module/adoption/linter/extraction/__init__.py",
      "src/hscaffold/module/adoption/linter/extraction/extraction.py",
      "src/hscaffold/module/adoption/linter/view/__init__.py",
      "src/hscaffold/module/adoption/linter/view/view.py",
      "src/hscaffold/module/adoption/linter/step/__init__.py",
      "src/hscaffold/module/adoption/linter/step/step.py"
    ],
    "brief": "Write the engine's linter step of adopt in src/hscaffold/module/adoption/linter/:\n- SettingRule turns one PackSetting into an ExtractedRule (E-F2-01) with its RuleSource (E-F2-02). The citation is the scan's relative path and the setting's line (BR-F2-02). The enforcer is the setting with its command; there is no enforcer when the command is None (BR-F2-04); a command whose program is missing gets the \"tool not installed\" mark.\n- SettingMerge makes one rule of the same rule from several sources (BR-F2-05).\n- LinterExtraction asks each found pack to read each configuration file the scan listed. It keeps the other files when one fails and lists the files found and not read. It lets no secret through to a rule, an UnreadFile or a log.\n- LinterView prints the count and the unread files.\n- LinterStep(AdoptStep) with STAGE AdoptStage.LINTER ties them to AdoptState.\n\nK05 wrote the tests: unit tests plus step/test_acceptance.py, which runs the scan and this step on sample projects with the real packs of K08 and K09. Adding a reader to a pack must need no change here (REQ-T02-01), so no pack or tool name is written in this module.\n\nSpecifications:\n- UC-F2-03: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md\n- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md\n- BR-F2-04: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md\n- BR-F2-05: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md\n- E-F2-01: docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md\n- E-F2-02: docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md\n- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md\n- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md\n\nLayers (D54): module may use engine, extension, core and model.\n\nDo not change src/hscaffold/module/adoption/step/registry/registry.py, tests/module/adoption/step/registry/test_registry.py, tests/module/adoption/flow/test_flow.py or AdoptState: the registry finds each stage's step in `hscaffold.module.adoption.<stage>.step.step` (#415), and T7.01's registry and flow tests give their steps explicitly. The default flow of `hscaffold adopt` now runs this step after the scan, so tests/command/adoption must keep passing.\n\nAGENT.md applies:\n- LinterStep is an AsyncRunnable built through T7.01's step factory in src/, and directly in tests.\n- One class per file; loggers stored by each class; lazy log arguments; WARNING for each unread file; ERROR just before each raise.\n- Never log a statement or a value.\n- Google docstrings; async methods after sync ones.\n\nInterface (the tests and the code meet on it): Prerequisites (T7.01, never redefined):\n- hscaffold.module.adoption.step.step.AdoptStep(AsyncRunnable): __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None); attributes STAGE, state, console, registry, exit_code; abstract async perform(self) -> None.\n- AdoptStage.LINTER of hscaffold.model.module.adoption.step.enums.\n- AdoptState(root: Path, scan: Optional[ScanResult] = None, rules: List[ExtractedRule] = []) of hscaffold.model.module.adoption.state.state, with validate_assignment.\n- ScanResult of hscaffold.model.module.adoption.scan.result.result, with languages: List[LanguageFinding].\n- LanguageFinding(id, name, folders, package_manager, config_files: List[str]) of hscaffold.model.module.adoption.scan.language.language.\n- ExtractedRule (id matches AR-\\d{2,}, statement, origin, status, sources, enforcers, enforced, language) of hscaffold.model.module.adoption.rule.rule.\n- ExtractedRuleOrigin.LINTER and ExtractedRuleStatus.EXTRACTED of hscaffold.model.module.adoption.rule.enums.\n- RuleSource(kind, path, line_start, line_end, setting, excerpt, read_by, tool) of hscaffold.model.module.adoption.rule.source.source, and RuleSourceKind.LINTER_CONFIG of its enums.\n- SecretText().holds_secret(text: str) -> bool of hscaffold.model.module.adoption.rule.secret.secret.\n- ScanStep of hscaffold.module.adoption.scan.step.step.\n- Registry.get(RegistryKind.LANGUAGE_PACK, name) -> type of hscaffold.extension.registry.registry.\n- LanguagePack of hscaffold.extension.pack.pack, with config_files() -> List[str] and read_settings(file: Path) -> List[PackSetting].\n- TerminalConsole of hscaffold.core.terminal.output.console.console.\n\nPrerequisites (K06): PackSetting(statement, file, line, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None). SELanguagePackSettingsUnreadableError and SELanguagePackSettingsUnsupportedError (its subclass) from hscaffold.model.extension.pack.exception, built as (pack_id, cause, action), with attributes cause and action.\n\nPrerequisites (K07): UnreadFile(path: str, read_by: str, reason: UnreadFileReason, message: str) of hscaffold.model.module.adoption.linter.file.file; UnreadFileReason.NO_READER (\"no-reader\") and UNPARSABLE (\"unparsable\") of hscaffold.model.module.adoption.linter.file.enums; LinterOutcome(rules: List[ExtractedRule] = [], unread: List[UnreadFile] = []) of hscaffold.model.module.adoption.linter.outcome.outcome.\n\nModule hscaffold.module.adoption.linter.rule.rule:\n  class SettingRule\n    ENFORCER_FORMAT: ClassVar[str] = \"{path} line {line}: {command}\"\n    NOT_INSTALLED: ClassVar[str] = \" (tool not installed)\"\n    HIDDEN_FORMAT: ClassVar[str] = \"The setting on line {line} of {path} holds a value that is not shown.\"\n    __init__(self, which: Optional[Callable[[str], Optional[str]]] = None, logger: Optional[Logger] = None) -> None  which defaults to shutil.which\n    to_rule(self, setting: PackSetting, path: str, pack_id: str, rule_id: str) -> ExtractedRule  builds:\n      id rule_id\n      statement: setting.statement, or HIDDEN_FORMAT.format(line=setting.line, path=path) when SecretText().holds_secret(setting.statement), logged at WARNING without the value\n      origin ExtractedRuleOrigin.LINTER, status ExtractedRuleStatus.EXTRACTED, language pack_id\n      sources: [RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path=path, line_start=setting.line, setting=setting.key unless it holds a secret, read_by=pack_id, tool=setting.tool)], where path is the scan's relative POSIX path, never setting.file\n      enforcers: [] when setting.command is None; else [ENFORCER_FORMAT.format(path=path, line=setting.line, command=setting.command)], with NOT_INSTALLED appended when which(<first word of the command>) is None\n      enforced = bool(enforcers)\n\nModule hscaffold.module.adoption.linter.merge.merge:\n  class SettingMerge\n    __init__(self, logger: Optional[Logger] = None) -> None\n    merge(self, rules: Sequence[ExtractedRule]) -> List[ExtractedRule]  rules with the same (language, statement) become one rule: the first's id, statement, origin, status and language; the sources of all of them in order, duplicates dropped; their enforcers in order, duplicates dropped; enforced = bool(enforcers). The order of first appearance is kept (BR-F2-05).\n\nModule hscaffold.module.adoption.linter.extraction.extraction:\n  class LinterExtraction\n    RULE_ID_FORMAT: ClassVar[str] = \"AR-{number:02d}\"\n    HIDDEN_MESSAGE: ClassVar[str] = \"The file {path} could not be read.\"\n    __init__(self, root: Path, rule: Optional[SettingRule] = None, merge: Optional[SettingMerge] = None, logger: Optional[Logger] = None) -> None\n    extract(self, packs: Sequence[Tuple[LanguageFinding, LanguagePack]], first_number: int = 1) -> LinterOutcome  works as follows:\n      For each (finding, pack) in order and each path of finding.config_files, calls pack.read_settings(root / path).\n      SELanguagePackSettingsUnsupportedError gives UnreadFile(path=path, read_by=finding.id, reason=UnreadFileReason.NO_READER, message=error.cause), logged at WARNING.\n      SELanguagePackSettingsUnreadableError gives UnreadFile(..., reason=UnreadFileReason.UNPARSABLE, message=error.cause), logged at WARNING.\n      A cause that SecretText flags becomes HIDDEN_MESSAGE.format(path=path). The other files are still read.\n      Each setting becomes a rule through rule.to_rule(setting, path, finding.id, <provisional id>). The rules then go through merge.merge and are renumbered with RULE_ID_FORMAT from first_number in order.\n      No log line holds a statement or a setting value.\n\nModule hscaffold.module.adoption.linter.view.view:\n  class LinterView\n    RULES_LINE: ClassVar[str] = \"Read {count} rules from the linter and formatter configuration.\"\n    UNREAD_LINE: ClassVar[str] = \"{path}: found, not read by {read_by}. {message}\"\n    __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    display(self, outcome: LinterOutcome) -> None  console.text(RULES_LINE.format(count=...)), then console.line(LineKind.WARNING, UNREAD_LINE.format(...)) per unread file (LineKind as T7.01's ScanView uses it)\n\nModule hscaffold.module.adoption.linter.step.step:\n  class LinterStep(AdoptStep)\n    STAGE: ClassVar[AdoptStage] = AdoptStage.LINTER\n    __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    outcome: LinterOutcome  LinterOutcome() until the run\n    async perform(self) -> None  works as follows:\n      With state.scan None: logs a WARNING and changes nothing.\n      Otherwise it builds each pack of state.scan.languages with registry.get(RegistryKind.LANGUAGE_PACK, finding.id)(), and sets first_number = 1 + the highest number of the AR- ids already in state.rules (1 when there are none).\n      It then sets self.outcome = LinterExtraction(state.root).extract(pairs, first_number) and state.rules = [*state.rules, *outcome.rules], calls LinterView(console).display(outcome), and logs the counts at INFO.\n    Nothing registers it: AdoptStepRegistry finds it in this module, hscaffold.module.adoption.linter.step.step (#415).",
    "done_when": "`uv run pytest tests/module/adoption tests/command/adoption -n 2` passes, including tests/module/adoption/linter/step/test_acceptance.py and T7.01's unchanged adoption tests. `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` plus `uv run mypy` are clean on src/hscaffold/module/adoption/linter.",
    "interface": "Prerequisites (T7.01, never redefined):\n- hscaffold.module.adoption.step.step.AdoptStep(AsyncRunnable): __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None); attributes STAGE, state, console, registry, exit_code; abstract async perform(self) -> None.\n- AdoptStage.LINTER of hscaffold.model.module.adoption.step.enums.\n- AdoptState(root: Path, scan: Optional[ScanResult] = None, rules: List[ExtractedRule] = []) of hscaffold.model.module.adoption.state.state, with validate_assignment.\n- ScanResult of hscaffold.model.module.adoption.scan.result.result, with languages: List[LanguageFinding].\n- LanguageFinding(id, name, folders, package_manager, config_files: List[str]) of hscaffold.model.module.adoption.scan.language.language.\n- ExtractedRule (id matches AR-\\d{2,}, statement, origin, status, sources, enforcers, enforced, language) of hscaffold.model.module.adoption.rule.rule.\n- ExtractedRuleOrigin.LINTER and ExtractedRuleStatus.EXTRACTED of hscaffold.model.module.adoption.rule.enums.\n- RuleSource(kind, path, line_start, line_end, setting, excerpt, read_by, tool) of hscaffold.model.module.adoption.rule.source.source, and RuleSourceKind.LINTER_CONFIG of its enums.\n- SecretText().holds_secret(text: str) -> bool of hscaffold.model.module.adoption.rule.secret.secret.\n- ScanStep of hscaffold.module.adoption.scan.step.step.\n- Registry.get(RegistryKind.LANGUAGE_PACK, name) -> type of hscaffold.extension.registry.registry.\n- LanguagePack of hscaffold.extension.pack.pack, with config_files() -> List[str] and read_settings(file: Path) -> List[PackSetting].\n- TerminalConsole of hscaffold.core.terminal.output.console.console.\n\nPrerequisites (K06): PackSetting(statement, file, line, command: Optional[str] = None, key: Optional[str] = None, tool: Optional[str] = None). SELanguagePackSettingsUnreadableError and SELanguagePackSettingsUnsupportedError (its subclass) from hscaffold.model.extension.pack.exception, built as (pack_id, cause, action), with attributes cause and action.\n\nPrerequisites (K07): UnreadFile(path: str, read_by: str, reason: UnreadFileReason, message: str) of hscaffold.model.module.adoption.linter.file.file; UnreadFileReason.NO_READER (\"no-reader\") and UNPARSABLE (\"unparsable\") of hscaffold.model.module.adoption.linter.file.enums; LinterOutcome(rules: List[ExtractedRule] = [], unread: List[UnreadFile] = []) of hscaffold.model.module.adoption.linter.outcome.outcome.\n\nModule hscaffold.module.adoption.linter.rule.rule:\n  class SettingRule\n    ENFORCER_FORMAT: ClassVar[str] = \"{path} line {line}: {command}\"\n    NOT_INSTALLED: ClassVar[str] = \" (tool not installed)\"\n    HIDDEN_FORMAT: ClassVar[str] = \"The setting on line {line} of {path} holds a value that is not shown.\"\n    __init__(self, which: Optional[Callable[[str], Optional[str]]] = None, logger: Optional[Logger] = None) -> None  which defaults to shutil.which\n    to_rule(self, setting: PackSetting, path: str, pack_id: str, rule_id: str) -> ExtractedRule  builds:\n      id rule_id\n      statement: setting.statement, or HIDDEN_FORMAT.format(line=setting.line, path=path) when SecretText().holds_secret(setting.statement), logged at WARNING without the value\n      origin ExtractedRuleOrigin.LINTER, status ExtractedRuleStatus.EXTRACTED, language pack_id\n      sources: [RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path=path, line_start=setting.line, setting=setting.key unless it holds a secret, read_by=pack_id, tool=setting.tool)], where path is the scan's relative POSIX path, never setting.file\n      enforcers: [] when setting.command is None; else [ENFORCER_FORMAT.format(path=path, line=setting.line, command=setting.command)], with NOT_INSTALLED appended when which(<first word of the command>) is None\n      enforced = bool(enforcers)\n\nModule hscaffold.module.adoption.linter.merge.merge:\n  class SettingMerge\n    __init__(self, logger: Optional[Logger] = None) -> None\n    merge(self, rules: Sequence[ExtractedRule]) -> List[ExtractedRule]  rules with the same (language, statement) become one rule: the first's id, statement, origin, status and language; the sources of all of them in order, duplicates dropped; their enforcers in order, duplicates dropped; enforced = bool(enforcers). The order of first appearance is kept (BR-F2-05).\n\nModule hscaffold.module.adoption.linter.extraction.extraction:\n  class LinterExtraction\n    RULE_ID_FORMAT: ClassVar[str] = \"AR-{number:02d}\"\n    HIDDEN_MESSAGE: ClassVar[str] = \"The file {path} could not be read.\"\n    __init__(self, root: Path, rule: Optional[SettingRule] = None, merge: Optional[SettingMerge] = None, logger: Optional[Logger] = None) -> None\n    extract(self, packs: Sequence[Tuple[LanguageFinding, LanguagePack]], first_number: int = 1) -> LinterOutcome  works as follows:\n      For each (finding, pack) in order and each path of finding.config_files, calls pack.read_settings(root / path).\n      SELanguagePackSettingsUnsupportedError gives UnreadFile(path=path, read_by=finding.id, reason=UnreadFileReason.NO_READER, message=error.cause), logged at WARNING.\n      SELanguagePackSettingsUnreadableError gives UnreadFile(..., reason=UnreadFileReason.UNPARSABLE, message=error.cause), logged at WARNING.\n      A cause that SecretText flags becomes HIDDEN_MESSAGE.format(path=path). The other files are still read.\n      Each setting becomes a rule through rule.to_rule(setting, path, finding.id, <provisional id>). The rules then go through merge.merge and are renumbered with RULE_ID_FORMAT from first_number in order.\n      No log line holds a statement or a setting value.\n\nModule hscaffold.module.adoption.linter.view.view:\n  class LinterView\n    RULES_LINE: ClassVar[str] = \"Read {count} rules from the linter and formatter configuration.\"\n    UNREAD_LINE: ClassVar[str] = \"{path}: found, not read by {read_by}. {message}\"\n    __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    display(self, outcome: LinterOutcome) -> None  console.text(RULES_LINE.format(count=...)), then console.line(LineKind.WARNING, UNREAD_LINE.format(...)) per unread file (LineKind as T7.01's ScanView uses it)\n\nModule hscaffold.module.adoption.linter.step.step:\n  class LinterStep(AdoptStep)\n    STAGE: ClassVar[AdoptStage] = AdoptStage.LINTER\n    __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    outcome: LinterOutcome  LinterOutcome() until the run\n    async perform(self) -> None  works as follows:\n      With state.scan None: logs a WARNING and changes nothing.\n      Otherwise it builds each pack of state.scan.languages with registry.get(RegistryKind.LANGUAGE_PACK, finding.id)(), and sets first_number = 1 + the highest number of the AR- ids already in state.rules (1 when there are none).\n      It then sets self.outcome = LinterExtraction(state.root).extract(pairs, first_number) and state.rules = [*state.rules, *outcome.rules], calls LinterView(console).display(outcome), and logs the counts at INFO.\n    Nothing registers it: AdoptStepRegistry finds it in this module, hscaffold.module.adoption.linter.step.step (#415).",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "READMEs of the Python and TypeScript packs",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/extension/pack/python/README.md",
      "src/hscaffold/extension/pack/python/.graphify/",
      "src/hscaffold/extension/pack/typescript/README.md",
      "src/hscaffold/extension/pack/typescript/.graphify/"
    ],
    "brief": "Update the READMEs of src/hscaffold/extension/pack/python/ and src/hscaffold/extension/pack/typescript/ for their new linter reading, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md).\n\nPython pack: the linter/ package. PythonLinter holds the patterns and refuses pytest.ini, which has no reader yet. Its readers are ruff (pyproject.toml, ruff.toml), mypy (pyproject.toml, mypy.ini, setup.cfg) and .editorconfig (line length, no command). KeyLines finds the line of each key.\n\nTypeScript pack: TypeScriptLinter, the widened patterns, the refusal of ESLint and Prettier files no reader parses, the key and tool of each setting, secrets shown as key names, and the path-only tsconfig options that give no rule.\n\nFor both packs:\n- Write how read_settings feeds the linter step of adopt.\n- State that a reader for a new tool needs no change to the engine (REQ-T02-01).\n- Update the operations table, the Mermaid diagram and the Structure tree.\n- Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nLink these, as relative links from the README:\n- UC-F2-03: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md\n- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md\n- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md\n- REQ-T02-02: docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md\n- REQ-T02-03: docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md\n- I-T02-01: docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md\n\nBritish English, no em dashes. Do not edit the container README src/hscaffold/extension/pack/README.md or docs/technical/interfaces/language-pack.md: T9.09 holds the latter.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/typescript` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K11",
    "title": "READMEs of the adoption module and its models",
    "agent": "doc-writer",
    "depends_on": [
      "K07",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/adoption/README.md",
      "src/hscaffold/module/adoption/.graphify/",
      "src/hscaffold/model/module/adoption/README.md",
      "src/hscaffold/model/module/adoption/.graphify/"
    ],
    "brief": "Update the READMEs of src/hscaffold/module/adoption/ and src/hscaffold/model/module/adoption/ for what T7.03 built, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md).\n\nWhat to cover:\n- The linter step (module/adoption/linter/: SettingRule, SettingMerge, LinterExtraction, LinterView, LinterStep at stage linter).\n- Its models (model/module/adoption/linter/: UnreadFile, UnreadFileReason, LinterOutcome).\n- How a rule cites its file and line (BR-F2-02), when it is listed as unenforced (BR-F2-04), and how the same rule from several sources becomes one (BR-F2-05).\n- How a file found and not read is listed.\n- How a secret is kept out of rules and logs.\n- That a pack adds a reader with no change to the engine (REQ-T02-01).\n- That the default flow of adopt finds the step in linter/step/step.py and runs it after the scan, with no registration.\n\nUpdate the roadmap table's T7.03 row, the Mermaid flow, the prose of how it works and the Structure tree. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nLink these, as relative links from the README:\n- UC-F2-03: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md\n- BR-F2-02: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md\n- BR-F2-04: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md\n- BR-F2-05: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md\n- E-F2-01: docs/specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md\n- E-F2-02: docs/specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md\n- REQ-T02-01: docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md\n\nBritish English, no em dashes. Do not edit the container READMEs above these folders (src/hscaffold/module/README.md, src/hscaffold/model/README.md) or the docs/technical/ pages: T9.09 holds the latter.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` print nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
